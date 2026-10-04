const { createHmac, randomBytes } = require('node:crypto');

const COOKIE = 'mosso_feedback_browser';
const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i;
const CATEGORIES = new Set(['piece', 'feature', 'comment']);
const MAX_BODY_BYTES = 8192;

function fail(status, message) { return Object.assign(new Error(message), { status }); }

async function readBody(req) {
  if (!/^application\/json(?:;|$)/i.test(req.headers['content-type'] || '')) throw fail(415, 'Send a JSON request.');
  if (Number(req.headers['content-length']) > MAX_BODY_BYTES) throw fail(413, 'That message is too long.');
  // Vercel parses req.body; the local server supplies the same request as a stream.
  let text;
  if (req.body !== undefined) text = typeof req.body === 'string' ? req.body : JSON.stringify(req.body);
  else {
    const chunks = [];
    let size = 0;
    for await (const chunk of req) {
      size += Buffer.byteLength(chunk);
      if (size > MAX_BODY_BYTES) throw fail(413, 'That message is too long.');
      chunks.push(Buffer.from(chunk));
    }
    text = Buffer.concat(chunks).toString('utf8');
  }
  if (Buffer.byteLength(text || '') > MAX_BODY_BYTES) throw fail(413, 'That message is too long.');
  try {
    const body = JSON.parse(text);
    if (!body || typeof body !== 'object' || Array.isArray(body)) throw new Error();
    return body;
  } catch { throw fail(400, 'Please check your message and try again.'); }
}

function createFeedbackHandler({ env = process.env, fetchImpl = globalThis.fetch } = {}) {
  return async function feedback(req, res) {
    res.setHeader('Content-Type', 'application/json; charset=utf-8');
    res.setHeader('Cache-Control', 'private, no-store');
    res.setHeader('X-Content-Type-Options', 'nosniff');
    res.setHeader('Vary', 'Cookie');
    const send = (status, body) => { res.statusCode = status; res.end(JSON.stringify(body)); };
    try {
      if (!['GET', 'POST', 'PUT'].includes(req.method)) {
        res.setHeader('Allow', 'GET, POST, PUT');
        throw fail(405, 'This action is not supported.');
      }
      const configured = env.MOSSO_SUPABASE_URL && env.MOSSO_SUPABASE_SERVICE_ROLE_KEY && env.MOSSO_FEEDBACK_SECRET?.length >= 32;
      if (!configured) throw fail(503, 'The feedback board is temporarily unavailable. Please try again shortly.');
      const host = req.headers.host;
      const secure = env.VERCEL === '1';
      const origin = `${secure ? 'https' : 'http'}://${host}`;
      const url = new URL(req.url, origin);
      if (req.method !== 'GET' && (req.headers.origin !== origin || req.headers['sec-fetch-site'] === 'cross-site')) {
        throw fail(403, 'Please send your message from this page.');
      }
      const cookie = (req.headers.cookie || '').split(';').map(part => part.trim()).find(part => part.startsWith(`${COOKIE}=`))?.slice(COOKIE.length + 1);
      const browser = /^[a-f0-9]{64}$/.test(cookie || '') ? cookie : randomBytes(32).toString('hex');
      if (browser !== cookie) res.setHeader('Set-Cookie', `${COOKIE}=${browser}; Path=/; HttpOnly; SameSite=Lax; Max-Age=31536000${secure ? '; Secure' : ''}`);
      const hash = (kind, value) => createHmac('sha256', env.MOSSO_FEEDBACK_SECRET).update(`${kind}:${value}`).digest('hex');
      const browserHash = hash('browser', browser);
      // Vercel supplies this trusted header. Ignore client-supplied forwarding headers locally.
      const network = secure ? String(req.headers['x-vercel-forwarded-for'] || req.socket?.remoteAddress || 'unknown').split(',')[0].trim() : req.socket?.remoteAddress || 'local';
      const networkHash = hash('network', network);
      let rpc, args;
      if (req.method === 'GET') {
        const category = url.searchParams.get('category') || 'all';
        const sort = url.searchParams.get('sort') || 'votes';
        const offsetText = url.searchParams.get('offset') || '0';
        const offset = Number(offsetText);
        if ((category !== 'all' && !CATEGORIES.has(category)) || !['votes', 'newest'].includes(sort) || !/^\d+$/.test(offsetText) || offset > 100000) throw fail(400, 'Invalid list options.');
        rpc = 'mosso_feedback_list';
        args = { p_browser_hash: browserHash, p_category: category, p_sort: sort, p_offset: offset, p_limit: 25 };
      } else {
        if (browser !== cookie) throw fail(409, 'Please allow cookies for this site, then try again.');
        const body = await readBody(req);
        if (!UUID.test(body.id || '')) throw fail(400, 'Please refresh the page and try again.');
        if (req.method === 'POST') {
          const message = typeof body.message === 'string' ? body.message.replace(/\r\n?/g, '\n').trim() : '';
          const author = typeof body.author === 'string' ? body.author.trim() || 'Anonymous' : 'Anonymous';
          if (!CATEGORIES.has(body.category) || !message || message.length > 1000 || author.length > 40 || /[\r\n\t]/.test(author) || /[\u0000-\u0008\u000b\u000c\u000e-\u001f]/.test(message + author)) throw fail(400, 'Please check your name and message.');
          rpc = 'mosso_feedback_add';
          args = { p_id: body.id, p_browser_hash: browserHash, p_network_hash: networkHash, p_category: body.category, p_author: author, p_message: message };
        } else {
          if (typeof body.active !== 'boolean') throw fail(400, 'Invalid vote.');
          rpc = 'mosso_feedback_vote';
          args = { p_feedback_id: body.id, p_browser_hash: browserHash, p_network_hash: networkHash, p_active: body.active };
        }
      }
      const response = await fetchImpl(`${env.MOSSO_SUPABASE_URL.replace(/\/$/, '')}/rest/v1/rpc/${rpc}`, {
        method: 'POST',
        headers: { apikey: env.MOSSO_SUPABASE_SERVICE_ROLE_KEY, Authorization: `Bearer ${env.MOSSO_SUPABASE_SERVICE_ROLE_KEY}`, 'Content-Type': 'application/json' },
        body: JSON.stringify(args), signal: AbortSignal.timeout(8000),
      });
      const data = await response.json();
      if (!response.ok) {
        if (data.message === 'rate_limited') {
          res.setHeader('Retry-After', '3600');
          throw fail(429, 'You’ve shared quite a bit recently. Please try again in an hour.');
        }
        if (data.message === 'not_found') throw fail(404, 'That note is no longer available.');
        if (data.message === 'request_conflict') throw fail(409, 'Please refresh the page before sending another note.');
        if (data.code === '22023' || data.code === '23514') throw fail(400, 'Please check your message and try again.');
        throw new Error('Feedback database request failed');
      }
      send(200, req.method === 'GET' ? data : { item: data });
    } catch (error) {
      send(error.status || 503, { error: error.status ? error.message : 'We couldn’t reach the feedback board. Please try again.' });
    }
  };
}

module.exports = { createFeedbackHandler };
