# Retired scripts (D-049: archived, never deleted)

| File | Retired | Why, and what replaces it |
|---|---|---|
| `compress_bundle.sh` | 2026-12-01 | Opt-in `.sog` step of Tayyab's agent (R-182). Zaid settled the format the same day (D-115) and built the `webc` stage of `scripts/run_full.sh` (same preset, replaces the `.spz` in place, keeps them in `gs_<tag>/web_spz/`). For a finished run: `scripts/run_full.sh <dataset> <tag> --from webc`. Kept because it writes a second bundle next to the `.spz` one (comparison); its paths assume it lies in `scripts/` |
