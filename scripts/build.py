"""data/ + src/ -> index.html"""
import json,glob,re,random,os,sys
sys.path.insert(0,'scripts')
from qparse import load
# same idea across terms (manual: numbers change, the idea does not)
GROUPS="""241-16 251-20|251-11 231-23 223-12|232-20 243-7 231-5 241-7 252-7|253-7 251-7|253-2 231-2|251-8 231-22 252-8 222-21|243-8 223-6|241-4 231-15
253-3 231-12|253-14 251-14|252-3 222-15 243-3 221-16|232-17 251-5 223-2|252-6 241-8 231-20|243-6 223-4|232-7 251-1 222-17 253-5|232-15 251-4 222-22|221-18 233-10|252-13 221-28
252-10 222-18|241-1 221-1|223-17 222-27|231-18 222-13|243-19 231-1|231-4 243-4|241-10 252-4|241-20 223-22|221-27 222-24|233-3 221-3|253-19 222-3 231-7 232-12|253-6 221-22|241-15 252-15|232-3 251-19|232-11 231-26|232-8 253-1"""
NOKEY={'241'}  # paper without a printed "(correct)" mark: answers worked out and checked
topics=[]
for fn in sorted(glob.glob('data/topics/*.txt')):
    t={'g':[],'z':[],'b':[],'w':[],'c':[],'d':[],'k':[]}
    for l in open(fn,encoding='utf8'):
        l=l.rstrip('\n')
        if not l: continue
        c,s=l[0],l[2:].strip();two=lambda:[x.strip() for x in s.split('||')]
        if c=='@': t['id'],t['en'],t['ar'],t['rx']=[x.strip() for x in s.split('|')]
        elif c in 'GZWC': t[c.lower()].append(s)
        elif c in 'DK':
            p=two();assert len(p)==2,l;t[c.lower()].append(p)
        elif c in 'HPSBFEV': t['b'].append([c,s])
        elif c=='T': t['b'].append(['T',two()])
        else: raise SystemExit(f'{fn}: {l}')
    topics.append(t)
def topic(s):
    for i,t in enumerate(topics):
        rx=t['rx'];
        if s==rx or (not s==rx and rx[-1] in '.]' and re.match(rx.replace('.','\\.',1),s)): return i
    raise SystemExit('no topic '+s)
qs=load();ix={}
for q in qs:
    k=f"{q['t']}-{q['n']}";q['id']=f"{q['t']}f-{q['n']}";q['u']=topic(q['s']);ix[k]=q
    o=q['o'];r=random.Random('m102'+k);p=list(range(5));r.shuffle(p)
    q['o']=[o[i] for i in p];q['a']=p.index(0)
    if q['t'] in NOKEY:q['nk']=1
    assert os.path.exists(f"od/{q['id']}.webp"),k
seen=set()
for g,l in enumerate(GROUPS.replace('\n','|').split('|'),1):
    ks=l.split()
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
            assert k in ix or '.' in k,k;mp[k]=b.split();assert all(x in bk for x in mp[k]),l
for k,q in ix.items(): q['bk']=mp.get(k) or mp[q['s']]
used={x for q in ix.values() for x in q['bk']};print('unused clips',sorted(set(bk)-used));bk={k:v for k,v in bk.items() if k in used}
for t in topics:
    for c,s in t['b']:
        if c=='E': assert s in ix,(t['id'],s)
D=[{k:v for k,v in q.items() if v not in ('',None)} for q in qs]
js=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
rd=lambda f:open('src/'+f,encoding='utf8').read()
h=rd('index.html').replace('/*CSS*/',rd('app.css')).replace('__D__',js(D)).replace('__T__',js(topics)).replace('__B__',js(bk)).replace('/*JS*/',rd('app.js')).replace('{{NQ}}',str(len(D))).replace('{{NE}}',str(len({q['t'] for q in D})))
open('index.html','w',encoding='utf8').write(h)
if len(sys.argv)>1:json.dump([D,topics],open(sys.argv[1],'w'),ensure_ascii=False)  # for check_tex.js
from collections import Counter
print('questions',len(D),'topics',Counter(topics[q['u']]['id'] for q in D),'KB',len(h.encode())//1024)
