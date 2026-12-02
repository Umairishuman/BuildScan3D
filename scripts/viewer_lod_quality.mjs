// Same-camera screenshots of one scan under several level-of-detail settings (R-166), for an image difference against LoD off.
//   node scripts/viewer_lod_quality.mjs <outDir> <bundle> "<label>=<query>" ["<label>=<query>" ...]
//   e.g. node scripts/viewer_lod_quality.mjs out b008_v2_sog_f00 "off=lod=off" "c500k=lod=on&lodCount=500000"
// A viewer server must run on 127.0.0.1:4173 (VIEWER=... to change). For each setting: load the viewer with &stats=1,
// wait until the splats drawn stop changing, then for six poses derived from the viewer's default camera (four turns
// of 90 degrees on the spot, and 1.5 m forward and backward) set the camera, wait for the LoD to settle, and write a
// PNG (<bundle>_<label>_<n>.png) plus <bundle>_<label>.json with the splats drawn per pose. Window 1600 x 900.
import { spawn } from "node:child_process";
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

const [outDir, bundle, ...settings] = process.argv.slice(2);
const BASE = process.env.VIEWER || "http://127.0.0.1:4173";
const CHROME = process.env.CHROME || "C:/Program Files/Google/Chrome/Application/chrome.exe";
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
mkdirSync(outDir, { recursive: true });

async function one(label, query) {
  const port = 9300 + Math.floor(Math.random() * 500);
  const prof = mkdtempSync(join(tmpdir(), "vlodq-"));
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
    await send("Page.navigate", { url: `${BASE}/viewer/run-${bundle}?${query}&stats=1` });
    const t0 = Date.now(); let ok = false;
    while ((Date.now() - t0) / 1000 < 300) {
      await sleep(300);
      const st = await evalJs(`(() => { const b = document.body?.innerText || ""; return { l: /Loading Gaussian splat scan|Loading scan…|Loading the scan…|Downloading scan…|Preparing the splats…/.test(b), c: !!document.querySelector("canvas"), h: typeof window.__bsView === "function" }; })()`);
      if (st?.c && st.h && !st.l) { ok = true; break; }
    }
    if (!ok) { console.log(label, "did not load"); return; }
    const settle = async () => {   // until the splats drawn are the same for three polls, then one more second
      let last = -1, same = 0;
      for (let i = 0; i < 60 && same < 3; i++) {
        await sleep(500);
        const d = await evalJs(`window.__bsStats().drawn`);
        same = d === last ? same + 1 : 0; last = d;
      }
      await sleep(1000);
      return last;
    };
    await settle();
    const pose = await evalJs(`JSON.stringify(window.__bsPose())`).then(JSON.parse);
    const [px, py, pz] = pose.pos; const [dx, dy, dz] = pose.dir;
    const turn = (deg) => { const a = (deg * Math.PI) / 180; return [dx * Math.cos(a) + dz * Math.sin(a), dy, -dx * Math.sin(a) + dz * Math.cos(a)]; };
    const views = [
      { name: "yaw0", pos: [px, py, pz], d: turn(0) }, { name: "yaw90", pos: [px, py, pz], d: turn(90) },
      { name: "yaw180", pos: [px, py, pz], d: turn(180) }, { name: "yaw270", pos: [px, py, pz], d: turn(270) },
      { name: "fwd1.5", pos: [px + dx * 1.5, py, pz + dz * 1.5], d: turn(0) }, { name: "back1.5", pos: [px - dx * 1.5, py, pz - dz * 1.5], d: turn(0) },
    ];
    const report = { label, query, views: [] };
    let n = 0;
    for (const v of views) {
      await evalJs(`window.__bsView(${JSON.stringify(v.pos)}, ${JSON.stringify(v.pos.map((x, i) => x + v.d[i]))})`);
      const drawn = await settle();
      const shot = await send("Page.captureScreenshot", { format: "png" });
      writeFileSync(join(outDir, `${bundle}_${label}_${n}.png`), Buffer.from(shot.data, "base64"));
      report.views.push({ n, name: v.name, drawn });
      n++;
    }
    writeFileSync(join(outDir, `${bundle}_${label}.json`), JSON.stringify(report, null, 1));
    console.log(label, "ok", report.views.map((v) => v.drawn).join(" "));
  } finally { try { ws?.close(); } catch {} chrome.kill(); await sleep(500); try { rmSync(prof, { recursive: true, force: true }); } catch {} }
}
for (const s of settings) {
  const i = s.indexOf("=");
  try { await one(s.slice(0, i), s.slice(i + 1)); } catch (e) { console.log(s, "ERROR", e.message); }
}
