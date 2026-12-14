"""Solid architectural components in metres. Colours are sRGB, kept separate from BRDF ids."""
from pathlib import Path
from math import *
import numpy as np, random, json, functools, gc
ROOT=Path(__file__).resolve().parents[1]/'inputs'
DATA=ROOT/'data'; CACHE=ROOT/'common'; QA=ROOT/'review'; FILM=ROOT/'film'; SRC=ROOT/'src'
for d in [CACHE,QA,FILM]:d.mkdir(exist_ok=True)
def col(code,k):
    return (*[int(code[i:i+2],16)/255 for i in (0,2,4)],k)
def tone(c,k):return (*[min(1.,v*k) for v in c[:3]],c[3])
def kind(c,k):return (*c[:3],k)
paint=col('B84A39',0);wall=col('AB4137',0);plaster=col('E9D9BB',0);lime=col('DCDACD',0)
pave=col('868681',1);stone=col('8F8D83',2);granite=col('898A80',3);pale=col('BAB8AC',3)
darkstone=col('68675E',3);stepmat=col('949185',3);patina=col('647165',3)
red=col('902F24',4);verm=col('AD3827',4);wine=col('681D17',4);umber=col('492622',4)
rose=col('762A22',4);black=col('211917',5);wood=col('64362A',5);oak=col('86523B',5)
green=col('316441',6);pool=col('276573',6);cyan=col('267E81',6);tclay=col('61666B',6)
ochre=col('D39645',6);amber=col('E5B053',6);edger=col('B77525',6);gold=col('F8C05C',7)
bronze=col('494941',8);iron=col('312C29',8);lamp=col('E22D18',9)
navy=col('213247',4);teal=col('205963',4);blue=col('20486A',4);mint=col('5D9180',4)
panel=col('F3E8C9',10);lattice=col('A03626',11);relief=col('DBB663',13);stream=col('416558',15)
bark=col('765840',16);mural=col('CCBA86',17);dust=col('817864',18);cord=col('382E26',5)
flag=col('E2B34C',14);paper=col('C26D3B',9);inscribe=col('E4B764',7)
def normal(v):
    return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-10)
