"""Output writers. `ply` is always the reference output; `spz`, `sog` and `ksplat` call external converters (node),
with every path and parameter taken from the config. A requested format that cannot be produced raises."""
import os
import shutil
import subprocess

from .splat_io import write_ply


def repo_root():
    return os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))


def _abs(path, root):
    return path if os.path.isabs(path) else os.path.join(root, path)


def write_ply_out(ply_path, out_dir, cfg, ctx):
    return ply_path


def write_spz(ply_path, out_dir, cfg, ctx):
    root = repo_root()
    c = cfg["spz"]
    out = os.path.join(out_dir, cfg["name"] + ".spz")
    script = _abs(c["script"], root)
    if not os.path.exists(script):
        raise FileNotFoundError(f"spz converter script not found: {script}")
    subprocess.run([c["node"], script, os.path.abspath(ply_path), os.path.abspath(out)],
                   cwd=_abs(c["cwd"], root), check=True)
    return out


def _tool(path, root):
    """A config path to a tool: `~` expanded, relative paths taken from the repo root, a bare name looked up on PATH."""
    path = os.path.expanduser(path)
    if os.path.isabs(path) or os.sep in path or "/" in path:
        full = _abs(path, root)
        if os.name == "nt" and os.path.exists(full + ".cmd"):   # npm installs both; the one without .cmd is a Unix script (R-185)
            return full + ".cmd"
        return full
    return shutil.which(path) or path


def sog_command(cfg, ply_path, out_path):
    """Argument list for PlayCanvas splat-transform: PLY -> .sog. Every optional setting that is null is left out so
    the tool's own default applies. `extra` is a list of further arguments passed through as they are."""
    c = cfg["sog"]
    cmd = [_tool(c["bin"], repo_root()), "-w"]
    if c["gpu"] is not None:
        cmd += ["-g", str(c["gpu"])]
    cmd += [os.path.abspath(ply_path)]
    if c["filter_harmonics"] is not None:             # an ACTION: it applies to the input file named before it (R-154:
        cmd += ["-H", str(c["filter_harmonics"])]     # placed before the input it silently did nothing)
    if c["sh_color_error"] is not None:
        cmd += ["--sh-color-error", str(c["sh_color_error"])]
    if c["sh_palette_size"] is not None:
        cmd += ["--sh-palette-size", str(c["sh_palette_size"])]
    if c["sh_iterations"] is not None:
        cmd += ["-i", str(c["sh_iterations"])]
    if c["webp_effort"] is not None:
        cmd += ["--webp-effort", str(c["webp_effort"])]
    if c["sog_version"] is not None:                  # 2 = for older viewers (Spark 2.3.1, see R-155), default of the tool: 3
        cmd += ["--sog-version", str(c["sog_version"])]
    return cmd + list(c["extra"]) + [os.path.abspath(out_path)]


def write_sog(ply_path, out_dir, cfg, ctx):
    out = os.path.join(out_dir, cfg["name"] + ".sog")
    subprocess.run(sog_command(cfg, ply_path, out), check=True, capture_output=True, text=True)
    return out


def decode_to_ply(path, out_ply, cfg):
    """Turn a delivered .sog / .spz back into a PLY with splat-transform (to measure what the viewer will show)."""
    cmd = [_tool(cfg["sog"]["bin"], repo_root()), "-w", os.path.abspath(path), os.path.abspath(out_ply)]
    subprocess.run(cmd, check=True, capture_output=True, text=True)
    return out_ply


def write_ksplat(ply_path, out_dir, cfg, ctx):
    c = cfg["ksplat"]
    if not c["converter"]:
        raise ValueError("ksplat requested but write.ksplat.converter is not set "
                         "(path to GaussianSplats3D util/create-ksplat.js; it is not in the repo)")
    conv = _abs(c["converter"], repo_root())
    if not os.path.exists(conv):
        raise FileNotFoundError(f"ksplat converter not found: {conv}")
    out = os.path.join(out_dir, cfg["name"] + ".ksplat")
    cmd = [c["node"], conv, os.path.abspath(ply_path), os.path.abspath(out), str(c["level"]),
           str(c["alpha_threshold"]), c["center"], str(c["block_size"]), str(c["bucket_size"]), str(c["sh_degree"])]
    subprocess.run(cmd, check=True)
    return out


FORMATS = {"ply": write_ply_out, "spz": write_spz, "sog": write_sog, "ksplat": write_ksplat}


def write_all(splats, out_dir, cfg, ctx):
    unknown = [f for f in cfg["formats"] if f not in FORMATS]
    if unknown:
        raise ValueError(f"unknown output format(s) {unknown}; known: {sorted(FORMATS)}")
    os.makedirs(out_dir, exist_ok=True)
    ply_path = os.path.join(out_dir, cfg["name"] + ".ply")
    write_ply(splats, ply_path)           # every converter reads this file, so it is always written
    files = {"ply": ply_path}
    for fmt in cfg["formats"]:
        files[fmt] = FORMATS[fmt](ply_path, out_dir, cfg, ctx)
    return {f: dict(path=p, bytes=os.path.getsize(p)) for f, p in files.items()}
