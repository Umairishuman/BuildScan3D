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
| W4 | Honest sign-in page: no fake compliance badges; says there are no accounts and that published scans are public | **added 2026-11-28** |
| W5 | The plan-image API never builds a path from the URL: only folders that are listed bundles are served (`api/scans/[folder]/plan/route.ts`) | in place (2026-11-19) |
| W6 | The bucket address (`SCANS_BASE_URL`) and local folder listing stay on the server (`remoteBundles.ts`, `scanBundles.ts` are server-only); no secret reaches the browser | in place |
| W7 | Real user accounts (sign-in, per-project access) | **proposed**, not in scope for the FYP prototype (OD-20) |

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
| 2026-11-28 | Server has no authentication; `/config` and `/reprocess` exposed on the LAN | `server/main.py` | open: S1 – S4 for Umair (OD-20) |
| 2026-11-28 | `torch.load` without `weights_only` | `vggt_poses.py:84` | fixed (P3), not re-run |
