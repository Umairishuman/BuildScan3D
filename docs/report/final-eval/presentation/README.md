# FYP-1 final presentation: generator

Source of `docs/final-submission/FYP1-FinalPresentation-F26-115-BuildScan3D-final.pptx` (built 2026-12-08 for Tayyab).
The text-only draft `FYP1-FinalPresentation-F26-115-BuildScan3D.pptx` (2026-12-02) is the content source and is not
changed. Content follows the final report of 2026-12-06; every number on a slide is from the report or the run log and
names its run ID on the slide or in the speaker notes.

Deck: 24 slides plus 7 backup slides, 16:9 (13.333 x 7.5 in), slide numbers and footer on every content slide,
references [1]-[15] on slide 21, speaker notes with time and presenter on every slide (presenters as in the draft).

Design ("BuildScan Blueprint" theme, Calibri only):

| Role | Colour |
|---|---|
| Text, titles | `0F1B2D` ink, `3D4A5C` slate |
| Brand / numbers / kickers | `2563EB` blue (the logo's) |
| "Done", strong accents | `0F2A5F` navy, tint `DCE5F5` |
| "Not met", "Partly", "Behind" | `A8661A` ochre, tint `FBEFDF` (the only warm colour; no red or green) |
| Cards, "Planned" | `F2F4F7` light grey; captions `6B7588` |

Motif: rounded image frames and soft-blue icon circles. Charts are native PowerPoint charts (editable data).

## Files

| File | What it does |
|---|---|
| `build_deck.js` | Builds the deck with pptxgenjs: theme, three layouts (content, title, section), every slide, notes |
| `img_prep.py` | Crops and sizes the pictures (about 220 px per inch), paints out viewer markers, writes JPEGs |
| `viewer_hi_sw.mjs` | UI-free renders of published scans from the live site (headless Chrome, software WebGL) |
| `render.ps1` | Saves a deck as PDF through the installed PowerPoint, for checking (does not close a PowerPoint that is already open) |
| `breaks.py` | Lists line ends in that PDF which split a run ID (R-136), a number from its unit, or a range |

## Rebuild

Pictures and renders are not committed (they are inside the .pptx); work in a folder outside the repository.

```bash
D=/path/to/scratch; mkdir -p "$D" && cd "$D"
npm install pptxgenjs react react-dom react-icons sharp
pip install pillow numpy opencv-python
# 1. renders of published scans (ids: https://build-scan-3d.vercel.app/api/scans, without "run-")
VIEWER=https://build-scan-3d.vercel.app W=2384 H=1255 WAIT=25000 SHOT_TIMEOUT=300000 \
  node <repo>/docs/report/final-eval/presentation/viewer_hi_sw.mjs "$D/shots" \
  umair-scan_003_6de634cbb8b2_r1119c umair-newRoomAttemptSadness_r1119c
VIEWER=https://build-scan-3d.vercel.app W=1584 H=805 WAIT=25000 SHOT_TIMEOUT=300000 \
  node <repo>/docs/report/final-eval/presentation/viewer_hi_sw.mjs "$D/shots" umair-scan_007_e6d4f090f88e_r1119c \
  umair-scan_006_1e457a214ce1_r1119b6
# 2. pictures (report figures come from docs/report/final-eval/BuildScan3D_Final_Report/ThesisFigs)
#    featureless walls (slides 12-13): top views and room-centre views of R-145 and R-222b (GPU, about 15 s; needs the
#    scan_009 dataset, which only the RTX 3070 PC has; the video frames are read from the same dataset folder)
S=<repo>/dataset/scan_009_057ed3beb4fc
<repo>/nerfstudio-env/Scripts/python.exe <repo>/src/arcore3dgs/offpath_views.py --out "$D/shots/featureless" --size 900 \
  --models r145=$S/work_auto4_sfm/gs_auto4/splat.ply@$S/work_auto4_sfm r222b=$S/work_auto11_sfm/gs_auto11/splat.ply@$S/work_auto11_sfm
PICK=lroom=top python <repo>/docs/report/final-eval/presentation/img_prep.py <repo> "$D/shots" "$D/img"   # flyaw=90 picks the view
# 3. deck (the theme colours are written into the file at the end; an apply_theme.js from the pptx skill can be given
#    as a third argument instead, it does the same and also rejects scheme colours in hex-only chart options)
NODE_PATH="$D/node_modules" node <repo>/docs/report/final-eval/presentation/build_deck.js "$D/img" "$D/deck.pptx"
# 4. check: PDF through PowerPoint, line ends, then look at every page (pdftoppm -jpeg -r 100 deck.pdf page)
powershell -File <repo>/docs/report/final-eval/presentation/render.ps1 "$D\deck.pptx" "$D\deck.pdf"
python <repo>/docs/report/final-eval/presentation/breaks.py "$D/deck.pdf"   # needs pdftotext; table cells can show up as false hits
```

Notes:

- Headless Chrome with the GPU hung in `Page.captureScreenshot` on the 3070 PC, so the renderer uses SwiftShader; a big
  model at 2400 x 1350 did not finish in 5 minutes. The scan #7 picture is 1584 x 805 for that reason.
- A scan's default camera is not always usable: scan #2 opens on a ceiling corner and scan #6 on floaters. Scan #8 is
  left out because the report's viewer screenshot of it shows a person.
- `PICK=herofx=0.5,endfx=0.62,lroom=top` moves the crop of the two full-height pictures (0 = left, 1 = right) and picks the
  view used for scan #6. The deck of 2026-12-08 uses the `top` shot of scan #6: it shows an eye-level view like the
  default one (the Top button did not change the camera in these renders), taken about 25 s later, when the floaters
  of the first shot were gone.
- Numbers that must not break from their units are joined with no-break spaces (`nb()` in `build_deck.js`); Calibri has
  no no-break hyphen, so run IDs such as R-136 are kept off line ends by wording.

## Umair's version (2026-12-09): `build_arch.py`

`docs/final-submission/FYP1-FinalPresentation-F26-115-BuildScan3D-umair.pptx` is made from Zaid's `-latest` deck with

```bash
pip install python-pptx lxml
python docs/report/final-eval/presentation/build_arch.py   docs/final-submission/archive/FYP1-FinalPresentation-F26-115-BuildScan3D-latest.pptx out.pptx
```

What it changes is listed at the top of the script. The architecture slides follow the code on 2026-12-09: the 20 stages
of `scripts/run_full.sh` / `src/arcore3dgs/run_v8.py` (same list as `server/pipeline.py` `V9_STAGES`), the server routes
of `server/main.py`, the web routes of `prototype/web-ui/src/app` on `feature/web-auth` (sign-in shown as "on a branch").
The spoken script with timings (8 minutes) is `SCRIPT.md`; the build puts it into the speaker notes. Minutes per stage are R-136's (`timing.json` and `stages.tsv` in its TRAINING.md entry); `webc` 0.6 min is R-185.

