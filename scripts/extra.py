import json, os
from fetch2 import q, vals, chunks, qid
from curated import RAISED
P=json.load(open('raw/_places.json',encoding='utf-8'))
L={r['x']['value'].rsplit('/',1)[-1] for r in json.load(open('raw/_labels.json',encoding='utf-8'))}
need=set()
for r in P:
    for f in ('city','state','country'):
        if f in r: need.add(qid(r[f]['value']))
need-=L
out=[]
for c in chunks(need):
    out+=q("SELECT ?x ?l WHERE { %s ?x rdfs:label ?l FILTER(LANG(?l)='en') }" % vals(c))
json.dump(out,open('raw/_labels2.json','w',encoding='utf-8')); print('labels2',len(out))
titles=" ".join('<https://en.wikipedia.org/wiki/%s>' % t.replace(' ','_') for t in set(RAISED.values()))
r=q("""SELECT ?t ?x ?l ?coord ?state WHERE { VALUES ?t { %s } ?t schema:about ?x . ?x rdfs:label ?l FILTER(LANG(?l)='en')
 OPTIONAL { ?x wdt:P625 ?coord } OPTIONAL { ?x wdt:P131* ?state . ?state wdt:P31 wd:Q35657 } }""" % titles)
json.dump(r,open('raw/_raised.json','w',encoding='utf-8')); print('raised',len(r), len(set(RAISED.values())))
