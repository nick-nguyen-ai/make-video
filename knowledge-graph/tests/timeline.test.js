import { test } from 'node:test';
import assert from 'node:assert/strict';
import { generate, makeUserEvent } from '../src/mock.js';
import { LOOP, LABEL_BOUNDS, GRAPH, projectAll, qAngle, qAxisAngle, qMul, qNorm } from '../src/layout.js';
import { autoCamera, withSides } from '../src/camera.js';
import {
  savePhase, askPhase, counters, feedItems, logLines, folderCards, labelCandidates, placeLabels,
  agentStates, agentObstacles, activeSaves, hubs, closingFade,
} from '../src/timeline.js';

const data = generate(7);
const near = (a, b) => Math.abs(a - b) < 1e-9;

// Text widths as the browser draws them (600 11px Segoe UI, 8px Consolas with 1px spacing), measured once.
const measure = (s) => s.length * 6.4;
const measureCap = (s) => s.length * 5.4;
const measureName = (s) => s.length * 6.7;

test('save phases at their boundaries', () => {
  const ev = { t: 10 };
  assert.equal(savePhase(ev, 9.99), null);
  assert.ok(near(savePhase(ev, 10).fly, 0));
  assert.ok(near(savePhase(ev, 10.5).fly, 1));
  assert.ok(near(savePhase(ev, 10.5).spread, 0));
  assert.ok(near(savePhase(ev, 10.5).wave, 0));
  assert.ok(near(savePhase(ev, 11.3).spread, 1));
  assert.ok(near(savePhase(ev, 11.3).wave, 1));
  assert.ok(near(savePhase(ev, 11.7).strength, 1));
  assert.ok(near(savePhase(ev, 12.3).strength, 0.5));
  assert.equal(savePhase(ev, 12.91), null);
});

test('ask phases at their boundaries', () => {
  const ev = { t: 5 };
  assert.ok(askPhase(ev, 5.2).searching);
  assert.ok(near(askPhase(ev, 5.4).reach, 0));
  assert.ok(near(askPhase(ev, 5.9).reach, 1));
  assert.ok(near(askPhase(ev, 7.6).alpha, 1));
  assert.equal(askPhase(ev, 8.21), null);
});

test('counters never go down, also across the loop seam', () => {
  const live = [makeUserEvent(data, 'price is $59', 50, 1)];
  let prev = counters(data, live, 0);
  for (let t = 0.05; t < LOOP * 3; t += 0.05) {
    const c = counters(data, live, t);
    assert.ok(c.notes >= prev.notes && c.links >= prev.links, `t=${t.toFixed(2)}`);
    prev = c;
  }
});

test('state at a time does not depend on how we got there', () => {
  const live = [makeUserEvent(data, 'Leo joined', 12, 1)];
  const at = (t) => JSON.stringify([counters(data, live, t), feedItems(data, live, t), logLines(data, live, t), folderCards(data, live, t)]);
  const a = at(57.3);
  at(3); at(91.1);
  assert.equal(at(57.3), a);
});

test('feed and log are full right from the start and continue across the seam', () => {
  assert.equal(feedItems(data, [], 0).length, 7);
  assert.equal(logLines(data, [], 0).length, 10);
  const before = feedItems(data, [], LOOP - 0.01).map((i) => i.key);
  const after = feedItems(data, [], LOOP + 0.01).map((i) => i.key);
  assert.deepEqual(after, before); // no event between 39.99 and 40.01, so nothing may change
});

test('scripted regions, hubs and labels are gone at the loop seam', () => {
  assert.equal(activeSaves(data, [], LOOP - 0.01).length, 0);
  assert.ok(closingFade(LOOP - 0.001) < 0.01);
  assert.ok(hubs(data, [], LOOP - 0.001).every((h) => h.alpha < 0.01));
});

test('a typed update flies, lands, lights its region and shows its label', () => {
  const ev = makeUserEvent(data, 'We decided no refunds', 20, 1);
  const live = [ev];
  assert.ok(activeSaves(data, live, 20.2).some((s) => s.ev === ev && s.ph.flying));
  assert.ok(activeSaves(data, live, 20.8).some((s) => s.ev === ev && s.ph.spread > 0));
  assert.ok(hubs(data, live, 21).some((h) => h.note === ev.note));
  assert.ok(labelCandidates(data, live, 21).some((c) => c.note === ev.note));
  assert.ok(feedItems(data, live, 20.1).some((i) => i.key === ev.id && i.who === 'You'));
});

