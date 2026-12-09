import urllib.error, json, sys, time, urllib.request, urllib.parse, os
EP = "https://qlever.dev/api/wikidata"
PFX = """PREFIX wd: <http://www.wikidata.org/entity/>
PREFIX wdt: <http://www.wikidata.org/prop/direct/>
PREFIX p: <http://www.wikidata.org/prop/>
PREFIX ps: <http://www.wikidata.org/prop/statement/>
PREFIX pq: <http://www.wikidata.org/prop/qualifier/>
PREFIX wikibase: <http://wikiba.se/ontology#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX schema: <http://schema.org/>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
"""
PEOPLE = """{ SELECT DISTINCT ?p WHERE {
  ?p wdt:P31 wd:Q5 ; wikibase:sitelinks ?sl ; wdt:P569 ?bd .
  FILTER(YEAR(?bd) >= 1800)
  OPTIONAL { ?p wdt:P27 ?us . FILTER(?us = wd:Q30) }
  OPTIONAL { ?p wdt:P1399 ?cv }
  OPTIONAL { ?p wdt:P106 ?oc . FILTER(?oc IN (wd:Q484188, wd:Q2159907, wd:Q1059097, wd:Q16533)) }
  OPTIONAL { ?p wdt:P106 ?ath . ?ath wdt:P279* wd:Q2066131 }
  FILTER(?sl >= 110 || (BOUND(?us) && (?sl >= 30 || (BOUND(?ath) && ?sl >= 20) || (BOUND(?cv) && ?sl >= 10) || (BOUND(?oc) && ?sl >= 8))))
} }"""
Q = {
 "people": "SELECT ?p ?name ?desc ?sl ?bd ?dd ?bp ?sex ?img WHERE { %s ?p wikibase:sitelinks ?sl ; wdt:P569 ?bd . OPTIONAL { ?p rdfs:label ?name FILTER(LANG(?name)='en') } OPTIONAL { ?p schema:description ?desc FILTER(LANG(?desc)='en') } OPTIONAL { ?p wdt:P570 ?dd } OPTIONAL { ?p wdt:P19 ?bp } OPTIONAL { ?p wdt:P21 ?sex } OPTIONAL { ?p wdt:P18 ?img } }",
 "cit": "SELECT ?p ?v WHERE { %s ?p wdt:P27 ?v }",
 "occ": "SELECT ?p ?v WHERE { %s ?p wdt:P106 ?v }",
 "rel": "SELECT ?p ?v WHERE { %s ?p wdt:P140 ?v }",
 "orient": "SELECT ?p ?v WHERE { %s ?p wdt:P91 ?v }",
 "edu": "SELECT ?p ?v ?deg ?maj ?start ?end ?why WHERE { %s ?p p:P69 ?st . ?st ps:P69 ?v . OPTIONAL { ?st pq:P512 ?deg } OPTIONAL { ?st pq:P812 ?maj } OPTIONAL { ?st pq:P580 ?start } OPTIONAL { ?st pq:P582 ?end } OPTIONAL { ?st pq:P1534 ?why } }",
 "party": "SELECT ?p ?v WHERE { %s ?p wdt:P102 ?v }",
 "spouse": "SELECT ?p ?v ?s ?e ?why WHERE { %s ?p p:P26 ?st . ?st ps:P26 ?v . OPTIONAL { ?st pq:P580 ?s } OPTIONAL { ?st pq:P582 ?e } OPTIONAL { ?st pq:P1534 ?why } }",
 "nkids": "SELECT ?p ?v WHERE { %s ?p wdt:P1971 ?v }",
 "kids": "SELECT ?p ?v ?sex WHERE { %s ?p wdt:P40 ?v . OPTIONAL { ?v wdt:P21 ?sex } }",
 "sibs": "SELECT ?p ?v WHERE { %s ?p wdt:P3373 ?v }",
 "height": "SELECT ?p ?v ?u WHERE { %s ?p p:P2048/psv:P2048 ?n . ?n wikibase:quantityAmount ?v ; wikibase:quantityUnit ?u }",
 "award": "SELECT ?p ?v WHERE { %s ?p wdt:P166 ?v }",
 "team": "SELECT ?p ?v WHERE { %s ?p wdt:P54 ?v }",
 "conv": "SELECT ?p ?v WHERE { %s ?p wdt:P1399 ?v }",
 "eth": "SELECT ?p ?v WHERE { %s ?p wdt:P172 ?v }",
}
def run(name, body):
    out = f"raw/{name}.json"
    if os.path.exists(out): return
    q = PFX + "PREFIX psv: <http://www.wikidata.org/prop/statement/value/>\n" + (body % PEOPLE)
    data = urllib.parse.urlencode({"query": q}).encode()
    req = urllib.request.Request(EP, data=data, headers={"Accept": "application/sparql-results+json", "User-Agent": "celeb-site-builder/0.1"})
    t = time.time()
    for i in range(40):
        try:
            r = urllib.request.urlopen(req, timeout=300).read(); break
        except urllib.error.HTTPError as e:
            if e.code != 429: print(e.read()[:2000]); raise
            time.sleep(6)
    j = json.loads(r)
    open(out, "w", encoding="utf-8").write(json.dumps(j["results"]["bindings"]))
    time.sleep(4)
    print(name, len(j["results"]["bindings"]), round(time.time()-t,1), flush=True)
for k in (sys.argv[1:] or Q):
    run(k, Q[k])
