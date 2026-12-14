"""Test each camera centre interval against static records. Probe its surroundings and check the two projections."""
from terrain4 import *
from route import *
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
import argparse
def probe(engine,p,ns=192):
    ray=np.diff(p,axis=0).astype('f4')
    result=engine.run(np.float32(p[:-1]),ray,output=1)
    hits=np.where(result['tfar']<=1.00002)[0]
    i=np.arange(ns)
    z=(i+.5)*2/ns-1;r=np.sqrt(1.-z**2)
    theta=i*2.39996323
    directions=np.column_stack([np.cos(theta)*r,np.sin(theta)*r,z]).astype('f4')
    nearest=[];ids=[]
    for k in range(0,len(p),128):
        group=np.float32(p[k:k+128])
        ray=engine.run(np.repeat(group,ns,axis=0),np.tile(directions,(len(group),1)),query='DISTANCE').reshape(-1,ns)
        nearest.extend(np.min(ray,axis=1));ids.extend(np.argmin(ray,axis=1))
    distances=np.array(nearest)
    j=distances.argmin()
    tight=np.where(distances<1.25)[0];trouble=[]
    for i in tight:
        if distances[i]<=min(distances[max(0,i-23):i+24]):trouble.append([round(float(i)/60,3),round(float(distances[i]),3)])
    return {'segment_hits':list(map(int,hits)),'hit_geometries':list(map(int,result['geomID'][hits])),'sampled_min':round(float(distances[j]),4),'time':round(float(j)/60,3),'margin':trouble[:18],'directions':ns}
def test():
    path,cam=getroute();frames=len(cam)
    (BASE/'qa').mkdir(exist_ok=True)
    result={}
    obstacles=[]
    for file in sorted((BASE/'scenes').glob('*.npz')):
        obstacles.append((file.stem,file,False))
    for file in sorted(COMMON.glob('pal_*.npz')):obstacles.append((file.stem,file,True))
    engine=EmbreeScene();refs=[]
    for tag,fname,zx in obstacles:
        with np.load(fname) as f:
            p=f['p'];v=f['f']
        if zx:p=world('zixiao',p)
        refs.append(TriangleMesh(scene=engine,vertices=np.ascontiguousarray(p,'f4'),indices=v))
    summary=probe(engine,path[:,:3],256)
    print('geometry',str(summary)[:600],flush=True)
    print([(round(i/60,3),obstacles[j][0])for i,j in zip(summary['segment_hits'],summary['hit_geometries'])][:14])
    result['architecture']=summary
    del refs,engine
    length=float(np.linalg.norm(np.diff(path[:,:3],axis=0),axis=1).sum())
    s=path[:,2]-slope(path[:,0],path[:,1])
    result.update(frames=frames,arc_length_m=length,analytical_height_min=float(s.min()),height_min_at_s=float(s.argmin()/60))
    print('length',length,'m / samples',frames,'min. height',s.min(),s.argmin()/60)
    (BASE/'qa'/'local-path.json').write_text(json.dumps(result,indent=2),'utf8')
if __name__=='__main__':test()
