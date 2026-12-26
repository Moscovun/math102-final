"""Numeric check of the step-by-step lines: every a=b=c chain is evaluated at sample points.
Lines the small parser cannot read (words, limits, unknown functions) are counted as skipped."""
import re,glob,math,sys
import numpy as np
V={'x':.37,'u':.41,'t':.43,'n':7.,'k':5.,'y':.3,'\\theta':.52,'p':3.,'a':.6,'b':.7,'N':9.,'i':3.,'s':.8}
TOK=re.compile(r'\\operatorname\{\w+\}|\\[a-zA-Z]+|\\.|ONE|TO|\d+\.\d+|\d+|[a-zA-Z]|\S')
FN={'sin':np.sin,'cos':np.cos,'tan':np.tan,'sec':lambda z:1/np.cos(z),'csc':lambda z:1/np.sin(z),'cot':lambda z:1/np.tan(z),
'ln':np.log,'arctan':np.arctan,'arcsin':np.arcsin,'sinh':np.sinh,'cosh':np.cosh}
INV={'sin':np.arcsin,'tan':np.arctan,'sec':lambda z:np.arccos(1/z)}
class Bad(Exception):pass
GX,GW=np.polynomial.legendre.leggauss(120)
def quad(f,a,b):
    # tanh-sinh style map copes with endpoint singularities
    if np.isinf(b) and np.isinf(a): return quad(f,a,0.)+quad(f,0.,b)
    if np.isinf(b): return quad(lambda z:f(a+z/(1-z))/(1-z)**2,0.,1.)
    if np.isinf(a): return quad(lambda z:f(b-z/(1-z))/(1-z)**2,0.,1.)
    T=3.0;h=GX*T;g=np.tanh(np.pi/2*np.sinh(h));w=np.pi/2*np.cosh(h)/np.cosh(np.pi/2*np.sinh(h))**2*T*GW
    return float(np.sum(w*np.array([f((a+b)/2+(b-a)/2*z) for z in g]))*(b-a)/2)
