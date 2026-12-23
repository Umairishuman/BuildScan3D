"""v8 pipeline, one command: ARCore capture -> metric 3DGS, every stage timed (Problems_and_Solutions 4.15).

  select_sharp (gyro-aware keyframes) -> sfm_colmap --pairs arcore (ARCore-guided matching, global mapper,
  undistort, Sim3 to ARCore) -> export_nerfstudio -> mono_prior (Metric3D aligned to the SfM points) ->
  mono_init (dense init from the aligned depth; replaces the 2 h PatchMatch) -> geo_splatfacto (depth +
  edge-aware normal priors, DashGaussian resolution schedule, 15k) -> ns-export.

  python src/arcore3dgs/run_v8.py --dataset dataset/<capture> [--tag v8] [--iters 15000] [--split <offpath_test.txt>]
Output: <dataset>/work_<tag>_sfm/gs_<tag>/splat.ply (metric, ARCore world, +Y up) and timing.json next to it.
--split holds out the frames listed in that file (for eval_offpath.py); without it every frame trains.
Run with system python (Metric3D and COLMAP wrappers); nerfstudio steps use nerfstudio-env automatically.

--auto (2026-11-27, Tayyab: "the user inputs video -> gets web viewer output", no hand-picked stretches; D-099,
PIPELINE_ANALYZER_PLAN): the recipe and the per-recording choices are made here, not by the caller:
  recipe    keep frames without an ARCore pose (--pose_free), SfM with retrieval pairs, fast-MVS init, planar prior,
            blur model, PGSR-lite; camera refinement in training (--pose_opt) only on the sensor route (D-130)
  analyze   analyze_recording.py labels every 5 s window textured / weak / featureless / hole from the SfM output
            and says whether normal SfM placed the recording (route)
  densify   weak / featureless windows get the dropped video frames between placed keyframes (densify_frames.py,
            R-128: +0.29 dB for +3.6 min); SfM model and frames re-exported with them
  prior     Depth Anything 3 (DA3-BASE, Apache 2.0, D-098) with the confidence cut-off (R-133) when its weights are
            found (--da3), else Metric3D (non-commercial licence, D-098)
  sensor    when normal SfM did not place the recording (route "sensor path": < 95 % of the keyframes or holes
            >= 5 % of the time): sensor_path.py, the scan_009 camera chain (gyro bias, gyro rotations, prior BA, video
            tracks, scale drift, loop closure; R-071 - R-096) as one stage; the analyzer labels again on its cameras
Every choice and its reason goes to gs_<tag>/auto.json. --no_sensor_path keeps the frames SfM placed instead.
"""
import os, sys, json, time, shutil, argparse, subprocess
import toolpaths

ap = argparse.ArgumentParser()
ap.add_argument("--dataset", required=True)
ap.add_argument("--tag", default="v8")
ap.add_argument("--iters", type=int, default=15000)
ap.add_argument("--window", type=int, default=6, help="select_sharp window (frames)")
ap.add_argument("--pose_free", action="store_true",
                help="select_sharp --pose_free: keep frames without an ARCore pose; SfM places them from the images")
ap.add_argument("--mono_model", default="large", choices=["large", "small"],
                help="Metric3D size; per 1108 frames on a 3070 (fp16): large ~7 min, small ~2.6 min, aligned error 1.8%% vs 2.0%%")
ap.add_argument("--no_fp16", action="store_true", help="Metric3D in full precision (2x slower, same aligned error)")
ap.add_argument("--split", default="", help="file with held-out frame names (e.g. offpath_test.txt)")
ap.add_argument("--from_stage", default="select",
                choices=["select", "sfm", "analyze", "sensor", "densify", "export", "prior", "init", "train", "ply"])
ap.add_argument("--auto", action="store_true",
                help="recipe + analyzer-driven choices (see the docstring); writes gs_<tag>/auto.json")
ap.add_argument("--da3", default=os.path.join(os.environ.get("BUILDSCAN_CACHE", os.path.join(os.path.expanduser("~"), ".cache", "buildscan")),
                                              "da3_weights", "DA3-BASE"),
                help="--auto: DA3 weights folder for the depth priors (Metric3D when it does not exist)")
ap.add_argument("--da3_conf_min", type=float, default=1.1, help="--auto: DA3 confidence cut-off (R-133)")
ap.add_argument("--no_densify", action="store_true", help="--auto: do not add frames in weak windows")
ap.add_argument("--track_dirs", action="store_true", help="--auto: sensor_path.py --track_dirs (R-079 step; rejected in R-140, experiments only)")
ap.add_argument("--no_sensor_path", action="store_true",
                help="--auto: never run the sensor-path chain (continue with the frames SfM placed)")
ap.add_argument("--frame_budget", type=int, default=1100,
                help="--auto: most training frames (keyframes + densified); RAM, ~5.8 MB each (with --stream_images "
                     "~0.5 MB each: a larger budget fits)")
