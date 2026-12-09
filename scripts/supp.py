# Supplementary fetch: Time 100 people not yet on the site + impact data (offices, CEO, net worth, Time 100 years)
import json, os
from fetch import Q, PFX
from fetch2 import q, qid, vals, chunks
J=lambda n: json.load(open(f'raw/{n}.json',encoding='utf-8'))
have={qid(r['p']['value']) for r in J('people')}
# all Time 100 honorees on Wikidata, with year
if not os.path.exists('raw/_t100.json'):
    r=q("SELECT ?p ?t WHERE { ?p p:P166 ?st . ?st ps:P166 wd:Q604370 . OPTIONAL { ?st pq:P585 ?t } ?p wdt:P31 wd:Q5 }")
    json.dump(r,open('raw/_t100.json','w',encoding='utf-8')); print('t100',len(r))
T=J('_t100'); t26=J('_time2026')
BAD={'Rachel Foster','Luciano Moreira','Sabrina Walter'}
extra={qid(r['p']['value']) for r in T}|{v['q'] for n,v in t26.items() if n not in BAD}
extra-=have
print('extra people',len(extra))
EV="{ VALUES ?p { %s } }" % ' '.join('wd:'+x for x in sorted(extra))
for name,body in Q.items():
    out=f'raw/{name}_x.json'
    if os.path.exists(out): continue
    body=body.replace('wdt:P569 ?bd .','OPTIONAL { ?p wdt:P569 ?bd }') if name=='people' else body
    r=q("PREFIX psv: <http://www.wikidata.org/prop/statement/value/>\n"+(body % EV))
    json.dump(r,open(out,'w',encoding='utf-8')); print(name,len(r),flush=True)
ALL=have|extra
def per(name, tmpl):
    out=f'raw/_{name}.json'
    if os.path.exists(out): return
    res=[]
    for c in chunks(ALL,4000): res+=q(tmpl % ("VALUES ?p { "+" ".join('wd:'+x for x in c)+" }"))
    json.dump(res,open(out,'w',encoding='utf-8')); print(name,len(res),flush=True)
per('pos',"SELECT ?p ?pos ?s ?e WHERE { %s ?p p:P39 ?st . ?st ps:P39 ?pos . OPTIONAL { ?st pq:P580 ?s } OPTIONAL { ?st pq:P582 ?e } }")
per('ceo',"SELECT ?p ?org ?osl WHERE { %s ?org wdt:P169 ?p ; wikibase:sitelinks ?osl . FILTER(?osl>=15) }")
per('found',"SELECT ?p ?org ?osl WHERE { %s ?org wdt:P112 ?p ; wikibase:sitelinks ?osl . FILTER(?osl>=25) }")
per('worth',"SELECT ?p ?v ?t WHERE { %s ?p p:P2218 ?st . ?st psv:P2218 ?n . ?n wikibase:quantityAmount ?v ; wikibase:quantityUnit wd:Q4917 . OPTIONAL { ?st pq:P585 ?t } }".replace('SELECT','PREFIX psv: <http://www.wikidata.org/prop/statement/value/>\nSELECT'))
# which positions are head of state / government
if not os.path.exists('raw/_poskind.json'):
    pos={qid(r['pos']['value']) for r in J('_pos')}
    res=[]
    for c in chunks(pos,3000):
        res+=q("SELECT ?x ?k WHERE { %s VALUES ?k { wd:Q48352 wd:Q2285706 } ?x wdt:P279* ?k }" % vals(c))
        res+=q("SELECT ?x ?k WHERE { %s VALUES ?k { wd:Q48352 wd:Q2285706 } ?x wdt:P31/wdt:P279* ?k }" % vals(c))
    json.dump(res,open('raw/_poskind.json','w',encoding='utf-8')); print('poskind',len(res))
