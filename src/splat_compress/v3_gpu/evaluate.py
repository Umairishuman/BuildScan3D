"""Quality of a compressed splat against the original: render both at the same cameras and compare (PSNR, SSIM).

This measures the loss from compression only, not the accuracy against the real photos (same method as the v2 README).
Needs CUDA and gsplat (the nerfstudio environment). NOT YET RUN: written 2026-11-23 on a machine without a GPU.

  python -m splat_compress.v3_gpu.evaluate original.ply compressed.ply --frames-json <work>/frames.json [--set ...]

Cameras come from the pipeline's frames.json (same fields compare_models.py reads: W, H, fx, fy, cx, cy and per frame
`c2w` in the OpenGL convention). Views = the held-out split in the config, capped at evaluate.max_views.
"""
import argparse
import json

import numpy as np
import torch

from .config import load_config
from .splat_io import read_ply, sh_degree_of

GL_TO_CV = np.diag([1, -1, -1, 1.0])


def pick_views(n_frames, split, max_views):
    if split == "every10":
        ids = list(range(0, n_frames, 10))
    elif split == "nerfstudio":          # train = linspace(0, n-1, ceil(0.9 n)); the rest are held out
        train = set(np.linspace(0, n_frames - 1, int(np.ceil(n_frames * 0.9)), dtype=int).tolist())
        ids = [i for i in range(n_frames) if i not in train]
    else:
        raise ValueError(f"evaluate.split must be 'every10' or 'nerfstudio', got {split!r}")
    if max_views and len(ids) > max_views:
        ids = [ids[i] for i in np.linspace(0, len(ids) - 1, max_views, dtype=int)]
    return ids


def depth_stats(da, db, aa, ab, min_alpha=0.5, max_depth=None):
    """Depth difference between two renders where both are solid (alpha > min_alpha) and have depth. Returns the
    absolute differences (scene units, metres in this pipeline) and the relative ones (share of the original depth).
    `max_depth` (evaluate.depth_max_m, off by default) leaves out pixels whose ORIGINAL depth is larger: surfaces seen
    through openings or the sky are loose, far splats whose depth changes tens of mm (R-162) and are not what is measured."""
    m = (aa > min_alpha) & (ab > min_alpha) & (da > 0) & (db > 0)
    if max_depth:
        m &= da <= max_depth
    d = (da - db).abs()[m]
    return d, d / da[m]


def psnr(a, b):
    mse = ((a - b) ** 2).mean().clamp(min=1e-12)
    return float(-10 * torch.log10(mse))


@torch.no_grad()
def render(splats, c2w_gl, K, W, H, cfg, dev):
    from gsplat import rasterization          # imported here so the module loads (and its helpers test) without gsplat
    w2c = torch.tensor(np.linalg.inv(np.array(c2w_gl) @ GL_TO_CV), dtype=torch.float32, device=dev)[None]
    colors = torch.cat([splats["dc"][:, None, :], splats["rest"].transpose(1, 2)], 1)   # (N, 1 + K, 3)
    quats = torch.nn.functional.normalize(splats["rot"], dim=-1)
    out, alphas, _ = rasterization(splats["xyz"], quats, torch.exp(splats["scale"]), torch.sigmoid(splats["opacity"]),
                                   colors, w2c, K, W, H, sh_degree=sh_degree_of(splats), render_mode="RGB+ED",
                                   near_plane=cfg["near"], far_plane=cfg["far"])
    return out[0, ..., :3].clamp(0, 1), out[0, ..., 3], alphas[0, ..., 0]


def _mean(rows, key):
    v = [r[key] for r in rows if r[key] is not None]
    return float(np.mean(v)) if v else None


class Reference:
    """The original splat rendered once at the evaluation views; `score()` then compares any number of compressed
    splats against those cached renders (a sweep over many variants costs one render per variant, not two)."""

    def __init__(self, original, frames_json, cfg, dev):
        ev = cfg["evaluate"]
        self.ev, self.dev = ev, dev
        with open(frames_json, encoding="utf-8") as f:
            meta = json.load(f)
        s = ev["scale"]
        self.W, self.H = meta["W"] // s, meta["H"] // s
        self.K = torch.tensor([[[meta["fx"] / s, 0, meta["cx"] / s], [0, meta["fy"] / s, meta["cy"] / s], [0, 0, 1]]],
                              dtype=torch.float32, device=dev)
        a = original if isinstance(original, dict) else read_ply(original, dev)
        self.views = []
        for i in pick_views(len(meta["frames"]), ev["split"], ev["max_views"]):
            c2w = meta["frames"][i]["c2w"]
            self.views.append((i, c2w, *render(a, c2w, self.K, self.W, self.H, ev, dev)))

    def score(self, compressed):
        from pytorch_msssim import ssim
        b = compressed if isinstance(compressed, dict) else read_ply(compressed, self.dev)
        rows = []
        for i, c2w, ra, da, aa in self.views:
            rb, db, ab = render(b, c2w, self.K, self.W, self.H, self.ev, self.dev)
            dabs, drel = depth_stats(da, db, aa, ab, max_depth=self.ev.get("depth_max_m"))
            rows.append(dict(frame=i, psnr=psnr(ra, rb),
                             depth_mm_median=float(dabs.median() * 1000) if len(dabs) else None,
                             depth_mm_p95=float(torch.quantile(dabs, 0.95) * 1000) if len(dabs) else None,
                             depth_rel_median_pct=float(drel.median() * 100) if len(drel) else None,
                             ssim=float(ssim(ra.permute(2, 0, 1)[None], rb.permute(2, 0, 1)[None], data_range=1.0))))
        return summarize(rows)


def summarize(rows):
    return dict(views=len(rows), psnr_mean=float(np.mean([r["psnr"] for r in rows])),
                psnr_min=float(np.min([r["psnr"] for r in rows])),
                depth_mm_median=_mean(rows, "depth_mm_median"), depth_mm_p95=_mean(rows, "depth_mm_p95"),
                depth_mm_worst_p95=max([r["depth_mm_p95"] for r in rows if r["depth_mm_p95"] is not None], default=None),
                depth_rel_median_pct=_mean(rows, "depth_rel_median_pct"),
                ssim_mean=float(np.mean([r["ssim"] for r in rows])), per_view=rows)


def evaluate(original_ply, compressed_ply, frames_json, cfg):
    if not torch.cuda.is_available():
        raise RuntimeError("evaluate needs CUDA (gsplat's rasterizer)")
    return Reference(original_ply, frames_json, cfg, torch.device("cuda")).score(compressed_ply)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("original")
    ap.add_argument("compressed")
    ap.add_argument("--frames-json", required=True)
    ap.add_argument("--config")
    ap.add_argument("--set", action="append", default=[], metavar="KEY=VALUE")
    ap.add_argument("--out", help="write the result as JSON here")
    a = ap.parse_args(argv)
    res = evaluate(a.original, a.compressed, a.frames_json, load_config(a.config, a.set))
    print(f"{res['views']} views: PSNR mean {res['psnr_mean']:.2f} dB (min {res['psnr_min']:.2f}), SSIM {res['ssim_mean']:.4f}")
    if res["depth_mm_median"] is not None:
        print(f"depth difference vs original: median {res['depth_mm_median']:.2f} mm, p95 {res['depth_mm_p95']:.2f} mm "
              f"(worst view p95 {res['depth_mm_worst_p95']:.2f} mm), median {res['depth_rel_median_pct']:.3f} % of depth")
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            json.dump(res, f, indent=1)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