def ringpos(p,a,r):return p[0]+cos(a)*r,p[1]+sin(a)*r,p[2]
def angles(n):return [(cos(j*tau/n),sin(j*tau/n)) for j in range(n)]
RINGS={n:angles(n) for n in range(3,129)}
BOX=[(0,2,1),(0,3,2),(4,5,6),(4,6,7)]+[(q,r,t) for i in range(4) for q,r,t in [(i,(i+1)%4,i+4),((i+1)%4,(i+1)%4+4,i+4)]]
class Block:
    def __init__(self):
        self.stack=[];self.trans=(0,0,0,1.,0.);self.reset();self.files=[];self.total=0
    def reset(self):
        self.v=[];self.uv=[];self.f=[];self.c=[]
    def pos(self,x,y,z):
        a,b,h,u,v=self.trans;return a+u*x-v*y,b+v*x+u*y,h+z
    def enter(self,x=0,y=0,z=0,deg=0):
        self.stack.append(self.trans)
        a=radians(deg);u=cos(a);v=sin(a)
        *_,c,s=self.trans
        self.trans=(*self.pos(x,y,z),u*c-v*s,v*c+u*s)
    def back(self):self.trans=self.stack.pop()
    def add(self,v,f,c,uv=None):
        i=len(self.v);a,b,h,u,w=self.trans
        self.v.extend((a+u*x-w*y,b+w*x+u*y,h+z) for x,y,z in v)
        self.f.extend((i+j,i+k,i+l) for j,k,l in f)
        self.c.extend([c]*len(f))
        self.uv.extend(uv if uv is not None else [(0.,0.)]*len(v))
    def box(self,x,y,z,w,d,h,c,ang=0):
        a=w*.5;b=d*.5
        if ang:
            cs=cos(ang);sn=sin(ang)
            v=[(x+i*cs-j*sn,y+i*sn+j*cs,z+k) for k in [0,h] for i,j in [(-a,-b),(a,-b),(a,b),(-a,b)]]
        else:v=[(x+i,y+j,z+k) for k in [0,h] for i,j in [(-a,-b),(a,-b),(a,b),(-a,b)]]
        self.add(v,BOX,c)
    def quad(self,p,q,r,s,c,uv=None):self.add([p,q,r,s],[(0,1,2),(0,2,3)],c,uv)
    def face(self,x,y,z,w,h,c,scale=(1,1),flip=False):
        u,v=scale
        if flip:u=-u
        self.quad((x-w/2,y,z),(x+w/2,y,z),(x+w/2,y,z+h),(x-w/2,y,z+h),c,[(0,0),(u,0),(u,v),(0,v)])
    def line(self,p,q,r,c,n=7,r2=None,caps=True):
        a=q[0]-p[0];b=q[1]-p[1];h=q[2]-p[2];L=sqrt(a*a+b*b+h*h)
        if L<.00002:return
        u=hypot(a,b);i,j=((1.,0.) if u<.00001 else (-b/u,a/u))
        v=[];f=[];s=r if r2 is None else r2
        for idx,(ca,sa) in enumerate(RINGS[n]):
            x=i*ca-j*h/L*sa;y=j*ca+i*h/L*sa;z=u/L*sa
            v.extend([(p[0]+x*r,p[1]+y*r,p[2]+z*r),(q[0]+x*s,q[1]+y*s,q[2]+z*s)])
            l=idx*2;m=(l+2)%(n*2)
            f.extend([(l,m,m+1),(l,m+1,l+1)])
            if caps and idx>0 and idx<n-1:f.extend([(0,m,l),(1,l+1,m+1)])
        self.add(v,f,c)
    def pole(self,x,y,z,h,r,c,n=12,rt=None):self.line((x,y,z),(x,y,z+h),r,c,n,rt)
    def revolve(self,x,y,z,profile,c,n=12,scale=(1,1,1),caps=True):
        v=[];f=[];sx,sy,sz=scale
        for row,(r,t) in enumerate(profile):
            for j,(cs,sn) in enumerate(RINGS[n]):
                v.append((x+r*cs*sx,y+r*sn*sy,z+t*sz))
                if row:
                    a=(row-1)*n+j;b=(row-1)*n+(j+1)%n
                    f.extend([(a,b,b+n),(b+n,a+n,a)])
        if caps:
            m=len(v)-n
            f.extend((0,i+1,i) for i in range(1,n-1));f.extend((m,m+i,m+i+1) for i in range(1,n-1))
        self.add(v,f,c)
    def orb(self,x,y,z,a,b,d,c,n=8,rings=5):
        self.revolve(x,y,z,[(max(.007,sin(pi*j/rings)),-cos(pi*j/rings)) for j in range(rings+1)],c,n,(a,b,d),False)
    def strip(self,A,B,c,uvs=None):
        v=[p for a,b in zip(A,B) for p in (a,b)]
        f=[ix for j in range(0,len(v)-2,2) for ix in ((j,j+2,j+1),(j+1,j+2,j+3))]
        self.add(v,f,c,uvs)
    def path(self,pts,r,c,n=6):
        for p,q in zip(pts,pts[1:]):self.line(p,q,r,c,n,caps=False)
    def hoop(self,x,y,z,r,rho,c,n=24,plane='xy',ecc=1.):
        pts=[]
        for a,b in RINGS[n]:
            if plane=='xy':pts.append((x+r*a,y+r*b*ecc,z))
            else:pts.append((x+r*a,y,z+r*b*ecc))
        self.path(pts+[pts[0]],rho,c,5)
    def flush(self,name):
        if not self.f:return
        v=np.asarray(self.v,'f4');f=np.asarray(self.f,'i4');cl=np.asarray(self.c,'f4');uv=np.asarray(self.uv,'f4')
        self.reset()
        ok=np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1)>1e-9
        f=f[ok];cl=cl[ok]
        file=f'pal_{len(self.files):03}.npz'
        np.savez(CACHE/file,p=v,f=f,c=cl,uv=uv)
        self.files.append(dict(name=name,file=file,tri=len(f),low=v.min(0).tolist(),high=v.max(0).tolist()))
        self.total+=len(f)
        if len(f)>250000:print(name,len(f),flush=True)
    def finish(self):
        assert not self.stack and not self.f
        (CACHE/'palace.json').write_text(json.dumps(self.files,ensure_ascii=False,indent=1),'utf8')
        print('Palace',self.total,'triangles in',len(self.files),'groups',flush=True)
