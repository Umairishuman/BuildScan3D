// node --test tests/auth.test.mjs   (Node 22.6+ strips the types of the .ts files itself; run from prototype/web-ui)
// Unit tests of the pure parts of the web login (src/lib/auth). The running site is checked by tests/auth_attack.mjs.
import test from "node:test";
import assert from "node:assert/strict";
import { createHmac } from "node:crypto";
import { hashPassword, verifyPassword, dummyHash, MAX_PASSWORD_LENGTH } from "../src/lib/auth/password.ts";
import { signSession, verifySession } from "../src/lib/auth/session.ts";
import { parseUsers } from "../src/lib/auth/users.ts";
import { safeNext } from "../src/lib/auth/redirect.ts";
import { isSameOrigin, isJson } from "../src/lib/auth/csrf.ts";
import { FailureLimiter } from "../src/lib/auth/rateLimit.ts";
import { ruleFor, roleAllows, normalizePath, RULES } from "../src/lib/auth/policy.ts";

const SECRET = "test-secret-test-secret-test-secret-0123456789";
const NOW = 1_800_000_000;
const claims = (over = {}) => ({ v: 1, sub: "a@b.co", role: "viewer", iat: NOW, exp: NOW + 3600, sid: "sid1", ep: 0, ...over });

// ---------------------------------------------------------------- passwords

test("password: right one verifies, wrong ones do not", async () => {
  const h = await hashPassword("correct horse battery");
  assert.equal(await verifyPassword("correct horse battery", h), true);
  assert.equal(await verifyPassword("correct horse batterY", h), false);
  assert.equal(await verifyPassword("", h), false);
});

