# Demo script (video and live demo)

Draft, 2026-11-30 (Tayyab's agent), for the team to change. About 4 minutes. Not rehearsed. Record the video (R5) with it
and keep the recording as the fallback for the live demo (R6).

## Before

- Viewer started on the demo PC only (`npm run start -- -H 127.0.0.1 -p 4173` in `prototype/web-ui`, after `npm run build`).
- The code is `feature/integration` or `master` with everything merged (Controls panel, "height unknown", measurement
  markers).
- Both bundles open once so they are cached: `newRoomAttemptSadness_auto1` (R-136), `scan_009_057ed3beb4fc_auto4`
  (R-145, D-122). Check that scan_009 shows **no** room height.
- The processed result is prepared: a run takes 72 - 106 minutes, so nobody waits for it on stage. Say so.
- Phone charged, app installed, USB cable.

## Script

| Time | Who | Show | Say |
|---|---|---|---|
| 0:00 | Umair | Phone, app home screen | "An ordinary Android phone, no LiDAR." |
| 0:15 | Umair | 20 s of recording: live quality banner, coverage dots, stop dialog | "The app tells you when you move too fast or the view is too dark." |
| 0:50 | Umair | Upload over USB, Server tab | "The video and its sensor data go to the processing server." *(Only claim that it starts the automatic pipeline if M1 is done.)* |
| 1:15 | Tayyab | `auto.json` of R-136 | "One command. The pipeline chose its own recipe and wrote down why. This room took 106 minutes on an RTX 3070." |
| 1:35 | Zaid | Viewer: R-136, orbit, layers on / off, mesh | "Walls, floor, ceiling, doors, sockets, each its own layer." |
| 2:15 | Zaid | Measure the room length | "The tape says 6.700 m. The automatic plan says 6.575 m, 1.86 % short." *(The plan's number; read out whatever the click gives.)* |
| 2:45 | Tayyab | Viewer: R-145 (scan_009) | "Blank walls: normal SfM placed 87 of 5,629 frames. The phone's sensors carry the path." |
| 3:20 | Tayyab | Same, layer panel | "Height unknown: the pipeline could not see the ceiling reliably, so we do not show a number. ALIKED matching was switched on by hand for this one." |
| 3:40 | all | Slide "Limits" | Targets missed, what was tested and what was not. |

## If something fails

| Failure | Do |
|---|---|
| Viewer does not load | Play the recorded video |
| Phone does not connect | Show the recorded upload, go on at 1:15 |
| A measurement looks wrong | Say the number that is shown; do not retry until it fits |
