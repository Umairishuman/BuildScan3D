import * as THREE from "three";

export interface MeasurementRecord {
  id: string;
  name: string;
  distanceMeters: number;
  startPoint: THREE.Vector3;
  endPoint: THREE.Vector3;
  color: string;
  /** Where the camera stood and what it looked at when this was measured: the side panel returns there. */
  viewPosition?: THREE.Vector3;
  viewTarget?: THREE.Vector3;
}

/**
 * Draws measurements on top of the scene so they stay readable on a splat scan:
 *  - markers (coloured dot with a white ring) and a solid line keep a constant size on screen, whatever the distance;
 *  - everything is drawn in the transparent pass with a very high renderOrder and no depth test, because the splats
 *    are transparent too: opaque markers were drawn first and the splats then blended over them (2026-11-30);
 *  - every measurement has a label "#n · 3.42 m" at the middle of its line, numbered like the side panel;
 *  - while measuring, a ring follows the cursor and, after the first point, a line with the live distance;
 *  - `focus(id)` pulses a measurement (the viewer flies the camera to it from the side panel).
 * `update()` must be called once per rendered frame (it rescales the markers and moves the labels).
 */

const MARKER_PX = 6; // marker radius on screen, pixels
const RING_PX = 9; // white ring around it
const LINE_PX = 1.4; // half width of the line, pixels
const LINE_OUTLINE_PX = 2.6; // half width of the white line under it
const TOP_ORDER = 100000; // above the splats (Spark draws them with the default order)
const PULSE_MS = 1600;

interface Visual {
  record: MeasurementRecord;
  root: THREE.Group;
  rings: THREE.Mesh[];
  dots: THREE.Mesh[];
  line: THREE.Mesh;
  outline: THREE.Mesh;
  label: HTMLDivElement;
}

const LABEL_STYLE =
  "position:absolute;left:0;top:0;z-index:15;pointer-events:none;white-space:nowrap;padding:2px 8px;" +
  "border-radius:999px;font:600 11px/16px system-ui,sans-serif;font-variant-numeric:tabular-nums;color:#fff;" +
  "background:rgba(15,23,42,0.9);border:1px solid rgba(255,255,255,0.75);box-shadow:0 1px 4px rgba(0,0,0,0.35);";

export class MeasurementManager {
  private scene: THREE.Scene;
  private camera: THREE.Camera;
  private container: HTMLElement;
  public measurements: MeasurementRecord[] = [];
  public currentStartPoint: THREE.Vector3 | null = null;
  public isMeasureModeActive: boolean = false;

  private activeMarkersGroup: THREE.Group;
  private visuals: Visual[] = [];
  private pending: { root: THREE.Group; ring: THREE.Mesh; dot: THREE.Mesh } | null = null;
  private preview: {
    root: THREE.Group;
    ring: THREE.Mesh;
    line: THREE.Mesh;
    outline: THREE.Mesh;
    label: HTMLDivElement;
  } | null = null;
  private previewPoint: THREE.Vector3 | null = null;
  private pulseId: string | null = null;
  private pulseUntil = 0;

  private readonly sphereGeo = new THREE.SphereGeometry(1, 20, 14);
  private readonly cylGeo = new THREE.CylinderGeometry(1, 1, 1, 10, 1, false); // unit height along Y
  private readonly tmpA = new THREE.Vector3();
  private readonly tmpB = new THREE.Vector3();
  private readonly up = new THREE.Vector3(0, 1, 0);

  constructor(scene: THREE.Scene, camera: THREE.Camera, container: HTMLElement, withDemoMeasurements = true) {
    this.scene = scene;
    this.camera = camera;
    this.container = container;
    if (getComputedStyle(container).position === "static") container.style.position = "relative";

    this.activeMarkersGroup = new THREE.Group();
    this.scene.add(this.activeMarkersGroup);

    // Two sample measurements for the demo MEP scene only: on a real scan they would be fake lines at made-up spots
    // (2026-11-25, Tayyab: no placeholders on real scans)
    if (!withDemoMeasurements) return;
    this.addDefaultMeasurement(
      new THREE.Vector3(-0.71, 3.4, 0.8),
      new THREE.Vector3(0.71, 3.4, 0.8),
      "Main HVAC Duct Width",
      1.42
    );

    this.addDefaultMeasurement(
      new THREE.Vector3(0, 0, -2.5),
      new THREE.Vector3(0, 2.85, -2.5),
      "Chilled Water Pipe Header Clear Height",
      2.85
    );
  }

  private addDefaultMeasurement(p1: THREE.Vector3, p2: THREE.Vector3, name: string, overrideDistance?: number) {
    const dist = overrideDistance ?? p1.distanceTo(p2);
    const id = `meas_${Date.now()}_${Math.random().toString(36).substr(2, 4)}`;
    const record: MeasurementRecord = {
      id,
      name,
      distanceMeters: +dist.toFixed(2),
      startPoint: p1,
      endPoint: p2,
      color: "#38bdf8",
    };
    this.measurements.push(record);
    this.renderMeasurementVisuals(record);
  }

