"""Decide, for each college a person attended, whether it was undergrad or grad school
and whether they graduated. Sources, strongest first: degree on Wikidata, degree in the
English Wikipedia infobox, Wikidata end cause (dropped out / transfer), dates vs. birth year,
then the order schools are listed in the infobox."""
import re, urllib.parse

UNDER = re.compile(r'^(b\.?a\.?|a\.?b\.?|b\.?s\.?c?\.?|s\.?b\.?|bfa|b\.?f\.?a\.?|bba|b\.?b\.?a\.?|bm|bmus|b\.?mus\.?|barch|b\.?arch\.?|be|beng|b\.?e\.?|bsfs|b\.?s\.?f\.?s\.?|bsn|bsba|bsee|bse|bphil|a\.?a\.?|a\.?s\.?|aas|ba hons?|bachelor.*|associate.*|undergraduate.*)$', re.I)
GRAD = re.compile(r'^(m\.?a\.?|a\.?m\.?|m\.?s\.?c?\.?|s\.?m\.?|mfa|m\.?f\.?a\.?|mba|m\.?b\.?a\.?|mpa|m\.?p\.?a\.?|mpp|mph|m\.?ed\.?|med|march|m\.?arch\.?|mphil|m\.?phil\.?|llm|ll\.?m\.?|llb|ll\.?b\.?|j\.?d\.?|m\.?d\.?|ph\.?\s?d\.?|d\.?phil\.?|ed\.?d\.?|dds|d\.?d\.?s\.?|dmd|th\.?d\.?|m\.?div\.?|mdiv|mm|mmus|m\.?mus\.?|msw|mpa|mia|mpia|mals|mla|meng|m\.?eng\.?|dvm|psyd|d\.?m\.?a\.?|dma|jsd|s\.?j\.?d\.?|master.*|doctor.*|juris.*|graduate.*|postgraduate.*)$', re.I)
LEFT = re.compile(r'dropped out|drop[- ]?out|withdrew|did not graduate|didn\'t graduate|no degree|non[- ]?degree|expelled|left without|transferred|incomplete|attended|did not complete|not graduate', re.I)
GRADNAME = re.compile(r'law school|school of law|law center|business school|school of business|graduate|medical school|school of medicine|college of medicine|medical college|kennedy school|divinity|seminary|theological|wharton|sloan school|booth school|kellogg|haas school|stern school|tuck school|fuqua|fletcher school|school of public|school of international|school of government|dental school|school of dentistry|school of social work|school of journalism|law college', re.I)

def clean(t):
    t = re.sub(r'<ref[^>]*/>', '', t)
    t = re.sub(r'<ref[^>]*>.*?</ref>', '', t, flags=re.S)
    t = re.sub(r'<!--.*?-->', '', t, flags=re.S)
    t = re.sub(r'\{\{\s*(?:small|nowrap|nobr|smaller)\s*\|', '{{', t, flags=re.I)
    return t

def tokens(seg):
    """Degree abbreviations / phrases found in a stretch of infobox text."""
    seg = re.sub(r'\[\[(?:[^|\]]*\|)?([^\]]*)\]\]', r'\1', seg)       # links -> their text
    seg = re.sub(r'[{}]|\b(?:ubl|plainlist|unbulleted list|hlist|flatlist)\b', ' ', seg, flags=re.I)
    out = []
    for m in re.finditer(r'\(([^()]*)\)', seg):
        for part in re.split(r'[,;/&]| and ', m.group(1)):
            part = re.sub(r'\b(1[89]\d\d|20\d\d)s?\b|–|-|\bin\b.*$|\bhons?\.?\b', ' ', part.strip(), flags=re.I).strip(' .')
            if part: out.append(part)
    return out, bool(LEFT.search(seg))

def norm(s):
    s = urllib.parse.unquote(s).replace('_', ' ').strip()
    s = s.split('#')[0]
    return (s[:1].upper() + s[1:]).lower() if s else s

def stem(s):
    s = norm(s)
    s = re.sub(r'^(the )', '', s)
    s = re.sub(r',? (inc\.?)$', '', s)
    return s

