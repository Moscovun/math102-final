"""Cut every question out of the exam PDFs.  usage: crop_olds.py PDF_DIR OUT_DIR
Text PDFs: question numbers come from the text layer. Scans: from the ink in the number column."""
import sys,re,os,json,warnings
warnings.filterwarnings('ignore')
import pymupdf,numpy as np
from PIL import Image
src,out=sys.argv[1:3];os.makedirs(out,exist_ok=True)
NQ=lambda t,k:(28 if k=='f' else 18) if t<'233' else (20 if k=='f' else 14)
meta={}
def img(p,clip,dpi=130):
    x=p.get_pixmap(dpi=dpi,clip=clip);return Image.frombytes('RGB',(x.width,x.height),x.samples)
def trim(im,th=200):
    a=np.array(im.convert('L'))<th;r=np.where(a.sum(1)>1)[0];c=np.where(a.sum(0)>1)[0]
    if not len(r):return im
    return im.crop((max(0,c[0]-12),max(0,r[0]-10),min(im.width,c[-1]+14),min(im.height,r[-1]+12)))
for fn in sorted(os.listdir(src)):
    t,k=fn[:-4].split('-');d=pymupdf.open(src+'/'+fn);n=1;tot=NQ(t,k)
    for pi,p in enumerate(d):
        W,H=p.rect.width,p.rect.height;ys=[]
        ws=p.get_text('words')
        if len(ws)>8:
            L=min((w[0] for w in ws if re.fullmatch(r'\d{1,2}\.',w[4])),default=0)
            for w in sorted(ws,key=lambda w:w[1]):
                if n+len(ys)<=tot and w[4]==f'{n+len(ys)}.' and w[0]<L+14: ys.append(w[1])
        else: ys=None
        if ys is None:
            meta.setdefault('scan',[]).append([t,k,pi]);continue
        # content above a number (tall sums, red refs) belongs to it: go up to the previous blank gap
        full=np.array(img(p,p.rect,72).convert('L'))<200;ink=full.any(1)
        tops=[]
        for y in ys:
            r=int(y);gap=0
            while r>0:
                gap=gap+1 if not ink[r] else 0
                if gap>=9:break
                r-=1
            tops.append(max(r,48))
        for i,y in enumerate(tops):
            b=tops[i+1] if i+1<len(tops) else H-30
            trim(img(p,pymupdf.Rect(0,y,W,b))).save(f'{out}/{t}{k}-{n}.png');n+=1
    if n>1: print(fn,n-1,'of',tot)
print(len(meta.get('scan',[])),'scanned pages')
