"""Generate rain drip sources from the actual mesh. Observe geometry and moving camera along the complete take."""
from landscape import *
def runoff():
    sources=[];rng=np.random.default_rng(719)
    def add(p,f,c):
        if not len(c):return
        material=c[:,3]
        ok=(material==12)
        poly=p[f[ok]]
        if len(poly)<1:return
        a=poly[:,0];b=poly[:,1];d=poly[:,2]
        u=np.cross(b-a,d-a)
        down=np.abs(u[:,2])>.00014
        vertices=np.unique(np.round(poly[down].reshape(-1,3)*200).astype('i4'),axis=0)/200
        t=track.query(vertices)[0]<48
        vertices=vertices[t]
        if not len(vertices):return
        # Look upslope on each side. Points on the four boundaries are candidates for a runoff lip.
        tr=cKDTree(vertices[:,:2])
        _,ix=tr.query(vertices[:,:2],k=min(11,len(vertices)))
        if len(vertices)<5:return
        minimum=vertices[ix,2].min(1)
        v=vertices[(vertices[:,2]-minimum)<.157]
        if not len(v):return
        v=v[rng.random(len(v))<.725];v[:,2]-=.1
        sources.append(np.column_stack([v,rng.uniform(.319,1.,len(v))]))
    for file in sorted(COMMON.glob('pal_*.npz')):
        with np.load(file)as a:add(world('zixiao',a['p']),a['f'],a['c'])
    for file in sorted((BASE/'scenes').glob('*.npz')):
        with np.load(file)as a:add(a['p'],a['f'],a['c'])
    src=np.vstack(sources).astype('f4')
    src.tofile(out/'runoff.bin')
    print('eave emission',len(src))
def margin():
    import embreex.mesh_construction as build
    from embreex.rtcore_scene import EmbreeScene
    positions=q[:,:3].astype('f4')
    grid=np.arange(0,len(positions),1)
    lines=np.diff(positions,axis=0)
    close=[]
    from scipy.spatial import cKDTree
    path=cKDTree(positions)
    engine=EmbreeScene()
    mesh=[];labels=[]
    for a in sorted(out.glob('*.mesh')):
        if not a.name.startswith(('w_','m_','d_')):continue
        with a.open('rb') as f:
            n,m=np.fromfile(f,dtype='u4',count=2)
            v=np.fromfile(f,dtype='f4',count=int(n)*8).reshape(-1,8)[:,:3].copy()
            t=np.fromfile(f,dtype='i4',count=int(m)*4).reshape(-1,4)[:,:3].copy()
            if not m:continue
            mesh.append(build.TriangleMesh(scene=engine,vertices=v,indices=t));labels.append(a.name)
    def verify(engine,labels):
        ans=engine.run(positions[:-1],lines,output=1)
        i=np.where(ans['tfar']<=1.)[0]
        angles=np.arange(200)*2.39996323
        z=(np.arange(200)+.5)/100.-1.;r=np.sqrt(1-z*z);d=np.column_stack([r*np.cos(angles),r*np.sin(angles),z]).astype('f4')
        vals=[]
        for a in range(0,len(q),90):
            v=positions[a:a+90]
            rays=engine.run(np.repeat(v,200,axis=0),np.tile(d,(len(v),1)),query='DISTANCE').reshape(-1,200)
            vals.extend(rays.min(1))
        D=np.asarray(vals);t=D.argmin()
        print('min',round(float(D[t]),3),round(t/60,3),'hits',len(i),[(j,labels[ans['geomID'][j]]) for j in i[:8]],flush=True)
        return {'hits':[int(s) for s in i],'nearest':float(D[t]),'index':int(t),'under1':[(int(j),float(D[j]))for j in np.where(D<1.)[0]][:50]}
    stats={'ground':verify(engine,labels)}
    del mesh,engine
    engine=EmbreeScene();mesh=[];labels=[];modified=[]
    for a in sorted(out.glob('tree*.inst')):
        I=np.fromfile(a,'f4').reshape(-1,8)
        ctr=I[:,:3].copy();ctr[:,2]+=I[:,3]*.51
        dist=path.query(ctr)[0]
        nearby=np.where(dist<I[:,3]*np.maximum(1.23,I[:,6]*1.28)+3.1)[0]
        if not len(nearby):continue
        with a.with_suffix('.mesh').open('rb') as f:
            n,m=np.fromfile(f,dtype='u4',count=2)
            v=np.fromfile(f,dtype='f4',count=int(n)*8).reshape(-1,8)[:,:3].copy()
            t=np.fromfile(f,dtype='i4',count=int(m)*4).reshape(-1,4)[:,:3].copy()
        for j in nearby:
            x,y,z,h,rot,light,w,var=I[j]
            R=np.array([[cos(rot),sin(rot),0],[-sin(rot),cos(rot),0],[0,0,1]],'f4')
            k=0
            for k in range(7):
                V=(v*(h*np.array([w,w,1],'f4')))@R+I[j,:3]
                valid=path.query(V,distance_upper_bound=2.16)[0].min()
                if valid>=1.807:break
                if k>=3:h*=.887
                w*=.876
            if k:
                I[j,3]=h;I[j,6]=w;modified.append((a.name,int(j),int(k)))
            mesh.append(build.TriangleMesh(scene=engine,vertices=V,indices=t));labels.append(a.name+' #'+str(j))
        I.tofile(a)
    print('nearest trees',len(labels),'trimmed',len(modified),flush=True)
    stats['trees']=verify(engine,labels);stats['pruned']=modified
    (BASE/'terrain-qa.json').write_text(json.dumps(stats,indent=2))
if __name__=='__main__':runoff();margin()
