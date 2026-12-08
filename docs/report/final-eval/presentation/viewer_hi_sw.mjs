// UI-free renders of published scans for the presentation slides (headless Chrome, software WebGL).
//   VIEWER=https://build-scan-3d.vercel.app W=2384 H=1255 node viewer_hi_sw.mjs <outDir> <bundle> [...]
// <bundle> is a published scan id without its "run-" prefix (list: <VIEWER>/api/scans).
// Per bundle: default camera (<b>_3d.png), top button (<b>_top.png) and, with DRAGS=-600[,..], an orbit drag per value
// (<b>_d-600.png). Every element except the canvas is hidden by CSS; markers drawn in the canvas stay (img_prep.py paints
// them out). SwiftShader because Page.captureScreenshot hung with the GPU on the 3070 PC; it is slow: a large model at
// 2400 x 1350 did not finish within SHOT_TIMEOUT=300000 ms, 1584 x 805 did. Env: W, H, WAIT (ms after a view change),
// SHOT_TIMEOUT (ms), DRAGS, CHROME (path to chrome.exe).
import { spawn } from "node:child_process";
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

const [outDir, ...bundles] = process.argv.slice(2);
const BASE = process.env.VIEWER || "http://127.0.0.1:4173";
const CHROME = process.env.CHROME || "C:/Program Files/Google/Chrome/Application/chrome.exe";
const W = Number(process.env.W || 2560), H = Number(process.env.H || 1440);
const withTimeout = (p, ms, what) => Promise.race([p, new Promise((_, j) => setTimeout(() => j(new Error("timeout: " + what)), ms))]);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
mkdirSync(outDir, { recursive: true });

async function shots(bundle) {
  const port = 9300 + Math.floor(Math.random() * 500);
  const prof = mkdtempSync(join(tmpdir(), "vshot-"));
  const chrome = spawn(CHROME, [`--remote-debugging-port=${port}`, `--user-data-dir=${prof}`, "--headless=new", `--window-size=${W},${H}`,
    "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--no-first-run", "--remote-allow-origins=*", "about:blank"], { stdio: "ignore" });
  let ws, id = 0; const pending = new Map();
  try {
    let wsUrl;
    for (let i = 0; i < 60 && !wsUrl; i++) {
      try { wsUrl = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find((t) => t.type === "page")?.webSocketDebuggerUrl; } catch {}
      if (!wsUrl) await sleep(250);
    }
    ws = new WebSocket(wsUrl);
    await new Promise((r, j) => { ws.onopen = r; ws.onerror = (e) => j(new Error("websocket: " + (e?.message || e?.type))); setTimeout(() => j(new Error("websocket timeout")), 15000); });
    console.log(bundle, "connected");
    ws.onmessage = (m) => { const d = JSON.parse(m.data); if (d.id && pending.has(d.id)) { const p = pending.get(d.id); pending.delete(d.id); d.error ? p.rej(new Error(d.error.message)) : p.res(d.result); } };
    const send = (method, params = {}) => new Promise((res, rej) => { const i = ++id; pending.set(i, { res, rej }); ws.send(JSON.stringify({ id: i, method, params })); });
    const evalJs = async (expr) => (await send("Runtime.evaluate", { expression: expr, awaitPromise: true, returnByValue: true })).result?.value;
    await send("Page.enable"); await send("Runtime.enable");
    await send("Page.navigate", { url: `${BASE}/viewer/run-${bundle}` });
    const t0 = Date.now(); let saw = false, ok = false;
    while ((Date.now() - t0) / 1000 < 300) {
      await sleep(200);
      const st = await evalJs(`(() => { const b = document.body?.innerText || ""; return { l: /Loading Gaussian splat scan|Loading scan…|Loading the scan…|Downloading scan…|Preparing the splats…/.test(b), c: !!document.querySelector("canvas") }; })()`);
      if (st?.l) saw = true;
      if (st?.c && !st.l && (saw || Date.now() - t0 > 20000)) { ok = true; break; }
    }
    console.log(bundle, "load wait", ((Date.now() - t0) / 1000).toFixed(1), "s, ok", ok, "saw", saw);
    if (!ok) { console.log(bundle, "did not load"); return; }
    await sleep(5000);
    await evalJs(`(() => { const s = document.createElement("style"); s.textContent = "body * { visibility: hidden !important; } canvas { visibility: visible !important; }"; document.head.appendChild(s); return true; })()`);
    await sleep(1500);
    const snap = async (name) => { const r = await withTimeout(send("Page.captureScreenshot", { format: "png", fromSurface: true }), Number(process.env.SHOT_TIMEOUT || 60000), "screenshot " + name); writeFileSync(join(outDir, `${bundle}_${name}.png`), Buffer.from(r.data, "base64")); console.log(bundle, "saved", name); };
    await sleep(4000);
    await snap("3d");
    await evalJs(`(() => { const b = [...document.querySelectorAll("button")].find((x) => x.innerText.trim() === "Top"); if (b) b.click(); return !!b; })()`);
    await sleep(Number(process.env.WAIT || 15000));
    await snap("top");
    if (process.env.DRAGS) {
      await evalJs(`(() => { const b = [...document.querySelectorAll("button")].find((x) => x.innerText.trim() === "3D"); if (b) b.click(); return !!b; })()`);
      await sleep(Number(process.env.WAIT || 15000));
      for (const dx of process.env.DRAGS.split(",").map(Number)) {
        const x0 = W / 2, y0 = H / 2;
        await send("Input.dispatchMouseEvent", { type: "mouseMoved", x: x0, y: y0 });
        await send("Input.dispatchMouseEvent", { type: "mousePressed", x: x0, y: y0, button: "left", clickCount: 1 });
        await send("Input.dispatchMouseEvent", { type: "mouseMoved", x: x0 + dx / 2, y: y0, button: "left", buttons: 1 });
        await send("Input.dispatchMouseEvent", { type: "mouseMoved", x: x0 + dx, y: y0, button: "left", buttons: 1 });
        await send("Input.dispatchMouseEvent", { type: "mouseReleased", x: x0 + dx, y: y0, button: "left", clickCount: 1 });
        await sleep(Number(process.env.WAIT || 15000));
        await snap("d" + dx);
      }
    }
    console.log(bundle, "ok");
  } finally { try { ws?.close(); } catch {} chrome.kill(); await sleep(500); try { rmSync(prof, { recursive: true, force: true }); } catch {} }
}
for (const b of bundles) { try { await shots(b); } catch (e) { console.log(b, "ERROR", e.message); } }
