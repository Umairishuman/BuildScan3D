# Umair's version of the FYP-1 final presentation (2026-12-09), made from Zaid's -latest deck:
#   python build_arch.py docs/final-submission/archive/FYP1-FinalPresentation-F26-115-BuildScan3D-latest.pptx <out.pptx>
# Needs python-pptx and lxml. In the deck's own CONTENT layout and colours, square corners:
#   - slide 6 Zaid's five-step overview, 7 system architecture (frontend lane: capture app, 3D viewer; backend lane: API server,
#     GPU pipeline with its 20 stages, R2), 8 the 20 stages with minutes from R-136 (Morph zoom 7 -> 8: shapes named "!!..."
#     are paired, slide-7 shapes outside the pipeline get enlarged copies off the edges of slide 8), 9 backend, 10 frontend;
#     the old architecture slide and the first five-tier version go to the end of the backup slides (kept, not deleted)
#   - no file names on the architecture slides; Fade on every slide, Morph (1.6 s) on slide 8 (PowerPoint 2019 or later)
#   - Form 10 without the M5 server row (IDs kept as in the report), NFR slide hidden at the end, light title slide,
#     body text larger where the slide has room (x1.15 / x1.07 lists below), Umair's own PowerPoint edits of 2026-12-09
# Check a build by exporting slides to PNG through PowerPoint (render.ps1 in this folder makes a PDF).
import sys, copy, io
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from lxml import etree

NAVY, BLUE, STEEL = "1E2A45", "3F6C8C", "6E93A8"
LIGHT, LINE, OCHRE, GREY, WHITE = "EBEFF1", "C9D1D8", "9A5A12", "454E5A", "FFFFFF"
rgb = lambda h: RGBColor.from_string(h)

src, out = sys.argv[1], sys.argv[2]
prs = Presentation(src)
LAYOUT = prs.slide_layouts[1]  # CONTENT: kicker (102), title (103), slide number


def tb(s, x, y, w, h, runs, size=12, color=GREY, bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, font="Calibri"):
    """Text box; runs = str or list of paragraphs, each a str or list of (text, {size,bold,color})."""
    box = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame; tf.word_wrap = True; tf.vertical_anchor = anchor
    for m in ("margin_left", "margin_right", "margin_top", "margin_bottom"): setattr(tf, m, 0)
    paras = runs if isinstance(runs, list) else [runs]
    for i, p in enumerate(paras):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = align
        for t, o in ([(p, {})] if isinstance(p, str) else p):
            r = para.add_run(); r.text = t
            r.font.name = o.get("font", font); r.font.size = Pt(o.get("size", size))
            r.font.bold = o.get("bold", bold); r.font.color.rgb = rgb(o.get("color", color))
    return box


def rect(s, x, y, w, h, fill=WHITE, line=LINE, dash=False, radius=0.08, lw=1.0, shape=MSO_SHAPE.RECTANGLE):
    sh = s.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        sh.adjustments[0] = min(0.5, radius / max(0.01, min(w, h)))
    if fill is None: sh.fill.background()
    else: sh.fill.solid(); sh.fill.fore_color.rgb = rgb(fill)
    if line is None: sh.line.fill.background()
    else:
        sh.line.color.rgb = rgb(line); sh.line.width = Pt(lw)
        if dash:
            ln = sh.line._get_or_add_ln(); d = etree.SubElement(ln, qn("a:prstDash")); d.set("val", "dash")
    sh.shadow.inherit = False
    sh.text_frame.text = ""
    return sh


def comp(s, x, y, w, h, title, sub, dash=False, title_color=NAVY, tsize=14, ssize=12, fill=WHITE):
    """Component box: bold title + grey detail line."""
    rect(s, x, y, w, h, fill=fill, line=OCHRE if dash else LINE, dash=dash)
    tb(s, x + 0.1, y + 0.06, w - 0.2, h - 0.1,
       [[(title, {"bold": True, "size": tsize, "color": OCHRE if dash else title_color})], [(sub, {"size": ssize})]])