test("password: stored text is safe for .env and the AUTH_USERS list, salt differs per hash", async () => {
  const [a, b] = [await hashPassword("same password 123"), await hashPassword("same password 123")];
  assert.notEqual(a, b);
  assert.match(a, /^scrypt\.15\.8\.1\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+$/);
  assert.ok(!/[$:;#\s]/.test(a));
  assert.ok(!a.includes("same password"));
});

test("password: malformed hashes and oversized input are plain false, never an exception", async () => {
  for (const bad of ["", "scrypt", "scrypt.15.8.1.x.y", "bcrypt.15.8.1.AAAAAAAAAAAAAAAAAAAAAA.AAAA", "scrypt.40.8.1.AAAAAAAAAAAAAAAAAAAAAA.AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"]) {
    assert.equal(await verifyPassword("whatever1234", bad), false, bad);
  }
  const h = await hashPassword("a long enough password");
  assert.equal(await verifyPassword("x".repeat(MAX_PASSWORD_LENGTH + 1), h), false);
  assert.equal(await verifyPassword(undefined, h), false);
});

test("password: the dummy hash never matches a typed password", async () => {
  assert.equal(await verifyPassword("password123", await dummyHash()), false);
});

// ---------------------------------------------------------------- session cookie

test("session: round trip", () => {
  const t = signSession(claims(), SECRET);
  assert.deepEqual(verifySession(t, SECRET, NOW + 10), claims());
});

test("session: tampered payload (role escalation) is refused", () => {
  const t = signSession(claims(), SECRET);
  const [v, , sig] = t.split(".");
  const forged = Buffer.from(JSON.stringify(claims({ role: "admin" }))).toString("base64url");
  assert.equal(verifySession(`${v}.${forged}.${sig}`, SECRET, NOW + 10), null);
});

test("session: tampered or missing signature, wrong secret, wrong version are refused", () => {
  const t = signSession(claims(), SECRET);
  const [v, p, s] = t.split(".");
  assert.equal(verifySession(`${v}.${p}.${s.slice(0, -2)}AA`, SECRET, NOW + 10), null);
  assert.equal(verifySession(`${v}.${p}.`, SECRET, NOW + 10), null);
  assert.equal(verifySession(`${v}.${p}`, SECRET, NOW + 10), null);
  assert.equal(verifySession(t, SECRET + "x", NOW + 10), null);
  assert.equal(verifySession(`v2.${p}.${s}`, SECRET, NOW + 10), null);
});

test("session: an unsigned or 'alg none' style token is refused", () => {
  const p = Buffer.from(JSON.stringify(claims({ role: "admin" }))).toString("base64url");
  assert.equal(verifySession(`v1.${p}.`, SECRET, NOW + 10), null);
  assert.equal(verifySession(p, SECRET, NOW + 10), null);
  assert.equal(verifySession("", SECRET), null);
  assert.equal(verifySession(undefined, SECRET), null);
  assert.equal(verifySession("x".repeat(2000), SECRET), null);
});

test("session: expired and future-dated tokens are refused", () => {
  const t = signSession(claims(), SECRET);
  assert.equal(verifySession(t, SECRET, NOW + 3601), null);
  assert.ok(verifySession(t, SECRET, NOW + 3599));
  assert.equal(verifySession(signSession(claims({ iat: NOW + 7200, exp: NOW + 9000 }), SECRET), SECRET, NOW), null);
});

test("session: a validly signed payload with wrong types or an unknown role is refused", () => {
  const sign = (obj) => {
    const p = Buffer.from(JSON.stringify(obj)).toString("base64url");
    return `v1.${p}.${createHmac("sha256", SECRET).update(`v1|${p}`).digest("base64url")}`;
  };
  assert.equal(verifySession(sign(claims({ role: "root" })), SECRET, NOW + 1), null);
  assert.equal(verifySession(sign(claims({ exp: "9999999999" })), SECRET, NOW + 1), null);
  assert.equal(verifySession(sign(claims({ sid: "" })), SECRET, NOW + 1), null);
  assert.equal(verifySession(sign([1, 2]), SECRET, NOW + 1), null);
  assert.equal(verifySession(sign(null), SECRET, NOW + 1), null);
});

// ---------------------------------------------------------------- accounts

test("users: parses accounts, lower-cases the e-mail, accepts a newline as separator", () => {
  const h = "scrypt.15.8.1.AAAAAAAAAAAAAAAAAAAAAA.BBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBB";
  const { users, errors } = parseUsers(`Zaid@Example.com:admin:${h};v@example.com:viewer:${h}\nw@example.com:viewer:${h}`);
  assert.deepEqual([...users.keys()], ["zaid@example.com", "v@example.com", "w@example.com"]);
  assert.equal(users.get("zaid@example.com").role, "admin");
  assert.deepEqual(errors, []);
});

test("users: bad entries are skipped and reported, never half-accepted", () => {
  const h = "scrypt.15.8.1.AAAAAAAAAAAAAAAAAAAAAA.BBBB";
  const { users, errors } = parseUsers(
    [`a@b.co:root:${h}`, `not-an-email:admin:${h}`, "c@d.co:admin:plaintext", `e@f.co:viewer:${h}`, `e@f.co:admin:${h}`, "g@h.co:admin"].join(";"),
  );
  assert.deepEqual([...users.keys()], ["e@f.co"]);
  assert.equal(users.get("e@f.co").role, "viewer"); // the duplicate does not overwrite
  assert.equal(errors.length, 5);
  assert.ok(errors.every((e) => !e.includes("plaintext")));
  assert.equal(parseUsers(undefined).users.size, 0);
  assert.equal(parseUsers("").users.size, 0);
});

// ---------------------------------------------------------------- redirect after login

test("redirect: only paths on this site", () => {
  assert.equal(safeNext("/projects"), "/projects");
  assert.equal(safeNext("/viewer/run-x?lod=auto&stats=1"), "/viewer/run-x?lod=auto&stats=1");
  const bad = [
    "//evil.com", "///evil.com", "/\\evil.com", "\\\\evil.com", "https://evil.com", "http://evil.com/x", "javascript:alert(1)",
    "data:text/html,x", "evil.com", "", "/%0d%0aSet-Cookie:x=1", "/a\r\nb", "/a\tb", "/\u0000", "/api/auth/logout", "/api/scans",
    "/_next/static/x.js", "/", "/%2F%2Fevil.com", "/..\\evil.com", "/a\\b", null, undefined, 42, {}, "x".repeat(600),
  ];
  for (const b of bad) assert.equal(safeNext(b), "/dashboard", JSON.stringify(b));
  assert.equal(safeNext("//evil.com", "/home"), "/home");
});

test("redirect: a path that merely contains a host-like text stays a path", () => {
  assert.equal(safeNext("/viewer/a@evil.com"), "/viewer/a@evil.com");
  assert.equal(safeNext("/projects?next=https://evil.com"), "/projects?next=https://evil.com");
});

// ---------------------------------------------------------------- CSRF

test("csrf: safe methods pass, unsafe ones need a same-origin proof", () => {
  const host = "site.example";
  assert.equal(isSameOrigin({ method: "GET", host }), true);
  assert.equal(isSameOrigin({ method: "POST", origin: "https://site.example", host }), true);
  assert.equal(isSameOrigin({ method: "POST", origin: "https://evil.example", host }), false);
  assert.equal(isSameOrigin({ method: "POST", origin: "null", host }), false);
  assert.equal(isSameOrigin({ method: "POST", origin: "https://site.example.evil.com", host }), false);
  assert.equal(isSameOrigin({ method: "POST", origin: "https://evil.com", referer: "https://site.example/", host }), false);
  assert.equal(isSameOrigin({ method: "POST", host }), false); // no proof at all
  assert.equal(isSameOrigin({ method: "POST", referer: "https://site.example/page", host }), true);
  assert.equal(isSameOrigin({ method: "POST", secFetchSite: "same-origin", host }), true);
  assert.equal(isSameOrigin({ method: "POST", origin: "https://site.example", secFetchSite: "cross-site", host }), false);
  assert.equal(isSameOrigin({ method: "DELETE", origin: "https://evil.example", host }), false);
  assert.equal(isSameOrigin({ method: "POST", origin: "https://site.example" }), false); // no host known
});

test("csrf: JSON content type only", () => {
  assert.equal(isJson("application/json"), true);
  assert.equal(isJson("application/json; charset=utf-8"), true);
  for (const c of ["application/x-www-form-urlencoded", "multipart/form-data; boundary=x", "text/plain", "", null, undefined, "application/jsonp"]) {
    assert.equal(isJson(c), false, String(c));
  }
});

// ---------------------------------------------------------------- limiter

test("limiter: blocks after max failures, frees after the window, reset clears", () => {
  const l = new FailureLimiter(3, 1000);
  for (let i = 0; i < 3; i++) {
    assert.equal(l.check("k", 100 + i).allowed, true);
    l.fail("k", 100 + i);
  }
  const c = l.check("k", 500);
  assert.equal(c.allowed, false);
  assert.ok(c.retryAfterS >= 1);
  assert.equal(l.check("other", 500).allowed, true);
  assert.equal(l.check("k", 1101).allowed, true); // first failure left the window
  l.fail("k", 1200);
  l.reset("k");
  assert.equal(l.check("k", 1201).allowed, true);
});

test("limiter: the number of tracked keys is bounded", () => {
  const l = new FailureLimiter(1, 10_000, 100);
  for (let i = 0; i < 1000; i++) l.fail(`ip-${i}`, 1000 + i);
  assert.ok(l.hits.size <= 100);
});

// ---------------------------------------------------------------- route rules

const rule = (path, search = "", dev = false) => ruleFor(path, new URLSearchParams(search), dev)?.rule;

test("policy: public, user and admin routes", () => {
  assert.equal(rule("/"), "public");
  assert.equal(rule("/api/auth/login"), "public");
  assert.equal(rule("/api/auth/logout"), "public");
  assert.equal(rule("/images/logo-new.png"), "public");
  assert.equal(rule("/api/auth/session"), "user");
  for (const p of ["/dashboard", "/projects", "/viewer/newroom-scan", "/floorplan/x", "/workspace/boiler-room", "/api/scans", "/api/scans/f/plan", "/api/local", "/scans/b/scan.json", "/splats/a.spz", "/thumbnails/x.jpg"]) {
    assert.equal(rule(p), "user", p);
  }
  assert.equal(rule("/projects/new"), "admin");
});

test("policy: unknown paths are denied by default", () => {
  for (const p of ["/anything", "/api/new-route", "/file.svg", "/.env", "/api/auth", "/api/auth/login/x", "/imagesx/a.png"]) {
    assert.equal(ruleFor(p).rule === "public", false, p);
    assert.equal(ruleFor(p).id, "default-deny", p);
  }
});

test("policy: encoding, slash, dot-segment and case tricks cannot lower an admin rule or widen a public one", () => {
  for (const p of ["/projects/%6Eew", "/projects//new", "/projects/new/", "/projects/./new", "/projects/x/../new", "/PROJECTS/NEW", "/projects/%2e%2e/projects/new", "/projects/%256Eew", "//projects/new"]) {
    assert.equal(rule(p), "admin", p);
  }
  for (const p of ["/Images/logo.png", "/IMAGES/x.png", "/images/../dashboard", "/images/%2e%2e/api/scans", "/images/..%2fapi%2fscans", "/%69mages/../scans/a", "/api/auth/LOGIN", "/api/auth/login/../session"]) {
    assert.notEqual(rule(p), "public", p);
  }
  assert.equal(ruleFor("/images/%ZZ"), null); // undecodable: the proxy answers 400
  assert.equal(ruleFor("/a%00b"), null);
  assert.equal(normalizePath("/a\\b"), null);
});

test("policy: /_next/image is public only for the brand images", () => {
  assert.equal(rule("/_next/image", "url=%2Fimages%2Flogo-new.png&w=64&q=75"), "public");
  for (const u of ["/thumbnails/room2_v9.jpg", "/api/scans", "/scans/x/plan.png", "//evil.com/images/a.png", "https://evil.com/images/a.png", "/images/../scans/x.png", "/images/%2e%2e/scans/x.png", ""]) {
    assert.equal(rule("/_next/image", `url=${encodeURIComponent(u)}&w=64&q=75`), "user", u);
  }
  assert.equal(rule("/_next/image", ""), "user");
});

test("policy: the Next dev overlay is public only in development", () => {
  assert.equal(rule("/__nextjs_original-stack-frames", "", true), "public");
  assert.equal(rule("/__nextjs_original-stack-frames", "", false), "user");
});

test("policy: rule ids are unique, role check", () => {
  assert.equal(new Set(RULES.map((r) => r.id)).size, RULES.length);
  assert.equal(roleAllows("public", null), true);
  assert.equal(roleAllows("user", null), false);
  assert.equal(roleAllows("user", "viewer"), true);
  assert.equal(roleAllows("admin", "viewer"), false);
  assert.equal(roleAllows("admin", "admin"), true);
});
