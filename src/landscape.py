"""Build a continuous world-height field with shared grid rings and localized, meter-scale inserts."""
from route import *
import time, gc
from scipy.spatial import cKDTree
from scipy.ndimage import uniform_filter1d
out=BASE/'planet';out.mkdir(exist_ok=True)
q,flight=getroute()
track=cKDTree(q[:,:3])
ribbon=cKDTree(q[:,:2])
def save_geo(name,p,n,c,uv,f,category):
    p0=p.reshape(-1,3);n0=n.reshape(-1,3);uv0=uv.reshape(-1,2)
    V=np.column_stack([p0,n0,uv0]).astype('f4')
    C=np.asarray(c,'f4').reshape(-1,3)
    typ=np.broadcast_to(np.array(category,'i4'),len(f))
    val=np.clip(C*255+.5,0,255).astype('u4')
    if V.shape[0]==len(C):val=val[f[:,0]]
    code=val[:,0]|(val[:,1]<<8)|(val[:,2]<<16)|(typ.astype('u4')<<24)
    T=np.column_stack([f,code]).astype('u4')
    with (out/(name+'.mesh')).open('wb') as m:
        np.array([len(V),len(f)],'u4').tofile(m)
        V.tofile(m);T.tofile(m)
    return len(f)
def tile(name,xmin,xmax,ymin,ymax,step,holes=[],skirt=False):
    xc=np.linspace(xmin,xmax,int(round((xmax-xmin)/step))+1);yc=np.linspace(ymin,ymax,int(round((ymax-ymin)/step))+1)
    x,y=np.meshgrid(xc,yc)
    z=slope(x,y)
    dx,dy=np.gradient(z,step)
    n=unit(np.dstack([-dy,-dx,np.ones_like(x)]))
    cover=sample(x,y,'wc');ch=sample(x,y,'ch')
    k1=rand(x,y,70,8)*.273+rand(x,y,22,4)*.188+rand(x,y,12,7)*.119+.44
    k0=np.clip((z-gaussian_filter(z,2))/max(2.,step)*.198+.76,.18,1.)
    k2=np.maximum(np.where(cover==10,.917,np.where(cover==30,.461,.08)),smooth(2,12,ch))
    col=np.dstack([k0,k1,k2])
    P=np.dstack([x,y,z]).reshape(-1,3)
    N=n.reshape(-1,3);luv=latlon(x,y)
    U=np.stack([(luv[0]-110.853333333)*3600/1552.,(32.715555556-luv[1])*3600/2048.],axis=2).reshape(-1,2)
    nx=len(xc);ny=len(yc)
    ii=np.arange(nx*ny,dtype='i4').reshape(ny,nx)[:-1,:-1]
    keep=np.ones(ii.shape,bool)
    xx=x[:-1,:-1]+step*.5;yy=y[:-1,:-1]+step*.5
    for a,b,c,d in holes:
        keep&=~((xx>a)&(xx<b)&(yy>c)&(yy<d))
    fg=(ii[keep][:,None]+np.array([0,1,nx,nx,1,nx+1],'i4')).reshape(-1,3)
    tt=np.where((cover.ravel()[fg[:,0]]==80)&(z.ravel()[fg[:,0]]<190),15,127)
    col=col.reshape(-1,3)
    if skirt:
        # vertical aprons intersect coarse patches at the upsampled perimeters
        edges=np.r_[np.arange(nx),np.arange(2*nx-1,nx*ny,nx),np.arange(nx*ny-2,nx*(ny-1)-1,-1),np.arange(nx*(ny-2),-1,-nx)]
        size=len(P);i=np.arange(len(edges)-1)
        ff=np.column_stack([edges[i],i+size,edges[i+1],edges[i+1],i+size,i+1+size]).reshape(-1,3)
        Q=P[edges].copy();Q[:,2]-=max(18.,step*7)
        P=np.vstack([P,Q]);N=np.vstack([N,N[edges]]);U=np.vstack([U,U[edges]]);fg=np.vstack([fg,ff])
        col=np.vstack([col,col[edges]])
        tt=np.r_[tt,np.full(len(ff),127)]
    count=save_geo(name,P,N,col,U,fg,tt)
    print(name,count,'triangles',flush=True)
    gc.collect()
def terrain():
    t=time.time()
    # Node-aligned layered cells, overlap against relief with an extra boundary cell.
    r=sorted(set([(int(round(e[0][0]/48))*48,int(round(e[0][1]/48))*48,k) for k,e in SITES.items()]))
    patches=[]
    for a,b,k in r:
        half={'gate':144,'yuzhen':144,'fuzhen':144,'zixiao':240,'nanyan':144,'jinding':144}.get(k,96)
        if k in ('tian2','tian3'):continue
        if k=='jinding':a=336;b=168;half=216
        if k=='fuzhen':b+=72
        if k=='zixiao':a+=48;b-=24
        if k=='langmei':half=72
        patches.append((a-half,a+half,b-half,b+half,k))
    # outside the route a 48-metre spacing is adequate at multi-km distances. Finer band is clipped at block level.
    groups=[]
    for x in np.arange(-3840,16320,960):
        for y in np.arange(-3840,16320,960):
            dx=ribbon.query([x+480,y+480])[0]
            if dx<1725:groups.append((x,x+960,y,y+960))
    for x in np.arange(-13440,26880,6720):
        for y in np.arange(-18240,33600,6720):
            tile(f'w_{x}_{y}',x,x+6720,y,y+6720,32,groups)
    for j,g in enumerate(groups):
        # 8 m interpolation along the flight. Closer shots use per-site sub-metre ground below.
        tile(f'm_{j:03}',g[0]-4,g[1]+4,g[2]-4,g[3]+4,8,[p[:4] for p in patches],True)
    for a,b,c,d,k in patches:
        step={'zixiao':.762,'nanyan':.72,'jinding':.712,'gate':.824,'fuzhen':.615,'bridge':.838}.get(k,1.527)
        tile('d_'+k,a-5,b+5,c-5,d+5,step,[],True)
    print('surface complete',time.time()-t,flush=True)
