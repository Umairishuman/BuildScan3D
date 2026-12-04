"""Gaussian memory budget (geo_splatfacto.py --gauss_budget N, 2026-12-04, opt-in).

Why: with the DashGaussian schedule the model renders at reduced resolution until stop_split_at and at full resolution
after. On Infinix construction-site scans it holds 2.1-2.8 M Gaussians at that switch; full resolution then no longer
fits the RTX 3070's 8 GB and Windows spills into shared memory (steps 0.14 s -> 2-3.7 s, TRAINING.md R-228b). Once
densification has stopped, the lowest-importance Gaussians are pruned down to N, once, before the first full-resolution
step. The default densification is unchanged (MCMC caps were rejected: lower held-out PSNR).

Importance = sigmoid(opacity). The last opacity reset is >= 1500 steps before the switch in the v9 recipe (reset every
3000 steps), so opacity has been re-learned and reflects how much a Gaussian is needed; Gaussians that never become
opaque again are the ones that contribute least to any render. Pruning goes through gsplat's own strategy op
(gsplat.strategy.ops.remove, the one DefaultStrategy prunes with), so the Adam moments and the strategy's running
state stay aligned with the parameters.

torch only (gsplat imported when pruning): tested on CPU in tests/test_gauss_budget.py.
"""
import torch


def importance(params):
    """per-Gaussian importance score [N] (higher = keep): sigmoid(opacity)"""
    return torch.sigmoid(params["opacities"].detach().reshape(-1).float())


def budget_mask(score, budget):
    """bool [N], True = remove: everything but the `budget` highest scores (none when budget <= 0 or N <= budget)"""
    n = score.shape[0]
    mask = torch.zeros(n, dtype=torch.bool, device=score.device)
    if budget <= 0 or n <= budget:
        return mask
    keep = torch.topk(score, int(budget), largest=True, sorted=False).indices
    mask[:] = True
    mask[keep] = False
    return mask


@torch.no_grad()
def rebind_optimizers(params, optimizers):
    """After a nerfstudio checkpoint resume the optimizers hold the wrong tensors: the trainer builds them on the
    model's initial parameters, then SplatfactoModel.load_state_dict replaces every gauss_params entry with a new
    Parameter of the checkpoint's size and Optimizer.load_state_dict attaches the saved Adam moments to the OLD ones.
    Those never get a gradient (Adam skips them) and gsplat's remove() would index them. This points each optimizer
    at the live parameter again and moves the moments over (dropped if their shape does not match).
    Returns the names that were rebound."""
    rebound = []
    for name, p in params.items():
        opt = optimizers.get(name)
        if opt is None or len(opt.param_groups) != 1 or len(opt.param_groups[0]["params"]) != 1:
            continue
        old = opt.param_groups[0]["params"][0]
        if old is p:
            continue
        st = opt.state.pop(old, {})
        if any(isinstance(v, torch.Tensor) and v.dim() > 0 and v.shape != p.shape for v in st.values()):
            st = {}
        opt.param_groups[0]["params"] = [p]
        if st:
            opt.state[p] = st
        rebound.append(name)
    return rebound


@torch.no_grad()
def prune_to_budget(params, optimizers, state, budget, score=None):
    """Removes the lowest-importance Gaussians in place until at most `budget` are left.

    params: dict / ParameterDict of per-Gaussian parameters (first dim = N); optimizers: one optimizer per param name
    (states are pruned with the params); state: the strategy's running state (per-Gaussian tensors pruned, None and
    scalars kept). Returns (removed, before). budget <= 0: nothing is touched."""
    n = int(params["means"].shape[0])
    if budget <= 0 or n <= budget:
        return 0, n
    from gsplat.strategy.ops import remove
    mask = budget_mask(importance(params) if score is None else score, budget)
    remove(params=params, optimizers=optimizers, state=state, mask=mask)
    return int(mask.sum()), n
