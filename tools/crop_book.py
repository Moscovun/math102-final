"""data/book.txt -> bk/<slug>.webp + data/book_pages.json. One framed theorem/definition box per clip; the book itself stays out of the repo.
usage: crop_book.py BOOK.pdf"""
import sys,os,re,json
import pymupdf
from PIL import Image
d=pymupdf.open(sys.argv[1]);os.makedirs('bk',exist_ok=True);pg={}
for l in open('data/book.txt',encoding='utf8'):
    if l[0]=='#' or not l.strip():continue
    k,i,y,_=[x.strip() for x in l.split('|')];p=d[int(i)];y=int(y)
    r=max((q['rect'] for q in p.get_drawings() if q['rect'].width>250 and 35<q['rect'].height<560 and abs(q['rect'].y0-y)<3),key=lambda r:r.height)
    x=p.get_pixmap(dpi=165,clip=pymupdf.Rect(r.x0-3,r.y0-3,r.x1+3,r.y1+3));im=Image.frombytes('RGB',(x.width,x.height),x.samples)
    if im.width>900:im=im.resize((900,round(im.height*900/im.width)),Image.LANCZOS)
    im.save(f'bk/{k}.webp','WEBP',quality=60,method=6)
    # printed page number: the lone integer in the header/footer strip
    c=[int(w[4]) for w in p.get_text('words') if (w[1]<58 or w[3]>725) and re.fullmatch(r'\d{3}',w[4])];pg[k]=[n for n in c if abs(n-int(i))<30][:1]
json.dump(pg,open('data/book_pages.json','w'));print(len(pg),pg,sum(os.path.getsize('bk/'+f) for f in os.listdir('bk'))//1024,'KB')
