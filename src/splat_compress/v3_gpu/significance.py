"""Render-based significance pruning (LightGaussian-style): score every splat by how much it matters in real renders,
then drop the least significant ones.

Score of splat i = sum over views of |d(sum of rendered pixels) / d(opacity_i)| when every splat is white on a black
background. That is the amount the image would change if splat i's opacity changed: it grows with the splat's opacity,
its screen area, and how little the splats in front of it already cover it (occluded splats score ~0), which is what the
older opacity x volume rule cannot see.

Needs CUDA and gsplat. Views come from the pipeline's frames.json (same fields compare_models.py reads).
NOT YET RUN on a GPU when written (2026-11-30).
"""
import json

import numpy as np
import torch

from .splat_io import subset

GL_TO_CV = np.diag([1, -1, -1, 1.0])


def pick_frames(n_frames, stride, max_views, offset=0, exclude=()):
    """Evenly spread frame indices: every `stride`-th frame from `offset`, without the frames in `exclude`, thinned to
    at most `max_views` (0 = no cap). `offset` / `exclude` keep the scoring views away from the cameras that
    evaluate.py measures on (e.g. stride 1 + exclude = every frame that is not held out)."""
    if stride < 1:
        raise ValueError(f"significance.stride must be >= 1, got {stride}")
    skip = set(exclude)
    ids = [i for i in range(offset, n_frames, stride) if i not in skip]
    if max_views and len(ids) > max_views:
        ids = [ids[i] for i in np.linspace(0, len(ids) - 1, max_views).round().astype(int)]
    return ids


def select_drop(scores, drop_fraction, min_score):
    """Boolean keep-mask: drop splats with score <= min_score, then the lowest `drop_fraction` of all splats by score."""
    if not 0.0 <= drop_fraction < 1.0:
        raise ValueError(f"significance.drop_fraction must be in [0, 1), got {drop_fraction}")
    keep = scores > min_score
    if drop_fraction > 0 and len(scores):
        k = int(round(drop_fraction * len(scores)))
        if k > 0:
            thr = torch.kthvalue(scores, k).values
            keep &= scores > thr
    return keep


def choose_drop_fraction(score_fn, candidates, depth_mm_worst_p95=None, psnr_mean=None, psnr_min=None):
    """Largest candidate drop fraction whose result still meets the budget; (fraction, [(fraction, result, ok), ...]).

    `score_fn(fraction)` returns the evaluate.py result of the model pruned by that fraction. Budget (None = no limit):
    worst-view depth p95 at most `depth_mm_worst_p95` mm, mean PSNR at least `psnr_mean` dB, worst-view PSNR at least
    `psnr_min` dB. Candidates are tried from small to large and the search stops at the first one that fails (pruning
    more never helps), so the cost is one evaluation per candidate tried. 0.0 is always tried first; if even that
    fails the budget the answer is 0.0 (the budget cannot be met by pruning, the encoder alone may already exceed it)."""
    rows, best = [], 0.0
    for f in sorted(set([0.0] + list(candidates))):
        r = score_fn(f)
        ok = ((depth_mm_worst_p95 is None or (r["depth_mm_worst_p95"] or 0.0) <= depth_mm_worst_p95)
              and (psnr_mean is None or r["psnr_mean"] >= psnr_mean)
              and (psnr_min is None or r["psnr_min"] >= psnr_min))
        rows.append((f, r, ok))
        if not ok:
            break
        best = f
    return best, rows


def eval_view_ids(n_frames, eval_cfg):
    """The frames evaluate.py measures on (the held-out views), so scoring can leave them out."""
    from .evaluate import pick_views
    return pick_views(n_frames, eval_cfg["split"], eval_cfg["max_views"])


def score_splats(splats, frames_json, cfg, dev, exclude=()):
    """Accumulated per-splat significance over the selected views (see module doc)."""
    from gsplat import rasterization          # here so the helpers above import and test without gsplat / CUDA
    with open(frames_json, encoding="utf-8") as f:
        meta = json.load(f)
    s = cfg["scale"]
    W, H = meta["W"] // s, meta["H"] // s
    K = torch.tensor([[[meta["fx"] / s, 0, meta["cx"] / s], [0, meta["fy"] / s, meta["cy"] / s], [0, 0, 1]]],
                     dtype=torch.float32, device=dev)
    means, scales = splats["xyz"], torch.exp(splats["scale"])
    quats = torch.nn.functional.normalize(splats["rot"], dim=-1)
    base_op = torch.sigmoid(splats["opacity"])
    white = torch.ones(len(means), 3, device=dev)
    total = torch.zeros(len(means), device=dev)
    ids = pick_frames(len(meta["frames"]), cfg["stride"], cfg["max_views"], cfg["offset"], exclude)
    for i in ids:
        w2c = torch.tensor(np.linalg.inv(np.array(meta["frames"][i]["c2w"]) @ GL_TO_CV), dtype=torch.float32,
                           device=dev)[None]
        op = base_op.clone().requires_grad_(True)
        img, _, _ = rasterization(means, quats, scales, op, white, w2c, K, W, H, near_plane=cfg["near"],
                                  far_plane=cfg["far"])
        img.sum().backward()
        total += op.grad.abs()
    return total, len(ids)


def significance(splats, cfg, ctx):
    dev = ctx["device"]
    if dev.type != "cuda":
        raise RuntimeError("significance pruning renders with gsplat and needs device cuda")
    if not cfg["frames_json"]:
        raise ValueError("significance.frames_json is not set (path to the scan's frames.json)")
    n = len(splats["xyz"])
    exclude = ()
    if cfg["exclude_eval_views"]:
        with open(cfg["frames_json"], encoding="utf-8") as f:
            exclude = eval_view_ids(len(json.load(f)["frames"]), ctx["cfg"]["evaluate"])
    scores, n_views = score_splats(splats, cfg["frames_json"], cfg, dev, exclude)
    keep = select_drop(scores, cfg["drop_fraction"], cfg["min_score"])
    q = torch.quantile(scores[torch.randperm(n, device=dev)[:min(n, 1_000_000)]], torch.tensor([0.1, 0.5, 0.9], device=dev))
    return subset(splats, keep), dict(splats_in=n, splats_out=int(keep.sum()), views=n_views,
                                      score_p10_p50_p90=[float(x) for x in q],
                                      never_visible=int((scores == 0).sum()))
