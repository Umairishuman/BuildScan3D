# BuildScan 3D — Build Status & Handoff

**Single source of truth for what is built, what is next, and what has already been decided.**
Last updated: 2026-12-03 (real sign-in / sign-out, roles and route authorization, Tier 1; branch `feature/web-auth`, not pushed, not merged; repo docs/SECURITY.md §8); before that 2026-12-02 (see the lines below)

Last updated: 2026-12-01 night (level of detail and an adaptive splat budget in the scan viewer, opt-in `?lod=`, branch `feature/viewer-lod`, R-166, not merged); before that 2026-11-28 (usability and security pass on the viewer, branch `feature/ux-security`: load progress, recoverable errors, keyboard shortcuts and Controls panel, phone layout, accessibility, security headers, honest sign-in; repo docs/HCI.md, docs/SECURITY.md); before that 2026-11-26 (viewer lag on heavy scans fixed, branch `fix/viewer-perf`); before that 2026-11-25 (full-window 3D viewer with floating controls, D10; placeholders removed from real scans) on `feature/viewer-ui`; before that 2026-11-23 (`scan-009-poseopt`: R-122, loop-closed cameras refined during training, all frames, added to the project list); before that 2026-11-22 (`scan-009-loops`: R-099, scan_009 with the camera-path loops closed, trained on all frames, added to the project list); before that 2026-11-21 (`scan-009-depthfill`: R-092, scan_009 with filled depth priors and path pruning, added to the project list); before that 2026-11-20 (`scan-009-tracks`: R-081, scan_009 with the track-corrected camera path, added to the project list); before that 2026-11-19 (`scan-009-loop`: R-071, the loop-closed scan_009 model, added to the project list) Merged with `master` the same day; before that: 2026-11-19 (published scans from the R2 bucket listed for the Vercel site, D-076; earlier: wall-gap openings and no-roof / open-outline flags shown; earlier the same day: every scan bundle listed in the Projects tab); merged with `master`: 2026-11-15 (real models in the project list: bedroom, lecture hall, scan 009 + its pose-free model, newRoom v9e2e / v6 / v3; local-only files)

