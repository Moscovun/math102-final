"""data/ + src/ -> index.html (Arabic) and en.html (English)"""
import json,glob,re,random,os,sys
sys.path.insert(0,'scripts')
from qparse import load
# same idea across terms (manual: numbers change, the idea does not)
GROUPS="""242-2 232-16|242-4 233-8|242-7 232-19|242-9 261-12|242-11 243-20|242-13 233-11|242-19 261-7|241-16 251-20|251-11 231-23 223-12|242-3 232-20 243-7 231-5 241-7 252-7|261-15 253-7 251-7|261-8 253-2 231-2|242-15 261-14 251-8 231-22 252-8 222-21|243-8 223-6|242-1 241-4 231-15
253-3 231-12|253-14 251-14|252-3 222-15 243-3 221-16|232-17 251-5 223-2|252-6 241-8 231-20|243-6 223-4|232-7 251-1 222-17 253-5|232-15 251-4 222-22|221-18 233-10|252-13 221-28
252-10 222-18|241-1 221-1|242-6 223-17 222-27|231-18 222-13|243-19 231-1|231-4 243-4|241-10 252-4|241-20 223-22|221-27 222-24|233-3 221-3|253-19 222-3 231-7 232-12|253-6 221-22|241-15 252-15|232-3 251-19|232-11 231-26|232-8 253-1"""
NOKEYS={'f':{'241','242'},'a':{'232'},'b':set()}  # paper without a printed "(correct)" mark: answers worked out and checked
# in data/topics_a and data/topics_b one line holds both languages: arabic ## english
def read_topics(d,en=None):
    topics=[]
    for fn in sorted(glob.glob(f'{d}/*.txt')):
        t={'g':[],'z':[],'b':[],'w':[],'c':[],'d':[],'k':[]}
        for l in open(fn,encoding='utf8'):
            l=l.rstrip('\n')
            if not l: continue
            if en is not None and ' ## ' in l: l=l[0]+' '+l[2:].split(' ## ')[en]
            c,s=l[0],l[2:].strip();two=lambda:[x.strip() for x in s.split('||')]
            if c=='@': t['id'],t['en'],t['ar'],t['rx']=[x.strip() for x in s.split('|')]
            elif c in 'GZWC': t[c.lower()].append(s)
            elif c in 'DK':
                p=two();assert len(p)==2,l;t[c.lower()].append(p)
            elif c in 'HPSBFEV': t['b'].append([c,s])
            elif c=='T': t['b'].append(['T',two()])
            else: raise SystemExit(f'{fn}: {l}')
        topics.append(t)
    return topics
DK=open('data/dhikr.txt',encoding='utf8').read().split('\n')[:-1];assert len(DK)==len(set(DK)) and all(DK)  # stays Arabic in both languages
UI={}
for l in open('src/en.txt',encoding='utf8'):
    if l[0]!='#':
        a,b=l.rstrip('\n').split(' => ',1);assert a not in UI,a;UI[a]=b
hit=set()
def english(s,ui):
    rx=re.compile('|'.join(re.escape(k) for k in sorted(ui,key=len,reverse=True)))
    return rx.sub(lambda m:(hit.add(m[0]),ui[m[0]])[1],s)
# what the pages of the two majors say where the final's pages talk about finals
MAJ=[l.rstrip('\n').split(' => ') for l in open('src/major.txt',encoding='utf8') if l[0]!='#' and l.strip()];assert all(len(x)==3 for x in MAJ),[x for x in MAJ if len(x)!=3];assert all(len({y[-1:]==' ' for y in x})==1 for x in MAJ),'a space at the end was lost';mhit=set()
def major(s,S,ui):
    m={a:(b,c) for a,b,c in MAJ};n={'a':'1','b':'2'}[S];ui.update({b.replace('{N}',n):c.replace('{N}',n) for b,c in m.values()})
    return re.sub('|'.join(re.escape(k) for k in sorted(m,key=len,reverse=True)),lambda x:(mhit.add(x[0]),m[x[0]][0].replace('{N}',n))[1],s)
js=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
rd=lambda f:open('src/'+f,encoding='utf8').read()
# only the drawings of this section go into its pages
def draws(S):
    ids={q.get('dk') or q['id'] for q in ix.values() if q.get('dw')};o=[]
    for l in rd('draws.js').split('\n'):
        m=re.match(r" '(\d{3}\w-\d+)':",l)
        if not m or m[1] in ids or S=='f' and m[1][3]=='f': o.append(l)
        elif m[1][3]==S: raise SystemExit(('drawing without a caption',m[1]))
    if S!='f': o=[l for l in o if not l.startswith("DW['")]
    return '\n'.join(o)
