"""Graphs that belong to a question, drawn again from the points printed on the old paper -> img/<name>.webp"""
import io,numpy as np,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from PIL import Image
plt.rcParams.update({'mathtext.fontset':'cm','font.family':'serif'})
def fig(name,draw,x,y,xt,yt,xl='x',s=.5):
    f,a=plt.subplots(figsize=((x[1]-x[0])*s,(y[1]-y[0])*s));a.set_xlim(*x);a.set_ylim(*y);a.axis('off')
    for p,q in(((x[0],0),(x[1],0)),((0,y[0]),(0,y[1]))):a.annotate('',q,p,arrowprops=dict(arrowstyle='-|>',color='k',lw=1,shrinkA=0,shrinkB=0))
    a.text(x[1]-.05,.18,f'${xl}$',ha='right',fontsize=14);a.text(.18,y[1]-.05,'$y$',va='top',fontsize=14)
    for t in xt:a.plot([t,t],[-.09,.09],'k',lw=1);a.text(t,-.2,f'${t}$',ha='center',va='top',fontsize=12)
    for t in yt:a.plot([-.09,.09],[t,t],'k',lw=1);a.text(-.18,t,f'${t}$',ha='right',va='center',fontsize=12)
    draw(a);b=io.BytesIO();f.savefig(b,dpi=170,bbox_inches='tight',pad_inches=.06,facecolor='w');plt.close(f)
    Image.open(b).convert('RGB').save(f'img/{name}.webp','WEBP',quality=80,method=6)
L=dict(color='k',lw=2.2);t=np.linspace
def dot(a,x,y,dx,dy,s=None):a.plot(x,y,'ko',ms=5);a.text(x+dx,y+dy,s or f'$({x},{y})$',ha='center',fontsize=12)
def semi(mark):
    def d(a):
        h=t(np.pi,2*np.pi,200);a.plot([-4,-2],[-1,0],**L);a.plot(2*np.cos(h),2*np.sin(h),**L);a.plot([2,4,6],[0,2,0],**L)
        if not mark:a.text(-2.05,.2,'$-2$',ha='center',fontsize=12);a.text(1.85,.2,'$2$',ha='center',fontsize=12);a.text(-.2,-2.35,'$-2$',ha='right',fontsize=12)
        if mark:
            dot(a,-4,-1,0,-.55);dot(a,4,2,0,.25)
            if mark>1:dot(a,5,1,.75,.05)
    return d
def upper(a):
    from scipy.interpolate import PchipInterpolator as P
    X=t(.6,5,300);f=P([.6,1,2,3,4,5],[2.6,4,5,4,2,0]);a.fill_between(X[X>=1],f(X[X>=1]),color='.88')
    a.set_axisbelow(True)
    for k in range(1,6):a.plot([k,k],[0,5.4],color='.75',lw=.8,zorder=0);a.plot([0,5.4],[k,k],color='.75',lw=.8,zorder=0)
    a.plot(X,f(X),**L);[a.plot(p,f(p),'ko',ms=4) for p in(2,3,4)];a.text(3.45,3.6,'$f$',fontsize=14)
def shaded(a):
    X=t(0,1,99);Z=t(1,2,99);a.fill_between(X,X*X+2,2-X,color='.7');a.fill_between(Z,4-Z*Z,2-Z,color='.7')
    X=t(-1.4,1.55,200);a.plot(X,X*X+2,**L);X=t(-1.4,2.12,200);a.plot(X,4-X*X,color='.35',lw=2);a.plot([-.9,2.5],[2.9,-.5],color='#3a6ea5',lw=2)
    a.text(1.62,4.25,'$y_1$',fontsize=13);a.text(-1.75,1.95,'$y_2$',fontsize=13);a.text(2.5,-.42,'$y_3$',fontsize=13);a.text(-.12,1.6,'$2$',ha='right',fontsize=12);a.text(-.12,4.1,'$4$',ha='right',fontsize=12);a.text(1.85,-.42,'$2$',ha='center',fontsize=12)
if __name__=='__main__':
    fig('261a-1',upper,(-.7,6),(-.8,6),range(1,6),range(1,6),s=.62)
    fig('261a-4',lambda a:(a.plot([0,1,3,4,6,8,10,11],[-1,0,2,2,0,-2,0,1],**L),dot(a,3,2,-.3,.35),dot(a,4,2,.5,.35),dot(a,8,-2,0,-.7),dot(a,11,1,-.1,.35),a.text(5.3,.95,'$f$',fontsize=14)),(-1.3,12.4),(-4.4,4.8),range(1,12),[-4,-3,-2,-1,1,2,3,4],s=.46)
    fig('231a-6',semi(0),(-4.6,6.8),(-2.5,2.8),[-4,4,6],[-1,1,2])
    fig('223a-16',semi(1),(-4.9,6.9),(-2.5,3),[-4,-1,1,3,4,5,6],[-1,1,2])
    fig('222a-6',semi(2),(-4.9,6.9),(-2.5,3),[-4,-1,1,3,4,5,6],[-1,1,2])
    fig('223a-2',lambda a:(a.plot([0,2,4,5,7,8],[0,-4,0,4,4,0],**L),a.text(4.35,2.6,'$f$',fontsize=14)),(-1,9.2),(-4.6,5.3),range(1,9),[-4,-3,-2,-1,1,2,3,4],'t',.48)
    fig('231a-17',shaded,(-2,3),(-.8,5),[-1,1],[1,3],s=.85)
