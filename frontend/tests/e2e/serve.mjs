// Minimal static server that behaves like production static hosting:
//   /about           -> build/client/about/index.html   (pre-rendered page)
//   /assets/x.js     -> the file itself
//   /dashboard       -> build/client/__spa-fallback.html (client-rendered routes)
// `vite preview` serves the root index.html for /about, which causes hydration mismatches,
// so it doesn't reproduce production. Usage: node tests/e2e/serve.mjs <port>
import { createReadStream, existsSync, statSync } from "node:fs";
import { createServer } from "node:http";
import { extname, join, normalize, resolve } from "node:path";

const root = resolve("build/client");
const port = Number(process.argv[2] ?? 4173);
const TYPES = {
  ".html": "text/html; charset=utf-8",
  ".js": "text/javascript",
  ".css": "text/css",
  ".json": "application/json",
  ".svg": "image/svg+xml",
  ".png": "image/png",
  ".jpg": "image/jpeg",
  ".webp": "image/webp",
  ".avif": "image/avif",
  ".woff2": "font/woff2",
  ".mp4": "video/mp4",
  ".webm": "video/webm",
  ".vtt": "text/vtt",
  ".txt": "text/plain",
  ".xml": "application/xml",
};

function resolveFile(urlPath) {
  const clean = normalize(decodeURIComponent(urlPath.split("?")[0])).replace(/^([/\\])+/, "");
  const target = join(root, clean);
  if (!target.startsWith(root)) return null; // path traversal guard
  if (existsSync(target) && statSync(target).isFile()) return target;
  const index = join(target, "index.html");
  if (existsSync(index)) return index;
  return null;
}

createServer((req, res) => {
  const file = resolveFile(req.url ?? "/");
  const isAsset = extname((req.url ?? "").split("?")[0]) !== "";
  if (!file && isAsset) {
    res.writeHead(404).end();
    return;
  }
  const path = file ?? join(root, "__spa-fallback.html");
  res.writeHead(200, { "Content-Type": TYPES[extname(path)] ?? "application/octet-stream" });
  createReadStream(path).pipe(res);
}).listen(port, () => console.log(`serving ${root} on http://localhost:${port}`));