AR_P={'f':'index.html','a':'major1.html','b':'major2.html'};EN_P={'f':'en.html','a':'major1-en.html','b':'major2-en.html'};NAME={'a':'ميجر 1','b':'ميجر 2','f':'الفاينل'}
SECS=[k for k in 'abf' if glob.glob(f'data/x/*{k}.txt') and glob.glob('data/topics'+('' if k=='f' else '_'+k)+'/*.txt')]
ALL=[];used_vd=set()
from collections import Counter
for S in SECS:
    suf='' if S=='f' else '_'+S;NOKEY=NOKEYS[S];topics,topics_en=(read_topics('data/topics'),read_topics('data/topics_en')) if S=='f' else (read_topics('data/topics'+suf,0),read_topics('data/topics'+suf,1))
    def topic(s):
        for i,t in enumerate(topics):
            rx=t['rx'];
            if s in rx.split(',') or (rx[-1] in '.]' and re.match(rx.replace('.','\\.',1),s)): return i
        raise SystemExit('no topic '+s)
    qs=load(S);ix={};X={};lv=dict(l.split() for l in open('data/level.txt'))
    for q in qs:
        k=f"{q['t']}-{q['n']}";q['id']=f"{q['t']}{S}-{q['n']}";q['u']=topic(q['s']);ix[k]=q
        o=q['o'];r=random.Random('m102'+k);p=list(range(5));r.shuffle(p)
        q['o']=[o[i] for i in p];q['a']=p.index(0)
        q['lv']=q.get('lv') or int(lv[q['t']][q['n']-1]);X[k]={f:q.pop(f,None) for f in('vm','bk','st','en','dwt','dwk','gn','chk')};assert 1<=q['lv']<=3,k
        if q['t'] in NOKEY:q['nk']=1
        assert os.path.exists(f"od/{q['id']}.webp"),k
    seen=set()
    gn={}
    for k,x in X.items():
        if x['gn']: gn.setdefault(x['gn'],[]).append(k)
    one=sorted(g for g,v in gn.items() if len(v)<2)
    if one: print(S,'group with one question',one)
    for g,l in enumerate([l.split() for l in GROUPS.replace('\n','|').split('|')] if S=='f' else [v for v in gn.values() if len(v)>1],1):
        ks=l
        for k in ks:
            assert k not in seen,k
            seen.add(k);ix[k]['g']=g;ix[k]['rep']=len({x[:3] for x in ks})
    # textbook clips: section default, question override
    bk={};pg=json.load(open('data/book_pages.json'));mp={}
    for l in open('data/book.txt',encoding='utf8'):
        if l[0]!='#' and l.strip():
            k,_,_,c=[x.strip() for x in l.split('|')];assert pg[k] and os.path.exists(f'bk/{k}.webp'),k;bk[k]=[c,pg[k][0]]
    for l in open('data/book_map.txt',encoding='utf8'):
        if l[0]!='#' and l.strip():
            a,b=l.split(':')
            for k in a.split():
                assert k in ix or '.' in k or S!='f',k;mp[k]=b.split();assert all(x in bk for x in mp[k]),l
    for k,q in ix.items(): q['bk']=X[k]['bk'] or mp.get(k) or mp[q['s']];assert all(x in bk for x in q['bk']),k
    used={x for q in ix.values() for x in q['bk']};bk={k:v for k,v in bk.items() if k in used}
    # videos: every minute must be a real chapter start from videos.json, every question needs at least one
    vd=json.load(open('data/videos.json',encoding='utf8'));SHORT={'tests':'Series Tests','review':'Calculus 2 Final Review','defi':'Definite Integrals','basic':'Basic Integration Rules','inv':'Integrals into Inverse Trig','log':'Rational Functions into Logarithms','csq':'Completing the Square','psr':'Power Series of Functions','ps':'Radius & Interval of Convergence','psdi':'Power Series: Differentiation & Integration','int':'Integral Test','bi':'Basic Integration','evenodd':'Even, Odd, or Neither','surf':'Surface Area of Revolution','rs':'Riemann Sums'}
    sec=lambda s:sum(int(x)*60**i for i,x in enumerate(reversed(s.split(':'))));vm={}
    for l in [*(open('data/video_map.txt',encoding='utf8') if S=='f' else []),*(f"{k}: {' '.join(x['vm'])}" for k,x in X.items() if x['vm'])]:
        if l[0]=='#' or not l.strip(): continue
        a,b=l.split(': ',1)
        for k in a.split():
            assert k in ix and k not in vm,('video map',k);vm[k]=[]
            for r in b.split():
                n,_,m=r.lstrip('~').partition('@');c=[x for x in vd[n]['ch'] if x[0]==m]
                assert bool(c)==bool(m),('no such chapter',k,r)
                assert m or not vd[n]['ch'],('video has chapters, pick one',k,r)
                vm[k].append([n]+([sec(m)] if m else [])+(['~'] if r[0]=='~' else []))
    assert not set(ix)-set(vm),('no video',sorted(set(ix)-set(vm)))
    for k,q in ix.items(): q['v']=vm[k]
    uv={r[0] for v in vm.values() for r in v};used_vd|=uv;vd={n:v for n,v in vd.items() if n in uv}
    VD={n:[v['id'],SHORT.get(n) or re.split(r' - |,| \|',re.sub('^Calculus 2 - ','',v['title']))[0].strip(' -'),v['len'],{sec(a):b for a,b in v['ch']}] for n,v in vd.items()}
    print('videos',len(vd),'questions with an exact minute',sum(any(len(r)>1 and r[1]!='~' for r in v) for v in vm.values()))
    math=lambda x:sorted(re.sub(r'\\text\{.*?\}','',m) for m in x.split('$')[1::2])
    # worked solutions, one line per step: arabic || english || formula
    st={}
    for f in sorted(glob.glob('data/steps/*.txt')) if S=='f' else []:
        for l in open(f,encoding='utf8'):
            l=l.rstrip('\n')
            if l[0]=='#': continue
            if l[0]=='@': k=f"{os.path.basename(f)[:3]}-{l[1:]}";assert k in ix and k not in st,k;st[k]=[];continue
            if l[0]=='=': st[k]=l[1:];continue  # same question as another final
            p=l.split(' || ');assert len(p)==3 and math(p[0])==math(p[1]),(k,l);st[k].append(p)
    for k,x in X.items():
        if x['st']: st[k]=x['st']
        if isinstance(x['st'],list):
            for p in x['st']: assert math(p[0])==math(p[1]),(k,p)
    st={k:st[v] if isinstance(v,str) else v for k,v in st.items()}
    for k,v in st.items(): assert len(v)>1,k;ix[k]['st']=[[a,x] for a,_,x in v]
    print('step by step',len(st))
    for t in topics:
        for c,s in t['b']:
            if c=='E': assert s in ix,(t['id'],s)
    dw={}
    for l in open('data/draw.txt',encoding='utf8') if S=='f' else []:
        if l[0]=='#': continue
        k,a,b=l.rstrip('\n').split(' || ');k=k.replace('f-','-');assert k in ix and k not in dw and math(a)==math(b),('drawing',k);dw[k]=b;ix[k]['dw']=a
    for k,x in X.items():
        if x['dwt']: ix[k]['dw'],dw[k]=x['dwt'];ix[k]['dk']=x['dwk'];assert math(dw[k])==math(ix[k]['dw']),k
    print('drawings',len(dw))
    D=[{k:v for k,v in q.items() if v not in ('',None)} for q in qs]
    # English: same questions and formulas, translated explanations
    AR=re.compile('[\u0600-\u06ff]')
    en={}
    for k,x in X.items():
        for f,v in (x['en'] or {}).items(): en[k,f]=v
    for t in {q['t'] for q in qs}:
        if S!='f' or not os.path.exists(f'data/q_en/{t}f.txt'): continue
        for l in open(f'data/q_en/{t}f.txt',encoding='utf8'):
            l=l.rstrip('\n')
            if l[0]=='@':n=l[1:]
            else:en[f'{t}-{n}','x' if l[0]=='>' else 'w']=l[2:]
    D_en=[]
    for k,q in ix.items():
        e=dict(q)
        for f in 'xw':
            assert bool(q[f])==((k,f) in en),('no English',k,f)
            if q[f]:e[f]=en[k,f];assert math(q[f])==math(e[f]),('formulas differ',k,f)
        if k in st:e['st']=[[b,x] for _,b,x in st[k]]
        if k in dw:e['dw']=dw[k]
        D_en.append({a:b for a,b in e.items() if b not in ('',None)})
    flat=lambda t:[x for c in 'gzwc' for x in t[c]]+[x for c in 'dk' for p in t[c] for x in p]+[y for c,x in t['b'] for y in ([x] if isinstance(x,str) else x)]
    for a,b in zip(topics,topics_en,strict=True):
        A,B=flat(a),flat(b);assert len(A)==len(B) and [c for c,_ in a['b']]==[c for c,_ in b['b']],a['id']
        for x,y in zip(A,B): assert '$' not in x+y or sorted(math(x))==sorted(math(y)) or '||' in x,(a['id'],x,y)
    for out,d,t,en_ in((AR_P[S],D,topics,0),(EN_P[S],D_en,topics_en,1)):
        shell,app=rd('index.html'),rd('app.js').replace('/*DRAWS*/',draws(S)).replace('/*MAJORS*/',rd('majors.js') if S!='f' else 'const MT=null;\n')
        ui=dict(UI)
        if S!='f':
            shell,app=[major(x,S,ui) for x in(shell,app)]
            left=[m for m in re.findall('.{0,30}(?:فاينل|فاينال).{0,30}',shell+app) if 'والفاينل، وكل' not in m];assert not left,('still says final',left)
        shell,app=[x.replace('__SECS__',js([[k,NAME[k],AR_P[k],EN_P[k]] for k in SECS])).replace('__SEC__',S).replace('{{SN}}',NAME[S]) for x in(shell,app)]
        go=json.dumps({k:[AR_P[k],EN_P[k]] for k in SECS if k!='f'})
        shell=shell.replace('/*GO*/','' if en_ else (f"var _p=location.hash?0:{go}[_s.sec],_e=_s.lang==='en';if(_p){{window._go=1;location.replace(_p[+_e])}}else if(_e){{window._go=1;location.replace('en.html'+location.hash)}}" if S=='f' else f"if(_s.lang==='en'){{window._go=1;location.replace('{EN_P[S]}'+location.hash)}}"))
        if en_:
            shell,app=english(shell,ui),english(app,ui)
            left=[m for m in re.findall('.{0,30}[\u0600-\u06ff]+.{0,30}',shell.replace(UI[[k for k in UI if k.startswith('href="__OTHER__" lang')][0]],'')+app+js(d)+js(t))]
            assert not left,('Arabic left in English page',left[:20])
        shell=shell.replace('__OTHER__',AR_P[S] if en_ else EN_P[S])
        h=shell.replace('/*CSS*/',rd('app.css')).replace('__D__',js(d)).replace('__T__',js(t)).replace('__B__',js(bk)).replace('__V__',js(VD)).replace('/*JS*/',app.replace('__DK__',js(DK))).replace('{{NQ}}',str(len(d))).replace('{{NE}}',str(len({q['t'] for q in d})))
        open(out,'w',encoding='utf8').write(h);print(out,len(h.encode())//1024,'KB')
    ALL.append(D+D_en);ALL.append(topics+topics_en)
    print(S,'questions',len(D),'topics',dict(Counter(topics[q['u']]['id'] for q in D)),'levels',dict(Counter(q['lv'] for q in D)))
    for g in sorted({q['g'] for q in D if 'g' in q}):
        l=[q for q in D if q.get('g')==g];v=[q['lv'] for q in l]
        if max(v)-min(v)>1:print('uneven level in a repeat group',[(q['id'],q['lv']) for q in l])
assert used_vd==set(json.load(open('data/videos.json',encoding='utf8'))),'unused videos'
print('unused UI strings',sorted(set(UI)-hit),sorted({x[0] for x in MAJ}-mhit) if len(SECS)>1 else '')
if len(sys.argv)>1:json.dump(ALL,open(sys.argv[1],'w'),ensure_ascii=False)  # for check_tex.js
# offline copy for the installed app: a new version only when a file other than the two pages changes
import glob,hashlib
pages=[p[k] for k in SECS for p in(AR_P,EN_P)];core=pages+['app.webmanifest','vendor/katex/katex.min.css','vendor/katex/katex.min.js']+sorted(glob.glob('vendor/*/fonts/*.woff2')+glob.glob('vendor/alexandria/*.woff2')+glob.glob('img/icon-*.png'))
rest=sorted(glob.glob('od/*.webp')+glob.glob('bk/*.webp')+[f for f in glob.glob('img/*.*') if f not in core]);sw=rd('sw.js')
ver=hashlib.sha1(sw.encode()+b''.join(f.encode()+open(f,'rb').read() for f in core[len(pages):]+rest)).hexdigest()[:10]
open('sw.js','w',encoding='utf8').write(sw.replace('__V__',ver).replace('__PAGES__',json.dumps(pages)).replace('__CORE__',json.dumps(core)).replace('__REST__',json.dumps(rest)))
