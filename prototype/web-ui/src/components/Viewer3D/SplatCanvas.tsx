"use client";

import React, {
  forwardRef,
  useEffect,
  useImperativeHandle,
  useRef,
  useState,
  useSyncExternalStore,
} from "react";
import Link from "next/link";
import * as THREE from "three";
import { MeasurementManager, MeasurementRecord } from "./MeasurementTool";
import type { Canvas3DHandle, InteractionMode, ViewMode } from "./Canvas3D";
import { FIXTURE_COLORS, ScanInfo } from "./scanTypes";
import { meshLodOptions, parseLodConfig, rendererLodOptions } from "./lodConfig";
import { withFullDetail } from "./fullDetailPick";
import { BudgetController } from "./adaptiveBudget";

/**
 * Real 3D Gaussian Splatting viewer for captured scans (Spark renderer, in-browser).
 *
 * Unlike the old Python viewer (server renders every frame and streams JPEGs), splats are uploaded to
 * the GPU once and sorted in a worker, so navigation runs at display frame rate. Exposes the same
 * Canvas3DHandle as the mock-scene Canvas3D, so the viewport toolbar and measurement panel work unchanged.
 * Navigation: drag to look / slide, scroll or W/A/S/D to move (Spark's SparkControls).
 * Measurement: click two points; the ray hits the splats (metric model, distances in metres).
 *
 * Two sources: a single splat file (`splatUrl`) or a labelled scan bundle (`scanUrl`, see scanTypes.ts):
 * one splat file per semantic group (shown / hidden / tinted by class), fixture markers, and a surface
 * mesh (mesh.glb) that replaces the splats in mesh mode.
 */
interface SplatCanvasProps {
  splatUrl?: string;
  /** Folder (ending in "/") holding scan.json, the group .spz files and mesh.glb. */
  scanUrl?: string;
  /** Camera start pose in model (metric) coordinates. */
  initialPosition: [number, number, number];
  initialTarget: [number, number, number];
  viewMode: ViewMode;
  interactionMode: InteractionMode;
  isMeasureMode: boolean;
  /** Scan bundles: group keys to hide. */
  hiddenGroups?: string[];
  /** Scan bundles: tint every group by its class colour. */
  tintByClass?: boolean;
  /** Scan bundles: show the surface mesh instead of the splats. */
  showMesh?: boolean;
  /** Scan bundles: show fixture markers. */
  showFixtures?: boolean;
  onScanLoaded?: (scan: ScanInfo) => void;
  /** Scan bundles: a fixture marker was clicked (outside measure mode). */
  onFixtureClick?: (id: string) => void;
  onMeasurementsChange: (measurements: MeasurementRecord[]) => void;
  onHoverCoordinate?: (coordinate: string | null) => void;
  onOrbitChange?: (theta: number, phi: number) => void;
}

type LoadState = { phase: "loading" | "ready" | "error"; message?: string; detail?: string };
type Spark = typeof import("@sparkjsdev/spark");

/** A failed load in words a visitor can act on (HCI: say what happened and what to do); the raw error stays as detail. */
function explainLoadError(err: unknown): LoadState {
  const detail = String(err instanceof Error ? err.message : err);
  const offline = typeof navigator !== "undefined" && navigator.onLine === false;
  const message = offline
    ? "You are offline, so the scan could not be downloaded. Reconnect and try again."
    : /HTTP 404/.test(detail)
      ? "This scan's files are not on this server (it may have been moved or not published)."
      : /webgl|context/i.test(detail)
        ? "Your browser could not start 3D graphics. Close other 3D tabs or try another browser."
        : "The scan could not be loaded. Check your connection and try again.";
  return { phase: "error", message, detail };
}

const MB = 1024 * 1024;

/** Touch screens get touch wording in the controls hint. */
const COARSE = "(pointer: coarse)";
const subscribeCoarse = (cb: () => void) => {
  const mq = window.matchMedia(COARSE);
  mq.addEventListener("change", cb);
  return () => mq.removeEventListener("change", cb);
};
const isCoarse = () => window.matchMedia(COARSE).matches;

