"""Build GPU-resident textures and cutout mip chains. Run in the temporary Colab workspace."""
from pathlib import Path
import numpy as np,cv2,hashlib,json,sys,time,struct
root=Path(__file__).resolve().parents[1]/"inputs"
out=root/'textures';out.mkdir(exist_ok=True)
data=root/'data';common=root/'common'
def image(i,arr,typ=0,alpha=False):
    if typ==0:arr=arr.astype('u1')
    fn=out/f'{i:02d}.bin'
    with fn.open('wb') as fp:
        h,w=arr.shape[:2]
        L=int(np.log2(min(h,w)))+1
        fp.write(struct.pack('iiii',w,h,L,typ))
        v=arr
        for j in range(L):
            fp.write(np.ascontiguousarray(v.astype('u1' if not typ else 'f2')).tobytes())
            if j+1==L:break
            w//=2;h//=2
            if alpha:
                a=v.astype('f4')
                a[:,:,:3]*=a[:,:,3:]/255.
                a=cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA)
                a[:,:,:3]*=255./np.maximum(1.,a[:,:,3:])
                a[:,:,3]=np.minimum(255.,a[:,:,3]*1.144)
                v=a.clip(0,255).astype('u1')
            else:v=cv2.resize(v,(w,h),interpolation=cv2.INTER_AREA)
def main():
    s=cv2.imread(str(data/'kloofendal_38d_partly_cloudy_puresky.hdr'),-1)[:,:,::-1]
    s=np.clip(s,0,24.)
    image(0,np.dstack([s,np.ones(s.shape[:2],'f4')]),1)
    for i,name in enumerate(['grey_plaster_02','old_stone_wall_02','mossy_rock','chinese_cedar_bark','dark_wood','forest_ground_04','mossy_stone_wall','rock_pitted_mossy','weathered_brown_planks','old_sandstone_02','monastery_stone_floor']):
        def get(f):return cv2.resize(cv2.imread(str(data/'surfaces'/(name+'_'+f+'.jpg'))),(1024,1024),interpolation=cv2.INTER_CUBIC)[::-1,:,::-1]
        c=get('Diffuse').astype('f4')
        w=c.mean(axis=2);m=np.clip((w-w.mean())*max(.734,min(2.12,39/max(1,w.std())))+128.,0,255)
        n=get('nor_gl')
        ao=get('arm')
        image(i+1,np.dstack([m,n[:,:,:2],ao[:,:,0]]))
        image(48+i,np.dstack([c,ao[:,:,1]]))
    for i,v in enumerate(np.load(common/'needles.npy')):
        image(16+i,v,alpha=True)
    for i,v in enumerate(np.load(common/'art.npy')):image(30+i,v)
    rng=np.random.default_rng(803)
    x=rng.normal(128,59,(1024,1024,4)).clip(0,255)
    image(33,x)
    print('Surface resources',len(list(out.glob('*.bin'))),flush=True)
if __name__=='__main__':main()
