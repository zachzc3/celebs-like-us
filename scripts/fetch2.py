import json, os, re
from fetch import PFX, EP
import urllib.request, urllib.parse, urllib.error, time
def q(body):
    qq = PFX + body
    data = urllib.parse.urlencode({"query": qq}).encode()
    req = urllib.request.Request(EP, data=data, headers={"Accept": "application/sparql-results+json", "User-Agent": "celeb-site-builder/0.1"})
    for i in range(60):
        try: return json.loads(urllib.request.urlopen(req, timeout=300).read())["results"]["bindings"]
        except urllib.error.HTTPError as e:
            if e.code != 429: print(e.read()[:1500]); raise
            time.sleep(6)
def qid(u): return u.rsplit('/',1)[-1]
R = {k[:-5]: json.load(open('raw/'+k, encoding='utf-8')) for k in os.listdir('raw') if k.endswith('.json') and not k.startswith('_')}
items=set(); places=set(); schools=set()
for k,rows in R.items():
    for r in rows:
        for f,v in r.items():
            if v['type']=='uri' and v['value'].startswith('http://www.wikidata.org/entity/Q') and f!='p':
                items.add(qid(v['value']))
for r in R['people']:
    if 'bp' in r: places.add(qid(r['bp']['value']))
for r in R['edu']: schools.add(qid(r['v']['value']))
def chunks(s,n=1500):
    s=sorted(s); 
    for i in range(0,len(s),n): yield s[i:i+n]
def vals(c): return "VALUES ?x { " + " ".join("wd:"+x for x in c) + " }"
if not os.path.exists('raw/_labels.json'):
    out=[]
    for c in chunks(items):
        out+=q("SELECT ?x ?l WHERE { %s ?x rdfs:label ?l FILTER(LANG(?l)='en') }" % vals(c)); print('labels',len(out),flush=True)
    json.dump(out,open('raw/_labels.json','w',encoding='utf-8'))
if not os.path.exists('raw/_places.json'):
    out=[]
    for c in chunks(places|schools):
        out+=q("""SELECT ?x ?coord ?country ?state ?city WHERE { %s
          OPTIONAL { ?x wdt:P625 ?coord }
          OPTIONAL { ?x wdt:P17 ?country }
          OPTIONAL { ?x wdt:P131* ?state . ?state wdt:P31 wd:Q35657 }
          OPTIONAL { ?x wdt:P131 ?city }
        }""" % vals(c)); print('places',len(out),flush=True)
    json.dump(out,open('raw/_places.json','w',encoding='utf-8'))
if not os.path.exists('raw/_schooltype.json'):
    out=[]
    for c in chunks(schools):
        out+=q("SELECT ?x ?t WHERE { %s ?x wdt:P31 ?t }" % vals(c)); print('stype',len(out),flush=True)
    json.dump(out,open('raw/_schooltype.json','w',encoding='utf-8'))