class P:
    def __init__(s,t):s.t=t;s.i=0
    def pk(s,k=0):return s.t[s.i+k] if s.i+k<len(s.t) else None
    def nx(s):
        c=s.pk()
        if c is None:raise Bad
        s.i+=1;return c
    def ex(s,c):
        if s.nx()!=c:raise Bad
    def arg(s):
        if s.pk()=='{':
            s.nx();e=s.add();s.ex('}');return e
        c=s.pk()
        if c and re.fullmatch(r'\d\d+',c):s.t[s.i:s.i+1]=[c[0],c[1:]]   # \frac14, x^23: one digit only
        return s.base()
    def free(s):
        # variables left once integrals, sums and brackets with limits have used theirs up
        fr=set();e=s.e
        for q in {q for q in s.t if q in V}:
            try:
                if any(abs(e({**V,q:V[q]*m+c})-e(V))>1e-9 for m,c in((1.17,0),(1,.01))):fr.add(q)
            except (ValueError,TypeError,ZeroDivisionError,OverflowError):fr.add(q)
        return fr
    def add(s):
        sg=1
        if s.pk() in('+','-'):sg=-1 if s.nx()=='-' else 1
        e=s.mul()
        if sg<0:e=(lambda f:lambda v:-f(v))(e)
        while s.pk() in('+','-'):
            o=s.nx();
            q=1
            while s.pk() in('+','-'):
                if s.nx()=='-':q=-q
            if o=='-':q=-q
            r=s.mul();e=(lambda f,g,q:lambda v:f(v)+q*g(v))(e,r,q)
        return e
    STOP={None,'+','-',')','}',']','|','\\int','=','DX'}
    def mul(s,st=False):
        e=None
        while 1:
            c=s.pk()
            if c=='\\cdot':s.nx();c=s.pk()
            if c=='/' and e is not None:
                s.nx();g=s.powr();e=(lambda f,g:lambda v:f(v)/g(v))(e,g);continue
            if c in(None,'+','-',')','}',']','=','DX') or(c=='|' and getattr(s,'bar',0) and e is not None):break
            if st and c in FN_T:break
            f=s.powr();e=f if e is None else(lambda f,g:lambda v:f(v)*g(v))(e,f)
        if e is None:raise Bad
        return e
    def powr(s):
        e=s.base()
        while s.pk() in('^','!'):
            if s.nx()=='!':e=(lambda f:lambda v:math.gamma(f(v)+1))(e)
            else:
                r=s.arg()
                def g(v,f=e,r=r):
                    a,b=f(v),r(v)
                    if a<0:
                        if abs(b-round(b))<1e-9:return a**int(round(b))
                        for d in(3,5):
                            if abs(b*d-round(b*d))<1e-9:return (abs(a)**b)*(-1)**int(round(b*d))
                        raise Bad
                    return a**b
                e=g
        return e
    def base(s):
        c=s.nx()
        if re.fullmatch(r'\d+\.\d+',c):return lambda v,k=float(c):k
        if c.isdigit():
            return lambda v,k=float(c):k
        if c=='ONE':return lambda v:1.
        if c=='\\pi':return lambda v:math.pi
        if c=='e':return lambda v:math.e
        if c=='\\infty':return lambda v:math.inf
        if c in V:return lambda v,c=c:v[c]
        if c=='{':e=s.add();s.ex('}');return e
        if c=='(':
            b=getattr(s,'bar',0);s.bar=0;e=s.add();s.ex(')');s.bar=b;return e
        if c=='|':
            s.bar=1;e=s.add();s.ex('|');s.bar=0;return lambda v:abs(e(v))
        if c=='[':
            v0=s.i;e=s.add();var=max((t for t in s.t[v0:s.i] if t in('x','u','t','\\theta')),key=s.t[v0:s.i].count,default=None)
            s.ex(']')
            if s.pk()!='_':return e
            s.nx();a=s.arg();s.ex('^');b=s.arg()
            if var is None:raise Bad
            def ev(v):
                def at(z,o):
                    if np.isinf(z):z=math.copysign(1e5 if o else 1e5,z)
                    return e({**v,var:z})
                A,B=a(v),b(v)
                return at(B-1e-9*(B-A) if np.isfinite(B-A) else B,1)-at(A+1e-9*(B-A) if np.isfinite(B-A) else A,1)
            return ev
        if c=='\\frac':
            a=s.arg();b=s.arg();return lambda v:a(v)/b(v)
        if c=='\\sqrt':
            r=None
            if s.pk()=='[':s.nx();r=s.add();s.ex(']')
            a=s.arg()
            if r is None:return lambda v:math.sqrt(a(v)) if a(v)>=0 else 1/0
            return lambda v:math.copysign(abs(a(v))**(1/r(v)),a(v))
        if c[0]=='\\' and c[1:] in FN:
            n=c[1:];pw=None
            if s.pk()=='^':
                s.nx();j=s.i;pw=s.arg()
                if ''.join(s.t[j:s.i]) in('{-1}',):
                    a=s.fa();return lambda v,f=INV[n]:f(a(v))
            a=s.fa();f=FN[n]
            return (lambda v:float(f(a(v)))) if pw is None else (lambda v:float(f(a(v)))**pw(v))
        if c=='\\lim':
            s.ex('_');s.ex('{');n=s.nx();s.ex('TO');a=s.base() if s.pk()!='-' else (s.nx(),s.base(),lambda v:-math.inf)[2];d=0
            if s.pk()=='^':s.nx();d=1 if s.nx()=='+' else -1
            s.ex('}');e=s.mul()
            def lm(v):
                A=a(v);z=(1e6 if n in 'nNi' else 300.) if A==math.inf else -300. if A==-math.inf else A+(d or 1)*1e-7
                try:return e({**v,n:z})
                except OverflowError:return e({**v,n:60.})
            return lm
        if c=='\\sum':
            s.ex('_');s.ex('{');n=s.nx();s.ex('=');a=s.add();s.ex('}');s.ex('^');b=s.arg();e=s.mul()
            def f(v):
                A,B=a(v),b(v);t=0
                for k in range(int(A),int(min(B,A+3000))+1):
                    try:z=e({**v,n:float(k)})
                    except OverflowError:break
                    t+=z
                    if abs(z)<1e-15 and k>A+8:break
                return t
            return f
        if c=='\\int':
            d=s.pk()=='_'
            if d:s.nx();a=s.arg();s.ex('^');b=s.arg()
            else:s.ind=1
            # body up to its differential, which may sit in a numerator
            j=s.i;dep=0
            for q in range(j,len(s.t)):
                if s.t[q]=='DX':break
            else:raise Bad
            var=s.t[q+1];del s.t[q:q+2]
            if s.t[q-1:q+1]==['{','}']:s.t.insert(q,'ONE')
            if q==len(s.t) or s.t[q] in('+','-',')','}',']','=') and q==j:s.t.insert(q,'ONE')
            s.t.insert(q,'DX') if s.t[q-1]!='{' and not(q<len(s.t) and s.t[q] in('}','ONE')) else None
            if s.pk()=='DX':e=lambda v:1.
            else:e=s.mul()
            if s.pk()=='DX':s.nx()
            if d:return lambda v:quad(lambda z:e({**v,var:z}),a(v),b(v))
            c0={'x':.2,'u':.2,'t':.2,'\\theta':.2}.get(var)
            if c0 is None:raise Bad
            s.iv=var
            return lambda v:quad(lambda z:e({**v,var:z}),c0,v[var])
        raise Bad
    def fa(s):
        # argument of sin, ln, ...: a bracket, or a run of plain factors
        if s.pk() in('(','{','|'):return s.powr()
        if s.pk()=='\\frac':
            e=s.powr()
            while s.pk() in('x','u','n','\\theta','\\pi'):
                e=(lambda f,g:lambda v:f(v)*g(v))(e,s.powr())
            return e
        e=None
        while s.pk() and(s.pk().isdigit() or s.pk() in V or s.pk() in('\\pi','e','\\sqrt')):
            f=s.powr();e=f if e is None else(lambda f,g:lambda v:f(v)*g(v))(e,f)
        if e is None:raise Bad
        return e
