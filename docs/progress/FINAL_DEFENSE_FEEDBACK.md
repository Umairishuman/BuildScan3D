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
- Construction-site recordings are scans #5, #6, #7 and #8 (looked at 2026-12-23). Their electrical points are empty back boxes set in the brickwork;
  there is no finished switch or socket plate. The pipeline has no such class, so it calls a box "light switch" or "power socket".
- Check of 2026-12-23 (agent, by eye on photos, waiting for Tayyab's answers): Grounding DINO on about 145 photos per scan, finds joined in 3D.
  Likely back boxes: 12 on scan #5, 9 on scan #6, 0 on scan #7, 11 on scan #8 (some may be the same box twice). On the website, 4 of the 9 on scan #6 and
  5 of the 11 on scan #8 carry a label. Scan #6's only "power socket" is a hole in the brickwork, and its "ceiling light" too. In scan #8's
  `r1116w9` one box is labelled both "light switch" and "power socket". Scan #5 is not published.
- Scan #7: the rejection of all 14 socket candidates (R-040) was right; no box is visible in the photos.
- The CLIP check has thin margins around its 0.5 threshold (STATUS §7.5).

**To settle:** which finds count (Tayyab answers on the numbered sheet, `dataset/fixture_sheets/site_electrical_check.pdf` on the 3070 PC, not in git: photos
of a private site); whether an empty box gets its own class ("electrical box") or is called switch / socket, for example by its height.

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

**To settle (team):** the date (not set yet, Tayyab 2026-12-23); whether the 20 minutes include the upload; how long the demo recording is; which machine processes it (3070, lab PC, rented GPU); whether
a quick preview model first and the full model later is acceptable; the network at the venue (USB upload exists as a fallback, D-062).

**Done when:** the whole chain has been rehearsed several times on the demo machine and network, each under 20 minutes, with a finished scan as a backup.
