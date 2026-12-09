# family.json: links between people on the site.  {"e": [[a, b, type, kinship?], ...]}  a, b = QIDs
# type: s = married, p = partners, c = a is b's parent, b = siblings, r = b is a's <kinship> (cousin, grandson, ...)
import json, sys, collections, re
def qid(u): return u.rsplit('/', 1)[-1]
people = {p['id']: p for p in json.load(open(sys.argv[1], encoding='utf-8'))['people']}
pair = {}  # frozenset -> [a, b, t, kin]
RANK = {'c': 0, 's': 1, 'b': 2, 'p': 3, 'r': 4}
def put(a, b, t, kin=None):
    if a == b or a not in people or b not in people: return
    k = frozenset((a, b)); cur = pair.get(k)
    if cur is None or RANK[t] < RANK[cur[2]]: pair[k] = [a, b, t] + ([kin] if kin else [])
for r in json.load(open('raw/_fam.json', encoding='utf-8')):
    x, y, pr = qid(r['x']['value']), qid(r['y']['value']), qid(r['prop']['value'])
    if pr == 'P26': put(x, y, 's')
    elif pr == 'P451': put(x, y, 'p')
    elif pr == 'P40': put(x, y, 'c')
    elif pr in ('P22', 'P25'): put(y, x, 'c')
    elif pr == 'P3373': put(x, y, 'b')
for r in json.load(open('raw/_famrel.json', encoding='utf-8')):
    x, y = qid(r['x']['value']), qid(r['y']['value'])
    kin = r.get('kl', {}).get('value')
    if kin and re.match(r'^Q\d+$', kin): kin = None
    put(x, y, 'r', (kin or 'relative').lower())
E = sorted(pair.values())
json.dump({'e': E}, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
c = collections.Counter(e[2] for e in E); print(len(E), 'links', dict(c))
# components (blood + marriage), biggest first
adj = collections.defaultdict(set)
for a, b, *_ in E: adj[a].add(b); adj[b].add(a)
seen = set(); comps = []
for v in adj:
    if v in seen: continue
    st = [v]; comp = []; seen.add(v)
    while st:
        u = st.pop(); comp.append(u)
        for w in adj[u]:
            if w not in seen: seen.add(w); st.append(w)
    comps.append(comp)
comps.sort(key=len, reverse=True)
print(len(adj), 'people linked;', len(comps), 'groups; sizes', [len(c) for c in comps[:12]])
for c in comps[:8]: print([people[x]['n'] for x in sorted(c, key=lambda x: -people[x]['s'])[:6]])
print(collections.Counter(e[3] for e in E if e[2] == 'r').most_common(15))