export const SplatCanvas = forwardRef<Canvas3DHandle, SplatCanvasProps>(
  function SplatCanvas(
    {
      splatUrl,
      scanUrl,
      initialPosition,
      initialTarget,
      viewMode,
      isMeasureMode,
      hiddenGroups,
      tintByClass = false,
      showMesh = false,
      showFixtures = true,
      onScanLoaded,
      onFixtureClick,
      onMeasurementsChange,
      onHoverCoordinate,
      onOrbitChange,
    },
    ref
  ) {
    const mountRef = useRef<HTMLDivElement>(null);
    const cameraRef = useRef<THREE.PerspectiveCamera | null>(null);
    const measurementRef = useRef<MeasurementManager | null>(null);
    // Scene objects that the display props switch on / off.
    const groupsRef = useRef<Map<string, { mesh: InstanceType<Spark["SplatMesh"]>; color: string }>>(new Map());
    const markersRef = useRef<THREE.Group | null>(null);
    const surfaceRef = useRef<THREE.Object3D | null>(null);
    const sceneRef = useRef<THREE.Scene | null>(null);
    const meshRequestedRef = useRef(false);
    const [load, setLoad] = useState<LoadState>({ phase: "loading" });
    const [meshLoading, setMeshLoading] = useState(false);
    const [epoch, setEpoch] = useState(0);
    // Download progress over all splat files (bytes), so a 40 MB scan does not look frozen (visibility of status).
    const [progress, setProgress] = useState<{ loaded: number; total: number } | null>(null);
    // Measuring: 1 = waiting for the first point, 2 = for the second one.
    const [measureStep, setMeasureStep] = useState<1 | 2>(1);
    // The last finished measurement, shown in the prompt (the list may be closed, e.g. on a phone).
    const [lastResult, setLastResult] = useState<string | null>(null);
    const [sizesUnverified, setSizesUnverified] = useState(false);
    // The controls hint shows until the visitor first drags / scrolls / presses a key in the view, then hides.
    const [hintVisible, setHintVisible] = useState(true);
    const coarsePointer = useSyncExternalStore(subscribeCoarse, isCoarse, () => false);

    // Props read by imperative handlers (synced after every render, never during it).
    const onMeasurementsChangeRef = useRef(onMeasurementsChange);
    const onHoverCoordinateRef = useRef(onHoverCoordinate);
    const onOrbitChangeRef = useRef(onOrbitChange);
    const onScanLoadedRef = useRef(onScanLoaded);
    const onFixtureClickRef = useRef(onFixtureClick);
    const initialRef = useRef({ initialPosition, initialTarget });
    const displayRef = useRef({ hiddenGroups, tintByClass, showMesh, showFixtures });
    useEffect(() => {
      onMeasurementsChangeRef.current = onMeasurementsChange;
      onHoverCoordinateRef.current = onHoverCoordinate;
      onOrbitChangeRef.current = onOrbitChange;
      onScanLoadedRef.current = onScanLoaded;
      onFixtureClickRef.current = onFixtureClick;
      initialRef.current = { initialPosition, initialTarget };
      displayRef.current = { hiddenGroups, tintByClass, showMesh, showFixtures };
    });

    const placeCamera = (mode: ViewMode) => {
      const camera = cameraRef.current;
      if (!camera) return;
      const { initialPosition: p, initialTarget: t } = initialRef.current;
      if (mode === "top" || mode === "2d") {
        camera.position.set(p[0], p[1] + 3.5, p[2]);
        camera.up.set(0, 0, -1);
        camera.lookAt(p[0], p[1] - 1, p[2]);
        camera.up.set(0, 1, 0);
      } else {
        camera.position.set(p[0], p[1], p[2]);
        camera.lookAt(t[0], t[1], t[2]);
      }
    };

    const dolly = (metres: number) => {
      const camera = cameraRef.current;
      if (!camera) return;
      const dir = new THREE.Vector3();
      camera.getWorldDirection(dir);
      camera.position.addScaledVector(dir, metres);
    };

    /** Look at a point from 1.6 m away, from the side of the scan's start position (inside the room). */
    const flyTo = (point: [number, number, number]) => {
      const camera = cameraRef.current;
      if (!camera) return;
      const target = new THREE.Vector3(...point);
      const start = new THREE.Vector3(...initialRef.current.initialPosition);
      const away = new THREE.Vector3(start.x - target.x, 0, start.z - target.z);
      if (away.lengthSq() < 1e-6) away.set(0, 0, 1);
      away.normalize().multiplyScalar(1.6);
      camera.position.set(target.x + away.x, Math.max(target.y, start.y - 0.3), target.z + away.z);
      camera.lookAt(target);
    };

    /** Return to where a measurement was made (older records without it: look at it from the room side). */
    const focusMeasurement = (id: string) => {
      const camera = cameraRef.current;
      const manager = measurementRef.current;
      const m = manager?.measurements.find((x) => x.id === id);
      if (!camera || !manager || !m) return;
      if (m.viewPosition && m.viewTarget) {            // the vantage point it was measured from
        camera.position.copy(m.viewPosition);
        camera.lookAt(m.viewTarget);
        manager.focus(id);
        return;
      }
      const a = m.startPoint, b = m.endPoint;
      const mid = new THREE.Vector3().addVectors(a, b).multiplyScalar(0.5);
      const seg = new THREE.Vector3().subVectors(b, a);
      seg.y = 0;
      if (seg.lengthSq() < 1e-6) seg.set(1, 0, 0);
      seg.normalize();
      const n = new THREE.Vector3(-seg.z, 0, seg.x);        // horizontal, across the line
      const start = new THREE.Vector3(...initialRef.current.initialPosition);
      if (n.dot(new THREE.Vector3(start.x - mid.x, 0, start.z - mid.z)) < 0) n.negate();   // the side the room is on
      const dist = Math.max(1.5, a.distanceTo(b) * 0.9 + 0.6);
      camera.position.set(mid.x + n.x * dist, mid.y, mid.z + n.z * dist);
      camera.lookAt(mid);
      manager.focus(id);
    };

    useImperativeHandle(
      ref,
      () => ({
        zoomIn: () => dolly(0.5),
        zoomOut: () => dolly(-0.5),
        resetView: () => placeCamera("3d"),
        fitToScreen: () => placeCamera("3d"),
        flyTo,
        focusMeasurement,
        deleteMeasurement: (id: string) => {
          const m = measurementRef.current;
          if (!m) return;
          m.deleteMeasurement(id);
          onMeasurementsChangeRef.current([...m.measurements]);
        },
        clearMeasurements: () => {
          const m = measurementRef.current;
          if (!m) return;
          m.clearAll();
          onMeasurementsChangeRef.current([...m.measurements]);
        },
      }),
      // Helpers only read refs, so the handle can stay stable.
      []
    );

    /** Apply group visibility / tint, mesh mode and markers to the loaded scene objects. */
    const applyDisplay = () => {
      const { hiddenGroups: hidden, tintByClass: tint, showMesh: mesh, showFixtures: fixtures } = displayRef.current;
      const meshShown = Boolean(mesh && surfaceRef.current);
      groupsRef.current.forEach(({ mesh: g, color }, key) => {
        g.visible = !meshShown && !(hidden ?? []).includes(key);
        g.recolor = tint ? new THREE.Color(color) : new THREE.Color(1, 1, 1);
      });
      if (surfaceRef.current) surfaceRef.current.visible = meshShown;
      if (markersRef.current) markersRef.current.visible = Boolean(fixtures);
    };

    useEffect(() => {
      const container = mountRef.current;
      if (!container) return;
      let disposed = false;
      let frameId = 0;
      const cleanups: Array<() => void> = [];
      const groups = groupsRef.current;

      const scene = new THREE.Scene();
      scene.background = new THREE.Color(0xeef3f9);
      sceneRef.current = scene;
      const camera = new THREE.PerspectiveCamera(60, container.clientWidth / container.clientHeight, 0.05, 200);
      cameraRef.current = camera;
      placeCamera("3d");

      // Spark recommends antialias off (splats are already smooth) and handles sorting itself. Pixel ratio capped at
      // 1.5: splat cost grows with the pixel count (2x = 4x the pixels on high-DPI screens).
      const renderer = new THREE.WebGLRenderer({ antialias: false, powerPreference: "high-performance" });
      renderer.setPixelRatio(parseLodConfig(window.location.search).ratio ?? Math.min(window.devicePixelRatio, 1.5));
      renderer.setSize(container.clientWidth, container.clientHeight);
      container.innerHTML = "";
      container.appendChild(renderer.domElement);
      cleanups.push(() => renderer.dispose());
      // The browser drops the WebGL context when graphics memory runs out (heavy scans, other tabs): the view went
      // blank or "refreshed". Say so, and rebuild the scene when the context comes back.
      const onLost = (e: Event) => {
        e.preventDefault();
        if (!disposed) setLoad({ phase: "loading", message: "Graphics memory ran out; reloading the scan…" });
      };
      const onRestored = () => !disposed && setEpoch((n) => n + 1);
      renderer.domElement.addEventListener("webglcontextlost", onLost);
      renderer.domElement.addEventListener("webglcontextrestored", onRestored);
      cleanups.push(() => {
        renderer.domElement.removeEventListener("webglcontextlost", onLost);
        renderer.domElement.removeEventListener("webglcontextrestored", onRestored);
      });

      const measurement = new MeasurementManager(scene, camera, container, false);
      measurementRef.current = measurement;
      onMeasurementsChangeRef.current([...measurement.measurements]);

      // Bytes downloaded per splat file, summed into the progress line at most ~5 times a second.
      const bytes = new Map<string, { loaded: number; total: number }>();
      let lastProgress = 0;
      const onProgressOf = (key: string) => (e: ProgressEvent) => {
        bytes.set(key, { loaded: e.loaded, total: e.lengthComputable ? e.total : 0 });
        const now = performance.now();
        if (disposed || now - lastProgress < 200) return;
        lastProgress = now;
        let loaded = 0, total = 0;
        bytes.forEach((b) => { loaded += b.loaded; total += b.total; });
        setProgress({ loaded, total });
      };

      (async () => {
        try {
          const spark = await import("@sparkjsdev/spark");
          if (disposed) return;
          // Level of detail is opt-in (?lod=on, see lodConfig.ts) until its effect is measured; without it nothing changes.
          const lodCfg = parseLodConfig(window.location.search);
          const lodMeshOpts = lodCfg.mode === "off" ? {} : meshLodOptions(lodCfg);
          // LoD costs load time (Spark builds the tree in the browser, R-166): auto uses it only on scans big enough to need it.
          let lodActive = lodCfg.mode !== "off" && lodCfg.mode !== "auto";
          // ?lod=auto: the level of detail follows the frame times of moving frames (adaptiveBudget.ts); phones start lower.
          // Knob "scale" (default): the smallest splat size in pixels, level = 1 / size; knob "count": the splat budget.
          const byScale = lodCfg.knob === "scale";
          const timing = lodCfg.windowMs !== undefined ? { windowMs: lodCfg.windowMs } : {};   // ?lodWindowMs= (R-201)
          const budget =
            lodCfg.mode !== "auto"
              ? null
              : byScale
                ? new BudgetController(isCoarse() ? 1 / 3 : 1 / 1.5, { min: 1 / 6, max: 1, ...timing })
                : new BudgetController(lodCfg.count ?? (isCoarse() ? 500_000 : 1_500_000), timing);
          // second knob of auto: the render resolution, lowered only when the splat detail is at its minimum (R-166: on a
          // weak GPU the per-pixel cost dominates), restored before the detail grows again
          const res = lodCfg.mode === "auto" && lodCfg.res ? new BudgetController(1, { min: 0.5, max: 1, grow: 1.1, ceilingFraction: 0.9, ...timing }) : null;
          const basePixelRatio = renderer.getPixelRatio();
          const sparkRenderer = new spark.SparkRenderer({
            renderer,
            ...rendererLodOptions(lodCfg),
            ...(budget
              ? byScale
                ? { lodSplatCount: lodCfg.count ?? (isCoarse() ? 1_000_000 : 3_000_000), lodRenderScale: 1 / budget.count }
                : { lodSplatCount: budget.count }
              : {}),
          });
          scene.add(sparkRenderer);
          const pickTargets: THREE.Object3D[] = [];
          const ready: Promise<unknown>[] = [];
          let totalSplats = 0;   // splats in the files (scan.json), for the ?stats=1 readout: with LoD a mesh reports only what it draws
          if (scanUrl) {
            const res = await fetch(`${scanUrl}scan.json`);
            if (!res.ok) throw new Error(`scan.json: HTTP ${res.status}`);
            const scan: ScanInfo = await res.json();
            if (disposed) return;
            setSizesUnverified(scan.scale_verified === false);
            totalSplats = scan.groups.reduce((n, g) => n + g.splats, 0);
            if (lodCfg.mode === "auto") lodActive = totalSplats >= lodCfg.minSplats;
            for (const g of scan.groups) {
              // a .rad file already holds the LoD tree (Spark's build-lod, R-202): nothing is built in the browser, so no `lod` flag
              const prebuilt = /\.rad$/i.test(g.url);
              const mesh = new spark.SplatMesh({ url: `${scanUrl}${g.url}`, raycastable: true, onProgress: onProgressOf(g.key), ...(lodActive && !prebuilt ? lodMeshOpts : {}) });
              scene.add(mesh);
              groups.set(g.key, { mesh, color: g.color });
              pickTargets.push(mesh);
              ready.push(mesh.initialized);
            }
            const markers = new THREE.Group();
            for (const f of scan.fixtures) {
              const dot = new THREE.Mesh(
                new THREE.SphereGeometry(0.045, 16, 12),
                new THREE.MeshBasicMaterial({ color: FIXTURE_COLORS[f.cls] ?? "#ffffff" })
              );
              dot.position.set(...f.position);
              dot.userData.fixtureId = f.id;
              markers.add(dot);
            }
            scene.add(markers);
            markersRef.current = markers;
            onScanLoadedRef.current?.(scan);
          } else if (splatUrl) {
            const splat = new spark.SplatMesh({ url: splatUrl, raycastable: true, onProgress: onProgressOf("all"), ...(lodActive ? lodMeshOpts : {}) });
            scene.add(splat);
            groups.set("all", { mesh: splat, color: "#ffffff" });
            pickTargets.push(splat);
            ready.push(splat.initialized);
          }
          applyDisplay();
          const controls = new spark.SparkControls({ canvas: renderer.domElement });

          const raycaster = new THREE.Raycaster();
          const ndc = new THREE.Vector2();
          const toNdc = (e: MouseEvent) => {
            const r = container.getBoundingClientRect();
            ndc.set(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1);
          };
          // `full`: a measuring click picks from the full-detail splats under LoD (fullDetailPick.ts, R-203), so the distance equals
          // LoD off; hover stays on the drawn splats (the full raycast takes 150 - 290 ms on the main thread, too slow to run at rest)
          const hitPoint = (full = false): THREE.Vector3 | null => {
            raycaster.setFromCamera(ndc, camera);
            const surface = surfaceRef.current;
            const targets = surface?.visible ? [surface] : pickTargets.filter((o) => o.visible);
            const hits = full ? withFullDetail(targets, () => raycaster.intersectObjects(targets, true)) : raycaster.intersectObjects(targets, true);
            return hits.length > 0 ? hits[0].point : null;
          };

          const pickMs: number[] = [];   // duration of each measuring click's raycast, for ?stats=1 (window.__bsPickMs)
          // Click (not drag) while measuring -> measurement point on the splat surface;
          // otherwise a click on a fixture marker selects that fixture (its size card in the Scan Layers panel).
          let down = { x: 0, y: 0 };
          const onDown = (e: MouseEvent) => (down = { x: e.clientX, y: e.clientY });
          const onUp = (e: MouseEvent) => {
            if (e.button !== 0) return;
            if (Math.abs(e.clientX - down.x) + Math.abs(e.clientY - down.y) > 5) return;
            toNdc(e);
            if (!measurement.isMeasureModeActive) {
              const markers = markersRef.current;
              if (!markers?.visible || !onFixtureClickRef.current) return;
              raycaster.setFromCamera(ndc, camera);
              const hit = raycaster.intersectObjects(markers.children, false)[0];
              if (hit) onFixtureClickRef.current(hit.object.userData.fixtureId as string);
              return;
            }
            const t0 = performance.now();
            const p = hitPoint(true);
            pickMs.push(performance.now() - t0);
            if (p) {
              const done = measurement.handlePointClick(p);
              onMeasurementsChangeRef.current([...measurement.measurements]);
              setMeasureStep(measurement.currentStartPoint ? 2 : 1);
              if (done) setLastResult(`${done.name}: ${done.distanceMeters.toFixed(2)} m`);
            }
          };
          // The first drag / scroll / key in the view hides the controls hint (it has done its job).
          const hideHint = () => setHintVisible(false);
          container.addEventListener("pointerdown", hideHint, { once: true });
          container.addEventListener("wheel", hideHint, { once: true, passive: true });
          window.addEventListener("keydown", hideHint, { once: true });
          cleanups.push(() => {
            container.removeEventListener("pointerdown", hideHint);
            container.removeEventListener("wheel", hideHint);
            window.removeEventListener("keydown", hideHint);
          });
          // Hover XYZ readout. A splat raycast walks every splat on the main thread (150 - 290 ms on 1.8 - 2.5 M
          // splats, 2026-11-26 measurement): it ran every 120 ms while moving or dragging and froze the view. Now it
          // runs once, 250 ms after the mouse comes to rest with no button pressed; moving clears the readout.
          let hoverTimer = 0;
          let shown = false;
          const clearHover = () => {
            window.clearTimeout(hoverTimer);
            if (shown) {
              shown = false;
              onHoverCoordinateRef.current?.(null);
            }
          };
          const onMove = (e: MouseEvent) => {
            clearHover();
            const measuring = measurement.isMeasureModeActive;
            if (measuring) measurement.setPreview(null);      // moving: no ring at an old place, no raycast
            if (e.buttons !== 0 || (!onHoverCoordinateRef.current && !measuring)) return;
            const x = e.clientX, y = e.clientY;
            // at rest: the readout, and while measuring the ring and live distance (sooner, they guide the click)
            hoverTimer = window.setTimeout(() => {
              toNdc({ clientX: x, clientY: y } as MouseEvent);
              const p = hitPoint();
              shown = Boolean(p);
              if (measurement.isMeasureModeActive) measurement.setPreview(p);
              onHoverCoordinateRef.current?.(
                p ? `X: ${p.x >= 0 ? "+" : ""}${p.x.toFixed(2)}m  Y: ${p.y.toFixed(2)}m  Z: ${p.z >= 0 ? "+" : ""}${p.z.toFixed(2)}m` : null
              );
            }, measuring ? 120 : 250);
          };
          const onLeave = () => {
            clearHover();
            measurement.setPreview(null);
          };
          // Esc backs out one step: first it drops a first point placed by mistake; only when there is none does it
          // reach the page, which stops measuring. Capture phase, so it runs before the page's own Esc handler.
          const onKey = (e: KeyboardEvent) => {
            if (e.key !== "Escape" || !measurement.isMeasureModeActive || !measurement.currentStartPoint) return;
            measurement.cancelPending();
            setMeasureStep(1);
            e.preventDefault();
            e.stopPropagation();
          };
          window.addEventListener("keydown", onKey, true);
          container.addEventListener("mousedown", onDown);
          container.addEventListener("mouseup", onUp);
          container.addEventListener("mousemove", onMove);
          container.addEventListener("mouseleave", onLeave);
          cleanups.push(() => {
            window.clearTimeout(hoverTimer);
            container.removeEventListener("mousedown", onDown);
            container.removeEventListener("mouseup", onUp);
            container.removeEventListener("mousemove", onMove);
            container.removeEventListener("mouseleave", onLeave);
            window.removeEventListener("keydown", onKey, true);
            measurement.dispose();
            groups.forEach(({ mesh }) => {
              scene.remove(mesh);
              mesh.dispose();
            });
            groups.clear();
          });

          Promise.all(ready)
            .then(() => !disposed && setLoad({ phase: "ready" }))
            .catch((err: unknown) => !disposed && setLoad(explainLoadError(err)));

          // The axis gizmo's angles go to React state: at most ~10 times a second and only after a visible change,
          // otherwise every camera frame re-rendered the whole viewer page.
          const dir = new THREE.Vector3();
          let lastOrbit = 0, lastTheta = NaN, lastPhi = NaN;
          const prevPos = new THREE.Vector3(), prevQuat = new THREE.Quaternion();
          let prevT = performance.now();

          // ?stats=1: frame time and splats drawn, as a small readout and as window.__bsStats() (for measuring, lodConfig.ts).
          let frameStats: { frames: number[]; total: () => number; last: number } | null = null;
          if (lodCfg.stats) {
            const frames: number[] = [];
            const total = () => {
              let n = 0;
              groups.forEach(({ mesh }) => (n += mesh.numSplats ?? 0));
              return totalSplats || n;
            };
            frameStats = { frames, total, last: 0 };
            const box = document.createElement("div");
            box.setAttribute("aria-hidden", "true");
            box.style.cssText = "position:absolute;left:8px;bottom:8px;z-index:40;padding:3px 8px;border-radius:8px;background:rgba(15,23,42,.8);color:#fff;font:11px/1.3 monospace;pointer-events:none;white-space:pre";
            container.appendChild(box);
            const snapshot = () => {
              const recent = frames.slice(-120).sort((a, b) => a - b);
              const med = recent.length ? recent[Math.floor(recent.length / 2)] : 0;
              return { lod: lodCfg.mode + (lodCfg.mode === "auto" && !lodActive ? " (LoD off: small scan)" : ""), total: total(), resolution: res ? Number(res.count.toFixed(2)) : null, drawn: sparkRenderer.activeSplats, budget: budget ? (byScale ? Number((1 / budget.count).toFixed(2)) : Math.round(budget.count)) : null, medianMs: med, frames: frames.length };
            };
            (window as unknown as { __bsStats?: () => unknown; __bsFrames?: number[] }).__bsStats = snapshot;
            (window as unknown as { __bsFrames?: number[] }).__bsFrames = frames;
            // measuring checks (scripts/viewer_lod_measure.mjs): distances (m) of the finished measurements, ms per click raycast
            const wm = window as unknown as { __bsDistances?: () => number[]; __bsPickMs?: () => number[] };
            wm.__bsDistances = () => measurement.measurements.map((m) => m.startPoint.distanceTo(m.endPoint));   // unrounded (the record's own value is rounded to 1 cm)
            wm.__bsPickMs = () => pickMs.slice();
            // fixed camera poses for image comparisons (scripts/viewer_lod_quality.mjs)
            const w = window as unknown as { __bsView?: unknown; __bsPose?: unknown };
            w.__bsView = (a: number[], b: number[]) => {
              camera.position.set(a[0], a[1], a[2]);
              camera.lookAt(b[0], b[1], b[2]);
            };
            w.__bsPose = () => {
              const d = new THREE.Vector3();
              camera.getWorldDirection(d);
              return { pos: camera.position.toArray(), dir: d.toArray() };
            };
            const timer = window.setInterval(() => {
              const s = snapshot();
              box.textContent = `LoD ${s.lod}${s.budget ? ` (${byScale ? "min splat px" : "budget"} ${s.budget.toLocaleString()})` : ""}\ndrawn ${s.drawn.toLocaleString()} of ${s.total.toLocaleString()}\nframe ${s.medianMs.toFixed(1)} ms`;
            }, 500);
            cleanups.push(() => {
              window.clearInterval(timer);
              box.remove();
              delete (window as unknown as { __bsStats?: unknown }).__bsStats;
              delete (window as unknown as { __bsFrames?: unknown }).__bsFrames;
              delete (window as unknown as { __bsDistances?: unknown }).__bsDistances;
              delete (window as unknown as { __bsPickMs?: unknown }).__bsPickMs;
              delete (window as unknown as { __bsView?: unknown }).__bsView;
              delete (window as unknown as { __bsPose?: unknown }).__bsPose;
            });
          }
          const animate = () => {
            frameId = requestAnimationFrame(animate);
            controls.update(camera);
            measurement.update();
            const now = performance.now();
            const detail = budget && lodActive ? budget : null;
            if (detail || res) {
              // moving = the camera changed since the last frame; only those frames say how heavy the splat load is
              const moved = camera.position.distanceToSquared(prevPos) > 1e-8 || 1 - Math.abs(camera.quaternion.dot(prevQuat)) > 1e-9;
              prevPos.copy(camera.position);
              prevQuat.copy(camera.quaternion);
              const dt = now - prevT;
              prevT = now;
              // resolution is restored before the detail grows, and cut only when the detail is already at its minimum
              const resReduced = res !== null && !res.atMax;
              const next = detail && !resReduced ? detail.frame(dt, moved) : null;
              const nextRes = res && (!detail || detail.atMin || resReduced) ? res.frame(dt, moved) : null;
              if (nextRes !== null) {
                renderer.setPixelRatio(basePixelRatio * nextRes);
                renderer.setSize(container.clientWidth, container.clientHeight);
              }
              if (next !== null) {
                if (byScale) sparkRenderer.lodRenderScale = 1 / next;
                else sparkRenderer.lodSplatCount = Math.round(next);
              }
            }
            if (now - lastOrbit > 100) {
              camera.getWorldDirection(dir);
              const theta = Math.atan2(dir.x, dir.z), phi = Math.acos(THREE.MathUtils.clamp(-dir.y, -1, 1));
              if (!(Math.abs(theta - lastTheta) < 0.02 && Math.abs(phi - lastPhi) < 0.02)) {
                lastTheta = theta; lastPhi = phi; lastOrbit = now;
                onOrbitChangeRef.current?.(theta, phi);
              }
            }
            if (frameStats) {
              if (frameStats.last) frameStats.frames.push(now - frameStats.last);
              frameStats.last = now;
              if (frameStats.frames.length > 4000) frameStats.frames.splice(0, 2000);
            }
            renderer.render(scene, camera);
          };
          animate();
        } catch (err) {
          if (!disposed) setLoad(explainLoadError(err));
        }
      })();

      const resize = new ResizeObserver(() => {
        const w = container.clientWidth, h = container.clientHeight;
        if (w === 0 || h === 0) return;
        camera.aspect = w / h;
        camera.updateProjectionMatrix();
        renderer.setSize(w, h);
      });
      resize.observe(container);

      return () => {
        disposed = true;
        sceneRef.current = null;
        markersRef.current = null;
        surfaceRef.current = null;
        meshRequestedRef.current = false;
        cancelAnimationFrame(frameId);
        resize.disconnect();
        cleanups.forEach((fn) => fn());
      };
      // Mount once per source (and again after a lost WebGL context); camera placement helpers only read refs.
    }, [splatUrl, scanUrl, epoch]);

    // The surface mesh (~8 MB) is loaded the first time mesh mode is switched on.
    useEffect(() => {
      const scene = sceneRef.current;
      if (!showMesh || !scanUrl || !scene || meshRequestedRef.current) {
        applyDisplay();
        return;
      }
      meshRequestedRef.current = true;
      (async () => {
        const { GLTFLoader } = await import("three/examples/jsm/loaders/GLTFLoader.js");
        setMeshLoading(true);
        const gltf = await new GLTFLoader().loadAsync(`${scanUrl}mesh.glb`);
        if (sceneRef.current !== scene) return;               // the scan was unmounted meanwhile
        // Vertex colours come from the photos (already shaded): draw them unlit.
        gltf.scene.traverse((o) => {
          if (o instanceof THREE.Mesh) o.material = new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.DoubleSide });
        });
        surfaceRef.current = gltf.scene;
        scene.add(gltf.scene);
        applyDisplay();
        setMeshLoading(false);
      })().catch(() => setMeshLoading(false));
      // applyDisplay only reads refs.
    }, [showMesh, scanUrl]);

    useEffect(() => {
      applyDisplay();
      // applyDisplay only reads refs (synced above).
    }, [hiddenGroups, tintByClass, showFixtures]);

    useEffect(() => {
      if (measurementRef.current) measurementRef.current.setMeasureMode(isMeasureMode);
    }, [isMeasureMode]);
    // Each new measuring session starts at the first point (state adjusted during render, React's pattern for this).
    const [measureFor, setMeasureFor] = useState(isMeasureMode);
    if (measureFor !== isMeasureMode) {
      setMeasureFor(isMeasureMode);
      setMeasureStep(1);
      setLastResult(null);
    }

    useEffect(() => {
      placeCamera(viewMode);
    }, [viewMode]);

    const retry = () => {
      setLoad({ phase: "loading" });
      setProgress(null);
      setEpoch((n) => n + 1);
    };
    const pct = progress && progress.total > 0 ? Math.min(100, Math.round((100 * progress.loaded) / progress.total)) : null;
    const loadingText =
      meshLoading
        ? "Loading surface mesh…"
        : load.message ??
          (progress && progress.loaded > 0
            ? pct !== null && pct < 100
              ? `Downloading scan… ${(progress.loaded / MB).toFixed(1)} of ${(progress.total / MB).toFixed(1)} MB`
              : "Preparing the splats…"
            : "Loading the scan…");

    return (
      <div className="relative w-full h-full select-none overflow-hidden bg-[#eef3f9]">
        <div
          ref={mountRef}
          role="application"
          aria-label="3D scan view. Drag to look around, scroll or W A S D keys to move, E and Q to go up and down."
          className={`w-full h-full ${isMeasureMode ? "cursor-crosshair" : "cursor-grab active:cursor-grabbing"}`}
        />
        {load.phase === "error" ? (
          <div className="absolute inset-0 z-30 flex items-center justify-center p-4">
            <div role="alert" className="max-w-sm w-full p-5 rounded-2xl bg-white border border-[#e2e8f0] shadow-xl text-center">
              <h2 className="text-sm font-bold text-[#0f172a]">Could not open this scan</h2>
              <p className="mt-1.5 text-[13px] leading-relaxed text-[#475569]">{load.message}</p>
              <div className="mt-4 flex items-center justify-center gap-2">
                <button
                  onClick={retry}
                  className="px-4 h-10 rounded-xl bg-[#2563eb] text-white text-[13px] font-bold hover:bg-[#1d4ed8] cursor-pointer"
                >
                  Try again
                </button>
                <Link
                  href="/projects"
                  className="px-4 h-10 inline-flex items-center rounded-xl border border-[#e2e8f0] text-[13px] font-bold text-[#0f172a] hover:bg-slate-50"
                >
                  All projects
                </Link>
              </div>
              {load.detail && (
                <details className="mt-3 text-left">
                  <summary className="text-[11px] font-semibold text-[#64748b] cursor-pointer">Technical details</summary>
                  <p className="mt-1 text-[11px] font-mono text-[#64748b] break-all">{load.detail}</p>
                </details>
              )}
            </div>
          </div>
        ) : (
          (load.phase !== "ready" || meshLoading) && (
            <div className="absolute inset-0 z-10 flex items-center justify-center pointer-events-none">
              <div
                role="status"
                aria-live="polite"
                className="w-[min(320px,calc(100vw-2rem))] px-4 py-2.5 rounded-2xl bg-white border border-[#e2e8f0] shadow text-[12px] font-semibold text-[#0f172a]"
              >
                <div className="flex items-center gap-2">
                  <span className="w-3.5 h-3.5 shrink-0 rounded-full border-2 border-[#bfdbfe] border-t-[#2563eb] animate-spin motion-reduce:animate-none" />
                  <span className="truncate">{loadingText}</span>
                </div>
                {pct !== null && !meshLoading && !load.message && (
                  <div className="mt-2 h-1.5 rounded-full bg-[#e2e8f0] overflow-hidden" aria-hidden="true">
                    <div className="h-full bg-[#2563eb] transition-[width] duration-200" style={{ width: `${pct}%` }} />
                  </div>
                )}
              </div>
            </div>
          )
        )}
        {isMeasureMode && (
          <div
            role="status"
            aria-live="polite"
            className="absolute bottom-20 sm:bottom-auto sm:top-4 left-1/2 -translate-x-1/2 z-20 max-w-[calc(100vw-2rem)] px-4 py-2 rounded-full bg-[#2563eb] text-white shadow-lg text-[12px] font-bold pointer-events-none text-center"
          >
            {measureStep === 2
              ? "Now click the second point"
              : lastResult
                ? `${lastResult} · click a new first point`
                : "Measuring: click the first point on the scan"}
            {sizesUnverified && <span className="text-amber-200"> · sizes of this scan are not verified</span>}
            <span className="hidden sm:inline font-medium opacity-80"> · {measureStep === 2 ? "Esc drops the first point" : "Esc to stop"}</span>
          </div>
        )}
        {hintVisible && load.phase === "ready" && (
          <div className="absolute bottom-16 left-1/2 -translate-x-1/2 z-10 max-w-[calc(100vw-2rem)] px-3 py-1 rounded-full bg-white/90 border border-[#e2e8f0] text-[11px] text-[#475569] pointer-events-none text-center">
            {coarsePointer
              ? "Drag to look · Pinch or two fingers to move"
              : "Drag to look · Scroll or W/A/S/D to move · E/Q up/down · ? for all keys"}
          </div>
        )}
      </div>
    );
  }
);
