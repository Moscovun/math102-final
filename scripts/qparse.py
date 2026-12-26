import glob,os,re
def load_x(k):
    """data/x/<term><k>.txt: one file holds everything about each question of a paper (see the first line of 261f.txt)."""
    out=[];two=lambda s:[x.strip() for x in s.split(' || ')]
    for fn in glob.glob(f'data/x/*{k}.txt'):
        t=os.path.basename(fn)[:3];q=None
        for ln,l in enumerate(open(fn,encoding='utf8'),1):
            l=l.rstrip('\n');c=l[:2]
            if not l.strip() or l[0]=='#': continue
            if l[0]=='@':
                h=l[1:].split();b=[x[2:].split(',') for x in h if x[:2]=='b:'];g=[x[2:] for x in h if x[:2]=='g:']
                q={'t':t,'n':int(h[0]),'s':h[1],'q':[],'o':[],'x':'','w':'','lv':int(h[2]),'vm':[x for x in h[3:] if x[:2] not in('b:','g:')],'bk':b[0] if b else None,'st':[],'en':{}};out.append(q)
                if g: q['gn']=g[0]
            elif c=='% ': q['img']=l[2:].strip()
            elif c=='= ' : q['o'].insert(0,l[2:].strip())
            elif c=='- ' and q['o']: q['o'].append(l[2:].strip())
            elif c=='> ': q['x'],q['en']['x']=two(l[2:])
            elif c=='! ': q['w'],q['en']['w']=two(l[2:])
            elif c=='d ' and q['x']: q['dwt']=two(l[2:])
            elif c=='* ':
                p=l[2:].split(' || ');assert len(p)==3,(fn,ln,l);q['st'].append(p)
            elif c=='? ': q['chk']=l[2:]
            elif c=='~ ': q['st']=l[2:].strip()
            else:
                assert not q['o'],(fn,ln,l);q['q'].append(l)
    ix={(q['t'],q['n']):q for q in out}
    for q in out:                                  # "~ 252-11" and no explanation: the same question as in another term
        if isinstance(q['st'],str) and not q['x']:
            t,n=q['st'].split('-');o=ix[t,int(n)];assert o['x'],(q['t'],q['n'],'copies a copy')
            q['x'],q['w'],q['en']=o['x'],o['w'],o['en']
            if 'chk' in o: q.setdefault('chk',o['chk'])
            if 'dwt' in o: q['dwt']=o['dwt'];q['dwk']=o['t']+k+'-'+str(o['n'])
    return out
def load(k='f'):
    out=load_x(k)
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
    return sorted(out,key=lambda q:(-int(q['t']),q['n']))
