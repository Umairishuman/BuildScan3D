"""Crops, rounded corners and sizes for the slide images.

python img_prep.py <repo> <shots_dir> <out_dir>
Every output is sized for its place on a 13.333 x 7.5 in slide at about 220 px per inch. Photos are written as JPEG
(quality 90) so the deck stays under the 10 MB CI limit; their rounded corners (radius in inches of the placed size) are
flattened onto white, the background of every slide they sit on. The logo stays a transparent PNG.
Viewer renders: small round markers the viewer draws into the canvas (orbit target, fixture markers) are painted out.
"""
import os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw

REPO, SHOTS, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True)
FIG = os.path.join(REPO, "docs/report/final-eval/BuildScan3D_Final_Report/ThesisFigs")
PPI = 220


def unmark(im):
    """Paint out small, round, strongly coloured blobs (viewer markers): blue / cyan, magenta, or very saturated orange."""
    a = np.array(im.convert("RGB"))
    hsv = cv2.cvtColor(a, cv2.COLOR_RGB2HSV)
    h, s, v = hsv[..., 0].astype(int), hsv[..., 1].astype(int), hsv[..., 2].astype(int)
    cand = (((h >= 85) & (h <= 125) & (s > 140) & (v > 150)) | ((h >= 4) & (h <= 20) & (s > 205) & (v > 215))
            | ((h >= 140) & (h <= 170) & (s > 150) & (v > 150))
            | ((h >= 115) & (h <= 125) & (s > 110) & (v > 60))).astype(np.uint8)  # blue / cyan, orange, magenta, dim blue
    # (dim blue: a marker seen through a dark surface; real blue objects in our rooms, e.g. the classroom bins, sit at h 107-112)
    n, lab, st, _ = cv2.connectedComponentsWithStats(cand, 8)
    keep = np.zeros_like(cand)
    for i in range(1, n):
        x, y, w, hh, area = st[i]
        if 25 <= area <= 6000 and 0.55 <= w / max(hh, 1) <= 1.8 and area / (w * hh) > 0.5:
            keep[lab == i] = 255
    if keep.any():
        keep = cv2.dilate(keep, np.ones((9, 9), np.uint8))
        a = cv2.inpaint(a, keep, 9, cv2.INPAINT_TELEA)
    return Image.fromarray(a), int((keep > 0).sum())


def crop_aspect(im, aspect, fx=0.5, fy=0.5):
    """Largest crop of the given width/height aspect; fx, fy place it (0 = left/top, 1 = right/bottom)."""
    w, h = im.size
    if w / h > aspect:
        nw = round(h * aspect); x = round((w - nw) * fx); return im.crop((x, 0, x + nw, h))
    nh = round(w / aspect); y = round((h - nh) * fy); return im.crop((0, y, w, y + nh))


def rounded(im, w_in, h_in, r_in=0.12, border=None):
    """Resize to the placed size at PPI and round the corners (alpha); optional thin border colour."""
    W, H = round(w_in * PPI), round(h_in * PPI)
    im = im.convert("RGB").resize((W, H), Image.LANCZOS)
    s = 4
    mask = Image.new("L", (W * s, H * s), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, W * s - 1, H * s - 1), radius=round(r_in * PPI * s), fill=255)
    mask = mask.resize((W, H), Image.LANCZOS)
    out = im.convert("RGBA"); out.putalpha(mask)
    if border:
        ov = Image.new("RGBA", (W * s, H * s), (0, 0, 0, 0))
        ImageDraw.Draw(ov).rounded_rectangle((0, 0, W * s - 1, H * s - 1), radius=round(r_in * PPI * s), outline=border, width=3 * s)
        out = Image.alpha_composite(out, ov.resize((W, H), Image.LANCZOS))
    return out


