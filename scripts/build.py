import json, re, collections, urllib.parse
from curated import RAISED, FAN, POL
import os
def J(n):
    d=json.load(open(f'raw/{n}.json',encoding='utf-8'))
    for suf in ('_x','_y'):
        if os.path.exists(f'raw/{n}{suf}.json'):
            x=json.load(open(f'raw/{n}{suf}.json',encoding='utf-8'))
            if isinstance(d,dict): d.update(x)
            else: d=d+x
    return d
def qid(u): return u.rsplit('/',1)[-1]
L={}
for f in ('_labels3','_labels_mul','_labels_y','_labels_x','_labels','_labels2'):
    for r in J(f): L[qid(r['x']['value'])]=r['l']['value']
def lab(v): return L.get(qid(v['value']))
def yr(v):
    m=re.match(r'(-?\d+)-(\d\d)-(\d\d)',v['value']); return m and m.group(0)
# ---- places
PL={}
for r in J('_places'):
    x=qid(r['x']['value']); e=PL.setdefault(x,{})
    if 'coord' in r and 'll' not in e:
        m=re.match(r'Point\(([-\d.eE]+) ([-\d.eE]+)\)',r['coord']['value'],re.I)
        if m: e['ll']=(round(float(m.group(2)),3),round(float(m.group(1)),3))
    if 'state' in r: e['st']=lab(r['state'])
    if 'country' in r and 'co' not in e: e['co']=lab(r['country'])
    if 'city' in r and 'ci' not in e: e['ci']=lab(r['city'])
STYPE=collections.defaultdict(set)
for r in J('_schooltype'): STYPE[qid(r['x']['value'])].add((lab(r['t']) or '').lower())
COLLEGE_NM=r'students league|university|college|institute|conservatory|juilliard|seminary|law|medic|business|graduate|polytechnic|studio|playhouse|dramatic|film|naval academy|military academy|air force academy|coast guard academy|academy of (music|art|dramatic|fine)|school of (art|music|design|the art|visual|drama|dance|theat|nursing|journalism|social|public|government|international|engineering|mines)'
def school_kind(s):
    prep=r'(college|university)[- ]prep(aratory)?'
    t=re.sub(prep,'prep',' | '.join(sorted(STYPE.get(s,())))); nm=re.sub(prep,'prep',L.get(s,'').lower())
    if re.search(r'elementary|primary school|kindergarten|grade school|\bp\.s\. \d', nm): return 2
    if re.search(r'universit|college|conservator|higher education|institute of technology|seminary|law school|business school|medical school|graduate school', t): return 0
    if re.search(r'high school|secondary|preparatory|\bprep\b|boarding school|independent school|private school|day school|k-12|middle school|grammar school|gymnasium|lyc[eé]e|public school|charter school|magnet school|academy', t) and not re.search(COLLEGE_NM, nm): return 1
    if re.search(r'elementary|primary school|kindergarten|grade school|junior school', t+' '+nm) and not re.search(COLLEGE_NM, nm): return 2
    if re.search(r'high school|secondary|preparatory|prep school|day school|\bprep\b|academy|lyc[eé]e|gymnasium|children.s school', nm) and not re.search(COLLEGE_NM, nm): return 1
    if t in ('school','private school') and re.search(r'school$',nm) and not re.search(COLLEGE_NM, nm): return 1
    return 0
def is_hs(s): return school_kind(s)==1
places=[]; pidx={}
def addplace(key,name,ll,st,co):
    if key in pidx: return pidx[key]
    pidx[key]=len(places); places.append([name, ll[0] if ll else None, ll[1] if ll else None, st, co]); return pidx[key]
HOSP=re.compile(r'hospital|medical center|medical centre|clinic|infirmary|sanatorium|sanitarium|maternity|health center|memorial center',re.I)
def P_(x):
    e=PL.get(x,{}); nm=L.get(x,x)
    if HOSP.search(nm) and e.get('ci'): nm=e['ci']; return addplace(('C',nm,e.get('st'),e.get('co')), nm, e.get('ll'), e.get('st'), e.get('co'))
    return addplace(x, nm, e.get('ll'), e.get('st'), e.get('co'))
