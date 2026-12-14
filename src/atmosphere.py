"""Generate band-limited 3D weather fields and horizon irradiance constraints on the Colab GPU."""
import cupy as cp,numpy as np,time
from pathlib import Path
from cupyx.scipy.ndimage import map_coordinates
root=Path(__file__).resolve().parents[1]/'inputs'
def atmosphere(N=384):
    t=time.time()
    cp.random.seed(9817);q=cp.arange(N,dtype=cp.float32)
    a=cp.minimum(q,N-q)
    k2=a[:,None,None]**2+a[None,:,None]**2+a[None,None,:N//2+1]**2
    def field(low,high,index):
        x=cp.random.standard_normal((N,N,N),dtype=cp.float32)
        fft=cp.fft.rfftn(x)
        fft*=cp.exp(-k2/(high**2)-low**2/cp.maximum(.001,k2))*(k2+.01)**(-index*.25)
        u=cp.fft.irfftn(fft,s=x.shape)
        return u/cp.std(u)
    A=field(2.6,162,3.902)
    B=field(12,174,3.2)
    C=field(47,174,2.89)
    D=field(4.1,80,4.3)
    # periodic billow ridges and multiple scales of erosion
    V=cp.clip(cp.stack([A,abs(B)-.726,C,D],axis=-1)*43.96+127.,0,255).astype(cp.uint8)
    V.tofile(str(root/'sky.rgba'))
    cp.cuda.runtime.deviceSynchronize()
    print('spectral field',N,'seconds',time.time()-t,flush=True)
def ambient():
    t=time.time()
    z=cp.asarray(np.load(root/'data'/'wudang.npy'),dtype=cp.float32)
    yy,xx=cp.mgrid[:z.shape[0],:z.shape[1]].astype(cp.float32)
    acc=cp.zeros_like(z);a=np.deg2rad(-66)
    sun=cp.zeros_like(z)
    for i in range(64):
        angle=2*np.pi*i/64
        h=cp.zeros_like(z)
        for l in np.geomspace(26,6500,24):
            hi=map_coordinates(z,cp.stack([yy-l*np.sin(angle)/30.8,xx+l*np.cos(angle)/26.13]),order=1,mode='nearest')
            h=cp.maximum(h,(hi-z)/l)
        acc+=cp.arctan(h)
    for l in np.geomspace(26,9400,76):
        hi=map_coordinates(z,cp.stack([yy-l*np.sin(a)/30.8,xx+l*np.cos(a)/26.13]),order=1,mode='nearest')
        sun=cp.maximum(sun,(hi-z)/l)
    np.savez_compressed(root/'geo'/'horizons.npz',sky=cp.asnumpy(cp.clip(1-acc/64,0,1)).astype('f2'),sun=cp.asnumpy(cp.arctan(sun)).astype('f2'))
    print('terrain horizons',time.time()-t,flush=True)
if __name__=='__main__':atmosphere();ambient()
