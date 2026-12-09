# Page views for the last 60 days via the MediaWiki API, 50 titles per request (much lighter than per-article REST calls)
import json, os, time, urllib.request, urllib.parse, urllib.error
J=lambda n: json.load(open(f'raw/{n}.json',encoding='utf-8'))
E=J('_enwiki'); E.update(J('_enwiki_x'))
P=sorted({r['p']['value'].rsplit('/',1)[1] for f in ('people','people_x') for r in J(f)} & set(E))
out_f='raw/_views.json'
done=json.load(open(out_f,encoding='utf-8')) if os.path.exists(out_f) else {}
todo=[p for p in P if p not in done]
print(len(P),'people',len(todo),'todo',flush=True)
UA={'User-Agent':'celebs-site-builder/0.1 (hobby data project)'}
B=50
for i in range(0,len(todo),B):
    batch=todo[i:i+B]; t2p={urllib.parse.unquote(E[p]).replace('_',' '):p for p in batch}
    got={}; cont={}
    while True:
        prm={'action':'query','format':'json','formatversion':'2','prop':'pageviews','pvipdays':'60','redirects':'1','titles':'|'.join(t2p),**cont}
        url='https://en.wikipedia.org/w/api.php?'+urllib.parse.urlencode(prm)
        j=None
        for k in range(40):
            try: j=json.loads(urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=60).read()); break
            except urllib.error.HTTPError as e:
                w=max(int(e.headers.get('Retry-After') or 0),30)*(1+k//3); print('http',e.code,'wait',w,flush=True); time.sleep(min(w,300))
            except Exception as e: print('err',e,flush=True); time.sleep(10)
        q=j.get('query',{}); m={x['from']:x['to'] for x in q.get('normalized',[])+q.get('redirects',[])}
        back={}
        for t in t2p:
            u=t
            while u in m: u=m[u]
            back[u]=t
        for pg in q.get('pages',[]):
            t=back.get(pg['title'])
            if t and 'pageviews' in pg: got[t2p[t]]=got.get(t2p[t],0)+sum(v or 0 for v in pg['pageviews'].values())
        if 'continue' in j: cont=j['continue']
        else: break
    for p in batch: done[p]=got.get(p,0)
    json.dump(done,open(out_f,'w',encoding='utf-8')); print(i+B,len(todo),flush=True)
    time.sleep(20)
print('done',len(done),sum(1 for v in done.values() if v),flush=True)