ap.add_argument("--stream_images", action="store_true",
                help="train with low RAM: the image files' bytes in RAM, each image decoded when a step uses it, priors "
                     "read per frame (geo_splatfacto.py --stream_images; same batches). Lets --frame_budget go above 1100")
ap.add_argument("--weak_aliked", action="store_true",
                help="--auto: when SfM with SIFT did not place the recording (sensor route), run SfM again with ALIKED "
                     "before the sensor path (D-121; off until the licence of the ALIKED weights is settled, OD-17)")
ap.add_argument("--weak_sift", action="store_true",
                help="--auto: when normal SfM does not place the recording, repeat it with SIFT on contrast-enhanced copies and "
                     "a lower peak threshold (0.002, R-186) and keep the solution gravity and the gyroscope confirm more of")
ap.add_argument("--sfm_args", default="", help='extra sfm_colmap.py args, e.g. "--retrieval 20" or "--feature aliked"')
ap.add_argument("--init", default="fmvs", choices=["mono", "fmvs", "fmvs_mono"],
                help="dense init: mono depth (12 s), fast PatchMatch on every 7th frame (fast_mvs.py), or both")
ap.add_argument("--planar", type=float, default=0.0, help="> 0: planar prior weight (plane_seg.py runs on the CPU during init)")
ap.add_argument("--blur", type=float, default=0.0, help="> 0: motion-blur model with this exposure (s)")
ap.add_argument("--recorded_exposure", action="store_true",
                help="--auto: blur model with the exposure the phone logged (camera.csv) instead of 1/45 s for every frame")
ap.add_argument("--init_args", default="", help='extra fast_mvs.py args, e.g. "--photometric" (7.5 vs 20 min, TRAINING R-063)')
ap.add_argument("--prior_args", default="", help='extra mono_prior.py args, e.g. "--fill_scale" (FEATURELESS §10)')
ap.add_argument("--pgsr", action="store_true", help="PGSR-lite in the same training (the best model's recipe, R-023)")
ap.add_argument("--save_every", type=int, default=2500, help="checkpoint interval for --resume after a crash")
ap.add_argument("--vi_path", action="store_true",
                help="--auto: on the sensor route the cameras come from the visual-inertial bundle adjustment (vi_path.py, R-200); "
                     "sensor_path.py only if it fails. Implies keeping the --weak_sift retry's richer matches")
ap.add_argument("--no_pgsr", action="store_true",
                help="--auto: train without PGSR-lite (R-225: fewer needles / clouds / strings, -0.18 dB raw on newRoom; the mesh may be less flat); off by default")
ap.add_argument("--no_pose_opt", action="store_true",
                help="--auto: no camera refinement in training (R-196: +0.8 dB raw where SfM's cameras are good; OD-23)")
ap.add_argument("--plane_priors", action="store_true",
                help="depth priors put onto planes from the SfM points before training (plane_consistency.py, R-198); off by default")
ap.add_argument("--pose_opt", action="store_true", help="refine camera poses during training (sensor-path models)")
ap.add_argument("--blur_gyro", default="", help="motion-blur velocities from the gyro where ARCore has no pose: path to "
                "a gyro bias json (gyro_loop_bias.py) or 'nobias'; per-frame exposure from camera.csv (FEATURELESS 10.f)")
ap.add_argument("--train_args", default="", help='extra geo_splatfacto.py args, e.g. "--depth_lambda 0.1"; "--gauss_budget 1800000" '
                                                   '= at most 1.8 M Gaussians from --stop_split_at (8 GB GPUs, R-228b)')
args = ap.parse_args()
if args.frame_budget < 1:
    ap.error("--frame_budget must be at least 1")
PER_FRAME_EXPOSURE = False
POSE_OPT_AUTO = False
AUTO = {"recipe": [], "decisions": []}                      # --auto: what was chosen and why (gs_<tag>/auto.json)


