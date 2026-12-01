// Same-camera screenshots of viewer bundles, to compare an original and its compressed versions by eye.
//   node scripts/viewer_shots.mjs <outDir> <bundle> [<bundle> ...]      (a viewer server on 127.0.0.1:4173, bundles in public/scans/)
// For each bundle: wait for the loading pill to go, settle 4 s, screenshot the viewer's default camera (<bundle>_3d.png),
// press the "Top" button, settle 3 s, screenshot again (<bundle>_top.png). PNG so that compression artefacts are not
// hidden by JPEG. Chrome path: CHROME env or the Windows default. Window 1600 x 900.
import { spawn } from "node:child_process";
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

const [outDir, ...bundles] = process.argv.slice(2);
const BASE = process.env.VIEWER || "http://127.0.0.1:4173";
const CHROME = process.env.CHROME || "C:/Program Files/Google/Chrome/Application/chrome.exe";
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
mkdirSync(outDir, { recursive: true });

async function shots(bundle) {
  const port = 9300 + Math.floor(Math.random() * 500);
  const prof = mkdtempSync(join(tmpdir(), "vshot-"));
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
    await send("Page.navigate", { url: `${BASE}/viewer/run-${bundle}` });
    const t0 = Date.now(); let saw = false, ok = false;
    while ((Date.now() - t0) / 1000 < 300) {
      await sleep(200);
      const st = await evalJs(`(() => { const b = document.body?.innerText || ""; return { l: /Loading Gaussian splat scan|Loading scan…|Loading the scan…|Downloading scan…|Preparing the splats…/.test(b), c: !!document.querySelector("canvas") }; })()`);
      if (st?.l) saw = true;
      if (st?.c && !st.l && (saw || Date.now() - t0 > 20000)) { ok = true; break; }
    }
    if (!ok) { console.log(bundle, "did not load"); return; }
    await sleep(4000);
    const snap = async (name) => writeFileSync(join(outDir, `${bundle}_${name}.png`), Buffer.from((await send("Page.captureScreenshot", { format: "png" })).data, "base64"));
    await snap("3d");
    await evalJs(`(() => { const b = [...document.querySelectorAll("button")].find((x) => x.innerText.trim() === "Top"); if (b) b.click(); return !!b; })()`);
    await sleep(3000);
    await snap("top");
    console.log(bundle, "ok");
  } finally { try { ws?.close(); } catch {} chrome.kill(); await sleep(500); try { rmSync(prof, { recursive: true, force: true }); } catch {} }
}
for (const b of bundles) { try { await shots(b); } catch (e) { console.log(b, "ERROR", e.message); } }
