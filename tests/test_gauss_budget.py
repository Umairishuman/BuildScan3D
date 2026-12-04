"""--gauss_budget (gauss_budget.py, geo_splatfacto.py): pruning to N Gaussians keeps parameters, Adam moments and the
strategy state aligned, keeps the most opaque ones, and budget 0 changes nothing.

Needs torch + gsplat (nerfstudio-env), skipped in CI; the model test also needs nerfstudio. CPU only.
"""
import pytest

torch = pytest.importorskip("torch")
pytest.importorskip("gsplat")

from gauss_budget import budget_mask, prune_to_budget  # noqa: E402

N = 50
SHAPES = dict(means=(3,), scales=(3,), quats=(4,), features_dc=(3,), features_rest=(15, 3), opacities=(1,))


def scene(n=N, seed=0):
    """params with distinct opacities, one Adam per param with populated moments, DefaultStrategy-like state"""
    g = torch.Generator().manual_seed(seed)
    params = torch.nn.ParameterDict({k: torch.nn.Parameter(torch.randn((n,) + s, generator=g)) for k, s in SHAPES.items()})
    params["opacities"] = torch.nn.Parameter(torch.randperm(n, generator=g).float().reshape(n, 1) / n - 0.5)
    opts = {k: torch.optim.Adam([p], lr=1e-3) for k, p in params.items()}
    loss = sum((p * torch.randn(p.shape, generator=g)).sum() for p in params.values())
    loss.backward()
    for o in opts.values():
        o.step()
        o.zero_grad()
    state = dict(grad2d=torch.arange(n).float(), count=torch.arange(n).float() * 2, radii=None, scene_scale=1.0)
    return params, opts, state


def snapshot(params, opts, state):
    out = {k: (p.detach().clone(), opts[k].state[p]["exp_avg"].clone(), opts[k].state[p]["exp_avg_sq"].clone())
           for k, p in params.items()}
    return out, {k: v.clone() for k, v in state.items() if isinstance(v, torch.Tensor)}


def check_pruned(params, opts, state, before, budget):
    prm0, st0 = before
    op0 = prm0["opacities"][0].reshape(-1)
    keep = torch.sort(torch.topk(op0, budget).indices).values             # remove() keeps the original order
    for k, p in params.items():
        assert p.shape[0] == budget
        st = opts[k].state[p]                                              # the optimizer now tracks the new tensor
        assert opts[k].param_groups[0]["params"][0] is p
        assert torch.equal(p.detach(), prm0[k][0][keep])
        assert torch.equal(st["exp_avg"], prm0[k][1][keep]) and torch.equal(st["exp_avg_sq"], prm0[k][2][keep])
    for k, v in st0.items():
        assert torch.equal(state[k], v[keep])
    assert state["radii"] is None and state["scene_scale"] == 1.0
    # every kept Gaussian is at least as opaque as every removed one
    gone = torch.ones(len(op0), dtype=torch.bool)
    gone[keep] = False
    assert op0[keep].min() > op0[gone].max()


def test_budget_mask():
    s = torch.tensor([0.5, 0.1, 0.9, 0.3, 0.7])
    assert budget_mask(s, 3).tolist() == [False, True, False, True, False]
    assert not budget_mask(s, 0).any() and not budget_mask(s, 5).any() and not budget_mask(s, 9).any()


def test_prune_keeps_highest_opacity_and_aligns_adam_and_state():
    params, opts, state = scene()
    before = snapshot(params, opts, state)
    removed, n = prune_to_budget(params, opts, state, 30)
    assert (removed, n) == (20, N)
    check_pruned(params, opts, state, before, 30)
    # Adam still steps on the pruned tensors (no shape mismatch)
    sum(p.sum() for p in params.values()).backward()
    for o in opts.values():
        o.step()


@pytest.mark.parametrize("budget", [0, -1, N, N + 10])
def test_budget_off_or_not_reached_changes_nothing(budget):
    params, opts, state = scene()
    ids = {k: id(p) for k, p in params.items()}
    (prm0, st0) = snapshot(params, opts, state)
    assert prune_to_budget(params, opts, state, budget) == (0, N)
    for k, p in params.items():
        assert id(p) == ids[k] and torch.equal(p.detach(), prm0[k][0])
        assert torch.equal(opts[k].state[p]["exp_avg"], prm0[k][1])
    for k, v in st0.items():
        assert state[k] is not v and torch.equal(state[k], v)