def recorded_exposure(dataset):
    """Median exposure time (s) the phone logged in camera.csv (app >= 2026-10-12), or None."""
    from common import read_csv_rows
    p = os.path.join(dataset, "camera.csv")
    if not os.path.exists(p):
        return None
    e = read_csv_rows(p, 2, usecols=(0, 1))[0][:, 1] / 1e9
    e = e[(e > 1e-4) & (e < 0.2)]
    return float(sorted(e)[len(e) // 2]) if len(e) >= 10 else None


if args.auto:
    # the best general recipe (RUN_PIPELINE §4, R-023) + camera refinement (R-120); the caller's explicit values win
    if not args.pose_free:
        args.pose_free = True; AUTO["recipe"].append("--pose_free: frames without an ARCore pose stay, SfM places them")
    if "--retrieval" not in args.sfm_args:
        args.sfm_args = (args.sfm_args + " --retrieval 20").strip(); AUTO["recipe"].append("SfM pairs by image retrieval (20)")
    if args.planar == 0:
        args.planar = 0.2; AUTO["recipe"].append("planar prior 0.2")
    if args.blur == 0:
        exp_ = recorded_exposure(args.dataset) if args.recorded_exposure else None
        args.blur = round(exp_, 5) if exp_ else 0.0222
        PER_FRAME_EXPOSURE = bool(exp_)
        AUTO["recipe"].append(f"motion-blur model, exposure {1000 * args.blur:.1f} ms "
                              + ("recorded by the phone, per frame" if exp_ else "assumed (1/45 s)"))
    if not args.pgsr and not args.no_pgsr:
        args.pgsr = True; AUTO["recipe"].append("PGSR-lite (flat surfaces, unbiased depth for the mesh)")
    elif args.no_pgsr:
        AUTO["recipe"].append("no PGSR-lite (--no_pgsr, R-225)")
    # D-130: camera refinement in training only where the cameras come from the sensor route (R-120); where SfM placed the
    # recording it costs 0.8 - 1.4 dB on held-out frames (R-196, R-220). Decided after the analysis below; --pose_opt forces it.
    POSE_OPT_AUTO = not args.pose_opt and not args.no_pose_opt
    # Frame budget: training caches every image (~5.8 MB at 1839 x 1048); ~1,100 frames fit a 16 GB PC (R-069 needed
    # --window 8 on a long recording by hand). Window = video frames / budget, at least 6 (the default).
    if args.window == 6:
        import cv2
        cap_ = cv2.VideoCapture(os.path.join(os.path.abspath(args.dataset), "dataset.mp4"))
        n_vid = int(cap_.get(cv2.CAP_PROP_FRAME_COUNT)); cap_.release()
        if n_vid > 0:
            args.window = max(6, -(-n_vid // args.frame_budget))
            AUTO["recipe"].append(f"keyframe window {args.window}: {n_vid} video frames, budget {args.frame_budget} "
                                  "training frames (RAM" + (", images streamed)" if args.stream_images else ")"))
    if args.frame_budget > 1100 and not args.stream_images:
        print(f"NOTE --frame_budget {args.frame_budget} without --stream_images: training caches ~5.8 MB per frame "
              "(~1,100 frames fit 16 GB of RAM)", flush=True)

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
HERE = os.path.join(ROOT, "src", "arcore3dgs")
D = os.path.abspath(args.dataset)
W, S = os.path.join(D, f"work_{args.tag}"), os.path.join(D, f"work_{args.tag}_sfm")
NAME = f"{os.path.basename(D)}_{args.tag}"
OUT = os.path.join(S, f"gs_{args.tag}")
env = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8")
STAGES = ["select", "sfm", "analyze", "sensor", "densify", "export", "prior", "init", "train", "ply"]
timing_file = os.path.join(OUT, "timing.json")
os.makedirs(OUT, exist_ok=True)
timing = json.load(open(timing_file)) if os.path.exists(timing_file) else {}


# a stage somebody stopped (Ctrl-C, kill, taskkill) ends the run; only a stage that failed by itself has a fallback
STOPPED = (130, 143, -2, -15, 0xC000013A)


def warn(msg):
    """a problem the run works around: shown here and, through run_full.sh / scan_quality.py, with the scan"""
    print("WARNING " + msg, flush=True)
    with open(os.path.join(OUT, "run_warnings.txt"), "a", encoding="utf-8") as f:
        f.write(msg + "\n")


def run(stage, cmd, log=None, extra_env=None, soft=False):
    """Run one stage. soft: a failure returns False instead of ending the run (the caller has something to fall back to)."""
    if STAGES.index(stage) < STAGES.index(args.from_stage):
        return True
    print(f"== {stage}: {' '.join(cmd)}", flush=True)
    t0 = time.time()
    e = dict(env, **(extra_env or {}))
    if log:
        with open(log, "w") as f:
            r = subprocess.run(cmd, cwd=ROOT, env=e, stdout=f, stderr=subprocess.STDOUT)
    else:
        r = subprocess.run(cmd, cwd=ROOT, env=e)
    if r.returncode:
        if soft and r.returncode not in STOPPED:
            print(f"   {stage} failed ({r.returncode})" + (f", see {log}" if log else ""), flush=True)
            return False
        sys.exit(f"stage {stage} failed ({r.returncode})" + (f", see {log}" if log else ""))
    timing[stage] = round((time.time() - t0) / 60, 2)
    json.dump(timing, open(timing_file, "w"), indent=1)
    print(f"   {stage} {timing[stage]:.1f} min", flush=True)
    return True


SENSOR_FAILED = os.path.join(OUT, "sensor_path_failed.txt")    # scan_quality.py reads it too; kept for a resumed run
MIN_CONFIRMED = 0.8                                          # share of the placed cameras that gravity and the gyro confirm
MIN_PLACED = 20                                              # cameras; below that there is nothing to train
py, nspy = sys.executable, toolpaths.ns_cmd("python")   # nspy is a command list
SIFT_FIRST = os.path.join(D, f"work_{args.tag}_sfm_sift")     # the first SfM solution, kept when a retry replaced it
# a resumed run must go on with the solution of the retry (file name and text of --weak_aliked as before)
RETRY = "aliked" if args.weak_aliked else "sift" if args.weak_sift else ""
RETRY_ARGS = {"aliked": "--feature aliked", "sift": "--peak_threshold 0.002 --enhance level_clahe"}
RETRY_MARK = {k: os.path.join(OUT, f"sfm_{'aliked' if k == 'aliked' else 'lowpeak'}_retry.txt") for k in RETRY_ARGS}
for k_, mark_ in RETRY_MARK.items():
    if os.path.exists(mark_):
        if STAGES.index(args.from_stage) <= STAGES.index("sfm"):
            os.remove(mark_)
        else:
            args.sfm_args = (args.sfm_args + " " + RETRY_ARGS[k_]).strip()
run("select", [py, os.path.join(HERE, "select_sharp.py"), "--dataset", D, "--out", W, "--window", str(args.window)]
    + (["--pose_free"] if args.pose_free else []))


def sfm_cmd():
    return [py, os.path.join(HERE, "sfm_colmap.py"), "--work", W, "--out", S, "--pairs", "arcore"] + args.sfm_args.split()


# with a retry at hand, an SfM that gave no model at all is not the end either
SFM_OK = run("sfm", sfm_cmd(), soft=bool(args.auto and RETRY and "--feature" not in args.sfm_args))


def save_auto():
    AUTO["timing_min"] = timing
    json.dump(AUTO, open(os.path.join(OUT, "auto.json"), "w"), indent=1)


if args.auto:
    if os.path.isdir(args.da3) and os.path.exists(os.path.join(args.da3, "model.safetensors")):
        da3_args = f"--da3 {args.da3} --fill_scale --da3_conf_min {args.da3_conf_min}"
        args.prior_args = (args.prior_args + " " + da3_args).strip()
        prior_note = (f"depth priors: Depth Anything 3 ({os.path.basename(args.da3)}, Apache 2.0) with the confidence "
                      f"cut-off {args.da3_conf_min}; frames without SfM points get a filled prior where DA3 is confident (R-133)")
    else:
        da3_args = ""
        prior_note = (f"depth priors: Metric3D (DA3 weights not found at {args.da3}); NOTE: Metric3D's licence is "
                      "non-commercial (D-098)")
    sp0 = os.path.join(S, "sparse", "0")
    sensor_out = os.path.join(S, "sensor_path")

    def label_string(a_):
        return "".join({"textured": "T", "weak": "w", "featureless": "f", "hole": "_"}[w["label"]] for w in a_["windows"])

    def re_export(stage_name, sim3):
        """undistort + Sim3 / frames.json again after sparse/0 changed (sensor path or densified frames)"""
        for st in ("undistort", "export"):
            t0 = time.time()
            r = subprocess.run([py, os.path.join(HERE, "sfm_colmap.py"), "--work", W, "--out", S, "--stage", st]
                               + args.sfm_args.split() + (["--sim3", "none"] if not sim3 else []), cwd=ROOT, env=env)
            if r.returncode:
                sys.exit(f"{stage_name}: sfm_colmap --stage {st} failed ({r.returncode})")
            timing[stage_name] = round(timing.get(stage_name, 0) + (time.time() - t0) / 60, 2)
        json.dump(timing, open(timing_file, "w"), indent=1)

    analysis = os.path.join(S, "analysis.json")
    analyze_cmd = [py, os.path.join(HERE, "analyze_recording.py"), "--selection", W, "--model", S, "--out", analysis]

    def confirmed(model_dir):
        """cameras whose rotation gravity and the gyroscope over 5 / 15 s confirm (camera_check.py; a 1 s check passes a
        model with parts upside down, R-191); None when that cannot be measured"""
        out_ = os.path.join(OUT, "camera_check.json")
        if os.path.exists(out_):
            os.remove(out_)
        subprocess.run([py, os.path.join(HERE, "camera_check.py"), D, W, os.path.join(model_dir, "sparse", "0"), "--out", out_],
                       cwd=ROOT, env=env)
        return json.load(open(out_))["confirmed"] if os.path.exists(out_) else None

    def swap(src, dst):
        """everything SfM wrote moves from src to dst (the undistorted images belong to its calibration); gs_<tag> stays"""
        os.makedirs(dst, exist_ok=True)
        for f_ in os.listdir(src):
            if os.path.join(src, f_) != OUT:
                shutil.move(os.path.join(src, f_), os.path.join(dst, f_))

    def check_route(a_, n_ok, what_="SfM"):
        """SfM can place every frame and still be wrong: then the sensors must build the path, whatever was placed"""
        AUTO["sfm_confirmed"] = n_ok
        if n_ok is not None and n_ok < MIN_CONFIRMED * a_["placed"]:
            AUTO["decisions"].append(f"{what_} placed {a_['placed']} keyframes but gravity and the gyroscope confirm only {n_ok}")
            a_["route"] = "sensor path"
            json.dump(a_, open(analysis, "w"), indent=1)

    an = None
    if SFM_OK:
        run("analyze", analyze_cmd)
        an = json.load(open(analysis))
        if an["route"] == "normal SfM" and STAGES.index(args.from_stage) <= STAGES.index("analyze"):
            check_route(an, confirmed(S))
    if (RETRY and (an is None or an["route"] != "normal SfM") and RETRY_ARGS[RETRY].split()[0] not in args.sfm_args
            and "--feature" not in args.sfm_args and STAGES.index(args.from_stage) <= STAGES.index("analyze")):
        if an is not None:
            AUTO["analysis_sift"] = {k: an[k] for k in ("placed", "placed_share", "hole_time_s", "labels", "route")}
        first_ok = confirmed(S) if an is not None and RETRY == "sift" else None
        shutil.rmtree(SIFT_FIRST, ignore_errors=True)
        swap(S, SIFT_FIRST)
        first_args = args.sfm_args
        args.sfm_args = (args.sfm_args + " " + RETRY_ARGS[RETRY]).strip()
        args.from_stage = "sfm"                                     # a run resumed at analyze still needs this SfM
        t_sift, t_an = timing.get("sfm", 0), timing.get("analyze", 0)
        what = "ALIKED" if RETRY == "aliked" else "SIFT on enhanced copies, lower threshold"
        open(RETRY_MARK[RETRY], "w").write(f"SfM repeated with {what}; first solution in {SIFT_FIRST}\n")
        ok_ = run("sfm", sfm_cmd(), soft=an is not None) and run("analyze", analyze_cmd, soft=an is not None)
        new = json.load(open(analysis)) if ok_ else None
        why, second_ok = "", None
        if not ok_:
            why = "the repeated SfM failed"
        else:
            second_ok = confirmed(S)
        if ok_ and an is not None and RETRY == "sift":
            AUTO["gyro_confirmed"] = dict(first=first_ok, retry=second_ok)
            if first_ok is not None and second_ok is not None and second_ok < first_ok:
                why = f"the gyroscope confirms fewer of its cameras ({second_ok}, first solution {first_ok})"
            elif (first_ok is None or second_ok is None) and new["placed"] < an["placed"]:
                why = f"it placed fewer keyframes ({new['placed']}, first solution {an['placed']})"
        timing["sfm"] = round(timing.get("sfm", 0) + t_sift, 2)
        timing["analyze"] = round(timing.get("analyze", 0) + t_an, 2)
        AUTO["sfm_sift_min"] = t_sift
        if why and args.vi_path and ok_:
            # vi_path.py rebuilds the cameras from the matches and the IMU: the richer database is what counts (R-200)
            AUTO["decisions"].append(f"retry kept although {why}: --vi_path uses its matches")
            why = ""
        if why:
            rejected = SIFT_FIRST + "_rejected"
            shutil.rmtree(rejected, ignore_errors=True)
            swap(S, rejected); swap(SIFT_FIRST, S)
            args.sfm_args = first_args
            os.remove(RETRY_MARK[RETRY])
            AUTO["decisions"].append(f"SfM repeated with {what}, first solution kept: {why}")
        else:
            AUTO["decisions"].append(f"SfM repeated with {what}: " + ("the first SfM gave no model" if an is None else
                                     f"SIFT placed {100 * an['placed_share']:.0f} % of the keyframes (" + (
                                         "D-121" if RETRY == "aliked" else "R-186") + ")"))
            an = new
            if an["route"] == "normal SfM":         # the retry's analysis only counts placed frames, like the first one's (R-226b)
                check_route(an, second_ok, "the repeated SfM")
    if an is None:
        sys.exit("stage sfm failed: no model, and it was already tried with the retry's options")
    AUTO["analysis"] = {k: an[k] for k in ("duration_s", "selected", "placed", "placed_share", "obs_median",
                                           "arcore_tracked", "hole_time_s", "labels", "route")}
    AUTO["analysis"]["windows"] = label_string(an)
    sensor = an["route"] != "normal SfM" and not args.no_sensor_path
    if an["route"] != "normal SfM":
        AUTO["decisions"].append(
            f"route: SfM placed {100 * an['placed_share']:.0f} % of the keyframes, holes {an['hole_time_s']:.0f} s of "
            f"{an['duration_s']:.0f} s -> " + ("sensor-path camera chain (sensor_path.py: gyro bias, gyro rotations, "
            "prior BA, video tracks, scale drift, loop closure; R-071 - R-096)" if sensor else
            "sensor path needed but off (--no_sensor_path); continuing with the frames SfM placed"))
    else:
        AUTO["decisions"].append(f"route: normal SfM ({100 * an['placed_share']:.0f} % of the keyframes placed)")
    if sensor:
        if STAGES.index(args.from_stage) <= STAGES.index("sensor"):
            if os.path.exists(SENSOR_FAILED):
                os.remove(SENSOR_FAILED)
            # its outputs replace sparse/0 only after it succeeded, so on a failure the SfM cameras are still there
            VI_OUT = os.path.join(S, "vi_path")
            vi_ok = args.vi_path and run("sensor", [py, os.path.join(HERE, "vi_path.py"), D, W, S, VI_OUT],
                                         log=os.path.join(OUT, "vi_path.log"), soft=True)
            if vi_ok:
                sensor_out = VI_OUT
                AUTO["decisions"].append("cameras: visual-inertial bundle adjustment (vi_path.py)")
                if os.path.exists(os.path.join(VI_OUT, "vi_path.json")):
                    AUTO["vi_path"] = {k: v for k, v in json.load(open(os.path.join(VI_OUT, "vi_path.json"))).items()
                                       if k in ("scale", "scale_sigma", "warnings", "frames", "kept", "camera_check")}
            elif args.vi_path:
                warn("the visual-inertial camera solution failed (vi_path.log): the older sensor chain is used")
            if not vi_ok and not run("sensor", [py, os.path.join(HERE, "sensor_path.py"), D, W, S, sensor_out, "--prior_args=" + da3_args]
                       + (["--track_dirs"] if args.track_dirs else []),
                       log=os.path.join(OUT, "sensor_path.log"), soft=True):
                open(SENSOR_FAILED, "w").write("sensor_path.py failed, see sensor_path.log; the SfM cameras are used\n")
        if os.path.exists(SENSOR_FAILED):
            sensor = False
            warn(f"the camera path could not be completed from the motion sensors: only the {100 * an['placed_share']:.0f}% of "
                 "the keyframes that image matching placed are used, parts of the room are missing")
            AUTO["decisions"].append("sensor path failed (sensor_path.log): continuing with the cameras SfM placed")
    if sensor:
        if STAGES.index(args.from_stage) <= STAGES.index("sensor"):
            if not os.path.isdir(os.path.join(S, "sparse_sfm")):
                shutil.copytree(sp0, os.path.join(S, "sparse_sfm"))    # normal SfM's model, kept
            shutil.rmtree(sp0); shutil.copytree(os.path.join(sensor_out, "model"), sp0)
            re_export("sensor", sim3=False)                      # the chain's model is metric and +Y up
        if args.vi_path and os.path.exists(os.path.join(S, "vi_path", "model")) and not os.path.exists(SENSOR_FAILED) \
                and STAGES.index(args.from_stage) > STAGES.index("sensor"):
            sensor_out = os.path.join(S, "vi_path")                 # resumed after a vi_path run
        sp_rep = os.path.join(sensor_out, "sensor_path.json")
        if os.path.exists(sp_rep):
            AUTO["sensor_path_min"] = json.load(open(sp_rep)).get("steps")
        analysis = os.path.join(S, "analysis_sensor.json")       # the labels again, on the new cameras
        subprocess.run([py, os.path.join(HERE, "analyze_recording.py"), "--selection", W, "--model", S, "--out", analysis],
                       cwd=ROOT, env=env, check=True)
        an = json.load(open(analysis))
        AUTO["analysis_after_sensor_path"] = {"placed_share": an["placed_share"], "labels": an["labels"],
                                              "windows": label_string(an), "route": an["route"]}
    if not sensor and an["placed"] < MIN_PLACED:
        save_auto()
        sys.exit(f"stage analyze failed: only {an['placed']} of {an['selected']} keyframes could be placed (at least {MIN_PLACED} "
                 "are needed): too little texture, too dark or too blurred; record again, slower and with more light")
    n_weak = an["labels"].get("weak", 0) + an["labels"].get("featureless", 0)
    room = min(300, args.frame_budget - an["selected"])            # densify cap within the RAM budget
    if args.no_densify or n_weak == 0 or room < 20:
        AUTO["decisions"].append("densify: no" + (" (--no_densify)" if args.no_densify else
                                                  ": no weak / featureless windows" if n_weak == 0 else
                                                  f": the frame budget is used ({an['selected']} keyframes)"))
    else:
        AUTO["decisions"].append(f"densify: yes, {n_weak} weak / featureless windows of {len(an['windows'])} get the "
                                 "video frames between their placed keyframes (R-128)")
        if STAGES.index(args.from_stage) <= STAGES.index("densify"):
            before = os.path.join(S, "sparse_predensify")
            shutil.rmtree(before, ignore_errors=True); shutil.copytree(sp0, before)
            dense = os.path.join(S, "sparse_dense")
            shutil.rmtree(dense, ignore_errors=True)
            frames_before = os.path.join(S, "frames_predensify.json")
            shutil.copy(os.path.join(W, "frames.json"), frames_before)
            if run("densify", [py, os.path.join(HERE, "densify_frames.py"), D, W, before, analysis, dense,
                               "--max_new", str(room)], soft=True):
                shutil.rmtree(sp0); shutil.copytree(dense, sp0)
                re_export("densify", sim3=not sensor)
                AUTO["densify_added"] = len(json.load(open(os.path.join(dense, "densify.json")))["added"])
            else:
                shutil.copy(frames_before, os.path.join(W, "frames.json"))      # densify adds its frames there
                warn("no extra frames could be added in the weak parts of the recording")
                AUTO["decisions"].append("densify failed: continuing without the extra frames")
    if STAGES.index(args.from_stage) <= STAGES.index("densify"):
        AUTO["cameras_confirmed"] = confirmed(S)                     # the cameras that are trained; scan_quality.py reads the file
    AUTO["decisions"].append(prior_note)
    save_auto()
if args.auto and POSE_OPT_AUTO:
    an_file = os.path.join(S, "analysis.json")
    route_ = json.load(open(an_file))["route"] if os.path.exists(an_file) else "normal SfM"
    args.pose_opt = route_ != "normal SfM"
    AUTO["recipe"].append("camera refinement during training: " + ("yes, sensor route (R-120)" if args.pose_opt else
                                                                  "no, SfM placed the recording (D-130: R-196, R-220)"))
    save_auto()
elif args.auto and args.no_pose_opt:
    AUTO["recipe"].append("no camera refinement in training (--no_pose_opt)")
if STAGES.index(args.from_stage) <= STAGES.index("export"):
    shutil.rmtree(os.path.join(S, "undist", "images"), ignore_errors=True)   # export copies what it needs
run("export", nspy + [os.path.join(HERE, "export_nerfstudio.py"), "--work", S, "--downscale", "1"])
data = "transforms.json"
if args.split and STAGES.index(args.from_stage) <= STAGES.index("export"):
    held = set(open(args.split).read().split())
    tj = json.load(open(os.path.join(S, data)))
    fp = [f["file_path"] for f in tj["frames"]]
    tj["train_filenames"] = [p for p in fp if os.path.splitext(os.path.basename(p))[0] not in held]
    tj["val_filenames"] = tj["test_filenames"] = [p for p in fp if os.path.splitext(os.path.basename(p))[0] in held]
    json.dump(tj, open(os.path.join(S, data), "w"), indent=1)
    shutil.copy(args.split, os.path.join(S, "offpath_test.txt"))
    print(f"   split: {len(tj['train_filenames'])} train / {len(tj['test_filenames'])} held out")
mono = [py, os.path.join(HERE, "mono_prior.py"), "--work", S, "--model", args.mono_model] + ([] if args.no_fp16 else ["--fp16"]) + args.prior_args.split()
run("prior", mono)
# warn when SfM placed part of the room at a different scale ("mini room", TRAINING R-066 / R-067); warning only
if STAGES.index(args.from_stage) <= STAGES.index("prior") and os.path.exists(os.path.join(S, "sparse", "0", "points3D.txt")):
    subprocess.run([py, os.path.join(HERE, "sfm_scale_check.py"), os.path.join(S, "sparse", "0"),
                    os.path.join(S, "mono_prior"), "--json", os.path.join(OUT, "sfm_scale_check.json")], cwd=ROOT, env=env)
# CPU side jobs for the priors (plane regions, camera motion) run while the GPU does the dense init
side = []
if STAGES.index(args.from_stage) <= STAGES.index("init"):
    if args.planar > 0:
        side.append(("plane_seg", subprocess.Popen([py, os.path.join(HERE, "plane_seg.py"), "--work", S], cwd=ROOT, env=env,
                                     stdout=open(os.path.join(OUT, "plane_seg.log"), "w"), stderr=subprocess.STDOUT)))
    if args.blur > 0:
        bg = ([] if args.blur_gyro in ("", "nobias") else ["--bg_json", args.blur_gyro])
        gy = (["--source", "gyro", "--gyro_calib", S, "--per_frame_exposure"] + bg) if args.blur_gyro else []  # ARCore vs gyro: 14 deg median apart on scan_009
        side.append(("blur_motion", subprocess.Popen([py, os.path.join(HERE, "blur_motion.py"), "--work", S, "--exposure", str(args.blur)]
                                     + gy + (["--per_frame_exposure"] if PER_FRAME_EXPOSURE and not gy else []), cwd=ROOT, env=env,
                                     stdout=open(os.path.join(OUT, "blur_motion.log"), "w"), stderr=subprocess.STDOUT)))
init_json = f"transforms_{args.init}.json"
# what init fell back to, for a run resumed at train
FALL_FILE = os.path.join(OUT, "init_fallbacks.json")
if STAGES.index(args.from_stage) <= STAGES.index("init"):
    if os.path.exists(FALL_FILE):
        os.remove(FALL_FILE)
elif os.path.exists(FALL_FILE):
    fall_ = json.load(open(FALL_FILE))
    init_json = fall_.get("init_json", init_json); args.planar = fall_.get("planar", args.planar); args.blur = fall_.get("blur", args.blur)
    print("resumed with init fallbacks:", fall_, flush=True)
fall = {}
if args.init == "mono":
    run("init", [py, os.path.join(HERE, "mono_init.py"), "--work", S, "--json", data, "--out_json", init_json,
                 "--every", "6", "--voxel", "0.015", "--min_views", "6"])
else:
    if not run("init", [py, os.path.join(HERE, "fast_mvs.py"), "--work", S, "--json", data, "--out_json", init_json]
               + (["--mono"] if args.init == "fmvs_mono" else []) + args.init_args.split(), soft=True):
        warn("the dense start cloud from image matching failed: it is made from the depth priors (lower detail)")
        init_json = fall["init_json"] = "transforms_mono.json"
        run("init", [py, os.path.join(HERE, "mono_init.py"), "--work", S, "--json", data, "--out_json", init_json,
                     "--every", "6", "--voxel", "0.015", "--min_views", "6"])
t_side = time.time()
for what, p_ in side:
    if p_.wait():
        print(f"{what} failed, see its log in {OUT}", flush=True)
        if what == "plane_seg":
            args.planar = fall["planar"] = 0.0
            warn("the flat-surface prior could not be computed: walls may be less flat")
        else:
            args.blur = fall["blur"] = 0.0
            warn("the motion-blur model could not be computed: the model may be less sharp")
if side:
    timing["init_wait_cpu"] = round((time.time() - t_side) / 60, 2)
if fall:
    json.dump(fall, open(FALL_FILE, "w"))
PRIOR_DIR = "mono_prior"
if args.plane_priors:
    planes_ok = os.path.join(S, "mono_prior_planes", "plane_consistency.json")
    if STAGES.index(args.from_stage) <= STAGES.index("train") and (STAGES.index(args.from_stage) <= STAGES.index("init") or not os.path.exists(planes_ok)):
        if os.path.exists(planes_ok):
            os.remove(planes_ok)
        t0_ = time.time()
        r_ = subprocess.run([py, os.path.join(HERE, "plane_consistency.py"), "--work", S, "--out", "mono_prior_planes"], cwd=ROOT, env=env,
                            stdout=open(os.path.join(OUT, "plane_consistency.log"), "w"), stderr=subprocess.STDOUT)
        timing["plane_priors"] = round((time.time() - t0_) / 60, 2)
        if r_.returncode in STOPPED:
            sys.exit(f"plane_consistency.py was stopped ({r_.returncode})")
    if os.path.exists(planes_ok):
        PRIOR_DIR = "mono_prior_planes"
        AUTO["recipe"].append("depth priors on the SfM planes (plane_consistency.py, R-198)")
    else:
        warn("the depth priors could not be put onto the room's planes: the original priors are used")
half = str(args.iters // 2)
run("train", nspy + ["-W", "ignore", os.path.join(HERE, "geo_splatfacto.py"), "--data", os.path.join(S, init_json),
              "--name", NAME, "--iters", str(args.iters), "--dash_res_steps", half, "--stop_split_at", half, "--no_eval",
              "--prior", os.path.join(S, PRIOR_DIR, f"train_{args.tag}.npz"), "--prior_dir", PRIOR_DIR,
              "--planar_lambda", str(args.planar), "--blur_exposure", str(args.blur),
              "--save_every", str(args.save_every)] + (["--pgsr"] if args.pgsr else [])
              + (["--pose_opt"] if args.pose_opt else []) + (["--stream_images"] if args.stream_images else [])
              + args.train_args.split(), log=os.path.join(OUT, "train.log"))
cfg = os.path.join(ROOT, "outputs", "v8", "splatfacto", NAME, "config.yml")
run("ply", toolpaths.ns_cmd("ns-export") + ["gaussian-splat", "--load-config", cfg, "--output-dir", OUT],
    log=os.path.join(OUT, "export.log"), extra_env={"PYTHONPATH": HERE})
shutil.rmtree(os.path.join(ROOT, "outputs", "v8", "splatfacto", NAME, "nerfstudio_models"), ignore_errors=True)
timing["total"] = round(sum(v for k, v in timing.items() if k in STAGES + ["init_wait_cpu"]), 1)
json.dump(timing, open(timing_file, "w"), indent=1)
if args.auto:
    timing["total"] = round(sum(v for k, v in timing.items() if k in STAGES + ["init_wait_cpu"]), 1)
    save_auto()
    print("auto: " + " | ".join(AUTO["decisions"]))
print(f"Done: {os.path.join(OUT, 'splat.ply')}  timing (min): {timing}")
