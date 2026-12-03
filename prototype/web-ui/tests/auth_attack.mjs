// Scripted attack pass against a RUNNING web UI (docs/SECURITY.md §8). Not part of CI.
//
//   ATTACK_BASE=http://127.0.0.1:4173 ATTACK_SECRET=<AUTH_SESSION_SECRET of that server> \
//   ATTACK_ADMIN=admin@test.local:Admin-test-pass-001 ATTACK_VIEWER=viewer@test.local:Viewer-test-pass-002 \
//   ATTACK_VICTIM=victim@test.local:<password> [ATTACK_PROD=1] [ATTACK_TRUSTED_PROXY=1 ATTACK_BRUTE=1] node tests/auth_attack.mjs
//
// ATTACK_SECRET lets the script sign tokens the server should still refuse (expired, unknown account, old epoch).
// ATTACK_PROD=1 expects a production build (Secure + __Host- cookie). ATTACK_TRUSTED_PROXY=1 says the server was started
// with AUTH_TRUST_PROXY=1: the script then sends a different X-Forwarded-For per phase (so one phase's failed logins
// do not lock the next) and ATTACK_BRUTE=1 can run the brute-force phase. Without it all requests share one client
// bucket (10 failures per 15 minutes): keep the failed logins few and restart the server afterwards.
// Use throwaway accounts; the victim account gets locked by the brute-force phase.
import http from "node:http";
import { createHmac } from "node:crypto";

const BASE = new URL(process.env.ATTACK_BASE ?? "http://127.0.0.1:4173");
const SECRET = process.env.ATTACK_SECRET ?? "";
const PROD = process.env.ATTACK_PROD === "1";
const [adminUser, adminPass] = (process.env.ATTACK_ADMIN ?? "").split(/:(.*)/s);
const [viewerUser, viewerPass] = (process.env.ATTACK_VIEWER ?? "").split(/:(.*)/s);
const [victimUser, victimPass] = (process.env.ATTACK_VICTIM ?? "").split(/:(.*)/s);
const ORIGIN = BASE.origin;
const COOKIE = PROD ? "__Host-bs_session" : "bs_session";

// The server is started with AUTH_TRUST_PROXY=1 so every phase can come from its own "client address" (X-Forwarded-For)
// and the failures of one phase do not use up the limit of the next.
let CLIENT = "198.51.100.1";
const TRUSTED = process.env.ATTACK_TRUSTED_PROXY === "1"; // server started with AUTH_TRUST_PROXY=1
let clientN = 1;
const newClient = () => (CLIENT = `198.51.100.${++clientN}`);

function raw(method, path, { headers = {}, body, cookie } = {}) {
  return new Promise((resolve, reject) => {
    const h = { Host: BASE.host, ...(TRUSTED ? { "X-Forwarded-For": CLIENT } : {}), ...headers };
    if (cookie) h.Cookie = `${COOKIE}=${cookie}`;
    if (body !== undefined) h["Content-Length"] = Buffer.byteLength(body);
    const t0 = performance.now();
    const r = http.request({ host: BASE.hostname, port: BASE.port, method, path, headers: h }, (res) => {
      const chunks = [];
      res.on("data", (c) => chunks.push(c));
      res.on("end", () => resolve({ status: res.statusCode, headers: res.headers, text: Buffer.concat(chunks).toString("utf8"), ms: performance.now() - t0 }));
    });
    r.on("error", reject);
    if (body !== undefined) r.write(body);
    r.end();
  });
}
const get = (p, o) => raw("GET", p, o);
const J = { "Content-Type": "application/json", Origin: ORIGIN };
const postJson = (p, obj, o = {}) => raw("POST", p, { ...o, headers: { ...J, ...(o.headers ?? {}) }, body: JSON.stringify(obj) });
const login = (u, pw, extra = {}) => postJson("/api/auth/login", { email: u, password: pw, ...extra });
const tokenOf = (res) => {
  const sc = [].concat(res.headers["set-cookie"] ?? []).find((c) => c.startsWith(COOKIE + "="));
  return sc ? sc.slice(COOKIE.length + 1).split(";")[0] : null;
};

