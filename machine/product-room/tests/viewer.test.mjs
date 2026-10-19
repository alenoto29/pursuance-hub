import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { Writable } from 'node:stream';

const sessions = fs.mkdtempSync(path.join(os.tmpdir(), 'product-room-test-only-'));
process.env.PRODUCT_ROOM_SESSIONS = sessions;
const { createServer } = await import('../app/server.mjs');
const watch = await import('../app/lib/watch.mjs');
const { SEATS } = await import('../app/lib/seats.mjs');
const server = createServer();

function request(url, method = 'GET', headers = {}) {
  return new Promise((resolve, reject) => {
    const chunks = [];
    const res = new Writable({ write(chunk, _encoding, done) { chunks.push(chunk); done(); } });
    res.writeHead = (status, headers) => { res.status = status; res.headers = headers; };
    res.on('error', reject);
    res.on('finish', () => resolve({ status: res.status, headers: res.headers, body: Buffer.concat(chunks).toString() }));
    server.emit('request', { url, method, headers }, res);
  });
}
function fixture(id, setup) {
  const dir = path.join(sessions, id);
  fs.mkdirSync(dir);
  fs.writeFileSync(path.join(dir, 'council.json'), JSON.stringify({
    title: 'TEST ONLY synthetic council', mode: 'full',
    options: [{ id: 'A', label: 'TEST ONLY inspect' }], seats: ['product', 'qa'], ...setup,
  }));
  return (file, data) => fs.writeFileSync(path.join(dir, file), typeof data === 'string' ? data : JSON.stringify(data));
}
const cards = '## Product Lead\nSTANCE: inspect\nOPTION SCORES: A 8\n## QA Engineer\nSTANCE: verify\nOPTION SCORES: A 7\n';

test.after(() => { server.close(); fs.rmSync(sessions, { recursive: true, force: true }); });

test('importing viewer does not bind a port or launch a runner', async () => {
  assert.equal(server.listening, false);
  const response = await request('/api/seats');
  assert.equal(response.status, 200);
  const data = JSON.parse(response.body);
  assert.equal(data.runner, 'viewer');
  assert.equal(data.hasKey, false);
  assert.deepEqual(data.models, []);
  assert.equal(data.seats.length, 7);
});

test('all mutations are forbidden and internal files are inaccessible', async () => {
  for (const method of ['POST', 'PUT', 'PATCH', 'DELETE']) {
    const response = await request('/api/sessions', method);
    assert.equal(response.status, 403);
  }
  for (const url of ['/../server.mjs', '/%2e%2e%2fserver.mjs', '/.env', '/api/sessions/%2e%2e%2fsecret', '/api/sessions/%00', '/api/sessions/%E0%A4%A']) {
    const response = await request(url);
    assert.ok([400, 404].includes(response.status), `${url} must be rejected`);
    assert.ok(!response.body.includes('createServer'));
  }
  const response = await request('/');
  assert.equal(response.status, 200);
  assert.match(response.headers['content-type'], /text\/html/);
});

test('verdict cannot complete a session with missing selected-seat cards', () => {
  const write = fixture('test-only-incomplete');
  write('round-1.md', '## Product Lead\nSTANCE: inspect\nOPTION SCORES: A 8\n');
  write('cruxes.json', { cruxes: [] });
  write('round-2.md', cards);
  write('verdict.json', { label: 'READY', call: 'TEST ONLY premature verdict' });
  watch.scan();
  const session = watch.getLive('test-only-incomplete');
  assert.equal(session.status, 'running');
  assert.ok(!session.events.some(e => e.type === 'verdict'));
  assert.ok(!session.events.some(e => e.type === 'round_done'));
});

test('missing cards in later rounds cannot be forced by verdict files', () => {
  const write = fixture('test-only-late-incomplete');
  write('round-1.md', cards);
  write('cruxes.json', { cruxes: [] });
  write('round-2.md', '## Product Lead\nSTANCE: inspect\nOPTION SCORES: A 8\n');
  write('draft.json', { option: 'A' });
  write('round-3.md', cards);
  write('verdict.json', { label: 'READY', call: 'TEST ONLY premature verdict' });
  watch.scan();
  const session = watch.getLive('test-only-late-incomplete');
  assert.equal(session.status, 'running');
  assert.ok(!session.events.some(e => e.type === 'verdict'));
  assert.ok(!session.events.some(e => e.type === 'round_done' && e.round === 2));
});

test('full mode cannot silently skip the readiness review when a verdict appears', () => {
  const write = fixture('test-only-missing-review');
  write('round-1.md', cards);
  write('cruxes.json', { cruxes: [] });
  write('round-2.md', cards);
  write('verdict.json', { label: 'READY', call: 'TEST ONLY premature verdict' });
  watch.scan();
  const session = watch.getLive('test-only-missing-review');
  assert.equal(session.status, 'running');
  assert.ok(!session.events.some(e => e.type === 'verdict'));
});

test('session API only exposes registered session IDs', async () => {
  const existing = await request('/api/sessions/test-only-incomplete');
  assert.equal(existing.status, 200);
  assert.equal(JSON.parse(existing.body).status, 'running');
  assert.equal((await request('/api/sessions/missing-test-only')).status, 404);
});

