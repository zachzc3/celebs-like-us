# Family and romance links from Wikidata for everyone on the site: spouse, partner, child, father, mother, sibling,
# and "relative" with its kinship (cousin, grandson, ...). Raw rows -> raw/_fam.json and raw/_famrel.json;
# build_family.py keeps only links where both people are on the site.
import json, os, sys, time, urllib.request, urllib.parse, urllib.error
EP = "https://qlever.dev/api/wikidata"
PFX = """PREFIX wd: <http://www.wikidata.org/entity/>
PREFIX wdt: <http://www.wikidata.org/prop/direct/>
PREFIX p: <http://www.wikidata.org/prop/>
PREFIX ps: <http://www.wikidata.org/prop/statement/>
PREFIX pq: <http://www.wikidata.org/prop/qualifier/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
"""
def q(body):
    data = urllib.parse.urlencode({"query": PFX + body}).encode()
    req = urllib.request.Request(EP, data=data, headers={"Accept": "application/sparql-results+json", "User-Agent": "celeb-site-builder/0.1"})
    for i in range(30):
        try: return json.loads(urllib.request.urlopen(req, timeout=300).read())["results"]["bindings"]
        except urllib.error.HTTPError as e:
            if e.code != 429: print(e.read()[:800]); raise
            time.sleep(6)
        except Exception as e:
            print('retry', e); time.sleep(10)
ids = sorted(p['id'] for p in json.load(open(sys.argv[1], encoding='utf-8'))['people'])
QS = {
 '_fam': """SELECT ?x ?prop ?y WHERE { %s VALUES ?prop { wdt:P26 wdt:P451 wdt:P40 wdt:P22 wdt:P25 wdt:P3373 } ?x ?prop ?y }""",
 '_famrel': """SELECT ?x ?y ?kl WHERE { %s ?x p:P1038 ?st . ?st ps:P1038 ?y . OPTIONAL { ?st pq:P1039 ?k . ?k rdfs:label ?kl FILTER(LANG(?kl)='en') } }""",
}
for k, body in QS.items():
    f = f'raw/{k}.json'
    if os.path.exists(f): continue
    out = []
    for i in range(0, len(ids), 1500):
        out += q(body % ("VALUES ?x { " + " ".join("wd:" + x for x in ids[i:i + 1500]) + " }")); print(k, i, len(out), flush=True)
    json.dump(out, open(f, 'w', encoding='utf-8'))