FN_T={'\\'+k for k in FN}
def strip(t,mode):
    for m,r in(('\\h{',None),('\\x{',mode)):
        while m in t:
            i=t.index(m);j=i+3;d=1
            while d:
                if j>=len(t):t+='}'
                d+={'{':1,'}':-1}.get(t[j],0);j+=1
            t=t[:i]+('{'+t[i+3:j-1]+'}' if r is None else r)+t[j:]
    return t
def side(t):
    t=re.sub(r'\\(Big|big|left|right|,|;|quad|displaystyle|checkmark)(?![a-z])','',t).replace('\\tfrac','\\frac')
    t=re.sub(r'\\(arcsin|arctan|sinh|cosh|sin|cos|tan|sec|csc|cot|ln|pi|cdot|int|frac|sqrt|infty|sum|theta|lim)',r'\\\1 ',t)
    t=re.sub(r'\\to(?![a-z])',' TO ',t)
    t=re.sub(r'(?<![\\])(?<!\\[a-z])(?<!\\[a-z]{2})d(x|u|t|y|\\theta)(?![a-zA-Z])',r'DX \1',t)
    k=[]
    for w in re.split(r'(DX)',t):
        k+=['DX'] if w=='DX' else TOK.findall(w)
    p=P(k);p.ind=0;p.iv=None;e=p.add();p.e=e
    if p.i<len(p.t):raise Bad
    return e,p
def chain(t):
    """None if unreadable, else list of bad neighbours"""
    t=re.sub(r'\\(Big|big|left|right)(?![a-z])','',t)
    t=re.sub(r'(_\{[a-z])=',r'\1:',t);t=re.sub(r'\+[cC]\s*$','',t);t=re.sub(r'\\checkmark|\\ ','',t)
    parts=[a.strip().replace(':','=') for a in re.split(r'=|\\approx|\\sim(?=\\q)',t)]
    parts=[re.split('[<>]|\\\\le(?!f)|\\\\ge',a)[0] if i==len(re.split(r'=|\\approx',t))-1 else a for i,a in enumerate(parts)]
    parts=[a for a in parts if not re.fullmatch(r"[A-Z](_\w)?'*(\(.\))?|[a-zA-Z]'+|d[a-z]|\\Delta x",a)]
    if len(parts)<2 or any(re.search(r'\\(text|cdots|ldots|sim|begin|underbrace)|[<>A-MO-Z\']',a) for a in parts):return None
    s=[side(a) for a in parts];ind=any(p.ind for _,p in s);bad=[]
    pts=[V,{k:v*1.31 for k,v in V.items() if k not in('n','k','i','N')}|{'n':4.,'k':3.,'i':2.,'N':12.}]
    fv=[frozenset(q for q in re.sub(r'\\[a-zA-Z]+',lambda m:'\u03b8' if m[0]=='\\theta' else ' ',a) if q in 'xutnkyp\u03b8abNisL') for a in parts]
    seen=0
    for i in range(len(s)-1):
        A,B=(fv[i]-{'d'},fv[i+1]-{'d'}) if ind else (s[i][1].free(),s[i+1][1].free())
        if A!=B:continue      # a definition or an equation to solve, not an identity
        seen=1
        L,R=[[f(v) for v in pts] for f in(s[i][0],s[i+1][0])]
        if ind:
            L,R=[L[0]-L[1]],[R[0]-R[1]]
        for a,b in zip(L,R):
            if not(np.isfinite(a) and np.isfinite(b)):raise Bad
            if abs(a-b)>2e-3*(1+abs(a)):bad.append((parts[i],parts[i+1],round(a,5),round(b,5)));break
    return bad if seen else 'def'