Last updated: 2026-11-30 night (Dashboard demo panels replaced by real scan data on the deployed site, D-110, PR #47 `fix/dashboard-real-data`, not merged); before that 2026-11-25 (`scan-009-dense` R-128 and three more scan_009 models added to the project list; same day: full-window 3D viewer with floating controls, D10; placeholders removed from real scans) on `feature/viewer-ui`; before that 2026-11-23 (`scan-009-poseopt`: R-122, loop-closed cameras refined during training, all frames, added to the project list); before that 2026-11-22 (`scan-009-loops`: R-099, scan_009 with the camera-path loops closed, trained on all frames, added to the project list); before that 2026-11-21 (`scan-009-depthfill`: R-092, scan_009 with filled depth priors and path pruning, added to the project list); before that 2026-11-20 (`scan-009-tracks`: R-081, scan_009 with the track-corrected camera path, added to the project list); before that 2026-11-19 (`scan-009-loop`: R-071, the loop-closed scan_009 model, added to the project list) Merged with `master` the same day; before that: 2026-11-19 (published scans from the R2 bucket listed for the Vercel site, D-076; earlier: wall-gap openings and no-roof / open-outline flags shown; earlier the same day: every scan bundle listed in the Projects tab); merged with `master`: 2026-11-15 (real models in the project list: bedroom, lecture hall, scan 009 + its pose-free model, newRoom v9e2e / v6 / v3; local-only files)

Last updated: 2026-11-30 (measurements are now visible on the scan: markers, line, label, live preview, return-to-view from the side panel; branch `feature/measure-markers`, Zaid's ask); before that: 2026-11-25 (`scan-009-dense` R-128 and three more scan_009 models added to the project list; same day: full-window 3D viewer with floating controls, D10; placeholders removed from real scans) on `feature/viewer-ui`; before that 2026-11-23 (`scan-009-poseopt`: R-122, loop-closed cameras refined during training, all frames, added to the project list); before that 2026-11-22 (`scan-009-loops`: R-099, scan_009 with the camera-path loops closed, trained on all frames, added to the project list); before that 2026-11-21 (`scan-009-depthfill`: R-092, scan_009 with filled depth priors and path pruning, added to the project list); before that 2026-11-20 (`scan-009-tracks`: R-081, scan_009 with the track-corrected camera path, added to the project list); before that 2026-11-19 (`scan-009-loop`: R-071, the loop-closed scan_009 model, added to the project list) Merged with `master` the same day; before that: 2026-11-19 (published scans from the R2 bucket listed for the Vercel site, D-076; earlier: wall-gap openings and no-roof / open-outline flags shown; earlier the same day: every scan bundle listed in the Projects tab); merged with `master`: 2026-11-15 (real models in the project list: bedroom, lecture hall, scan 009 + its pose-free model, newRoom v9e2e / v6 / v3; local-only files)


---

## 0. How to use this file

**At the start of a session:** read this file before touching code. Sections 2 (Locked
Decisions) and 5 (Next Steps) are the important ones — Section 2 exists specifically to stop
you re-litigating choices the user has already made.

**At the end of every step:** update this file before you consider the step finished.
Specifically:

1. Move the completed step from §5 (Next Steps) to §4 (Completed).
2. Record the actual files created/modified, and the verification output you got.
3. Add anything new to §6 (Known Issues) or §2 (Locked Decisions) if the user made a call.
4. Bump "Last updated" at the top and add a line to §8 (Changelog).

**Working agreement with the user (standing):**

- Build **strictly one component at a time**. Do not batch screens.
- **Never invent missing files or assets.** If something referenced does not exist, stop and
  ask. This has already caught a missing floor-plan asset once.
- Review existing code first and **match and elevate** the established design system rather
  than introducing a parallel one.
- Verify before reporting done: typecheck, build, and lint must all pass.

---

## 1. Project coordinates

| Item | Value |
|---|---|
| App root | `d:\FYP\prototype\web-ui` |
| Spec | `d:\FYP\prototype\POC_requirements.md` (screen map + per-screen prompts) |
| Reference design | `d:\FYP\UI designs\Web Designs-Light Themed.png` |
| Design/brand rules | `prototype/web-ui/AGENTS.md` (imported by `CLAUDE.md`) |
| Framework | Next.js 16.3.4 (App Router, Turbopack), React 19.2.8 |
| Styling | Tailwind **v4**, CSS-first — `@import "tailwindcss"` in `globals.css`. **There is no `tailwind.config`.** |
| Icons | `lucide-react` v1.41 (exports the `LucideIcon` type) |
| 3D | `three` v0.185 + `@types/three`, hand-rolled camera controls (no OrbitControls dependency) |
| Fonts | Geist + Geist Mono via `next/font/google` — **kept deliberately, see §2** |

### Verification commands

Run all three before declaring a step done:

```bash
cd d:/FYP/prototype/web-ui
npx tsc --noEmit                  # must be silent
npx next build                    # must compile + prerender
npx eslint src --max-warnings=0   # must be 0 ERRORS (4 known warnings, see §6)
```

Smoke-test routes against a running dev server (`npm run dev`, port 3000):

```bash
for p in / /dashboard /viewer/sector-4-mep /viewer/does-not-exist; do
  printf "%-28s %s\n" "$p" "$(curl -s -o /dev/null -w '%{http_code}' http://localhost:3000$p)"
done
# expected: 200 200 200 404
```

> Note: Next refuses to start a second dev server for the same directory. If one is already
> running on :3000, test against it instead of starting your own.

---

## 2. Locked decisions — do not re-litigate

These were decided by the user. Several **contradict the spec and the reference PNG on
purpose.** Do not "fix" them back.

| # | Decision | Why it matters |
|---|---|---|
| D1 | **Navigation is a hamburger-triggered floating overlay**, not a persistent left rail. | The reference PNG and `POC_requirements.md` §1 both say "persistent app shell ~220px sidebar". The user overrode this. The PNG/spec are authoritative on *visual language* (colour, cards, pills, typography) but **not** on shell chrome. |
| D2 | **The 3D workspace is a light Project Detail Shell.** The old dark fullscreen HUD is retired. | `ViewerHUD.tsx` is now dead code (see §6). |
| D3 | **The 3D canvas itself is light** (`#eef3f9`), matching the reference PNG. | Required re-toning all architectural materials and the lighting rig — they were authored for a dark scene. |
| D4 | **Semantic AI layers live as a 4th tab ("Layers") in the right 320px dock**, alongside Saved/Current/Tools. | The spec never mentions where they go, but they are the Stage-4 YOLOv8 differentiator and must stay reachable. |
| D5 | **"2D" view mode is a true orthographic top-down plan**, distinct from "Top" (which stays perspective). | |
| D6 | **Keep Geist + Geist Mono.** Do **not** switch to Inter / JetBrains Mono. | The spec §1 asks for Inter + JetBrains Mono. The user explicitly declined. |
| D7 | **Floor-plan artwork is hand-authored inline SVG.** Do not scrape or download a blueprint image. | Licensing risk on an FYP submission, and SVG lets status nodes anchor to real room geometry. |
| D8 | **`/dashboard` is an Operations Overview**, not a project-workspace hero and not a project list. It shows portfolio KPIs, a featured active scan, quick actions, recent projects, an activity feed, and worker status. The full project grid lives at `/projects` (Projects nav item). | The initial "workspace hero" redesign duplicated the flow already covered by `/projects → /viewer/[id]`, leaving the landing page without genuine dashboard value. Keeps the bespoke top bar (search + four status pills) built in the previous iteration. Hamburger still opens the drawer `Sidebar` so nav is preserved. |
| D10 | **The 3D viewer fills the whole browser window; its controls float over the model** (2026-11-25, Tayyab: the navbar + breadcrumb + project bar took ~150 px above the model, "overcrowded", "way too many placeholder stuff that doesnt work"; "floating options that dont completely block the model … whatever you think is more fluid"). Top left: menu, back, name, status dot, details card; top right: icon buttons (Layers, Measure, Download, Full screen); bottom centre: one slim toolbar that dims when the mouse is idle; bottom right: coordinates + axis gizmo. Real scans show only working controls; the demo projects keep their sample tabs behind a "…" menu. | Supersedes the viewer part of D2 (the tab bar stays only for the demo projects' Overview / History / Files / Report). |
| D9 | **The featured project card on `/dashboard` uses the static hero PNG** (`/images/dashboard background.png`) as its render, small. | The reference render is a marketing-grade isometric that the WebGL scene can't match yet; the real 3D viewer stays at `/viewer/[id]`. |

---

## 3. Architecture conventions established

Follow these when adding screens.

### `AppShell` is the layout for every authenticated screen
`src/components/AppShell.tsx`. Composes Navbar + overlay Sidebar + CAD grid background +
breadcrumb strip.

```tsx
<AppShell
  variant="contained"        // "contained" = scrolling max-w-7xl page (lists/dashboards)
                             // "fluid"     = h-screen, no padding (3D canvas, floor plan)
  activeNav="projects"       // NavId — which menu entry highlights
  onSelectNav={fn}           // optional; omit and AppShell routes by href instead
  breadcrumbs={[{ label: "All Projects", href: "/dashboard" }, { label: project.name }]}
  searchQuery={q} onSearchChange={setQ}   // omit both -> search renders read-only
  onOpenRecentSite={fn}      // optional; defaults to /viewer/<id>
>
```

### Navigation config is centralised
`src/lib/navigation.ts` owns `NavId`, `NAV_ITEMS`, `RECENT_SITES`, `STATUS_DOT`.

**`NAV_ITEMS[].href` is `string | null`.** `null` means "screen not built yet" and AppShell
will not navigate, so no menu item can 404. **When you finish a screen, flip its `href` to the
real path.** Currently only `/dashboard` has a href.

### Shared pieces
- `src/components/StatusPill.tsx` — status dot + tinted pill. Use for every status badge.
- `src/lib/mockData.ts` — all fixtures. Add new fixtures here, do not inline them in components.

### 3D viewer contracts
- `SceneBuilder` owns geometry, materials and **visibility resolution**. Layer toggles and
  render mode both funnel through the private `applyState()` — this is deliberate, because both
  controls address the point cloud and split handling let them overwrite each other.
- `Canvas3D` is a `forwardRef` exposing `Canvas3DHandle` = `{ zoomIn, zoomOut, resetView, fitToScreen }`.
- Props that pointer handlers need are mirrored into refs, synced in a **`useEffect` with no dep
  array**. React 19's `react-hooks/refs` rule forbids writing refs during render — do not move
  these assignments back into the render body.

---

## 4. Completed

### Sign-in, sign-out, roles and route authorization ✅ (2026-12-03, Zaid's ask, branch `feature/web-auth` from `master` c725b81, **not pushed, not merged**)
- **Update 2026-12-03 (Zaid):** for testing the form can be prefilled from `.env.local` (`NEXT_PUBLIC_LOGIN_PREFILL_*`, see `.env.example`); not in the repo.
- **Why:** the sign-in page was fake (prefilled account, any details continued to the dashboard) and nothing was protected: no session, no roles,
  every page, API route and scan file open. Tier 1 = the website only; the R2 bucket and the upload server are not touched (docs/SECURITY.md §8.9).
- **New:** `src/proxy.ts` (Next 16 proxy, Node runtime: CSRF origin check, rule lookup, session check; pages redirect to `/?next=`, others 401, wrong role 403),
  `src/lib/auth/` (`policy.ts` rule table with default deny, `session.ts` HMAC cookie, `password.ts` scrypt, `users.ts` accounts from `AUTH_USERS`,
  `csrf.ts`, `redirect.ts`, `rateLimit.ts`, `server.ts` environment + cookie + revocation glue, `types.ts`), `src/app/api/auth/{login,logout,session}/route.ts`,
  `src/lib/useSession.ts`, `src/components/UserBadge.tsx`, `scripts/hash-password.mjs`, `.env.example`, `tests/auth.test.mjs`, `tests/auth_attack.mjs`.
  **Modified:** `src/app/page.tsx` (real form, errors, `?next=`, no prefilled credentials, new note), `Navbar.tsx`, `DashboardHome/TopBar.tsx` (account + Sign out),
  `Sidebar.tsx` (account + Sign out; it is the menu of the full-window viewer), `projects/page.tsx` (New Project only for admins), `ScanThumbnail.tsx`
  (pictures that are not `/images/*` skip Next's optimiser, which fetches without the cookie), `.gitignore` (`!.env.example`).
- **Rules:** public: `/`, `POST /api/auth/login`, `POST /api/auth/logout`, `/images/*`, `/favicon.ico`; admin: `/projects/new`; everything else any signed-in user
  (default deny). Full table: docs/SECURITY.md §8.3. Accounts / roles (`admin`, `viewer`) come from `AUTH_USERS` (scrypt hashes from `node scripts/hash-password.mjs`);
  without `AUTH_SESSION_SECRET` and a valid account every protected route answers 503. Set-up: `.env.example`, docs/SECURITY.md §8.1.
- **Verification:** `npx tsc --noEmit` silent; `npx next build` ok; `npx eslint src --max-warnings=0` 0 errors, 1 warning that is also on `master`
  (ExportModal.tsx:29); `node --test tests/auth.test.mjs tests/adaptiveBudget.test.mjs` 37 pass; `tests/auth_attack.mjs` 175 / 175 on `next dev` and 171 / 171 on the
  production build; headless Chrome on the production build, 22 checks (sign in with `?next=`, viewer renders the whole `newroom` scan with the cookie and no failed request,
  scan list of 9, admin New Project and dropzone, sign out, viewer role gets the 403 page and no New Project button).
  **Not checked:** Vercel, a real phone, Firefox / Safari, plan-image thumbnails in a browser (no `plan.png` on this PC; the plan route answers 200 with the cookie only if
  a bundle has one), the bucket (still public).


### Level of detail and adaptive splat budget in the scan viewer ✅ (2026-12-01, Zaid's feature, branch `feature/viewer-lod` from `master`, FR9 / NFR5, repo R-166 / OD-22; **opt-in, off by default (repo D-129), not merged; branch on origin**)
- **Why / what:** the proposal asks for an adaptive splat budget and viewer FPS on a mid-range device; Spark 2.3.1 can build a level-of-detail (LoD) tree at load (`SplatMesh({lod})`) and draw a budgeted subset per frame. Nothing here was tried before. Everything is switched by the page address, so one build can be measured with LoD off and on: `?lod=off|on|quality|auto`, `lodCount`, `lodScale`, `lodRender`, `lodTraverse` (default dynamic), `lodKnob` (scale | count), `lodMin`, `lodRes`, `pixelRatio`, `stats=1` (small readout of splats drawn, budget and frame time; `window.__bsStats()`, `__bsView()`, `__bsPose()` for the scripts). Without `?lod=` nothing changes.
- **New** `src/components/Viewer3D/lodConfig.ts` (parsing + Spark options; `lodRaycast: 0` while LoD is on), `adaptiveBudget.ts` (controller: from the frame times of *moving* frames, cut in proportion to how slow they are every 12 frames, grow after three fast windows, never back above 85 % of a level that was too slow), `tests/adaptiveBudget.test.mjs` (`node --test`, 9 tests, they are not part of CI). **Modified** `SplatCanvas.tsx`: LoD meshes only when on (`auto` only for scans of 1 M splats or more: the tree costs load time), `auto` steers the smallest splat size (1 - 6 px) and then the render resolution (down to half), the stats readout.
- **Measured** (repo TRAINING R-166, Intel Iris Xe, headless Chrome, 6 s drags): 2.5 M-splat scan, drag median / p95 33.3 / 66.8 ms off, 16.7 / 33.5 with `auto`, load 2.3 → 9.4 s; 1.8 M scan 33.2 / 66.7 → 16.7 / 33.5, load 2.0 → 8.7 s; scans under 0.7 M splats 16.7 ms either way (LoD stays off). Spark's dynamic tree walk halves the frame time of the standard walk at the same picture; a big budget with the standard walk is slower than no LoD; image difference against LoD off 34 - 36 dB PSNR (SSIM 0.96) at about 0.7 M drawn; offline pruning to the same splat count 22 dB.
- **Measuring:** with LoD on, Spark picks (raycasts) from a subset of at most 25,000 splats; clicks moved by up to 50 cm or missed. `lodRaycast: 0` makes picks come from the drawn splats: 10 of 12 test pairs within 0 - 9 cm of LoD off, 2 of 12 missed. Measure against tape with LoD off.
- **Verification:** `npx tsc --noEmit` silent; `npx eslint src` 0 errors, 1 known warning (ExportModal.tsx:29); `npx next build` ok; `node --test tests/adaptiveBudget.test.mjs` 9 pass; scripts `scripts/viewer_perf.mjs`, `viewer_lod_quality.mjs`, `viewer_lod_compare.py`, `viewer_lod_measure.mjs`. **Not checked:** a phone or any real Android GPU, a headed browser by eye, a second room for the picture comparison, tape, GPU memory. Note: `tsc` / `next build` rewrite the tracked `tsconfig.tsbuildinfo`; do not commit it.

### Usability and security pass ✅ (2026-11-28, Tayyab: "refining the web viewer ... in terms of usability, ensure good HCI principles" and "a decent framework of information security principles", branch `feature/ux-security`)
- **Why / what:** review against Nielsen's heuristics and WCAG 2.2 AA (repo `docs/HCI.md` §2 has every finding and
  change) and the security framework (repo `docs/SECURITY.md`, controls W1 – W6).
- **Modified** `src/components/Viewer3D/SplatCanvas.tsx`: download progress (Spark `onProgress`, MB + bar); a failed
  load explains the cause with Try again / All projects and the raw error under "Technical details" (`scan.json` HTTP
  status checked); measuring prompt by step with the last distance; controls hint hides after the first interaction,
  touch wording on touch screens; `role` status / alert / application. `MeasurementTool.ts`: `cancelPending()` (no
  orphan first point). `src/app/viewer/[id]/page.tsx`: shortcuts M L T R I F ? and Esc (backs out one step), ignored
  while typing; Controls panel; tools one row lower on phones; on phones the measurements list opens when measuring
  stops. `ProjectDetail/ViewerChrome.tsx`: `ControlsHelp`, `useDismiss` (outside click / Esc for popups), 44 px
  targets on coarse pointers, greyed buttons focusable, darker labels, key names in tooltips.
  `ProjectDetail/FloatingSidePanel.tsx`: fits phone width, `role="dialog"`. `src/app/globals.css`: `:focus-visible`
  outline, `prefers-reduced-motion`. `next.config.ts`: CSP, X-Frame-Options DENY, nosniff, Referrer-Policy,
  Permissions-Policy, no X-Powered-By. `src/app/page.tsx`: the "256-bit encrypted" / "SOC 2 compliant" badges
  replaced by a true note (no accounts; published scans are public).
- **Verification:** `npx tsc --noEmit` silent; `npx eslint src` 0 errors, 1 known warning (ExportModal.tsx:29);
  `npx next build` ok. `next start` on 127.0.0.1:4173 with the R2 bucket, headless Chrome with software rendering
  (the GPU was training): `/`, `/viewer/sector-4-mep` and `/viewer/run-umair-scan_007_e6d4f090f88e_r1119c` load with
  the CSP enforced, no violation, exception or console error; scan #7 rendered fully at 1440 × 900; at 390 × 844 with
  touch emulation: `?` opens Controls, Esc closes it, `m` shows the prompt above the toolbar with the model clear.
  **Not checked:** a real phone, a screen reader, measuring clicks end to end, Tayyab's browser.

### Viewer lag on heavy scans fixed ✅ (2026-11-26, Tayyab: "the web viewer lags when opening heavy scenes like the brick room. it flickers or refreshes sometimes", branch `fix/viewer-perf`)
- **Cause (measured):** the hover XYZ readout ran a splat raycast on the main thread every 120 ms while the mouse
  moved, dragging included; on 1.8 – 2.5 M splats each call took 150 – 290 ms. Scan #7 (brick room, 1,840,851
  splats): a 6 s drag drew 168 frames and lost 5.4 s to long tasks. The GPU was not the limit (idle 5 ms frames).
  The gizmo angles also re-rendered the whole page on every camera frame that turned more than ~1°.
- **Modified** `src/components/Viewer3D/SplatCanvas.tsx`: hover raycast only once, 250 ms after the mouse rests with no
  button pressed (moving clears the readout); gizmo updates at most every 100 ms; pixel ratio capped at 1.5 (was 2);
  `powerPreference: "high-performance"`; a lost WebGL context (graphics memory) shows "Graphics memory ran out;
  reloading the scan…" and the scene is rebuilt when the context returns (it used to go blank).
- **Verification:** `npx tsc --noEmit` silent; eslint on the file clean; `npx next build` ok. Frame-time test through
  Chrome DevTools protocol, headless with GPU (RTX 3070, D3D11), `next start` with the R2 bucket, 1600 × 900
  (scratch script `viewer_perf.mjs`): scan #7 drag 168 → 1,174 frames in 6 s, worst frame 195 → 15 ms, long tasks
  5,379 → 0 ms; hover 133 → 798 frames, 0 long tasks; scan #8 (2,506,236 splats) drag worst frame 290 → 20 ms. Load
  6.3 – 7.7 s (network). Not yet checked by Tayyab in his browser; not tested on a weaker GPU.
- **Compression measured, not changed:** re-encoding a bundle group (`walls.spz` of the bedroom, 7.1 MB) with fewer
  SH bands gives 6.2 MB at SH 0 (−13 %), with an opacity cut 0.05 5.8 MB (−18 %). Spark 2.3.1 also reads its
  streaming LoD format RAD (paged, coarse first) and PlayCanvas SOG: the candidates for load time (next step).

### Measurements visible on the scan ✅ (2026-11-30, Zaid's ask, branch `feature/measure-markers`)
- **Why:** after choosing two points the viewer showed only the distance in the side panel: the two points and the line could not be
  seen on the scan, so a measurement could not be recalled or checked. Cause found: `MeasurementManager` drew opaque spheres and a
  1-pixel dashed line (`linewidth` is ignored by WebGL); three.js draws opaque objects first and the splats are transparent, so
  the splats blended over the markers and hid them.
- **Modified** `src/components/Viewer3D/MeasurementTool.ts` (rewritten, same exports): markers (dot + white ring) and a solid line with a
  white outline, drawn in the transparent pass (`renderOrder` 100000, no depth test / write) and kept a constant size on screen
  (`worldPerPixel`, perspective and orthographic); a label "#n · 3.42 m" at the middle of each line, numbered like the side panel
  (HTML overlay in the canvas container, moved every frame); while measuring a ring follows the cursor and, after the first point, a line
  with the live distance and "click to place"; a short pulse when a measurement is made or focused; the first point is now removed when
  measuring is switched off or cancelled (it used to stay behind, and got a second marker on completion); each record also keeps the
  camera position and target it was made from (`viewPosition`, `viewTarget`); `dispose()` removes labels, objects and geometry.
  New methods `update()` (once per frame), `setMeasureMode()`, `cancelPending()`, `setPreview()`, `focus()`, `setCamera()`, `dispose()`.
- **Modified** `SplatCanvas.tsx`: `measurement.update()` in the frame loop, the hover hit (already computed for the XYZ readout) feeds the
  preview, **Esc** cancels the first point, `focusMeasurement(id)` on the handle (returns to the stored viewpoint; older records: looks at
  it from the room side), `dispose()` on unmount, banner text. `Canvas3D.tsx` (demo scene): per-frame `update()` with the active
  camera, `setMeasureMode`, `dispose`; `Canvas3DHandle.focusMeasurement?` added. `ProjectDetail/MeasurementsPanel.tsx`: on real scans a row
  is clickable ("Look at this measurement in the 3D view") and says so; delete stops the click. `app/viewer/[id]/page.tsx`: wires it.
- **Verification:** `npx tsc --noEmit` silent; `npx eslint src` 0 errors, 1 known warning (ExportModal.tsx:29); `npx next build` ok.
  Headless Chrome (1600 x 900, Intel iGPU, `next start` of the branch's files in a temporary worktree) on `/viewer/run-b003_v2_sog_f00`: Measure
  on -> ring follows the cursor -> first point -> live line "1.12 m · click to place" -> second point: both markers, the line and the label
  "#1 · 1.12 m" are drawn on the scan, the panel shows 1.12 m; after turning the camera away, clicking the row returns to the same view with the
  points, line and label centred. **Not checked:** the demo scene (`/viewer/sector-4-mep`) in a browser, a phone, touch input, several
  measurements at once, a measurement against tape.

### Full-window 3D viewer with floating controls ✅ (2026-11-25, Tayyab's ask, D10, branch `feature/viewer-ui`)
- **Why:** three bars (navbar 64 px, breadcrumb 44 px, project bar ~40 px) sat above the model, and many controls were
  placeholders on real scans: the Export dialog (says "Downloaded!", writes nothing), the Measurements "Saved" list
  (sample data) and "Tools" chips (inert), Orbit / Pan buttons (not wired for splats), the Overview / History / Files /
  Report tabs (sample content), and two sample measurements ("Main HVAC Duct Width", "Chilled Water Pipe Header Clear
  Height") drawn at made-up spots inside every real scan.
- **New** `src/components/ProjectDetail/ViewerChrome.tsx`: `ViewerTitleChip` (menu, back to `/projects`, status dot,
  name, details toggle, "…" menu for the demo tabs), `ViewerInfoCard` (description, status, splats, accuracy, date,
  device, location), `ChromeIconButton` (icon-only, tooltip, optional count badge or download link), `ViewerToolbar`
  (views, zoom out / in, reset, render-mode dropdown, extra toggles; dims to 40 % while the mouse is idle, full on
  hover), `CoordinateReadout` (only while hovering the model).
- **Modified** `src/app/viewer/[id]/page.tsx`: the viewer tab renders full-window (no AppShell); the app menu (Sidebar)
  opens from the chip. Real scans: views 3D / Top (the splat viewer has no side / front views), Splats / Mesh only for
  labelled bundles, Download = the real `.spz` (single-file scans), Measure toggles measuring and opens the live list
  (no sample tabs), no Export dialog. Demo projects: five views, Splats / Mesh / Points, X-Ray, the sample panels and
  the Export dialog (marked "demo"). The other tabs (demo only) keep the AppShell + `ProjectDetailTopBar` layout.
  `src/components/Viewer3D/MeasurementTool.ts`: the two sample measurements only when asked (`withDemoMeasurements`,
  default true; `SplatCanvas.tsx` passes false). `SplatCanvas.tsx`: its help pill moved up (`bottom-16`) above the
  toolbar.
- **Verification:** `npx tsc --noEmit` silent; `npx eslint src` 0 errors, 1 known warning (ExportModal.tsx:29).
  Headless Chrome (1440 × 860) on `next dev` 127.0.0.1:4173: `/viewer/sector-4-mep` renders the demo scene with the
  new chrome; `/viewer/scan-009-loops` shows the chrome and "Loading Gaussian splat scan…" (software rendering does
  not finish loading splats, as before). `npx next build` ok after both changes (2026-11-25, all routes compile).
  Tayyab looked at it in his browser: "this looks neat for now".
- **Follow-up 2026-11-25 (Tayyab: "add the mesh view and have it grayed out in case it's not available, also
  semantic options ... greyed out if not available"):** the render menu always lists Splats and Mesh; Mesh is greyed
  out with its reason on single-file scans (no `mesh.glb`). The Semantic layers button is always shown; on scans
  without labels it is greyed out ("no semantic labels … come from the semantics stage"). Download is greyed out on
  labelled bundles (several files, no single-file download). `ChromeIconButton.disabledReason`,
  `ViewerToolbar.renderOptions` (mode + unavailable reason). Checked: tsc silent, eslint 1 known warning; headless
  screenshots of `/viewer/scan-009-poseopt` (Layers greyed, Download active) and `/viewer/newroom-scan` (Layers
  active, Download greyed), both with the Splats menu; the greyed Mesh entry inside the menu not seen (headless cannot
  open it).

### Published scans from the R2 bucket (online site) ✅ code, not deployed yet (2026-11-19, repo D-076, issues #27 / #28 / #29)
- **Why:** Umair wants Tayyab and evaluators to see the scans on `https://build-scan-3d.vercel.app/` without sharing
  datasets; bundles live in a public Cloudflare R2 bucket, one prefix and one `index.json` per person.
- **New** `src/lib/remoteBundles.ts` (server only): when `SCANS_BASE_URL` is set, reads `owners.json` and each
  `scans/<owner>/index.json` (no-store, 8 s timeout; a broken index skips only that owner) and builds the same cards as
  local bundles, id `run-<owner>-<folder>`, title "Umair · Scan #7 · <room or tag>", thumbnail the published
  `plan.png`, `scanUrl` absolute in the bucket. **New** `src/lib/mergeProjects.ts` (pure, from `useAllProjects.ts`):
  a hand-written project whose folder is not on the server (`scan-008` on Vercel) opens the published copy of that
  folder; a local bundle always wins. **Modified** `src/lib/scanBundles.ts` (card builder `bundleToProject` shared;
  `planImagePath` also finds `work_<model tag>_sfm/gs_<tag>/` for re-runs, so the R-054 – R-057 cards get their plan
  instead of the logo), `src/app/api/scans/route.ts` (local + published, `force-dynamic`), `src/app/viewer/[id]/page.tsx`
  (hand-written projects with a bundle wait for the list), `ProjectCard.tsx` / `DashboardHome/Overview.tsx`
  (`unoptimized` for absolute thumbnails, no remote image config needed). Without `SCANS_BASE_URL` nothing changes.
- **Verification:** `npx tsc --noEmit` silent; eslint on the changed files clean; `npx next build` ok. `next dev` on
  :3006 with `SCANS_BASE_URL` pointing at a local folder bucket written by `scripts/publish_scan.py --target dir:`
  (served with `Access-Control-Allow-Origin: *`): `/api/scans` lists Umair's scans #7 / #8 and a test "Tayyab" scan #3
  with owner, room name and plan thumbnails; `/projects`, `/viewer/run-umair-…`, `/viewer/run-tayyab-…`,
  `/viewer/scan-008` 200, unknown id 404. `mergeProjects` tested with Node (Vercel case, local-wins case, nothing
  published). **Not checked in a browser, not deployed, not tried against R2.**
- **Later 2026-11-19:** real bucket (`https://pub-bb143f8a2567472b944c2c4f06f1f08c.r2.dev`, 7 bundles, 0.24 GB): listed
  3 of 3 times after one retry was added (`fetch failed` once). **Where it runs decides what is listed (Umair):** on
  Vercel (`VERCEL=1`, override `SCANS_LOCAL=0/1`) only published scans, and hand-written scan cards without a
  published copy are hidden (`newroom-scan`; `scan-008` opens its published `r1116w9`); on a PC local bundles +
  published ones, a folder that is both shows once, marked "· online". Checked with `next dev` both ways against the
  bucket. Local config: `prototype/web-ui/.env.local` with `SCANS_BASE_URL` (gitignored). Still not seen in a browser.

### Wall-gap openings, no-roof and open-outline flags in the viewer ✅ (2026-11-19, Step 4 issues #8 / #9 / #10)
- **Why:** the pipeline now finds doorways / window openings without a leaf from gaps in the walls, knows when a space
  has no roof, and when its outline is not a closed room; the viewer should show it.
- **Modified** `src/components/Viewer3D/scanTypes.ts`: `ScanInfo.open_top?`, `room_closed?`, `warnings?`;
  `ScanFixture.source?` ("wall gap (layout)"); `FIXTURE_COLORS` for `doorway` / `window opening`.
  `src/components/ProjectDetail/ScanLayersPanel.tsx`: a wall-gap opening shows "Found from: wall gap (layout)" in the
  size card and "wall gap" in the list instead of a frame count. `src/lib/scanBundles.ts`: cards say "no roof" /
  "open outline" in the status label, the facts and layout warnings in the description, "No roof: wall height only"
  as accuracy. Older bundles without these fields are unchanged.
- **Verification:** `npx tsc --noEmit` silent; `npx eslint src --max-warnings=0` 0 errors, 1 known warning. Bundles
  with the new fields: `public/scans/scan_007_e6d4f090f88e_r1119a/`, `scan_003_6de634cbb8b2_r1119a/` (R-054).
  **Not checked in a browser.**

### Every processed scan bundle in the Projects tab ✅ (2026-11-19, Umair's ask, repo D-074)
- **Why:** each new run needed a hand-written `mockData.ts` entry before it could be opened; Umair wants every scan
  viewable from the Projects tab.
- **New** `src/lib/scanBundles.ts` (server only): every folder in `public/scans/` with a `scan.json` becomes a `Project`
  with id `run-<folder>`: splat count, walls, floor area, ceiling height and fixture counts from `scan.json`; "Scan #N"
  from `../../dataset/.scan_numbers.tsv`; run ID and date from the `docs/progress/TRAINING.md` heading naming the tag
  (else the `scan.json` time); thumbnail = the run's `layout/plan.png` (else `/images/logo-new.png`); start camera =
  middle of the fixtures 1.5 m above the floor, looking at a door (no fixtures: Spark's default at the origin).
  **New** `src/app/api/scans/route.ts` (GET → JSON list) and `src/app/api/scans/[folder]/plan/route.ts` (serves the
  plan; only for listed folders, so no path is built from the URL). **New** `src/lib/useAllProjects.ts`: hand-written
  projects + bundles, skipping bundles a hand-written project already uses (`newroom-scan`, `scan-008`); real scans
  first. **Modified** `src/app/projects/page.tsx` (uses the hook) and `src/app/viewer/[id]/page.tsx` (`run-` ids are
  looked up through the hook with a "Loading scan…" state; any other unknown id still `notFound()` on the server).
- **Verification:** `npx tsc --noEmit` silent; `npx eslint src --max-warnings=0` 0 errors, 1 known warning
  (ExportModal.tsx:29); `npx next build` ok (adds `ƒ /api/scans`, `ƒ /api/scans/[folder]/plan`); `next start` on
  :3005: `/api/scans` lists 9 bundles (7 new cards), `/projects` 200, `/viewer/run-scan_007_e6d4f090f88e_r1118` 200,
  `/viewer/scan-008` 200, `/viewer/newroom-scan` 200, `/viewer/does-not-exist` 404, plan of a listed run 200, `..`
  folder 404. Headless Chrome: `/projects` shows the 7 new cards with their plans; `/viewer/run-scan_003_…_r1112lev`
  shows the title, run ID, ceiling, splat count and fixture markers, splats still loading after 60 s (software
  rendering). **Not checked in a real browser.**

### Scan #8 as its own project (`scan-008`) ✅ (2026-11-18, Umair's ask)
- **Why:** the portal only knew the living room (`newroom-scan`); scan #8 (R-039, tag `r1116w9`) had a bundle in
  `public/scans/` but nothing pointed at it.
- **Modified** `src/lib/mockData.ts`: new `scan-008` entry (`scanUrl: "/scans/scan_008_7b486c855ed6_r1116w9/"`). Numbers come
  from the bundle's `scan.json` (2,506,236 splats, floor 21.26 m², ceiling 3.194 m, 11 fixtures) and the run's
  `layout/layout.json` (6.03 × 4.40 m between opposite walls). Start camera: middle of the detected fixtures, 1.5 m above
  `floor_y` −3.12, looking at `door_1`. `newroom-scan` is unchanged (still `/scans/newroom/`).
- **New** `public/thumbnails/scan_008_plan.png`: a copy of the run's own top-down plan (`gs_r1116w9/layout/plan.png`),
  not a photo.
- **Verification:** `npx tsc --noEmit` silent; `npx eslint src --max-warnings=0` gives 0 errors and 1 known warning
  (ExportModal.tsx:29); `npx next build` compiled and prerendered all 8 routes (through `micromamba run -n bs-ns`);
  the dev server returns 200 for `/projects`, `/viewer/scan-008`, `/viewer/newroom-scan` and the thumbnail.
  **Not checked in a browser** (start pose untested). Room not named yet; no tape check.

### Fixture size card (FR10) and clickable fixture markers ✅ (2026-11-12, COMPLETION_PLAN 4.3, Umair's session)
- **Why:** FR10 asks for per-element dimensions; the list showed width × height and the centre height in one grey line,
  and clicking a marker in 3D did nothing.
- **Modified** `ProjectDetail/ScanLayersPanel.tsx`: a clicked fixture row opens a size card (width, height, area,
  centre / bottom / top above the floor, wall and position along it, confirming frames); clicking again closes it.
  New optional props `selectedFixtureId`, `onSelectFixture`. `Viewer3D/SplatCanvas.tsx`: optional `onFixtureClick`;
  outside measure mode a click (not a drag) on a fixture marker reports its id. `Viewer3D/scanTypes.ts`: optional
  `bottom` / `top` on `ScanFixture`. `app/viewer/[id]/page.tsx`: `selectedFixture` state; a marker click opens the
  Layers panel on that fixture. Pipeline side: `src/arcore3dgs/export_web.py` now also writes `bottom` / `top`
  (older bundles without them still work: the card leaves those rows out).
- **Verification:** `npx tsc --noEmit` silent; `npx eslint src --max-warnings=0` → 0 errors, 1 known warning
  (ExportModal.tsx:29); `npx next build` compiled + prerendered all routes (run through `micromamba run -n bs-ns`,
  where Node lives on the Ubuntu PC). **Not checked in a browser**, and no size checked against tape yet.

### More scan_009 experiment models in the project list ✅ (2026-11-24 – 25, sessions for Tayyab)
- **Modified** `src/lib/mockData.ts`: `scan-009-dense` (R-128, `/splats/scan009_v9pld.spz`, 415,966 splats, 8.0 MB,
  best held-out score), `scan-009-planes` (R-126, `scan009_v9pla.spz`, 7.3 MB), `scan-009-planesnap` (R-125 preview,
  `scan009_r125snap.spz`, 9.7 MB), `scan-009-r120` (R-120, `scan009_v9plo.spz`, 9.9 MB); all draft, start pose as
  `scan-009-loops`, files local only (git-ignored), converted with `to_spz.mjs`.
- **Verification:** `npx tsc --noEmit` silent; eslint 0 errors, 1 known warning (checked 2026-11-24). Dev server
  on 127.0.0.1:4173: R-126 / R-120 pages and files 200; Tayyab looked at them ("both suck"). `scan-009-dense` not yet
  looked at in a browser.

### Pose-refined scan_009 model in the project list ✅ (2026-11-23, session for Tayyab)
- **Modified** `src/lib/mockData.ts`: `scan-009-poseopt` (`/splats/scan009_v9plq.spz`, R-122: R-096's cameras +
  `--pose_opt`, all 581 frames, 521,715 splats, 9.9 MB, status draft, start pose frame_00001 as `scan-009-loops`).
  File local only (git-ignored), converted with `src/arcore3dgs/to_spz.mjs` (2.2 s).
- **Verification:** `npx tsc --noEmit` silent; `npx eslint src` → 0 errors, 1 known warning (ExportModal.tsx:29).
  `next build` not re-run; dev server on 127.0.0.1:4173 for Tayyab.

### Loop-closed (11.d) scan_009 model in the project list ✅ (2026-11-22, night session for Tayyab)
- **Modified** `src/lib/mockData.ts`: `scan-009-loops` (`/splats/scan009_v9plf.spz`, R-099: R-096's cameras, i.e. the
  camera path re-solved with image pairs that see the same place at different times (`loop_path.py` +
  `prior_ba.py --pair_priors`), R-096's recipe, all 581 exported keyframes, 513,603 splats, 9.8 MB, status draft,
  start pose frame_00001 [-0.47, 0.06, -0.41] → [-0.51, -0.12, 0.57] from `frames.json` (same rule as the earlier
  scan_009 entries: position, position − camera z); thumbnail reused from `scan009_v9pgsr.jpg`). File local only
  (git-ignored), converted with `src/arcore3dgs/to_spz.mjs` (1.9 s).
- **Verification:** `npx tsc --noEmit` silent; `npx eslint src` → 0 errors, 1 known warning (ExportModal.tsx:29).
  `next build` not re-run; dev server not started; not looked at in a browser (start pose not checked).

### Depth-filled scan_009 model in the project list ✅ (2026-11-21, Tayyab's ask)
- **Modified** `src/lib/mockData.ts`: `scan-009-depthfill` (`/splats/scan009_v9pfu.spz`, R-092: R-081's cameras,
  `mono_prior.py --fill_scale` depth priors for the 77 frames without SfM points, `--path_prune 0.1`; 553 training
  keyframes (69 held out), 591,387 splats, 11.1 MB, status draft, start pose frame_00001 [-0.15, -0.03, -0.11] →
  [-0.22, -0.21, 0.87] from `transforms_fmvs.json` (same as `scan-009-tracks`); thumbnail reused from
  `scan009_v9pgsr.jpg`). File local only (git-ignored), converted with `src/arcore3dgs/to_spz.mjs` (2.3 s).
- **Verification:** `npx tsc --noEmit` silent; `npx eslint src` → 0 errors, 1 known warning (ExportModal.tsx:29);
  dev server on 127.0.0.1:4173 (port 3000 is inside a Windows-reserved port range on this PC now):
  `/viewer/scan-009-depthfill` 200, the `.spz` 200 (11,102,068 bytes). `next build` not re-run; not looked at in a
  browser by me (Tayyab inspects it).

### Track-corrected scan_009 model in the project list ✅ (2026-11-20, Tayyab's ask)
- **Modified** `src/lib/mockData.ts`: `scan-009-tracks` (`/splats/scan009_v9pfz.spz`, R-081: R-080's camera path,
  622 keyframes, 542,469 splats, 10.3 MB, status draft, start pose frame_00001 [-0.15, -0.03, -0.11] → [-0.22, -0.21,
  0.87], computed from `transforms_fmvs.json` the same way that reproduces `scan-009-loop`'s pose; thumbnail reused
  from `scan009_v9pgsr.jpg`). File local only (git-ignored), converted with `src/arcore3dgs/to_spz.mjs` (2.0 s).
- **Verification:** `npx tsc --noEmit` silent; `npx eslint src` → 0 errors, 1 known warning (ExportModal.tsx:29).
  `next build` not re-run; dev server started for Tayyab to look at it (start pose not checked by me).

### Loop-closed scan_009 model in the project list ✅ (2026-11-19, night session for Tayyab)
- **Modified** `src/lib/mockData.ts`: `scan-009-loop` (`/splats/scan009_v9pfl.spz`, R-071: gyro + accelerometer camera
  path with the loop closed, 680 keyframes, 454,442 splats, 8.6 MB, status draft, start pose frame_00001
  [0.09, -0.02, -0.11] → [0.0, -0.19, 0.87], thumbnail reused from `scan009_v9pgsr.jpg`). File local only (git-ignored
  like the other `.spz`), converted with `src/arcore3dgs/to_spz.mjs` (1.7 s).
- **Verification:** `npx tsc --noEmit` silent; `npx eslint src` → 0 errors, 1 known warning (ExportModal.tsx:29).
  `next build` not re-run; not looked at in a browser (start pose not checked).

### Best scan_009 model in the project list ✅ (2026-11-18, night session for Tayyab)
- **Modified** `src/lib/mockData.ts`: `scan-009-gyro` (`/splats/scan009_v9pfg.spz`, R-047: R-046's model with the gyro
  rotation check, 562,769 splats, 10.5 MB, status draft, start pose frame_05437 [0.22, -0.04, 1.82] → [-0.33, -0.07,
  0.99], thumbnail reused from `scan009_v9pgsr.jpg`). File local only (git-ignored like the other `.spz`).
- **Verification:** `npx tsc --noEmit` silent; `npx eslint src` → 0 errors, 1 known warning (ExportModal.tsx:29).
  `next build` not re-run; not looked at in a browser.

### More real models in the project list ✅ (partly, 2026-11-15, user ask: "add other splats as an option to be viewed too which exist")
- **Modified** `src/lib/mockData.ts`: `bedroom-scan` (labelled bundle `/scans/roomAttemptSadness2_v9pgsr8/`, R-069,
  1,445,529 splats, floor 11.9 m², ceiling 2.82 m from its scan.json; fixtures not checked by a person) and
  `newroom-v9e2e` (single file `/splats/newroom_v9e2e.spz`, copy of `saved_models/2026-10-26_v9_e2e`, R-020).
  `saved_models/2026-10-24_v8_geofast15` left out on purpose (R-015: do not use, D-028).
- **New asset** `public/thumbnails/room2_v9.jpg`: a real keyframe of the capture (`frame_01388`, rotated upright, 1200x675).
- **Modified** `.gitignore`: `/public/splats/*.spz` and `/public/scans/roomAttemptSadness2_v9pgsr8/` (files over the
  CI 10 MB limit, D-055); they live only on the machine that made / copied them, like the old PLY.
- **Added after R-045's training (RAM free again):** `lecture-hall-scan` (`/splats/hall_v10inc.spz`, R-068,
  scan_3028a4de8fa0, 637,318 splats), `newroom-v6` (R-012) and `newroom-v3` (R-009) as "older version" cards, and
  `scan-009` (`/splats/scan009_v9pgsr.spz`, R-045, a partial model of a capture that failed check_capture, status
  draft). PLYs converted with `src/arcore3dgs/to_spz.mjs` (1.5–2.8 s each). New thumbnails `hall_v10inc.jpg`,
  `scan009_v9pgsr.jpg`: real keyframes, rotated upright. `room2_v9.jpg` re-made upright from `frame_01388`.
- **Added later the same day:** `scan-009-posefree` (`/splats/scan009_v9pf.spz`, R-046, 534,096 splats, 10.1 MB,
  status draft, start pose [2.1, 0.19, 0.04] → [2.89, 0.37, 0.63]); `scan-009` accuracy text corrected to "Scale
  unreliable (23 ARCore inliers; ARCore and Metric3D scales ~30% apart)" (the earlier "~7× off" was wrong).
  Verification: `npx tsc --noEmit` silent; eslint and `next build` not re-run for this entry.
- **Not done:** roomAttemptSadness2 v3 (`saved_models/2026-10-11_sfm_v3/roomAttemptSadness2`, 359 MB PLY) not added.
- **Verification:** `npx tsc --noEmit` silent; `npx eslint src --max-warnings=0` → 0 errors, 1 known warning
  (ExportModal.tsx:29); `npx next build` compiled all routes; `next start` smoke test: `/projects` and all 7 real-scan
  `/viewer/<id>` routes 200, the .spz / scan.json / thumbnail assets 200. Not looked at in a browser (start poses of
  the hall and the older models not checked).

### Unused single-file splat removed from the repo ✅ (2026-11-06, user decision D-055)
- **Why:** CI's repo-hygiene check rejects files over 10 MB; `public/splats/newroom_v6.spz` (12.5 MB) was the only one,
  and the viewer never loaded it: with `scanUrl` set, `viewer/[id]/page.tsx` passes `splatUrl={undefined}`.
- **Modified** `src/lib/mockData.ts`: dropped `splatUrl` from `newroom-scan` (it keeps `scanUrl: "/scans/newroom/"`).
  **Removed from git** `public/splats/newroom_v6.spz` (history keeps it; local copy in `saved_models/web/` on the Ubuntu PC).
  `Project.splatUrl` itself stays for single-file scans.
- **Verification:** `npx tsc --noEmit` silent; `npx eslint src --max-warnings=0` → 0 errors, 1 known warning
  (ExportModal.tsx:29); `npx next build` compiled + prerendered all 8 routes. Not re-checked in a browser.

### Scan Layers panel, fixtures and mesh mode for the real scan ✅ (2026-10-27)
- **New** `src/components/ProjectDetail/ScanLayersPanel.tsx`: room summary (floor area, ceiling height, net wall
  area), the semantic groups with show/hide and splat counts, "Tint by class" and "Fixture markers" switches,
  walls (length x height, net area, openings) and the detected fixtures (class colour, wall, height above the
  floor, size, confirming views); clicking a fixture flies the camera to it.
- **Modified** `viewer/[id]/page.tsx`: projects with `scanUrl` render `SplatCanvas` with the bundle; the Layers
  button opens "Scan Layers" (mock projects keep the mock Semantic Layers); the render dropdown offers
  Textured (splats) / Mesh (`mesh.glb`). `ViewportOverlays.tsx`: `ViewportBottomBar.renderModes` (dropdown
  without the mock-only X-Ray / splat toggle).
- **Modified** `mockData.ts`: `Project.scanUrl`; `newroom-scan` -> `/scans/newroom/`.
- **Assets:** `public/scans/newroom/` (scan.json 6 KB, 6 group .spz 12 MB, mesh.glb 8.3 MB) from the final labelled
  model (`saved_models/2026-10-27_v9_semantic_pgsr`, `export_web.py`); `newroom-scan` text updated to it
  (605,481 splats, room 6.60 x 4.36 m auto-measured vs 6.70 m tape, floor 28.8 m²).
- **Verification:** `npx tsc --noEmit` silent; `npx eslint src --max-warnings=0` -> 0 errors, 1 known warning;
  `npx next build` compiled + prerendered all routes; headless Chrome (CDP, CPU rendering): default view with
  the panel, tint-by-class and mesh mode all render.

### Labelled scan bundles in SplatCanvas ✅ (2026-10-27, user ask: semantic labelling + PGSR mesh)
- **Why:** the pipeline now labels the scan (walls / floor / ceiling / doors / switches / sockets / lights,
  `src/arcore3dgs/semantic3d.py`) and builds a surface mesh (`mesh.py`); the viewer had only one splat file.
- **New** `src/components/Viewer3D/scanTypes.ts`: `ScanInfo` / `ScanGroup` / `ScanWall` / `ScanFixture` for
  the bundle written by `src/arcore3dgs/export_web.py` (`<scanUrl>/scan.json` + one `.spz` per group +
  `mesh.glb`), `FIXTURE_COLORS`.
- **Modified** `SplatCanvas.tsx`: optional `scanUrl` (alternative to `splatUrl`): one Spark `SplatMesh` per group
  (floor, ceiling, walls, openings, electrical, other) with `hiddenGroups` (show/hide) and `tintByClass`
  (`SplatMesh.recolor`), fixture markers (`showFixtures`), `showMesh` (loads `mesh.glb` on first use with
  three's GLTFLoader, unlit vertex colours, replaces the splats), `onScanLoaded`, and `flyTo` on the handle.
  Measurement / hover raycast whatever is visible. Single-file `splatUrl` projects behave as before.
- **Modified** `Canvas3D.tsx`: `Canvas3DHandle.flyTo?` (optional; the mock scene does not implement it).
- **Verification:** `npx tsc --noEmit` silent; `npx eslint src --max-warnings=0` → 0 errors, 1 known warning
  (ExportModal). Page wiring: next entry.

### Mock-only controls hidden on real splat scans ✅ (2026-10-24)
- **Why:** X-Ray, the raw-splat toggle, render mode (Textured/Mesh/Point Cloud) and the Semantic Layers
  panel only drive the mock `Canvas3D`; on `newroom-scan` they did nothing.
- **Modified** `ViewportOverlays.tsx`: `ViewportBottomBar` takes `sceneControls?: boolean` (default
  `true`); when `false` it shows only the fullscreen button. **Modified** `viewer/[id]/page.tsx`: passes
  `sceneControls={!project.splatUrl}` and hides the Layers toggle for splat projects. Mock projects unchanged.
- **Verification:** `npx tsc --noEmit` silent; `npx eslint src --max-warnings=0` → 0 errors, 1 known
  warning (ExportModal); `npx next build` (below).

### Compressed splat delivery (.spz) ✅ (2026-10-24)
- **Why:** the 148 MB PLY took tens of seconds to load and could not be committed (`*.ply` git-ignored).
- **Converted** with Spark's own encoder (`transcodeSpz` from `@sparkjsdev/spark`, run in Node, 3 s, all
  SH bands kept) → `public/splats/newroom_v6.spz`, **12.5 MB** (12× smaller), tracked in git. Fixture
  `newroom-scan` now points at it; the PLY copy was removed (identical to the saved v6 model).
- **Verification:** headless-Chrome screenshots of `/viewer/newroom-scan` with the PLY and with the SPZ are
  visually identical (mean abs pixel diff 3.8/255, quantisation + sort noise).

### Real 3DGS scan viewer (Spark) ✅ (2026-10-24, user ask: "web viewer fixes and optimizations ... compared to SuperSplat")
- **Why:** the old Python viewer rendered every frame on the server and streamed JPEGs (laggy); the web
  viewer only drew a hand-built mock scene. Real splats now render in the browser like SuperSplat.
- **Added** `@sparkjsdev/spark@2.3.1` (exact pin; MIT, World Labs; peer `three >=0.180`, we have 0.185).
  2.4.0 was skipped as < 2 weeks old.
- **New** `src/components/Viewer3D/SplatCanvas.tsx`: forwardRef exposing the same `Canvas3DHandle`
  (zoom = dolly 0.5 m, reset/fit = start pose, measurement delete/clear), Spark `SparkRenderer` +
  `SplatMesh` (dynamic import, client only) + `SparkControls` (drag look/slide, scroll + W/A/S/D move,
  E/Q up/down), click-to-measure via splat raycast (`raycastable: true`) into the existing
  `MeasurementManager`, throttled hover XYZ readout, axis-gizmo angles, loading/error pill, "Top/2D"
  = camera above the start point looking down.
- **Modified** `src/lib/mockData.ts`: `Project.splatUrl?` + `Project.splatStart?`; new fixture
  `newroom-scan` "Living Room Scan (Real Capture)" with real numbers (596,638 splats, ±8 mm over 6.7 m
  tape check, realme RMX5111). **Modified** `src/app/viewer/[id]/page.tsx`: renders `SplatCanvas` when
  `project.splatUrl` is set, `Canvas3D` otherwise.
- **Assets:** `public/splats/newroom_v6.ply` (148 MB, copy of `saved_models/2026-10-12_sharp_mvs_v6`;
  `*.ply` is git-ignored → must be copied on each machine) and `public/thumbnails/newroom_v6.jpg`
  (rendered from that model, not a stock image).
- **Verification:** `npx tsc --noEmit` silent; `npx next build` compiled + prerendered all 8 routes;
  `npx eslint src --max-warnings=0` → 0 errors, 1 known warning (ExportModal). Visual check: headless
  Chrome (DevTools protocol, 75 s wait) at `/viewer/newroom-scan` renders the living-room splat
  (sofa, frames, door, printer) inside the project shell.

### Step 0 — S1 Sign In ✅ (pre-existing)
`src/app/page.tsx`. Split hero, brand lockup, email/password with show-hide, security badges.
Any credentials navigate to `/dashboard`. Matches the reference PNG.

### Step 0b — S2 All Projects dashboard ✅ (pre-existing, refactored in Step 1)
`src/app/dashboard/page.tsx` + `ProjectCard.tsx`. Card grid, status filter pills, date-range
button, New Capture modal, job-status modal. See §6 for the unfinished list-view toggle.

### Step 1 — `AppShell` shared layout ✅
**Created:** `src/components/AppShell.tsx`, `src/lib/navigation.ts`
**Modified:** `Sidebar.tsx` (reads shared config, `role="dialog"`, body scroll lock),
`Navbar.tsx` (removed dead `onOpenNewCapture` prop, search props now optional),
`dashboard/page.tsx` (consumes AppShell).
**Fixed:** clicking a Ready/Complete site in Recent Sites previously did nothing.
**Verified:** tsc clean · build ok · eslint 0 errors.

### New Project pipeline: dropzone → OCR sim → Ready-for-Capture ✅
User-driven prompt (2026-09-10) — replaces the previous per-floor
`CreateProjectModal` with a page-based, three-phase workflow that emphasises
2D plans as a strict prerequisite for field scanning. The prompt was explicit
about the copy, the terminal-log cadence, and the node coordinates; all
followed to the letter.

- **Empty state** (`/projects/new`) — cancel + project name + big dashed
  dropzone accepting `.pdf,.dwg`. Prompt reads `Upload Architectural Plans
  (.pdf, .dwg) to initialize spatial tracking grids.` (mirrors the spec).
  Amber prerequisite callout above the dropzone explains why plans are
  required first. Three "what happens next" preview chips below reinforce
  the pipeline (OCR → Field Mapping → 3D Reconstruction).
- **OCR simulation modal** (`OcrSimulationModal.tsx`) — fired on file drop.
  Dark terminal body with a monospace prompt (`$ buildscan-plan-ingest`) and
  the three spec'd log lines added on a 400 ms / 1500 ms / 2600 ms cadence.
  In-flight lines show a spinner + amber text; resolved lines flip to check +
  emerald. After the final line lands there's a 200 ms beat, a "Handing off"
  footer, and 800 ms later the parent transitions to the viewport.
- **Ready-for-Capture viewport** (`ReadyForCaptureViewport.tsx`) — dark navy
  banner across the top with `Smartphone` icon and the exact spec'd sentence,
  plus a pulsing "AWAITING FIELD SYNC" chip. Header strip with the project
  title. **Extracted 2D blueprint** loaded from
  `/public/floorplans/site-plans-level-01.jpg` (a real architectural plan
  photo from Unsplash — photo id `fteR0e2BzKo`, 1600×1067, ~180 KB, free
  Unsplash license). Node area starts empty with a dashed helper card in the
  centre ("No 3D scans yet · Nodes appear here as the field team captures
  rooms.").
- **Simulate Mobile Upload dev toggle** — dark monospace pill in the header
  reading `SIMULATE MOBILE UPLOAD`. On click: label flips to `STREAMING
  TELEMETRY…`, an absolutely-positioned node appears at `top: 54%, left:
  72%` in **Amber** with a `Loader2` spin and an "Syncing · 3DGS Training"
  chip; **after exactly 3000 ms** it flips to **Green** with a `CheckCircle2`
  and a "Metric Verified" chip. Clicking the verified node navigates to
  `/workspace/boiler-room`. The toggle then becomes `RESET DEMO`.
- **`/workspace/boiler-room`** — a new route that re-uses the existing
  `ViewerWorkspace` (now exported as a named export from `/viewer/[id]`)
  with a synthesised project record whose `name` reads "Boiler Room" and
  `statusLabel` "3DGS Ready · Field-captured". Same 3D scene / X-Ray /
  panels as any other viewer — the demo lands the user in a coherent
  workspace, not a stub.
- **`/projects` header** — primary blue **New Project** button (`UploadCloud`)
  links to `/projects/new`; **New Capture** is now the secondary white
  outline button (its old primary slot was reused since New Project is the
  main create action). The old `CreateProjectModal.tsx` and its state have
  been deleted (~470 lines removed).

**Verified:** `npx tsc --noEmit` silent · `npx next build` compiles 8 routes
(adds `○ /projects/new` and `○ /workspace/boiler-room`) · `npx eslint src`
0 errors + 1 known warning · all routes 200 including the blueprint asset.

### User-uploaded floor plans (5-step feature) ✅ (superseded — the new
### workflow above owns the "Upload Floor Plan" entry point; per-floor
### image upload + node editor still lives on user-created plans that
### remain in localStorage from earlier sessions)
Client-side-only workflow to upload a blueprint image, drop clickable room
nodes onto it, and route each room to a captured 3D project — no backend, all
state in the browser.

**Data model additions (`mockData.ts`):**
- `BuildingFloor` grew three optional fields: `planImageDataUrl` (base64),
  `planImageWidth`, `planImageHeight`.
- `BuildingPlan` grew `isUserCreated?: boolean` + `createdAt?: string`.
- `FloorPlanRoom` grew `targetProjectId?: string` so each room can route to
  its own captured scan; `FloorPlanCanvas.openRoom` falls back to the
  plan-level default when unset.

**New `lib/userPlans.ts`:**
- `loadUserPlans()`, `saveUserPlan()`, `deleteUserPlan()`, `newUserPlanId()`,
  and merged lookups `findAnyBuildingPlan()` / `hasAnyBuildingPlan()` /
  `getAllBuildingPlans()`. SSR-safe (guards on `typeof window`), envelope
  is versioned so the schema can evolve later.

**New `CreateProjectModal.tsx`:**
- Building-name input + dynamic list of floors (Label / Discipline / Total
  area / file picker). PNG / JPG / SVG up to 5 MB, `FileReader` +
  `new Image()` to read natural dimensions (with an SVG fallback to 1000×620
  when the browser can't extract them). Preview thumbnail once a file is
  chosen. Handles quota-exceeded on save.

**`FloorPlanCanvas` image-mode branch:**
- When `floor.planImageDataUrl` is set, renders `<image>` stretched to fill
  the 1000×620 viewBox, drops the hand-drawn walls / dimension ruler /
  compass, and switches rooms to invisible hit-boxes. `StatusNode.stroked`
  adds a white halo when the node sits on a photograph so it stays legible.

**New `FloorPlanEditor.tsx` + Edit Rooms toggle:**
- Only surfaces on `plan.isUserCreated`. Click empty space → add room at
  clicked viewBox coord (via `svg.createSVGPoint()` + inverse CTM). Rooms
  are draggable via pointer capture; delta converted from client px to
  viewBox units via CTM scale factors, positions clamped to bounds. A 4 px
  click-vs-drag threshold. Selected room shows a red × handle + a
  bottom-right details panel (Name / Status / Discipline / Scan count /
  **Opens viewer for** picking any `MOCK_PROJECTS` row). Save wraps
  `saveUserPlan()`; failure surfaces via `alert()`.

**New `UserPlanCard.tsx` + `/projects` integration:**
- User plans render first in the grid (only when the status filter is
  `all`, since they don't carry a scan status), using the first floor's
  uploaded image as the thumbnail and an emerald `User-created` badge.
  Overflow menu → `Delete plan` with a confirmation overlay. Page subtitle
  now counts uploaded plans alongside ready/processing/signed-off. Modal
  close triggers a `loadUserPlans()` refresh so new plans appear without a
  reload.

**`/floorplan/[id]` rewritten** to be async-friendly (localStorage read
after hydration), with three states — loading / not-found card / render —
and support for both mock and user plans via `findAnyBuildingPlan()`.

**Verified:** typecheck silent · build compiles 6 routes · lint 0 errors
+ 1 known warning.

### Minimal top strip + idle-hide (user ask) ✅
- **`ProjectDetailTopBar` slimmed:** dropped the gradient icon block; padding
  cut from `py-3` to `py-1.5`; tab pills tightened (`px-3 py-1.5` → `px-2 py-1`,
  radius `xl` → `lg`); provenance section replaced with two compact mono chips
  (Accuracy + Gaussians, xl+ only). Bar height dropped from ~64 px to ~40 px.
- **Idle-hide behaviour:** `viewer/[id]/page.tsx` now tracks `isChromeVisible`
  and a `chromeTimeoutRef`. A `bumpChrome()` callback wired to the section's
  `onMouseMove` primes a 2500 ms `setTimeout` that flips visibility off. Any
  new mouse movement or `onMouseLeave` restores it. Visibility is *derived* as
  `isTopBarVisible = detailTab !== "viewer" || isChromeVisible` so
  Overview/Files/Report/History tabs always keep the strip up. The strip
  animates via `max-h-16 opacity-100` ↔ `max-h-0 opacity-0` with
  `transition-[max-height,opacity] duration-300` — collapses inline so the
  canvas grows to fill the reclaimed space (no absolute overlap with the
  floating viewport overlays).

**Verified:** typecheck silent · build 6/6 · lint 0 errors + 1 known warning.

### Plenum-hidden MEP + X-Ray reveal ✅
The earlier X-Ray change dialed the shell translucent, but the systems were still
below the ceiling — visible in either mode. Confirmed with user via
`AskUserQuestion` that they wanted a **drop ceiling at 3m with systems lifted
into the plenum above**, and **sprinkler / diffuser plates poking through the
ceiling** in normal view.

**`SceneBuilder` changes:**
- **Drop ceiling lowered from y=4 to y=2.7** with a faint 2×2 ft tile grid
  painted on top. Structural walls still 4m tall so the plenum stays enclosed
  from every outside angle. Beams (y=3.8), tie beams (y=3.95), ceiling grid
  (y=3.98) all sit above the drop ceiling now — hidden in normal view.
- **Pipes lifted into the plenum:** supply header 2.85 → 3.4, return 2.4 →
  2.95. Insulation sleeves, flanges, hangers repositioned accordingly. The
  exposed risers, valve wheels + stems, and connecting elbows are **removed**
  — in a finished room those live inside a chase.
- **HVAC diffusers rebuilt** so the collar bridges from the duct bottom
  (y=3.075) down through the ceiling to a plate at y=2.62. Plates + fins
  visible below the ceiling in normal view. Return grille got the same
  collar-through-ceiling treatment.
- **Sprinkler drop-heads extended** — brass body now 1.05m long, spanning
  y=2.575 to y=3.625, so the deflector plate (y=2.55) and fusible bulb
  (y=2.57) hang visibly below the ceiling.
- Electrical cable tray + conduits + wires already sat at y≥3.16, so no
  vertical change needed — all naturally hidden by the drop ceiling.

**Result in normal view:** clean 2.7m finished room — walls, floor, door
frame, wall-mounted control panel with LEDs, three diffuser plates in the
ceiling, five sprinkler heads hanging from the ceiling, one return grille.
Everything else is hidden.

**Result in X-Ray view:** shell dials to opacity 0.18, revealing the full
plenum: chilled-water supply + return headers with insulation and hangers,
HVAC main duct + branch + transition + diffuser collars, electrical cable
tray with 5 colored wire bundles, sprinkler pipe, beams, and columns
passing through.

**Verified:** typecheck silent · build 6/6 · lint 0 errors + 1 known warning.

### Viewer restructure + real X-Ray (user asks) ✅ (superseded — see above)
- **3D shell:** `SceneBuilder.buildBaseRoom()` now closes the room off with a **front
  wall** and a **ceiling** at y=4. Shell materials (floor / all 4 walls / ceiling) are
  tracked in a new `shellMaterials[]` via a `registerShell()` helper. Removed the branch
  pipe I added to `buildPipes` last round — it was reading as "a pipe in the middle of the
  room."
- **Real X-Ray:** new `SceneBuilder.setXrayMode(enabled)` dials `opacity: 0.18`,
  `transparent: true`, and `depthWrite: false` on every shell material only. Interior
  systems (pipes / ducts / conduits / wires / sprinklers) are drawn either way, so the
  toggle actually *reveals* the plenum instead of hiding it. Wired through as a new
  `xrayMode` prop on `Canvas3D` with its own `useEffect`. The bottom-bar toggle relabelled
  from `Systems On/Off` to `X-Ray` / `X-Ray On`.
- **Viewer layout:** left `DetailSidebar` (260px) and right `RightDock` (320px) both
  gone. Content moves to a new **horizontal `ProjectDetailTopBar`** with identity + status
  pill + tabs + capture-provenance chips. `RightDock.tsx` deleted (fully replaced).
  Layers and Measurements now live in a new **`FloatingSidePanel`** popover (320px, top-
  right of the viewport, `max-h-[calc(100vh-9rem)]`), toggled from two new pill buttons
  next to `Export`. The Measurements top-bar tab and the "New Measurement" toggle both
  auto-open the panel to the right sub-tab. The whole viewport is now edge-to-edge for the
  3D canvas.

**Verified:** `npx tsc --noEmit` silent · `npx next build` compiles 6 routes · `npx eslint
src` 0 errors + 1 known warning.

### Wiring + Systems X-Ray toggle ✅ (superseded — see above)
- **Wiring:** `SceneBuilder.buildConduits()` now draws five colored wire bundles (red /
  black / blue / yellow / green) running through the cable tray using
  `THREE.CatmullRomCurve3` + `TubeGeometry` — each wire dips slightly at every drop
  point so the bundle reads as slack cable rather than a straight rod. Small dark
  bundle straps (torus rings) sit at ~2 m intervals. At each drop, two flexible wires
  (red + black) bend down through the elbow to the socket boxes on the floor.
- **X-Ray toggle:** new `Systems On` / `Systems Off` button in `ViewportBottomBar`
  (leftmost, before Splats), backed by a `handleToggleSystems` on the viewer page
  that flips `pipes`, `conduits`, `hvac`, `fire`, and `pointcloud` in one setState
  call. `areSystemsVisible` is derived — the button's state matches whether *any* of
  those layers is currently on. One click empties the room to the base shell; another
  restores every MEP layer.

**Verified:** `npx tsc --noEmit` silent · `npx next build` compiles 6 routes · `npx eslint
src` 0 errors + 1 known warning.

### Polish pass — nav fix, status labels, projects backdrop, 3D scene ✅
**User asks (four):** (1) clicking Dashboard from /projects didn't navigate; (2) status
pills read too generic; (3) /projects needed a construction-themed background; (4) the 3D
scene needed to look better.

**Fixes:**
- **Nav:** `app/projects/page.tsx` rewrote — removed the local `onSelectNav` handler that
  was swallowing menu clicks (it only mutated a local tab state), removed the in-page
  Floor Plan tab (already tech-debt in §6, superseded by `/floorplan/[id]`), and deleted
  `components/FloorPlanView.tsx`. Menu clicks now flow through `AppShell` → `router.push`.
  Cleared 3 of the 4 known lint warnings in the process.
- **Status labels:** `MOCK_PROJECTS.statusLabel` updated per project to something discipline-
  specific (e.g. `Training · RTX 4090`, `3DGS Ready · 1.45M splats`, `Signed Off · Handed to
  Coordinator`, `Draft · Awaiting Capture`, `Queued · 2 of 6 workers`). `ProjectCard.tsx` now
  renders `project.statusLabel` instead of hardcoded single words, with `truncate` on the
  text and shrink-safe dot markers. Filter pill labels on `/projects` also relabelled
  (Complete → "Signed Off").
- **Projects backdrop:** new `components/ProjectsBackdrop.tsx` — isometric building
  silhouette with a tower crane (lattice mast, cabin, jib, hook + cable), 54.00 m dimension
  arrow, drafting compass arc, radial gradient bloom, all at ~10% opacity so content stays
  readable. Sits `-z-0` behind the `/projects` content. Page header rewritten from
  "All Projects · Manage and view your construction sites and scans" (generic) to
  "Projects Portfolio · <n> sites captured · <ready> ready to review · <processing> in
  training · <complete> signed off" (real counts).
- **3D scene:** `Viewer3D/SceneBuilder.ts` substantially expanded — right wall + skirting
  boards; four corner columns with base plinths (was two); perpendicular tie beams;
  ceiling grid drafting lines; painted floor-tile scribe lines; wall-mounted control panel
  with three emissive indicator LEDs; door frame in the right wall; pipe elbows connecting
  risers to header; insulation sleeves on the supply header; hangers rodded to the ceiling;
  branch pipe running perpendicular to the header; HVAC flange bands, trapezoid transition,
  three louvered diffusers on the branch + a return grille; electrical cable tray with
  rails and rungs carrying the conduit runs; sprinkler heads rebuilt as brass bodies with
  deflector plates + fusible bulbs. `Canvas3D.tsx` switched to `PCFSoftShadowMap`, added
  soft-shadow bias config on the key light, exposure bumped to 1.05, and every major solid
  now casts / receives shadows.

**Verified:** `npx tsc --noEmit` silent · `npx next build` compiles 6 routes · `npx eslint
src` now reports 0 errors + **1** known warning (down from 4 — the FloorPlanView unused
imports are gone with the file).

### Step 7 — S7 & S8 Overview / Files / Report tabs ✅
**Created:** `ProjectDetail/OverviewTab.tsx` (4 stat cards + 3D preview card using the hero PNG
+ Layer Summary with per-layer progress bars + Recent Activity feed reusing
`MOCK_NOTIFICATIONS`), `ProjectDetail/FilesTab.tsx` (drag-drop upload zone accepting real
`onDrop` events + file list with per-kind tinted icons, monospace filename, size, upload date,
per-row hover-revealed Download / Delete actions), `ProjectDetail/ReportTab.tsx` (sticky
sub-toolbar with Generate/Export buttons + PDF-style A4-ish preview page with header, site
info stats row, 3D snapshot, executive summary paragraph, flagged-issues register table with
color-coded Change pills).
**Modified:** `lib/mockData.ts` (added `ProjectFile` type + `MOCK_PROJECT_FILES` — 7 seeded
rows spanning PLY, KSPLAT, OBJ, PDF, CSV, PNG, JSON), `ProjectDetail/DetailSidebar.tsx`
(flipped `overview`, `files`, `report` tabs to `ready: true`),
`app/viewer/[id]/page.tsx` (dispatches Overview/Files/Report in the centre pane and hides the
RightDock via a new `isFullWidthTab` flag covering History + these three).

Delivered:
- **Overview:** stats are real (`project.area`, `project.scansCount`, `project.dateCaptured`,
  flagged-issue count from `MOCK_CHANGE_LOG`); Layer Summary shows Plumbing/Electrical/HVAC/
  Fire/Structural with counts + proportional bars.
- **Files:** dropzone highlights on drag-over (`bg-blue-50/60` + solid blue border) and
  accepts native file drops — a dropped file infers its kind from the extension, formats bytes
  into KB/MB/GB, and prepends to the list. Delete removes rows locally. All 7 seeded rows are
  disciplined (real Nerfstudio artefacts + human-authored PDFs/CSVs).
- **Report:** Generate button spins for 900ms then updates the "Last generated" timestamp;
  Export as PDF is a stub button. The preview page is centered in a 820px card with a proper
  header (`Report #BS-2025-04-<id>`), site-info stats row, snapshot with caption, exec summary
  paragraph, and a flagged-issues register table showing all `MOCK_CHANGE_LOG` rows.

**Verified:** `npx tsc --noEmit` silent · `npx next build` compiles 6 routes · `npx eslint src`
0 errors + 4 known warnings.

### Dashboard → Operations Overview ✅ (out-of-order — user brief)
**Follow-up to the workspace-hero pivot.** The hero landing showed one project prettily but
duplicated `/projects → /viewer/[id]`, so `/dashboard` was rebuilt as a real portfolio landing
page. Kept the bespoke top bar (search + four status pills) from the previous iteration.

**Deleted:** `components/DashboardHome/HeroCanvas.tsx`, `ProjectSidebar.tsx`, `ScansStrip.tsx`
(the single-project-focused pieces from the earlier version).
**Created:** `components/DashboardHome/Overview.tsx` (page title bar + KPI row × 4 +
FeaturedActiveCard + QuickActionsCard + Recent Projects 3-mini-card strip) and
`ActivityColumn.tsx` (Recent Activity feed reusing `MOCK_NOTIFICATIONS` + WorkerStatusCard
reusing `MOCK_PIPELINE_STEPS` — worker identity, current-step progress bar, queue list).
**Rewrote:** `app/dashboard/page.tsx` — composes `DashboardOverview` in the left column and
`ActivityColumn` (360px) on the right; wires `NewCaptureModal`.

Everything is derived from real fixtures:
- KPIs count `MOCK_PROJECTS.length` (Total), `.filter(status==="processing")` (Active),
  ready+complete (Ready Models), and `MOCK_CHANGE_LOG.filter(flagged)` (Flagged Issues).
- Featured Active picks the first processing project, falls back to the first project.
- Recent Projects excludes the featured project and shows the next 3 — clicking a
  ready/complete card opens `/viewer/[id]`, others link back to `/projects`.
- Activity feed reuses the 5 most-recent notification fixtures.
- Worker Status reuses the pipeline steps: current in-progress step shows its progress bar +
  detail line; the queue list strikes through completed steps and pulses the active one.

**Verified:** `npx tsc --noEmit` silent · `npx next build` compiles 6 routes · `npx eslint src`
0 errors + 4 known warnings.

### Dashboard hero redesign ✅ (superseded — see above)
**Brief:** `public/images/dashbaord ultimate redesign.png` — a workspace-style dashboard
featuring one project (Sector 4 MEP Room) with a big hero render, floating tool overlays, a
right column of project stats, and a scans strip along the bottom. Uses
`public/images/dashboard background.png` as the render.

**Created:** `components/DashboardHome/TopBar.tsx` (bespoke top bar: hamburger + logo +
search-with-⌘K + 4 status pills + notifications + user block), `HeroCanvas.tsx` (background
image + project identity card + Orbit/Pan/Measure/Section/Compare tool pill + 2D/3D switch +
vertical icon rail + 3 measurement badges + compass rose + floor selector F5–B1 with mini
plan), `ProjectSidebar.tsx` (date button + Export + Project Overview card with 74% progress
bar + Total/Processed/Pending trio + Computer Vision Pipeline list with per-step status +
Quick Stats 2×2 grid), `ScansStrip.tsx` (Scans/Floor Plans/Reports tab strip + 6-thumb grid).
**Created:** `app/projects/page.tsx` — the previous project-grid dashboard, moved verbatim
except for `activeNav="projects"` and a new title component-of-record.
**Rewrote:** `app/dashboard/page.tsx` — composes the new hero layout, keeps the drawer
`Sidebar` for hamburger nav.
**Modified:** `lib/navigation.ts` — `projects` `href` flipped from `null` to `/projects` so the
menu item works.

**Verified:** `npx tsc --noEmit` silent · `npx next build` compiles 6 routes (adds
`○ /projects`) · `npx eslint src` reports 0 errors + 4 known warnings · dev-server smoke:
`/dashboard`, `/projects`, `/viewer/*`, `/floorplan/*` all 200, bad id → 404.

### Step 6 — S4b Comparison View ✅
**Created:** `src/components/ProjectDetail/ComparisonView.tsx` — full-width workspace shown
when the History tab is active. Sub-header with back button + Overlay/Split segmented toggle,
legend row with two dated scan chips, canvas with hand-authored dual-tinted SVG scenes, change-
log table below.
**Modified:** `lib/mockData.ts` (added `ComparisonScan` / `ComparisonPair` /
`MOCK_COMPARISON_PAIR` + `ChangeType` / `ChangeLogEntry` / `MOCK_CHANGE_LOG` — 5 seeded rows),
`ProjectDetail/DetailSidebar.tsx` (flipped `history` tab `ready: true`),
`app/viewer/[id]/page.tsx` (renders `<ComparisonView onBack={…} />` when `detailTab === "history"`
and hides the RightDock while it's active since the comparison is a full-width workspace).

Delivered:
- **Overlay mode:** older scan (blue) painted underneath; newer scan (green) drawn on top and
  clipped with `clip-path: inset(0 0 0 X%)`. Draggable wipe handle with a 36px pill and ↔ arrow
  icon, keyboard-accessible (`role="slider"`, arrow keys nudge 2%), clamped 2–98%.
- **Split mode:** two panes side-by-side, divider between, each labelled with scan name + date.
- Both scans share an isometric MEP schematic. Real differences reveal at the wipe: HVAC duct
  shifted up 12px in the newer scan (the +0.24 m delta), a chilled-water pipe drawn thicker in
  the newer scan (+12 mm OD), a conduit run present in the older scan only (Removed), and a
  sprinkler head + support bracket present in the newer scan only (Added).
- Legend chip stays pinned bottom-left; Fullscreen button bottom-right; top-left/right labels
  in each scan's tint.
- **Change-log table:** Element / Change Type (Added/Removed/Modified with icon + tinted pill) /
  Layer / Delta (monospace) / Flagged (toggleable button, seeded initial state from fixtures).

**Verified:** `npx tsc --noEmit` silent · `npx next build` compiles 5 routes · `npx eslint src`
reports 0 errors + 4 known warnings.

### Step 5 — S6 Notifications panel ✅
**Created:** `src/components/NotificationsPanel.tsx` (380px dropdown, tab bar
All/Scans/Projects/System, list of typed rows with tinted circular icons, footer link).
**Modified:** `lib/mockData.ts` (added `NotificationItem` type + `MOCK_NOTIFICATIONS` — 6
seeded rows spanning scan_processing, scan_completed, measurement_added, comment,
project_archived, scan_failed), `components/Navbar.tsx` (bell button now toggles the panel;
badge count derives from unread items instead of a hardcoded `3`; escape key + click-outside
dismiss).

Delivered:
- Panel opens anchored to the bell (`absolute top-full right-0 mt-2`), max-height capped to
  fit the viewport, tab bar reusing the segmented pill style.
- Rows: tinted circular icon (amber clock / green check / blue ruler / grey message / grey
  archive / red warning), bold title, two-line description, right-aligned relative timestamp
  (e.g. `12m ago`), blue unread dot on the right edge.
- Empty-state message when a bucket has no items.
- `Mark all read` action zeroes the badge and clears the unread dots.
- Bell icon flips to `bg-blue-50 text-[#2563eb]` while the panel is open; a
  `data-notifications-toggle` attribute lets the panel's outside-click listener ignore the
  bell so it doesn't race the toggle.

**Verified:** `npx tsc --noEmit` silent · `npx next build` compiles 5 routes · `npx eslint src`
reports 0 errors + 4 known warnings.

### Step 4 — S2.5 Floor Plan route ✅
**Created:** `src/app/floorplan/[id]/page.tsx` (AppShell fluid, breadcrumb, header strip with
building title + floor tabs + disabled `+ New Capture`, floating legend), plus
`components/FloorPlan/FloorPlanCanvas.tsx` (hand-authored inline SVG blueprint) and
`components/FloorPlan/FloorTabStrip.tsx` (segmented control matching `ViewportOverlays`).
**Modified:** `lib/mockData.ts` (added `BuildingPlan`/`BuildingFloor`/`FloorPlanRoom` types
plus `MOCK_BUILDING_PLANS` — Tower A with 4 floors × 6-7 rooms each, real x/y/w/h geometry in
a 1000×620 viewBox), `lib/navigation.ts` (flipped `floorplan` href to
`/floorplan/tower-a-floors-5-8`), `components/ProjectCard.tsx` (Ready/Complete cards route via
`hasBuildingPlan(id)`: multi-floor → `/floorplan/[id]`, single-room → `/viewer/[id]`).

Delivered:
- Hand-authored SVG plan per floor: outer wall, dashed corridor outlines, per-room fills keyed
  to discipline (MEP / office / conference / utility / lobby / corridor), door swing arcs,
  metric dimension ruler, north-arrow compass, room labels + scan counts.
- Status nodes anchored to each room's centre — green (Ready), teal (Complete), amber
  (Processing with a pulsing SVG ring animation). Hover → white tooltip card with status pill
  + scan count + call-to-action; only Ready/Complete rooms are clickable, Processing rooms show
  a `not-allowed` cursor.
- Every clickable room routes to the parent project's own `/viewer/[id]` — one 3D model stands
  in for all rooms this pass (POC scope).
- Floor tab strip shows floor label + discipline sub-label; active tab surfaces in white.
- Floating legend top-right counts Ready / Processing / Complete for the active floor and
  restates the click-to-open hint. `+ New Capture` is disabled with a mobile-app tooltip.

**Verified:** `npx tsc --noEmit` silent · `npx next build` compiles 5 routes (adds
`ƒ /floorplan/[id]`) · `npx eslint src` reports 0 errors + 4 known warnings · dev-server smoke
test: `/floorplan/tower-a-floors-5-8` → 200, `/floorplan/does-not-exist` → 404.

### Step 3 — S4a Measurements panel ✅
**Created:** `ProjectDetail/MeasurementsPanel.tsx` (Saved / Current / Tools sub-views + pinned
`+ New Measurement` primary button).
**Modified:** `lib/mockData.ts` (added `SavedMeasurement` type and `MOCK_SAVED_MEASUREMENTS`
fixture — 5 rows: length, height, pipe, width, beam), `Viewer3D/Canvas3D.tsx` (extended
`Canvas3DHandle` with `deleteMeasurement(id)` and `clearMeasurements()` — both re-emit
`onMeasurementsChange` so the panel stays in sync), `ProjectDetail/RightDock.tsx` (delegates
the three measurement tabs to `MeasurementsPanel`; the Layers branch is unchanged), and
`app/viewer/[id]/page.tsx` (lifted `isMeasureMode` out of a hardcoded `false` into React state;
toggling it auto-focuses the Current tab; delete/clear route through the canvas handle so 3D
markers and rows tear down together).

Delivered:
- **Saved tab:** search input + 5 seeded rows, each with a tinted type icon, monospace-bold
  value, label, right-aligned timestamp, and a hover-revealed overflow menu.
- **Current tab:** live rows from the canvas session; per-row `Trash2` (delete a single
  measurement) plus a `Clear all` header action.
- **Tools tab:** measure-mode toggle switch, five-type chip grid (only `length` wired — the
  rest are documented as Stage 5), and a session `Clear` button.
- Monospace font only on numeric values (`{value} m`), per acceptance criterion.

**Verified:** `npx tsc --noEmit` silent · `npx next build` compiles (5/5 static pages) ·
`npx eslint src --max-warnings=100` reports 0 errors + the 4 known warnings from §6.

### Step 2 — S3/S4 Project Detail Shell + 3D Viewer ✅
**Created:** `ProjectDetail/DetailSidebar.tsx` (260px, 6 tabs, capture provenance),
`ProjectDetail/ViewportOverlays.tsx` (view toggle, 6-icon tool rail, axis gizmo, bottom bar),
`ProjectDetail/RightDock.tsx` (320px, Saved/Current/Tools/Layers), `StatusPill.tsx`
**Rewrote:** `viewer/[id]/page.tsx`, `Viewer3D/Canvas3D.tsx`
**Modified:** `Viewer3D/SceneBuilder.ts` (light theme + `RenderMode` + `applyState()`)

Delivered: light viewport, dual camera with true orthographic 2D, render modes
(Textured / Mesh / Point Cloud), working zoom/reset/fit via imperative handle, orbit-tracking
XYZ gizmo, live metric coordinate readout, fullscreen, export modal, functional Layers tab.

**Fixed two real bugs:** `/viewer/<bad-id>` silently fell back to `MOCK_PROJECTS[0]` (now
`notFound()`); click-vs-drag compared against the last mousemove instead of the drag origin, so
slow drags registered as measurement clicks.

**Verified:** tsc clean · build ok · eslint 0 errors · routes `200/200/200/404` · SSR output
contains real project name, detail nav and layer panel.

---

## 5. Next steps

Ordered per `POC_requirements.md` §4. **Do one per session/turn.**

### Step 8 — S9: Empty & error states ◀ NEXT
Empty search results, empty measurements, failed-scan state, offline. Lowest priority.

---

## 6. Known issues & tech debt

| Issue | Location | Notes |
|---|---|---|
| **Orphaned dead code** | `Viewer3D/ViewerHUD.tsx` | The retired dark HUD. Nothing imports it. User declined deletion once — **ask before removing.** |
| **List view does nothing** | `dashboard/page.tsx` | `viewMode` state drives only button styling; the grid is always 3-col. Either implement the list layout or remove the toggle. |
| **`globals.css` conflicts** | `src/app/globals.css` | Duplicate `--background` declaration, plus a `prefers-color-scheme: dark` block setting `#0a0a0a`. Currently inert because `layout.tsx` hardcodes `bg-[#f8fafc]` on `<body>` — but it is a live trap. |
| Hand-written scan cards on Vercel | `src/lib/mockData.ts` | `scan-008` opens the published `r1116w9`; `newroom-scan` (git-tracked `newroom/`, not published) is hidden there by design. Published card dates come from TRAINING.md headings naming the tag; scan #1 (`umair`, R-029 has no tag in its heading) shows the publish date. |
| Unused viewer overlays | `ProjectDetail/ViewportOverlays.tsx` | Since D10 (2026-11-25) only `AxisGizmo` is used; `ViewModeToggle`, `ViewportToolRail`, `ViewportBottomBar` are dead code (kept; ask before removing). |
| 1 pre-existing lint warning | `ExportModal.tsx:29` | Unused `filename` param. Harmless; clean up when touching the file. (FloorPlanView deleted — its 3 warnings gone with it.) |
| Non-functional controls | dashboard date-range button, `View all activity →` footer link in the notifications panel, "Export as PDF" in `ReportTab.tsx` | Bell is now wired (Step 5); the rest stay stubs. `Generate Report` in ReportTab shows a spinner + updates the timestamp but doesn't produce a file. |
| Search is shallow | `dashboard/page.tsx` | Filters name/block/floor only. |
| Dashboard KPI deltas are static strings | `components/DashboardHome/Overview.tsx` | Each KPI card shows a helper caption ("+2 this month", "Training on RTX 4090", …). The number itself is real (derived from fixtures) but the caption is fixed text — swap in real trend data when there is any. **2026-11-30 (D-110, PR #47):** on the deployed site replaced by values from the listed scans; still static in local mode. |
| Every floor-plan room opens the same 3D model | `components/FloorPlan/FloorPlanCanvas.tsx` (`openRoom`) | POC scope — clicking any room routes to the parent project's own `/viewer/[id]` rather than a per-room scan. Wire per-room `targetProjectId` on `FloorPlanRoom` when real per-room captures land. |
| Non-length measurement types are inert | `ProjectDetail/MeasurementsPanel.tsx` (Tools tab) | The five-chip grid shows length/height/pipe/width/beam but only `length` maps to a canvas mode — the others render for demo completeness and ship in Stage 5. |
| Saved-measurement overflow menu is inert | `ProjectDetail/MeasurementsPanel.tsx` (Saved tab) | The `…` button on saved rows is present but not wired (no rename/export/delete actions yet). |
| Nav items are inert | `lib/navigation.ts` | Projects/Scans/Reports/Team/Settings have `href: null` by design until built. |
| ~~Mock-scene controls on real scans~~ | `viewer/[id]/page.tsx` | Resolved 2026-10-24: hidden for splat projects. Bring back once real semantic layers exist. |
| ~~148 MB PLY over HTTP~~ | `public/splats/` | Resolved 2026-10-24: served as 12.5 MB `.spz`. |
| Hover / click picking is slow on big scans | `Viewer3D/SplatCanvas.tsx` | `raycastable: true` makes every mouse move (hover readout, and now the measure preview) raycast all splats on the CPU: 0.6 - 0.9 s stalls on a 2.5 M-splat scan on an integrated GPU (measured 2026-11-30: 25 frames in 6 s of dragging, 159 with picking off). The fix is on Tayyab's unpushed `fix/viewer-perf`. |
| Small fixture markers | `Viewer3D/SplatCanvas.tsx` | Markers are 4.5 cm spheres, so clicking one in 3D needs a close view; the list in Scan Layers is the reliable way. |
| Scan #8 bundle exists only on the Ubuntu PC | `mockData.ts` (`scan-008`) | `public/scans/scan_008_7b486c855ed6_r1116w9/` is gitignored (D-061), so on any other machine `/viewer/scan-008` cannot load the scan. The scan #8 layout also covers two small rooms next to the main one (see `plan.png`). |
| Auto-listed scans need a Node server | `src/lib/scanBundles.ts`, `src/app/api/scans/` | The list is read from disk on each request, so it works with `next dev` / `next start`, not a static export. Each machine lists only its own bundles (gitignored, D-061). Cards say "Scan #N · tag" because room names are not recorded anywhere yet. `/viewer/run-<unknown>` answers 200 first and then shows the not-found page on the client. |
| Sign-in limits | docs/SECURITY.md §8.7 | Revocation (logout) and the login rate limit are in memory, per server process (not tested on Vercel); without a proxy header all clients share one rate-limit bucket; the bucket stays public (Tier 2); a Secure cookie is not stored over plain http on a LAN address (`AUTH_COOKIE_SECURE=0` for that test); Vercel needs `AUTH_SESSION_SECRET` / `AUTH_USERS` or every protected page answers 503. |
| Card pictures are not optimised | `ScanThumbnail.tsx` | Since 2026-12-03 only `/images/*` go through Next's image optimiser; plan / thumbnail pictures are sent as they are (small PNG / JPG), because the optimiser fetches without the session cookie. |
| Missing project thumbnails | `public/thumbnails/` | All pre-existing fixtures point at `/thumbnails/card*.jpg`, which do not exist. `newroom_v6.jpg` (the Living Room card) is not on the Ubuntu PC either (2026-11-19: only `scan_008_plan.png` is there). |

---

## 7. Screen map status

| # | Screen | Status |
|---|---|---|
| S1 | Sign In | ✅ Done |
| S2 | All Projects dashboard | ✅ Done — **moved to `/projects`**. `/dashboard` is now the redesigned hero (see D8). |
| S2.5 | Floor Plan | ✅ Done (POC: all rooms route to the parent project's viewer) |
| S3/S4 | Project Detail Shell + 3D Viewer | ✅ Done |
| S4a | Measurements panel | ✅ Done |
| S4b | Comparison View | ✅ Done |
| S6 | Notifications | ✅ Done |
| S7 | Overview tab | ✅ Done |
| S8 | Files / Report tabs | ✅ Done |
| S9 | Empty / error states | ⬜ Step 8 |

---

## 8. Changelog

- **2026-12-03** — Sign-in form prefill for testing (Zaid): `NEXT_PUBLIC_LOGIN_PREFILL_EMAIL` / `_PASSWORD` from the gitignored `.env.local` fill the form (empty when unset; public values, never set them on a deployed site). The account still has to exist in `AUTH_USERS`; nothing else changed.
- **2026-12-03** — Sign-in and route authorization (Tier 1, `feature/web-auth`, not merged): signed httpOnly session cookie, scrypt accounts and `admin` / `viewer` roles from `AUTH_USERS`, `src/proxy.ts` with a rule for every route (default deny), CSRF origin check, login rate limit, safe `?next=`, Sign out in the menu and top bars, no prefilled credentials; tests and attack pass in docs/SECURITY.md §8.

- **2026-12-02** — The scan viewer accepts pre-built level-of-detail files: a group url ending in `.rad` (Spark's `build-lod`) is loaded without a `lod` flag (`SplatCanvas.tsx`, repo R-202). Nothing in the pipeline produces them: they are 2.2 - 4.0 x the bytes of the `.sog` bundle, which only pays on a fast link (load 9.3 → 2.7 s locally, but 16.1 → 13.7 s at 50 Mbit/s and 37.9 → 58.8 s at 10 Mbit/s). `tsc` silent; not checked: a phone, measuring on a `.rad`.

- **2026-12-02** — `?lod=auto` reacts sooner when frames are slow: a decision window also closes after 600 ms of moving frames (`?lodWindowMs=`, 0 = old; `adaptiveBudget.ts`, `lodConfig.ts`, `SplatCanvas.tsx`, branch `feature/lod-startup`, repo R-201). Stress window, 2.5 M scan: 149 / 159 frames in a 6 s drag against 107 / 111, frames over 50 ms 27 against 36 - 39; normal window unchanged; the stutter is shorter, not gone. `tsc` silent, eslint 0 problems on the three files, `next build` ok, `node --test` 13 pass; not checked: the picture (no image comparison), a phone.

- **2026-12-02** — Level of detail stays opt-in (repo D-129, OD-22 closed); no code change. A phone test is still open.

- **2026-12-01** — Level of detail and an adaptive splat budget in the scan viewer (`?lod=`, `?stats=1`, opt-in, `feature/viewer-lod`, R-166): the 2.5 M-splat scan drags at 16.7 ms instead of 33 ms on an Intel Iris Xe with `?lod=auto`; measuring under LoD is not exact; not tested on a phone.

- **2026-11-26** — Viewer lag on heavy scans fixed (hover raycast only at rest, throttled gizmo, pixel ratio 1.5, WebGL context-loss recovery); measured 195 → 15 ms worst frame on scan #7.

- **2026-11-30** — Header subtitle on the deployed site is neutral "Final-year project" (Navbar always; dashboard top bar keeps "FYP demo workspace" only in local mode, D-102 / D-103).

- **2026-11-30** — Dashboard (D-110, PR #47, not merged): on the deployed site the status pills, KPI captions, flagged issues, demo activity, worker card, bell badge, New Capture and demo quick actions are replaced by real values from the listed scans (Scans Online, Labelled Rooms, Latest Scan, Recently Processed, newest scan as featured card) or hidden; local mode unchanged. CI green; eslint + `next build` green locally; headless screenshots desktop + 390 px in both modes looked at; "1 scans" → "1 scan" fixed (942fcb0). Not checked in a real browser or on a phone; phone-width thumbnails were blank in the headless capture. Open: "FYP demo workspace" under the team chip.

- **2026-11-30** — Measurements are drawn on the scan (constant-size markers, line, "#n · distance" label, live preview, Esc to cancel); a side-panel row returns to the viewpoint where it was made.

- **2026-11-25** — Full-window 3D viewer with floating controls (D10); placeholders removed from real scans (sample measurements, fake export, sample tabs).
- **2026-11-25** — `scan-009-dense` (R-128), `scan-009-planes` (R-126), `scan-009-planesnap` (R-125), `scan-009-r120` added to the project list.
- **2026-11-23** — `scan-009-poseopt` (R-122, loop-closed cameras refined during training, all frames) added to the project list.
- **2026-11-22** — `scan-009-loops` (R-099, camera-path loops closed, all frames) added to the project list.
- **2026-11-21** — `scan-009-depthfill` (R-092, filled depth priors + path pruning) added to the project list.
- **2026-11-20** — `scan-009-tracks` (R-081, camera path corrected with video point tracks) added to the project list.
- **2026-11-19** — Wall-gap openings (`doorway`, `window opening`) and no-roof / open-outline flags shown in cards and Scan Layers.
- **2026-11-19** — Projects tab lists every processed scan bundle in `public/scans/` (`/api/scans`, `/viewer/run-<folder>`).
- **2026-11-18** — Scan #8 (R-039) added as its own project `scan-008`; the plan image is its thumbnail.
- **2026-11-19** — `scan-009-loop` (R-071, loop-closed sensor camera path) added to the project list.
- **2026-11-18** — `scan-009-gyro` (R-047, gyro-checked cameras) added to the project list.
- **2026-11-15** — Real models added to the project list: `bedroom-scan` (labelled), `lecture-hall-scan`, `scan-009` (partial), `scan-009-posefree` (R-046), `newroom-v9e2e`, `newroom-v6`, `newroom-v3`; local model files git-ignored.
- **2026-11-12** — Fixture size card in Scan Layers (width, height, area, heights above floor, wall) and clickable fixture markers (FR10).
- **2026-11-06** — `newroom-scan` no longer points at the unused `/splats/newroom_v6.spz`; the file is out of git (CI 10 MB limit).
- **2026-11-03** — `public/scans/newroom/` regenerated with v10 labels (15 fixtures: 6 doors, tube light class); `FIXTURE_COLORS` gains "tube light".
- **2026-10-27** — Scan Layers panel (groups, tint, fixtures with fly-to, wall areas) and Mesh render mode on `newroom-scan`.
- **2026-10-27** — `SplatCanvas` loads labelled scan bundles (class groups, tint, fixture markers, mesh mode, `flyTo`).
- **2026-10-24** — Splat projects hide the mock-only X-Ray / render-mode / splat toggle / Layers controls.
- **2026-10-24** — Splat scan served as compressed `newroom_v6.spz` (12.5 MB, Spark `transcodeSpz`) instead of the 148 MB PLY.
- **2026-10-24** — Real Gaussian-splat scan viewer (`SplatCanvas`, Spark 2.3.1) + `newroom-scan` fixture with the v6 living-room model.

- **2026-09-10** — Extracted plan now reuses Tower A Floor 5: rather than
  showing an Unsplash blueprint image, `ReadyForCaptureViewport` renders
  `MOCK_BUILDING_PLANS[0].floors[0]` via `FloorPlanCanvas` with a new
  `hideStatusNodes` prop (skips the coloured dots + disables room click
  routing). Cohesive with the rest of the app — same walls, doors, dimension
  ruler, compass, room labels as `/floorplan/[id]`. The unused Unsplash
  image at `/public/floorplans/site-plans-level-01.jpg` was deleted (folder
  kept for future assets).
- **2026-09-10** — New Project pipeline shipped: `/projects/new` empty-state
  dropzone → `OcrSimulationModal` with the three spec'd terminal log lines →
  `ReadyForCaptureViewport` with a real Unsplash blueprint at
  `/public/floorplans/site-plans-level-01.jpg`, persistent navy field-sync
  banner, and a `SIMULATE MOBILE UPLOAD` dev toggle that drops an Amber node
  at (54%, 72%) which flips Green after 3 s and links to
  `/workspace/boiler-room`. New route `/workspace/boiler-room` re-uses the
  existing viewer (named export from `/viewer/[id]`) with a rebranded
  project. Old `CreateProjectModal.tsx` deleted; `New Project` becomes the
  primary create action on `/projects`, `New Capture` demoted to secondary.
- **2026-09-10** — User-uploaded floor plans end-to-end: `lib/userPlans.ts`
  (localStorage store, SSR-safe, versioned envelope), `CreateProjectModal`
  (PNG/JPG/SVG ≤ 5 MB, natural-dim reader, save routes to
  `/floorplan/<new-id>`), image-mode branch in `FloorPlanCanvas` (stretched
  `<image>` + invisible hit-boxes + haloed nodes), `FloorPlanEditor`
  (click-to-add rooms via inverse-CTM, pointer-captured drag with 4 px
  threshold, per-room details panel including a `MOCK_PROJECTS` target
  picker), `UserPlanCard` (grid tile with plan-image thumbnail + delete
  confirmation), `/projects` now surfaces user plans first when filter is
  `all` and refreshes on modal close, `/floorplan/[id]` rewritten async +
  `Edit Rooms` toggle for `plan.isUserCreated`. Per-room `targetProjectId`
  added to `FloorPlanRoom`.
- **2026-09-09** — Minimal top strip + idle-hide: `ProjectDetailTopBar` slimmed
  from ~64 px to ~40 px (icon block removed, tighter tab pills, provenance
  compressed to two mono chips). Auto-hides after 2500 ms of no mouse movement
  while in the 3D viewer tab; any mousemove or leave restores it. Uses a
  `max-height` collapse so the canvas fills the reclaimed space without
  overlapping the floating viewport overlays.
- **2026-09-09** — Plenum-hidden MEP + X-Ray reveal: dropped the ceiling from
  y=4 to y=2.7 (added tile grid), lifted the pipe headers into the plenum
  (supply 2.85→3.4, return 2.4→2.95), removed the exposed risers/valves/elbows
  that don't belong in a finished room, extended HVAC diffuser collars and
  sprinkler drop bodies so their plates/deflectors poke visibly below the
  ceiling. Normal view = clean finished room; X-Ray reveals the full MEP
  plenum above.
- **2026-09-09** — Viewer restructure (user brief): closed the 3D room off with a front
  wall + ceiling; removed the mis-placed branch pipe; rewrote the X-Ray toggle so it now
  dials only the *shell* to translucent (`opacity 0.18`, `depthWrite: false`) via a new
  `SceneBuilder.setXrayMode` and a matching `xrayMode` prop on `Canvas3D`, keeping every
  MEP system drawn either way. Rebuilt the viewer layout: dropped the left `DetailSidebar`
  and right `RightDock` in favour of a horizontal `ProjectDetailTopBar` (identity + tabs +
  capture provenance) and two floating popovers (`FloatingSidePanel` for Layers and
  Measurements) triggered from pills next to Export. Bottom-bar toggle relabelled to
  `X-Ray`. `RightDock.tsx` deleted.
- **2026-09-09** — Added electrical wiring to the 3D scene (5 colored wire bundles in the
  cable tray as `TubeGeometry` along a Catmull-Rom curve with per-drop dips + 2-wire
  drops to socket boxes + torus straps) and a **Systems On/Off** X-Ray toggle in the
  viewport bottom bar that flips every MEP layer (pipes, conduits, HVAC, fire, point
  cloud) in a single click.
- **2026-09-09** — Polish pass (user asks): fixed Dashboard nav from /projects (removed the
  local `onSelectNav` that intercepted menu clicks; retired the in-page FloorPlan tab and
  deleted `FloorPlanView.tsx`); replaced generic one-word status labels with discipline-
  specific phrasing (`Training · RTX 4090`, `3DGS Ready · 1.45M splats`, etc.) and wired
  `ProjectCard` to render `project.statusLabel` instead of hardcoded text; added
  `ProjectsBackdrop` (isometric building silhouette + tower crane + drafting arc behind
  /projects); rewrote the /projects header to show real counts. Enriched the 3D scene
  substantially (right wall + skirtings, four corner columns with plinths, tie beams,
  ceiling grid, floor tile scribes, control panel with LEDs, door frame, pipe elbows +
  hangers + insulation sleeves, HVAC bands + transition + three louvered diffusers + return
  grille, electrical cable tray + drops + sockets, proper brass sprinkler heads with
  deflectors) and switched to `PCFSoftShadowMap` with a tuned shadow bias.
- **2026-09-09** — Step 7: S7 & S8 tabs — Overview (4 real-data stat cards + 3D preview +
  Layer Summary with proportional bars + Recent Activity feed), Files (native drag-drop that
  infers kind from extension + 7-row list with per-kind tinted icons and hover Download /
  Delete), Report (PDF-style preview card with header/stats/snapshot/summary/flagged-issues
  register + Generate Report spinner + Export as PDF stub). All three centre-pane tabs hide
  the RightDock via a new `isFullWidthTab` flag.
- **2026-09-09** — Project thumbnails swapped for real photos from Unsplash (free license, no
  attribution required). Six 1200-wide JPEGs downloaded to `public/thumbnails/` via the
  Unsplash download endpoint and referenced from `MOCK_PROJECTS` (paths flipped from `.png`
  to `.jpg`). Old placeholder PNGs deleted. Photo IDs recorded below (D7 is unchanged — that
  decision covers floor-plan blueprints, not project photos).
  - `card1_mep.jpg` — Unsplash photo `2nsQWyPU6tw` (Sector 4 MEP Room)
  - `card2_tower_a.jpg` — Unsplash photo `fNILto8puuU` (Tower A - Floors 5-8)
  - `card3_west_wing.jpg` — Unsplash photo `IB0VA6VdqBw` (West Wing)
  - `card4_parking.jpg` — Unsplash photo `HfSJz23_BOM` (Parking Garage)
  - `card5_north_tower.jpg` — Unsplash photo `NMrUtSA7094` (North Tower)
  - `card6_east_wing.jpg` — Unsplash photo `kK7uPfb2YWU` (East Wing)
- **2026-09-09** — Dashboard → Operations Overview: reverted the workspace-hero landing to a
  real portfolio dashboard (KPIs · Featured Active · Quick Actions · Recent Projects · Recent
  Activity · Worker Status), all derived from existing fixtures. Kept the bespoke top bar with
  search + four status pills. Decision D8 replaced.
- **2026-09-09** — Dashboard hero redesign (out-of-order, user brief): `/dashboard` becomes a
  project-workspace hero for Sector 4 MEP Room built from
  `public/images/dashboard background.png`, with tool pill, 2D/3D toggle, icon rail,
  measurement callouts, compass, floor selector, right column of project stats + pipeline +
  quick stats, and bottom Scans/Plans/Reports strip. Old project-grid moves to `/projects`;
  Projects nav item finally has a real href. Decisions D8 + D9 recorded.
- **2026-09-09** — Step 6: S4b Comparison View — Overlay wipe + Split View toggle, draggable
  keyboard-accessible wipe handle, hand-drawn isometric MEP scenes tinted per scan showing real
  differences (shifted duct, thicker pipe, removed conduit, added sprinkler/bracket), change-log
  table with Added/Removed/Modified pills and per-row Flag toggle. Reached from the History
  tab; hides the RightDock while active.
- **2026-09-09** — Step 5: S6 Notifications panel — 380px dropdown from the bell with
  All/Scans/Projects/System tabs, 6 typed seeded items, unread badge derived from fixtures,
  `Mark all read`, click-outside/Escape dismissal. Bell no longer hardcodes `3`.
- **2026-09-09** — Step 4: S2.5 Floor Plan route (`/floorplan/[id]`) with hand-authored SVG
  blueprint (walls, doors, dimensions, north arrow), 4-floor Tower A fixture, floor tab strip,
  clickable status nodes with hover tooltips, floating legend, disabled New Capture. All rooms
  currently open the parent project's own viewer (POC scope). `hasBuildingPlan` decides whether
  a project card routes to the plan or straight to the 3D viewer.
- **2026-09-09** — Step 3: S4a Measurements panel wired into RightDock — Saved (5 seeded rows),
  Current (live session rows w/ per-row delete + Clear all), Tools (measure-mode toggle, type
  chips, session clear). Lifted `isMeasureMode` into state; extended `Canvas3DHandle` with
  `deleteMeasurement`/`clearMeasurements`.
- **2026-09-09** — Step 2: S3/S4 Project Detail Shell + light 3D viewer; orthographic 2D; render
  modes; axis gizmo; fixed bad-id fallback and drag-as-click bugs. Decisions D2–D7 recorded.
- **2026-09-09** — Step 1: `AppShell` + centralised navigation config; Sidebar/Navbar refactor;
  fixed dead Recent Sites clicks. Decision D1 recorded.