def sgn(v):return -1 if v<0 else 1
S=(-1,1)
@functools.lru_cache(maxsize=1)
def kai():
    from fontTools.ttLib import TTFont
    import os
    file=os.environ.get('WUDANG_FONT')
    if not file:
        raise ValueError('Set WUDANG_FONT to a licensed Chinese TTF to regenerate inscriptions')
    return TTFont(file)
@functools.lru_cache(maxsize=100)
def glyph(ch):
    from fontTools.pens.basePen import BasePen
    from shapely.geometry import Polygon
    import mapbox_earcut as ear
    class Outline(BasePen):
        def __init__(self,gset):
            super().__init__(gset);self.lines=[]
        def _moveTo(self,pt):self.lines.append([pt])
        def _lineTo(self,pt):self.lines[-1].append(pt)
        def _qCurveToOne(self,b,c):
            a=self.lines[-1][-1]
            for i in (.33,.667,1.):
                self._lineTo(tuple((1-i)**2*x+2*(1-i)*i*y+i*i*z for x,y,z in zip(a,b,c)))
        def _curveToOne(self,b,c,d):
            a=self.lines[-1][-1]
            for i in (.25,.5,.75,1.):
                self._lineTo(tuple((1-i)**3*x+3*(1-i)**2*i*y+3*(1-i)*i*i*z+i**3*m for x,y,z,m in zip(a,b,c,d)))
    tt=kai();gs=tt.getGlyphSet()
    pen=Outline(gs);gs[tt.getBestCmap()[ord(ch)]].draw(pen)
    shape=Polygon()
    for path in pen.lines:
        if len(path)>=3:shape=shape.symmetric_difference(Polygon(path).buffer(0))
    shape=shape.simplify(tt['head'].unitsPerEm*.0013,preserve_topology=True)
    x,y,r,t=shape.bounds;u=max(r-x,t-y)
    v=[];f=[]
    for g in ([shape] if shape.geom_type=='Polygon' else shape.geoms):
        if g.area<.00003*u*u:continue
        st=len(v)
        ends=[]
        for ring in [g.exterior,*g.interiors]:
            v.extend(((i-(x+r)/2)/u,(j-(t+y)/2)/u) for i,j in list(ring.coords)[:-1])
            ends.append(len(v)-st)
        ix=ear.triangulate_float64(np.asarray(v[st:]),np.uint32(ends)).reshape(-1,3)+st
        f.extend(ix.tolist())
    return v,f
def calligraphy(g,text,x,y,z,w,h,cc=inscribe,vertical=False):
    n=len(text);size=min(w/n,h) if not vertical else min(w,h/n)
    for j,ch in enumerate(text):
        u=x if vertical else x+((n-1)/2-j)*w/n
        v=z+((n-1)/2-j)*h/n if vertical else z
        p,f=glyph(ch)
        g.add([(u+i*size*.87,y,v+k*size*.87) for i,k in p],f,cc)
def tablet(g,text,x,y,z,w,h,vertical=False,bg=black):
    g.box(x,y,z-h/2,w,.14,h,bg)
    d=.026*min(w,h)
    for s in S:
        g.box(x+s*(w/2-d*.6),y-.085,z-h/2,d,.05,h,edger)
        g.box(x,y-.085,z+s*(h/2-d*.6),w,.046,d,edger)
        g.box(x+s*(w/2-2*d),y-.084,z-h/2+.055,d*.44,.033,h-.11,gold)
        g.box(x,y-.084,z+s*(h/2-2*d),w-.1,.033,d*.44,gold)
        for t in S:
            g.pole(x+s*(w/2-.08),y-.107,z+t*(h/2-.09)-.023,.045,.034,gold,6)
    calligraphy(g,text,x,y-.089,z,w*.84,h*.82,inscribe,vertical)
