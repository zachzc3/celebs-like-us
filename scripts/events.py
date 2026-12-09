# Dated life events for the "At your age" feature: big awards (with the year won), children born (notable children only),
# organizations founded. Raw Wikidata rows go to raw/_ev_*.json; build_events.py turns them into the site's events.json.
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
 'award': """SELECT ?x ?aw ?l ?t WHERE { %s ?x p:P166 ?st . ?st ps:P166 ?aw ; pq:P585 ?t . ?aw rdfs:label ?l FILTER(LANG(?l)='en') }""",
 'child': """SELECT ?x ?c ?l ?t WHERE { %s ?x wdt:P40 ?c . ?c wdt:P569 ?t . ?c rdfs:label ?l FILTER(LANG(?l)='en') }""",
 'found': """SELECT ?x ?o ?l ?t WHERE { %s ?o wdt:P112 ?x ; wdt:P571 ?t . ?o rdfs:label ?l FILTER(LANG(?l)='en') }""",
 'work': """SELECT ?x ?w ?l ?t WHERE { %s ?w wdt:P50|wdt:P175|wdt:P57 ?x ; wdt:P577 ?t ; wikibase:sitelinks ?sl . FILTER(?sl >= 25) ?w rdfs:label ?l FILTER(LANG(?l)='en') }""",
}
for k, body in QS.items():
    f = f'raw/_ev_{k}.json'
    if os.path.exists(f): continue
    out = []
    for i in range(0, len(ids), 1500):
        v = "VALUES ?x { " + " ".join("wd:" + x for x in ids[i:i + 1500]) + " }"
        b = body % v
        if 'wikibase:' in b: b = 'PREFIX wikibase: <http://wikiba.se/ontology#>\n' + b
        out += q(b); print(k, i, len(out), flush=True)
    json.dump(out, open(f, 'w', encoding='utf-8'))
