"""Scanned exams: find printed question numbers by the left-most neutral-dark ink, two questions a page.
usage: crop_scans.py PDF_DIR OUT_DIR"""
import sys,warnings
warnings.filterwarnings('ignore')
import pymupdf,numpy as np
from PIL import Image
src,out=sys.argv[1:3]
JOBS={'221-e1':range(0,9),'221-e2':range(0,9),'222-e1':range(1,10),'222-e2':range(0,9),'232-f':range(0,14),'232-e2':range(0,9),'233-e1':range(0,7),'233-e2':range(0,7),'233-f':range(0,10),'221-f':range(0,14),'222-f':range(1,15),'261-e1':range(0,7),'261-e2':range(1,8),'261-f':range(1,11)}
def trim(im):
    a=np.array(im.convert('L'))<170;r=np.where(a.sum(1)>1)[0];c=np.where(a.sum(0)>1)[0]
    return im.crop((max(0,c[0]-12),max(0,r[0]-10),min(im.width,c[-1]+14),min(im.height,r[-1]+12)))
import os
for f,pages in JOBS.items():
    if not os.path.exists(f'{src}/{f}.pdf'):continue
    t,k=f.split('-');d=pymupdf.open(f'{src}/{f}.pdf');n=1
    for i in pages:
        p=d[i];x=p.get_pixmap(dpi=100);a=np.frombuffer(x.samples,np.uint8).reshape(x.height,x.width,3).astype(int)
        s233=t=='233';top=113 if s233 else {'221':48,'222':48}.get(t,82)
        mx=a.max(2);mn=a.min(2);m=(mx<165)&(mx-mn<50);m[:top]=0;m[1010 if s233 else 1110:]=0;m[:,:95 if s233 else 50]=0;m[:,420:]=0
        r=m.any(1);g=[];s=None
        for y in range(len(r)):
            if r[y] and s is None:s=y
            if not r[y] and s is not None:
                if y-s>=5:g.append((s,int(np.where(m[s:y].sum(0)>0)[0][0])))
                s=None
        lo=[q for q in g if q[0]<200];hi=[q for q in g if q[0]>450]
        y1=lo[0][0] if s233 else min(lo,key=lambda q:q[1])[0]
        y2=min(hi,key=lambda q:q[1])[0]
        pad=20 if s233 else 34          # red/handwritten reference above the number
        A=max(y1-pad,top-4 if s233 else {'221':46,'222':44}.get(t,70));B=y2-pad
        L=70 if s233 else 40;R=x.width-(45 if s233 else 12);bot=x.height-(75 if s233 else 40)
        for u,v in((A,B),(B,bot)):
            q=p.get_pixmap(dpi=130,clip=pymupdf.Rect(L*.72,u*.72,R*.72,v*.72))
            trim(Image.frombytes('RGB',(q.width,q.height),q.samples)).save(f'{out}/{t}{k}-{n}.png');n+=1
    print(f,n-1)