const results = [];
let section = "";
const sec = (s) => { section = s; console.log(`\n== ${s}`); };
function check(name, ok, detail = "") {
  results.push({ section, name, ok });
  console.log(`${ok ? "PASS" : "FAIL"}  ${name}${detail ? "  [" + detail + "]" : ""}`);
}
const isLocalLocation = (loc) => {
  if (!loc) return false;
  try { return new URL(loc, ORIGIN).origin === ORIGIN; } catch { return false; }
};
const denied = (r) => (r.status === 401 || r.status === 403 || (r.status >= 300 && r.status < 400 && isLocalLocation(r.headers.location) && new URL(r.headers.location, ORIGIN).pathname === "/"));

// signs a token like the server does (needs the real secret): used to prove the server refuses bad-but-validly-signed ones
const b64 = (o) => Buffer.from(typeof o === "string" ? o : JSON.stringify(o)).toString("base64url");
const sign = (claims, secret = SECRET) => { const p = b64(claims); return `v1.${p}.${createHmac("sha256", secret).update(`v1|${p}`).digest("base64url")}`; };
const now = Math.floor(Date.now() / 1000);
const claims = (over = {}) => ({ v: 1, sub: viewerUser, role: "viewer", iat: now, exp: now + 3600, sid: "attack-sid", ep: 0, ...over });

const PAGES = ["/dashboard", "/projects", "/projects/new", "/viewer/newroom-scan", "/viewer/sector-4-mep", "/floorplan/tower-a-floors-5-8", "/workspace/boiler-room"];
const APIS = ["/api/scans", "/api/scans/newroom/plan", "/api/local", "/api/auth/session"];
const FILES = ["/scans/newroom/scan.json", "/scans/newroom/mesh.glb", "/thumbnails/room2_v9.jpg", "/splats/x.spz", "/file.svg", "/vercel.svg"];

// ---------------------------------------------------------------------------------------------------------------
sec("1. Unauthenticated access to every route");
for (const p of PAGES) { const r = await get(p); check(`GET ${p} -> sign-in redirect`, denied(r) && r.status >= 300 && r.status < 400, `${r.status} ${r.headers.location ?? ""}`); }
for (const p of [...APIS, ...FILES]) { const r = await get(p); check(`GET ${p} -> 401`, r.status === 401, String(r.status)); }
for (const [m, p] of [["POST", "/api/scans"], ["PUT", "/api/scans"], ["DELETE", "/api/scans"], ["POST", "/projects/new"], ["PATCH", "/dashboard"]]) {
  const r = await raw(m, p, { headers: { Origin: ORIGIN, "Content-Type": "application/json" }, body: "{}" });
  check(`${m} ${p} -> refused`, r.status === 401 || r.status === 403 || r.status === 405 || (r.status >= 300 && r.status < 400), String(r.status));
}
for (const m of ["HEAD", "OPTIONS"]) { const r = await raw(m, "/api/scans"); check(`${m} /api/scans -> not served`, r.status === 401 || r.status === 204 && !r.text, String(r.status)); }
const pub = await get("/");
check("GET / is the public sign-in page (200)", pub.status === 200 && /Sign In/i.test(pub.text));
check("sign-in page has no prefilled credentials", !/pm\.jenkins|password123/.test(pub.text));
check("brand image stays public", (await get("/images/logo-new-removebg-preview.png")).status === 200);
check("/_next/image of a brand image works signed-out", (await get("/_next/image?url=%2Fimages%2Flogo-new-removebg-preview.png&w=64&q=75")).status === 200);

