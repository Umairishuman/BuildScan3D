# BuildScan 3D: usability (HCI) principles and review

2026-11-28 · written by Tayyab's agent at Tayyab's request ("look into refining the web viewer and the mobile app in
terms of usability, ensure good HCI principles"). The principles both apps follow, what a review against them found,
what was changed (branch `feature/ux-security`), and what is still open. Nothing here has been tested with users yet:
the changes follow established guidelines and were checked in a headless browser (web) or by reading the code, a build
and Android lint (app; not run on a phone). The UAT walkthrough (FINAL_PLAN M3) is where they get tested with people.

## 1. Principles

We use Nielsen's ten usability heuristics as the checklist, WCAG 2.2 level AA for accessibility, and the Android /
Material guidelines for the phone app. The ones that matter most for a capture-and-view product:

| # | Principle | What it means here |
|---|---|---|
| H1 | Visibility of system status | Long steps (loading a 40 MB scan, recording, uploading, processing) always show what is happening and how far along |
| H2 | Match with the real world | Metres, rooms, walls, "first point / second point"; no internal names (`scan.json`, splat groups) in messages |
| H3 | User control and freedom | Every mode can be left the same way (Esc, the same button again, Back); half-finished actions can be abandoned cleanly |
| H4 | Consistency and standards | One look for floating controls, one meaning for colours (green good, amber warning, red bad / recording) |
| H5 | Error prevention | Confirm destructive actions; ignore accidental double taps; grey out what cannot work, with the reason |
| H6 | Recognition rather than recall | Every shortcut and gesture listed on demand; labels and tooltips name the key |
| H7 | Flexibility and efficiency | Keyboard shortcuts for frequent users, touch gestures on phones, nothing required to learn first |
| H8 | Minimalist design | Only working controls on real scans (D10); hints disappear once they have done their job |
| H9 | Help users recover from errors | Say what happened in plain words and what to do next, offer a retry; technical detail on request |
| H10 | Help and documentation | A Controls panel in the viewer; step-by-step USB / Wi-Fi help in the app's Server tab |
| A1 | Perceivable | Text contrast ≥ 4.5:1; status never by colour alone; screen readers get labels and live announcements |
| A2 | Operable | Everything reachable by keyboard with a visible focus; touch targets ≥ 44 px (web) / 48 dp (Android); reduced motion honoured |

## 2. Web viewer: review and changes

| Found (2026-11-28) | Principle | Change |
|---|---|---|
| "Loading Gaussian splat scan…" with no progress; a 40 MB scan looked frozen for seconds | H1 | Download progress in MB with a bar, then "Preparing the splats…" (Spark `onProgress`) |
| A failed load showed `Could not load the scan: Error: …` and no way forward | H9 | Plain message by cause (offline, not on this server, 3D graphics unavailable, other), **Try again** and **All projects** buttons, raw error under "Technical details" |
| Measuring: one fixed sentence; no way to see which point was next; stopping halfway left a lone marker | H1, H3 | Prompt says "click the first point" / "now click the second point" / "Dimension #1: 2.34 m · click a new first point"; Esc or the button stops; the orphan point is removed |
| No keyboard way out of panels or modes | H3, A2 | Esc backs out one step: stop measuring → close panel → close details; popups close on Esc and outside click |
| Shortcuts existed only for the camera (W/A/S/D) and were not discoverable | H6, H7 | M, L, T, R, I, F, ? shortcuts (ignored while typing); every tooltip names its key; a Controls panel lists all keys and touch gestures |
| The controls hint stayed on screen forever, mouse wording on phones | H8, H2 | Hint hides after the first drag / scroll / key; touch wording on touch screens |
| Phones (390 px): the tool buttons overlapped the name chip; panels wider than the screen; the measurements list covered the model being tapped; 36 px buttons | A2, H8 | Tools one row lower on phones; panels fit the width; on phones the list opens when measuring stops and each result shows in the prompt; 44 px targets on touch screens |
| Keyboard focus invisible; greyed-out buttons skipped by the keyboard so their reason could not be read; light-grey labels below AA contrast | A1, A2 | Global `:focus-visible` outline; greyed buttons focusable with the reason as their label; labels darkened (#94a3b8 → #64748b) |
| Animations ignored the system "reduce motion" setting | A2 | All animations and transitions off under `prefers-reduced-motion` |
| Sign-in claimed "256-bit encrypted" and "SOC 2 compliant" | H2 (honesty), SECURITY W4 | Replaced by what is true: no accounts yet, published scans are public |

Checked (2026-11-28): `tsc` silent, eslint 0 errors (1 known warning), `next build` ok; headless Chrome (software
rendering) at 1440 × 900 and 390 × 844 with touch emulation, scan #7 from the R2 bucket: loads, hint, Controls panel
(`?`), Esc, measuring prompt on the phone layout; no console errors. **Not checked:** a real phone, a screen reader,
measuring clicks end to end (headless), weaker GPUs.

## 3. Phone app: review and changes

| Found (2026-11-28) | Principle | Change |
|---|---|---|
| Record button was a bare `View`: screen readers saw nothing; a double tap started and at once stopped a recording | A1, H5 | Labelled, focusable control ("Start recording" / "Stop recording", announced); taps within 1 s of a start / stop ignored |
| "Failed to start recording" with no next step; failure to create the log files returned silently | H9, H1 | Messages say what to try (close other camera apps, free storage); the silent case now shows a message |
| Buttons 36 – 44 dp tall, settings icon with no touch area and no label | A2 | Every button ≥ 48 dp; settings 48 dp with a label; back button 48 dp |
| Bottom bar read "Capture, Capture" (icon + label) and did not say which tab was selected | A1, H4 | Icon decorative, item reads "Capture tab, selected" |
| Server connection changes were shown only in colour / text, not announced | A1, H1 | Connection line is a polite live region |
| Already good, kept | | Colour-coded quality banner with words (not colour only), vibration when quality turns bad, coverage overlay, stop dialog with a quality verdict and next actions, delete confirmation, USB steps in plain words |

Checked (2026-11-28 17:2x, 3070 PC, JDK 17 as in CI): `gradlew assembleDebug` builds; `gradlew lintDebug` 0 errors,
125 warnings, none new in kind: 93 hard-coded / concatenated UI text (internationalisation, not planned), and of the
accessibility / security ones: `InsecureBaseConfiguration` (intended: plain HTTP to the PC server on the LAN, SECURITY
A8 / OD-20), `DataExtractionRules` (deprecation note; backups are already off, `allowBackup="false"`), `Autofill` (the
server address field has no autofill hint) and `ClickableViewAccessibility` (`TapHelper`, the ARCore sample's tap
helper, does not call `performClick`; taps on the camera view are no longer used for anything). **Not checked:** run on
a phone, TalkBack.

## 4. Still open

- A first-run walkthrough in the app (three screens: hold the phone upright, walk slowly along the walls, keep corners
  in view) instead of relying on the live banner alone.
- Upload progress in the app as time left, not only percent (needs the server's byte counter).
- Viewer: undo for deleting a measurement; measurement labels drawn in 3D next to the line.
- A usability test with 3 – 5 people who have not seen the product (task: open a scan, measure a wall, find a socket),
  with time per task and errors, for the report's evaluation (UAT, FINAL_PLAN M3).
