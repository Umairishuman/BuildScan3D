"""plane_consistency.py on a synthetic room: a bulging prior of a plain wall is put on the wall's plane; a wardrobe 10 cm in front of it, a
doorway through it and a recording without support stay untouched."""
import json
import os
import sys

import numpy as np
import pytest

pytest.importorskip("cv2")
pytest.importorskip("scipy")
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src", "arcore3dgs"))
import cv2  # noqa: E402
import plane_consistency as pc  # noqa: E402

H, W = 160, 240
META = dict(W=W * 4, H=H * 4, fx=W * 4 * 0.7, fy=W * 4 * 0.7, cx=W * 2.0, cy=H * 2.0)
DOOR, WARD = (-1.9, -1.2, 0.5), (0.5, 1.5, 0.4)                    # x0, x1, top


def cast(C, dw):
    """(ray length, surface id) 0 wall z = 0, 1 floor y = -1.4, 2 wardrobe z = 0.1, 3 the next room's wall z = -2, 4 side walls / ceiling"""
    best, who = np.full(dw.shape[:-1], np.inf), np.full(dw.shape[:-1], -1)
    for k, (ax, val, inside) in enumerate([(2, 0.0, lambda P: ~((P[..., 0] > DOOR[0]) & (P[..., 0] < DOOR[1]) & (P[..., 1] < DOOR[2]))), (1, -1.4, lambda P: P[..., 2] > -2),
                                           (2, 0.1, lambda P: (P[..., 0] > WARD[0]) & (P[..., 0] < WARD[1]) & (P[..., 1] < WARD[2])), (2, -2.0, None), (0, -2.5, None), (0, 2.5, None), (1, 1.4, None)]):
        with np.errstate(divide="ignore", invalid="ignore"):
            t = (val - C[ax]) / dw[..., ax]
        P = C + dw * np.nan_to_num(t, posinf=0, neginf=0)[..., None]; ok = np.isfinite(t) & (t > 0.05) & (t < best)
        if inside is not None:
            ok &= inside(P)
        best[ok], who[ok] = t[ok], min(k, 4)
    return best, who


def bulge(P, seed):
    """a smooth error of 4 - 12 cm towards the room in the plain middle of the wall, different in every frame"""
    return 0.08 * np.random.default_rng(seed).uniform(0.5, 1.5) * np.exp(-0.5 * ((P[..., 0] - 0.4) / 1.2) ** 2 - 0.5 * ((P[..., 1] - 0.4) / 1.2) ** 2)


