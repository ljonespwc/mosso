const { test } = require('node:test');
const assert = require('node:assert/strict');
const { Readable } = require('node:stream');
const { createFeedbackHandler } = require('../server/feedback.cjs');
const env = { MOSSO_SUPABASE_URL: 'https://database.test', MOSSO_SUPABASE_SERVICE_ROLE_KEY: 'server-key', MOSSO_FEEDBACK_SECRET: 'test-secret'.repeat(4) };
const id = '46adad70-e15a-405a-a868-e3d229185091';
const cookie = `mosso_feedback_browser=${'a'.repeat(64)}`;

async function call({ method = 'GET', url = '/api/feedback/', headers = {}, body, upstream = {}, ok = true, configuration = env } = {}) {
  const requests = [];
  const req = Readable.from(body === undefined ? [] : [typeof body === 'string' ? body : JSON.stringify(body)]);
  Object.assign(req, { method, url, headers: { host: 'localhost:8051', origin: 'http://localhost:8051', 'content-type': 'application/json', cookie, ...headers }, socket: { remoteAddress: '127.0.0.1' } });
  const res = { headers: {}, setHeader(name, value) { this.headers[name.toLowerCase()] = value; }, end(text) { this.data = JSON.parse(text); } };
  const handler = createFeedbackHandler({ env: configuration, fetchImpl: async (url, options) => { requests.push({ url, ...options, body: JSON.parse(options.body) }); return { ok, json: async () => upstream }; } });
  await handler(req, res);
  return { ...res, requests };
}

test('initial read establishes a private persistent cookie; no keys in the response', async () => {
  const res = await call({ headers: { cookie: '' }, upstream: { items: [], has_more: false } });
  assert.equal(res.statusCode, 200);
  assert.match(res.headers['set-cookie'], /HttpOnly; SameSite=Lax; Max-Age=31536000/);
  assert.deepEqual(res.data, { items: [], has_more: false });
  assert.match(res.requests[0].body.p_browser_hash, /^[a-f0-9]{64}$/);
  assert.equal(res.headers['cache-control'], 'private, no-store');
});

test('cross-origin, invalid methods, missing cookies and invalid list options never reach the database', async () => {
  for (const [options, status] of [
    [{ method: 'POST', headers: { origin: 'https://evil.test' } }, 403],
    [{ method: 'POST', headers: { cookie: '' } }, 409],
    [{ method: 'DELETE' }, 405],
    [{ url: '/api/feedback/?offset=-1' }, 400],
    [{ url: '/api/feedback/?category=unknown' }, 400],
  ]) {
    const res = await call(options); assert.equal(res.statusCode, status); assert.equal(res.requests.length, 0);
  }
});

test('normalizes notes, preserves request IDs, hashes identity and ignores local spoofed IP headers', async () => {
  const options = { method: 'POST', body: { id, category: 'piece', author: ' ', message: ' Title\r\nBody ' } };
  const res = await call(options);
  const retry = await call({ ...options, headers: { 'x-vercel-forwarded-for': 'evil', 'x-forwarded-for': 'evil' } });
  assert.equal(res.statusCode, 200);
  assert.deepEqual(res.requests[0].body, retry.requests[0].body);
  assert.equal(res.requests[0].body.p_author, 'Anonymous');
  assert.equal(res.requests[0].body.p_message, 'Title\nBody');
  assert.equal(res.requests[0].body.p_id, id);
  assert.notEqual(res.requests[0].body.p_browser_hash, 'a'.repeat(64));
});

test('bad bodies, oversize messages and non-boolean votes are rejected', async () => {
  for (const options of [
    { method: 'POST', body: '{invalid' },
    { method: 'POST', body: { id, category: 'piece', message: 'x'.repeat(1001) } },
    { method: 'POST', body: { id, category: 'piece', message: 'x', author: 'x\ny' } },
    { method: 'POST', body: { id, category: 'piece', message: '\0' } },
    { method: 'PUT', body: { id, active: 'true' } },
  ]) { const res = await call(options); assert.equal(res.statusCode, 400); assert.equal(res.requests.length, 0); }
  assert.equal((await call({ method: 'POST', body: 'x'.repeat(9000) })).statusCode, 413);
  assert.equal((await call({ method: 'POST', headers: { 'content-type': 'text/plain' }, body: '{}' })).statusCode, 415);
});

test('vote requests set a state rather than incrementing a counter', async () => {
  for (const active of [true, false]) {
    const res = await call({ method: 'PUT', body: { id, active } });
    assert.equal(res.requests[0].body.p_active, active);
    assert.equal(res.requests[0].body.p_feedback_id, id);
    assert.ok(res.requests[0].url.endsWith('/mosso_feedback_vote'));
  }
});

test('rate, missing note and database failures expose safe errors', async () => {
  for (const [message, status] of [['rate_limited', 429], ['not_found', 404], ['request_conflict', 409], ['private database detail', 503]]) {
    const res = await call({ ok: false, upstream: { message } });
    assert.equal(res.statusCode, status);
    assert.ok(!res.data.error.includes('private database detail'));
    if (status === 429) assert.equal(res.headers['retry-after'], '3600');
  }
  assert.equal((await call({ configuration: {} })).statusCode, 503);
});

test('production sets Secure cookies and accepts only its HTTPS origin', async () => {
  const res = await call({ configuration: { ...env, VERCEL: '1' }, headers: { host: 'playmosso.com', origin: 'https://playmosso.com', cookie: '' } });
  assert.match(res.headers['set-cookie'], /; Secure$/);
  const invalid = await call({ method: 'POST', configuration: { ...env, VERCEL: '1' }, body: {} });
  assert.equal(invalid.statusCode, 403);
});
