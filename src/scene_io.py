"""Convert indexed architectural meshes and transformable tree prototypes into OptiX triangle input."""
from landscape import *
import struct
def write(name,P,F,UV,CO,N=None):
    V=np.column_stack([P,N if N is not None else np.zeros_like(P),UV]).astype('f4')
    color=np.uint32(np.clip(CO[:,:3]*255+.5,0,255))
    I=np.ascontiguousarray(np.column_stack([F,color[:,0]|(color[:,1]<<8)|(color[:,2]<<16)|(np.uint32(CO[:,3])<<24)]),'u4')
    with (out/(name+'.mesh')).open('wb') as fh:
        np.int32([len(V),len(I)]).tofile(fh);V.tofile(fh);I.tofile(fh)
def asset_pack(base,docs,prefix,worldname,keep=None):
    for i,record in enumerate(docs):
        if keep is not None and i not in keep:continue
        with np.load(base/record['file']) as A:
            points=world(worldname,A['p'])
            key=prefix+'_%03d'%i
            write(key,points,A['f'],A['uv'],A['c'])
def encode():
    a=np.load(out/'planting.npy')
    m=np.load(COMMON/'stands.npy')
    ok=(np.abs(m[:,0])<102)&(m[:,1]>-259)&(m[:,1]<72)
    m=m[ok]
    m[:,:3]=world('zixiao',m[:,:3])
    m[:,4]+=radians(56.3)
    a=np.vstack([a,m])
    if (BASE/'scenes'/'extra.npy').exists():a=np.vstack([a,np.load(BASE/'scenes'/'extra.npy')])
    docs=json.loads((COMMON/'palace.json').read_text())
    asset_pack(COMMON,docs,'zx','zixiao')
    for f in sorted((BASE/'scenes').glob('*.npz')):
        with np.load(f) as e:write('build_'+f.stem,e['p'],e['f'],e['uv'],e['c'])
    print('imported static',len(list(out.glob('*.mesh'))))
    trees=json.loads((COMMON/'trees.json').read_text())
    batches=[];tri=0;assigned=np.zeros(len(a),bool)
    for item in trees:
        file=item['file']
        s,level,variant=item['species'],item['level'],item['variant']
        ids=(a[:,8]==s)&(a[:,9]==level)&(a[:,10]==variant)
        if not ids.any():continue
        assigned|=ids
        aa=a[ids]
        with np.load(COMMON/file) as src:v=src['v'];f=src['f']
        t=v[f[:,0]]
        name='tree'+str(len(batches))
        write(name,v[:,:3],f,v[:,9:11],np.c_[t[:,6:9],t[:,11]],v[:,3:6])
        aa[:,:8].copy().astype('f4').tofile(out/(name+'.inst'))
        tri+=len(f)*len(aa)
        batches.append((name,len(aa)))
    # Rare variants culled by the cut of the original tree library
    print('trees',len(a),'placed',int(assigned.sum()),'equivalent triangles',tri,flush=True)
    print('instances omitted',np.unique(a[~assigned,8:11],axis=0)[:12],flush=True)
    models=sorted([f for f in out.glob('*.mesh') if not f.name.startswith('tree')])
    with (out/'world.lst').open('w') as idx:
        idx.write('\n'.join([p.stem+' 0' for p in models]+[j+' '+str(n)for j,n in batches])+'\n')
    with (out/'camera.bin').open('wb')as h:flight.tofile(h)
    print('cameras',flight.shape,'static',len(models),'canopy',len(batches),flush=True)
if __name__=='__main__':encode()
