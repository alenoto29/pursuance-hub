import test from 'node:test';
import assert from 'node:assert/strict';
import { validateHandoff } from '../app/lib/readiness.mjs';

// Synthetic fixture. TEST ONLY: these tasks and evidence are not a real council.
const ready = () => ({
  schema_version: 1,
  purpose: 'implementation-handoff',
  status: 'READY',
  scope: { in: ['TEST ONLY: inspect local fixture'], out: ['deployment'] },
  evidence_refs: ['TEST ONLY: tests/fixture.md'],
  assumptions: [], blockers: [], decisions: ['Inspect before editing'],
  tasks: [
    { id: 'inspect', owner: 'tech', depends_on: [], acceptance: ['Fixture inventory is recorded'] },
    { id: 'verify', owner: 'qa', depends_on: ['inspect'], acceptance: ['Inventory matches fixture'] },
  ],
  first_task_id: 'inspect',
  authorization: { source: 'not provided', scope: 'planning_only' },
});

function rejected(value) {
  const errors = validateHandoff(value);
  assert.ok(Array.isArray(errors));
  assert.ok(errors.length > 0, 'invalid handoff must report errors');
  assert.ok(errors.every(e => typeof e === 'string' && e.length > 0));
}

test('a complete bounded plan can be ready without inventing execution authorization', () => {
  const handoff = ready();
  const original = structuredClone(handoff);
  assert.deepEqual(validateHandoff(handoff), []);
  assert.deepEqual(handoff, original, 'validation must not grant authority or mutate the plan');
});

test('READY cannot hide missing evidence, blockers or an empty delivery plan', () => {
  for (const mutate of [
    h => { h.evidence_refs = []; },
    h => { h.blockers = ['TEST ONLY unresolved runtime']; },
    h => { h.tasks = []; },
    h => { h.scope.in = []; },
    h => { delete h.authorization; },
    h => { h.schema_version = 99; },
    h => { delete h.purpose; },
    h => { h.status = 'GO'; },
  ]) { const h = ready(); mutate(h); rejected(h); }
});

test('every task needs a known owner, acceptance criteria and existing dependencies', () => {
  for (const mutate of [
    h => { delete h.tasks[0].owner; },
    h => { h.tasks[0].owner = 'invented-agent'; },
    h => { h.tasks[0].acceptance = []; },
    h => { h.tasks[1].depends_on = ['missing']; },
    h => { h.tasks[1].id = 'inspect'; },
    h => { h.first_task_id = 'missing'; },
    h => { h.first_task_id = 'verify'; },
    h => { h.tasks[0].depends_on = ['verify']; },
    h => { h.tasks[0].depends_on = ['inspect']; },
  ]) { const h = ready(); mutate(h); rejected(h); }
});

test('malformed arrays fail closed rather than throwing or passing', () => {
  for (const value of [null, [], {}, 'READY']) rejected(value);
  for (const key of ['evidence_refs', 'assumptions', 'blockers', 'decisions', 'tasks']) {
    for (const value of [null, {}, 'not an array']) {
      const h = ready(); h[key] = value; rejected(h);
    }
  }
  for (const value of [null, {}, 'inspect']) {
    const h = ready(); h.tasks[0].depends_on = value; rejected(h);
  }
});
