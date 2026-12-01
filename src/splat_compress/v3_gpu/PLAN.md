# v3: GPU compression engine, plan

Status (2026-11-30): **runs on the lab GPU and has been measured on four big scans** (R-149 – R-156). Owner: Zaid. The
delivery format is a plug-in chosen in the config; nothing here decides OD-1 (`.spz` / `.sog` / `.ksplat`): the numbers
for it are in STATUS §7.10 and TRAINING R-152 – R-156.

## Why v3

v1 and v2 (`../v1_ply_prune_sh_ksplat`, `../v2_ksplat_high_fidelity`) are single-use scripts: numpy on the CPU, settings in
argparse defaults, a manual `.ksplat` step whose converter is not in the repo, quality judged by eye once, and pruning that
only looks at opacity and scale, never at whether a splat matters for the rendered images. v3 is one repeatable,
configurable run that ends in a size / quality / depth table.

## Design rules

1. **No hard-coded values.** Every threshold, SH degree, view count, path and format comes from a JSON config
   (`config.default.json`; `config.matrix.json` / `config.dials.json` are the sweeps of R-154 / R-156) and can be overridden
   with `--set stages.prune.min_opacity=0.02`. A typo in a key is an error, not a silent no-op.
2. **Device is a parameter**; the GPU stages (`significance`, `evaluate`, `sweep`, `bundle`) need CUDA and gsplat and say so.
   The unit tests (`tests/test_splat_compress_v3.py`, 33 tests) run on CPU and on the lab PC.
3. **Stages are small functions** `stage(splats, cfg, ctx) -> (splats, stats)` listed in the config in order.
4. **Every run writes numbers to a file** (`report.json`, `rows.jsonl`); records quote those, never typed values.
5. **Nothing decided for the team.** Format, palette error and pruning fraction are Zaid's / the team's.

## Modules

| File | What | Status |
|---|---|---|
| `splat_io.py` | PLY <-> torch tensors, `subset`, `concat` | used, tested |
| `stages.py` | `prune` (opacity x volume), `sh_reduce`, `vq_sh` (k-means codebook, experimental) | measured R-149 |
| `significance.py` | render-based pruning: gradient of the rendered image w.r.t. each splat's opacity, summed over the views; `exclude_eval_views`; `choose_drop_fraction` (budget search) | measured R-150, R-153 |
| `writers.py` | PLY, `.spz` (Spark `to_spz.mjs`), `.sog` (PlayCanvas splat-transform), `.ksplat` (wrapper, converter missing), `decode_to_ply` | `.sog` / `.spz` measured R-152 – R-156 |
| `evaluate.py` | original vs compressed rendered at held-out views: PSNR, SSIM, depth difference in mm; `Reference` caches the original's renders | measured |
| `sweep.py` | one scan: pruning fraction x encoder, each decoded back and scored | R-153, R-154, R-156 |
| `bundle.py` | the web bundle per label group (like `export_web.py`), `scan.json` / `mesh.glb` from a template, merged-bundle quality, optional budget | R-154, R-155 |
| `pipeline.py`, `compress_gpu.py` | stage runner and CLI, `report.json` with time and peak GPU memory per stage | measured |

## Findings that shaped the code (all numbers in TRAINING.md)

- Score significance over **every non-held-out view** (4 – 8 s for 855 – 1,139 views). A thinned set of 60 views dropped
  splats other views need: on scan_008 the unpruned PLY fell to 82 dB / 25 dB worst view (R-153).
- `-H` (SH bands) is a splat-transform *action* and goes after the input file (R-154 error 1).
- SH bands are not worth cutting; the palette error (`--sh-color-error`) is the quality / size dial; pruning beyond
  ~10 % costs more than it saves (R-154, R-156).

## Open

- Browser load time of the bundles (R-155) and what it means for the format choice.
- Pipeline integration (after training, in `scripts/run_full.sh`): proposal in STATUS §7.10; needs Zaid's go-ahead, the
  files belong to Umair / Tayyab.
- `.ksplat`: converter still not in the repo, not measured.
- Phone, off-path viewpoints and photos as ground truth are not measured; the worst-view depth p95 of scan_006 / 007 is
  large for every encoder (cause not investigated); LoD (`SplatMesh({lod: true})`) not measured.
