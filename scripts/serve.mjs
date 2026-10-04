// Local public files and the same feedback handler used by Vercel.
import { createServer } from 'node:http';
import { createReadStream } from 'node:fs';
import { stat, realpath } from 'node:fs/promises';
import { resolve, extname, sep } from 'node:path';
import { createRequire } from 'node:module';

const root = resolve(import.meta.dirname, '..');
const app = resolve(root, 'app');
try { process.loadEnvFile(resolve(root, '.env.local')); }
catch (error) { if (error.code !== 'ENOENT') throw error; }
const { createFeedbackHandler } = createRequire(import.meta.url)('../server/feedback.cjs');
const feedback = createFeedbackHandler();
const portIndex = process.argv.indexOf('--port');
const port = portIndex < 0 ? 8051 : Number(process.argv[portIndex + 1]);
if (!Number.isInteger(port) || port < 1024 || port > 65535) throw new Error('Use --port with a port from 1024 to 65535.');
const types = { '.html': 'text/html; charset=utf-8', '.css': 'text/css', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.ico': 'image/x-icon', '.m4a': 'audio/mp4' };

const server = createServer(async (req, res) => {
  try {
    const url = new URL(req.url, `http://${req.headers.host}`);
    if (/^\/api\/feedback\/?$/.test(url.pathname)) return await feedback(req, res);
    if (!['GET', 'HEAD'].includes(req.method)) { res.writeHead(405, { Allow: 'GET, HEAD' }); return res.end(); }
    if (url.pathname === '/home/') { res.writeHead(302, { Location: '/' }); return res.end(); }
    const pathname = decodeURIComponent(url.pathname);
    if (pathname.includes('\0') || pathname.split('/').some(part => part.startsWith('.') || part.startsWith('verify_'))) throw new Error('private');
    let file = resolve(app, `.${pathname}`);
    if (!file.startsWith(app + sep) && file !== app) throw new Error('private');
    let info = await stat(file);
    if (info.isDirectory()) {
      if (!pathname.endsWith('/')) { res.writeHead(308, { Location: `${url.pathname}/${url.search}` }); return res.end(); }
      file = resolve(file, 'index.html'); info = await stat(file);
    }
    if (!info.isFile() || !types[extname(file)] || !(await realpath(file)).startsWith(app + sep)) throw new Error('private');
    res.setHeader('Content-Type', types[extname(file)]);
    res.setHeader('Cache-Control', 'no-store');
    res.setHeader('X-Content-Type-Options', 'nosniff');
    res.setHeader('Accept-Ranges', 'bytes');
    let start = 0, end = info.size - 1;
    if (req.headers.range) {
      const match = /^bytes=(\d*)-(\d*)$/.exec(req.headers.range);
      if (match && (match[1] || match[2])) {
        start = match[1] ? Number(match[1]) : Math.max(0, info.size - Number(match[2]));
        end = match[1] && match[2] ? Math.min(Number(match[2]), end) : end;
      }
      if (!match || !(match[1] || match[2]) || start > end || start < 0 || start >= info.size) {
        res.writeHead(416, { 'Content-Range': `bytes */${info.size}` }); return res.end();
      }
      res.statusCode = 206;
      res.setHeader('Content-Range', `bytes ${start}-${end}/${info.size}`);
    }
    res.setHeader('Content-Length', Math.max(0, end - start + 1));
    if (req.method === 'HEAD' || !info.size) return res.end();
    createReadStream(file, { start, end }).on('error', () => res.destroy()).pipe(res);
  } catch { if (!res.headersSent) res.writeHead(404); res.end('Not found'); }
});
server.listen(port, '127.0.0.1', () => console.log(`Mosso: http://127.0.0.1:${port}/`));
