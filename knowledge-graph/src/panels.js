// Writes header numbers, feed, folder cards and log into the page.
// The content comes from timeline.js for a time t; this file only touches the page where something changed.
import { FOLDERS, AGENTS } from './mock.js';
import { easeOutCubic } from './timeline.js';

function esc(s) {
  return String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
}
const fmt = (n) => n.toLocaleString('en-US');
const FEED_GAP = 8;
const LOG_LINE = 19;
const AGE_OPACITY = [1, 1, 0.8, 0.6, 0.4, 0.2, 0.12];

export function createPanels(doc) {
  const $ = (id) => doc.getElementById(id);
  const el = {
    notes: $('stat-notes'), links: $('stat-links'), day: $('day'), status: $('status'),
    feed: $('feed-inner'), log: $('log-inner'), cards: $('cards'),
  };
  const last = { notes: null, links: null, day: null, status: null, feedKeys: '', logKeys: '', cards: '', detail: '' };
  let feedNodes = [], logNodes = [], newestFeedH = 0;

  // Cards are built once; only their text and tint change.
  const cardNodes = new Map();

  function renderFeed(items) {
    el.feed.innerHTML = items.map((it) => {
      if (it.kind === 'save') return `<div class="pill${it.user ? ' you' : ''}" data-key="${esc(it.key)}" data-note="${it.note}"><b>${esc(it.who)}</b> saved → ${esc(it.text)}</div>`;
      if (it.kind === 'ask') return `<div class="pill ask" data-key="${esc(it.key)}">${esc(it.who)} · ${esc(it.text)}</div>`;
      const chips = it.chips.map((f) => `<span class="chip" style="background:var(--f-${FOLDERS[f].id})">${esc(FOLDERS[f].name)}</span>`).join('');
      const ag = AGENTS[it.agent];
      return `<div class="answer" data-key="${esc(it.key)}"><div class="answer-cap"><i style="background:var(--agent-${ag.id})"></i>${esc(ag.name)} · searched, didn't ask you</div>`
        + `<div class="answer-text">${esc(it.text)}</div><div class="chips">${chips}</div></div>`;
    }).join('');
    feedNodes = [...el.feed.children];
    const nl = feedNodes[feedNodes.length - 1];
    newestFeedH = nl ? nl.offsetHeight + FEED_GAP : 0;
  }

  function renderLog(lines) {
    el.log.innerHTML = lines.map((l) =>
      `<div class="log-line${l.save ? ' save' : ''}" data-note="${l.note}"><i style="background:${l.folder < FOLDERS.length ? `var(--f-${FOLDERS[l.folder].id})` : 'var(--dot-pale)'}"></i>`
      + `<span class="clock">${esc(l.clock)}</span><span class="txt">${esc(l.text)}</span></div>`).join('');
    logNodes = [...el.log.children];
  }

  function renderCards(cards) {
    for (const c of cards) {
      let node = cardNodes.get(c.id);
      if (!node) {
        node = doc.createElement('div');
        node.className = 'fcard';
        node.innerHTML = `<div class="fcard-top"><span class="fname" style="color:var(--f-${c.id})">${esc(c.name)}/</span><span class="fcount"></span></div><div class="ffile"></div>`;
        el.cards.appendChild(node);
        cardNodes.set(c.id, node);
      }
      const cnt = node.querySelector('.fcount'), file = node.querySelector('.ffile');
      const ct = `${c.count} notes`, ft = `+ ${c.file}`;
      if (cnt.textContent !== ct) cnt.textContent = ct;
      if (file.textContent !== ft) file.textContent = ft;
      const t = Math.round(c.tint * 100) / 100;
      if (node.dataset.tint !== String(t)) {
        node.dataset.tint = String(t);
        node.style.borderColor = t > 0 ? `color-mix(in srgb, var(--f-${c.id}) ${Math.round(t * 85)}%, var(--hair))` : '';
        node.style.background = t > 0 ? `color-mix(in srgb, var(--f-${c.id}) ${Math.round(t * 10)}%, var(--card-bg))` : '';
      }
    }
  }

  // A message in the feed or a line in the log opens the note it is about.
  let pick = null;
  const onClick = (e) => {
    const node = e.target.closest('[data-note]');
    if (node && pick) pick(parseInt(node.dataset.note, 10));
  };
  el.feed.addEventListener('click', onClick);
  el.log.addEventListener('click', onClick);

  return {
    onPick(fn) { pick = fn; },
    update(s) {
      if (s.counters.notes !== last.notes) { last.notes = s.counters.notes; el.notes.textContent = fmt(s.counters.notes); }
      if (s.counters.links !== last.links) { last.links = s.counters.links; el.links.textContent = fmt(s.counters.links); }
      if (s.counters.day !== last.day) { last.day = s.counters.day; el.day.textContent = `day ${s.counters.day}`; }
      if (s.status !== last.status) { last.status = s.status; el.status.textContent = s.status; }

      const fk = s.feed.map((i) => i.key).join('|');
      if (fk !== last.feedKeys) { last.feedKeys = fk; renderFeed(s.feed); }
      // Newest item slides up and fades in; the whole list moves with it so nothing jumps.
      const newest = s.feed[s.feed.length - 1];
      const p = newest ? easeOutCubic(newest.p) : 1;
      el.feed.style.transform = `translateY(${((1 - p) * newestFeedH).toFixed(2)}px)`;
      const n = feedNodes.length;
      feedNodes.forEach((node, i) => {
        const age = n - 1 - i;
        const base = s.feed[i].kind === 'answer' ? 1 : AGE_OPACITY[Math.min(age, AGE_OPACITY.length - 1)];
        node.style.opacity = String(age === 0 ? base * p : base);
      });

      const lk = s.log.map((l) => l.key).join('|');
      if (lk !== last.logKeys) { last.logKeys = lk; renderLog(s.log); }
      const lp = s.log[0] ? easeOutCubic(s.log[0].p) : 1;
      el.log.style.transform = `translateY(${((lp - 1) * LOG_LINE).toFixed(2)}px)`;
      logNodes.forEach((node, i) => {
        const base = 1 - (i / Math.max(1, logNodes.length - 1)) * 0.85;
        node.style.opacity = String(i === 0 ? base * lp : base);
      });

      const ck = JSON.stringify(s.cards);
      if (ck !== last.cards) { last.cards = ck; renderCards(s.cards); }
    },
    // Show the detail of one note (or close it with null). Built with textContent only: titles and quotes
    // can contain text someone typed.
    detail(d, onPick) {
      const box = doc.getElementById('detail'), body = doc.getElementById('detail-body');
      if (!d) { if (!box.hidden) { box.hidden = true; last.detail = ''; } return; }
      const sig = JSON.stringify(d);
      if (sig === last.detail) return;
      const reopened = box.hidden || !last.detail.startsWith('{"id":' + d.id + ',');
      last.detail = sig;
      box.hidden = false;
      const el = (tag, cls, text) => { const n = doc.createElement(tag); if (cls) n.className = cls; if (text !== undefined) n.textContent = text; return n; };
      const folderVar = (f) => (f < FOLDERS.length ? `var(--f-${FOLDERS[f].id})` : 'var(--dot-dark)');
      body.textContent = '';
      const path = el('div', 'd-path');
      const fo = el('span', 'd-folder', d.folderName); fo.style.color = folderVar(d.folder);
      path.append(fo, el('span', 'd-file', d.file));
      body.append(path, el('h3', 'd-title', d.title));
      const meta = el('div', 'd-meta');
      if (d.saved) {
        const dot = el('i');
        dot.style.background = d.saved.agent >= 0 ? `var(--agent-${AGENTS[d.saved.agent].id})` : 'var(--accent)';
        const ago = d.saved.ago < 60 ? `${d.saved.ago} s ago` : `${Math.floor(d.saved.ago / 60)} min ago`;
        meta.append(dot, doc.createTextNode(`Saved by ${d.saved.who} · ${ago}`));
      } else {
        meta.append(doc.createTextNode(`No changes since the page opened · ${d.linked.length} links`));
      }
      body.append(meta, el('p', 'd-summary', d.summary));
      if (d.saved && d.saved.text) body.append(el('div', 'd-quote', `“${d.saved.text}”`));
      body.append(el('div', 'd-linked-head', `LINKED NOTES · ${d.linked.length}`));
      const grid = el('div', 'd-linked');
      for (const l of d.linked) {
        const b = el('button', 'd-link'); b.type = 'button';
        const i = el('i'); i.style.background = folderVar(l.folder);
        const t = el('span'); t.append(el('b', '', l.title), el('small', '', l.folderName));
        b.append(i, t);
        b.addEventListener('click', () => onPick(l.id));
        grid.append(b);
      }
      body.append(grid);
      if (reopened) body.scrollTop = 0;
    },
    // Element whose left edge a signal starts from, or null.
    feedElement(key) {
      return feedNodes.find((node) => node.dataset.key === key) || null;
    },
  };
}