const camAt = (live, t) => autoCamera(data, live, t, false);

test('labels never overlap each other or an agent, in any frame of the loop', () => {
  const proj = new Float64Array(data.positions.length * 3);
  const live = [makeUserEvent(data, 'Launch moved to April 2', 13.3, 1), makeUserEvent(data, 'idea: a podcast', 30.1, 2)];
  let shown = 0, wanted = 0;
  for (let t = 0; t < LOOP; t += 0.1) {
    const q = camAt(live, t);
    projectAll(data.positions, q, proj);
    const agents = agentStates(data, live, t, proj, false, q);
    const obstacles = agentObstacles(agents, measureName);
    const cands = withSides(data, live, labelCandidates(data, live, t), false);
    const placed = placeLabels(cands, proj, measure, measureCap, obstacles, LABEL_BOUNDS);
    wanted += cands.filter((c) => proj[c.note * 3 + 2] > 0).length;
    shown += placed.filter((c) => proj[c.note * 3 + 2] > 0).length;
    assert.ok(placed.length <= 4);
    for (let i = 0; i < placed.length; i++) {
      const a = placed[i].box;
      assert.ok(a.x >= LABEL_BOUNDS.x0 && a.x + a.w <= LABEL_BOUNDS.x1 && a.y >= LABEL_BOUNDS.y0 && a.y + a.h <= LABEL_BOUNDS.y1);
      for (let j = i + 1; j < placed.length; j++) {
        const b = placed[j].box;
        assert.ok(!(a.x < b.x + b.w && b.x < a.x + a.w && a.y < b.y + b.h && b.y < a.y + a.h), `labels touch at t=${t.toFixed(1)}`);
      }
      for (const o of obstacles) assert.ok(!(a.x < o.x + o.w && o.x < a.x + a.w && a.y < o.y + o.h && o.y < a.y + a.h), `label on agent at t=${t.toFixed(1)}`);
    }
  }
  assert.ok(shown / wanted > 0.9, `only ${shown} of ${wanted} label frames found room`);
});

test('a label keeps its side while the ball turns (at most one change in its life)', () => {
  const proj = new Float64Array(data.positions.length * 3);
  const sides = new Map(); // note -> [last side, changes]
  for (let t = 0; t < LOOP; t += 0.05) {
    const q = camAt([], t);
    projectAll(data.positions, q, proj);
    // Agents are left out on purpose: a label stepping aside for a passing agent is wanted (text must not cover an
    // agent, tested above). This test is about the ball's turning, which must not flip labels.
    const placed = placeLabels(withSides(data, [], labelCandidates(data, [], t), false), proj, measure, measureCap, [], LABEL_BOUNDS);
    const now = new Set();
    for (const p of placed) {
      now.add(p.note);
      const s = sides.get(p.note);
      if (!s) sides.set(p.note, [p.side, 0]);
      else if (s[0] !== p.side) { s[0] = p.side; s[1]++; }
    }
    for (const k of [...sides.keys()]) if (!now.has(k)) sides.delete(k); // label gone: its life is over
    for (const [k, s] of sides) assert.ok(s[1] <= 1, `label of ${data.notes[k].label} changed side ${s[1]} times by t=${t.toFixed(2)}`);
  }
});

test('the camera never jumps, also with typed updates at odd times and across the loop seam', () => {
  const live = [makeUserEvent(data, 'Leo joined', 3.37, 1), makeUserEvent(data, 'price is $59', 3.81, 2),
    makeUserEvent(data, 'standup today', 21.05, 3), makeUserEvent(data, 'rival report', 52.6, 4)];
  let prev = camAt(live, 0), worst = 0, worstT = 0;
  for (let t = 0.01; t < LOOP * 2; t += 0.01) {
    const q = camAt(live, t);
    const d = (qAngle(prev, q) * 180) / Math.PI;
    if (d > worst) { worst = d; worstT = t; }
    prev = q;
  }
  assert.ok(worst < 4, `camera moved ${worst.toFixed(2)} degrees in 0.01 s at t=${worstT.toFixed(2)}`);
});

