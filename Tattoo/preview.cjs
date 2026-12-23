// Run `node Tattoo/preview.cjs` from the repository root. Ctrl+C stops the preview.
const http = require('node:http');
const fs = require('node:fs');
const path = require('node:path');
const { allowed, types } = require('./qualification/DG7.3-A/public-files.cjs');

const host = '127.0.0.1';
const port = 18964;
http.createServer((req, res) => {
  if (req.headers.host !== `${host}:${port}`) return res.writeHead(400).end();
  if (!['GET', 'HEAD'].includes(req.method)) return res.writeHead(405, {Allow: 'GET, HEAD'}).end();
  const route = req.url.split('?')[0];
  const file = route === '/' ? 'index.html' : route.slice(1);
  if (!allowed.has(file)) return res.writeHead(404).end();
  fs.readFile(path.join(__dirname, file), (error, body) => {
    if (error) return res.writeHead(error.code === 'ENOENT' ? 404 : 500).end();
    res.writeHead(200, {
      'Content-Type': types[path.extname(file).slice(1)],
      'Cache-Control': 'no-store',
      'Content-Security-Policy': "connect-src 'none'; form-action 'none'; frame-ancestors 'none'",
    }).end(body);
  });
}).listen(port, host, () => console.log(`Local preview: http://${host}:${port}/`));