@pytest.fixture(scope="module")
def room():
    rng = np.random.default_rng(0); frames, M = [], []
    for k in range(24):
        yaw = np.radians(rng.uniform(-14, 14)); pitch = np.radians(rng.uniform(-14, 2)); cy, sy, cp, sp = np.cos(yaw), np.sin(yaw), np.cos(pitch), np.sin(pitch)
        R = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]]) @ np.diag([1.0, -1, -1]); m = np.eye(4)
        m[:3, :3] = R; m[:3, 3] = [rng.uniform(-1.4, 1.4), rng.uniform(-0.2, 0.2), rng.uniform(2.4, 3.4)]; M.append(m); frames.append(dict(name=f"f{k:03d}", c2w=(m @ pc.G).tolist(), pts=float(k)))
    n = 220
    X = np.concatenate([np.c_[rng.uniform(-0.75, -0.45, n), rng.uniform(-0.6, 1.0, n), np.zeros(n)], np.c_[rng.uniform(1.85, 2.15, n), rng.uniform(-0.6, 1.0, n), np.zeros(n)],
                        np.c_[rng.uniform(-2, 2, n), np.full(n, -1.4), rng.uniform(0.2, 1.6, n)], np.c_[rng.uniform(WARD[0], WARD[1], n), rng.uniform(-0.6, WARD[2], n), np.full(n, 0.1)],
                        np.c_[rng.uniform(-3, 0, n), rng.uniform(-0.8, 0.8, n), np.full(n, -2.0)]])
    X += rng.normal(0, 0.002, X.shape)
    cam, pt, uv = [], [], []
    for i, m in enumerate(M):
        q = (X - m[:3, 3]) @ m[:3, :3]; u, v = q[:, 0] / q[:, 2] * META["fx"] + META["cx"], q[:, 1] / q[:, 2] * META["fy"] + META["cy"]
        d = X - m[:3, 3]; t, _ = cast(m[:3, 3], d); k = (q[:, 2] > 0.2) & (u > 0) & (u < META["W"]) & (v > 0) & (v < META["H"]) & (t > 0.99)
        cam += [i] * k.sum(); pt += np.where(k)[0].tolist(); uv += np.c_[u, v][k].tolist()
    ray, _ = pc.grid(dict(META), (H, W)); data, truth = {}, {}
    for i, m in enumerate(M):
        t, w = cast(m[:3, 3], ray @ m[:3, :3].T); P = m[:3, 3] + (ray @ m[:3, :3].T) * t[..., None]; D = t.copy(); on = w == 0
        cosv = -(ray @ m[:3, :3].T)[..., 2]; D[on] -= bulge(P[on], i) / cosv[on]
        N = pc.smooth_normal(D.astype(np.float32), ray); L = np.zeros((H, W), np.uint8)
        for k in range(5):
            L[cv2.erode((w == k).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0] = k + 1
        L[w == 4] = 0
        data[f"f{i:03d}"] = (D.astype(np.float16), np.clip(N * 127, -127, 127).astype(np.int8), np.ones((H, W), bool), L); truth[f"f{i:03d}"] = (t, w, P)
    return dict(meta=dict(META, frames=frames), X=X, cam=np.array(cam, np.int32), pt=np.array(pt, np.int32), uv=np.array(uv, np.float32), data=data, truth=truth)


def write(room, path, keep=None):
    os.makedirs(path / "planes", exist_ok=True); os.makedirs(path / "mono_prior", exist_ok=True); json.dump(room["meta"], open(path / "frames.json", "w"))
    k = np.ones(len(room["pt"]), bool) if keep is None else keep[room["pt"]]
    np.savez(path / "sparse.npz", X=room["X"], cam=room["cam"][k], pt=room["pt"][k], uv=room["uv"][k])
    for n, (D, N, V, L) in room["data"].items():
        np.savez_compressed(path / "mono_prior" / f"{n}.npz", depth=D, normal=N, valid=V); cv2.imwrite(str(path / "planes" / f"{n}.png"), L)
    return str(path)


@pytest.fixture(scope="module")
def result(room, tmp_path_factory):
    work = write(room, tmp_path_factory.mktemp("work")); assert pc.main(["--work", work, "--min_piece", "200", "--min_area", "0.6", "--who", work + "/who"]) == 0
    return work, json.load(open(work + "/mono_prior_planes/plane_consistency.json"))


def gather(room, work, sel):
    """errors (old, new, changed) over the pixels sel(surface id, world point)"""
    a, b, c = [], [], []
    for n, (t, w, P) in room["truth"].items():
        z = np.load(f"{work}/mono_prior_planes/{n}.npz"); m = sel(w, P); a.append((room["data"][n][0] - t)[m]); b.append((z["depth"] - t)[m]); c.append((cv2.imread(f"{work}/who/{n}.png", 0) > 0)[m])
    return np.abs(np.concatenate(a)), np.abs(np.concatenate(b)), np.concatenate(c)


def test_planes_found(result):
    k = result[1]["planes"]; wall = [p for p in k if p["kind"] == "wall" and abs(p["o"][2]) < 0.01 and p["n"][2] > 0.99]
    assert len(wall) == 1 and np.degrees(np.arccos(wall[0]["n"][2])) < 0.3
    fl = [p for p in k if p["kind"] == "floor"]; assert len(fl) == 1 and abs(fl[0]["o"][1] + 1.4) < 0.005


def test_bulging_wall_is_flattened(room, result):
    e0, e1, c = gather(room, result[0], lambda w, P: (w == 0) & (P[..., 0] > 0.1) & (P[..., 0] < 0.4) & (P[..., 1] > -0.5) & (P[..., 1] < 0.9))
    assert c.mean() > 0.35 and np.median(e0[c]) > 0.04 and np.percentile(e1[c], 95) < 0.012


def test_wardrobe_10cm_in_front_stays(room, result):
    e0, e1, c = gather(room, result[0], lambda w, P: w == 2)
    own = [p for p in result[1]["planes"] if p["kind"] == "wall" and abs(p["o"][2] - 0.1) < 0.02]
    assert np.percentile(e1, 98) < 0.02                              # on its own plane or untouched, never on the wall's
    assert len(own) <= 1


def test_doorway_not_filled(room, result):
    e0, e1, c = gather(room, result[0], lambda w, P: (w == 3) & (P[..., 2] < -1.9))
    assert len(e1) > 1000 and np.percentile(e1, 99.5) < 0.05


def test_untouched_pixels_identical_and_format(room, result):
    for n, (D, N, V, L) in room["data"].items():
        z = np.load(f"{result[0]}/mono_prior_planes/{n}.npz"); c = cv2.imread(f"{result[0]}/who/{n}.png", 0) > 0
        assert z["depth"].dtype == D.dtype and z["normal"].dtype == N.dtype and z["valid"].dtype == bool
        assert (z["depth"][~c] == D[~c]).all() and (z["normal"][~c] == N[~c]).all() and (z["valid"][~c] == V[~c]).all()
        assert (np.load(f"{result[0]}/mono_prior/{n}.npz")["depth"] == D).all()


def test_normals_of_changed_pixels(room, result):
    for n in list(room["data"])[:4]:
        z = np.load(f"{result[0]}/mono_prior_planes/{n}.npz"); c = cv2.imread(f"{result[0]}/who/{n}.png", 0) > 0; w = room["truth"][n][1]; m = c & (w == 0)
        R = np.array(next(f for f in room["meta"]["frames"] if f["name"] == n)["c2w"])[:3, :3] @ np.diag([1.0, -1, -1])
        if m.sum():
            assert ((z["normal"][m] / 127.0) @ (R.T @ [0, 0, 1.0])).min() > 0.99


def test_no_support_changes_nothing(room, tmp_path):
    keep = np.zeros(len(room["X"]), bool); keep[::25] = True; work = write(room, tmp_path / "w", keep); assert pc.main(["--work", work]) == 0
    r = json.load(open(work + "/mono_prior_planes/plane_consistency.json")); assert r["planes"] == [] and r["changed_mean"] == 0


def test_plane_smaller_than_a_door_leaf_is_left_alone(room, tmp_path):
    work = write(room, tmp_path / "w"); assert pc.main(["--work", work, "--min_piece", "200", "--min_area", "50", "--who", work + "/who"]) == 0
    r = json.load(open(work + "/mono_prior_planes/plane_consistency.json")); fl = [k for k, p in enumerate(r["planes"]) if p["kind"] == "floor"]
    for n in room["data"]:
        assert set(np.unique(cv2.imread(f"{work}/who/{n}.png", 0)).tolist()) <= {0} | {k + 1 for k in fl}


def test_invalid_frame_stays_invalid(room, tmp_path):
    r = dict(room, data=dict(room["data"])); D, N, V, L = r["data"]["f003"]; r["data"]["f003"] = (D, N, np.zeros_like(V), L); work = write(r, tmp_path / "w"); pc.main(["--work", work])
    assert not np.load(work + "/mono_prior_planes/f003.npz")["valid"].any()


def test_out_must_differ(room, tmp_path):
    work = write(room, tmp_path / "w")
    with pytest.raises(SystemExit):
        pc.main(["--work", work, "--out", "mono_prior"])


def test_trend_keeps_a_step_out_of_the_smooth_part():
    u, v = np.meshgrid(np.linspace(0, 3, 80), np.linspace(0, 2, 50)); s = (u > 2.2) & (v < 1.0); p = 0.06 * (u / 3) ** 2 + 0.1 * s
    r = p - pc.trend(u.ravel(), v.ravel(), p.ravel())(u, v); assert np.abs(r[~s]).max() < 0.02 and r[s].min() > 0.08


def test_plane_hit_and_sigma():
    pl = pc.Plane([0, 0, 1], [0, 0, 0], "wall"); pl.cov = np.diag([1e-6, 1e-4, 1e-4])
    assert np.isclose(pl.hit(np.array([0, 0, 2.0]), np.array([[0, 0, -1.0]])), 2)[0] and np.isinf(pl.hit(np.array([0, 0, 2.0]), np.array([[0, 0, 1.0]]))[0])
    assert np.isinf(pl.hit(np.array([0, 0, -2.0]), np.array([[0, 0, 1.0]]))[0])                                  # from behind
    assert pl.sigma(np.array(0.0), np.array(0.0)) < 0.002 < pl.sigma(np.array(2.0), np.array(0.0))


@pytest.mark.parametrize("kind,n0", [("wall", [0.3, 0.02, 0.95]), ("floor", [0.02, 1, -0.02]), ("ceiling", [0.01, -1, 0.02])])
def test_fit_pulls_the_direction_to_gravity(kind, n0):
    rng = np.random.default_rng(1); m = np.array([0.3, 0, 0.95]) if kind == "wall" else np.array([0, np.sign(n0[1]), 0.0]); m = m / np.linalg.norm(m); pl = pc.Plane(m, [0, 0, 0], kind)
    P = rng.uniform(-1, 1, (800, 2)) @ np.array([pl.a, pl.b]) + rng.normal(0, 0.004, (800, 1)) * m; q = pc.fit(P, n0, kind)
    assert np.degrees(np.arccos(np.clip(q.n @ m, -1, 1))) < 0.3 and q.mad < 0.006


def test_one_spot_takes_the_other_walls_direction():
    rng = np.random.default_rng(2); n = 400; e = lambda: rng.normal(0, 0.002, n)      # noqa: E731
    A = np.c_[rng.uniform(-2, 2, n), rng.uniform(-1, 1, n), e()]; B = np.c_[2.5 + e(), rng.uniform(-0.3, 0.3, n), rng.uniform(1, 1.6, n)]
    P, why = pc.find_planes(np.r_[A, B], np.r_[np.tile([0, 0, 1.0], (n, 1)), np.tile([-1.0, 0, 0.05], (n, 1))], np.c_[rng.uniform(-1, 1, (20, 1)), np.zeros((20, 1)), rng.uniform(1, 3, (20, 1))])
    w = [p for p in P if p.n[0] < -0.9]; assert len(w) == 1 and np.degrees(np.arccos(np.clip(-w[0].n[0], -1, 1))) < 0.6 and w[0].sigma(0.0, 0.0) < 0.006
