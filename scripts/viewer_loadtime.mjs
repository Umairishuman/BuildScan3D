// Cold-cache load time of one viewer page, repeated, optionally over a throttled network.
//   node scripts/viewer_loadtime.mjs <url> <label> [--reps 3] [--mbps 0] [--rtt 40] [--timeout 240] [--shot out.jpg]
// Every repetition starts a new headless Chrome with an empty profile (cold HTTP cache). Per repetition it prints:
//   load      seconds from navigation until the "Loading Gaussian splat scan" pill is gone and a canvas exists
//   net       seconds from navigation until the last splat file (.spz / .sog / .ply / .ksplat) finished downloading
//   after-last-byte   load - net: what the browser still needed after the last byte arrived (decode, upload, first frame)
//   bytes     compressed bytes received for those splat files
// --mbps N limits the download to N megabit/s with the Chrome DevTools network emulation (0 = unlimited);
// --rtt is the added latency in ms. The shot is taken at the viewer's default camera after the load, 3 s settled.
// Chrome path: CHROME env or the Windows default. A viewer server must be running (next start).
import { spawn } from "node:child_process";
import { mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

const args = process.argv.slice(2);
const [url, label = "run"] = args;
const opt = (name, dflt) => { const i = args.indexOf(`--${name}`); return i >= 0 ? args[i + 1] : dflt; };
const reps = +opt("reps", 3), mbps = +opt("mbps", 0), rtt = +opt("rtt", 40), timeout = +opt("timeout", 240), shot = opt("shot", "");
const CHROME = process.env.CHROME || "C:/Program Files/Google/Chrome/Application/chrome.exe";
const SPLAT = /\.(spz|sog|ply|ksplat|splat)(\?|$)/i;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function once(rep) {
  const port = 9300 + Math.floor(Math.random() * 500);
  const prof = mkdtempSync(join(tmpdir(), "vload-"));
  const chrome = spawn(CHROME, [`--remote-debugging-port=${port}`, `--user-data-dir=${prof}`, "--headless=new",
    "--window-size=1600,900", "--use-angle=d3d11", "--enable-gpu", "--ignore-gpu-blocklist", "--no-first-run",
    "--disable-background-timer-throttling", "--disable-renderer-backgrounding", "--disk-cache-size=1", "about:blank"], { stdio: "ignore" });
  let ws, id = 0; const pending = new Map(); const reqs = new Map(); const files = []; const logs = [];
  try {
    let wsUrl;
    for (let i = 0; i < 60 && !wsUrl; i++) {
      try { const l = await (await fetch(`http://127.0.0.1:${port}/json`)).json(); wsUrl = l.find((t) => t.type === "page")?.webSocketDebuggerUrl; } catch {}
      if (!wsUrl) await sleep(250);
    }
    if (!wsUrl) throw new Error("no chrome");
    ws = new WebSocket(wsUrl);
    await new Promise((r) => (ws.onopen = r));
    const send = (method, params = {}, sessionId) => new Promise((res, rej) => { const i = ++id; pending.set(i, { res, rej }); ws.send(JSON.stringify({ id: i, method, params, ...(sessionId ? { sessionId } : {}) })); });
    const throttle = (sid) => mbps > 0 ? send("Network.emulateNetworkConditions", { offline: false, latency: rtt, downloadThroughput: (mbps * 1e6) / 8, uploadThroughput: (mbps * 1e6) / 8 }, sid) : Promise.resolve();
    const evalJs = async (expr) => (await send("Runtime.evaluate", { expression: expr, awaitPromise: true, returnByValue: true })).result?.value;
    let t0 = 0, ts0 = null;     // ts0: Chrome's own clock at the first request (the document); file times use it too
    ws.onmessage = (m) => {
      const d = JSON.parse(m.data);
      if (d.id && pending.has(d.id)) { const p = pending.get(d.id); pending.delete(d.id); d.error ? p.rej(new Error(d.error.message)) : p.res(d.result); return; }
      if (d.method === "Runtime.consoleAPICalled" && ["error", "warning"].includes(d.params.type)) logs.push(`${d.params.type}: ${d.params.args.map((a) => a.value ?? a.description ?? "").join(" ").slice(0, 200)}`);
      if (d.method === "Runtime.exceptionThrown") logs.push(`exception: ${(d.params.exceptionDetails?.exception?.description || d.params.exceptionDetails?.text || "").slice(0, 200)}`);
      if (d.method === "Network.loadingFailed") logs.push(`request failed: ${reqs.get(`${d.sessionId || ""}:${d.params.requestId}`) || "?"} ${d.params.errorText}`);
      if (d.method === "Target.attachedToTarget") {            // Spark fetches the splat files inside a worker
        const sid = d.params.sessionId;
        send("Network.enable", {}, sid).then(() => throttle(sid)).then(() => send("Runtime.runIfWaitingForDebugger", {}, sid)).catch(() => {});
        return;
      }
      const key = (id) => `${d.sessionId || ""}:${id}`;
      if (d.method === "Network.requestWillBeSent") { reqs.set(key(d.params.requestId), d.params.request.url); if (ts0 == null) ts0 = d.params.timestamp; }
      if (d.method === "Network.loadingFinished") {
        const u = reqs.get(key(d.params.requestId));
        if (u && SPLAT.test(u)) files.push({ url: u.split("/").pop(), t: d.params.timestamp - ts0, bytes: d.params.encodedDataLength });
      }
    };
    await send("Page.enable"); await send("Runtime.enable"); await send("Network.enable");
    await send("Network.setCacheDisabled", { cacheDisabled: true });
    await throttle();
    await send("Target.setAutoAttach", { autoAttach: true, waitForDebuggerOnStart: true, flatten: true });
    t0 = Date.now();
    await send("Page.navigate", { url });
    let loaded = false, err = false, sawLoading = false;
    while ((Date.now() - t0) / 1000 < timeout) {
      await sleep(100);
      const st = await evalJs(`(() => { const b = document.body?.innerText || ""; return { loading: /Loading Gaussian splat scan|Loading scan…/.test(b), err: /Could not load/.test(b), canvas: !!document.querySelector("canvas") }; })()`);
      if (st?.err) { err = true; break; }
      if (st?.loading) sawLoading = true;
      if (st && st.canvas && !st.loading && (sawLoading || (Date.now() - t0) / 1000 > 20) && files.length) { loaded = true; break; }
    }
    const load = (Date.now() - t0) / 1000;
    const net = files.length ? Math.max(...files.map((f) => f.t)) : null;
    const bytes = files.reduce((s, f) => s + f.bytes, 0);
    if (loaded && shot && rep === 0) {
      await sleep(3000);
      const s = await send("Page.captureScreenshot", { format: "jpeg", quality: 85 });
      writeFileSync(shot, Buffer.from(s.data, "base64"));
    }
    if (!loaded) {
      const body = await evalJs(`(document.body?.innerText || "").slice(0, 300)`);
      console.log(`  not loaded: page text: ${JSON.stringify(body)}`);
      console.log(`  requests: ${[...reqs.values()].filter((u) => /\/scans\/|\.wasm/.test(u)).slice(0, 20).join(" | ")}`);
      for (const l of logs.slice(0, 8)) console.log(`  ${l}`);
    }
    return { loaded, err, load, net, decode: net == null ? null : load - net, bytes, nfiles: files.length };
  } finally { try { ws?.close(); } catch {} chrome.kill(); await sleep(500); try { rmSync(prof, { recursive: true, force: true }); } catch {} }
}

const rows = [];
for (let r = 0; r < reps; r++) {
  try {
    const x = await once(r); rows.push(x);
    console.log(`${label} rep ${r + 1}: loaded=${x.loaded}${x.err ? " (viewer error)" : ""} load ${x.load.toFixed(2)} s, net ${x.net?.toFixed(2)} s, after-last-byte ${x.decode?.toFixed(2)} s, ${(x.bytes / 1e6).toFixed(1)} MB in ${x.nfiles} files`);
  } catch (e) { console.log(label, "ERROR", e.message); }
}
const ok = rows.filter((x) => x.loaded);
const med = (k) => { const v = ok.map((x) => x[k]).filter((x) => x != null).sort((a, b) => a - b); return v.length ? v[Math.floor(v.length / 2)] : NaN; };
console.log(`${label} MEDIAN (${ok.length}/${rows.length} loaded${mbps ? `, ${mbps} Mbit/s, ${rtt} ms` : ", unthrottled"}): load ${med("load").toFixed(2)} s, net ${med("net").toFixed(2)} s, after-last-byte ${med("decode").toFixed(2)} s, ${(med("bytes") / 1e6).toFixed(1)} MB`);