def parse_infobox(text, schools):
    """schools: list of (key, label, enwiki_title). Returns {key: {'lev': set, 'left': bool, 'pos': int}}."""
    if not text: return {}
    text = clean(text)
    links = [(m.start(), m.end(), m.group(1), m.group(2) or m.group(1)) for m in re.finditer(r'\[\[([^|\]]+)(?:\|([^\]]*))?\]\]', text)]
    # which links are schools of this person?
    hits = []
    for st, en, tgt, txt in links:
        t1, t2 = stem(tgt), stem(txt)
        best = None
        for key, label, title in schools:
            cands = {stem(label)} | ({stem(title)} if title else set())
            if t1 in cands or t2 in cands:
                best = key; break
        if best is None:
            for key, label, title in schools:
                l = stem(label)
                if len(l) > 6 and (l in t1 or t1 in l or l in t2):
                    best = key; break
        if best is not None:
            hits.append((st, en, best))
    res = {}
    for i, (st, en, key) in enumerate(hits):
        nxt = hits[i + 1][0] if i + 1 < len(hits) else len(text)
        seg = text[en:nxt]
        seg = re.split(r'\n\s*\|', seg)[0]
        toks, left = tokens(seg)
        lev = set()
        for tk in toks:
            if UNDER.match(tk): lev.add('u')
            elif GRAD.match(tk): lev.add('g')
        r = res.setdefault(key, {'lev': set(), 'left': False, 'pos': i, 'deg': False})
        r['lev'] |= lev
        r['deg'] = r['deg'] or bool(lev)
        r['left'] = r['left'] or (left and not lev)
    return res

def deg_level(label):
    if not label: return None
    l = label.lower()
    if re.search(r'bachelor|associate|undergraduate|baccalaur', l): return 'u'
    if re.search(r'master|doctor|juris|laws|ph\.?d|philosophiae|medicine|graduate|habilitation|licentiate|candidate of', l): return 'g'
    return None

def classify(by, entries, info):
    """by: birth year. entries: list of dicts with keys name, title, degs, starts, ends, whys.
    Sets e['lev'] in {'u','g','ug','?'} and e['done'] in {1, 0, -1}."""
    keys = [(i, e['name'], e.get('title')) for i, e in enumerate(entries)]
    ib = parse_infobox(info, keys) if info else {}
    any_ib_deg = any(v['deg'] for v in ib.values())
    for i, e in enumerate(entries):
        lev, done = set(), 0
        for d in e['degs']:
            dl = deg_level(d)
            if dl: lev.add(dl); done = 1
        x = ib.get(i)
        if x:
            if x['lev']: lev |= x['lev']; done = 1
            elif x['left']: done = -1
        if any(w in ('Q780562', 'Q59243176', 'Q5146913', 'Q6060000') for w in e['whys']) and done != 1:
            done = -1
        if 'Q1054021' in e['whys'] and done == 0: done = 1
        if not lev and by:
            st = min(e['starts']) if e['starts'] else None
            en = max(e['ends']) if e['ends'] else None
            if st is not None:
                lev.add('u' if st - by <= 20 else 'g' if st - by >= 22 else '')
            elif en is not None:
                lev.add('u' if en - by <= 23 else 'g' if en - by >= 26 else '')
            lev.discard('')
        if not lev and GRADNAME.search(e['name']): lev.add('g')
        # "Harvard College", "Occidental College", "Yale College": colleges are undergrad schools
        if not lev and re.search(r'\bcollege\b', e['name'], re.I) and not re.search(r'teachers college|college of (law|medicine|physicians)|university college', e['name'], re.I): lev.add('u')
        e['lev'], e['done'] = lev, done
        e['ibpos'] = x['pos'] if x else None
    # infobox listed degrees for some schools but not this one -> attended without a degree here
    if any_ib_deg:
        for i, e in enumerate(entries):
            x = ib.get(i)
            if x and not x['lev'] and e['done'] == 0:
                e['done'] = -1
    # an undergrad school with no degree, when they earned a bachelor's somewhere else -> transferred out
    def same_uni(a, b):
        wa, wb = stem(a).split(), stem(b).split()
        return bool(wa and wb and (wa[0] == wb[0] or ' '.join(wa[:3]) in stem(b) or ' '.join(wb[:3]) in stem(a)))
    for e in entries:
        if e['lev'] == {'u'} and e['done'] == 0:
            if any(o is not e and 'u' in o['lev'] and o['done'] == 1 and not same_uni(o['name'], e['name']) for o in entries):
                e['done'] = -1
    # level from order: before the first bachelor's school -> undergrad, after it -> grad
    upos = [e['ibpos'] for e in entries if e['ibpos'] is not None and 'u' in e['lev']]
    for e in entries:
        if e['lev'] or e['ibpos'] is None: continue
        if upos:
            e['lev'] = {'u'} if e['ibpos'] < min(upos) else {'g'}
    # a lone college with nothing else known is almost always undergrad
    unknown = [e for e in entries if not e['lev']]
    if len(entries) == 1 and unknown: unknown[0]['lev'] = {'u'}
    elif unknown and not any('u' in e['lev'] for e in entries) and len(unknown) == 1: unknown[0]['lev'] = {'u'}
    for e in entries:
        e['lev'] = ''.join(sorted(e['lev'], key='ug'.index)) or '?'
