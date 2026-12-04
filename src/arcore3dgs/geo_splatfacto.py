"""Geometry-regularised splatfacto (v8geo): SfM-anchored monocular depth + normal priors.

Why: far walls and corners are not flat when viewed off the camera path. Plain walls give the photometric
loss nothing to lock onto, so splats spread in depth (fuzzy walls, bent corners). DN-Splatter / PlanarGS /
Textureless-Splatter show that monocular depth + normal priors fix exactly this in indoor scenes; anchoring
the monocular depth to metric SfM points (mono_prior.py) removes its scale error.

Losses added to splatfacto (after `geo_start` steps, at the prior's 1/4 resolution):
  depth : |D_render - D_prior| / D_prior on valid, opaque pixels                 (weight depth_lambda)
  normal: (1 - n_render . n_prior) * (1 - |grad I|)^2 on valid, opaque pixels      (weight normal_lambda)
          n_render = normals of the rendered depth (finite differences, PGSR single-view style); the
          edge-aware weight keeps real corners / object edges sharp.
  planar: per-frame planar regions (plane_seg.py: walls, floor, ceiling, doors) -> the rendered 3D points of
          each region are pulled onto their own best-fit plane (PlanarGS-style flattening; only the region
          masks come from the prior, the plane itself is fitted to the render, so mono scale/tilt errors
          cannot bend the wall)                                                     (weight planar_lambda)
PGSR-lite (--pgsr; PGSR, Chen et al. TVCG 2024, without its multi-view terms): Gaussians are flattened into discs
(min-scale loss, flat_lambda); from pgsr_start a second, cheap pass at the prior's 1/4 resolution renders each
disc's normal and camera-to-plane distance, giving PGSR's unbiased depth (ray / plane intersection -- ON the
surface, unlike alpha-blended depth). The depth / normal / planar losses then use the unbiased depth and the
rendered normals, plus PGSR's single-view consistency: normals of the unbiased depth must match the rendered
normals (edge-aware, sv_lambda). splatfacto's scale regularisation (max/min < 10) would forbid discs, so it is
replaced by a max/middle-scale limit. Meshes: mesh.py --depth unbiased.
Motion blur (blur_motion.py, "Gaussian Splatting on the Move"-style): a training frame is rendered at 2-5 poses
spread over the exposure along the camera's ARCore velocity and the renders are averaged, so the sharp model
explains the blurred photo instead of being blurred itself (blur_exposure > 0).
Everything else is the v6 recipe. Run (nerfstudio-env python, from the repo root):

  nerfstudio-env\\Scripts\\python.exe src/arcore3dgs/geo_splatfacto.py --data <work_sfm>/transforms_offpath.json
      --name v8geo --iters 30000 [--depth_lambda 0.05 --normal_lambda 0.05]
Export afterwards with PYTHONPATH=src/arcore3dgs (the config references this module).
--stream_images (2026-12-04, opt-in): low RAM, same batches. The image files' bytes stay in RAM and each image is
decoded when a step uses it (stream_datamanager.py, a thread decodes the next ones ahead); the packed prior is read
one frame at a time (lazy_prior.py). Without it every training image is cached decoded (~5.8 MB each).
--gauss_budget N (2026-12-04, opt-in, 0 = off): once densification has stopped (first step >= --stop_split_at, i.e. the
DashGaussian switch to full resolution; also right after --resume past it) the lowest-opacity Gaussians are pruned
down to N, once (gauss_budget.py; R-228b: 2.1 M Gaussians at full resolution overflow the 8 GB RTX 3070).
With it, a --resume also re-attaches the optimizers to the loaded Gaussians (nerfstudio leaves them on the initial
tensors, so without it a resumed run does not optimise the Gaussians: gauss_budget.rebind_optimizers).
From run_v8.py: --train_args "--gauss_budget 1800000".
"""
import os, sys, json, copy, argparse
from dataclasses import dataclass, field, fields
from pathlib import Path
from typing import Type

import numpy as np
import torch
import torch.nn.functional as F
import nerfstudio.models.splatfacto as _splatfacto
from nerfstudio.models.splatfacto import SplatfactoModel, SplatfactoModelConfig


class _TotalVariation(torch.autograd.Function):
    """Same value and gradient as nerfstudio's lib_bilagrid.total_variation_loss. splatfacto applies it to ALL
    per-image bilateral grids every step ([N_img, 12, 8, 16, 16], ~107 MB for 1100 frames); the original
    (index_select, pow, autograd's zeroed full-size index_add_ per term) cost ~30 ms of every training step.
    Here: the differences are recomputed in backward (no 3 x 107 MB saved tensors) and the gradient is written
    in place: d/dx sum((x[k+1] - x[k])^2) / c = 2 d / c added at k+1, subtracted at k."""

    @staticmethod
    def forward(ctx, x):
        ctx.save_for_backward(x)
        tv = x.new_zeros(())
        for i in range(2, x.dim()):
            d = x.narrow(i, 1, x.shape[i] - 1) - x.narrow(i, 0, x.shape[i] - 1)
            tv += d.square_().sum() / max(d[0].numel(), 1)
        return tv / x.shape[0]

    @staticmethod
    def backward(ctx, g):
        (x,) = ctx.saved_tensors
        gx = torch.zeros_like(x)
        for i in range(2, x.dim()):
            n = x.shape[i]
            d = x.narrow(i, 1, n - 1) - x.narrow(i, 0, n - 1)
            d.mul_(2 * g / (max(d[0].numel(), 1) * x.shape[0]))
            gx.narrow(i, 1, n - 1).add_(d)
            gx.narrow(i, 0, n - 1).sub_(d)
        return gx


def _total_variation_fast(x):
    return _TotalVariation.apply(x)


_splatfacto.total_variation_loss = _total_variation_fast


