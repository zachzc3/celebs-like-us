import json, os
from fetch2 import q, vals, chunks, qid, R
have={qid(r['x']['value']) for f in ('_labels','_labels2') for r in json.load(open(f'raw/{f}.json',encoding='utf-8'))}
need=set()
for r in R['people']:
    if 'name' not in r: need.add(qid(r['p']['value']))
for k,rows in R.items():
    if k.startswith('_'): continue
    for r in rows:
        for f,v in r.items():
            if f!='p' and v['type']=='uri' and '/entity/Q' in v['value'] and qid(v['value']) not in have: need.add(qid(v['value']))
for r in json.load(open('raw/_places.json',encoding='utf-8')):
    for f in ('city','state','country'):
        if f in r and qid(r[f]['value']) not in have: need.add(qid(r[f]['value']))
print(len(need))
out=[]
for c in chunks(need):
    out+=q("SELECT ?x ?l WHERE { %s ?x rdfs:label ?l FILTER(LANG(?l)='mul') }" % vals(c))
json.dump(out,open('raw/_labels_mul.json','w',encoding='utf-8')); print(len(out))