RA={}
for r in J('_raised'):
    t=urllib.parse.unquote(r['t']['value'].rsplit('/',1)[-1]).replace('_',' ')
    m=re.match(r'Point\(([-\d.eE]+) ([-\d.eE]+)\)',r.get('coord',{}).get('value',''),re.I)
    RA[t]=('R:'+t, r['l']['value'], (round(float(m.group(2)),3),round(float(m.group(1)),3)) if m else None, lab(r['state']) if 'state' in r else None)
# ---- people
people={}
for r in J('people'):
    p=qid(r['p']['value'])
    if p in people:
        e=people[p]
    else:
        e=people[p]={'id':p,'n':r.get('name',{}).get('value',L.get(p,p)),'d':r.get('desc',{}).get('value',''),'s':int(r['sl']['value'])}
    b=yr(r['bd']) if 'bd' in r else None
    if b and ('b' not in e or b<e['b']): e['b']=b
    if 'dd' in r and 'x' not in e: e['x']=yr(r['dd'])
    if 'bp' in r and 'bp' not in e: e['bp']=P_(qid(r['bp']['value']))
    if 'sex' in r and 'g' not in e: e['g']=lab(r['sex'])
    if 'img' in r and 'img' not in e: e['img']=urllib.parse.unquote(r['img']['value'].rsplit('/',1)[-1])
def jul2greg(y,m,d):
    a=(14-m)//12; yy=y+4800-a; mm=m+12*a-3
    jdn=d+(153*mm+2)//5+365*yy+yy//4-32083
    a=jdn+32044; b=(4*a+3)//146097; c=a-146097*b//4; dd=(4*c+3)//1461; e=c-1461*dd//4; mm=(5*e+2)//153
    return 100*b+dd-4800+mm//10, mm+3-12*(mm//10), e-(153*mm+2)//5+1
BD={}
for r in J('_bdate'):
    p=qid(r['p']['value']); pr=int(r['pr']['value'])
    m=re.match(r'(-?\d+)-(\d\d)-(\d\d)',r['t']['value'])
    if not m: continue
    if p not in BD or pr>BD[p][0]: BD[p]=(pr,int(m.group(1)),int(m.group(2)),int(m.group(3)),'Q1985786' in r['cal']['value'])
for p,(pr,y,mo,d,jul) in BD.items():
    e=people.get(p)
    if not e: continue
    # the RDF export already gives Julian-calendar dates in the Gregorian calendar, so no conversion here
    e['b']=f'{y:04d}-{mo:02d}-{d:02d}' if y>=0 else f'-{-y:04d}-{mo:02d}-{d:02d}'
    if pr<11: e['yo']=1
people={k:v for k,v in people.items() if not re.match(r'^Q\d+$',v['n']) and v.get('b')}
for v in people.values():
    v['n']={'Billie Eillish':'Billie Eilish'}.get(v['n'],v['n'])
def multi(name, key, f=lab, lim=None):
    for r in J(name):
        p=qid(r['p']['value'])
        if p not in people: continue
        v=f(r['v']) if callable(f) else None
        if v is None: continue
        lst=people[p].setdefault(key,[])
        if v not in lst and (lim is None or len(lst)<lim): lst.append(v)
multi('cit','cit'); multi('occ','occ'); multi('rel','rel'); multi('orient','ori'); multi('party','party'); multi('conv','conv'); multi('eth','eth'); multi('team','team',lim=6); multi('award','aw')
for e in people.values():
    e['us']= 'United States' in e.get('cit',[]) or 'United States of America' in e.get('cit',[])
# education
import os
from edulevel import classify
ENW=J('_enwiki'); IB=J('_infobox') if os.path.exists('raw/_infobox.json') else {}
META={}
for r in J('edu'):
    p=qid(r['p']['value'])
    if p not in people: continue
    s=qid(r['v']['value']); nm=L.get(s)
    if not nm: continue
    e=people[p]; lst=e.setdefault('edu',[])
    deg=lab(r['deg']) if 'deg' in r else None; maj=lab(r['maj']) if 'maj' in r else None
    hs=is_hs(s)
    m=META.setdefault((p,nm),{'name':nm,'title':urllib.parse.unquote(ENW.get(s,'')).replace('_',' ') or None,'degs':set(),'starts':[],'ends':[],'whys':set()})
    if deg: m['degs'].add(deg)
    for f,k in (('start','starts'),('end','ends')):
        if f in r and re.match(r'\d{4}',r[f]['value']): m[k].append(int(r[f]['value'][:4]))
    if 'why' in r: m['whys'].add(qid(r['why']['value']))
    ex=[x for x in lst if x[0]==nm]
    if ex:
        if deg and not ex[0][1]: ex[0][1]=deg
        if maj and not ex[0][2]: ex[0][2]=maj
        continue
    sk=school_kind(s)
    lst.append([nm,deg,maj,1,PL.get(s,{}).get('st')] if sk==1 else [nm,deg,maj,sk])
    if hs and 'rp' not in e and PL.get(s,{}).get('ci'):
        pe=PL[s]; ck=('HS', pe['ci'], pe.get('st'))
        e['rp']=addplace(ck, pe['ci'], pe.get('ll'), pe.get('st'), pe.get('co')); e['rs']='h'