@dataclass
class GeoSplatfactoModelConfig(SplatfactoModelConfig):
    _target: Type = field(default_factory=lambda: GeoSplatfactoModel)
    prior_file: str = ""
    depth_lambda: float = 0.05
    normal_lambda: float = 0.05
    geo_start: int = 1000
    output_depth_during_training: bool = True
    # DashGaussian-style resolution schedule "step:factor,step:factor,..." (empty = splatfacto default)
    dash_schedule: str = ""
    planar_lambda: float = 0.0
    blur_exposure: float = 0.0       # s; 0 = no motion-blur model
    blur_start: int = 0
    blur_px_per_sub: float = 3.0     # one extra sub-render per this many px of blur (at the current resolution)
    blur_max_sub: int = 5
    blur_grid_per_sub: bool = False  # True = old behaviour: bilateral grid on every sub-render (~2.8x its cost)
    # learnable blur motion (2026-11-25, BAD-Gaussians / MBA-SLAM idea): per training frame a log-scale on the gyro
    # motion and small additive rotation / translation velocity corrections, starting at 0 (= the gyro motion)
    blur_learn: bool = False
    blur_learn_reg: float = 0.01
    pgsr: bool = False
    flat_lambda: float = 100.0       # PGSR's minimum-scale loss weight
    sv_lambda: float = 0.05          # single-view depth-normal consistency
    pgsr_start: int = 3000
    mcmc_cap: int = 0                # > 0: gsplat MCMCStrategy (3DGS as MCMC, Kheradmand et al. 2024) with this many Gaussians max
    mcmc_reg: float = 0.01           # its opacity and scale regularisers (paper default)
    revised_opacity: bool = False    # gsplat DefaultStrategy: opacity correction on clone / split (Bulo et al. 2024)
    # FEATURELESS_TRACKING_PLAN 10.e: Gaussians reaching into the camera path (where the phone was carried, so free
    # space) are removed every path_prune_every steps; R-087 had views blocked by Gaussians 1 - 4 cm from the lens
    path_prune_points: str = ""      # .npy of path points (prune_near_path.path_points); "" = off
    path_prune_radius: float = 0.1
    path_prune_sigmas: float = 2.0
    path_prune_every: int = 500
    # room-plane anchoring (plane_anchor.py, 2026-11-24): one shared plane per wall / floor / ceiling found from the
    # splats every plane_fit_every steps, splats near it moved plane_alpha of the way onto it every plane_proj_every
    plane_anchor: bool = False
    plane_start: int = 5000
    plane_fit_every: int = 500
    plane_proj_every: int = 100
    plane_alpha: float = 0.5
    plane_cam_y: float = float("nan")     # median camera height (one floor / one ceiling rule); nan = off
    plane_merge: float = 0.9
    plane_level_merge: float = 0.8
    # --stream_images (2026-12-04): the packed prior is read one frame at a time when a step needs it (lazy_prior.py)
    prior_lazy: bool = False
    # --gauss_budget (2026-12-04): > 0 = at most this many Gaussians once densification stops (gauss_budget.py)
    gauss_budget: int = 0