  /** The camera that renders the scene (the demo scene switches between a perspective and an orthographic one). */
  public setCamera(camera: THREE.Camera) {
    this.camera = camera;
  }

  /** Turn measuring on or off; turning it off drops a first point that was never completed. */
  public setMeasureMode(active: boolean) {
    this.isMeasureModeActive = active;
    if (!active) {
      this.cancelPending();
      this.setPreview(null);
    }
  }

  /** Forget a first point that has been placed but not completed (Esc, or measuring switched off). */
  public cancelPending() {
    this.currentStartPoint = null;
    if (this.pending) {
      this.removeObject(this.pending.root);
      this.pending = null;
    }
  }

  /** Where the next click would land (cursor hit on the scan); null hides the ring and the live line. */
  public setPreview(point: THREE.Vector3 | null) {
    this.previewPoint = point ? point.clone() : null;
  }

  public handlePointClick(point: THREE.Vector3): MeasurementRecord | null {
    if (!this.isMeasureModeActive) return null;

    if (!this.currentStartPoint) {
      // First point selected
      this.currentStartPoint = point.clone();
      const m = this.makeMarker(0x38bdf8);
      m.root.position.copy(point);
      this.activeMarkersGroup.add(m.root);
      this.pending = { root: m.root, ring: m.ring, dot: m.dot };
      return null;
    }

    // Second point selected: complete the measurement
    const p1 = this.currentStartPoint;
    const p2 = point.clone();
    const dist = p1.distanceTo(p2);
    this.cancelPending();

    const record: MeasurementRecord = {
      id: `meas_${Date.now()}`,
      name: `Dimension #${this.measurements.length + 1}`,
      distanceMeters: +dist.toFixed(2),
      startPoint: p1,
      endPoint: p2,
      color: "#38bdf8",
      viewPosition: this.camera.position.clone(),
      viewTarget: new THREE.Vector3().addVectors(p1, p2).multiplyScalar(0.5),
    };
    this.measurements.push(record);
    this.renderMeasurementVisuals(record);
    this.focus(record.id); // a short pulse shows where it landed
    return record;
  }

  /** Pulse a measurement for a moment so it is easy to find. */
  public focus(id: string) {
    this.pulseId = id;
    this.pulseUntil = performance.now() + PULSE_MS;
  }

  private overlayMaterial(color: number, opacity = 1) {
    return new THREE.MeshBasicMaterial({ color, transparent: true, opacity, depthTest: false, depthWrite: false });
  }

  private makeMarker(color: number) {
    const root = new THREE.Group();
    const ring = new THREE.Mesh(this.sphereGeo, this.overlayMaterial(0xffffff));
    const dot = new THREE.Mesh(this.sphereGeo, this.overlayMaterial(color));
    ring.renderOrder = TOP_ORDER;
    dot.renderOrder = TOP_ORDER + 1;
    root.add(ring, dot);
    return { root, ring, dot };
  }

  private makeLine(color: number) {
    const outline = new THREE.Mesh(this.cylGeo, this.overlayMaterial(0xffffff, 0.9));
    const line = new THREE.Mesh(this.cylGeo, this.overlayMaterial(color));
    outline.renderOrder = TOP_ORDER - 1;
    line.renderOrder = TOP_ORDER;
    return { line, outline };
  }

  private makeLabel(): HTMLDivElement {
    const el = document.createElement("div");
    el.style.cssText = LABEL_STYLE;
    el.style.display = "none";
    this.container.appendChild(el);
    return el;
  }

  private renderMeasurementVisuals(record: MeasurementRecord) {
    const root = new THREE.Group();
    const a = this.makeMarker(0x38bdf8);
    const b = this.makeMarker(0x38bdf8);
    a.root.position.copy(record.startPoint);
    b.root.position.copy(record.endPoint);
    const { line, outline } = this.makeLine(0x38bdf8);
    root.add(outline, line, a.root, b.root);
    this.activeMarkersGroup.add(root);
    this.visuals.push({
      record,
      root,
      rings: [a.ring, b.ring],
      dots: [a.dot, b.dot],
      line,
      outline,
      label: this.makeLabel(),
    });
  }

  /** World size of one screen pixel at a point (keeps markers and lines the same size on screen). */
  private worldPerPixel(at: THREE.Vector3): number {
    const h = this.container.clientHeight || 1;
    const cam = this.camera as THREE.PerspectiveCamera & THREE.OrthographicCamera;
    if (cam.isOrthographicCamera) return (cam.top - cam.bottom) / (cam.zoom * h);
    const d = cam.position.distanceTo(at);
    return (2 * Math.tan(THREE.MathUtils.degToRad(cam.fov) / 2) * d) / h;
  }

