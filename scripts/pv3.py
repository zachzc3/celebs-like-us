# Re-fetch daily page views for the top-N by stored total, keeping each day once; writes raw/_views_daily.json {qid: {date: n}}
import json, sys, time, urllib.request, urllib.parse, urllib.error
J=lambda n: json.load(open(f'raw/{n}.json',encoding='utf-8'))
E=J('_enwiki'); E.update(J('_enwiki_x'))
V=J('_views'); N=int(sys.argv[1])
import os
out=json.load(open('raw/_views_daily.json')) if os.path.exists('raw/_views_daily.json') else {}
todo=[p for p in sorted(V,key=lambda p:-V[p])[:N] if p not in out and V[p]]
print(len(todo),'todo',flush=True)
UA={'User-Agent':'celebs-site-builder/0.1 (hobby data project)'}
for i in range(0,len(todo),50):
    batch=todo[i:i+50]; t2p={urllib.parse.unquote(E[p]).replace('_',' '):p for p in batch}; cont={}
    while True:
        prm={'action':'query','format':'json','formatversion':'2','prop':'pageviews','pvipdays':'60','redirects':'1','titles':'|'.join(t2p),**cont}
        url='https://en.wikipedia.org/w/api.php?'+urllib.parse.urlencode(prm)
        for k in range(40):
            try: j=json.loads(urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=60).read()); break
            except urllib.error.HTTPError as e: w=max(int(e.headers.get('Retry-After') or 0),30); print('http',e.code,'wait',w,flush=True); time.sleep(w)
        q=j.get('query',{}); m={x['from']:x['to'] for x in q.get('normalized',[])+q.get('redirects',[])}
        back={}
        for t in t2p:
            u=t
            while u in m: u=m[u]
            back[u]=t
        for pg in q.get('pages',[]):
            t=back.get(pg['title'])
            if t and 'pageviews' in pg: out.setdefault(t2p[t],{}).update({d:v for d,v in pg['pageviews'].items() if v is not None})
        if 'continue' in j: cont=j['continue']; print('continue',list(cont),flush=True)
        else: break
    json.dump(out,open('raw/_views_daily.json','w')); print(i+50,len(todo),flush=True); time.sleep(20)
json.dump(out,open('raw/_views_daily.json','w'))
