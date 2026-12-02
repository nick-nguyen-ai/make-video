#!/usr/bin/env node
/*
 * Fails when the video project points at anything outside this machine: a font, a script, a
 * stylesheet, an image or a sound behind an http(s) address. A render must need nothing but the
 * files in the project and the tools installed here.
 *
 *     node scripts/check_offline.mjs            # this project
 *     node scripts/check_offline.mjs <dir>      # another project
 *
 * Every text file the renderer can load is read (html, js, css, json, svg, ...). The only http(s)
 * strings allowed are the ones in ALLOWED below, each with its reason. new_video.py, build.mjs and
 * hf.mjs all run this check, so a project that would reach the network never renders.
 */
import { readdirSync, readFileSync, statSync } from 'node:fs';
import { extname, join, relative, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const TEXT = new Set(['.html', '.htm', '.js', '.mjs', '.cjs', '.css', '.json', '.svg', '.xml', '.webmanifest']);
const SKIP_DIRS = new Set(['renders', '.hyperframes', 'node_modules', '.git', 'parts']);

// The http(s) strings that are names, not addresses: nothing is ever fetched from them.
const NAMESPACES = [
  'http://www.w3.org/2000/svg',          // SVG namespace (document.createElementNS)
  'http://www.w3.org/1999/xhtml',        // XHTML namespace
  'http://www.w3.org/1999/xlink',        // XLink namespace
  'http://www.w3.org/2000/xmlns/',       // XML namespace for namespace declarations
  'http://www.w3.org/XML/1998/namespace',
  'http://www.w3.org/1998/Math/MathML',
];
// Text that only names an address, in a file the project ships as it is.
const TEXT_ONLY = [
  { file: 'assets/vendor/gsap.min.js', url: 'https://gsap.com', why: 'a link in the text of a GSAP console warning' },
];
// Also allowed: an address inside the licence comment a file starts with (GSAP's header, the kit's
// font credit in kit.css), which is never loaded, and this machine itself (localhost, 127.0.0.1,
// [::1]: the offline guard in hf.mjs).
const LOOPBACK = /^https?:\/\/(localhost|127\.0\.0\.1|\[::1\])([:/]|$)/i;
const ALLOWED = 'XML namespace names, addresses inside the licence comment at the top of a file, this machine (loopback), and TEXT_ONLY in check_offline.mjs';

const URL_RE = /\bhttps?:\/\/[^\s"'`)<>\\]+/gi;
// a protocol-relative address where something is loaded: src="//host/x", url(//host/x), @import "//host"
const RELATIVE_RE = /(?:\b(?:src|href|srcset|poster|data)\s*=\s*["']?|url\(\s*["']?|@import\s+["'])\/\/[a-z0-9.-]+\.[a-z]{2,}/gi;

function leadingComment(text) {
  const t = text.replace(/^﻿/, '');
  const lead = t.length - t.trimStart().length;
  if (!t.startsWith('/*', lead)) return 0;
  const end = t.indexOf('*/', lead + 2);
  return end < 0 ? 0 : end + 2 + (text.length - t.length);
}

function lineOf(text, index) {
  let n = 1;
  for (let i = 0; i < index; i++) if (text.charCodeAt(i) === 10) n++;
  return n;
}

function* files(dir) {
  for (const name of readdirSync(dir)) {
    const path = join(dir, name);
    const st = statSync(path);
    if (st.isDirectory()) { if (!SKIP_DIRS.has(name)) yield* files(path); }
    else if (TEXT.has(extname(name).toLowerCase())) yield path;
  }
}

export function findExternal(root) {
  const found = [];
  for (const path of files(root)) {
    // this file holds the allowances themselves
    if (relative(root, path).split('\\').join('/') === 'scripts/check_offline.mjs') continue;
    const text = readFileSync(path, 'utf8');
    const ext = extname(path).toLowerCase();
    const licence = ['.js', '.mjs', '.cjs', '.css'].includes(ext) ? leadingComment(text) : 0;
    for (const m of text.matchAll(URL_RE)) {
      const url = m[0].replace(/[.,;]+$/, '');
      if (NAMESPACES.includes(url) || LOOPBACK.test(url)) continue;
      if (m.index < licence) continue;
      const file = relative(root, path).split('\\').join('/');
      if (TEXT_ONLY.some((a) => a.file === file && a.url === url)) continue;
      found.push({ file, line: lineOf(text, m.index), url });
    }
    for (const m of text.matchAll(RELATIVE_RE)) {
      found.push({ file: relative(root, path).split('\\').join('/'), line: lineOf(text, m.index), url: m[0] });
    }
  }
  return found;
}

// Prints what it found and returns true when the project is offline.
export function checkOffline(root, { quiet = false } = {}) {
  const found = findExternal(root);
  for (const f of found) console.error(`external address: ${f.file}:${f.line}  ${f.url}`);
  if (found.length) {
    console.error(`${found.length} external address(es) in ${root}. A render must not reach the network: ship the file in the project and point at it with a relative path.`);
    console.error(`(Allowed: ${ALLOWED}.)`);
    return false;
  }
  if (!quiet) console.log(`offline check: no external addresses in ${root}`);
  return true;
}

const same = (a, b) => (process.platform === 'win32' ? resolve(a).toLowerCase() === resolve(b).toLowerCase() : resolve(a) === resolve(b));
if (process.argv[1] && same(fileURLToPath(import.meta.url), process.argv[1])) {
  const root = process.argv[2] || join(fileURLToPath(new URL('.', import.meta.url)), '..');
  process.exitCode = checkOffline(root) ? 0 : 1;
}