for p,e in people.items():
    cols=[x for x in e.get('edu',[]) if x[3]==0]
    if not cols: continue
    ents=[META[(p,x[0])] for x in cols]
    classify(int(e['b'][:4]) if e.get('b') else None, ents, IB.get(p))
    for x,m in zip(cols,ents):
        while len(x)<5: x.append(None)
        x.append(m['lev']); x.append(m['done'])
# spouses
for r in J('spouse'):
    p=qid(r['p']['value'])
    if p not in people: continue
    nm=lab(r['v']) or '?'
    s=r['s']['value'][:4] if 's' in r else None; en=r['e']['value'][:4] if 'e' in r else None
    why=(lab(r['why']) or '') if 'why' in r else ''
    c='d' if why in ('divorce','annulment','conscious uncoupling') else 'w' if why.startswith("death of subject's") else 'x' if why.startswith('death') else 's' if 'separation' in why else ('e' if en else '')
    lst=people[p].setdefault('sp',[])
    ex=[x for x in lst if x[0]==nm and x[1]==s]
    if ex: 
        if c and not ex[0][3]: ex[0][3]=c
        continue
    lst.append([nm, int(s) if s and s.lstrip('-').isdigit() else None, int(en) if en and en.lstrip('-').isdigit() else None, c])
for e in people.values():
    if 'sp' in e: e['sp'].sort(key=lambda x:(x[1] is None, x[1] or 0))
for r in J('nkids'):
    p=qid(r['p']['value'])
    if p in people:
        try: people[p]['k']=max(people[p].get('k',0), int(float(r['v']['value'])))
        except: pass
kids=collections.defaultdict(dict)
for r in J('kids'):
    p=qid(r['p']['value'])
    if p in people: kids[p][qid(r['v']['value'])]=lab(r['sex']) if 'sex' in r else None
for p,d in kids.items():
    e=people[p]; e['k']=max(e.get('k',0), len(d))
    e['kg']=[sum(1 for v in d.values() if v=='male'), sum(1 for v in d.values() if v=='female')]
sib=collections.defaultdict(set)
for r in J('sibs'):
    p=qid(r['p']['value'])
    if p in people: sib[p].add(r['v']['value'])
for p,s in sib.items(): people[p]['sib']=len(s)
U={'Q11573':100,'Q174728':1,'Q218593':2.54,'Q3710':30.48}
for r in J('height'):
    p=qid(r['p']['value']); u=qid(r['u']['value'])
    if p in people and u in U and 'h' not in people[p]:
        cm=float(r['v']['value'])*U[u]
        if 120<cm<240: people[p]['h']=round(cm)