def segs(t):
    t=re.sub(r'(\\lim_\{[a-zN])\\to',r'\1 TO ',t)
    t=re.sub(r'\\;?\\(Rightarrow|iff)\\;|\\(Rightarrow|iff)|\\qquad|\\quad|\\to|,(?![^{]*\})|\\ (?=\\|$)','§',t.replace('\\,',' ').replace('\\;',' ')).replace('\\tfrac','\\frac')
    return [a.strip(' ,') for a in t.split('§') if '=' in a]
if __name__=='__main__':
    ok=sk=df=dk=0;db=[];fl=[];un=[]
    from qparse import load
    K=([x for x in sys.argv[1:] if x in('f','a','b')] or ['f'])[0]
    if K=='f': src=[(f,open(f,encoding='utf8')) for f in sorted(glob.glob('data/steps/*.txt'))]
    else: src=[(q['t']+K+'.txt',[f"@{q['n']}",*(re.sub(r'\\([hx])\s*(\\[a-zA-Z]+|[^{\s\\a-zA-Z]|(?<=\s)[a-zA-Z])',r'\\\1{\2}',' || '.join(p)) for p in q['st'])]) for q in load(K) if isinstance(q.get('st'),list)]
    for f,lines in src:
        for l in lines:
            l=l.rstrip('\n')
            if l[0]=='@':k=l[1:]
            if l[0] in'@#=':continue
            # u=f(x) followed by du=g(x)dx : g must be f'
            d=[strip(a,None).replace('\\ ','') for a in segs(l.split(' || ')[2])]
            D={a.split('=')[0].strip():a.split('=')[-1] for a in d if a.count('=')>=1}
            for w in 'uvwtx':
                if w in D and 'd'+w in D:
                    m=re.search(r'(?<!\\)d(x|u|t|\\theta)(?![a-z])',D['d'+w])
                    if not m:continue
                    q=m[1];g=D['d'+w].replace(m[0],'(1)' if D['d'+w][:m.start()].endswith('{') or not D['d'+w][:m.start()].strip(' -') else '')
                    try:
                        F=side(D[w])[0];G=side(g)[0];z={**V};h=1e-5
                        n=(F({**z,q:z[q]+h})-F({**z,q:z[q]-h}))/2/h
                        dk+=1
                        if abs(n-G(z))>1e-3*(1+abs(n)):db.append((f[-8:-5]+'-'+k,w,D[w],D['d'+w],n,G(z)))
                    except(Bad,ZeroDivisionError,ValueError,IndexError,TypeError):pass
            for sg in segs(l.split(' || ')[2]):
                res=[]
                for m in(None,'','{0}'):   # struck pieces: kept, removed, or zero
                    if m is not None and '\\x{' not in sg:continue
                    try:r=chain(strip(sg,m))
                    except(Bad,ZeroDivisionError,ValueError,OverflowError,IndexError,TypeError,KeyError,RecursionError):r=None
                    if r is not None:res.append(r)
                if not res:sk+=1;un.append((f[-8:-5]+'-'+k,sg))
                elif 'def' in res:df+=1
                elif [] in res:ok+=1
                else:fl.append((f[-8:-5]+'-'+k,sg,res[0]))
    print('du checked',dk,'bad',db)
    print('equalities checked',ok,'flagged',len(fl),'definitions or equations',df,'not readable',sk)
    for a in fl:print(*a)
    if '-v' in sys.argv:
        for a in un:print('?',*a)