class GeoSplatfactoModel(SplatfactoModel):
    config: GeoSplatfactoModelConfig

    def populate_modules(self):
        super().populate_modules()
        self._geo_idx = None
        self._budget_done = False
        # Pose refinement (--pose_opt, FEATURELESS_TRACKING_PLAN 10.d): the blur sub-renders and the PGSR geometry pass
        # build their own cameras, so the correction is applied once in get_outputs and splatfacto's own call is
        # turned into a no-op while that camera is in use (otherwise it would be skipped or applied twice).
        self._camopt_apply = self.camera_optimizer.apply_to_camera
        self._camopt_done = False

        def _apply(camera, _orig=self._camopt_apply):
            return camera.camera_to_worlds if self._camopt_done else _orig(camera)
        self.camera_optimizer.apply_to_camera = _apply
        self.has_prior = bool(self.config.prior_file) and os.path.exists(self.config.prior_file)
        if self.has_prior and self.config.prior_lazy:
            # same tensors per frame ([i], .shape), read from the file at the step that needs them (lazy_prior.py)
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            from lazy_prior import TorchFrames, ram_report
            f = self.config.prior_file
            z = np.load(f)
            self.prior_depth = TorchFrames(f, "depth")
            self.prior_normal = TorchFrames(f, "normal")
            self.prior_valid = TorchFrames(f, "valid")
            self.prior_K = [float(v) for v in z["K"]]
            self.prior_planes = TorchFrames(f, "planes") if "planes" in z.files else None
            self.blur_motion = torch.from_numpy(z["motion"]).float() if "motion" in z.files else None
            print(f"prior: {len(self.prior_depth)} frames read per step from {f} (not held in RAM); {ram_report()}",
                  flush=True)
        elif self.has_prior:
            z = np.load(self.config.prior_file)
            self.prior_depth = torch.from_numpy(z["depth"])          # [N, h, w] float16 (CPU)
            self.prior_normal = torch.from_numpy(z["normal"])        # [N, h, w, 3] int8 x127
            self.prior_valid = torch.from_numpy(z["valid"])          # [N, h, w] bool
            self.prior_K = [float(v) for v in z["K"]]                # fx, fy, cx, cy at prior resolution
            self.prior_planes = torch.from_numpy(z["planes"]) if "planes" in z.files else None   # [N, h, w] uint8
            self.blur_motion = torch.from_numpy(z["motion"]).float() if "motion" in z.files else None  # [N, 6]
        self._blur_n = 1
        self._blur_delta = None
        if self.config.blur_learn and self.has_prior and self.blur_motion is not None:
            self._blur_delta = torch.nn.Parameter(torch.zeros(len(self.blur_motion), 7))
        self._path_pts = None
        if self.config.path_prune_points and os.path.exists(self.config.path_prune_points):
            self._path_pts = torch.from_numpy(np.load(self.config.path_prune_points)).float()
            self._path_pruned = 0
        self._planes = None
        if self.config.plane_anchor:
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            from plane_anchor import PlaneAnchor
            cy = self.config.plane_cam_y
            self._planes = PlaneAnchor(cam_y=None if cy != cy else cy, alpha=self.config.plane_alpha,
                                       merge=self.config.plane_merge, level_merge=self.config.plane_level_merge)
        if self.config.revised_opacity and self.config.mcmc_cap <= 0:
            self.strategy.revised_opacity = True
        if self.config.mcmc_cap > 0:
            from gsplat.strategy import MCMCStrategy
            self.strategy = MCMCStrategy(cap_max=self.config.mcmc_cap, refine_start_iter=self.config.warmup_length,
                                         refine_stop_iter=self.config.stop_split_at, refine_every=self.config.refine_every,
                                         min_opacity=0.005, verbose=True)
            self.strategy.absgrad = False                            # splatfacto reads this when rasterising
            self.strategy_state = self.strategy.initialize_state()

    @staticmethod
    def _so3_exp(w):
        th = w.norm()
        if th < 1e-8:
            return torch.eye(3, device=w.device)
        k = w / th
        Kx = torch.zeros(3, 3, device=w.device)
        Kx[0, 1], Kx[0, 2], Kx[1, 0], Kx[1, 2], Kx[2, 0], Kx[2, 1] = -k[2], k[1], k[2], -k[0], -k[1], k[0]
        return torch.eye(3, device=w.device) + torch.sin(th) * Kx + (1 - torch.cos(th)) * Kx @ Kx

    def _get_downscale_factor(self):
        if self.training and self.config.dash_schedule:
            f = 1
            for item in self.config.dash_schedule.split(","):
                st, fac = item.split(":")
                if self.step >= int(st):
                    f = int(fac)
            return f
        return super()._get_downscale_factor()

    def get_outputs(self, camera):
        if (self.training and self.config.camera_optimizer.mode != "off" and camera.metadata is not None
                and "cam_idx" in camera.metadata):
            from nerfstudio.cameras.cameras import Cameras
            c2w = self._camopt_apply(camera)                           # corrected pose, differentiable
            camera = Cameras(camera_to_worlds=c2w, fx=camera.fx, fy=camera.fy, cx=camera.cx, cy=camera.cy,
                             width=camera.width, height=camera.height, camera_type=camera.camera_type,
                             metadata=camera.metadata)
            self._camopt_done = True
        try:
            out = self._get_outputs(camera)
            if self.training and self.config.pgsr and self.has_prior and self.step >= self.config.pgsr_start:
                out["geo"] = self._render_geometry(camera)
        finally:
            self._camopt_done = False
        return out

    @staticmethod
    def _quat_to_rot(q):                                     # wxyz
        w, x, y, z = q.unbind(1)
        return torch.stack([1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y),
                            2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x),
                            2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)], 1).reshape(-1, 3, 3)

    def _render_geometry(self, camera):
        """PGSR pass at the prior resolution: rendered disc normals (camera frame, OpenCV axes, facing the
        camera), alpha and unbiased depth = (alpha-blended plane offset) / (alpha-blended normal . ray)"""
        from gsplat import rasterization
        from nerfstudio.models.splatfacto import get_viewmat
        h, w = self.prior_depth.shape[1:]
        fx, fy, cx, cy = self.prior_K
        viewmat = get_viewmat(camera.camera_to_worlds.to(self.device))
        Kp = torch.tensor([[fx, 0, cx], [0, fy, cy], [0, 0, 1]], dtype=torch.float32, device=viewmat.device)[None]
        quats = self.quats / self.quats.norm(dim=-1, keepdim=True); scales = torch.exp(self.scales)
        R = self._quat_to_rot(quats)
        n_w = torch.gather(R, 2, scales.argmin(1)[:, None, None].expand(-1, 3, 1)).squeeze(2)
        Rv, tv = viewmat[0, :3, :3], viewmat[0, :3, 3]
        mc = self.means @ Rv.T + tv; nc = n_w @ Rv.T
        nc = torch.where((nc * mc).sum(1, keepdim=True) > 0, -nc, nc)
        geo = torch.cat([nc, (nc * mc).sum(1, keepdim=True)], 1)
        r, a, _ = rasterization(self.means, quats, scales, torch.sigmoid(self.opacities).squeeze(-1), geo, viewmat, Kp, w, h,
                                rasterize_mode=self.config.rasterize_mode)
        n_ = r[0, ..., :3]; d_ = r[0, ..., 3]; A = a[0, ..., 0]
        v, u = torch.meshgrid(torch.arange(h, device=A.device) + 0.5, torch.arange(w, device=A.device) + 0.5, indexing="ij")
        ray = torch.stack([(u - cx) / fx, (v - cy) / fy, torch.ones_like(u)], -1)
        D = d_ / (n_ * ray).sum(-1).clamp(max=-1e-4)
        return dict(normal=F.normalize(n_, dim=-1), depth=D, alpha=A)

    def _get_outputs(self, camera):
        if self.training and camera.metadata is not None and "cam_idx" in camera.metadata:
            self._geo_idx = int(camera.metadata["cam_idx"])
        self._blur_n = 1
        cfg = self.config
        if (self.training and cfg.blur_exposure > 0 and self.has_prior and self.blur_motion is not None
                and self._geo_idx is not None and self.step >= cfg.blur_start):
            m = self.blur_motion[self._geo_idx].to(camera.camera_to_worlds.device)
            w, v = m[:3], m[3:]
            if self._blur_delta is not None:                         # learnable correction of the gyro motion
                p = self._blur_delta[self._geo_idx]
                w = w * torch.exp(p[0]) + p[1:4]; v = v * torch.exp(p[0]) + p[4:7]
            px = float(w[:2].detach().norm()) * cfg.blur_exposure * float(camera.fx) / self._get_downscale_factor()
            n = min(cfg.blur_max_sub, 1 + int(px / cfg.blur_px_per_sub))
            if n >= 2:
                from nerfstudio.cameras.cameras import Cameras
                taus = torch.linspace(-cfg.blur_exposure / 2, cfg.blur_exposure / 2, n).tolist()
                taus.sort(key=lambda t: -abs(t))                     # the most central pose is rendered last:
                c2w = camera.camera_to_worlds[0]                     # its info drives densification
                # The bilateral grid models the camera's colour processing, which acts on the light integrated
                # over the exposure: apply it once to the averaged render, not to every sub-render (a sub-render
                # camera without cam_idx skips it; with --pose_opt the pose is already corrected in get_outputs).
                # Saves ~2/3 of its cost.
                meta = camera.metadata
                if not cfg.blur_grid_per_sub and self.config.use_bilateral_grid:
                    meta = {k: v for k, v in camera.metadata.items() if k != "cam_idx"}
                rgbs = []
                for t in taus:
                    Rd = self._so3_exp(w * t)
                    new = torch.cat([c2w[:, :3] @ Rd, (c2w[:, :3] @ (v * t) + c2w[:, 3])[:, None]], 1)[None]
                    cam = Cameras(camera_to_worlds=new, fx=camera.fx, fy=camera.fy, cx=camera.cx, cy=camera.cy,
                                  width=camera.width, height=camera.height, camera_type=camera.camera_type,
                                  metadata=meta)
                    out = super().get_outputs(cam)
                    rgbs.append(out["rgb"])
                out["rgb"] = torch.stack(rgbs).mean(0)
                if meta is not camera.metadata:
                    out["rgb"] = self._apply_bilateral_grid(out["rgb"], self._geo_idx, *self.last_size)
                self._blur_n = n
                return out
        return super().get_outputs(camera)

    def _apply_bilateral_grid(self, rgb, cam_idx, H, W):
        """splatfacto's version, with the per-pixel 3x4 colour affine written out elementwise: the original
        torch.matmul over H*W tiny matrices ran as a batched GEMM, ~26 ms per full-res call with its backward."""
        gy, gx = torch.meshgrid(torch.linspace(0, 1.0, H, device=self.device), torch.linspace(0, 1.0, W, device=self.device),
                                indexing="ij")
        xy = torch.stack([gx, gy], dim=-1)[None, None]                   # [1, 1, H, W, 2]
        c = rgb.reshape(1, 1, H, W, 3)                                   # [1, H, W, 3] (splatfacto) or [H, W, 3] (blur)
        A = self.bil_grids(xy, c, torch.tensor([cam_idx], device=self.device))   # [1, 1, H, W, 3, 4]
        out = (A[..., :3] * c[..., None, :]).sum(-1) + A[..., 3]
        return out.reshape(rgb.shape)

    def step_cb(self, optimizers, step):
        super().step_cb(optimizers, step)
        if self.config.gauss_budget > 0 and not self._budget_done and self.step >= self.config.stop_split_at:
            self._apply_gauss_budget()

    def _apply_gauss_budget(self):
        """--gauss_budget: once, before the first step at / after stop_split_at (fresh run or --resume past it)"""
        self._budget_done = True
        if self.config.mcmc_cap > 0:
            print(f"gauss budget: ignored with --mcmc_cap (MCMC already caps at {self.config.mcmc_cap})", flush=True)
            return
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from gauss_budget import prune_to_budget, rebind_optimizers
        rebound = rebind_optimizers(self.gauss_params, self.optimizers)   # only after a checkpoint resume
        if rebound:
            print(f"gauss budget: optimizers re-attached to the resumed Gaussians ({', '.join(rebound)})", flush=True)
        removed, before = prune_to_budget(self.gauss_params, self.optimizers, self.strategy_state, self.config.gauss_budget)
        if removed:
            op = torch.sigmoid(self.opacities.detach()).min().item()
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
            print(f"gauss budget at step {self.step}: removed {removed} of {before} Gaussians (lowest opacity), "
                  f"{self.num_points} left (budget {self.config.gauss_budget}, lowest kept opacity {op:.4f})", flush=True)
        else:
            print(f"gauss budget at step {self.step}: {before} Gaussians, within budget {self.config.gauss_budget}",
                  flush=True)

    def step_post_backward(self, step):
        if self.config.mcmc_cap > 0:                                 # relocation / growth + position noise
            self.strategy.step_post_backward(params=self.gauss_params, optimizers=self.optimizers,
                                             state=self.strategy_state, step=self.step, info=self.info,
                                             lr=self.optimizers["means"].param_groups[0]["lr"])
            return
        # with n sub-renders the image-space gradient of the last (central) render is ~1/n of a normal step;
        # rescale it so densification keeps its usual threshold
        if self._blur_n > 1 and self.info is not None:
            m2d = self.info["means2d"]
            if m2d.grad is not None:
                m2d.grad.mul_(self._blur_n)
            if getattr(m2d, "absgrad", None) is not None:
                m2d.absgrad.mul_(self._blur_n)
        super().step_post_backward(step)
        if self._path_pts is not None and self.step > 0 and self.step % self.config.path_prune_every == 0:
            self._prune_near_path()
        cfg = self.config
        if self._planes is not None and self.step >= cfg.plane_start:
            if (self.step - cfg.plane_start) % cfg.plane_fit_every == 0:
                pl = self._planes.fit(self.means, self.quats, self.scales, self.opacities)
                fl = sorted(round(p["offset"], 2) for p in pl if p["axis"] == 1)
                print(f"plane anchor at step {self.step}: {len(pl)} planes (horizontal at {fl}), "
                      f"{sum(len(p['copies']) for p in pl)} copies merged", flush=True)
            if (self.step - cfg.plane_start) % cfg.plane_proj_every == 0:
                n, d = self._planes.project(self.means, self.quats, self.scales)
                if (self.step - cfg.plane_start) % cfg.plane_fit_every == 0:
                    print(f"plane anchor at step {self.step}: {n} of {len(self.means)} splats moved, mean distance "
                          f"before {d:.3f} units", flush=True)

    @torch.no_grad()
    def _prune_near_path(self):
        from gsplat.strategy.ops import remove
        P = self._path_pts.to(self.means.device)
        d = torch.cat([torch.cdist(m, P).min(1).values for m in self.means.split(200000)])
        reach = d - self.config.path_prune_sigmas * torch.exp(self.scales).max(1).values
        mask = reach < self.config.path_prune_radius
        n = int(mask.sum())
        if n:
            remove(params=self.gauss_params, optimizers=self.optimizers, state=self.strategy_state, mask=mask)
            self._path_pruned += n
            print(f"path prune at step {self.step}: removed {n} of {len(mask)} (total {self._path_pruned})", flush=True)

    def _points(self, D):
        fx, fy, cx, cy = self.prior_K
        h, w = D.shape
        v, u = torch.meshgrid(torch.arange(h, device=D.device) + 0.5, torch.arange(w, device=D.device) + 0.5, indexing="ij")
        return torch.stack([(u - cx) / fx * D, (v - cy) / fy * D, D], -1)

    def _normals(self, D):
        P = self._points(D)
        dx = torch.zeros_like(P); dy = torch.zeros_like(P)
        dx[:, 1:-1] = P[:, 2:] - P[:, :-2]
        dy[1:-1] = P[2:] - P[:-2]
        n = F.normalize(torch.cross(dx, dy, dim=-1), dim=-1)
        flip = ((n * P).sum(-1, keepdim=True) > 0).float()           # face the camera
        return n * (1 - 2 * flip)

    def _edge_weight(self, batch, h, w):
        """(1 - |grad I|)^2 at the prior resolution: geometry losses relax at image edges (corners, objects)"""
        gt = self.get_gt_img(batch["image"])[..., :3]
        g = F.interpolate(gt.permute(2, 0, 1)[None].mean(1, keepdim=True), (h, w), mode="area")[0, 0]
        gx = torch.zeros_like(g); gy = torch.zeros_like(g)
        gx[:, 1:-1] = (g[:, 2:] - g[:, :-2]).abs(); gy[1:-1] = (g[2:] - g[:-2]).abs()
        grad = (gx + gy).clamp(max=1.0)
        return (1 - grad / (grad.max() + 1e-6)) ** 2

    def get_param_groups(self):
        gps = super().get_param_groups()
        if self._blur_delta is not None:
            gps["blur_opt"] = [self._blur_delta]
        return gps

    def get_loss_dict(self, outputs, batch, metrics_dict=None):
        loss = super().get_loss_dict(outputs, batch, metrics_dict)
        cfg = self.config
        if self.training and self._blur_delta is not None:
            loss["blur_reg"] = cfg.blur_learn_reg * (self._blur_delta ** 2).sum(1).mean()
        if self.training and cfg.mcmc_cap > 0:
            loss["mcmc_opacity"] = cfg.mcmc_reg * torch.sigmoid(self.opacities).mean()
            loss["mcmc_scale"] = cfg.mcmc_reg * torch.exp(self.scales).mean()
        if self.training and cfg.pgsr:
            sc = torch.exp(self.scales).sort(dim=1).values      # ascending
            loss["flat"] = cfg.flat_lambda * sc[:, 0].mean()
            loss["disc_aniso"] = 0.1 * torch.relu(sc[:, 2] / sc[:, 1].clamp(min=1e-8) - 10).mean()
        if not (self.training and self.has_prior and self._geo_idx is not None and self.step >= cfg.geo_start):
            return loss
        D = outputs.get("depth")
        if D is None:
            return loss
        i = self._geo_idx
        h, w = self.prior_depth.shape[1:]
        geo = outputs.get("geo")
        if geo is not None:                                  # PGSR: unbiased depth + rendered disc normals
            Dr, Ar, Nr = geo["depth"], geo["alpha"], geo["normal"]
        else:
            Dr = F.interpolate(D[..., 0][None, None], (h, w), mode="area")[0, 0]
            Ar = F.interpolate(outputs["accumulation"][..., 0][None, None], (h, w), mode="area")[0, 0]
            Nr = None
        Dp = self.prior_depth[i].to(self.device).float()
        V = self.prior_valid[i].to(self.device) & (Ar > 0.9) & (Dr > 0.05) & (Dr < 20)
        V[:2] = False; V[-2:] = False; V[:, :2] = False; V[:, -2:] = False
        if V.sum() < 100:
            return loss
        if cfg.depth_lambda > 0:
            loss["depth_prior"] = cfg.depth_lambda * ((Dr - Dp).abs() / Dp.clamp(min=0.1))[V].mean()
        wgt = self._edge_weight(batch, h, w) if (cfg.normal_lambda > 0 or geo is not None) else None
        Nd = self._normals(Dr)                               # normals of the (unbiased) depth
        if cfg.normal_lambda > 0:
            Np = self.prior_normal[i].to(self.device).float() / 127.0
            loss["normal_prior"] = cfg.normal_lambda * (wgt * (1 - ((Nr if Nr is not None else Nd) * Np).sum(-1)))[V].mean()
        if geo is not None and cfg.sv_lambda > 0:
            loss["sv_consistency"] = cfg.sv_lambda * (wgt * (1 - (Nr * Nd).sum(-1)))[V].mean()
        if self.config.planar_lambda > 0 and self.prior_planes is not None:
            Lb = self.prior_planes[i].to(self.device)
            P = self._points(Dr)
            terms = []
            for k in range(1, int(Lb.max()) + 1):
                m = (Lb == k) & V
                if m.sum() < 200:
                    continue
                Q = P[m]; c = Q.mean(0)
                _, evec = torch.linalg.eigh(((Q - c).T @ (Q - c)).detach())
                terms.append(((Q - c) @ evec[:, 0]).abs().mean() / Q[:, 2].mean().detach())
            if terms:
                loss["planar_prior"] = self.config.planar_lambda * torch.stack(terms).mean()
        return loss