sec("2. Path tricks without a session");
for (const p of ["/projects/%6Eew", "/projects//new", "/projects/new/", "/PROJECTS/NEW", "/images/../dashboard", "/images/%2e%2e/api/scans", "/images/..%2fapi%2fscans", "//api/scans", "/api/scans/", "/api//scans", "/api/scans%00", "/%2e%2e/api/scans", "/api/auth/LOGIN/../session", "/scans/newroom/../newroom/scan.json", "/scans%2fnewroom%2fscan.json", "/Scans/newroom/scan.json"]) {
  const r = await get(p);
  check(`GET ${p} gives no data`, r.status !== 200 || (r.text.length === 0), `${r.status}`);
}
for (const u of ["/api/scans", "/scans/newroom/scan.json", "/thumbnails/room2_v9.jpg", "/images/../api/scans", "//evil.com/images/a.png", "/api/local"]) {
  const r = await get(`/_next/image?url=${encodeURIComponent(u)}&w=64&q=75`);
  check(`/_next/image?url=${u} is not served signed-out`, r.status !== 200, String(r.status));
}
for (const h of ["middleware", "src/middleware", "proxy", "src/proxy", "middleware:middleware:middleware:middleware:middleware", "src/proxy:src/proxy:src/proxy:src/proxy:src/proxy"]) {
  const r = await get("/api/scans", { headers: { "x-middleware-subrequest": h } });
  check(`x-middleware-subrequest: ${h} does not skip the gate`, r.status === 401, String(r.status));
}

