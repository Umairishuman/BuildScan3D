# BuildScan 3D: information security framework

2026-11-28 · written by Tayyab's agent at Tayyab's request ("establish a decent framework of information security
principles in our pipeline and apps"; D-100). What we protect, the principles every change follows, the threats per
component, and every control with its status: **in place** (with where), **added 2026-11-28** (branch
`feature/ux-security`), or **proposed** (not built; the owner decides, OD-20). Server items are Umair's area: listed
here as findings with a proposed fix, not changed.

## 1. What we protect

| Asset | Why it matters | Where it lives |
|---|---|---|
| **Recordings** (`dataset.mp4`, poses, depth, camera data) | Video of the inside of homes and sites: rooms, belongings, sometimes people. Personal data. | Phone (app folder), upload server `dataset/`, RunPod pods while processing |
| **Derived models** (splats, mesh, floor plan, fixture list) | Same rooms in 3D, plus measurements people act on | `dataset/.../work_*`, `public/scans/`, the R2 bucket (public), Vercel site |
| **Credentials** | RunPod API key (spends money), R2 write token, Android release signing key (whoever has it can ship an "update"), GitHub tokens | `.env` (gitignored), environment variables, GitHub Actions secrets |
| **Integrity of results** | A wrong measurement or a swapped model misleads a site decision | Pipeline outputs, web bundles |
| **Update channel** | The app installs APKs it downloads | GitHub Releases |
| **Compute and storage budget** | RunPod billing; R2 free tier (≤ 10 GB, D-077) | RunPod, Cloudflare |

## 2. Principles (every change follows these)

1. **Least privilege.** Each part gets only the access it needs: the app asks only for the camera (and notification /
   install permission when used), the viewer page denies camera, microphone and location, the R2 token can write only
   the bucket, components are not exported.
2. **Defence in depth.** No single control is trusted alone: e.g. the update APK is HTTPS-only *and* must carry the
   same signature as the installed app.
3. **Secure by default, fail safe.** Defaults are the safe choice (dry-run processing mode, no publishing without a
   command, a publish over the storage cap is refused); errors stop the step instead of continuing with bad data.
4. **No secrets in code or git.** Keys come from `.env` or the environment, never from source; CI rejects key files and
   obvious secrets; secrets are never printed or returned by an API (the server reports only "key set: yes/no").
5. **Data minimisation and consent (privacy).** Record only the room being scanned, with the occupant's permission;
   keep recordings only as long as the project needs them; publish a scan only with the owner's consent, knowing that
   **published = public to anyone with the link**.
6. **Validate every input that crosses a trust boundary.** Uploaded files, file names, URLs and ids are checked
   before they are used to build paths or commands; no `shell=True`, no string-built commands.
7. **Integrity of software.** Dependencies pinned (lock files, exact versions); model weights loaded without
   executing code (`weights_only=True`); licences checked before use (D-098); release APKs signed by CI only.
8. **Honest claims.** The product never claims security it does not have (the sign-in page used to show "256-bit
   encrypted" and "SOC 2 compliant"; removed 2026-11-28).
9. **Record it.** Security decisions go in DECISIONS.md like any other; incidents and findings in this file (§7).

## 3. Data flow and trust boundaries

```
 Phone app ──(1) USB cable: adb reverse → http://127.0.0.1:8000 ──┐
           └─(2) Wi-Fi: plain HTTP to the PC's LAN address ───────┤
                                                                  ▼
                                    Upload server (FastAPI, PC)  ──(3) SSH / RunPod API──▶ GPU (RunPod or remote)
                                         │ dataset/                                        │
                                         ▼                                                 ▼
                                    Pipeline (run_full.sh / run_v8.py) ──▶ web bundle (scan.json, .spz, mesh.glb)
                                                                                │
                                         (4) publish_scan.py (R2 token) ────────┤
                                                                                ▼
                                    R2 bucket (public read) ──(5) HTTPS──▶ Web viewer (Vercel / next start)
 GitHub Releases ──(6) HTTPS──▶ Phone app (update check + APK download)
```

Trust boundaries: (1) and (2) phone → server: anyone on the same network can reach the server; (3) server → paid
compute; (4) PC → public internet; (5) public bucket → any browser; (6) internet → the phone's installer.

## 4. Threats (STRIDE) per component

| Component | Main threats | Controls (section 5) |
|---|---|---|
| Phone app | Tampered update APK (T), interception of the update (I), other apps reading recordings (I), accidental loss of a recording (D) | A1 – A7 |
| Phone → server link | Sniffing the recording on Wi-Fi (I), a fake server on the LAN receiving recordings (S) | A2, S1, S2 (proposed), USB route |
| Upload server | Anyone on the LAN uploading, cancelling, reprocessing or changing config (S, T, E); spending the RunPod key (E); disk filled by huge uploads (D); path tricks in names (T) | S1 – S8 (proposed), existing key masking |
| Pipeline | Malicious model files executing code (T, E); leaked keys in logs or git (I); wrong results shipped silently (T) | P1 – P6 |
| R2 bucket / publishing | Publishing a private room by mistake (I); cost overrun (D) | P4, P5, PR1 – PR3 |
| Web viewer | Script injection / third-party script abuse (T, I), clickjacking (T), sniffing content types (T), misleading security claims | W1 – W6 |
| CI / CD | Secrets committed (I), unsigned or wrongly signed APK released (T) | C1 – C3 |

S = spoofing, T = tampering, R = repudiation, I = information disclosure, D = denial of service, E = elevation of privilege.

## 5. Controls

### Web viewer (`prototype/web-ui`)

| ID | Control | Status |
|---|---|---|
| W1 | Content-Security-Policy: scripts only from the site (+ inline hydration, WebAssembly and blob/data workers that Spark needs), fetches only to the site and https hosts, no plugins, `base-uri` and `form-action` self (`next.config.ts`) | **added 2026-11-28**; checked: sign-in, demo scene and a published scan load with the policy enforced, no violations (headless Chrome) |
| W2 | No framing by other sites: `frame-ancestors 'none'` + `X-Frame-Options: DENY` (clickjacking) | **added 2026-11-28** |
| W3 | `X-Content-Type-Options: nosniff`, `Referrer-Policy: strict-origin-when-cross-origin`, `Permissions-Policy` denying camera / microphone / location / payment / USB, `X-Powered-By` off | **added 2026-11-28** |
| W4 | Honest sign-in page: no fake compliance badges. 2026-12-03: the page now says accounts are issued by the project team and that files in the online storage can still be opened by anyone with their exact address | **added 2026-11-28**, text updated 2026-12-03 |
| W5 | The plan-image API never builds a path from the URL: only folders that are listed bundles are served (`api/scans/[folder]/plan/route.ts`) | in place (2026-11-19) |
| W6 | The bucket address (`SCANS_BASE_URL`) and local folder listing stay on the server (`remoteBundles.ts`, `scanBundles.ts` are server-only); no secret reaches the browser | in place |
| W7 | Real user accounts (sign-in, roles, protected pages and API routes): signed httpOnly session cookie, scrypt passwords from the environment, rule table with default deny (§8). Per-project / per-owner access is **not** built (Tier 2) | **added 2026-12-03** (`feature/web-auth`, not merged; Tier 1); per-owner access proposed |

### Phone app (`android/`)

| ID | Control | Status |
|---|---|---|
| A1 | Only the launcher activity is exported; the FileProvider is not exported and shares only the `updates/` folder | in place (`AndroidManifest.xml`, `res/xml/update_paths.xml`) |
| A2 | Network security config: GitHub (update check, APK) HTTPS-only; only system certificate authorities trusted; plain HTTP kept only because the PC server has no certificate (any LAN IP or the USB cable's 127.0.0.1) | **added 2026-11-28** (`res/xml/network_security_config.xml`; replaces `usesCleartextTraffic`) |
| A3 | `allowBackup="false"`: recordings and settings are not copied into cloud backups | in place |
| A4 | Updates must be signed with the same private release key (Android refuses an update with another signature); CI signs with the key from GitHub secrets and checks the signer (`cd.yml`, `check_apk.py`, D-059) | in place |
| A5 | Recordings in the app's own folder (`getExternalFilesDir`), not shared storage: other apps cannot read them on Android 10+ (still reachable over USB with the phone unlocked) | in place |
| A6 | Permissions: camera at use; install-packages only when the user starts an update; no location, contacts or storage permission | in place |
| A7 | Delete asks for confirmation ("This cannot be undone"); a double tap no longer starts and stops a recording | in place / **added 2026-11-28** |
| A8 | Shared upload token sent with every upload (header), entered once in the Server tab | **proposed** (needs S1) |

### Upload server (`server/`, Umair's area: findings, not changed)

| ID | Finding (2026-11-28, `server/main.py` on `master`) | Risk | Proposed fix |
|---|---|---|---|
| S1 | No authentication on any endpoint; the server listens on `0.0.0.0:8000` | Anyone on the same Wi-Fi can upload, list datasets, read logs, cancel, reprocess and download | Optional shared token (`BUILDSCAN_TOKEN` env): when set, every route except `/health` needs header `X-BuildScan-Token`; the app stores it (A8) |
| S2 | `POST /config` changes the processing mode, the remote SSH host / user and the RunPod API key, unauthenticated | A LAN visitor can point "remote" processing at their own host (recordings are then sent there) or run jobs on the stored RunPod key | Accept `/config` only from 127.0.0.1 (the PC itself), or only with the token |
| S3 | `POST /reprocess` joins the form field `dataset_name` onto the dataset folder without checking it (`DATASET_ROOT / dataset_name`) | `../` names reach folders outside `dataset/` that contain a `dataset.mp4` | Accept only names matching `^[A-Za-z0-9_.-]+$` that resolve inside `DATASET_ROOT` |
| S4 | No upload size limit; `depth.zip` unpacked with no size or file-count check | Disk filled by one upload (denial of service); zip bomb | Size cap per file (e.g. from the longest real recording, measured first) and a total-uncompressed check before unpacking. `shutil.unpack_archive` already skips absolute paths and `..` entries |
| S5 | The discovery service answers any UDP broadcast on the LAN | Reveals that a BuildScan server runs here (low) | Acceptable on a private LAN; document; off by env when not needed |
| S6 | Plain HTTP on Wi-Fi | Recordings readable by others on an open network | Prefer the USB route (`adb reverse`, never leaves the cable); on Wi-Fi only a WPA2/3 network or the PC's own hotspot |
| S7 | RunPod key masked in `GET /config` (`runpod_api_key_set` only) | none: good practice | keep |
| S8 | Job ids derived from dataset names (`scan_numbers.job_id_of`) | Guessable ids for `/status`, `/logs`, `/download` (matters only once S1 exists) | Covered by S1 |

**Update 2026-12-01:** S1 - S4 are implemented by Umair (D-111, `feature/server-token`, merged on `feature/integration`),
18 unit tests. Seen while reading the code, not changed (Umair's area): (a) with no `BUILDSCAN_UPLOAD_TOKEN` the server still
accepts everyone and only warns at start-up; (b) `depth.zip` is unpacked by `shutil.unpack_archive` without a limit on the
unpacked size or file count (the zip-bomb part of S4). The app side (A8) is on `feature/app-pathfinding`, not tested on a phone.

### Pipeline (`src/arcore3dgs`, `scripts/`)

| ID | Control | Status |
|---|---|---|
| P1 | Secrets only in `.env` / environment (R2 keys read by `publish_scan.py`, RunPod key by the server); `.env` and `.env.*` gitignored | in place |
| P2 | No shell-built commands: every subprocess call uses an argument list; a 2026-11-28 search of `src/`, `server/`, `scripts/` found no `shell=True` (one `os.system("cls")` with a constant in `scripts/jobs.py`) | in place (checked) |
| P3 | Model weights loaded without running code: `torch.load(..., weights_only=True)` in `vggt_chunk.py` and `vggt_poses.py` (the latter added 2026-11-28; not re-run since: VGGT is not in the current recipe) | in place / **added 2026-11-28** |
| P4 | Storage cap: `publish_scan.py` refuses a publish that would take the bucket past 9.5 GB (D-077) | in place |
| P5 | Licences checked before a model or library is used in the product (D-098); ALIKED / LightGlue (OD-17) still to check | in place as a rule; one check open |
| P6 | Dependencies pinned: `package-lock.json` (`npm ci`), exact Spark version, Python envs from `envs/` | in place |

### Privacy

| ID | Control | Status |
|---|---|---|
| PR1 | Record only with the occupant's / site owner's permission; avoid filming people; capture protocol says so | **proposed** (one line in the capture protocol and the app's first-run text) |
| PR2 | Publish to the public bucket only with the owner's consent; published = public | **proposed** as a rule; W4 tells viewers |
| PR3 | Retention: recordings older than the project are archived off the PC (2026-11-26 clean-up moved old datasets to G:) and deleted from the phone after upload | partly (manual) |

### CI / CD

| ID | Control | Status |
|---|---|---|
| C1 | Repo hygiene job: rejects key files (`*.pem`, `*.key`, `.env`), datasets, checkpoints, files over 10 MB, and obvious secrets in tracked files (`ci.yml`) | in place |
| C2 | Release APK signed in CI with the private key from GitHub secrets; signer printed and checked (`cd.yml`) | in place (D-059) |
| C3 | Dependency vulnerability scan (`npm audit --omit=dev`, `pip-audit`) as an informational CI step | **proposed** |

## 6. Checklist for every pull request

- [ ] No key, token, password or `.env` in the diff; new settings read from the environment.
- [ ] Every new input from outside (upload, form field, URL, file name) is validated before use; no paths or
      commands built from it unchecked.
- [ ] New network calls use HTTPS unless they go to our own LAN server.
- [ ] New third-party code or model: exact version, licence checked (D-098), weights loaded without code execution (`weights_only=True`).
- [ ] Anything that publishes data says where it goes and who can see it.
- [ ] No new claim in the UI that the product cannot back up.

## 7. Findings log

| Date | Finding | Where | Status |
|---|---|---|---|
| 2026-11-28 | Fake "256-bit encrypted" / "SOC 2 compliant" badges on the sign-in page | `src/app/page.tsx` | fixed (W4) |
| 2026-11-28 | No security headers on the web app | `next.config.ts` | fixed (W1 – W3) |
| 2026-11-28 | App allowed plain HTTP to every host, including the update download | `AndroidManifest.xml` | fixed (A2) |
| 2026-11-28 | Server has no authentication; `/config` and `/reprocess` exposed on the LAN | `server/main.py` | S1 – S4 implemented by Umair (D-111); the token is still optional, see Tier 3 in §8.9 |
| 2026-11-28 | `torch.load` without `weights_only` | `vggt_poses.py:84` | fixed (P3), not re-run |
| 2026-12-03 | Website sign-in was fake: any details opened the dashboard, no session, no roles, every page / API route / scan file open | `src/app/page.tsx`, no proxy | fixed for the web UI (W7, §8); the bucket stays public (Tier 2), the upload server is Tier 3 |
| 2026-12-03 | `?next=` accepted encoded control characters and `%2F%2F` (a harmless on-site path, not an off-site redirect) | `src/lib/auth/redirect.ts` | fixed, unit-tested |
| 2026-12-03 | `X-Forwarded-Host` was believed without a trusted proxy: a non-browser client could pair a forged `Origin` with a forged `X-Forwarded-Host` and pass the origin check (a CSRF victim's browser cannot set that header) | `src/lib/auth/server.ts` | fixed (believed only with `AUTH_TRUST_PROXY=1` / on Vercel), checked by the attack pass |
| 2026-12-03 | Next's image optimiser fetches the source file itself, without the session cookie: card pictures from `/api/scans/<f>/plan` and `/thumbnails/*` answered 400 for signed-in users (not a leak: signed out they are 401) | `src/components/ScanThumbnail.tsx` | fixed (those pictures load directly, not through the optimiser) |

## 8. Web sign-in and route authorization (Tier 1)

2026-12-03 · Zaid's agent, branch `feature/web-auth` (from `origin/master` c725b81), **not merged, not pushed, not deployed**.
Scope: `prototype/web-ui` only. The bucket and the upload server are not touched (§8.9). The choices below (own code,
two roles, 8 hours, accounts in the environment) are the agent's defaults while the team decides; they are listed in
§8.8 and none is recorded in DECISIONS.md yet.

### 8.1 Set-up (nobody can sign in until this is done: fail closed)

The tool reads a `.ts` file directly: Node 22.18+ runs it as below; on Node 22.6 - 22.17 write
`node --experimental-strip-types scripts/hash-password.mjs ...` (without the flag: `ERR_UNKNOWN_FILE_EXTENSION`, seen on
Node 22.15.1 on 2026-12-08). The two warnings it then prints can be ignored.

1. `node scripts/hash-password.mjs --secret` prints a session secret (48 random bytes). Put it in `AUTH_SESSION_SECRET`.
2. `node scripts/hash-password.mjs --entry someone@example.com admin` asks for the password (hidden, 12 - 256 characters;
   never on the command line) and prints `e-mail:role:hash`. Join entries with `;` into `AUTH_USERS`.
3. Put both in `prototype/web-ui/.env.local` (gitignored; template with placeholders: `.env.example`) or, on Vercel, in
   the project's environment variables. Restart the server.
4. Without a secret of at least 32 characters or without a valid account, every protected route answers 503 and sign-in is
   refused; there is no built-in or default login. A malformed `AUTH_USERS` entry is skipped and named in the server log.

Optional: `AUTH_SESSION_HOURS` (1 - 72, default 8), `AUTH_SESSION_EPOCH` (raise it to sign everybody out),
`AUTH_TRUST_PROXY=1` (behind your own reverse proxy: believe `X-Forwarded-For` / `-Host`; Vercel counts as trusted),
`AUTH_COOKIE_SECURE=0` (only to test a production build over plain http on a LAN: browsers do not store a Secure cookie
from `http://<LAN address>`; ignored on Vercel).

### 8.2 Authentication flow

```
 browser                         proxy.ts (every request)                    route handlers
 GET /viewer/x ──────────────▶  rule = user; no valid cookie ──▶ 307 /?next=/viewer/x
 sign-in form: POST /api/auth/login {email, password, next}
        (JSON, Origin must be this site) ───────────────────────▶ rate limit (client + account), scrypt check
                                                                   (always runs scrypt, dummy hash for unknown accounts)
        ◀── 200 {redirect: safeNext(next)} + Set-Cookie: __Host-bs_session=v1.<payload>.<HMAC>; HttpOnly; Secure; SameSite=Lax
 GET /viewer/x (cookie) ─────▶  HMAC ok, not expired, not revoked, epoch ok, account still in AUTH_USERS,
                                role taken from the account table, rule allows it ──▶ page / API / file
 POST /api/auth/logout ──────▶  same-origin check; session id revoked; cookie cleared (Max-Age=0)
```

Cookie: name `__Host-bs_session` in production (browser-enforced Secure, `Path=/`, no `Domain`), `bs_session` under
`next dev`; `HttpOnly`; `Secure` in production; `SameSite=Lax` (Strict would drop the session on a link from another
site); lifetime 8 h absolute, no sliding renewal. Value: `v1.<base64url JSON>.<base64url HMAC-SHA256>` over
`v1|<payload>` with `AUTH_SESSION_SECRET`; the JSON holds account, role, issued / expires times, a random session id
and the epoch. Signed, not encrypted (nothing secret in it). The role in the cookie is **not trusted**: it is read
again from `AUTH_USERS` on every request, so a changed role or a removed account applies at once.
Passwords: Node `crypto.scrypt`, N = 2^15, r = 8, p = 1, 16-byte random salt per password, Unicode NFKC, 256-character
limit; stored as `scrypt.15.8.1.<salt>.<hash>`; compared with `timingSafeEqual`.

### 8.3 Authorization: the rule for every route

Source of truth: `src/lib/auth/policy.ts` (`RULES`, first match wins, **anything not listed needs a signed-in user**).
Paths are normalised before matching (percent-decoding twice, `//`, `.` / `..`, trailing slash), public rules match the
exact text, the others ignore case. `proxy.ts` runs on every request except `/_next/static/*` (built JS / CSS) and the dev
hot-reload socket. API routes under `/api/auth/*` check again themselves; pages rely on the proxy and load their data
through API routes that the proxy also guards.

| Route | Rule | Notes |
|---|---|---|
| `/` (sign-in page) | public | A signed-in user is redirected on to `?next=` or `/dashboard` |
| `POST /api/auth/login` | public | Same-origin, JSON only, 4 KB, rate-limited; GET gives 405 |
| `POST /api/auth/logout` | public | Idempotent: clears whatever cookie it is sent and revokes that session; same-origin |
| `GET /api/auth/session` | any signed-in user | Account, role, expiry (the screen uses it to hide buttons) |
| `/images/*`, `/favicon.ico` | public | Logo and sign-in picture, needed before sign-in |
| `/_next/image?url=/images/…` | public | Image optimiser, only for those brand images |
| `/_next/image` with any other `url` | any signed-in user | (the optimiser cannot fetch protected files itself, see §7 findings) |
| `/_next/static/*` | public (outside the proxy) | Built JS / CSS; contains the demo data of `mockData.ts`, no scan data |
| `/__nextjs*`, `/_next/webpack-hmr` | public **in `next dev` only** | Dev error overlay; absent in a production build |
| `/projects/new` (and below) | **admin** | Create a project / upload plans |
| `/dashboard`, `/projects`, `/viewer/*`, `/floorplan/*`, `/workspace/*` | any signed-in user | Pages |
| `/api/scans`, `/api/scans/<folder>/plan`, `/api/local` | any signed-in user | Scan list, plan images, local file list |
| `/scans/*`, `/splats/*`, `/thumbnails/*`, `/floorplans/*` | any signed-in user | Scan bundles and pictures served from `public/` (local PC / `next start`) |
| everything else (`/file.svg`, unknown API routes, …) | any signed-in user | Default deny |

Roles: **admin** = everything a viewer can, plus `/projects/new` (the "New Project" button is hidden for viewers; the
server refuses the page with 403). **viewer** = read-only. Answers: no session → pages redirect to `/?next=<path>`,
everything else 401 JSON; wrong role → 403.

### 8.4 Controls added (W7 and below)

| ID | Control | Where |
|---|---|---|
| W8 | Signed, `httpOnly`, `Secure`, `SameSite=Lax`, `__Host-` session cookie; 8 h; role re-read from the account table; epoch for sign-out-all | `lib/auth/session.ts`, `server.ts` |
| W9 | scrypt password hashes in the environment, constant-time comparison, same work for unknown accounts, hidden-input hashing CLI, no password in argv / logs / responses | `lib/auth/password.ts`, `scripts/hash-password.mjs`, `api/auth/login` |
| W10 | Gate on every request with a rule table and default deny; encoding / case / dot-segment tricks normalised | `proxy.ts`, `lib/auth/policy.ts` |
| W11 | CSRF: every state-changing request needs a same-origin `Origin` (else `Referer` / `Sec-Fetch-Site`), JSON bodies on the auth routes, `SameSite=Lax`; forwarded host believed only behind a trusted proxy | `proxy.ts`, `lib/auth/csrf.ts`, `server.ts` |
| W12 | Login rate limit: 5 failures per account name and 10 per client address in 15 minutes, then 429 with `Retry-After`; a right password does not unlock a limited key; failures are counted for unknown names too | `lib/auth/rateLimit.ts`, `api/auth/login` |
| W13 | Safe redirect after sign-in: only an on-site path, never `//`, `\`, a scheme, a control character, `/api/*`, `/_next*` or the sign-in page | `lib/auth/redirect.ts` |
| W14 | Logout clears the cookie and revokes the session id (per server process, see limits) | `api/auth/logout`, `server.ts` |
| W15 | Fail closed: no secret / no valid account → 503, never a default login; no credentials in the repo or in the code of the page. **Testing exception (2026-12-03, Zaid):** `NEXT_PUBLIC_LOGIN_PREFILL_EMAIL` / `_PASSWORD` in the gitignored `.env.local` fill the sign-in form for quick logins; they are public build-time values, so they must stay unset on Vercel or any shared site | `server.ts`, `proxy.ts`, `src/app/page.tsx` |

### 8.5 Tests run (2026-12-03, this PC, Windows, Node 25.8.0, Next 16.3.4)

| Test | Result |
|---|---|
| `node --test tests/auth.test.mjs tests/adaptiveBudget.test.mjs` | 37 pass, 0 fail (24 are the new auth unit tests: passwords, cookie tampering / expiry / wrong types, account parsing, redirect list, CSRF matrix, limiter, route-rule matrix incl. encoding tricks) |
| `tests/auth_attack.mjs` against `next dev` (client address per phase via `AUTH_TRUST_PROXY=1`, brute-force phase on) | 175 passed, 0 failed |
| the same against `next build` + `next start` (cookie flags `Secure` + `__Host-`, no trusted proxy, no brute-force phase) | 171 passed, 0 failed |
| headless Chrome, production build, 127.0.0.1: sign in, `?next=` landing, wrong password, httpOnly cookie, viewer renders the whole scan with no failed request or console error, scan list (9 scans), New Project / dropzone as admin, sign out, viewer role sees no New Project and gets the 403 page | 22 checks, all passed; screenshots only in the agent's scratch folder |
| `npx tsc --noEmit` | silent |
| `npx next build` | ok (adds `ƒ Proxy (Middleware)` and three `ƒ /api/auth/*` routes) |
| `npx eslint src --max-warnings=0` | 0 errors, 1 warning that is also on `master` (`ExportModal.tsx:29`, unused `filename`), so the command exits non-zero as before; no new warning |

What the attack pass covers: every page / API route / scan file / image-optimiser URL without a cookie (redirect or 401);
16 path tricks (`%6E`, `//`, `..`, case, `%2e%2e`, trailing slash, NUL); `x-middleware-subrequest` bypass headers (6 forms);
forged cookies (garbage, 8 KB, "alg none", edited role with the old signature, flipped signature, wrong / empty / placeholder
secrets) and, with the real secret, **validly signed** tokens that must still fail (expired, issued in the future, account not in
`AUTH_USERS`, old epoch, role `root`, `exp` as text) plus a viewer account signed as `admin` (the server answers `viewer`);
role escalation (9 encodings of `/projects/new` as viewer, role / user headers, a role field in the login body); open redirect
(16 `next` values on login, 4 on the signed-in sign-in page, 4 on signed-out paths); CSRF (no / foreign / `null` / look-alike
Origin, `Sec-Fetch-Site: cross-site`, form and `text/plain` bodies, logout from another origin, a foreign POST to another route with
a valid cookie); cookie flags in dev and production; password handling (generic message, identical answer for unknown and wrong,
fastest of two timings 80 ms vs 78 ms on the dev server, no password / hash in any response, body-size and type limits, password in the URL refused);
logout invalidation (old cookie refused on API, page and file; a second session of the account unaffected); brute force (5
failures then 429 with `Retry-After: 900`, a right password refused while locked, lock holds from another client address,
spraying 14 names from one client stops at 10, another client unaffected).
Not covered: a real phone, Safari / Firefox, a deployment on Vercel, load, a penetration test by a third party.

### 8.6 Found by the tests and fixed (details in §7)

`?next=` with encoded control characters / `%2F%2F`; `X-Forwarded-Host` believed without a proxy; card pictures through
Next's image optimiser broken for signed-in users. Nothing else failed: no cookie forgery, role escalation, redirect, CSRF or
logout replay got through.

### 8.7 Known limits (not fixed; do not claim more than this)

- **The R2 bucket is still public-read.** Anyone who has a file's exact address can fetch it without signing in; the
  sign-in only protects the website (pages, listings, files served by this app). Tier 2.
- **Published scans: the list is behind the sign-in, the files are not** (same reason). Local scan files in `public/scans/` are behind it.
- **Revocation and rate limits are in memory, per server process.** On Vercel (several warm instances, proxy and routes possibly in
  separate runtimes) a logout may not invalidate a copied cookie until it expires (8 h), and the limits are per instance. To end every
  session at once: raise `AUTH_SESSION_EPOCH` or change `AUTH_SESSION_SECRET` and redeploy. Not tested on Vercel.
- **Without a trusted proxy header all clients share one rate-limit bucket** (a route handler cannot see the socket address):
  10 failed sign-ins from anywhere block the sign-in for everybody for 15 minutes. With `AUTH_TRUST_PROXY=1` / on Vercel the
  client address comes from `X-Forwarded-For`; behind a proxy that does not overwrite that header the first entry can be forged.
- **Account lock-out is a denial of service**: 5 bad attempts on a known e-mail lock that account for 15 minutes.
- Accounts and password hashes live in environment variables: anyone who can read the environment can try to crack the hashes
  offline (scrypt N = 2^15 slows that down, a weak password still falls). No password reset, no change-password page, no MFA,
  no audit trail beyond the server log lines (`[auth] sign-in / failed sign-in / blocked`, with role and client address, never a
  password or an e-mail).
- Pages are guarded by the proxy only (they are client components; their data comes from the guarded API routes). The
  built JS in `/_next/static` is public and contains the demo data of `mockData.ts`.
- `Cache-Control` of files in `public/` is not changed, so a shared cache in front of a deployment could keep a protected file.
- A Secure cookie is not stored over plain http except on localhost: a production build opened by LAN address needs `AUTH_COOKIE_SECURE=0`
  (sign-in then appears to work and the page bounces back to the sign-in form).
- `next dev` writes request URLs to its console; the sign-in uses POST, so no password is in a URL unless someone types it there.
- Not checked: a real phone, other browsers, Vercel, behaviour under load.

### 8.8 Choices for the team (agent's defaults, to be decided and recorded in DECISIONS.md by Zaid)

| Choice | Default used | Alternatives | Agent's recommendation |
|---|---|---|---|
| Cookie / session code | Own code, Node `crypto` only (about 60 lines, unit-tested) | `jose` or `iron-session` (a dependency; encrypted cookies, key rotation), Auth.js (accounts, providers; heavier, needs a store) | Own code for the FYP (no new dependency, small enough to read in a viva); revisit if accounts move to a database |
| Role model | `admin` and `viewer`, set per account in `AUTH_USERS` | one role; per-account list of scan folders / owners (needed by Tier 2) | Keep two roles now; add an owner / folder field to `AUTH_USERS` when Tier 2 starts |
| Session lifetime | 8 h absolute, configurable 1 - 72 h | 30 min idle with sliding renewal; 7 days | 8 h (a working day, no silent renewal); shorter for a public deployment |
| Where accounts live | Environment variables, hashed | a JSON file outside the repo; a database (Vercel Postgres / KV) | Environment for the FYP; a database only if users need to change passwords themselves |
| Cookie `SameSite` | Lax | Strict | Lax (Strict logs the user out on links from other sites); CSRF is covered by the origin check as well |
| Login limits | 5 per account + 10 per client / 15 min, 429 | CAPTCHA, longer lock, per-account only | Keep; accept the lock-out DoS for a prototype |
| Revocation | In-memory session-id list + epoch / secret rotation | a shared store (KV / database) | In-memory for now; shared store only when deployed on several instances |

### 8.9 Future work

**Tier 2 (starts only when the team says so):** make the R2 bucket private and serve scans by short-lived signed URLs from an
authorised route; limit scans per owner through the `scans/<owner>/` prefix (an owner field per account).
**Tier 3 (out of scope here):** make `BUILDSCAN_UPLOAD_TOKEN` mandatory on `server/main.py` (today it only warns, D-111), protect the
server's read endpoints (`/status`, `/jobs`, `/logs`, `/datasets`, `/download`), rate-limit the server, and a token field in the
Android app (no Android SDK on this machine). Also open: password reset / change page, MFA, a shared session store, audit log, `npm audit` in CI (C3).