def dash_schedule(data_json, res_steps, a=4.0, n_img=24):
    """DashGaussian (CVPR'25) frequency-guided resolution schedule.
    X(r) = mean over training views of sum |DFT| of the image downsampled by r. Start at the largest r with
    X(r) >= X(1)/a; factor r is used from step s_r = S * ln(X(r)/X(r_m)) / ln(X(1)/X(r_m)) on, with S =
    res_steps (step by which full resolution is reached)."""
    import cv2
    tj = json.load(open(data_json)); work = os.path.dirname(data_json)
    files = [f["file_path"] for f in tj["frames"]][:: max(1, len(tj["frames"]) // n_img)][:n_img]
    X = {r: 0.0 for r in range(1, 9)}
    for f in files:
        g = cv2.imread(os.path.join(work, f), cv2.IMREAD_GRAYSCALE).astype(np.float32) / 255
        mag = np.abs(np.fft.fft2(g))
        fy = np.abs(np.fft.fftfreq(g.shape[0]))[:, None]; fx = np.abs(np.fft.fftfreq(g.shape[1]))[None, :]
        for r in X:                       # spectrum representable at 1/r resolution: |f| < 0.5 / r cycles/pixel
            X[r] += mag[(fy < 0.5 / r) & (fx < 0.5 / r)].sum() / len(files)
    rm = max(r for r in X if X[r] >= X[1] / a)
    steps = {r: int(res_steps * np.log(X[r] / X[rm]) / np.log(X[1] / X[rm])) for r in range(1, rm + 1)}
    sched = ",".join(f"{steps[r]}:{r}" for r in sorted(steps, reverse=True))
    print("DashGaussian energy X(r)/X(1): " + ", ".join(f"r{r}={X[r] / X[1]:.3f}" for r in X) + f" -> schedule {sched}")
    return sched


class _Stack:
    """build_prior(low_ram=True): frames written into one preallocated array instead of a list + np.stack (half the
    peak RAM; the same array)"""

    def __init__(self, n):
        self.n, self.a, self.i = n, None, 0

    def append(self, x):
        if self.a is None:
            self.a = np.empty((self.n,) + x.shape, x.dtype)
        if x.shape != self.a.shape[1:]:
            raise ValueError(f"all input arrays must have the same shape ({x.shape} vs {self.a.shape[1:]})")
        if x.dtype != self.a.dtype:                                  # np.stack's type promotion
            self.a = self.a.astype(np.result_type(self.a.dtype, x.dtype))
        self.a[self.i] = x; self.i += 1


def _stack(x):
    return x.a if isinstance(x, _Stack) else np.stack(x)


def build_prior(data_json, out_file, names, down=4, prior_dir="mono_prior", low_ram=False):
    """pack mono_prior/<name>.npz into one file, in the given order (nerfstudio's TRAIN image order: the
    model looks priors up by the camera's cam_idx). The frame names are stored with it (checked on reuse)."""
    tj = json.load(open(data_json)); work = os.path.dirname(data_json)
    import cv2
    D, N, V, PL = ([_Stack(len(names)) for _ in range(4)] if low_ram and names else ([], [], [], []))
    has_pl = os.path.isdir(os.path.join(work, "planes"))
    for n in names:
        z = np.load(os.path.join(work, prior_dir, n + ".npz"))
        D.append(z["depth"]); N.append(z["normal"]); V.append(z["valid"])
        if has_pl:
            pl = cv2.imread(os.path.join(work, "planes", n + ".png"), cv2.IMREAD_UNCHANGED)
            PL.append(pl if pl is not None else np.zeros(z["valid"].shape, np.uint8))
    K = [tj["fl_x"] / down, tj["fl_y"] / down, tj["cx"] / down, tj["cy"] / down]
    extra = {}
    if has_pl:
        extra["planes"] = _stack(PL)
    bm = os.path.join(work, "blur_motion.json")
    if os.path.exists(bm):
        mo = json.load(open(bm))["motion"]
        extra["motion"] = np.array([mo.get(n, [0.0] * 6) for n in names], np.float32)
    np.savez(out_file, depth=_stack(D), normal=_stack(N), valid=_stack(V), K=np.array(K), names=np.array(names), **extra)
    print(f"prior: {len(names)} training frames (+{', '.join(extra) or 'nothing'}) -> {out_file}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True); ap.add_argument("--name", required=True)
    ap.add_argument("--iters", type=int, default=30000)
    ap.add_argument("--depth_lambda", type=float, default=0.05); ap.add_argument("--normal_lambda", type=float, default=0.05)
    ap.add_argument("--geo_start", type=int, default=1000)
    ap.add_argument("--densify_grad", type=float, default=0.0006)
    ap.add_argument("--num_downscales", type=int, default=2); ap.add_argument("--resolution_schedule", type=int, default=3000)
    ap.add_argument("--stop_split_at", type=int, default=15000)
    ap.add_argument("--dash_res_steps", type=int, default=0, help="> 0: DashGaussian resolution schedule reaching full res at this step")
    ap.add_argument("--no_prior", action="store_true", help="geometry losses off (speed-only experiments)")
    ap.add_argument("--no_eval", action="store_true", help="skip nerfstudio's in-training eval passes (~3 min per 30k run)")
    ap.add_argument("--prior_dir", default="mono_prior", help="folder of per-frame priors next to --data (plane_consistency.py: mono_prior_planes)")
    ap.add_argument("--prior", default="", help="packed prior .npz to reuse (same train frames, e.g. a different init cloud)")
    ap.add_argument("--planar_lambda", type=float, default=0.0, help="> 0: flatten plane_seg.py regions (needs planes/)")
    ap.add_argument("--blur_exposure", type=float, default=0.0, help="> 0 (s): motion-blur model (needs blur_motion.json)")
    ap.add_argument("--blur_start", type=int, default=0)
    ap.add_argument("--blur_grid_per_sub", action="store_true", help="old behaviour: bilateral grid on every blur sub-render")
    ap.add_argument("--blur_learn", action="store_true",
                    help="learn a per-frame correction of the gyro blur motion (scale + velocity offsets, from 0)")
    ap.add_argument("--blur_learn_lr", type=float, default=1e-3); ap.add_argument("--blur_learn_reg", type=float, default=0.01)
    ap.add_argument("--pgsr", action="store_true", help="PGSR-lite: flat Gaussians, unbiased depth, rendered normals")
    ap.add_argument("--flat_lambda", type=float, default=100.0); ap.add_argument("--sv_lambda", type=float, default=0.05)
    ap.add_argument("--pgsr_start", type=int, default=3000)
    ap.add_argument("--mcmc_cap", type=int, default=0, help="> 0: MCMC densification (gsplat MCMCStrategy) capped at this many Gaussians")
    ap.add_argument("--revised_opacity", action="store_true", help="opacity correction when Gaussians are cloned / split")
    ap.add_argument("--save_every", type=int, default=2500, help="checkpoint interval (only the latest is kept)")
    ap.add_argument("--resume", action="store_true", help="continue from this run name's latest checkpoint (power cut)")
    ap.add_argument("--pose_opt", action="store_true",
                    help="refine the training camera poses (SO3xR3); for sensor-path models (FEATURELESS 10.d)")
    ap.add_argument("--path_prune", type=float, default=0.0,
                    help="> 0: remove Gaussians reaching within this distance (model units) of the camera path, "
                         "every --path_prune_every steps (FEATURELESS 10.e); path from frames.json next to --data")
    ap.add_argument("--path_prune_sigmas", type=float, default=2.0)
    ap.add_argument("--path_prune_every", type=int, default=500)
    ap.add_argument("--plane_anchor", action="store_true",
                    help="room-plane anchoring (plane_anchor.py): splats near one shared plane per wall / floor / "
                         "ceiling are moved onto it during training; camera height from frames.json next to --data")
    ap.add_argument("--plane_start", type=int, default=5000); ap.add_argument("--plane_fit_every", type=int, default=500)
    ap.add_argument("--plane_proj_every", type=int, default=100); ap.add_argument("--plane_alpha", type=float, default=0.5)
    ap.add_argument("--plane_merge", type=float, default=0.9); ap.add_argument("--plane_level_merge", type=float, default=0.8)
    ap.add_argument("--stream_images", action="store_true",
                    help="low RAM: keep the image files' bytes in RAM and decode each training image when it is used "
                         "(stream_datamanager.py), read the depth / normal priors per frame (lazy_prior.py); same batches")
    ap.add_argument("--gauss_budget", type=int, default=0,
                    help="> 0: when densification stops (first step >= --stop_split_at, the switch to full resolution; "
                         "also right after --resume past it) prune the lowest-opacity Gaussians down to this many, once "
                         "(R-228b: > ~1.9 M overflow the 8 GB RTX 3070 at full resolution). 0 = off")
    args = ap.parse_args()
    from nerfstudio.configs.method_configs import method_configs
    from nerfstudio.data.dataparsers.nerfstudio_dataparser import NerfstudioDataParserConfig
    from nerfstudio.scripts.train import main as ns_main

    # Without train/val/test lists in the json nerfstudio would hold out 10% of the frames by itself
    # (eval_mode "fraction"), and per-frame priors packed for all frames would then belong to the wrong
    # images (2026-10-27 bug: the offset grew to > 100 frames). "all" = every frame trains; split lists in
    # the json still take precedence.
    dataparser = NerfstudioDataParserConfig(auto_scale_poses=False, center_method="none", orientation_method="none",
                                            downscale_factor=1, load_3D_points=True, eval_mode="all")
    prior = args.prior or os.path.join(os.path.dirname(os.path.abspath(args.data)), "mono_prior", f"train_{Path(args.data).stem}.npz")
    if args.no_prior:
        prior = ""
        args.depth_lambda = args.normal_lambda = 0.0
    else:
        probe = copy.deepcopy(dataparser); probe.data = Path(args.data)
        train_names = [Path(f).stem for f in probe.setup().get_dataparser_outputs(split="train").image_filenames]
        packed = list(np.load(prior)["names"]) if os.path.exists(prior) and "names" in np.load(prior).files else None
        if packed != train_names:
            if os.path.exists(prior):
                print(f"prior {prior}: {'no frame names' if packed is None else 'different frames / order'} -> rebuilt")
            build_prior(args.data, prior, train_names, prior_dir=args.prior_dir, low_ram=args.stream_images)
    sched = dash_schedule(args.data, args.dash_res_steps) if args.dash_res_steps > 0 else ""
    cfg = copy.deepcopy(method_configs["splatfacto"])
    base = cfg.pipeline.model
    kw = {f.name: getattr(base, f.name) for f in fields(SplatfactoModelConfig) if f.name != "_target" and f.init}
    kw.update(prior_file=os.path.abspath(prior) if prior else "", dash_schedule=sched, depth_lambda=args.depth_lambda, normal_lambda=args.normal_lambda,
              geo_start=args.geo_start, planar_lambda=args.planar_lambda, blur_exposure=args.blur_exposure,
              blur_start=args.blur_start, blur_grid_per_sub=args.blur_grid_per_sub, pgsr=args.pgsr, flat_lambda=args.flat_lambda, sv_lambda=args.sv_lambda,
              pgsr_start=args.pgsr_start, mcmc_cap=args.mcmc_cap, revised_opacity=args.revised_opacity, random_init=False, use_bilateral_grid=True, use_scale_regularization=not args.pgsr,
              densify_grad_thresh=args.densify_grad, num_downscales=args.num_downscales,
              resolution_schedule=args.resolution_schedule, stop_split_at=args.stop_split_at,
              output_depth_during_training=not args.no_prior)
    if args.pose_opt:
        from nerfstudio.cameras.camera_optimizers import CameraOptimizerConfig
        kw["camera_optimizer"] = CameraOptimizerConfig(mode="SO3xR3")
    if args.path_prune > 0:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import json as _json
        from prune_near_path import path_points
        wk = os.path.dirname(os.path.abspath(args.data))
        pp = path_points(_json.load(open(os.path.join(wk, "frames.json")))["frames"], 0.02, 0.5)
        np.save(os.path.join(wk, "path_points.npy"), pp.astype(np.float32))
        kw.update(path_prune_points=os.path.join(wk, "path_points.npy"), path_prune_radius=args.path_prune,
                  path_prune_sigmas=args.path_prune_sigmas, path_prune_every=args.path_prune_every)
        print(f"path prune: {len(pp)} path points, radius {args.path_prune:g}, every {args.path_prune_every} steps")
    if args.plane_anchor:
        import json as _json
        wk = os.path.dirname(os.path.abspath(args.data))
        cy = float(np.median([np.array(f["c2w"])[1, 3] for f in _json.load(open(os.path.join(wk, "frames.json")))["frames"]
                              if f.get("c2w") is not None]))
        kw.update(plane_anchor=True, plane_start=args.plane_start, plane_fit_every=args.plane_fit_every,
                  plane_proj_every=args.plane_proj_every, plane_alpha=args.plane_alpha, plane_cam_y=cy,
                  plane_merge=args.plane_merge, plane_level_merge=args.plane_level_merge)
        print(f"plane anchor: from step {args.plane_start}, fit every {args.plane_fit_every}, move {args.plane_alpha:g} "
              f"every {args.plane_proj_every} steps; camera height {cy:.3f}")
    if args.blur_learn:
        kw.update(blur_learn=True, blur_learn_reg=args.blur_learn_reg)
    if args.stream_images:
        kw["prior_lazy"] = True
    if args.gauss_budget > 0:
        kw["gauss_budget"] = args.gauss_budget
    # import this file under its module name so the saved config references geo_splatfacto.* (not __main__),
    # which ns-export can re-import with PYTHONPATH=src/arcore3dgs
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import geo_splatfacto as gs
    cfg.pipeline.model = gs.GeoSplatfactoModelConfig(**kw)
    cfg.pipeline.datamanager.dataparser = dataparser
    cfg.pipeline.datamanager.cache_images = "cpu"
    cfg.pipeline.datamanager.cache_images_type = "uint8"
    if args.stream_images:
        from stream_datamanager import StreamImageDatamanagerConfig
        dm = cfg.pipeline.datamanager
        cfg.pipeline.datamanager = StreamImageDatamanagerConfig(
            **{f.name: getattr(dm, f.name) for f in fields(dm) if f.init and f.name != "_target"})
        print("stream_images: image files kept encoded in RAM, decoded per step; priors read per frame", flush=True)
    cfg.data = Path(args.data)
    cfg.max_num_iterations = args.iters
    cfg.steps_per_save = min(args.save_every, args.iters)     # the machine has power cuts: keep a recent checkpoint
    ckpt_dir = Path("outputs") / "v8" / "splatfacto" / args.name / "nerfstudio_models"
    if args.resume and ckpt_dir.is_dir() and any(ckpt_dir.glob("step-*.ckpt")):
        last = sorted(ckpt_dir.glob("step-*.ckpt"))[-1]
        cfg.load_dir = ckpt_dir
        # nerfstudio runs max_num_iterations MORE steps after a checkpoint: give it only what is left
        cfg.max_num_iterations = max(1, args.iters - (int(last.stem.split("-")[1]) + 1))
        print(f"resuming from {last.name}: {cfg.max_num_iterations} steps left")
    if args.blur_learn:
        from nerfstudio.engine.optimizers import AdamOptimizerConfig
        cfg.optimizers["blur_opt"] = {"optimizer": AdamOptimizerConfig(lr=args.blur_learn_lr, eps=1e-15), "scheduler": None}
    for k in ("means", "bilateral_grid", "camera_opt"):
        if k in cfg.optimizers and cfg.optimizers[k]["scheduler"] is not None:
            cfg.optimizers[k]["scheduler"].max_steps = args.iters
    if args.no_eval:
        # never (an eval would cache every eval image -- with eval_mode "all" a second copy of the dataset)
        cfg.steps_per_eval_image = cfg.steps_per_eval_all_images = cfg.steps_per_eval_batch = 10 ** 9
    cfg.vis = "tensorboard"
    cfg.viewer.quit_on_train_completion = True
    cfg.output_dir = Path("outputs"); cfg.experiment_name = "v8"; cfg.timestamp = args.name
    ns_main(cfg)