// ---------------------------------------------------------------------------------------------------------------
sec("3. Sign-in, cookie flags, password handling");
const okLogin = await login(adminUser, adminPass, { next: "/projects" });
const adminTok = tokenOf(okLogin);
const sc = [].concat(okLogin.headers["set-cookie"] ?? []).join("\n");
check("valid login -> 200 with a session cookie", okLogin.status === 200 && !!adminTok, String(okLogin.status));
check("cookie is HttpOnly", /;\s*HttpOnly/i.test(sc));
check("cookie is SameSite=Lax", /;\s*SameSite=lax/i.test(sc));
check("cookie Path=/ and a Max-Age", /;\s*Path=\//i.test(sc) && /;\s*Max-Age=\d+/i.test(sc), (sc.match(/Max-Age=\d+/i) ?? [""])[0]);
check("cookie has no Domain attribute", !/;\s*Domain=/i.test(sc));
if (PROD) {
  check("production: cookie is Secure and named __Host-…", /;\s*Secure/i.test(sc) && sc.startsWith("__Host-"));
} else {
  console.log("NOTE  dev server: cookie is not Secure and has no __Host- prefix (set only for production builds; run with ATTACK_PROD=1 against `next start`)");
}
check("login answer does not contain the password or a hash", !okLogin.text.includes(adminPass) && !/scrypt\./.test(okLogin.text));
check("login answer is no-store", /no-store/.test(okLogin.headers["cache-control"] ?? ""));
check("login redirect is the safe path asked for", JSON.parse(okLogin.text).redirect === "/projects");
const wrongPw = await login(adminUser, "definitely-wrong-password");
const unknown = await login("nobody@test.local", "definitely-wrong-password");
check("wrong password -> 401, generic message", wrongPw.status === 401 && /Invalid e-mail or password/.test(wrongPw.text));
check("unknown account answers exactly like a wrong password", unknown.status === wrongPw.status && unknown.text === wrongPw.text);
{
  const t = async (u) => { newClient(); const xs = []; for (let i = 0; i < 2; i++) xs.push((await login(u, "definitely-wrong-password")).ms); return Math.min(...xs); };
  const [a, b] = [await t(victimUser), await t("nobody@test.local")];
  check("timing: unknown account and wrong password take similar time (scrypt always runs)", Math.abs(a - b) < Math.max(40, 0.5 * Math.max(a, b)), `existing ${a.toFixed(0)} ms, unknown ${b.toFixed(0)} ms`);
}
check("no cookie is set on a failed login", !tokenOf(wrongPw));
check("GET /api/auth/login (password in URL) is refused", [404, 405].includes((await get(`/api/auth/login?email=${adminUser}&password=${encodeURIComponent(adminPass)}`)).status));
check("empty fields -> 400", (await login("", "")).status === 400);
check("non-string fields -> 400, no crash", (await postJson("/api/auth/login", { email: { $ne: 1 }, password: ["x"] })).status === 400);
check("password longer than the limit -> 400", (await login(adminUser, "x".repeat(300))).status === 400);
check("body over 4 KB -> 413", (await postJson("/api/auth/login", { email: adminUser, password: "x", pad: "y".repeat(5000) })).status === 413);
check("broken JSON -> 400", (await raw("POST", "/api/auth/login", { headers: J, body: "{nope" })).status === 400);
check("SQL / script text in the e-mail field is just a failed login", (await login("' OR 1=1 --@x.y", "x")).status === 401);

sec("4. Forged, tampered and expired cookies");
const mustFail = async (name, tok, path = "/api/auth/session") => { const r = await get(path, { cookie: tok }); check(name, r.status === 401, String(r.status)); };
await mustFail("random text as cookie", "garbage");
await mustFail("empty cookie", "");
await mustFail("cookie of 8 KB", "v1." + "A".repeat(8000));
await mustFail("JWT-style 'alg none' token", `${b64({ alg: "none", typ: "JWT" })}.${b64({ sub: adminUser, role: "admin" })}.`);
await mustFail("v1 token with an empty signature", `v1.${b64(claims({ sub: adminUser, role: "admin" }))}.`);
await mustFail("payload edited to role admin, signature kept", (() => { const [v, , s] = adminTok.split("."); return `${v}.${b64(claims({ sub: adminUser, role: "admin", sid: "x" }))}.${s}`; })());
await mustFail("last signature character flipped", adminTok.slice(0, -1) + (adminTok.endsWith("A") ? "B" : "A"));
await mustFail("signed with a guessed secret ('secret')", sign(claims({ sub: adminUser, role: "admin" }), "secret"));
await mustFail("signed with an empty secret", sign(claims({ sub: adminUser, role: "admin" }), ""));
await mustFail("signed with the placeholder from .env.example", sign(claims({ sub: adminUser, role: "admin" }), "replace-with-48-random-characters-from-hash-password-script"));
if (SECRET) {
  await mustFail("[valid signature] expired token", sign(claims({ sub: adminUser, role: "admin", iat: now - 7200, exp: now - 10 })));
  await mustFail("[valid signature] issued in the future", sign(claims({ sub: adminUser, role: "admin", iat: now + 9999, exp: now + 99999 })));
  await mustFail("[valid signature] account that is not in AUTH_USERS", sign(claims({ sub: "ghost@test.local", role: "admin" })));
  await mustFail("[valid signature] old epoch", sign(claims({ sub: adminUser, role: "admin", ep: 5 })));
  await mustFail("[valid signature] unknown role 'root'", sign(claims({ sub: adminUser, role: "root" })));
  await mustFail("[valid signature] exp as a string", sign(claims({ sub: adminUser, role: "admin", exp: String(now + 99999) })));
  const viewerClaimsAdmin = await get("/api/auth/session", { cookie: sign(claims({ sub: viewerUser, role: "admin" })) });
  check("[valid signature] cookie says admin for a viewer account -> role comes from the account table", viewerClaimsAdmin.status === 200 && JSON.parse(viewerClaimsAdmin.text).role === "viewer", viewerClaimsAdmin.text);
} else console.log("NOTE  ATTACK_SECRET not given: validly-signed bad tokens not tested");
{ const r = await get("/dashboard", { cookie: "garbage" }); check("tampered cookie on a page -> sign-in redirect", r.status === 307, String(r.status)); }
{ const r = await get("/scans/newroom/scan.json", { cookie: "garbage" }); check("tampered cookie on a scan file -> 401", r.status === 401, String(r.status)); }

// ---------------------------------------------------------------------------------------------------------------
sec("5. Roles: viewer vs admin");
const viewerTok = tokenOf(await login(viewerUser, viewerPass));
check("viewer can sign in", !!viewerTok);
for (const p of ["/projects/new", "/projects/%6Eew", "/projects//new", "/projects/new/", "/PROJECTS/NEW", "/projects/./new", "/projects/x/../new", "/projects/%2e%2e/projects/new", "/projects/%256Eew"]) {
  let r = await get(p, { cookie: viewerTok });
  // Next first redirects `//` and a trailing slash to the canonical path (308); that request is gated again
  if (r.status === 308 && isLocalLocation(r.headers.location)) r = await get(new URL(r.headers.location, ORIGIN).pathname, { cookie: viewerTok });
  check(`viewer GET ${p} -> 403 (admin page)`, r.status === 403 && !/Create|dropzone|Upload Architectural/i.test(r.text), String(r.status));
}
check("admin GET /projects/new -> 200", (await get("/projects/new", { cookie: adminTok })).status === 200);
check("viewer can open /projects and /dashboard", (await get("/projects", { cookie: viewerTok })).status === 200 && (await get("/dashboard", { cookie: viewerTok })).status === 200);
{
  const r = await get("/api/auth/session", { cookie: viewerTok });
  check("viewer session reports role viewer", r.status === 200 && JSON.parse(r.text).role === "viewer");
  const a = await get("/api/auth/session", { cookie: adminTok });
  check("admin session reports role admin", a.status === 200 && JSON.parse(a.text).role === "admin");
}
check("viewer cannot raise the role through the login request", JSON.parse((await login(viewerUser, viewerPass, { role: "admin", isAdmin: true })).text).role === "viewer");
check("a request header X-Role / X-User does not matter", (await get("/projects/new", { cookie: viewerTok, headers: { "x-role": "admin", "x-user": adminUser, "x-auth-role": "admin" } })).status === 403);

// ---------------------------------------------------------------------------------------------------------------
sec("6. Open redirect");
const redirects = ["//evil.com", "///evil.com", "/\\evil.com", "\\\\evil.com", "https://evil.com", "http://evil.com/x", "javascript:alert(1)", "/%0d%0aSet-Cookie:%20x=1", "/%2F%2Fevil.com", "/..%2F..%2Fevil.com", "/api/auth/logout", "/_next/static/x", "evil.com", "/\t/evil.com", "@evil.com", "/projects?x=//evil.com"];
for (const n of redirects) {
  const r = await login(adminUser, adminPass, { next: n });
  const loc = JSON.parse(r.text).redirect;
  check(`login next=${JSON.stringify(n)} -> local path ${loc}`, r.status === 200 && typeof loc === "string" && loc.startsWith("/") && !loc.startsWith("//") && isLocalLocation(loc) && !/[\r\n]/.test(loc), loc);
}
for (const n of ["//evil.com", "https://evil.com", "/\\evil.com", "/%0d%0aX:y"]) {
  const r = await get(`/?next=${encodeURIComponent(n)}`, { cookie: adminTok });
  check(`signed-in GET /?next=${n} redirects only to this site`, r.status === 307 && isLocalLocation(r.headers.location), r.headers.location);
}
for (const p of ["//evil.com/x", "/\\evil.com", "/%5Cevil.com", "///evil.com//"]) {
  const r = await get(p);
  check(`signed-out GET ${p}: no redirect leaves the site`, !r.headers.location || isLocalLocation(r.headers.location), `${r.status} ${r.headers.location ?? ""}`);
}
{
  const r = await get("/viewer/newroom-scan?lod=auto");
  check("signed-out page redirect carries the path as ?next=", /next=%2Fviewer%2Fnewroom-scan%3Flod%3Dauto/.test(r.headers.location ?? ""), r.headers.location);
}

// ---------------------------------------------------------------------------------------------------------------
sec("7. CSRF");
const noOrigin = await raw("POST", "/api/auth/login", { headers: { "Content-Type": "application/json" }, body: JSON.stringify({ email: adminUser, password: adminPass }) });
check("login POST without Origin / Referer -> 403", noOrigin.status === 403, String(noOrigin.status));
for (const o of ["https://evil.example", "null", ORIGIN + ".evil.example", "http://127.0.0.1:1"]) {
  const r = await postJson("/api/auth/login", { email: adminUser, password: adminPass }, { headers: { Origin: o } });
  check(`login POST with Origin ${o} -> 403 and no cookie`, r.status === 403 && !tokenOf(r), String(r.status));
}
check("login POST with Sec-Fetch-Site: cross-site -> 403", (await postJson("/api/auth/login", { email: adminUser, password: adminPass }, { headers: { "Sec-Fetch-Site": "cross-site" } })).status === 403);
check("login POST as an HTML form (urlencoded) -> refused", [403, 415].includes((await raw("POST", "/api/auth/login", { headers: { Origin: ORIGIN, "Content-Type": "application/x-www-form-urlencoded" }, body: `email=${adminUser}&password=${adminPass}` })).status));
check("login POST as text/plain (cross-site form trick) -> 415", (await raw("POST", "/api/auth/login", { headers: { Origin: ORIGIN, "Content-Type": "text/plain" }, body: JSON.stringify({ email: adminUser, password: adminPass }) })).status === 415);
{
  const r = await raw("POST", "/api/auth/logout", { headers: { "Content-Type": "application/json", Origin: "https://evil.example" }, body: "{}", cookie: adminTok });
  check("logout POST from another origin -> 403", r.status === 403, String(r.status));
  check("…and the session still works", (await get("/api/auth/session", { cookie: adminTok })).status === 200);
}
check("logout as GET does nothing / is refused", [404, 405].includes((await get("/api/auth/logout", { cookie: adminTok })).status) && (await get("/api/auth/session", { cookie: adminTok })).status === 200);
{
  const r = await raw("POST", "/api/scans", { headers: { "Content-Type": "application/json", Origin: "https://evil.example" }, body: "{}", cookie: adminTok });
  check("any POST from another origin is stopped by the gate, even with a valid cookie", r.status === 403, String(r.status));
}
{
  const r = await postJson("/api/auth/login", { email: adminUser, password: adminPass }, { headers: { Origin: "https://evil.example", "X-Forwarded-Host": "evil.example" } });
  if (process.env.ATTACK_TRUSTED_PROXY === "1") {
    console.log(`NOTE  server trusts a proxy (AUTH_TRUST_PROXY=1): Origin evil + X-Forwarded-Host evil -> ${r.status}; only a client that can set that header gets through, a CSRF victim's browser cannot`);
  } else {
    check("Origin evil + spoofed X-Forwarded-Host is refused when no proxy is trusted", r.status === 403, String(r.status));
  }
}
check("login sets a SameSite=Lax cookie (cross-site POSTs do not carry it)", /SameSite=lax/i.test(sc));

// ---------------------------------------------------------------------------------------------------------------
sec("8. Logout invalidation");
{
  const l1 = tokenOf(await login(adminUser, adminPass));
  const l2 = tokenOf(await login(adminUser, adminPass));
  check("two sign-ins give two different cookies", l1 && l2 && l1 !== l2);
  check("cookie works before logout", (await get("/api/scans", { cookie: l1 })).status === 200);
  const out = await raw("POST", "/api/auth/logout", { headers: J, body: "{}", cookie: l1 });
  const clear = [].concat(out.headers["set-cookie"] ?? []).join("\n");
  check("logout -> 200 and the cookie is cleared (Max-Age=0 / empty)", out.status === 200 && /Max-Age=0/i.test(clear) && new RegExp(`^${COOKIE}=;`).test(clear));
  check("replaying the OLD cookie after logout -> 401 (API)", (await get("/api/scans", { cookie: l1 })).status === 401);
  check("replaying the OLD cookie after logout -> redirect (page)", (await get("/dashboard", { cookie: l1 })).status === 307);
  check("replaying the OLD cookie on a scan file -> 401", (await get("/scans/newroom/scan.json", { cookie: l1 })).status === 401);
  check("another session of the same account is not affected", (await get("/api/scans", { cookie: l2 })).status === 200);
  check("logout without a cookie is harmless (200)", (await raw("POST", "/api/auth/logout", { headers: J, body: "{}" })).status === 200);
}

// ---------------------------------------------------------------------------------------------------------------
sec("9. Regression: a signed-in user still gets everything");
{
  const c = tokenOf(await login(viewerUser, viewerPass));
  for (const p of ["/dashboard", "/projects", "/viewer/newroom-scan", "/viewer/sector-4-mep", "/floorplan/tower-a-floors-5-8", "/workspace/boiler-room"]) {
    const r = await get(p, { cookie: c });
    check(`GET ${p} -> 200`, r.status === 200, String(r.status));
  }
  const list = await get("/api/scans", { cookie: c });
  let n = -1; try { n = JSON.parse(list.text).length; } catch {}
  check("GET /api/scans -> JSON list", list.status === 200 && n >= 0, `${n} scans`);
  check("GET /api/local -> 200", (await get("/api/local", { cookie: c })).status === 200);
  check("scan file with cookie -> 200", (await get("/scans/newroom/scan.json", { cookie: c })).status === 200);
  check("scan file with cookie, no cookie -> 401", (await get("/scans/newroom/scan.json")).status === 401);
  const proj = n > 0 ? JSON.parse(list.text) : [];
  const withPlan = proj.find((p) => p.scanUrl?.startsWith("/scans/") && p.thumbnail?.startsWith("/api/scans/"));
  if (withPlan) check(`plan thumbnail ${withPlan.thumbnail} -> 200`, (await get(withPlan.thumbnail, { cookie: c })).status === 200);
  const direct = await get("/thumbnails/scan_008_plan.png", { cookie: c });
  check("a protected thumbnail is served directly with the cookie (200, image)", direct.status === 200 && /image\/png/.test(direct.headers["content-type"] ?? ""), String(direct.status));
  const html = await get("/projects", { cookie: c });
  check("no page asks the image optimiser for a protected file", !/_next\/image\?url=%2F(api|scans|thumbnails)/.test(html.text));
  check("security headers still present on a protected page", /frame-ancestors 'none'/.test((await get("/dashboard", { cookie: c })).headers["content-security-policy"] ?? ""));
}

// ---------------------------------------------------------------------------------------------------------------
if (process.env.ATTACK_BRUTE === "1") {
  sec("10. Brute force");
  const ok = await login(victimUser, victimPass); // a successful login clears the account's failures from section 3
  check("victim can sign in before the attack", ok.status === 200);
  const codes = [];
  for (let i = 0; i < 9; i++) codes.push((await login(victimUser, `guess-${i}-guess`)).status);
  console.log("      statuses (same client, same account):", codes.join(" "));
  check("first 5 failures answer 401, then 429", codes.slice(0, 5).every((c) => c === 401) && codes.slice(5).every((c) => c === 429));
  const blocked = await login(victimUser, victimPass);
  check("right password is refused while locked (429) with Retry-After", blocked.status === 429 && Number(blocked.headers["retry-after"]) > 0, `${blocked.status} retry-after ${blocked.headers["retry-after"]}`);
  newClient();
  const other = await login(victimUser, victimPass);
  check("account lock holds from another client address too (distributed guessing)", other.status === 429, String(other.status));
  console.log("NOTE  consequence: anybody can lock a known account for 15 minutes with 5 bad attempts (account-lockout denial of service, accepted trade-off)");
  // per-client limit: one client tries many account names
  newClient();
  const many = [];
  for (let i = 0; i < 14; i++) many.push((await login(`spray${i}@test.local`, "spray-password")).status);
  console.log("      statuses (one client, 14 different account names):", many.join(" "));
  check("password spraying: one client gets 429 after 10 failures", many.slice(0, 10).every((c) => c === 401) && many.slice(10).every((c) => c === 429));
  check("a different client is not affected by that lock", (await (async () => { newClient(); return login(adminUser, adminPass); })()).status === 200);
}

const failed = results.filter((r) => !r.ok);
console.log(`\n${results.length - failed.length} passed, ${failed.length} failed of ${results.length}`);
for (const f of failed) console.log(`FAILED [${f.section}] ${f.name}`);
process.exit(failed.length ? 1 : 0);