class _Opts:                                                               # nerfstudio's Optimizers, as step_cb sees it
    def __init__(self, d):
        self.optimizers = d


def _model(budget, stop=100, mcmc=0):
    pytest.importorskip("nerfstudio")
    from geo_splatfacto import GeoSplatfactoModel, GeoSplatfactoModelConfig
    m = GeoSplatfactoModel.__new__(GeoSplatfactoModel)                   # no populate_modules (no data / GPU)
    torch.nn.Module.__init__(m)
    m.config = GeoSplatfactoModelConfig(gauss_budget=budget, stop_split_at=stop, mcmc_cap=mcmc)
    m._budget_done = False
    params, opts, state = scene()
    m.gauss_params, m.strategy_state = params, state
    return m, _Opts(opts)


def test_model_prunes_once_at_stop_split_at():
    m, opts = _model(30)
    m.step_cb(opts, 99)
    assert m.num_points == N                                               # densification still running
    before = snapshot(m.gauss_params, opts.optimizers, m.strategy_state)
    m.step_cb(opts, 100)
    assert m.num_points == 30
    check_pruned(m.gauss_params, opts.optimizers, m.strategy_state, before, 30)
    m.step_cb(opts, 101)
    assert m.num_points == 30 and m._budget_done


def test_model_prunes_right_after_resume_past_stop():
    m, opts = _model(30, stop=100)
    m.step_cb(opts, 7501)                                                  # first step after a step-7500 checkpoint
    assert m.num_points == 30


@pytest.mark.parametrize("budget,mcmc", [(0, 0), (30, 500)])
def test_model_budget_off_or_mcmc_untouched(budget, mcmc):
    m, opts = _model(budget, mcmc=mcmc)
    ids = {k: id(p) for k, p in m.gauss_params.items()}
    for step in (0, 99, 100, 101, 7501):
        m.step_cb(opts, step)
        assert m.step == step and m.optimizers is opts.optimizers
    assert m.num_points == N and {k: id(p) for k, p in m.gauss_params.items()} == ids


def resumed(n_init=20, seed=0):
    """nerfstudio's resume order: optimizers built on the initial (seed-cloud) parameters, then
    SplatfactoModel.load_state_dict swaps in new Parameters of the checkpoint's size, then Optimizer.load_state_dict
    attaches the saved moments to the OLD tensors"""
    params, opts, state = scene(seed=seed)                                # the checkpointed model, N Gaussians
    saved_p = {k: p.detach().clone() for k, p in params.items()}
    saved_o = {k: o.state_dict() for k, o in opts.items()}
    init = torch.nn.ParameterDict({k: torch.nn.Parameter(torch.zeros((n_init,) + s)) for k, s in SHAPES.items()})
    new_opts = {k: torch.optim.Adam([p], lr=1e-3) for k, p in init.items()}
    for k in init:
        init[k] = torch.nn.Parameter(saved_p[k].clone())
    for k, o in new_opts.items():
        o.load_state_dict(saved_o[k])
    assert new_opts["means"].param_groups[0]["params"][0] is not init["means"]
    return init, new_opts, dict(grad2d=None, count=None, radii=None, scene_scale=1.0), (params, opts)


def test_rebind_after_resume_moves_moments_to_live_params():
    from gauss_budget import rebind_optimizers
    params, opts, _, (ref_p, ref_o) = resumed()
    assert sorted(rebind_optimizers(params, opts)) == sorted(SHAPES)
    for k, p in params.items():
        assert opts[k].param_groups[0]["params"][0] is p and len(opts[k].state) == 1
        assert torch.equal(opts[k].state[p]["exp_avg"], ref_o[k].state[ref_p[k]]["exp_avg"])
    assert rebind_optimizers(params, opts) == []                           # idempotent; fresh runs: nothing to do


def test_model_resume_past_stop_rebinds_then_prunes():
    m, opts = _model(30, stop=100)
    params, o, state, (ref_p, ref_o) = resumed()
    m.gauss_params, m.strategy_state, opts.optimizers = params, state, o
    before = snapshot(ref_p, ref_o, {})
    m.step_cb(opts, 7501)
    assert m.num_points == 30
    check_pruned(m.gauss_params, opts.optimizers, {"radii": None, "scene_scale": 1.0}, before, 30)