# ---- derived categories
CATS=[('inf',r'serial killer|murderer|criminal|mobster|gangster|fraudster|con artist|terrorist|bank robber|drug lord|outlaw|mass murderer|assassin|drug trafficker|crime boss|cult leader|kidnapper|swindler|thief|hitman|spree killer'),
 ('ath',r'player|athlete|boxer|wrestler|swimmer|golfer|racing driver|racecar|tennis|skater|gymnast|sprinter|runner|cyclist|skier|snowboarder|jockey|fighter|martial art|olympic|quarterback|pitcher|bodybuilder|fencer|rower|surfer|track and field|hurdler|jumper|thrower|decathlete|weightlifter|coach|climber|bowler|sport shooter|volleyball|softball|lacrosse'),
 ('mus',r'singer|musician|rapper|songwriter|composer|guitarist|pianist|record producer|drummer|bassist|disc jockey|bandleader|conductor|violinist|saxophonist|trumpeter|organist|cellist|hip hop|music'),
 ('act',r'actor|actress|stunt'),
 ('com',r'comedian|humorist|stand-up'),
 ('dir',r'film director|film producer|television producer|director|filmmaker|animator|cinematographer|showrunner|screenwriter'),
 ('pol',r'politician|governor|legislator|diplomat|judge|jurist|president|senator|statesperson|mayor|civil servant|activist|monarch|emperor|empress|king|queen|pharaoh|sovereign|ruler|caliph|sultan|pope|religious leader|prophet|founder of religion'),
 ('wri',r'writer|novelist|poet|author|playwright|essayist|journalist|columnist|biographer|cartoonist|comics|philosopher|theologian|historian'),
 ('biz',r'businessperson|entrepreneur|business executive|investor|chief executive|banker|financier|industrialist|manufacturer|businessman|businesswoman|philanthropist|real estate'),
 ('sci',r'scientist|physicist|chemist|mathematician|engineer|biologist|astronomer|economist|inventor|astronaut|physician|computer|psychologist|geneticist|biochemist|neuroscientist|statistician|researcher'),
 ('med',r'television presenter|talk show host|radio personality|news anchor|youtuber|influencer|podcaster|television personality|socialite|reality|internet celebrity|model|blogger'),
 ('mil',r'military|(?:^|\| )general(?: \||$)|army general|admiral|soldier|army officer|naval officer|aviator|aircraft pilot'),
 ('art',r'painter|sculptor|photographer|artist|designer|architect|illustrator|fashion'),
]
for e in people.values():
    occ=' | '.join(o.lower() for o in e.get('occ',[]))+' | '+e['d'].lower()
    occs=' | '.join(o.lower() for o in e.get('occ',[])); desc=e['d'].lower().replace('war criminal','')
    other=[c for c,rx in CATS[1:] if re.search(rx, occs)]
    strong=r'serial killer|murderer|terrorist|gangster|mobster|assassin|fraudster|crime boss|cult leader|drug lord|con artist|outlaw|bank robber|killer|ponzi'
    d_inf=re.search(CATS[0][1]+r'|convicted|ponzi|con man|fraudster|embezzler|cult leader|al-qaeda', desc) and not re.search('victim|exonerat|wrongful',desc)
    o_inf=re.search(CATS[0][1], occs) and 'victim' not in desc
    inf=(d_inf and not ({'pol','mil'} & set(other) and not re.search(strong,desc))) or (o_inf and not other)
    cats=(['inf'] if inf else [])+other
    if not cats:
        cats=[c for c,rx in CATS[1:] if re.search(rx, e['d'].lower())][:1] or ['oth']
    e['c']=cats
    e['occ']=sorted(e.get('occ',[]), key=lambda o: not any(re.search(rx,o.lower()) for c,rx in CATS))[:4]
# religion families
RF=[('Catholic',r'cathol'),('Jewish',r'juda|jewish'),('Mormon (LDS)',r'latter-day|mormon'),('Eastern Orthodox',r'orthodox(?!.*juda)|orthodoxy'),('Muslim',r'islam|sunni|shia|muslim'),('Hindu',r'hindu'),('Buddhist',r'buddh|zen'),('Scientology',r'scientolog'),('Christian Science',r'christian science'),("Jehovah's Witness",r'jehovah'),
 ('Protestant',r'protestant|luther|episcopal|baptist|presbyter|methodis|anglican|congregational|evangelic|reformed|quaker|pentecost|united church of christ|disciples of christ|adventist|calvin|nondenomination|church of christ|assemblies of god|holiness|moravian|mennonite|amish|unitarian'),
 ('Christian',r'christian'),('Atheist',r'atheis|irreligion|nonreligious|secular'),('Agnostic',r'agnost'),('Sikh',r'sikh'),('Other',r'.')]