def save(im, name):
    # photos go in as JPEG (the deck must stay under the 10 MB CI limit); rounded corners are flattened onto white,
    # which is the background of every slide they sit on. The logo stays a transparent PNG.
    p = os.path.join(OUT, name)
    if name.endswith(".jpg"):
        if im.mode in ("RGBA", "LA", "P"):
            im = im.convert("RGBA"); bg = Image.new("RGB", im.size, (255, 255, 255)); bg.paste(im, mask=im.split()[3]); im = bg
        im.convert("RGB").save(p, quality=90, subsampling=0, optimize=True)
    else:
        im.save(p)
    print(name, im.size, os.path.getsize(p) // 1024, "KB")


def shot(bundle, view):
    p = os.path.join(SHOTS, f"{bundle}_{view}.png")
    if not os.path.exists(p):
        return None
    im, n = unmark(Image.open(p))
    print(f"  {bundle}_{view}: {Image.open(p).size}, {n} marker pixels painted out")
    return im


SITE, CLASS, MAIN = "umair-scan_007_e6d4f090f88e_r1119c", "umair-scan_003_6de634cbb8b2_r1119c", "umair-newRoomAttemptSadness_r1119c"
LROOM, LAB = "umair-scan_006_1e457a214ce1_r1119b6", "umair-scan_002_646070948603_r1106lev"
SPEC = {k: v for k, v in (a.split("=", 1) for a in os.environ.get("PICK", "").split(",") if "=" in a)}
LINE = (217, 222, 231, 255)

# 1. title hero (site) and closing hero (classroom): full-bleed right panel 6.0 x 7.5 in
im = shot(SITE, "3d")
if im is not None:
    save(crop_aspect(im, 6.0 / 7.5, fx=float(SPEC.get("herofx", "0.5"))).resize((round(6.0 * PPI), round(7.5 * PPI)), Image.LANCZOS), "hero_site.jpg")
    save(rounded(crop_aspect(im, 7.4 / 4.55), 7.4, 4.55), "site_main.jpg")
im2 = shot(SITE, SPEC.get("site2", "d-600"))
im = shot(CLASS, "3d")
if im is not None:
    save(crop_aspect(im, 6.0 / 7.5, fx=float(SPEC.get("endfx", "0.62"))).resize((round(6.0 * PPI), round(7.5 * PPI)), Image.LANCZOS), "hero_end.jpg")
    save(rounded(crop_aspect(im, 3.85 / 2.6), 3.85, 2.6, 0.1), "room_class.jpg")
    save(rounded(crop_aspect(im, 5.92 / 2.9), 5.92, 2.9, 0.1), "room_class_w.jpg")  # two-tile layout of slide 12
im = shot(MAIN, "3d")
if im is not None:
    save(rounded(crop_aspect(im, 3.85 / 2.6), 3.85, 2.6, 0.1), "room_main.jpg")
    save(rounded(crop_aspect(im, 5.92 / 2.9), 5.92, 2.9, 0.1), "room_main_w.jpg")
third = None
for b, label in ((LROOM, "lroom"), (LAB, "lab")):
    t = shot(b, SPEC.get(label, "3d"))
    if t is not None:
        save(rounded(crop_aspect(t, 3.85 / 2.6), 3.85, 2.6, 0.1), f"room_{label}.jpg")
if im2 is not None:
    save(rounded(crop_aspect(im2, 3.85 / 2.6), 3.85, 2.6, 0.1), "room_site.jpg")

# 2. mesh views of scan #7: rows 1 and 2 (centre 90 and 180), three panels each, label strip cut off
mv = Image.open(os.path.join(FIG, "screens/mesh-views-scan007-r226b.jpg")).convert("RGB")
W, H = mv.size; pw, rh = W / 3, H / 4
for r in (1, 2):
    for c in range(3):
        box = (round(c * pw) + 2, round(r * rh) + 36, round((c + 1) * pw) - 2, round((r + 1) * rh) - 2)
        p = mv.crop(box)
        save(rounded(p, 3.85, 3.85 * p.size[1] / p.size[0], 0.08), f"mesh_r{r}_c{c}.jpg")

# 3. viewer screenshots with the product UI (kept on purpose)
for src, name, w in (("screens/viewer-measure-newroom-2026-12-04.png", "ui_measure.jpg", 6.78),
                     ("screens/viewer-layers-newroom-2026-12-04.png", "ui_layers.jpg", 7.3)):
    im = Image.open(os.path.join(FIG, src))
    save(rounded(im, w, w * im.size[1] / im.size[0], 0.1, border=LINE), name)

# 4. poster, phone capture
im = Image.open(os.path.join(FIG, "poster.jpg"))
save(rounded(im, 3.29, 3.29 * im.size[1] / im.size[0], 0.06, border=LINE), "poster.jpg")
im = Image.open(os.path.join(FIG, "app-capture.png"))
save(rounded(im, 2.2, 2.2 * im.size[1] / im.size[0], 0.25, border=(15, 27, 45, 255)), "phone.jpg")

# 5. logos
lg = Image.open(os.path.join(REPO, "prototype/web-ui/public/images/logo-new-removebg-preview.png")).convert("RGBA")
save(lg.crop(lg.getbbox()), "logo.png")
save(Image.open(os.path.join(FIG, "FASTLogo.jpg")).convert("RGB"), "fast.jpg")

# 6. featureless walls (scan_009), slides 12 and 13. Skipped where the inputs are missing (the deck then shows placeholders).
#    Video frames of the plain stretch: dataset/scan_009_057ed3beb4fc/inspect_blank_wall_45-60s/ (frame check of the run log,
#    R-121 correction; frames.txt there gives 0 keypoints and "ARCore lost" for these three) on the PC that has the dataset.
#    Top views and room-centre views: src/arcore3dgs/offpath_views.py on R-145 and R-222b, written to <shots_dir>/featureless/.
FLD = os.path.join(REPO, "dataset/scan_009_057ed3beb4fc/inspect_blank_wall_45-60s")
for i, f in enumerate(("051.80s_frame_01560_placed.jpg", "055.21s_frame_01662_NOTplaced.jpg", "058.15s_frame_01750_NOTplaced.jpg"), 1):
    p = os.path.join(FLD, f)
    if os.path.exists(p):
        save(rounded(crop_aspect(Image.open(p), 16 / 9), 1.91, 1.91 * 9 / 16, 0.08), f"fl_frame{i}.jpg")
FLS = os.path.join(SHOTS, "featureless")
k = int(SPEC.get("flyaw", "90")) // 45  # ring view: 8 views 45 degrees apart, 900 px each; 90 = the curtain wall
for run, tag in (("r145", "before"), ("r222b", "after")):
    p = os.path.join(FLS, f"{run}_plan.jpg")
    if os.path.exists(p):  # 900 x 900, a title line at the top; the same centre crop for both runs
        save(rounded(Image.open(p).convert("RGB").crop((110, 120, 790, 800)), 2.3, 2.3, 0.1, border=LINE), f"fl_plan_{tag}.jpg")  # centre: the room
    p = os.path.join(FLS, f"{run}_ring.jpg")
    if os.path.exists(p):  # top row: colour views, a label at the top left of each
        save(rounded(Image.open(p).convert("RGB").crop((k * 900 + 12, 24, k * 900 + 888, 900)), 2.3, 2.3, 0.1), f"fl_view_{tag}.jpg")
