# Feedback from the FYP-1 final defense

Written down 2026-12-23 from what Tayyab reported. The defense date and the evaluators' names are not recorded here. The feedback is
Tayyab's summary, not a transcript. Points under "Known so far" and "To settle" were added from the project records and are not the evaluators' words.
Open items: [STATUS.md](STATUS.md) §7.12.

**Overall:** the instructors thought that the majority of the main work was done, and rated it as good.

## 1. Socket labels on the construction-site scans are wrong

**Feedback:** evaluators found errors in the socket labels on the construction-site scans: some sockets were missed, some were mislabelled. They
suggested fixing this.

**Known so far**
- The label rules were tuned on one furnished room (newRoom) and are scored on the same room; there is no independent score (STATUS §7.5).
- Scan #7 (building site, bare brick): all 29 candidates, 14 of them sockets, were rejected (R-040). The records call 0 fixtures "most likely right".
  That was never confirmed and has to be checked again in the light of this feedback.
- The CLIP check has thin margins around its 0.5 threshold (STATUS §7.5).

**To settle:** which scans and which sockets the evaluators meant; what counts as a socket on a site (finished plate, empty back box, conduit end).

**Done when:** the sockets of the construction-site scans are listed by hand, and missed and wrong labels are counted before and after the fix.

## 2. Inspectors and users need a way to communicate

**Feedback:** one evaluator suggested a way for the different inspectors / users to communicate within the website or app.

**Known so far:** nothing of this kind is built. It needs to know who is writing, so it depends on the web sign-in (`feature/web-auth`, not merged,
kept for FYP-2 by D-132), and on a place to store data (the online site only serves files from R2).

**To settle (team):** the form. For example comments pinned to a point, wall or fixture in the 3D model, with replies and an open / resolved state; or
a discussion per scan; or a chat. Website only, or the app too.

## 3. Live demo at the FYP-2 mid evaluation (8th semester), result within 20 minutes

**Feedback:** one evaluator wants a live demo next time. So a scan has to connect and upload without trouble, and the 3D model has to be ready
quickly: **within 20 minutes** of the scan.

**Known so far**
- An automatic run typically takes 70 - 90 min on the RTX 3070 (FUTURE_WORK.md on `docs/future-work`). NFR3 (60 s video in 15 min on an RTX 4090) is not met.
- SfM is no longer the largest obstacle: `--max_features 2048` took 17.3 instead of 167.1 min on scan #8, a long recording (R-235; one room).
- The complete phone test (record, upload, process, view) is not recorded as done (STATUS §7.10).

**To settle (team):** whether the 20 minutes include the upload; how long the demo recording is; which machine processes it (3070, lab PC, rented GPU); whether
a quick preview model first and the full model later is acceptable; the network at the venue (USB upload exists as a fallback, D-062).

**Done when:** the whole chain has been rehearsed several times on the demo machine and network, each under 20 minutes, with a finished scan as a backup.
