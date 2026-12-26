"""PNG crops -> od/<id>.webp: drop red book refs, green notes and yellow scan borders, trim, shrink.
usage: clean_crops.py CROP_DIR [f|a|b]
Some papers of the two majors are solved by hand on the scan; that ink goes too. It is told from print one connected
shape at a time: thin printed bars and minus signs have coloured edges as well, but their average colour is neutral."""
import sys,os
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image
sys.path.insert(0,'scripts')
from qparse import load
src=sys.argv[1];K=sys.argv[2] if len(sys.argv)>2 else 'f';INKED=('221','222','261') if K!='f' else ()
# black or pencil notes no colour rule can catch: boxes x0,y0,x1,y1 as fractions of the finished picture
ERASE={'261a-2':[(.72,.5,.96,.85)],'261a-3':[(.5,.58,.75,.8)],'261a-6':[(.62,.12,.8,.36)],'261a-7':[(.12,.93,.5,1)],'261a-9':[(.5,.4,.7,.58),(.0,.88,1,1)],'261a-10':[(.4,0,.5,.06)],
'261a-11':[(.42,.84,.7,1)],'261a-13':[(.68,0,1,.33)],'261a-14':[(.67,0,1,.62),(.42,.85,.85,1)],'222a-3':[(.55,.216,1,.55)],'222a-5':[(0,0,.4,.03),(0,.93,.4,1)],'222a-11':[(.5,.2,1,.7)],'222a-18':[(.6,.25,1,.7)],
'261b-3':[(.4,.3,.7,.65)],'261b-4':[(.4,.45,.85,1)],'261b-5':[(.4,0,1,.03)],'261b-7':[(.4,.4,.55,.55)],'261b-9':[(.45,.05,.65,.3)],'261b-12':[(.53,.6,.85,1)],'261b-14':[(.8,0,.95,.14)],
'222b-3':[(0,.75,1,1)],'222b-6':[(.58,0,.72,.06)],'222b-8':[(.5,.36,.8,.8)],'222b-13':[(.8,.46,.97,.72)],'222b-16':[(.088,.08,.104,.15)],'222b-17':[(.55,.2,.8,.6)],'222b-18':[(.88,0,1,.12)],
'221b-1':[(.73,.31,1,.43)],'221b-2':[(0,.67,1,1)],'221b-4':[(0,.62,1,1)],'221b-5':[(0,.62,1,1)],'221b-17':[(0,.68,1,1)]}
# printed text a pen line runs into, in pixels of the crop: only the pen's own pixels go here
KEEP={'261b-2':(30,150,140,230),'261b-4':(34,145,283,205),'261b-5':(41,155,283,211),'261b-9':(41,222,110,267),'261b-10':(46,130,348,200),'261b-11':(62,130,440,186),'261b-12':(48,135,515,190)}
def trim(a,th=190):
    ink=a.min(2)<th;ys=np.where(ink.sum(1)>1)[0];xs=np.where(ink.sum(0)>1)[0]
    return a[max(0,ys[0]-10):ys[-1]+12,max(0,xs[0]-12):xs[-1]+14]
def grow(m,n=2):
    for _ in range(n):
        d=m.copy();d[1:]|=m[:-1];d[:-1]|=m[1:];d[:,1:]|=m[:,:-1];d[:,:-1]|=m[:,1:];m=d
    return m
def handwriting(a,keep=None):
    from scipy import ndimage as nd
    ink=a.min(2)<215;lab,n=nd.label(ink,np.ones((3,3)));ix=np.arange(1,n+1)
    w=np.where(ink,255-a.min(2),0).astype(float);tot=nd.sum(w,lab,ix)
    chroma=nd.sum((a[...,2]-a[...,0])*w,lab,ix)/tot;drop=np.r_[False,(chroma>20)|(tot<200)]
    strong=a[...,2]>a[...,0]+48                  # a pen stroke that crosses print is cut out pixel by pixel
    m=grow(drop[lab],1)
    if keep:x0,y0,x1,y1=keep;m[y0:y1,x0:x1]=0;strong[y0:y1,x0:x1]|=(a[...,2]>a[...,0]+22)[y0:y1,x0:x1]
    a[m|grow(strong,1)&~(a.max(2)<100)]=250
def one(k):
    t,n=k[:3],k[5:];im=Image.open(f'{src}/{k}.png' if K=='f' else f"{src}/{t}e{'ab'.index(K)+1}-{n}.png").convert('RGB')
    a=np.array(im).astype(int);r,g,b=a[...,0],a[...,1],a[...,2]
    red=(r>g+28)&(r>b+28);yel=(r>170)&(g>150)&(b<r-60)
    if t in INKED:red&=~grow((a.max(2)<110),1)
    red=grow(red|yel);bg=np.median(a.reshape(-1,3),0)
    if K!='f':
        a[grow((g>r+10)&(g>b+10),2)]=bg
    a[red]=bg
    if t in INKED:
        dark=(a.max(2)<130).sum(1)>1             # printed page header above an odd question
        if t!='261' and int(n)%2 and dark[:30].any():
            e=np.where(dark)[0][0]
            while e<69 and dark[e:e+8].any():e+=1
            a=a[e:]
        handwriting(a,KEEP.get(k))
    if k[:4]=='233b':                            # dust of a pale pencil, right of the options
        from scipy import ndimage as nd
        lab,n=nd.label(a.min(2)<225,np.ones((3,3)));w=255-a.min(2);tot=nd.sum(w,lab,np.arange(n+1));tot[0]=1e9;m=grow((tot<1500)[lab],2)
        h=a.shape[0];m[:int(h*.36)]=0;m[:,:int(a.shape[1]*.46)]=0;a[m]=bg
    # flatten grey scan background
    if bg.min()<250: a=np.clip(a*(255/ (bg-4)),0,255)
    a=trim(a.astype('uint8'))
    if k in ERASE:
        a=a.copy();h,w=a.shape[:2]
        for x0,y0,x1,y1 in ERASE[k]:a[int(y0*h):int(y1*h)+1,int(x0*w):int(x1*w)+1]=255
        a=trim(a)
    o=Image.fromarray(a)
    if o.width>940:o=o.resize((940,round(o.height*940/o.width)),Image.LANCZOS)
    o.save(f'od/{k}.webp','WEBP',quality=62,method=6);return k,o.size,os.path.getsize(f'od/{k}.webp')
if __name__=='__main__':
    os.makedirs('od',exist_ok=True);ks=[f"{q['t']}{K}-{q['n']}" for q in load(K)]
    with ProcessPoolExecutor() as ex:R=list(ex.map(one,ks))
    print(len(R),sum(x[2] for x in R)//1024,'KB')