  /** Put a unit cylinder between two points with the given half width (pixels). */
  private placeLine(mesh: THREE.Mesh, a: THREE.Vector3, b: THREE.Vector3, halfWidthPx: number) {
    const mid = this.tmpA.addVectors(a, b).multiplyScalar(0.5);
    const dir = this.tmpB.subVectors(b, a);
    const len = dir.length();
    mesh.visible = len > 1e-6;
    if (!mesh.visible) return;
    mesh.position.copy(mid);
    mesh.quaternion.setFromUnitVectors(this.up, dir.multiplyScalar(1 / len));
    const r = this.worldPerPixel(mid) * halfWidthPx;
    mesh.scale.set(r, len, r);
  }

  private placeLabel(el: HTMLDivElement, a: THREE.Vector3, b: THREE.Vector3, text: string) {
    const mid = this.tmpA.addVectors(a, b).multiplyScalar(0.5).clone().project(this.camera);
    if (mid.z < -1 || mid.z > 1) {
      el.style.display = "none";
      return;
    }
    const w = this.container.clientWidth;
    const h = this.container.clientHeight;
    el.textContent = text;
    el.style.display = "block";
    el.style.transform = `translate(${(mid.x * 0.5 + 0.5) * w}px, ${(-mid.y * 0.5 + 0.5) * h - 14}px) translate(-50%, -100%)`;
  }

  /** Call once per rendered frame. */
  public update() {
    const now = performance.now();
    this.visuals.forEach((v, i) => {
      const pulse = v.record.id === this.pulseId && now < this.pulseUntil ? 1 + 0.5 * Math.abs(Math.sin((now / PULSE_MS) * Math.PI * 4)) : 1;
      v.rings.forEach((r) => r.scale.setScalar(this.worldPerPixel(r.parent!.position) * RING_PX * pulse));
      v.dots.forEach((d) => d.scale.setScalar(this.worldPerPixel(d.parent!.position) * MARKER_PX * pulse));
      this.placeLine(v.outline, v.record.startPoint, v.record.endPoint, LINE_OUTLINE_PX);
      this.placeLine(v.line, v.record.startPoint, v.record.endPoint, LINE_PX);
      this.placeLabel(v.label, v.record.startPoint, v.record.endPoint, `#${i + 1} · ${v.record.distanceMeters.toFixed(2)} m`);
    });
    if (this.pending) {
      this.pending.ring.scale.setScalar(this.worldPerPixel(this.pending.root.position) * RING_PX);
      this.pending.dot.scale.setScalar(this.worldPerPixel(this.pending.root.position) * MARKER_PX);
    }
    this.updatePreview();
  }

  private updatePreview() {
    const show = this.isMeasureModeActive && this.previewPoint !== null;
    if (!show) {
      if (this.preview) {
        this.preview.root.visible = false;
        this.preview.label.style.display = "none";
      }
      return;
    }
    if (!this.preview) {
      const ring = new THREE.Mesh(this.sphereGeo, this.overlayMaterial(0xffffff, 0.55));
      ring.renderOrder = TOP_ORDER;
      const { line, outline } = this.makeLine(0x38bdf8);
      (line.material as THREE.MeshBasicMaterial).opacity = 0.7;
      (outline.material as THREE.MeshBasicMaterial).opacity = 0.5;
      const root = new THREE.Group();
      root.add(outline, line, ring);
      this.activeMarkersGroup.add(root);
      this.preview = { root, ring, line, outline, label: this.makeLabel() };
    }
    const p = this.previewPoint as THREE.Vector3;
    this.preview.root.visible = true;
    this.preview.ring.position.copy(p);
    this.preview.ring.scale.setScalar(this.worldPerPixel(p) * RING_PX);
    if (this.currentStartPoint) {
      const s = this.currentStartPoint;
      this.placeLine(this.preview.outline, s, p, LINE_OUTLINE_PX);
      this.placeLine(this.preview.line, s, p, LINE_PX);
      this.placeLabel(this.preview.label, s, p, `${s.distanceTo(p).toFixed(2)} m · click to place`);
    } else {
      this.preview.line.visible = false;
      this.preview.outline.visible = false;
      this.preview.label.style.display = "none";
    }
  }

  private removeObject(obj: THREE.Object3D) {
    this.activeMarkersGroup.remove(obj);
    obj.traverse((o) => {
      if (o instanceof THREE.Mesh) (o.material as THREE.Material).dispose();
    });
  }

  private removeVisual(v: Visual) {
    this.removeObject(v.root);
    v.label.remove();
  }

  public clearAll() {
    this.measurements = [];
    this.cancelPending();
    this.visuals.forEach((v) => this.removeVisual(v));
    this.visuals = [];
  }

  public deleteMeasurement(id: string) {
    this.measurements = this.measurements.filter((m) => m.id !== id);
    this.visuals = this.visuals.filter((v) => {
      if (v.record.id !== id) return true;
      this.removeVisual(v);
      return false;
    });
  }

  /** Remove everything this manager added (labels in the page, scene objects, shared geometry). */
  public dispose() {
    this.clearAll();
    if (this.preview) {
      this.removeObject(this.preview.root);
      this.preview.label.remove();
      this.preview = null;
    }
    this.scene.remove(this.activeMarkersGroup);
    this.sphereGeo.dispose();
    this.cylGeo.dispose();
  }
}
