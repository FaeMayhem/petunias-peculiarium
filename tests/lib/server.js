/* A tiny local copy of the web server, for the tests. Serves the repo the way Cloudflare does: a folder answers with its
   index.html, and an address without .html finds the page. Nothing here is used by the live site. */
'use strict';
const http = require('http'), fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '..', '..');
const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.json': 'application/json',
  '.svg': 'image/svg+xml', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.gif': 'image/gif', '.ico': 'image/x-icon',
  '.mp3': 'audio/mpeg', '.m4a': 'audio/mp4', '.mp4': 'video/mp4', '.webm': 'video/webm', '.glb': 'model/gltf-binary', '.wasm': 'application/wasm',
  '.woff2': 'font/woff2', '.txt': 'text/plain; charset=utf-8', '.pdf': 'application/pdf' };

function find(urlPath) {
  let p;
  try { p = path.normalize(path.join(ROOT, decodeURIComponent(urlPath))); } catch (e) { return null; }
  if (p !== ROOT && !p.startsWith(ROOT + path.sep)) return null;
  for (const c of [p, path.join(p, 'index.html'), p + '.html']) {
    try { if (fs.statSync(c).isFile()) return c; } catch (e) { /* try the next one */ }
  }
  return null;
}
function serve() {
  const server = http.createServer((req, res) => {
    const u = new URL(req.url, 'http://x'), f = find(u.pathname);
    if (!f) { res.writeHead(404, { 'Content-Type': 'text/plain' }); return res.end('Not found'); }
    // a folder without its last slash is sent on to the one with it, or its relative links would break
    if (path.basename(f) === 'index.html' && !u.pathname.endsWith('/') && !u.pathname.endsWith('.html')) { res.writeHead(307, { Location: u.pathname + '/' + u.search }); return res.end(); }
    const size = fs.statSync(f).size, head = { 'Content-Type': TYPES[path.extname(f).toLowerCase()] || 'application/octet-stream', 'Accept-Ranges': 'bytes', 'Cache-Control': 'max-age=600' };
    const m = /^bytes=(\d*)-(\d*)$/.exec(req.headers.range || '');
    let a = 0, b = size - 1, code = 200;
    if (m && (m[1] || m[2])) {   // sound and film ask for a piece at a time
      if (m[1]) { a = +m[1]; if (m[2]) b = Math.min(b, +m[2]); } else a = Math.max(0, size - +m[2]);
      if (a > b) { res.writeHead(416, { 'Content-Range': 'bytes */' + size }); return res.end(); }
      code = 206; head['Content-Range'] = `bytes ${a}-${b}/${size}`;
    }
    head['Content-Length'] = size ? b - a + 1 : 0;
    res.writeHead(code, head);
    if (req.method === 'HEAD' || !size) return res.end();
    const s = fs.createReadStream(f, { start: a, end: b });
    s.on('error', () => res.destroy()); res.on('close', () => s.destroy());
    s.pipe(res);
  });
  return new Promise((ok) => server.listen(0, '127.0.0.1', () => ok({ url: 'http://127.0.0.1:' + server.address().port, close: () => { server.closeAllConnections(); return new Promise((r) => server.close(r)); } })));
}
module.exports = { serve, ROOT };
