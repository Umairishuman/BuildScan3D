"""Web bundle of one scan, compressed per label group (what `src/arcore3dgs/export_web.py` makes with `to_spz.mjs`).

  python -m splat_compress.v3_gpu.bundle splat.ply <semantic_dir> out_dir --frames-json <work>/frames.json --device cuda \\
      [--set bundle.format=sog] [--set bundle.drop_fraction=0.1] [--set bundle.template=<existing bundle dir>]

1. scores every splat once over the WHOLE model (a splat hidden by another group must still count as hidden),
2. drops the lowest `bundle.drop_fraction` (or, when `bundle.budget` is set, the largest fraction whose pruned model stays
   inside the depth / PSNR budget against the original; the budget values are the team's to set, off by default),
3. splits what is left into the groups of `bundle.groups` (class names or `prefix*` patterns, from the semantic folder's
   `labels.npy` + `semantic.json`), encodes every group as `bundle.format` (`sog`, `spz`, `ply`),
4. copies `scan.json` (group urls and counts updated) and `mesh.glb` from `bundle.template`, an existing bundle of the
   same scan, so the web viewer can open the result unchanged (template == out_dir rewrites the bundle in place),
5. optionally decodes every group again, joins them and scores the result against the original (`bundle.evaluate`).
`report.json` has bytes, splats and encode seconds per group. Quality = compression loss against the original splat.
"""
import argparse
import fnmatch
import json
import os
import shutil
import time

import numpy as np
import torch

from .config import load_config
from .evaluate import Reference
from .significance import choose_drop_fraction, eval_view_ids, score_splats, select_drop
from .splat_io import concat, read_ply, resolve_device, subset, write_ply
from .writers import FORMATS, decode_to_ply


def group_masks(labels, class_names, groups):
    """{group: boolean mask over splats}. A group lists class names; `wall_*` style patterns are allowed. A name that
    matches no class is ignored (a scan may have no windows); a splat in no group is an error (nothing may vanish)."""
    masks, seen = {}, np.zeros(len(labels), bool)
    for g, members in groups.items():
        ids = [i for i, n in enumerate(class_names) if any(fnmatch.fnmatchcase(n, m) for m in members)]
        masks[g] = np.isin(labels, ids)
        if (seen & masks[g]).any():
            raise ValueError(f"group '{g}' overlaps an earlier group")
        seen |= masks[g]
    if not seen.all():
        raise ValueError(f"{int((~seen).sum())} splats belong to no group (check bundle.groups against the class list)")
    return masks


def write_scan_json(template_dir, out_dir, report):
    """scan.json of the template bundle with this run's group files and counts; mesh.glb copied as it is."""
    with open(os.path.join(template_dir, "scan.json"), encoding="utf-8") as f:
        scan = json.load(f)
    missing = sorted(set(report["groups"]) - {g["key"] for g in scan["groups"]})
    if missing:   # splats the viewer would never show: refuse instead of dropping them
        raise ValueError(f"groups {missing} have splats but are not in the template scan.json ({template_dir})")
    groups = []
    for g in scan["groups"]:
        if g["key"] in report["groups"]:
            info = report["groups"][g["key"]]
            groups.append(dict(g, url=info["file"], splats=info["splats"]))
    scan["groups"] = groups
    with open(os.path.join(out_dir, "scan.json"), "w", encoding="utf-8") as f:
        json.dump(scan, f, indent=1)
    if scan.get("mesh") and os.path.abspath(template_dir) != os.path.abspath(out_dir):   # in place: the mesh is already there
        shutil.copy(os.path.join(template_dir, scan["mesh"]), os.path.join(out_dir, scan["mesh"]))


