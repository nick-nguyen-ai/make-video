"""Merge parts/*.json into components.json and check every rule.

components.json holds components, connections and packets, told apart by "type".
Also checked: only lane and tray components carry "count", and a known_as product name belongs to one entry.
Usage:  python merge.py            check only
        python merge.py --write    merge parts/*.json, refresh vocabulary and schema lists, then check
        python merge.py --back     also list missing reverse confused_with links
"""
import json, re, glob, io, sys

def load(p): return json.load(io.open(p, encoding='utf-8'))
def save(p, o): io.open(p, 'w', encoding='utf-8', newline='\n').write(json.dumps(o, indent=2, ensure_ascii=False) + '\n')

cat = load('catalogue.json'); voc = load('vocabulary.json'); sch = load('components.schema.json')
rows = {r[0]: r for r in cat['rows']}
ents = {e['id']: e for e in load('components.json')}
if '--write' in sys.argv:
    for p in sorted(glob.glob('parts/*.json')):
        for e in load(p): ents[e['id']] = e

err = []
for i, r in rows.items():
    e = ents.get(i)
    if not e: err.append('catalogue id without an entry: ' + i); continue
    for k, col in (('domain', 1), ('base', 2), ('glyph', 3)):
        if e[k] != r[col]: err.append('%s %s is %s, catalogue says %s' % (i, k, e[k], r[col]))
    if e['appearance']['default_fill'] != r[4]: err.append(i + ' fill differs from catalogue')

kind = lambda t: [e for e in ents.values() if e.get('type') == t]
comps = [ents[r[0]] for r in cat['rows'] if r[0] in ents]
out = comps + kind('connection') + kind('packet')
missing_type = [i for i, e in ents.items() if e.get('type') not in ('component', 'connection', 'packet')]
if missing_type: err.append('entries without a valid type: %s' % missing_type)

if '--write' in sys.argv:
    g = dict(voc['glyph'])
    for r in cat['rows']:
        if r[3] not in g: g[r[3]] = r[5]
    used = {e['glyph'] for e in comps}
    voc['glyph'] = {k: g[k] for k in g if k in used}
    voc['component_ids']['drawn'] = [e['id'] for e in comps]
    voc['component_ids']['planned'] = []
    voc['component_ids']['connections'] = [e['id'] for e in kind('connection')]
    voc['component_ids']['packets'] = [e['id'] for e in kind('packet')]
    sch['$defs']['component']['properties']['glyph']['enum'] = list(voc['glyph'])

ci = voc['component_ids']
ids = set(ci['drawn']) | set(ci.get('planned', [])) | set(ci.get('connections', [])) | set(ci.get('packets', []))
conn_ids = set(ci.get('connections', [])); pk_ids = set(ci.get('packets', []))
pattern = sch['$defs']['component']['properties']['not_for']['items']['pattern']
seen = {}; back = []; known = {}
for e in out:
    i = e['id']; t = e['type']
    if 'count' in e and e.get('base') not in voc['count']['allowed_on']: err.append('%s has count, but only %s may count' % (i, ' and '.join(voc['count']['allowed_on'])))
    for k in e.get('known_as', []):
        if k.lower() in known: err.append('product name "%s" is in known_as of both %s and %s' % (k, known[k.lower()], i))
        known[k.lower()] = i
    if len(e['summary'].split()) >= 15: err.append(i + ' summary has 15 words or more')
    for r in e['represents']:
        k = r.lower().strip()
        if k in seen: err.append('noun "%s" is in represents of both %s and %s' % (r, seen[k], i))
        seen[k] = i
        if k.replace(' ', '-') in ids and k.replace(' ', '-') != i: err.append('%s represents another entry id: %s' % (i, r))
    for tg in e['tags']:
        if tg not in voc['tags']: err.append(i + ' unknown tag ' + tg)
    refs = [d['id'] for d in e['confused_with']]
    for n in e['not_for']:
        if not re.match(pattern, n): err.append(i + ' not_for has the wrong form: ' + n); continue
        refs += re.findall(r'[a-z0-9-]+', n[n.rindex('(use ') + 5:-1].replace(' or ', ' '))
    if t == 'component':
        R = e['relations']; refs += R['pairs_with'] + R['can_contain'] + R['contained_by'] + [a for p in R['sits_between'] for a in p]
    elif t == 'connection':
        refs += [x for x in e['allowed_between']['from'] + e['allowed_between']['to'] if x != 'any']
        for p in e['carries']:
            if p not in pk_ids: err.append('%s carries %s, which is not a packet entry' % (i, p))
    else:
        for c in e['carried_by']:
            if c not in conn_ids: err.append('%s carried_by %s, which is not a connection entry' % (i, c))
            elif i not in ents[c]['carries']: err.append('%s says it rides %s, but %s does not carry it' % (i, c, c))
    for r in refs:
        if r not in ids: err.append('%s points to unknown id %s' % (i, r))
        if r == i: err.append(i + ' points to itself')
    if any(ord(ch) > 126 for ch in json.dumps(e, ensure_ascii=False)): err.append(i + ' has non-ASCII text')
    for d in e['confused_with']:
        o = ents.get(d['id'])
        if o and i not in [x['id'] for x in o['confused_with']]: back.append((d['id'], i))
try:
    import jsonschema
    v = jsonschema.Draft202012Validator(sch)
    for n, x in enumerate(v.iter_errors(out)):
        if n < 25: err.append('schema: %s at %s' % (x.message[:160], '/'.join(str(p) for p in x.absolute_path)))
except ImportError:
    err.append('jsonschema is not installed, schema not checked')

if '--write' in sys.argv:
    save('components.json', out); save('vocabulary.json', voc); save('components.schema.json', sch)
print('%d entries: %d components, %d connections, %d packets; %d glyphs' % (len(out), len(comps), len(kind('connection')), len(kind('packet')), len(voc['glyph'])))
print('missing reverse confused_with links:', len(back))
if '--back' in sys.argv:
    for a, b in back: print('  %s should list %s' % (a, b))
print('\n'.join(err) or 'no rule problems')
