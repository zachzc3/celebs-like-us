# Pre-1800 figures: anyone born before 1800 in 110+ Wikipedia languages, or American in 50+. Suffix _y.
import json, os
from fetch import Q
from fetch2 import q, qid, vals, chunks
J=lambda n: json.load(open(f'raw/{n}.json',encoding='utf-8'))
have={qid(r['p']['value']) for f in ('people','people_x') for r in J(f)}
if not os.path.exists('raw/_old.json'):
    r=q("""SELECT DISTINCT ?p WHERE { ?p wdt:P31 wd:Q5 ; wikibase:sitelinks ?sl ; wdt:P569 ?b . FILTER(YEAR(?b)<1800)
      OPTIONAL { ?p wdt:P27 ?us FILTER(?us IN (wd:Q30, wd:Q179876 , wd:Q174193)) }  FILTER(?sl>=110 || (BOUND(?us) && ?sl>=50)) }""")
    json.dump(r,open('raw/_old.json','w',encoding='utf-8')); print('old',len(r))
old={qid(r['p']['value']) for r in J('_old')}-have
print('new old people',len(old))
EV="{ VALUES ?p { %s } }" % ' '.join('wd:'+x for x in sorted(old))
for name,body in Q.items():
    out=f'raw/{name}_y.json'
    if os.path.exists(out): continue
    r=q("PREFIX psv: <http://www.wikidata.org/prop/statement/value/>\n"+(body % EV))
    json.dump(r,open(out,'w',encoding='utf-8')); print(name,len(r),flush=True)
ALL=have|old
# birth date precision + calendar, for everyone
if not os.path.exists('raw/_bdate.json'):
    res=[]
    for c in chunks(ALL,4000):
        res+=q("""PREFIX psv: <http://www.wikidata.org/prop/statement/value/>
        SELECT ?p ?t ?pr ?cal WHERE { VALUES ?p { %s } ?p p:P569/psv:P569 ?v . ?v wikibase:timeValue ?t ; wikibase:timePrecision ?pr ; wikibase:timeCalendarModel ?cal }""" % ' '.join('wd:'+x for x in c))
    json.dump(res,open('raw/_bdate.json','w',encoding='utf-8')); print('bdate',len(res))
# impact inputs for the old people too
for name,tmpl in [('pos',"SELECT ?p ?pos ?s ?e WHERE { %s ?p p:P39 ?st . ?st ps:P39 ?pos . OPTIONAL { ?st pq:P580 ?s } OPTIONAL { ?st pq:P582 ?e } }"),
                  ('found',"SELECT ?p ?org ?osl WHERE { %s ?org wdt:P112 ?p ; wikibase:sitelinks ?osl . FILTER(?osl>=25) }")]:
    out=f'raw/_{name}_y.json'
    if os.path.exists(out): continue
    r=q(tmpl % ("VALUES ?p { "+" ".join('wd:'+x for x in sorted(old))+" }")); json.dump(r,open(out,'w',encoding='utf-8')); print(name,len(r))
if not os.path.exists('raw/_poskind_y.json'):
    known={qid(r['x']['value']) for r in J('_poskind')}|{qid(r['pos']['value']) for r in J('_pos')}
    pos={qid(r['pos']['value']) for r in J('_pos_y')}-known
    res=[]
    for c in chunks(pos,3000):
        res+=q("SELECT ?x ?k WHERE { %s VALUES ?k { wd:Q48352 wd:Q2285706 } ?x wdt:P279* ?k }" % vals(c))
        res+=q("SELECT ?x ?k WHERE { %s VALUES ?k { wd:Q48352 wd:Q2285706 } ?x wdt:P31/wdt:P279* ?k }" % vals(c))
    json.dump(res,open('raw/_poskind_y.json','w',encoding='utf-8')); print('poskind',len(res))
