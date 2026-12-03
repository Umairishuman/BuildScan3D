// Does level of detail change what the measuring tool reports? (R-166; the project promises <= 5 % against tape, NFR6)
//   node scripts/viewer_lod_measure.mjs "<label>=<query>" ["<label>=<query>" ...]   (bundle: BUNDLE env, default b008_v2_sog_f00)
// For each setting: load the viewer (&stats=1), settle, put the camera at the viewer's default pose turned by 0 and 180
// degrees, switch measuring on (key M), click six fixed pairs of screen points and read the distance the viewer reports
// ("<name>: 1.23 m"). The same pairs under LoD off and under LoD settings are then compared in the printed table (cm).
// A viewer server must run on 127.0.0.1:4173 (VIEWER=... to change). Window 1600 x 900.
// Distances come from the viewer's own list of finished measurements (window.__bsDistances, ?stats=1), in metres and not
// rounded (the value on screen is rounded to 1 cm). Also printed: ms per click raycast (window.__bsPickMs).
//   AFTER_MOVE_MS=150   picking right after a camera move (R-203): instead of settling, before every pair the camera jumps to
//                       another pose, waits this long, jumps back to the measuring pose, waits this long and clicks; the LoD
//                       tree has not caught up yet. Default 0 = settle before each pose, as in R-166.
import { spawn } from "node:child_process";
import { mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

const settings = process.argv.slice(2);
const bundle = process.env.BUNDLE || "b008_v2_sog_f00";
const viewerId = process.env.VIEWER_ID || `run-${bundle}`;   // a bundle with a hand-written card in mockData.ts opens under that card id (newroom: VIEWER_ID=newroom-scan)
const BASE = process.env.VIEWER || "http://127.0.0.1:4173";
const CHROME = process.env.CHROME || "C:/Program Files/Google/Chrome/Application/chrome.exe";
const AFTER_MOVE_MS = Number(process.env.AFTER_MOVE_MS || 0);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const PAIRS = [[[500, 400], [900, 400]], [[600, 300], [1000, 500]], [[700, 350], [700, 550]], [[450, 450], [1100, 450]], [[800, 300], [800, 600]], [[550, 350], [950, 350]]];

async function one(label, query) {
  const port = 9300 + Math.floor(Math.random() * 500);
  const prof = mkdtempSync(join(tmpdir(), "vlodm-"));
  const chrome = spawn(CHROME, [`--remote-debugging-port=${port}`, `--user-data-dir=${prof}`, "--headless=new", "--window-size=1600,900",
    "--use-angle=d3d11", "--enable-gpu", "--ignore-gpu-blocklist", "--no-first-run", "about:blank"], { stdio: "ignore" });
  let ws, id = 0; const pending = new Map();
  try {
    let wsUrl;
    for (let i = 0; i < 60 && !wsUrl; i++) {
      try { wsUrl = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find((t) => t.type === "page")?.webSocketDebuggerUrl; } catch {}
      if (!wsUrl) await sleep(250);
    }
    ws = new WebSocket(wsUrl);
    await new Promise((r) => (ws.onopen = r));
    ws.onmessage = (m) => { const d = JSON.parse(m.data); if (d.id && pending.has(d.id)) { const p = pending.get(d.id); pending.delete(d.id); d.error ? p.rej(new Error(d.error.message)) : p.res(d.result); } };
    const send = (method, params = {}) => new Promise((res, rej) => { const i = ++id; pending.set(i, { res, rej }); ws.send(JSON.stringify({ id: i, method, params })); });
    const evalJs = async (expr) => (await send("Runtime.evaluate", { expression: expr, awaitPromise: true, returnByValue: true })).result?.value;
    await send("Page.enable"); await send("Runtime.enable");
    await send("Page.navigate", { url: `${BASE}/viewer/${viewerId}?${query}&stats=1` });
    const t0 = Date.now(); let ok = false;
    while ((Date.now() - t0) / 1000 < 300) {
      await sleep(300);
      const st = await evalJs(`(() => { const b = document.body?.innerText || ""; return { l: /Loading Gaussian splat scan|Loading scan…|Loading the scan…|Downloading scan…|Preparing the splats…/.test(b), c: !!document.querySelector("canvas"), h: typeof window.__bsView === "function" }; })()`);
      if (st?.c && st.h && !st.l) { ok = true; break; }
    }
    if (!ok) return { label, error: "did not load" };
    const settle = async () => {
      let last = -1, same = 0;
      for (let i = 0; i < 60 && same < 3; i++) { await sleep(500); const d = await evalJs(`window.__bsStats().drawn`); same = d === last ? same + 1 : 0; last = d; }
      await sleep(1000);
    };
    await settle();
    const pose = JSON.parse(await evalJs(`JSON.stringify(window.__bsPose())`));
    const [px, py, pz] = pose.pos; const [dx, dy, dz] = pose.dir;
    const key = async (k) => { await send("Input.dispatchKeyEvent", { type: "keyDown", key: k, ...(k.length === 1 ? { text: k } : {}) }); await send("Input.dispatchKeyEvent", { type: "keyUp", key: k }); };
    const click = async ([x, y]) => {
      await send("Input.dispatchMouseEvent", { type: "mouseMoved", x, y });
      await send("Input.dispatchMouseEvent", { type: "mousePressed", x, y, button: "left", buttons: 1, clickCount: 1 });
      await send("Input.dispatchMouseEvent", { type: "mouseReleased", x, y, button: "left", buttons: 0, clickCount: 1 });
    };
    const out = [];
    let lastN = 0;
    for (const yaw of [0, 180]) {
      const a = (yaw * Math.PI) / 180;
      const d = [dx * Math.cos(a) + dz * Math.sin(a), dy, -dx * Math.sin(a) + dz * Math.cos(a)];
      const view = (pos, dir) => evalJs(`window.__bsView(${JSON.stringify(pos)}, ${JSON.stringify([pos[0] + dir[0], pos[1] + dir[1], pos[2] + dir[2]])})`);
      await view([px, py, pz], d);
      await settle();
      await key("m");
      await sleep(400);
      for (const [p1, p2] of PAIRS) {
        if (AFTER_MOVE_MS > 0) {                  // the camera has just moved: away, back, and straight on to the clicks
          await view([px + 1.5 * d[2], py, pz - 1.5 * d[0]], [-d[2], d[1], d[0]]);
          await sleep(AFTER_MOVE_MS);
          await view([px, py, pz], d);
          await sleep(AFTER_MOVE_MS);
        }
        await click(p1); await sleep(AFTER_MOVE_MS > 0 ? 150 : 900);
        await click(p2); await sleep(AFTER_MOVE_MS > 0 ? 150 : 900);
        const dists = (await evalJs(`window.__bsDistances()`)) || [];
        out.push(dists.length > lastN ? dists[dists.length - 1] : null);      // a pair that hit nothing adds no measurement
        lastN = dists.length;
        const txt = (await evalJs(`document.body.innerText`)) || "";
        if (/Now click the second point/.test(txt)) { await key("Escape"); await sleep(300); }   // drop a stray first point
      }
      await key("m");                       // measuring off before the next pose
      await sleep(400);
    }
    const pickMs = (await evalJs(`window.__bsPickMs()`)) || [];
    return { label, distances: out, pickMs };
  } finally { try { ws?.close(); } catch {} chrome.kill(); await sleep(500); try { rmSync(prof, { recursive: true, force: true }); } catch {} }
}

const results = [];
for (const s of settings) {
  const i = s.indexOf("=");
  try { results.push(await one(s.slice(0, i), s.slice(i + 1))); } catch (e) { results.push({ label: s, error: e.message }); }
}
const ref = results[0]?.distances;
const med = (a) => (a.length ? [...a].sort((x, y) => x - y)[Math.floor(a.length / 2)] : NaN);
console.log("setting".padEnd(14), "distances in m (12 pairs: 6 at yaw 0, 6 at yaw 180)");
for (const r of results) {
  if (r.error) { console.log(r.label.padEnd(14), r.error); continue; }
  console.log(r.label.padEnd(14), r.distances.map((d) => (d == null ? "   -  " : d.toFixed(3))).join(" "));
}
if (ref) {
  console.log("");
  console.log("against the first setting (" + results[0].label + "): per-pair difference in cm, misses (pair measured by the first setting only), max |diff|, click raycast ms median / max");
  for (const r of results.slice(1)) {
    if (r.error) continue;
    const diffs = r.distances.map((d, i) => (d == null || ref[i] == null ? null : (d - ref[i]) * 100));
    const misses = r.distances.filter((d, i) => d == null && ref[i] != null).length;
    const max = Math.max(0, ...diffs.filter((x) => x != null).map(Math.abs));
    console.log(r.label.padEnd(14), diffs.map((x) => (x == null ? "  -  " : x.toFixed(1).padStart(5))).join(" "), "  misses " + misses, "  max " + max.toFixed(1) + " cm", "  pick ms " + med(r.pickMs).toFixed(0) + " / " + Math.max(...r.pickMs).toFixed(0));
  }
  console.log("(" + results[0].label + ") click raycast ms median / max: " + med(results[0].pickMs).toFixed(0) + " / " + Math.max(...results[0].pickMs).toFixed(0));
}