def arrow(s, x1, y1, x2, y2, color=BLUE, w=1.75, dash=False, kind="straight"):
    c = s.shapes.add_connector(MSO_CONNECTOR.ELBOW if kind == "elbow" else MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = rgb(color); c.line.width = Pt(w)
    ln = c.line._get_or_add_ln()
    if dash: etree.SubElement(ln, qn("a:prstDash")).set("val", "dash")
    t = etree.SubElement(ln, qn("a:tailEnd")); t.set("type", "triangle"); t.set("w", "med"); t.set("len", "med")
    return c


def badge(s, x, y, n, d=0.3, fill=BLUE):
    o = rect(s, x, y, d, d, fill=fill, line=None)
    tb(s, x, y, d, d, str(n), size=11, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)


def tier(s, x, y, w, h, name, tech, hh=0.62):
    rect(s, x, y, w, h, fill=LIGHT, line=None)
    rect(s, x, y, w, hh, fill=NAVY, line=None)
    tb(s, x + 0.12, y + 0.07, w - 0.24, hh - 0.1,
       [[(name, {"bold": True, "size": 13, "color": WHITE})], [(tech, {"size": 10.5, "color": "D3DAE0"})]])


NUM = None
for sh in prs.slides[5].shapes:
    if sh.is_placeholder and sh.placeholder_format.type is not None and "SLIDE_NUMBER" in str(sh.placeholder_format.type):
        NUM = sh._element


def new_slide(kicker, title, notes):
    s = prs.slides.add_slide(LAYOUT)
    if NUM is not None: s.shapes._spTree.append(copy.deepcopy(NUM))
    kicker = kicker.upper()
    for ph in s.placeholders:
        idx = ph.placeholder_format.idx
        if idx == 102: ph.text = kicker
        elif idx == 103: ph.text = title
    s.notes_slide.notes_text_frame.text = notes
    return s


# ------------------------------------------------------------------ A: overall architecture
A = new_slide("System", "System architecture: five tiers",
    "1:00 · Umair. Read it left to right. Edge: the Android app (Java, ARCore) records video with ARCore poses, IMU and depth, "
    "guides the user live, finds the server by UDP broadcast and uploads over Wi-Fi or USB. Backend: a FastAPI server checks the "
    "upload token, stores the recording, and runs one GPU job at a time. Processing: one command, run_full.sh, runs the 20-stage "
    "pipeline on our GPU PCs (RTX 3070, RTX 4000 Ada); RunPod is kept but still runs the older recipe (OD-7). Storage: no database, "
    "everything is files: work folders on the GPU PC, and the published web bundle in Cloudflare R2 (free tier, capped at 9.5 GB by "
    "publish_scan.py). Delivery: a Next.js site on Vercel lists the scans and the browser streams the compressed splats straight "
    "from R2 into our Three.js + Spark viewer. Say clearly: the phone-to-viewer run through the server is not yet recorded end to end "
    "(TC-31, FYP-2 gate A), and the sign-in is on a branch, not on the live site yet.")
X0, CW, GAP, Y0, H = 0.6, 2.13, 0.37, 1.5, 4.45
cols = [
    ("EDGE", "Android app · Java, ARCore", [
        ("Capture", "video, ARCore poses, IMU, depth"),
        ("Live guidance", "quality banner, coverage map"),
        ("Server search", "UDP broadcast, port 8001"),
        ("Uploader", "HTTP over Wi-Fi or USB cable")]),
    ("BACKEND", "FastAPI server · Python", [
        ("Token middleware", "X-BuildScan-Token, size limit"),
        ("REST API", "/upload /status /jobs /logs"),
        ("Job manager", "one GPU job at a time"),
        ("Publisher", "to R2, 9.5 GB cap")]),
    ("PROCESSING", "Our GPU PCs · CUDA", [
        ("One command", "20 stages, timed and logged"),
        ("Geometry", "COLMAP (GPU), nerfstudio, gsplat"),
        ("AI models", "DA3, Grounding DINO, SAM, CLIP"),
        ("RunPod cloud", "kept, still the older recipe", True)]),
    ("STORAGE", "Files, no database", [
        ("Work folders", "frames, model, logs (GPU PC)"),
        ("Web bundle", "splat groups, mesh, metadata"),
        ("Cloudflare R2", "one folder and scan list per owner"),
        ("Free tier", "≤ 10 GB, never exceeded")]),
    ("DELIVERY", "Vercel · Next.js 16, React 19", [
        ("Sign-in gate", "session cookie, roles (branch)"),
        ("API routes", "/api/scans, /api/auth/*"),
        ("Pages", "dashboard, projects, viewer, plan"),
        ("Splat viewer", "Three.js + Spark, WebGL")]),
]
BH, BG = 0.8, 0.12
for i, (name, tech, items) in enumerate(cols):
    x = X0 + i * (CW + GAP)
    tier(A, x, Y0, CW, H, name, tech)
    for j, it in enumerate(items):
        comp(A, x + 0.1, Y0 + 0.75 + j * (BH + BG), CW - 0.2, BH, it[0], it[1], dash=len(it) > 2, tsize=12.5, ssize=10.5)
    if i < 4:
        ax = x + CW + 0.03
        arrow(A, ax, Y0 + 2.45, ax + GAP - 0.06, Y0 + 2.45)
        badge(A, ax + (GAP - 0.06) / 2 - 0.15, Y0 + 2.0, i + 1)
legend = [("1", "HTTP multipart: video + ARCore log, token header"), ("2", "the job starts the GPU pipeline"),
          ("3", "model and web bundle written; publisher uploads to R2 (S3 API)"),
          ("4", "site lists the scans; the browser streams splats and mesh over HTTPS")]
ly = Y0 + H + 0.12
for k, (n, t) in enumerate(legend):
    lx = X0 + (k % 2) * 6.1; yy = ly + (k // 2) * 0.33
    badge(A, lx, yy, n, d=0.26)
    tb(A, lx + 0.34, yy + 0.02, 5.7, 0.28, t, size=11.5, color=GREY)

# ------------------------------------------------------------------ B: backend
B = new_slide("Backend", "Backend architecture: the processing server",
    "0:45 · Umair. The server is one FastAPI process (server/main.py). Every request that changes something passes a middleware "
    "that checks the shared upload token (header X-BuildScan-Token, constant-time compare, D-111) and the upload size; reads stay "
    "open so the app can poll status. The routes accept the upload, report status and logs, retry, cancel and reprocess. The job "
    "manager runs each job in its own thread and holds a GPU lock: a job waits while another run_full.sh is running, because one GPU "
    "runs one job at a time (D-105). The executor is chosen by PROCESSING_MODE: local runs scripts/run_full.sh with the automatic "
    "recipe; runpod still runs the older recipe (OD-7). After a run, publish_scan.py uploads the web bundle to R2 under the owner's "
    "prefix and refuses if the bucket would pass 9.5 GB (D-077); auto-publish is a switch, off by default. The app finds the server "
    "with a UDP broadcast on port 8001.")
# clients
tb(B, 0.6, 1.5, 2.05, 0.3, "CLIENT", size=12, bold=True, color=BLUE)
LH, LG = 0.82, 0.1
SX, SY, SW = 3.3, 1.5, 6.0
ROW = [SY + 0.62 + j * (LH + LG) for j in range(5)]
comp(B, 0.6, ROW[0], 2.05, ROW[1] + LH - ROW[0], "Android app", "uploads over Wi-Fi or a USB cable; finds the server by UDP broadcast")
arrow(B, 2.69, ROW[0] + LH / 2, SX - 0.04, ROW[0] + LH / 2, w=2)
tb(B, 2.65, ROW[0] + LH / 2 - 0.34, SX - 2.65, 0.3, "upload", size=11.5, color=GREY, align=PP_ALIGN.CENTER)
arrow(B, SX - 0.04, ROW[1] + LH / 2, 2.69, ROW[1] + LH / 2, w=2)
tb(B, 2.65, ROW[1] + LH / 2 + 0.06, SX - 2.65, 0.3, "status", size=11.5, color=GREY, align=PP_ALIGN.CENTER)
# server panel
SH_ = ROW[4] + LH + 0.13 - SY
rect(B, SX, SY, SW, SH_, fill=LIGHT, line=None)
rect(B, SX, SY, SW, 0.5, fill=NAVY, line=None)
tb(B, SX + 0.15, SY, SW - 0.3, 0.5, [[("FastAPI server", {"bold": True, "size": 15, "color": WHITE}),
                                      ("   Python · uvicorn", {"size": 12, "color": "D3DAE0"})]], anchor=MSO_ANCHOR.MIDDLE)
layers = [
    ("Middleware", "checks the upload token and size on every change"),
    ("API routes", "/upload · /status · /jobs · /logs · /retry · /cancel"),
    ("Job manager", "queued → processing → done / failed · one GPU job at a time"),
    ("Executor", "local GPU pipeline (automatic recipe) or RunPod"),
    ("Publisher", "uploads the web bundle to R2 · refuses above 9.5 GB"),
]
for j, (t, d) in enumerate(layers):
    comp(B, SX + 0.15, ROW[j], SW - 0.3, LH, t, d, tsize=14, ssize=12)
    if j < 4:
        arrow(B, SX + SW / 2, ROW[j] + LH + 0.005, SX + SW / 2, ROW[j + 1] - 0.005, w=1.25)
# outputs, each level with the layer it comes from
OX, OW = 9.83, 2.9
tb(B, OX, ROW[2] - 0.38, OW, 0.3, "OUTPUTS", size=12, bold=True, color=BLUE)
comp(B, OX, ROW[2], OW, LH, "RunPod (optional)", "cloud GPU, older recipe", dash=True, tsize=14, ssize=12)
comp(B, OX, ROW[3], OW, LH, "GPU pipeline", "our GPU PC: models, logs", tsize=14, ssize=12)
comp(B, OX, ROW[4], OW, LH, "Cloudflare R2", "published web bundles", tsize=14, ssize=12)
E = SX + SW + 0.04
arrow(B, E, ROW[3] + LH / 2, OX - 0.04, ROW[3] + LH / 2, w=2)
arrow(B, E, ROW[4] + LH / 2, OX - 0.04, ROW[4] + LH / 2, w=2)
arrow(B, E, ROW[3] + LH * 0.25, OX - 0.04, ROW[2] + LH / 2, color=OCHRE, dash=True, kind="elbow")

# ------------------------------------------------------------------ C: frontend
C = new_slide("Frontend", "Frontend architecture: web site and viewer",
    "0:45 · Zaid. The site is a Next.js 16 App Router application on Vercel. Every request first passes the sign-in gate (src/proxy.ts): "
    "a signed httpOnly session cookie and a rule for every route, default deny; admin and viewer roles. This is on feature/web-auth, "
    "checked on a preview deployment, not yet merged to the live site. Pages: dashboard, projects, the viewer and the floor plan. "
    "API routes: /api/scans lists the published scans by reading each owner's index.json in R2; /api/auth handles login, logout and "
    "session. The viewer runs in the browser: it reads scan.json and streams the .sog splat groups (one per label layer) and the "
    "mesh.glb straight from R2, renders them with Three.js and Spark, and offers layers, the mesh, measurement and an opt-in level of "
    "detail (?lod=auto). The R2 files are public-read: the sign-in protects the site, not the files (Tier 2, later).")
# browser
comp(C, 0.6, 1.55, 2.0, 1.0, "Browser", "desktop or phone; evaluators get viewer accounts")
arrow(C, 2.64, 2.05, 3.06, 2.05)
tb(C, 2.62, 1.72, 0.5, 0.3, "HTTPS", size=11, color=GREY, align=PP_ALIGN.CENTER)
# vercel panel
VX, VY, VW, VH = 3.1, 1.5, 6.1, 4.95
rect(C, VX, VY, VW, VH, fill=LIGHT, line=None)
rect(C, VX, VY, VW, 0.5, fill=NAVY, line=None)
tb(C, VX + 0.15, VY + 0.1, VW - 0.3, 0.35, [[("Vercel", {"bold": True, "size": 13, "color": WHITE}),
                                             ("   Next.js 16 App Router · React 19 · Tailwind 4", {"size": 10.5, "color": "D3DAE0"})]])
comp(C, VX + 0.15, VY + 0.62, VW - 0.3, 0.78, "Sign-in gate  (on a branch, not yet on the live site)",
     "signed httpOnly cookie, scrypt passwords, admin / viewer roles, a rule per route, default deny")
arrow(C, VX + 1.5, VY + 1.42, VX + 1.5, VY + 1.62, w=1.25); arrow(C, VX + 4.6, VY + 1.42, VX + 4.6, VY + 1.62, w=1.25)
PW = (VW - 0.45) / 2
tb(C, VX + 0.15, VY + 1.66, PW, 0.28, "PAGES", size=12, bold=True, color=BLUE)
tb(C, VX + 0.3 + PW, VY + 1.66, PW, 0.28, "API ROUTES", size=12, bold=True, color=BLUE)
pages = [("/dashboard, /projects", "published scans as cards"), ("/viewer/[id]", "the splat viewer"), ("/floorplan/[id]", "plan from the layout")]
apis = [("/api/scans", "lists the published scans from R2"), ("/api/scans/[folder]/plan", "floor plan data"), ("/api/auth/*", "login, logout, session")]
for j in range(3):
    y = VY + 2.0 + j * 0.95
    comp(C, VX + 0.15, y, PW, 0.82, pages[j][0], pages[j][1], tsize=14, ssize=12)
    comp(C, VX + 0.3 + PW, y, PW, 0.82, apis[j][0], apis[j][1], tsize=14, ssize=12)
# viewer detail + R2
comp(C, 9.65, 1.55, 3.08, 2.25, "Splat viewer (browser)",
     "Three.js + Spark, WebGL · one compressed splat group per label layer · mesh · tools: layers, mesh, measure, level of detail",
     tsize=14, ssize=12)
comp(C, 9.65, 4.2, 3.08, 1.3, "Cloudflare R2", "one folder per owner: splats, mesh, floor plan, scan list")
arrow(C, 9.22, 3.4, 9.61, 2.7)
arrow(C, 11.19, 4.16, 11.19, 3.84)
tb(C, 11.27, 3.86, 1.5, 0.3, "streamed, HTTPS", size=11, color=GREY)
arrow(C, 9.22, 4.85, 9.61, 4.85, dash=True)
tb(C, 9.65, 5.6, 3.08, 0.85, [[("Not protected yet: ", {"bold": True, "size": 10.5, "color": OCHRE}),
    ("R2 files are public-read; the sign-in protects the site only (Tier 2).", {"size": 10.5})]])

# ------------------------------------------------------------------ D: core pipeline
D = new_slide("Core pipeline · minutes per stage, R-136", "Core pipeline: 20 stages, one command",
    "1:00 · Tayyab. scripts/run_full.sh <scan> <tag> runs every stage; each is timed into stages.tsv and the automatic recipe writes "
    "its choices and reasons to auto.json. A capture gate first rejects recordings that cannot be processed (exit 3). Cameras: sharp, "
    "gyro-aware keyframes; COLMAP with ARCore-guided pairs, then a Sim3 fit to ARCore for metric scale and gravity; the analyzer labels "
    "every 5 s window and picks the route; only if normal SfM fails does the sensor stage build the camera path from the gyroscope, "
    "accelerometer and video tracks; weak windows get extra frames. 3D model: Depth Anything 3 depth priors, dense start points, "
    "3D Gaussian Splatting training with depth and planar priors, splat.ply. Understand: layout, 2D masks (Grounding DINO + SAM), labels "
    "voted onto the Gaussians, a CLIP check and a second labelling pass, TSDF mesh and labelled mesh. Deliver: web bundle, floor plan, "
    ".sog compression. Times: main room R-136, RTX 3070, 240 s video: 86.0 min to the model, 20.1 after, 106.1 min; webc was added "
    "later (37 s on the same model, R-185). Stages 1-10 and web are fatal; every other stage falls back and writes a warning.")
phases = [
    ("CAMERAS", "32.9 min", [
        ("1", "select", "sharp keyframes", "2.1"),
        ("2", "sfm", "COLMAP + ARCore scale", "28.4"),
        ("3", "analyze", "picks the route", "<0.1"),
        ("4", "sensor", "IMU path, plain walls", "skip"),
        ("5", "densify", "extra frames if weak", "2.3"),
        ("6", "export", "training format", "<0.1")]),
    ("3D MODEL", "53.0 min", [
        ("7", "prior", "Depth Anything 3", "1.9"),
        ("8", "init", "dense start points", "17.5"),
        ("9", "train", "3DGS + depth priors", "32.9"),
        ("10", "ply", "metric model", "0.8")]),
    ("UNDERSTAND", "20.0 min", [
        ("11", "layout", "walls, floor, ceiling", "4.2"),
        ("12", "sem2d", "DINO + SAM masks", "13.3"),
        ("13", "sem3d", "labels in 3D", "0.3"),
        ("14", "verify", "CLIP check", "0.2"),
        ("15", "sem3d2", "final labels", "0.2"),
        ("16", "mesh", "TSDF mesh", "0.5"),
        ("17", "meshlabels", "labelled mesh, GLB", "1.3")]),
    ("DELIVER", "0.7 min", [
        ("18", "web", "groups per label", "0.1"),
        ("19", "plan", "floor plan (SVG, DXF)", "<0.1"),
        ("20", "webc", "SOG compression (GPU)", "0.6")]),
]
PX, PWD, PG, PY = 0.6, 2.87, 0.217, 1.5
RH, RG = 0.56, 0.08
rect(D, 0.45, 1.38, 12.43, 5.36, fill=LIGHT, line=None).name = "!!pipeline"
for i, (name, sub, rows) in enumerate(phases):
    x = PX + i * (PWD + PG)
    rect(D, x, PY, PWD, 6.62 - PY, fill=WHITE, line=LINE).name = "!!col%d" % i
    rect(D, x, PY, PWD, 0.55, fill=NAVY, line=None)
    tb(D, x + 0.12, PY, PWD - 0.24, 0.55, [[(name, {"bold": True, "size": 14, "color": WHITE}),
                                         ("   " + sub, {"size": 12, "color": "D3DAE0"})]], anchor=MSO_ANCHOR.MIDDLE).name = "!!ph%d" % i
    if i < 3:
        arrow(D, x + PWD + 0.02, PY + 0.275, x + PWD + PG - 0.02, PY + 0.275, w=1.5)
    for j, (n, st, desc, t) in enumerate(rows):
        y = PY + 0.65 + j * (RH + RG)
        cond = st == "sensor"; gate = n == "0"
        x0 = x; x = x0 + 0.08; PWD_ = PWD; PWD = PWD_ - 0.16
        rect(D, x, y, PWD, RH, fill=LIGHT if gate else WHITE, line=OCHRE if cond else LINE, dash=cond or gate).name = "!!st%s" % n
        badge(D, x + 0.07, y + (RH - 0.3) / 2, n, fill=OCHRE if cond else (STEEL if gate else NAVY))
        tb(D, x + 0.44, y + 0.05, PWD - 1.05, RH - 0.08,
           [[(st, {"bold": True, "size": 13, "color": OCHRE if cond else NAVY})], [(desc, {"size": 11})]])
        tb(D, x + PWD - 0.62, y, 0.55, RH, t if t in ("s", "skip") else t, size=12.5, bold=True,
           color=OCHRE if cond else BLUE, align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE)
        x = x0; PWD = PWD_
# summary card in the Deliver column
x = PX + 3 * (PWD + PG); y = PY + 0.65 + 3 * (RH + RG) + 0.08
rect(D, x + 0.08, y, PWD - 0.16, 1.95, fill=LIGHT, line=None)
tb(D, x + 0.2, y + 0.1, PWD - 0.4, 1.95, [
    [("106.1 min", {"bold": True, "size": 26, "color": BLUE, "font": "Calibri"})],
    [("video to web bundle", {"bold": True, "size": 13, "color": NAVY})],
    [("main room, 240 s video, RTX 3070", {"size": 11.5})], [("run R-136", {"size": 11.5})],
])


# ------------------------------------------------------------------ M: main architecture (one slide, end to end)
M = new_slide("Architecture", "System architecture: frontend and backend",
    "1:00 · Umair. Two layers. Frontend, the top lane, is what people touch: the Android app that records the room, and the web site "
    "where anyone with an account opens and measures the model. Backend, the bottom lane, is everything users never see: the FastAPI "
    "server takes the upload (it checks the upload token and runs one GPU job at a time), the GPU pipeline turns the video into a "
    "measurable model in one command, 20 stages in four phases, and Cloudflare R2 stores the published web bundle. Follow the arrows: "
    "the app uploads to the server, the server starts the pipeline, the pipeline publishes to R2, and the web viewer streams the model "
    "from R2. 106.1 minutes from video to web bundle on the main room (R-136, RTX 3070). Next slide: the 20 stages one by one. Be clear: "
    "the phone-to-viewer run through the server is not yet recorded end to end (TC-31), and the sign-in is on a branch.")
FRONT_FILL = "E4EDF4"

def vlabel(s, x, y, w, h, text, fill):
    rect(s, x, y, w, h, fill=fill, line=None)
    b = tb(s, x, y, w, h, text, size=14, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    b.text_frame._txBody.find(qn("a:bodyPr")).set("vert", "vert270")

def node(s, x, y, w, h, kicker, title, lines, accent):
    rect(s, x, y, w, h, fill=WHITE, line=LINE)
    rect(s, x, y, 0.07, h, fill=accent, line=None)
    tb(s, x + 0.22, y, w - 0.32, h,
       [[(kicker, {"bold": True, "size": 11, "color": accent})], [(title, {"bold": True, "size": 17, "color": NAVY})]] +
       [[(l, {"size": 13})] for l in lines], anchor=MSO_ANCHOR.MIDDLE)

def lbl(s, x, y, w, t, align=PP_ALIGN.CENTER):
    tb(s, x, y, w, 0.3, t, size=11.5, color=GREY, align=align)

# lanes
L0, LANE_X, LANE_R = 0.6, 1.08, 12.73
FY, FH, BY, BH_ = 1.5, 1.6, 3.24, 3.46
rect(M, L0, FY, LANE_R - L0, FH, fill=FRONT_FILL, line=None)
rect(M, L0, BY, LANE_R - L0, BH_, fill=LIGHT, line=None)
vlabel(M, L0, FY, 0.42, FH, "FRONTEND", BLUE)
vlabel(M, L0, BY, 0.42, BH_, "BACKEND", NAVY)
tb(M, 4.3, FY + 0.2, 5.4, FH - 0.4, [[("What people use", {"bold": True, "size": 15, "color": BLUE})],
    [("record a room on a phone", {"size": 13})], [("open and measure it in a browser", {"size": 13})]],
    align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

CX, CW_, RX_ = 1.2, 2.3, 10.43          # left column, column width, right column
node(M, CX, FY + 0.13, CW_, FH - 0.26, "MOBILE · ANDROID", "Capture app", ["video + ARCore sensors", "live quality guidance"], BLUE)
node(M, RX_, FY + 0.13, CW_, FH - 0.26, "WEB · NEXT.JS", "3D viewer", ["sign-in, scan list", "layers, mesh, measure"], BLUE)
SY_, SH2 = BY + 0.62, 2.2
node(M, CX, SY_, CW_, SH2, "FASTAPI", "API server", ["receives uploads", "upload token check", "one GPU job at a time"], NAVY)
node(M, RX_, SY_, CW_, SH2, "CLOUDFLARE R2", "Model storage", ["published 3D models", "one folder per owner"], NAVY)
# cross-lane arrows
arrow(M, CX + CW_ / 2, FY + FH - 0.13 + 0.03, CX + CW_ / 2, SY_ - 0.03, w=2)
lbl(M, CX + CW_ / 2 + 0.1, FY + FH + 0.12, 2.0, "upload: Wi-Fi / USB", PP_ALIGN.LEFT)
arrow(M, RX_ + CW_ / 2, SY_ - 0.03, RX_ + CW_ / 2, FY + FH - 0.13 + 0.03, w=2)
lbl(M, RX_ + CW_ / 2 - 2.1, FY + FH + 0.12, 2.0, "streams the model", PP_ALIGN.RIGHT)

# pipeline (Morph source: !!pipeline, !!col0-3)
GX, GW = CX + CW_ + 0.55, RX_ - 0.55 - (CX + CW_ + 0.55)
GY, GH = BY + 0.13, BH_ - 0.26
rect(M, GX, GY, GW, GH, fill=WHITE, line=LINE).name = "!!pipeline"
rect(M, GX, GY, GW, 0.5, fill=NAVY, line=None).name = "ZUP1"
tb(M, GX + 0.15, GY, GW - 0.3, 0.5, [[("GPU pipeline · one command · 20 stages", {"bold": True, "size": 15, "color": WHITE}),
    ("   106.1 min (R-136)", {"size": 12, "color": "D3DAE0"})]], anchor=MSO_ANCHOR.MIDDLE).name = "ZUP2"
mid = SY_ + SH2 / 2
arrow(M, CX + CW_ + 0.03, mid, GX - 0.03, mid, w=2); lbl(M, CX + CW_, mid - 0.34, 0.55, "job")
arrow(M, GX + GW + 0.03, mid, RX_ - 0.03, mid, w=2); lbl(M, GX + GW - 0.05, mid - 0.34, 0.65, "publish")
ph = [("CAMERAS", "camera poses", ["1 keyframes", "2 camera solve", "3 analyze", "4 sensor path *", "5 add frames", "6 export"]),
      ("3D MODEL", "3D model", ["7 depth priors", "8 start points", "9 train 3DGS", "10 save model"]),
      ("UNDERSTAND", "labels, mesh", ["11 room layout", "12 2D labels", "13 3D labels", "14 label check", "15 relabel", "16 mesh", "17 mesh labels"]),
      ("DELIVER", "web bundle", ["18 web bundle", "19 floor plan", "20 compress"])]
PAD, CG = 0.12, 0.1
CWp = (GW - 2 * PAD - 3 * CG) / 4
COLY, COLH = GY + 0.62, GH - 0.62 - 0.12
for i, (n, outp, st) in enumerate(ph):
    x = GX + PAD + i * (CWp + CG)
    rect(M, x, COLY, CWp, COLH, fill="F3F5F7", line=None).name = "!!col%d" % i
    tb(M, x + 0.1, COLY + 0.06, CWp - 0.2, 0.3, n, size=11.5, bold=True, color=BLUE).name = "!!ph%d" % i
    for k, t in enumerate(st):
        tb(M, x + 0.1, COLY + 0.38 + k * 0.24, CWp - 0.2, 0.24, t.replace(" *", ""), size=12,
           color=OCHRE if "*" in t else NAVY).name = "!!st%s" % t.split()[0]
    tb(M, x + 0.1, COLY + COLH - 0.33, CWp - 0.2, 0.3, "→ " + outp, size=11, bold=True, color=GREY)
    if i == 0:
        tb(M, x + 0.1, COLY + COLH - 0.66, CWp - 0.2, 0.28, "* plain walls only", size=10.5, color=OCHRE)
tb(M, GX, GY + GH + 0.02, GW, 0.25, "", size=9)


MORPH = (
    '<mc:AlternateContent xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006">'
    '<mc:Choice xmlns:p159="http://schemas.microsoft.com/office/powerpoint/2015/09/main" Requires="p159">'
    '<p:transition xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
    'xmlns:p14="http://schemas.microsoft.com/office/powerpoint/2010/main" spd="slow" p14:dur="1600">'
    '<p159:morph option="byObject"/></p:transition></mc:Choice>'
    '<mc:Fallback><p:transition xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" spd="slow"><p:fade/></p:transition>'
    '</mc:Fallback></mc:AlternateContent>')
# camera zoom: every slide-7 shape outside the pipeline gets a copy on slide 8, scaled about the pipeline and pushed past the edge
P7 = (GX, GY, GW, GH); P8 = (0.45, 1.38, 12.43, 5.36)
sx, sy = P8[2] / P7[2], P8[3] / P7[3]
EMU = 914400
spTree8 = D.shapes._spTree
zk = 0
for sh in list(M.shapes):
    if sh.is_placeholder or sh.name.startswith("!!"): continue
    x, y, w, h = sh.left / EMU, sh.top / EMU, sh.width / EMU, sh.height / EMU
    cx, cy = x + w / 2, y + h / 2
    up = sh.name.startswith("ZUP")                                                # pipeline header: slides up and out
    if not up and P7[0] <= cx <= P7[0] + P7[2] and P7[1] <= cy <= P7[1] + P7[3]: continue   # inside the pipeline: fades
    if w > 10: continue                                                            # the two lane backgrounds: fade
    nx, ny = P8[0] + (x - P7[0]) * sx, P8[1] + (y - P7[1]) * sy
    nw, nh = w * sx, h * sy
    if up: ny = -0.2 - nh
    elif cx < P7[0]:   nx = min(nx, -0.2 - nw)
    elif cx > P7[0] + P7[2]: nx = max(nx, 13.55)
    elif cy < P7[1]: ny = min(ny, -0.2 - nh)
    else: ny = max(ny, 7.7)
    zk += 1
    sh.name = "!!z%d" % zk
    el = copy.deepcopy(sh._element)
    spTree8.insert(2, el)
    xf = el.find(".//" + qn("a:xfrm"))
    off, ext = xf.find(qn("a:off")), xf.find(qn("a:ext"))
    off.set("x", str(int(nx * EMU))); off.set("y", str(int(ny * EMU)))
    ext.set("cx", str(int(nw * EMU))); ext.set("cy", str(int(nh * EMU)))

FADE = '<p:transition xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" spd="med"><p:fade/></p:transition>'
def set_transition(slide, xml):
    el = slide._element
    for old in list(el):
        if old.tag in (qn("p:transition"), "{http://schemas.openxmlformats.org/markup-compatibility/2006}AlternateContent"):
            el.remove(old)
    anchor = el.find(qn("p:clrMapOvr"))
    if anchor is None: anchor = el.find(qn("p:cSld"))
    anchor.addnext(etree.fromstring(xml))
for sl in prs.slides:
    set_transition(sl, MORPH if sl == D else FADE)
# no file names on the five-step slide either
for sl in prs.slides:
    for sh in sl.shapes:
        if sh.has_text_frame:
            for para in sh.text_frame.paragraphs:
                for r in para.runs:
                    if r.text == "run_full.sh --auto picks the recipe; auto.json says why":
                        r.text = "the pipeline picks its own recipe and records why"

# ------------------------------------------------------------------ order
lst = prs.slides._sldIdLst
ids = list(lst)
n_old = len(ids) - 5
old = ids[:n_old]; newA, newB, newC, newD, newM = ids[n_old:]
s6, s7 = old[5], old[6]
order = old[:5] + [s7, newM, newD, newB, newC] + old[7:] + [s6, newA]
for e in ids: lst.remove(e)
for e in order: lst.append(e)
# Form 10: the M5 server row (A16) taken off the slide (Umair, 2026-12-09); rows below it move up. IDs stay as in the report.
from pptx.util import Emu
for sl in prs.slides:
    texts = [sh.text_frame.text for sh in sl.shapes if sh.has_text_frame]
    if "M5 Server" not in texts: continue
    row = [sh for sh in sl.shapes if sh.has_text_frame and sh.text_frame.text == "M5 Server"][0]
    top, nxt = row.top, None
    for sh in sl.shapes:
        if sh.has_text_frame and sh.text_frame.text == "M6 Design diagrams": nxt = sh.top
    step = nxt - top
    gone = [sh for sh in sl.shapes if sh.left >= Emu(int(6.8 * 914400)) and top - Emu(91440) <= sh.top < top + step - Emu(91440)]
    for sh in gone: sh._element.getparent().remove(sh._element)
    for sh in sl.shapes:
        if sh.left >= Emu(int(6.8 * 914400)) and sh.top >= top + step - Emu(91440) and sh.top < Emu(int(6.8 * 914400)):
            sh.top = sh.top - step
    for sh in sl.placeholders:
        if sh.has_text_frame and sh.text_frame.text.startswith("Panel action register"):
            sh.text_frame.paragraphs[0].runs[0].text = "Panel action register"
            for r in sh.text_frame.paragraphs[0].runs[1:]: r.text = ""
    sl.notes_slide.notes_text_frame.text = ("0:25 · Umair. Actions from the proposal defense and the mid evaluation, with owner and status. Partly "
        "means the work belongs to the FYP-2 plan. Owners answer for their own points; the last column of Form 10 is left blank for the "
        "panel. The full register with evidence per row (18 actions, including A16, M5 server: partly) is the Form 10 appendix of the report.")

# bigger body text on the original slides (Umair, 2026-12-09): every run size from 9 to 20 pt times 1.15 (titles and big numbers unchanged)
MINE = {A._element, B._element, C._element, D._element, M._element}
BIG = ["Mid-evaluation feedback", "Iteration plan", "From phone video", "A building under construction",
       "the images give nothing", "Labels, compression", "What we tested", "Panel action register",
       "External tools", "References", "Final-1 exit gate", "Scope and design changes", "Team contributions",
       "Automatic runs on six", "every step, measured"]
MID = ["Iteration 2: what each", "Metric accuracy", "Processing time", "Example output", "Where we stand",
       "From splats to a mesh", "one room instead"]
def bump(el, f):
    for tag in ("a:rPr", "a:defRPr", "a:endParaRPr"):
        for r in el.iter(qn(tag)):
            sz = r.get("sz")
            if sz and 900 <= int(sz) <= 2000:
                r.set("sz", str(int(round(int(sz) * f / 50.0) * 50)))
for sl in prs.slides:
    if sl._element in MINE: continue
    txt = " ".join(sh.text_frame.text for sh in sl.shapes if sh.has_text_frame)
    if any(k in txt for k in BIG): bump(sl._element, 1.15)
    elif any(k in txt for k in MID): bump(sl._element, 1.07)

# Umair's own edits of 2026-12-09 (made in PowerPoint on v9, carried over here)
def slide_with(key):
    for sl in prs.slides:
        if any(sh.has_text_frame and key in sh.text_frame.text for sh in sl.shapes): return sl
def drop(sl, pred):
    for sh in [sh for sh in sl.shapes if pred(sh)]: sh._element.getparent().remove(sh._element)
def set_text(sh, new):
    para = sh.text_frame.paragraphs[0]; para.runs[0].text = new
    for r in para.runs[1:]: r.text = ""
sl = slide_with("Iteration 2: what each")
drop(sl, lambda sh: sh.name == "together icon" or (sh.has_text_frame and sh.text_frame.text.startswith("Together")))
sl = slide_with("From phone video to measurable")
drop(sl, lambda sh: sh.name in ("one command card", "featureless walls card"))
sl = slide_with("one room instead")
for sh in sl.shapes:
    if sh.has_text_frame and sh.text_frame.text == "Before · 28 Nov · R-145": set_text(sh, "Before · R-145")
    if sh.has_text_frame and sh.text_frame.text == "After · 3 Dec · R-222b": set_text(sh, "After · R-222b")
sl = slide_with("Panel action register")
OWN = {"Tayyab", "Umair", "Zaid", "All three", "Team"}
drop(sl, lambda sh: sh.has_text_frame and sh.text_frame.text in OWN and abs(sh.width / 914400 - 0.85) < 0.02)
m7 = [sh for sh in sl.shapes if sh.has_text_frame and sh.text_frame.text == "M7 Reproducible implementation"][0]
chip = [sh for sh in sl.shapes if sh.name == "status Partly" and abs(sh.top - m7.top) < 914400 * 0.1 and sh.left > m7.left][0]
done = [sh for sh in sl.shapes if sh.name == "status Done"][0]
new = copy.deepcopy(done._element); chip._element.addprevious(new); chip._element.getparent().remove(chip._element)
xf = new.find(".//" + qn("a:xfrm")); xf.find(qn("a:off")).set("x", str(chip.left)); xf.find(qn("a:off")).set("y", str(chip.top))
sl = slide_with("Where we stand, and the FYP-2")
for sh in sl.shapes:
    if sh.has_text_frame:
        for r in sh.text_frame.paragraphs[0].runs:
            for nm in (" · Umair", " · Tayyab", " · Zaid"):
                if r.text.endswith(nm): r.text = r.text[: -len(nm)]

# slide 3, M1: average processing time per 60 s of video (Umair, 2026-12-09). Five full runs of the current pipeline with a
# recorded total and video length (report table "Pipeline time per stage"): R-135 22.9, R-136 26.5, R-188 28.1 (RTX 3070),
# R-158 23.0, R-165 26.1 (RTX 4000 Ada) min per 60 s; mean 25.3
sl = slide_with("Mid-evaluation feedback")
for sh in sl.shapes:
    if sh.has_table:
        for row in sh.table.rows:
            cell = row.cells[1]
            if cell.text_frame.text.startswith("Training 42.5"):
                src = cell.text_frame.paragraphs[0]
                newp = copy.deepcopy(src._p); src._p.addnext(newp)
                runs = newp.findall(qn("a:r"))
                runs[0].find(qn("a:t")).text = "≈ 25 min of processing per 60 s of video (5 full runs)"
                for r in runs[1:]: newp.remove(r)

# title slide in light mode (Umair, 2026-12-09): own background, dark text, white team card with square corners
T1 = prs.slides[0]
csld = T1._element.find(qn("p:cSld"))
for old in csld.findall(qn("p:bg")): csld.remove(old)
csld.insert(0, etree.fromstring('<p:bg xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
    'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><p:bgPr><a:solidFill><a:srgbClr val="F6F6F3"/></a:solidFill>'
    '<a:effectLst/></p:bgPr></p:bg>'))
REMAP = {"FFFFFF": NAVY, "EBEFF1": GREY, "6E93A8": BLUE, "223252": WHITE, "3A4A68": LINE}
for el in T1._element.iter(qn("a:srgbClr")):
    v = el.get("val").upper()
    if v in REMAP: el.set("val", REMAP[v])
for el in T1._element.iter(qn("a:prstGeom")):
    if el.get("prst") == "roundRect": el.set("prst", "rect")

# NFR slide out of the talk: moved to the end of the backup slides and hidden (kept, not deleted)
for sl in list(prs.slides):
    if any(sh.has_text_frame and "Non-functional requirements" in sh.text_frame.text for sh in sl.shapes):
        sid = [e for e in lst if prs.slides.part.related_part(e.rId) is sl.part][0]
        lst.remove(sid); lst.append(sid); sl._element.set("show", "0")
# spoken script (SCRIPT.md next to this file) into the speaker notes of the slides it covers
import os, re
SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "SCRIPT.md")
if os.path.exists(SCRIPT):
    txt = io.open(SCRIPT, encoding="utf-8").read()
    pat = re.compile(r"^### (\d+) · .+? \((\w+), (\d:\d\d)\)\n\n(.*?)(?=\n### |\Z)", re.S | re.M)
    for m in pat.finditer(txt):
        n, who, t = int(m.group(1)), m.group(2), m.group(3)
        paras = [" ".join(par.split()) for par in m.group(4).strip().split("\n\n")]
        prs.slides[n - 1].notes_slide.notes_text_frame.text = "%s · %s. %s" % (t, who, "\n\n".join(paras))

prs.save(out)
print("saved", out, len(order), "slides")
