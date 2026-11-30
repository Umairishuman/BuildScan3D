"""Matrix run on one scan: pruning fraction x delivery encoder, each row scored against the ORIGINAL splat.

  python -m splat_compress.v3_gpu.sweep original.ply out_dir --frames-json <work>/frames.json --device cuda \\
      [--config my.json] [--set sweep.drop_fractions=[0,0.2] ...]

What it does (all on the GPU, see PLAN.md):
  1. reads the original, scores every splat once (render-based significance, `significance.py`);
  2. renders the original once at the evaluation views (`evaluate.Reference`);
  3. for every fraction in `sweep.drop_fractions`: drops the lowest-scored splats, writes a PLY, and for every encoder in
     `sweep.encoders` writes the delivered file (`ply`, `spz`, `sog`), decodes it back to a PLY with splat-transform,
     renders it at the same views and records size, encoding time, PSNR / SSIM and the depth difference in mm.
Rows are appended to `rows.jsonl` as they finish (a crash keeps what was done) and summarised in `results.tsv`.
Quality is the compression loss against the original splat, not accuracy against photos.
"""
import argparse
import copy
import json
import os
import time

import torch

from .config import apply_overrides, load_config
from .evaluate import Reference, pick_views
from .significance import pick_frames, score_splats, select_drop
from .splat_io import read_ply, resolve_device, subset, write_ply
from .stages import sh_reduce
from .writers import FORMATS, decode_to_ply

COLUMNS = ["scan", "drop", "encoder", "splats", "bytes", "mb", "encode_s", "psnr_mean", "psnr_min", "ssim",
           "depth_mm_median", "depth_mm_p95", "depth_mm_worst_p95", "worst_frame", "score_views", "score_overlap", "peak_gpu_mb"]


def scoring_views(n_frames, sig_cfg, ev_cfg):
    """(scoring frames, held-out evaluation frames); with significance.exclude_eval_views the scoring set skips the latter."""
    e = pick_views(n_frames, ev_cfg["split"], ev_cfg["max_views"])
    s = pick_frames(n_frames, sig_cfg["stride"], sig_cfg["max_views"], sig_cfg["offset"],
                    e if sig_cfg["exclude_eval_views"] else ())
    return s, e


def overlap(n_frames, sig_cfg, ev_cfg):
    """How many frames the significance scoring uses that evaluation also measures on (should be 0)."""
    s, e = scoring_views(n_frames, sig_cfg, ev_cfg)
    return len(set(s) & set(e))


def encoder_cfg(write_cfg, enc):
    """The write section with this encoder's overrides (`set`: keys relative to `write`, e.g. {"sog.sh_color_error": 2})."""
    return apply_overrides({"write": copy.deepcopy(write_cfg)}, [f"write.{k}={json.dumps(v)}" for k, v in
                                                                enc.get("set", {}).items()])["write"]


def tsv_line(row):
    return "\t".join("" if row.get(c) is None else (f"{row[c]:.4g}" if isinstance(row[c], float) else str(row[c]))
                     for c in COLUMNS)


def run_sweep(cfg, src, frames_json, out_dir, scan=None, log=print):
    dev = resolve_device(cfg["device"])
    if dev.type != "cuda":
        raise RuntimeError("sweep needs CUDA (significance scoring and evaluation render with gsplat)")
    sw = cfg["sweep"]
    os.makedirs(out_dir, exist_ok=True)
    scan = scan or os.path.basename(os.path.dirname(os.path.abspath(src)))
    with open(frames_json, encoding="utf-8") as f:
        n_frames = len(json.load(f)["frames"])
    ov = overlap(n_frames, cfg["significance"], cfg["evaluate"])
    _, held_out = scoring_views(n_frames, cfg["significance"], cfg["evaluate"])
    if ov:
        log(f"WARNING: {ov} scoring views are also evaluation views (set significance.stride / offset to avoid it)")
    torch.cuda.reset_peak_memory_stats(dev)
    t = time.perf_counter()
    orig = read_ply(src, dev)
    n0 = len(orig["xyz"])
    ref = Reference(orig, frames_json, cfg, dev)
    log(f"{scan}: {n0:,} splats, reference renders {len(ref.views)} views in {time.perf_counter() - t:.1f} s")
    splats = orig
    if sw["sh_degree"] is not None:
        splats, _ = sh_reduce(orig, dict(sh_degree=sw["sh_degree"], drop_normals=False), None)
    del orig
    t = time.perf_counter()
    scores, n_views = score_splats(splats, frames_json, cfg["significance"], dev,
                                   held_out if cfg["significance"]["exclude_eval_views"] else ())
    torch.cuda.synchronize()
    log(f"significance over {n_views} views: {time.perf_counter() - t:.1f} s")
    rows_path = os.path.join(out_dir, "rows.jsonl")
    rows = []
    for frac in sw["drop_fractions"]:
        sub = subset(splats, select_drop(scores, frac, cfg["significance"]["min_score"]))
        tag = f"d{int(round(frac * 100)):02d}"
        for enc in sw["encoders"]:
            wcfg = encoder_cfg(cfg["write"], enc)
            wcfg["name"] = f"{tag}_{enc['name']}"
            fmt = enc["format"]
            t = time.perf_counter()
            ply = os.path.join(out_dir, f"{tag}.ply")
            if not os.path.exists(ply):
                write_ply(sub, ply)
            path = FORMATS[fmt](ply, out_dir, wcfg, dict(device=dev)) if fmt != "ply" else ply
            enc_s = time.perf_counter() - t
            if fmt == "ply":
                res = ref.score(sub)
            else:
                dec = os.path.join(out_dir, f"_decoded_{tag}_{enc['name']}.ply")
                decode_to_ply(path, dec, cfg["write"])
                res = ref.score(dec)
                os.remove(dec)
            size = os.path.getsize(path)
            row = dict(scan=scan, drop=frac, encoder=enc["name"], splats=len(sub["xyz"]), bytes=size, mb=size / 1e6,
                       encode_s=enc_s if fmt != "ply" else None, score_views=n_views, score_overlap=ov,
                       worst_frame=min(res["per_view"], key=lambda r: r["psnr"])["frame"],
                       peak_gpu_mb=round(torch.cuda.max_memory_allocated(dev) / 1e6),
                       **{k: res[k] for k in ("psnr_mean", "psnr_min", "ssim_mean", "depth_mm_median", "depth_mm_p95",
                                              "depth_mm_worst_p95")})
            row["ssim"] = row.pop("ssim_mean")
            rows.append(row)
            with open(rows_path, "a", encoding="utf-8") as f:
                f.write(json.dumps(row) + "\n")
            log(tsv_line(row))
            if not sw["keep_files"] and fmt != "ply":
                os.remove(path)
            torch.cuda.empty_cache()
        if not sw["keep_files"]:
            os.remove(os.path.join(out_dir, f"{tag}.ply"))
    with open(os.path.join(out_dir, "results.tsv"), "w", encoding="utf-8") as f:
        f.write("\t".join(COLUMNS) + "\n" + "\n".join(tsv_line(r) for r in rows) + "\n")
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src")
    ap.add_argument("out_dir")
    ap.add_argument("--frames-json", required=True)
    ap.add_argument("--config")
    ap.add_argument("--set", action="append", default=[], metavar="KEY=VALUE")
    ap.add_argument("--device")
    ap.add_argument("--scan", help="label for the rows (default: folder name of the input)")
    a = ap.parse_args(argv)
    over = list(a.set) + ([f"device={a.device}"] if a.device else [])
    run_sweep(load_config(a.config, over), a.src, a.frames_json, a.out_dir, a.scan)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
