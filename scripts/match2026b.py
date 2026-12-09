import json
from fetch2 import q
from time2026 import T2026, ALIAS
names=[(n,c) for c,l in T2026.items() for n in l]
allnames=set()
for n,c in names: allnames.add(n); allnames.update(ALIAS.get(n,[]))
vals=' '.join('"%s"@%s'%(x.replace('"','\\"'),lg) for x in allnames for lg in ('en','mul'))
r=q("""PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
SELECT ?n ?x ?sl ?d WHERE { VALUES ?n { %s } { ?x rdfs:label ?n } UNION { ?x skos:altLabel ?n } ?x wdt:P31 wd:Q5 ; wikibase:sitelinks ?sl . OPTIONAL { ?x schema:description ?d FILTER(LANG(?d)='en') } }""" % vals)
cands={}
for x in r:
    n=x['n']['value']; cands.setdefault(n,{})[x['x']['value'].rsplit('/',1)[1]]=(int(x['sl']['value']),x.get('d',{}).get('value',''))
out={}; miss=[]
for n,c in names:
    cs={}
    for k in [n]+ALIAS.get(n,[]): cs.update(cands.get(k,{}))
    if not cs: miss.append(n); continue
    qq,(sl,d)=max(cs.items(),key=lambda kv:kv[1][0])
    out[n]={'q':qq,'cat':c,'sl':sl,'d':d,'n_cands':len(cs)}
json.dump(out,open('raw/_time2026.json','w',encoding='utf-8'),ensure_ascii=False)
print(len(out),'matched; missing:',miss)
for n,v in sorted(out.items(),key=lambda kv:kv[1]['sl'])[:22]: print(v['sl'],n,'|',v['d'][:70],'| cands',v['n_cands'])
