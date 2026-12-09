import json, os
from fetch2 import q, qid, vals, chunks
J=lambda n: json.load(open(f'raw/{n}.json',encoding='utf-8'))
LF=('_labels','_labels2','_labels3','_labels_mul','_labels_x')
have={qid(r['x']['value']) for f in LF for r in J(f)}
xs=[f[:-5] for f in os.listdir('raw') if f.endswith('_y.json')]
items=set()
for k in xs+['_pos_y','_found_y']:
    for r in J(k):
        for f,v in r.items():
            if v['type']=='uri' and '/entity/Q' in v['value']: items.add(qid(v['value']))
newp={qid(r['p']['value']) for r in J('people_y')}
bps={qid(r['bp']['value']) for r in J('people_y') if 'bp' in r}
sch={qid(r['v']['value']) for r in J('edu_y')}
oldpl={qid(r['x']['value']) for r in J('_places')}
pl=(bps|sch)-oldpl
if not os.path.exists('raw/_places_y.json'):
    out=[]
    for c in chunks(pl):
        out+=q("""SELECT ?x ?coord ?country ?state ?city WHERE { %s OPTIONAL { ?x wdt:P625 ?coord } OPTIONAL { ?x wdt:P17 ?country }
          OPTIONAL { ?x wdt:P131* ?state . ?state wdt:P31 wd:Q35657 } OPTIONAL { ?x wdt:P131 ?city } }""" % vals(c))
    json.dump(out,open('raw/_places_y.json','w',encoding='utf-8')); print('places',len(out))
for r in J('_places_y'):
    for f in ('city','state','country'):
        if f in r: items.add(qid(r[f]['value']))
if not os.path.exists('raw/_schooltype_y.json'):
    out=[]
    oldst={qid(r['x']['value']) for r in J('_schooltype')}
    for c in chunks(sch-oldst): out+=q("SELECT ?x ?t WHERE { %s ?x wdt:P31 ?t }" % vals(c))
    json.dump(out,open('raw/_schooltype_y.json','w',encoding='utf-8')); print('stype',len(out))
for r in J('_schooltype_y'): items.add(qid(r['t']['value']))
need=items-have
if not os.path.exists('raw/_labels_y.json'):
    out=[]
    for c in chunks(need):
        out+=q("SELECT ?x ?l WHERE { %s ?x rdfs:label ?l FILTER(LANG(?l)='en') }" % vals(c))
    got={qid(r['x']['value']) for r in out}
    for c in chunks(need-got):
        out+=q("SELECT ?x ?l WHERE { %s ?x rdfs:label ?l FILTER(LANG(?l)='mul') }" % vals(c))
    json.dump(out,open('raw/_labels_y.json','w',encoding='utf-8')); print('labels',len(out),'of',len(need))
if not os.path.exists('raw/_enwiki_y.json'):
    E=J('_enwiki'); E.update(J('_enwiki_x')); out=[]
    for c in chunks((newp|sch)-set(E)):
        out+=q("SELECT ?x ?t WHERE { %s ?t schema:about ?x ; schema:isPartOf <https://en.wikipedia.org/> }" % vals(c))
    m={qid(r['x']['value']):r['t']['value'].rsplit('/wiki/',1)[1] for r in out}
    json.dump(m,open('raw/_enwiki_y.json','w',encoding='utf-8')); print('enwiki',len(m))