test('the camera is the same however we reach a time', () => {
  const a = camAt([], 23.456);
  camAt([], 5); camAt([], 31.2);
  const b = camAt([], 23.456);
  assert.ok(qAngle(a, b) < 1e-6); // acos near 1 turns float noise into ~1e-8
});

test('while a question is being read, all three notes face the viewer', () => {
  const proj = new Float64Array(data.positions.length * 3);
  for (const ask of data.script.filter((e) => e.kind === 'ask')) {
    for (let l = 1.2; l < 2.6; l += 0.1) {
      projectAll(data.positions, camAt([], ask.t + l), proj);
      for (const id of ask.reads) assert.ok(proj[id * 3 + 2] > 0, `${data.notes[id].label} is behind the ball at t=${(ask.t + l).toFixed(1)}`);
    }
  }
});

test('a scripted save turns its note close to the front by the time its region is lit', () => {
  const proj = new Float64Array(data.positions.length * 3);
  for (const ev of data.saves) {
    projectAll(data.positions, camAt([], ev.t + 1.0), proj);
    const facing = proj[ev.note * 3 + 2] / Math.hypot(...data.positions[ev.note]); // cosine of the angle to the front
    assert.ok(facing > 0.7, `${data.notes[ev.note].label} not facing at t=${(ev.t + 1).toFixed(1)} (${facing.toFixed(2)})`);
  }
});

test('agents and their names stay inside the graph panel from every viewing angle', () => {
  const proj = new Float64Array(data.positions.length * 3);
  const inside = (b) => b.x >= GRAPH.x && b.x + b.w <= GRAPH.x + GRAPH.w && b.y >= GRAPH.y + 34 && b.y + b.h <= GRAPH.y + GRAPH.h;
  let seed = 1;
  const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
  for (let t = 0; t < LOOP * 2; t += 0.1) {
    const cams = [camAt([], t), qNorm(qMul(qAxisAngle([1, 0, 0], (rnd() - 0.5) * Math.PI * 2), qAxisAngle([0, 1, 0], rnd() * Math.PI * 2)))];
    for (const q of cams) {
      projectAll(data.positions, q, proj);
      const agents = agentStates(data, [], t, proj, false, q);
      for (const box of agentObstacles(agents, (s) => s.length * 6.7)) assert.ok(inside(box), `agent box outside the panel at t=${t.toFixed(1)}`);
    }
  }
});

test('a typed update turns its note to face the viewer, and scripted saves do not pull the camera away', () => {
  const proj = new Float64Array(data.positions.length * 3);
  for (const [text, t] of [['We decided no discounts after launch', 12], ['Leo joined the design team', 27.9], ['standup today ran long', 4.3]]) {
    const ev = makeUserEvent(data, text, t, 1);
    for (let l = 1.0; l < 3.5; l += 0.25) {
      projectAll(data.positions, camAt([ev], t + l), proj);
      const facing = proj[ev.note * 3 + 2] / Math.hypot(...data.positions[ev.note]);
      assert.ok(facing > 0.9, `${text}: facing ${facing.toFixed(2)} at +${l.toFixed(2)} s`);
    }
  }
});

test('a typed update just before a question does not stop the question turning to its notes', () => {
  const proj = new Float64Array(data.positions.length * 3);
  for (const ask of data.script.filter((e) => e.kind === 'ask')) {
    for (const before of [0.5, 1.5, 3]) {
      const ev = makeUserEvent(data, 'Leo joined the design team', ask.t - before, 1);
      for (let l = 1.6; l < 2.6; l += 0.1) {
        projectAll(data.positions, camAt([ev], ask.t + l), proj);
        for (const id of ask.reads) {
          assert.ok(proj[id * 3 + 2] > 0, `typed ${before} s before the question at ${ask.t}: ${data.notes[id].label} behind at +${l.toFixed(1)}`);
        }
      }
    }
  }
});

