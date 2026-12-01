// Rate-limiting reverse proxy: makes a local viewer behave as if it were served over a slower link.
//   node scripts/throttle_proxy.mjs <listenPort> <targetPort> <mbps> [rttMs=40]
// Every response from 127.0.0.1:<targetPort> is delayed by rttMs once and then released at <mbps> megabit/s in total
// (one shared link, however many connections the browser opens). Open the viewer on <listenPort> instead of <targetPort>.
// Why a proxy and not Chrome's network emulation: Spark downloads the splat files inside a Web Worker, and the DevTools
// emulation of the page does not reach it (a first attempt left the worker waiting for ever, R-155).
import http from "node:http";

const [listen, target, mbps, rtt = 40] = process.argv.slice(2).map(Number);
if (!listen || !target || !mbps) { console.error("usage: node throttle_proxy.mjs <listenPort> <targetPort> <mbps> [rttMs]"); process.exit(2); }
const bytesPerMs = (mbps * 1e6) / 8 / 1000;
let nextFree = 0;                                   // time (ms) at which the shared link is free again

http.createServer((req, res) => {
  const up = http.request({ host: "127.0.0.1", port: target, path: req.url, method: req.method, headers: req.headers }, (pr) => {
    setTimeout(() => {
      res.writeHead(pr.statusCode, pr.headers);
      let chain = Promise.resolve();                // writes of one response are strictly ordered
      const at = (t) => chain = chain.then(() => new Promise((r) => setTimeout(r, Math.max(0, t - Date.now()))));
      pr.on("data", (chunk) => {
        nextFree = Math.max(Date.now(), nextFree) + chunk.length / bytesPerMs;
        at(nextFree).then(() => res.write(chunk));
      });
      pr.on("end", () => chain.then(() => res.end()));
    }, rtt);
  });
  up.on("error", () => { res.statusCode = 502; res.end(); });
  req.pipe(up);
}).listen(listen, "127.0.0.1", () => console.log(`throttle proxy 127.0.0.1:${listen} -> :${target} at ${mbps} Mbit/s, +${rtt} ms`));
