import glob,os,re
def load(k='f'):
    out=[]
    for fn in sorted(glob.glob(f'data/q/*{k}.txt'),reverse=True):
        t=os.path.basename(fn)[:3];q=None
        for ln,l in enumerate(open(fn,encoding='utf8'),1):
            l=l.rstrip('\n')
            if not l.strip(): continue
            c=l[0]
            if c=='@':
                n,s=l[1:].split();q={'t':t,'n':int(n),'s':s,'q':[],'o':[],'x':'','w':''};out.append(q);st=0
            elif c=='%' : q['img']=l[1:].strip()
            elif l[:2]=='= ' : q['o'].insert(0,l[2:].strip());st=1
            elif l[:2]=='- ' and st: q['o'].append(l[2:].strip())
            elif l[:2]=='> ': q['x']=l[2:].strip();st=2
            elif l[:2]=='! ': q['w']=l[2:].strip()
            else:
                assert st==0,(fn,ln,l);q['q'].append(l)
    for q in out:
        q['q']='\n'.join(q['q']);assert len(q['o'])==5 and q['x'] and len(set(q['o']))==5,(q['t'],q['n'],q['o'])
    return out
