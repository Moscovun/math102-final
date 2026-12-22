"""PNG crops -> od/<id>.webp: drop red book refs and yellow scan borders, trim, shrink. usage: clean_crops.py CROP_DIR"""
import sys,os
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image
sys.path.insert(0,'scripts')
from qparse import load
src=sys.argv[1]
def one(k):
    im=Image.open(f'{src}/{k}.png').convert('RGB');a=np.array(im).astype(int);r,g,b=a[...,0],a[...,1],a[...,2]
    red=(r>g+28)&(r>b+28);yel=(r>170)&(g>150)&(b<r-60)
    red=red|yel
    for _ in range(2):
        d=red.copy();d[1:]|=red[:-1];d[:-1]|=red[1:];d[:,1:]|=red[:,:-1];d[:,:-1]|=red[:,1:];red=d
    bg=np.median(a.reshape(-1,3),0);a[red]=bg
    # flatten grey scan background
    if bg.min()<250: a=np.clip(a*(255/ (bg-4)),0,255)
    a=a.astype('uint8');ink=a.min(2)<190
    ys=np.where(ink.sum(1)>1)[0];xs=np.where(ink.sum(0)>1)[0]
    y0,y1,x0,x1=max(0,ys[0]-10),ys[-1]+12,max(0,xs[0]-12),xs[-1]+14
    o=Image.fromarray(a[y0:y1,x0:x1])
    if o.width>940:o=o.resize((940,round(o.height*940/o.width)),Image.LANCZOS)
    o.save(f'od/{k}.webp','WEBP',quality=62,method=6);return k,o.size,os.path.getsize(f'od/{k}.webp')
if __name__=='__main__':
    os.makedirs('od',exist_ok=True);ks=[f"{q['t']}f-{q['n']}" for q in load()]
    with ProcessPoolExecutor() as ex:R=list(ex.map(one,ks))
    print(len(R),sum(x[2] for x in R)//1024,'KB')