function completeFixture(id, { blockers = 'none', readiness = 'READY', handoff = true, mutate = () => {} } = {}) {
  const write = fixture(id, { seats: SEATS.map(s => s.key) });
  const discovery = SEATS.map(s => `## ${s.name}\nSTANCE: Yes\nOPTION SCORES: [A] 10/10\nPILLAR SCORE: 10/10\nCONFIDENCE: 5/5\n`).join('\n');
  const review = SEATS.map(s => `## ${s.name}\nVOTE: Endorse\nOPTION SCORES: [A] 10/10\nFINAL SCORE: 10/10\nFINAL PILLAR SCORE: 10/10\nREADINESS: ${s.key === 'qa' ? readiness : 'READY'}\nBLOCKERS: ${s.key === 'qa' ? blockers : 'none'}\n`).join('\n');
  write('round-1.md', discovery);
  write('cruxes.json', { cruxes: [] });
  write('round-2.md', discovery);
  write('draft.json', { option: 'A', recommendation: 'TEST ONLY inventory' });
  write('round-3.md', review);
  if (handoff) {
    const plan = {
      schema_version: 1, purpose: 'implementation-handoff', status: 'READY',
      scope: { in: ['TEST ONLY fixture inventory'], out: ['implementation'] },
      evidence_refs: ['TEST ONLY fixture user statement'], assumptions: [], blockers: [],
      decisions: ['Inspect before editing, based on TEST ONLY fixture statement'],
      tasks: [{ id: 'inventory', owner: 'tech', depends_on: [], acceptance: ['Inventory lists fixture files'] }],
      first_task_id: 'inventory', authorization: { source: 'TEST ONLY no execution request', scope: 'planning_only' },
    };
    mutate(plan);
    write('handoff.json', plan);
  }
  write('verdict.json', { label: 'READY', call: 'TEST ONLY bounded plan', recommended: 'A' });
  watch.scan();
  const session = watch.getLive(id);
  assert.equal(session.status, 'done');
  assert.equal(session.events.filter(e => e.type === 'seat_done').length, 21);
  return session.events.find(e => e.type === 'verdict').verdict;
}

test('perfect scores cannot erase a role blocker or nonready review', () => {
  for (const [id, options] of [
    ['test-only-role-blocker', { blockers: 'TEST ONLY missing runtime evidence' }],
    ['test-only-role-not-ready', { readiness: 'NEEDS_CONTEXT' }],
  ]) {
    const verdict = completeFixture(id, options);
    assert.equal(verdict.scores.A.score, 10);
    assert.notEqual(verdict.label, 'READY');
    assert.ok(verdict.validation_errors.some(error => error.includes('qa')));
  }
});

test('perfect scores cannot replace a handoff or repair an invalid task graph', () => {
  for (const [id, options] of [
    ['test-only-missing-handoff', { handoff: false }],
    ['test-only-invalid-graph', { mutate: h => { h.tasks[0].depends_on = ['missing']; } }],
    ['test-only-conflicting-status', { mutate: h => { h.status = 'REVISE'; } }],
  ]) {
    const verdict = completeFixture(id, options);
    assert.equal(verdict.scores.A.score, 10);
    assert.notEqual(verdict.label, 'READY');
    assert.ok(verdict.validation_errors.length > 0);
  }
});

test('all seven reviewed roles and valid handoff produce READY with independently calculated scores', () => {
  const verdict = completeFixture('test-only-valid-ready');
  assert.equal(verdict.label, 'READY');
  assert.equal(verdict.scores.A.score, 10);
  assert.equal(verdict.support, 10);
  assert.equal(verdict.confidence, 10);
  assert.equal(verdict.spread, 0);
  assert.deepEqual(verdict.votes, { endorse: 7 });
  assert.deepEqual(verdict.validation_errors, []);
  assert.equal(verdict.handoff.authorization.scope, 'planning_only');
});

test('degenerate council metadata cannot throw or publish setup and verdict events', () => {
  const invalid = [
    { options: null }, { options: {} }, { options: [] }, { options: [null] },
    { options: [{ id: 'A' }, { id: 'A' }] }, { options: [{ id: '' }] },
    { options: [{ id: '../A' }] }, { seats: 'product' },
  ];
  for (const [index, setup] of invalid.entries()) {
    const id = `test-only-degenerate-${index}`;
    const write = fixture(id, setup);
    write('verdict.json', { label: 'READY', call: 'TEST ONLY invalid metadata' });
    assert.doesNotThrow(() => watch.scan());
    const session = watch.getLive(id);
    assert.ok(!session.events.some(event => ['setup', 'verdict'].includes(event.type)), JSON.stringify(setup));
  }
});

test('completed SSE replay resumes after Last-Event-ID and ends the response', async () => {
  const id = 'test-only-sse-complete';
  completeFixture(id);
  const events = watch.getLive(id).events;
  const observed = 5;
  const response = await request(`/api/stream/${id}`, 'GET', { 'last-event-id': String(observed) });
  assert.equal(response.status, 200);
  assert.equal(response.headers['content-type'], 'text/event-stream');
  const ids = [...response.body.matchAll(/^id: (\d+)$/gm)].map(match => Number(match[1]));
  assert.deepEqual(ids, Array.from({ length: events.length - observed }, (_, index) => observed + index + 1));
  const replay = [...response.body.matchAll(/^data: (.+)$/gm)].map(match => JSON.parse(match[1]));
  assert.deepEqual(replay.slice(0, -1), events.slice(observed));
  assert.deepEqual(replay.at(-1), { type: 'end' });
});
