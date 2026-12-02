import { test } from 'node:test';
import assert from 'node:assert/strict';
import { generate, matchNote, FOLDERS } from '../src/mock.js';

const data = generate(7);

test('same seed gives identical data', () => {
  const again = generate(7);
  assert.deepEqual(again.positions, data.positions);
  assert.deepEqual(Array.from(again.links), Array.from(data.links));
  assert.deepEqual(again.script, data.script);
});

test('every note is inside the ball', () => {
  for (const p of data.positions) assert.ok(Math.hypot(...p) <= 1 + 1e-9);
});

test('links are unique, ordered and not self links', () => {
  const seen = new Set();
  for (let l = 0; l < data.links.length; l += 2) {
    const a = data.links[l], b = data.links[l + 1];
    assert.ok(a < b);
    const k = a + ':' + b;
    assert.ok(!seen.has(k));
    seen.add(k);
  }
  const n = data.links.length / 2;
  assert.ok(n > 2400 && n < 4000, `link count ${n}`);
});

test('every named note has a region of 100 to 220 notes', () => {
  assert.equal(data.named.length, 24);
  for (const id of data.named) {
    const r = data.regions.get(id);
    assert.ok(r.members.length >= 100 && r.members.length <= 220, `${data.notes[id].label}: ${r.members.length}`);
  }
});

test('every ask reads three notes from three folders, saved earlier in the loop', () => {
  const asks = data.script.filter((e) => e.kind === 'ask');
  assert.equal(asks.length, 4);
  for (const a of asks) {
    assert.equal(a.reads.length, 3);
    assert.equal(new Set(a.reads.map((id) => data.notes[id].folder)).size, 3);
    for (const id of a.reads) assert.ok(data.saves.some((s) => s.note === id && s.t + 0.5 < a.t));
  }
});

test('typed text lands in the matching folder', () => {
  const folderOf = (txt) => FOLDERS[matchNote(data, txt).folder].id;
  assert.equal(folderOf('We decided the price is $59'), 'decisions');
  assert.equal(folderOf('Leo joined the design team'), 'people');
  assert.equal(folderOf('Launch moved to April 2'), 'projects');
  assert.equal(folderOf('Competitor report: rival cut prices'), 'sources');
  assert.equal(folderOf('standup today went long'), 'daily');
  assert.equal(folderOf('zzzz qqqq'), 'ideas');
});