for e in people.values():
    fam=[]
    for r in e.get('rel',[]):
        for f,rx in RF:
            if re.search(rx,r.lower()):
                if f not in fam: fam.append(f)
                break
    if 'Protestant' in fam and 'Christian' in fam: fam.remove('Christian')
    if fam: e['rf']=fam
    jew=any(re.search(r'jew|juda',x.lower()) for x in e.get('rel',[])+e.get('eth',[]))
    if jew: e['jw']=1
    o=' '.join(e.pop('ori',[])).lower()
    if o:
        e['o']=('Asexual' if 'asexual' in o else 'Bisexual/Pansexual' if re.search('bisex|pansex|fluid',o) else 'Gay/Lesbian' if re.search('homosex|lesbian|gay',o) else 'Straight' if 'heterosex' in o else 'Queer/other')
    a=set()
    for w in e.pop('aw',[]):
        lw=w.lower()
        for code,rx in [('Oscar',r'^academy award for|^academy honorary award|academy juvenile award'),('Emmy',r'emmy award'),('Grammy',r'grammy'),('Tony',r'^tony award|special tony'),('Golden Globe',r'golden globe'),('Nobel',r'^nobel|(?<!ig )nobel prize|nobel memorial'),('Pulitzer',r'pulitzer'),('Medal of Freedom',r'presidential medal of freedom'),('Kennedy Center Honors',r'kennedy center honors'),('Walk of Fame',r'walk of fame'),('Hall of Fame',r'hall of fame'),('MVP',r'most valuable player|mvp'),('Heisman',r'heisman'),('Congressional Gold Medal',r'congressional gold medal'),('MacArthur',r'macarthur')]:
            if re.search(rx,lw): a.add(code)
    o2=e.get('occ',[])
    if {'Oscar','Emmy','Grammy','Tony'}<=a: a.add('EGOT')
    if a: e['a']=sorted(a)
    for k in ('rel','eth','cit'):
        if k in e and k!='rel': e.pop(k)
    if 'party' in e:
        e['party']=[x for x in e['party'] if x][:3]
    g=(e.get('g') or '').lower()
    e['g']={'male':'M','female':'F','non-binary':'NB','trans woman':'TW','trans man':'TM','genderfluid':'GF','genderqueer':'GQ'}.get(g,'O' if g else None)
    if e['g'] is None: e.pop('g')
# ---- impact inputs: Time 100, offices, CEO/founder, net worth
from time2026 import T2026
T26=json.load(open('raw/_time2026.json',encoding='utf-8'))
for r in J('_t100'):
    p=qid(r['p']['value'])
    if p in people and 't' in r:
        y=int(r['t']['value'][:4]); l=people[p].setdefault('t1',[])
        if y not in l: l.append(y)
for n,v in T26.items():
    if n in ('Rachel Foster','Luciano Moreira','Sabrina Walter'): continue
    e=people.get(v['q'])
    if e:
        l=e.setdefault('t1',[])
        if 2026 not in l: l.append(2026)
        e['t26']=v['cat']
for e in people.values():
    if 't1' in e: e['t1']=sorted(e['t1'])
HK={}
for r in J('_poskind'): HK.setdefault(qid(r['x']['value']),set()).add(qid(r['k']['value']))
STATES='alabama|alaska|arizona|arkansas|california|colorado|connecticut|delaware|florida|georgia|hawaii|idaho|illinois|indiana|iowa|kansas|kentucky|louisiana|maine|maryland|massachusetts|michigan|minnesota|mississippi|missouri|montana|nebraska|nevada|new hampshire|new jersey|new mexico|new york|north carolina|north dakota|ohio|oklahoma|oregon|pennsylvania|rhode island|south carolina|south dakota|tennessee|texas|utah|vermont|virginia|washington|west virginia|wisconsin|wyoming'
OFF={'Q11696':'POTUS','Q11699':'VPOTUS','Q11201':'SCOTUS','Q11165895':'SCOTUS','Q4416090':'Senator','Q13218630':'Rep','Q19546':'Pope','Q7166256':'First Lady'}
for r in J('_pos'):
    p=qid(r['p']['value']); e=people.get(p)
    if not e: continue
    x=qid(r['pos']['value']); l=(L.get(x) or '').lower(); code=OFF.get(x)
    if not code:
        if re.match(r'^governor of ('+STATES+r')$', l): code='Governor'
        elif re.match(r'^(associate justice of the supreme court of the united states|chief justice of the united states)$', l): code='SCOTUS'
        elif re.match(r'^united states secretary of|^united states attorney general$|^white house chief of staff$', l): code='Cabinet'
        elif re.match(r'^mayor of (new york city|los angeles|chicago|houston|philadelphia|san francisco|boston|minneapolis)$', l): code='Mayor'
        elif x in HK and not re.search(r'acting|deputy|vice|first lady|spouse|regent|consort', l): code='Leader'
    if code:
        o=e.setdefault('of',[])
        if code not in o: o.append(code)
