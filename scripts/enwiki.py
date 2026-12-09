import json
from fetch2 import q, vals, chunks, qid
P={qid(r['p']['value']) for r in json.load(open('raw/people.json',encoding='utf-8'))}
S={qid(r['v']['value']) for r in json.load(open('raw/edu.json',encoding='utf-8'))}
out=[]
for c in chunks(P|S):
    out+=q("SELECT ?x ?t WHERE { %s ?t schema:about ?x ; schema:isPartOf <https://en.wikipedia.org/> }" % vals(c))
m={qid(r['x']['value']):r['t']['value'].rsplit('/wiki/',1)[1] for r in out}
json.dump(m,open('raw/_enwiki.json','w',encoding='utf-8')); print(len(m))