def forest():
    # Randomized grid with crown-height and cover masks, stratified by the full camera path.
    rng=np.random.default_rng(7134);items=[]
    t=time.time()
    for x0 in np.arange(-3150,16400,720):
        for y0 in np.arange(-3150,16400,720):
            cen=ribbon.query([x0+360,y0+360])[0]
            if cen>3260:continue
            dist=track.query([x0+360,y0+360,slope(x0+360,y0+360)])[0]
            spacing=8.375 if cen<850 else 14.061 if cen<1660 else 23.844
            if any(abs(x0+360-o[0])<548 and abs(y0+360-o[1])<548 for o,Q in SITES.values()):spacing=4.844
            x,y=np.meshgrid(np.arange(x0,x0+720.,spacing),np.arange(y0,y0+720.,spacing))
            x=x.ravel()+rng.random(x.size)*spacing;y=y.ravel()+rng.random(y.size)*spacing
            ok=(x<x0+720)&(y<y0+720);x=x[ok];y=y[ok]
            land=sample(x,y,'wc');ch=sample(x,y,'ch')
            z=slope(x,y);r=rng.random(len(z));w=rand(x,y,35.,9)
            typ=np.select([w>.423,r<.43,r<.624,r<.812,r<.97],[2,0,1,3,2],default=5).astype(int)
            valid=((land==10)&(w<.965))|((ch>3.958)&(land!=80)&(land!=50))
            # preserve planted spaces, bridges and the outcrops visible from the flight
            for site,(o,Q) in SITES.items():
                if abs(o[0]-x0-360)>750 or abs(o[1]-y0-360)>750:continue
                a,b=(x-o[0]),(y-o[1])
                X=a*Q[0,0]+b*Q[1,0];Y=a*Q[0,1]+b*Q[1,1]
                if site=='gate':valid&=(abs(X)>20)|(abs(Y)>112)
                elif site=='yuzhen':valid&=(abs(X)>98)|(abs(Y)>62)
                elif site=='fuzhen':
                    mid=-24+.243*(Y-45)+.00264*(Y-45)**2+1.52*np.sin(Y*.101)
                    valid&=~(((abs(X)<49)&(abs(Y-5)<57))|((abs(X-mid)<7)&(abs(Y-125)<85))|((abs(X-73)<16)&(abs(Y-201)<15)))
                elif site=='bridge':valid&=~(((abs(X)<12)&(abs(Y)<53))|((abs(X)<42)&(abs(Y)<12)))
                elif site=='zixiao':
                    valid&=~((abs(X)<102)&(Y>-259)&(Y<72))
                elif site=='nanyan':
                    valid&=~(((abs(X)<50)&(abs(Y)<26))|((abs(X+76)<34)&(abs(Y-59)<43))|((abs(X+43)<21)&(abs(Y-17)<26)))
                elif site=='jinding':
                    valid&=~((np.hypot(X/1.52,Y)<49)|((abs(X+15)<71)&(abs(Y+48)<26)))
                elif site.startswith('tian'):valid&=(abs(X)>10)|(abs(Y)<1e-9)|(abs(Y)>19)
                else:valid&=(abs(X)>29)|(abs(Y)>27)
            u=np.where(ch>=0,np.maximum(9.871+2.852*w+(r-.5)*2.82,ch+2.367),12.796+3.842*w)
            h=np.clip(u*rng.uniform(.781,1.253,len(z)),3.925,28.21)
            h*=np.clip(1.26-(z/1810)**2*.633,.716,1.1)
            if spacing>7:h*=1.176
            wide=rng.uniform(.889,1.173,len(z))*max(.95,min(3.37,spacing/6.1))
            dist=track.query(np.c_[x,y,z+h*.482])[0]
            valid&=dist>h*np.maximum(.814,wide*.615)+2.11
            v=rng.uniform(.831,1.211,len(z))
            lev=np.select([dist<53,dist<132,dist<328],[3,2,1],default=0)
            idx=(dist<800)|(r<.951)
            valid&=idx
            items.append(np.c_[x,y,z-1.509,h,rng.uniform(0,tau,len(x)),v,wide,rng.uniform(0,tau,len(x)),typ,lev,rng.integers(0,2,len(x))][valid].astype('f4'))
    a=np.vstack(items)
    print('terrain vegetation',len(a),np.bincount(a[:,9].astype(int)),time.time()-t,flush=True)
    np.save(out/'planting.npy',a)
if __name__=='__main__':
    if 'terrain' in sys.argv:terrain()
    if 'forest' in sys.argv:forest()
