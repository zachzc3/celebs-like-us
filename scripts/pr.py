import bz2, json, sys
J=lambda n: json.load(open(f'raw/{n}.json',encoding='utf-8'))
ids={r['p']['value'].rsplit('/',1)[1] for f in ('people','people_x','people_y') for r in J(f)}
out={}
with bz2.open(sys.argv[1],'rt',encoding='utf-8') as f:
    for line in f:
        q,_,v=line.partition('\t')
        if q in ids: out[q]=float(v)
json.dump(out,open('raw/_pr.json','w'))
print(len(out),'of',len(ids))