def orgs(name,key):
    tmp={}
    for r in J(name):
        p=qid(r['p']['value'])
        if p in people:
            o=L.get(qid(r['org']['value']))
            if o and not re.match(r'^Q\d+$',o): tmp.setdefault(p,{})[o]=int(r['osl']['value'])
    for p,d in tmp.items(): people[p][key]=sorted(d,key=lambda k:-d[k])[:3]; people[p][key+'s']=max(d.values())
orgs('_ceo','ceo'); orgs('_found','fd')
W={}
for r in J('_worth'):
    p=qid(r['p']['value']); t=r.get('t',{}).get('value','0000')
    if p in people and (p not in W or t>W[p][0]): W[p]=(t,float(r['v']['value']))
for p,(t,v) in W.items():
    if v>=1e8: people[p]['nw']=round(v/1e9,1); people[p]['nwy']=int(t[:4]) if t[:4].isdigit() and t[:4]!='0000' else None
import math
PR=json.load(open('raw/_pr.json'))
xs=[(math.log(e['s']),math.log(PR[p])) for p,e in people.items() if PR.get(p,0)>0 and e['s']>0]
mx=sum(a for a,b in xs)/len(xs); my=sum(b for a,b in xs)/len(xs)
SLOPE=sum((a-mx)*(b-my) for a,b in xs)/sum((a-mx)**2 for a,b in xs); ICPT=my-SLOPE*mx
for p,e in people.items():
    expect=math.exp(ICPT+SLOPE*math.log(max(1,e['s'])))
    # Wikipedia's own founders, staff and editors are linked from every wiki's project pages: no link credit beyond expectation
    cap=0 if re.search(r'wikipedia|wikimedia',e['d'],re.I) else 1.5
    v=min(PR.get(p,0),expect*math.exp(cap))
    y=int(re.match(r'(-?\d+)',e['b']).group(1))
    e['hr']=round(v*math.sqrt(max(15,min(150,2026-y))/70),2)
VW=json.load(open('raw/_views.json',encoding='utf-8')) if os.path.exists('raw/_views.json') else {}
for p,v in VW.items():
    if p in people and v: people[p]['v']=v
# curated
byname={}
for e in people.values():
    if e['n'] not in byname or e['s']>byname[e['n']]['s']: byname[e['n']]=e
miss=[]
for n,t in RAISED.items():
    e=byname.get(n)
    if not e or t not in RA: miss.append(('raised',n)); continue
    k,nm,ll,st=RA[t]; e['rp']=addplace(k,nm,ll,st,'United States'); e['rs']='c'
for n,t in FAN.items():
    e=byname.get(n)
    if e: e['fan']=t
    else: miss.append(('fan',n))
for n,(s,note) in POL.items():
    e=byname.get(n)
    if e: e['pl']=[s,note]
    else: miss.append(('pol',n))
print('missing curated:',miss)
# party lean
for e in people.values():
    ps=' '.join(e.get('party',[])).lower()
    if 'pl' not in e:
        if 'democratic party' in ps and 'republican' not in ps and e.get('us'): e['pl']=['D','Party: Democratic']
        elif 'republican party' in ps and 'democratic' not in ps and e.get('us'): e['pl']=['R','Party: Republican']
    e.pop('party',None)
out=sorted(people.values(), key=lambda e:-e['s'])
for e in out:
    if e.get('rs')=='h' and int(re.match(r'(-?\d+)',e['b']).group(1))<1800: e.pop('rp',None); e.pop('rs',None)  # no 'high school' for the ancients
for e in out:
    if e.get('rp') is not None and e.get('bp') is not None and places[e['rp']][0]==places[e['bp']][0]: e.pop('rp'); e.pop('rs')
json.dump({'places':places,'people':out},open('data.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
import os; print(len(out),'people',len(places),'places',os.path.getsize('data.json')//1024,'KB')
c=collections.Counter(c for e in out for c in e['c']); print(c)
print(sum(1 for e in out if 'rp' in e),'with raised;', sum(1 for e in out if e.get('us')),'US')
for n in ['Michael Jordan','Elizabeth Holmes','Taylor Swift','Ted Bundy','Tom Brady']:
    print(json.dumps(byname.get(n),ensure_ascii=False)[:700])