test('clicking picks the front dot over a back dot, honours the tolerance, and a label counts as its note', async () => {
  const { pickNote } = await import('../src/timeline.js');
  const notes = [{ size: 2 }, { size: 2 }, { size: 2 }];
  const proj = Float64Array.from([100, 100, -0.8, 101, 100, 0.6, 300, 300, 0.9]); // note 0 behind, note 1 in front
  assert.equal(pickNote(proj, notes, 100, 100, 8, []), 1);
  assert.equal(pickNote(proj, notes, 112, 100, 8, []), -1);
  assert.equal(pickNote(proj, notes, 112, 100, 14, []), 1);
  assert.equal(pickNote(proj, notes, 50, 50, 8, [{ note: 2, box: { x: 40, y: 40, w: 30, h: 20 } }]), 2);
  assert.equal(pickNote(Float64Array.from([100, 100, -0.8]), [{ size: 2 }], 100, 100, 8, []), 0); // only a back dot: still pickable
});

test('the detail of a note agrees with the feed about who saved it and when', async () => {
  const { noteDetail } = await import('../src/timeline.js');
  const ev = data.saves[3];
  const d = noteDetail(data, [], ev.t + 5, ev.note);
  assert.equal(d.saved.who, feedItems(data, [], ev.t + 5).find((i) => i.key === '0:' + ev.id).who);
  assert.equal(d.saved.ago, 4);
  assert.ok(d.linked.length >= 4 && d.linked.every((l) => data.adj[ev.note].includes(l.id)));
  const typed = makeUserEvent(data, 'We decided the price is $59', 50, 1);
  const dt = noteDetail(data, [typed], 52, typed.note);
  assert.equal(dt.saved.who, 'You');
  assert.equal(dt.saved.text, 'We decided the price is $59');
});

test('the pulse travels along real links: every note with a parent is linked to it and reached after it', () => {
  for (const id of data.named) {
    const reg = data.regions.get(id);
    let withParent = 0;
    for (let k = 0; k < reg.members.length; k++) {
      const p = reg.parent[k];
      if (p < 0) continue;
      withParent++;
      assert.ok(data.adj[reg.members[k]].includes(p), 'parent is not a linked note');
      assert.ok(reg.parentArrive[k] <= reg.arrive[k] + 1e-6, 'a note is reached before its parent');
    }
    assert.ok(withParent / reg.members.length > 0.85, `${data.notes[id].label}: only ${withParent} of ${reg.members.length} notes are reached along links`);
  }
});

test('a typed update becomes a new note beside its hub, linked to it, and counted', async () => {
  const { N_NOTES } = await import('../src/mock.js');
  const { grownLinks, autoZoom, regionNote } = await import('../src/timeline.js');
  const d2 = generate(7);
  const before = counters(d2, [], 21);
  const ev = makeUserEvent(d2, 'We decided the price is $59', 20, 1);
  assert.ok(ev.note >= N_NOTES && ev.hub < N_NOTES && regionNote(ev) === ev.hub);
  const p = d2.positions[ev.note], h = d2.positions[ev.hub];
  const gap = Math.hypot(p[0] - h[0], p[1] - h[1], p[2] - h[2]);
  assert.ok(gap > 0.05 && gap < 0.4 && Math.hypot(...p) <= 1, `gap ${gap}`);
  assert.deepEqual(d2.adj[ev.note], ev.links);
  for (const j of ev.links) assert.ok(d2.adj[j].includes(ev.note));
  assert.equal(grownLinks(d2, [ev], 19.9).filter((g) => g.a === ev.note).length, 0);
  assert.equal(grownLinks(d2, [ev], 22).filter((g) => g.a === ev.note && g.k === 1).length, ev.links.length);
  const after = counters(d2, [ev], 21);
  assert.equal(after.notes - before.notes, 1);
  assert.equal(after.links - before.links, ev.links.length);
  assert.ok(autoZoom(d2, [ev], 21) > 1.12 && autoZoom(d2, [], 0.2) < 1.01);
});

test('every background log line names real notes, and a link line names two notes that are linked', async () => {
  const { ambientSparks } = await import('../src/timeline.js');
  let links = 0;
  for (let t = 0; t < 60; t += 0.4) {
    for (const sp of ambientSparks(data, t + 0.01, 0.4)) {
      for (const id of sp.notes) assert.ok(id >= 0 && id < 1250);
      if (sp.kind === 'link') { links++; assert.ok(data.adj[sp.notes[0]].includes(sp.notes[1])); }
    }
    for (const l of logLines(data, [], t)) assert.ok(l.note >= 0 && data.notes[l.note].title.length > 0);
  }
  assert.ok(links > 40);
});
