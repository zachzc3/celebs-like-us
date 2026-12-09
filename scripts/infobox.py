import json, re, os, time, urllib.request, urllib.parse, urllib.error
E=json.load(open('raw/_enwiki.json',encoding='utf-8'))
need=sorted({r['p']['value'].rsplit('/',1)[-1] for r in json.load(open('raw/edu.json',encoding='utf-8'))})
need=[p for p in need if p in E]
out_f='raw/_infobox.json'
done=json.load(open(out_f,encoding='utf-8')) if os.path.exists(out_f) else {}
SL={r['p']['value'].rsplit('/',1)[-1]:int(r['sl']['value']) for r in json.load(open('raw/people.json',encoding='utf-8'))}
todo=sorted([p for p in need if p not in done or done[p] is None],key=lambda p:-SL.get(p,0))
print(len(need),'need',len(todo),'todo',flush=True)
UA={'User-Agent':'celebs-site-builder/0.1 (hobby data project; python-urllib)','Accept-Encoding':'gzip'}
FIELD=re.compile(r'^\s*\|\s*(education|alma[_ ]mater|alma_mater|college|university)\s*=',re.I|re.M)
import gzip
def get(params):
    url='https://en.wikipedia.org/w/api.php?'+urllib.parse.urlencode(params)
    for i in range(40):
        try:
            r=urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=120)
            b=r.read()
            if r.headers.get('Content-Encoding')=='gzip': b=gzip.decompress(b)
            return json.loads(b)
        except urllib.error.HTTPError as e:
            wait=max(int(e.headers.get('Retry-After') or 0),30)*(1+i//3)
            print('http',e.code,'wait',wait,flush=True); time.sleep(min(wait,300))
        except Exception as e:
            print('err',e,flush=True); time.sleep(5*(i+1))
    raise SystemExit('gave up')
def extract(w):
    keep=[]
    for m in FIELD.finditer(w):
        nxt=re.search(r'\n\s*\|\s*[a-z_ ]+\s*=',w[m.end():],re.I); keep.append(w[m.start():m.end()+(nxt.start() if nxt else 1500)])
    return '\n'.join(keep)
B=50
for i in range(0,len(todo),B):
    batch=todo[i:i+B]
    t2p={urllib.parse.unquote(E[p]).replace('_',' '):p for p in batch}
    params={'action':'query','prop':'revisions','rvprop':'content','rvslots':'main','titles':'|'.join(t2p),'format':'json','formatversion':2,'redirects':1,'maxlag':5}
    got={}
    while True:
        j=get(params)
        if 'error' in j: print(j['error'].get('code'),flush=True); time.sleep(10); continue
        red={}
        for x in j['query'].get('normalized',[])+j['query'].get('redirects',[]): red[x['to']]=red.get(x['from'],x['from'])
        for pg in j['query']['pages']:
            src=pg['title']
            while src in red and src not in t2p: src=red[src]
            p=t2p.get(src) or t2p.get(pg['title'])
            revs=pg.get('revisions')
            if p and revs: got[p]=extract(revs[0]['slots']['main'].get('content',''))
        if 'continue' in j: params.update(j['continue']); continue
        break
    for p in batch: done[p]=got.get(p,'')
    if True:
        json.dump(done,open(out_f,'w',encoding='utf-8')); print(i+B,len(todo),flush=True)
    time.sleep(25)
json.dump(done,open(out_f,'w',encoding='utf-8')); print('done',len(done), sum(1 for v in done.values() if v),flush=True)
