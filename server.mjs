// Minimal static server for local preview:  node server.mjs [port]
import { createServer } from "node:http";
import { readFile, stat } from "node:fs/promises";
import { extname, join, normalize } from "node:path";

const root = process.cwd();
const port = Number(process.argv[2] || 4173);
const host = "127.0.0.1";

const TYPES = {
  ".html": "text/html; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".json": "application/json; charset=utf-8",
  ".png": "image/png",
  ".jpg": "image/jpeg",
  ".jpeg": "image/jpeg",
  ".webp": "image/webp",
  ".svg": "image/svg+xml",
  ".ico": "image/x-icon",
  ".xml": "application/xml; charset=utf-8",
  ".txt": "text/plain; charset=utf-8",
};

const server = createServer(async (req, res) => {
  try {
    const url = new URL(req.url, `http://${host}:${port}`);
    let path = normalize(decodeURIComponent(url.pathname)).replace(/^([/\\])+/, "");
    if (path === "" || path.endsWith("/")) path = join(path, "index.html");
    const file = join(root, path);
    if (!file.startsWith(root)) {
      res.writeHead(403).end("Forbidden");
      return;
    }
    const info = await stat(file);
    if (info.isDirectory()) {
      res.writeHead(302, { Location: url.pathname.replace(/\/?$/, "/") + "index.html" }).end();
      return;
    }
    const body = await readFile(file);
    res.writeHead(200, {
      "content-type": TYPES[extname(file).toLowerCase()] || "application/octet-stream",
      "cache-control": "no-store, must-revalidate",
      "content-length": body.length,
    });
    res.end(body);
  } catch (err) {
    const code = err.code === "ENOENT" ? 404 : 500;
    if (code === 404) {
      try {
        const page = await readFile(join(root, "404.html"));
        res.writeHead(404, { "content-type": "text/html; charset=utf-8", "content-length": page.length });
        res.end(page);
        return;
      } catch {
        // fall back to plain text
      }
    }
    res.writeHead(code, { "content-type": "text/plain; charset=utf-8" });
    res.end(code === 404 ? "Not found" : "Server error");
  }
});

server.listen(port, host, () => {
  console.log(`PSO guide running at http://${host}:${port}`);
});