def run_bundle(cfg, src, semantic_dir, out_dir, frames_json, log=print):
    dev = resolve_device(cfg["device"])
    if dev.type != "cuda":
        raise RuntimeError("bundle needs CUDA (significance scoring renders with gsplat)")
    b = cfg["bundle"]
    fmt = b["format"]
    if fmt not in FORMATS:
        raise ValueError(f"bundle.format '{fmt}' unknown; known: {sorted(FORMATS)}")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(semantic_dir, "semantic.json"), encoding="utf-8") as f:
        names = json.load(f)["classes"]
    labels = np.load(os.path.join(semantic_dir, "labels.npy"))
    splats = read_ply(src, dev)
    n0 = len(splats["xyz"])
    if len(labels) != n0:
        raise ValueError(f"labels.npy has {len(labels)} entries but {src} has {n0} splats")
    masks = group_masks(labels, names, b["groups"])
    ref = Reference(splats, frames_json, cfg, dev) if b["evaluate"] else None
    with open(frames_json, encoding="utf-8") as f:
        n_frames = len(json.load(f)["frames"])
    exclude = eval_view_ids(n_frames, cfg["evaluate"]) if cfg["significance"]["exclude_eval_views"] else ()
    t = time.perf_counter()
    scores, n_views = score_splats(splats, frames_json, cfg["significance"], dev, exclude)
    min_score, frac, budget_rows = cfg["significance"]["min_score"], b["drop_fraction"], None
    bud = b["budget"]
    if any(bud[k] is not None for k in ("depth_mm_worst_p95", "psnr_mean", "psnr_min")):
        if ref is None:
            raise ValueError("bundle.budget needs bundle.evaluate = true (it scores each candidate against the original)")
        frac, rows = choose_drop_fraction(lambda f: ref.score(subset(splats, select_drop(scores, f, min_score))),
                                          bud["candidates"], bud["depth_mm_worst_p95"], bud["psnr_mean"], bud["psnr_min"])
        budget_rows = [dict(drop=f, ok=ok, psnr_mean=r["psnr_mean"], psnr_min=r["psnr_min"],
                            depth_mm_worst_p95=r["depth_mm_worst_p95"]) for f, r, ok in rows]
        log(f"budget {({k: v for k, v in bud.items() if k != 'candidates' and v is not None})}: drop {frac:.0%} "
            f"(tried {[f'{f:.0%}' for f, _, _ in rows]})")
    keep = select_drop(scores, frac, min_score)
    score_s = time.perf_counter() - t
    log(f"significance over {n_views} views: {score_s:.1f} s, keep {int(keep.sum()):,} of {n0:,}")
    report = dict(input=os.path.abspath(src), format=fmt, drop_fraction=frac, input_splats=n0,
                  score_views=n_views, score_seconds=round(score_s, 1), budget_tried=budget_rows, groups={})
    wcfg = dict(cfg["write"])
    decoded = []
    for g, m in masks.items():
        sel = keep & torch.from_numpy(m).to(dev)
        n = int(sel.sum())
        if n == 0:
            continue
        wcfg["name"] = g
        tmp = os.path.join(out_dir, f"_{g}.ply")
        write_ply(subset(splats, sel), tmp)
        t = time.perf_counter()
        path = FORMATS[fmt](tmp, out_dir, wcfg, dict(device=dev)) if fmt != "ply" else tmp
        enc_s = time.perf_counter() - t
        report["groups"][g] = dict(file=os.path.basename(path), splats=n, bytes=os.path.getsize(path),
                                   encode_s=round(enc_s, 2))
        if ref is not None:
            dec = os.path.join(out_dir, f"_dec_{g}.ply")
            if fmt != "ply":
                decode_to_ply(path, dec, cfg["write"])
            else:
                shutil.copy(path, dec)
            decoded.append(read_ply(dec, dev))
            os.remove(dec)
        if fmt != "ply":
            os.remove(tmp)
        log(f"{g}: {n:,} splats -> {report['groups'][g]['bytes'] / 1e6:.1f} MB in {enc_s:.1f} s")
    report["total_bytes"] = sum(v["bytes"] for v in report["groups"].values())
    report["output_splats"] = sum(v["splats"] for v in report["groups"].values())
    if ref is not None:
        r = ref.score(concat(decoded))
        report["quality"] = {k: r[k] for k in ("views", "psnr_mean", "psnr_min", "ssim_mean", "depth_mm_median",
                                               "depth_mm_p95", "depth_mm_worst_p95")}
        log(f"bundle {report['total_bytes'] / 1e6:.1f} MB, {r['psnr_mean']:.2f} dB (min {r['psnr_min']:.2f}), "
            f"SSIM {r['ssim_mean']:.4f}, depth median {r['depth_mm_median']:.2f} mm, "
            f"worst-view p95 {r['depth_mm_worst_p95']:.1f} mm")
    if b["template"]:
        write_scan_json(os.path.expanduser(b["template"]), out_dir, report)
    with open(os.path.join(out_dir, "report.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, indent=1)
    return report


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src")
    ap.add_argument("semantic_dir")
    ap.add_argument("out_dir")
    ap.add_argument("--frames-json", required=True)
    ap.add_argument("--config")
    ap.add_argument("--set", action="append", default=[], metavar="KEY=VALUE")
    ap.add_argument("--device")
    a = ap.parse_args(argv)
    over = list(a.set) + ([f"device={a.device}"] if a.device else [])
    run_bundle(load_config(a.config, over), a.src, a.semantic_dir, a.out_dir, a.frames_json)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
