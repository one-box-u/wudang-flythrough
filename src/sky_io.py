"""Read the production OptiX inputs without expanding the forest or unpacking the archive."""
from pathlib import Path
import zipfile,hashlib,json
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
ARCHIVE=ROOT/'production'/'skyway.zip'
Z=zipfile.ZipFile(ARCHIVE,'r')
INPUTS=json.loads(Z.read('inputs.json'))
def readfile(key):
    data=Z.read(key)
    assert hashlib.sha256(data).hexdigest()==INPUTS[key]['sha256'],key
    return data
INDEX={k:int(n)for k,n in (s.split() for s in readfile('planet/world.lst').decode().strip().splitlines())}
CAM=np.frombuffer(readfile('planet/camera.bin'),'<f4').reshape(7080,20)
def geometry(name):
    data=readfile('planet/'+name+'.mesh')
    n,m=map(int,np.frombuffer(data,'<u4',count=2))
    V=np.frombuffer(data,dtype='<f4',count=n*8,offset=8).reshape(n,8)
    T=np.frombuffer(data,dtype='<i4',offset=8+n*32).reshape(m,4)
    return V,T
def instances(name):
    return np.frombuffer(readfile('planet/'+name+'.inst'),'<f4').reshape(INDEX[name],8)
def color(t):
    rgba=t[:,3].copy().view('u1').reshape(-1,4)
    return rgba[:,:3].astype('f4')/255.,rgba[:,3]
def simplify(k,v,t,scale=1):
    # Preserve the original overlap skirts and the per-site holes while thinning regular grid rows.
    if scale<=1:return v,t
    nx=int(np.nonzero(v[:,1]!=v[0,1])[0][0])
    skirt=not k.startswith('w_')
    if skirt:ny=(len(v)+7)//(nx+2)-2
    else:ny=len(v)//nx
    side=(2*(nx+ny)-4) if skirt else 0
    assert len(v)==nx*ny+(side+1 if skirt else 0)
    at=t[:len(t)-side*2:2,0]
    alive=np.zeros((ny-1,nx-1),bool)
    alive[at//nx,at%nx]=True
    def axis(ok):
        ids=np.flatnonzero(np.any(ok[1:]!=ok[:-1],axis=1))+1
        return np.unique(np.r_[np.arange(0,len(ok),scale),ids,len(ok)])
    x=axis(alive.T);y=axis(alive)
    source=np.arange(nx*ny).reshape(ny,nx)[np.ix_(y,x)]
    pts=v[source.ravel()].copy()
    table=np.zeros(nx*ny,'i4')
    table[at]=t[:len(t)-side*2:2,3]
    valid=alive[np.ix_(y[:-1],x[:-1])]
    nw,nh=len(x),len(y)
    ul=np.arange(nw*nh,dtype='i4').reshape(nh,nw)[:-1,:-1][valid]
    vert=source[:-1,:-1][valid]
    idx=(ul[:,None]+np.array([0,1,nw,nw,1,nw+1],dtype='i4')).reshape(-1,3)
    data=np.repeat(table[vert],2)
    if skirt:
        def bounds(w,h):
            return np.r_[np.arange(w),np.arange(2*w-1,w*h,w),np.arange(w*h-2,w*(h-1)-1,-1),np.arange(w*(h-2),-1,-w)]
        rim=bounds(nw,nh)
        rim0=bounds(nx,ny)
        inv=np.empty(nx*ny,'i4');inv[rim0]=np.arange(len(rim0))
        original=source.ravel()[rim]
        tail=v[nx*ny+inv[original]]
        old=table[original[:-1]]
        fill=old.copy()
        fill[old==0]=np.int32(0x7f765e79)
        p=np.arange(len(rim)-1,dtype='i4')+len(pts)
        join=np.column_stack([rim[:-1],p,rim[1:],rim[1:],p,p+1]).reshape(-1,3)
        idx=np.vstack([idx,join]);data=np.r_[data,np.repeat(fill,2)]
        pts=np.vstack([pts,tail])
    return pts,np.ascontiguousarray(np.column_stack([idx,data]),dtype='i4')
def ground_colors(t,p):
    c,k=color(t)
    if not len(t):return c,k
    frac=c[:,2:3]
    tone=c[:,1:2]
    point=p[t[:,0]]
    forest=np.array([.095,.185,.126],'f4')+tone*np.array([.237,.217,.089],'f4')
    earth=np.array([.29,.27,.19],'f4')+tone*np.array([.19,.19,.14],'f4')
    base=forest*frac+earth*(1-frac)
    rock=np.maximum(np.clip((.779-point[:,5])/.426,0.,1.),np.clip((point[:,2]-1444.)/101.,0.,1.))[:,None]
    deep=np.array([.327,.323,.325],'f4')+tone*.122
    out=(base*(1-rock)+rock*deep)*(.4+c[:,:1]*.775)
    out[k==15]=[.171,.333,.34]
    return np.clip(out,0,1),k
def thin(k):
    return 2 if k.startswith('d_')else 4 if k.startswith('m_')else 5
def test():
    stat={'architecture':[0,0],'terrain':[0,0],'foliage':[0,0]}
    for name,n in INDEX.items():
        v,t=geometry(name)
        kind='foliage'if n else 'terrain' if name.startswith(('d_','m_','w_'))else 'architecture'
        stat[kind][0]+=len(t)
        if kind=='terrain':
            v,t=simplify(name,v,t,thin(name))
            c,k=ground_colors(t,v)
            assert set(np.unique(k))<={15,127},name
        if kind=='foliage':
            inst=instances(name);assert np.all(np.isfinite(inst))
        assert len(t)==0 or (t[:,:3].min()>=0 and t[:,:3].max()<len(v)),name
        stat[kind][1]+=len(t)
    print('world',len(INDEX),'trees',sum(INDEX.values()),'triangles',stat)
if __name__=='__main__':test()
