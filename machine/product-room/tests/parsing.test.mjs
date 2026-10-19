import test from 'node:test';
import assert from 'node:assert/strict';
import { SEATS, parseCard, parseOptionScores } from '../app/lib/seats.mjs';
import { seatKey, splitCards } from '../app/lib/watch.mjs';

test('department contains seven distinct production roles and recognizes their names', () => {
  assert.equal(SEATS.length, 7);
  assert.equal(new Set(SEATS.map(s => s.key)).size, 7);
  for (const seat of SEATS) {
    assert.equal(seatKey(seat.key), seat.key);
    assert.equal(seatKey(seat.name), seat.key);
    assert.equal(seatKey(`${seat.short.toUpperCase()} (TEST ONLY)`), seat.key);
  }
  assert.equal(seatKey('Warren Buffett'), null);
  assert.equal(seatKey('unknown role'), null);
});

test('cards keep role ownership and exclude chair sections', () => {
  const cards = splitCards('## Product Lead\nSTANCE: needs context\n## Chair synthesis\nTEST ONLY summary\n## QA Engineer\nSTANCE: blocked\n');
  assert.deepEqual(cards.map(c => c.key), ['product', 'qa']);
  assert.ok(!cards[0].text.includes('summary'));
  const fallback = splitCards('SEAT: Backend Engineer\nSTANCE: inspect storage\nSEAT: Delivery / Ops\nSTANCE: sequence tasks\n## Chair\nTEST ONLY summary');
  assert.deepEqual(fallback.map(c => c.key), ['backend', 'delivery']);
  assert.ok(!fallback[1].text.includes('summary'));
});

test('option scores do not invent missing options or absorb other numeric fields', () => {
  assert.deepEqual(parseOptionScores('OPTION SCORES: A 7.5 · B 12 · CONFIDENCE: 9', ['A', 'B', 'C']), { A: 7.5, B: 10 });
  assert.deepEqual(parseOptionScores('CONFIDENCE: 9', ['A']), {});
});

test('structured review fields preserve disagreement and vote', () => {
  const card = parseCard('STANCE: needs context\nOPTION SCORES: A 7 · B 4\nPILLAR SCORE: 6\nCONFIDENCE: 8\nI DISAGREE MOST WITH: Backend Engineer because storage is unresolved\nVOTE: amend\nAMENDMENT OR DISSENT: verify persistence first', ['A', 'B']);
  assert.equal(card.stance, 'needs context');
  assert.equal(card.disagreeWith, 'backend');
  assert.equal(card.vote, 'amend');
  assert.equal(card.pillar, 6);
  assert.equal(card.confidence, 8);
  assert.deepEqual(card.optionScores, { A: 7, B: 4 });
});
