import json
from fetch2 import q, vals, chunks, qid
T={qid(r['t']['value']) for r in json.load(open('raw/_schooltype.json',encoding='utf-8'))}
out=[]
for c in chunks(T):
    out+=q("SELECT ?x ?l WHERE { %s ?x rdfs:label ?l FILTER(LANG(?l)='en' || LANG(?l)='mul') }" % vals(c))
json.dump(out,open('raw/_labels3.json','w',encoding='utf-8')); print(len(T),len(out))
