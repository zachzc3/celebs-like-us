# Turn the raw Wikidata event rows (events.py) + offices (_pos) into events.json for the "At your age" view.
# events.json: {qid: [[date, type, text], ...]}  date = 'YYYY-MM-DD' (exact) or 'YYYY' (year only)
# types: a = won a major award, o = took office, k = had a child, f = founded, w = famous work came out
# (marriages, divorces, TIME100 and deaths come from data.json itself)
import json, re, os, sys, collections
def J(n):
    d = json.load(open(f'raw/{n}.json', encoding='utf-8'))
    for suf in ('_x', '_y'):
        if os.path.exists(f'raw/{n}{suf}.json'): d = d + json.load(open(f'raw/{n}{suf}.json', encoding='utf-8'))
    return d
def qid(u): return u.rsplit('/', 1)[-1]
L = {}
for f in ('_labels3', '_labels_mul', '_labels_y', '_labels_x', '_labels', '_labels2'):
    for r in J(f): L[qid(r['x']['value'])] = r['l']['value']
D = json.load(open(sys.argv[1], encoding='utf-8')); people = {p['id']: p for p in D['people']}
EV = collections.defaultdict(list)
def add(p, date, t, text):
    if p in people and date and not text.startswith('Q'): EV[p].append([date, t, text])
def ymd(v):  # dates from QLever; Jan 1 is usually "year only"
    s = v[:10]
    if s[0] == '-' or not s[:4].isdigit(): return None
    return s[:4] if s[5:] == '01-01' else s
AW = [r'^academy award for|^academy honorary award', r'emmy award', r'grammy', r'^tony award', r'golden globe', r'^nobel|nobel prize|nobel memorial',
      r'pulitzer', r'presidential medal of freedom', r'kennedy center honors', r'congressional gold medal', r'macarthur fellow', r'hall of fame',
      r'most valuable player|\bmvp\b', r'heisman', r'olympic gold medal', r'^(primetime|daytime) emmy', r'^bafta award for|^bafta fellowship',
      r'^palme d.or', r'^booker prize', r'^national book award', r'^turing award', r'^fields medal', r'^time person of the year']
seen = set()
for r in J('_ev_award'):
    p = qid(r['x']['value']); l = r['l']['value']; d = ymd(r['t']['value'])
    if not d or not any(re.search(x, l.lower()) for x in AW): continue
    if re.match(r'^(the )?(golden globes?|grammy awards?|academy awards?|(primetime |daytime )?emmy awards?|tony awards?|nobel prizes?|pulitzer prizes?|bafta awards?)( ceremony)?$', l.lower()): continue
    k = (p, l, d[:4])
    if k in seen: continue
    seen.add(k); add(p, d, 'a', l)
for r in J('_ev_child'):
    d = r['t']['value'][:10]
    if d[:4].isdigit(): add(qid(r['x']['value']), d, 'k', r['l']['value'])
best = {}
for r in J('_ev_found'):
    p = qid(r['x']['value']); d = ymd(r['t']['value'])
    if d: add(p, d, 'f', r['l']['value'])
for r in J('_ev_work'):
    p = qid(r['x']['value']); d = ymd(r['t']['value'])
    if d: add(p, d, 'w', r['l']['value'])
# offices: same rules as build.py for which positions count
STATES = 'alabama|alaska|arizona|arkansas|california|colorado|connecticut|delaware|florida|georgia|hawaii|idaho|illinois|indiana|iowa|kansas|kentucky|louisiana|maine|maryland|massachusetts|michigan|minnesota|mississippi|missouri|montana|nebraska|nevada|new hampshire|new jersey|new mexico|new york|north carolina|north dakota|ohio|oklahoma|oregon|pennsylvania|rhode island|south carolina|south dakota|tennessee|texas|utah|vermont|virginia|washington|west virginia|wisconsin|wyoming'
OFF = {'Q11696', 'Q11699', 'Q11201', 'Q11165895', 'Q4416090', 'Q13218630', 'Q19546'}
HK = set(qid(r['x']['value']) for r in J('_poskind'))
for r in J('_pos'):
    if 's' not in r: continue
    p = qid(r['p']['value']); x = qid(r['pos']['value']); l = L.get(x) or ''; ll = l.lower()
    ok = x in OFF or re.match(r'^governor of (' + STATES + r')$', ll) or re.match(r'^(associate justice of the supreme court of the united states|chief justice of the united states)$', ll) \
        or re.match(r'^united states secretary of|^united states attorney general$|^white house chief of staff$', ll) \
        or re.match(r'^mayor of (new york city|los angeles|chicago|houston|philadelphia|san francisco|boston|minneapolis)$', ll) \
        or (x in HK and not re.search(r'acting|deputy|vice|first lady|spouse|regent|consort', ll))
    d = r['s']['value'][:10]
    if ok and l and d[:4].isdigit(): add(p, d, 'o', l)
out = {}
for p, l in EV.items():
    # one entry per (type, text): keep the earliest (e.g. first term), and at most 12 works per person
    l.sort(); keep = []; s2 = set(); nw = 0
    for d, t, x in l:
        if (t, x) in s2: continue
        if t == 'w':
            nw += 1
            if nw > 12: continue
        s2.add((t, x)); keep.append([d, t, x])
    out[p] = keep
json.dump(out, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
c = collections.Counter(t for l in out.values() for _, t, _ in l)
print(len(out), 'people', dict(c), os.path.getsize(sys.argv[2]) // 1024, 'KB')
for n in ('Q76', 'Q26876', 'Q37079'):
    print(people[n]['n'], out.get(n, [])[:12])
