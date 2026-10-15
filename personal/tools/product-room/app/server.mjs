import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";
import { APP_ROOT } from "./lib/env.mjs";
import { SEATS } from "./lib/seats.mjs";
import * as watch from "./lib/watch.mjs";

const PUBLIC = path.join(APP_ROOT, "public");
const TYPES = { ".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8",
  ".css": "text/css; charset=utf-8", ".svg": "image/svg+xml", ".png": "image/png",
  ".json": "application/json", ".ttf": "font/ttf", ".txt": "text/plain; charset=utf-8" };
const send = (res, code, body) => {
  res.writeHead(code, { "content-type": "application/json", "cache-control": "no-store" });
  res.end(JSON.stringify(body));
};
export function createServer() {
  return http.createServer((req, res) => {
    try {
      const p = new URL(req.url, "http://localhost").pathname;
      if (req.method !== "GET") return send(res, 403, { error: "Viewer only. Run $product-room in Codex; this page does not launch agents or execute work." });
      if (p === "/api/seats") return send(res, 200, { seats: SEATS, models: [], runner: "viewer", hasKey: false });
      if (p === "/api/usage") return send(res, 200, { calls: 0 });
      if (p === "/api/sessions") return send(res, 200, { sessions: watch.listLive(), running: null, live: watch.runningId() });
      if (p.startsWith("/api/sessions/") || p.startsWith("/api/stream/")) {
        const id = decodeURIComponent(p.split("/").pop());
        if (!/^[a-zA-Z0-9_-]+$/.test(id)) return send(res, 400, { error: "Invalid session ID" });
        const s = watch.getLive(id);
        if (!s) return send(res, 404, { error: "Session not found" });
        if (p.startsWith("/api/sessions/")) return send(res, 200, { id, title: s.title, mode: s.mode, status: s.status, events: s.events });
        res.writeHead(200, { "content-type": "text/event-stream", "cache-control": "no-store", connection: "keep-alive" });
        const after = Number(req.headers["last-event-id"]) || 0;
        for (const [i, ev] of s.events.entries()) if (i + 1 > after) res.write(`id: ${i + 1}\ndata: ${JSON.stringify(ev)}\n\n`);
        if (s.status !== "running") return res.end('data: {"type":"end"}\n\n');
        s.subs.add(res);
        const ping = setInterval(() => res.write(": ping\n\n"), 15000);
        res.on("close", () => { clearInterval(ping); s.subs.delete(res); });
        return;
      }
      const file = path.resolve(PUBLIC, "." + decodeURIComponent(p === "/" ? "/index.html" : p));
      if (!file.startsWith(PUBLIC + path.sep) || !fs.existsSync(file) || !fs.statSync(file).isFile()) return send(res, 404, { error: "Not found" });
      if (!fs.realpathSync(file).startsWith(fs.realpathSync(PUBLIC) + path.sep)) return send(res, 404, { error: "Not found" });
      res.writeHead(200, { "content-type": TYPES[path.extname(file)] || "application/octet-stream", "cache-control": "no-store" });
      fs.createReadStream(file).pipe(res);
    } catch {
      send(res, 400, { error: "Invalid request" });
    }
  });
}
if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  watch.startWatching();
  const port = Number(process.env.PORT) || 4732;
  createServer().listen(port, "127.0.0.1", () => console.log(`Product Room on http://localhost:${port} (viewer only; use $product-room in Codex)`));
}

