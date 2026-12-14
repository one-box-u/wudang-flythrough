"""Geographic background in local ENU metres. Refined platform and cliff constraints near the monument."""
from carve import *
from scipy.ndimage import map_coordinates,spline_filter,gaussian_filter
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree
def fade(a,b,x):
    t=np.clip((x-a)/(b-a),0.,1.);return t*t*(3.-2*t)
def mix(a,b,t):return a+(b-a)*t
R=np.random.default_rng(177)
F=spline_filter(R.uniform(-1,1,(512,512)))
def noise(x,y,f,s=0):
    return map_coordinates(F,[y/f+78.13*s,x/f-101.67*s],mode='grid-wrap',prefilter=False)
angle=radians(56.30)
cs=cos(angle);sn=sin(angle)
# map registration fitted to the Zixiao precinct opening and upslope forest edge
lon0=111.022218;lat0=32.42690
dsm=spline_filter(np.load(DATA/'wudang.npy'))
ch=np.load(DATA/'chm.npz');can=ch['v'].astype('f4')
wc=np.hstack([np.load(DATA/'wcW.npz')['v'],np.load(DATA/'wcE.npz')['v']])
def earth(x,y):
    return (lon0+(cs*x-sn*y)/94043.,lat0+(sn*x+cs*y)/110888.)
def sample(x,y,what):
    u,v=earth(x,y)
    if what=='elevation':
        return map_coordinates(dsm,[(32.71555555555556-v)*3600,(u-110.85333333333334)*3600],mode='nearest',prefilter=False)
    if what=='land':
        a=(111.-u)*12000.;b=(32.52158333333334-v)*12000.
        return map_coordinates(wc,[b-.5,1071.5-a],order=0,mode='nearest')
    if what=='ch':
        lo,bt,rt,t=ch['bounds']
        return map_coordinates(can,[(t-v)*can.shape[0]/(t-bt)-.5,(u-lo)*can.shape[1]/(rt-lo)-.5],order=1,mode='constant',cval=-1)
def natural(x,y):
    z=sample(x,y,'elevation')-806.7
    r=sample(x,y,'ch')
    z-=np.where(r>=0,r*.39,4.49)
    z+=noise(x,y,29,1)*3.76+noise(x,y,9,7)*1.65+noise(x,y,2.45,5)*.423
    # Exposed ledges on the Zhanqi crest; the underlying ridges are DSM, not generated peaks.
    a=248+noise(x,y*.01,27,3)*10.+noise(x,y*.061,6,5)*4.-.105*x
    band=fade(165,215,y)*fade(353,268,y)*fade(340,158,abs(x))
    z+=band*(12.8*(fade(a-8,a+4,y)-.5)+noise(x,y*1.79,11,14)*4.6+noise(x,y*2.39,4,15)*1.9)
    return z
def footprint(x,y,x0,y0,w,d,m):
    return fade(m,0.,np.maximum(abs(x-x0)-w*.5,abs(y-y0)-d*.5))
def ground(x,y):
    x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float))
    if x.ndim==0:return float(ground(x.reshape(1),y.reshape(1))[0])
    z=natural(x,y)
    def clampyard(cx,cy,w,d,h,m):
        nonlocal z
        z=mix(z,h,footprint(x,y,cx,cy,w,d,m))
    yt=[-259,-219,-169,-165,-160,-155,-153,-143,-138,-126,-123,-111,-94,-92,-77,-66,-56,-36,-29,-21,-11,12,17,37,50]
    zt=[-35,-32.9,-32.6,-33.78,-34.82,-34.17,-32.8,-32.62,-28.31,-28.14,-25.3,-25.19,-19.02,-18.986,-12.81,-12.78,-11.75,-11.58,-7.96,-3.84,-1.08,-.786,-.57,4.5,8.263]
    lev=np.interp(y,yt,zt)
    clampyard(-43,-37,67,44,-14.28,21)
    clampyard(46,-43.7,42,42,-13.981,23)
    clampyard(39,-27,21,26,-10.42,11)
    clampyard(72,-41,24,41,-13.895,26)
    clampyard(-53.1,-88.6,38,29,-23.158,16)
    clampyard(64.35,-137,28,32,-24.994,19)
    clampyard(52,-180,30,34,-32.2,14)
    clampyard(0,-60,54,198,lev,14)
    clampyard(0,-195,74,46,-32.699,17)
    clampyard(0,-232,51,40,-32.413,16)
    clampyard(0,-238,30,25,-35.39,4.75)
    clampyard(0,-159.5,67,13,-34.66,3.5)
    clampyard(0,-148,58.4,9.38,-32.68,9.33)
    for s in S:
        clampyard(15.25*s,-105,15.96,18.1,-23.627,3.95)
    # gradual scallops in planted beds either side of the staircase
    z+=.173*noise(x,y,2.1,6)*fade(4.,7.,abs(x))*fade(36.,22.,abs(x))*fade(24,19,abs(y+96))
    # set back the banks from stone risers, leave a graded transition at the ends
    for lo,hi,val,w in [(-142.9,-124,-28.102,27),(-123.99,-112.11,-25.5,27),(-77.3,-56.73,-13.03,25.1),(-56.53,-35.88,-11.73,25.18),(-35.82,-28.74,-8.03,17.311),(-28.65,-21.33,-3.974,16.92),(-21.26,17.26,-.999,22.35),(17.41,38.95,5.015,23.39)]:
        a=footprint(x,y,0,(lo+hi)/2,w*2,hi-lo,1.24)
        z=mix(z,np.minimum(z,val),a)
    clampyard(0,-239,53,35,-32.562,7.)
    z=mix(z,-35.49,fade(17.15,15.68,np.hypot(x,y+238.)))
    z=mix(z,np.minimum(z,-34.626),footprint(x,y,0,-159.5,68.51,12.13,1.8))
    return z
def terrain():
    # nonuniform mesh. steps of <1m in the inner precinct, progressively coarser in distance.
    def axis(limit):
        i=np.arange(1,limit+1)
        return i*.736+197.5*(i/limit)**3+971.*(i/limit)**5+11122.*(i/limit)**14
    a=axis(407)
    v=np.r_[-a[::-1],0,a]
    x,y=np.meshgrid(v,v-70.)
    n=len(v);z=ground(x,y)
    dy,dx=np.gradient(z,v,v)
    N=normal(np.stack([-dx,-dy,np.ones_like(z)],-1))
    ambient=np.clip(1.+(z-gaussian_filter(z,3.1))*.027,.55,1.08)
    land=gaussian_filter((sample(x,y,'land')==10).astype('f4'),1.8)
    crown=sample(x,y,'ch')
    density=np.maximum(.04+.881*land,fade(1,12,crown))
    density=gaussian_filter(density,1.01)
    tone=.41+.289*noise(x,y,66,12)+.187*noise(x,y,18,4)+.126*noise(x,y,8,2)
    colour=np.stack([ambient,density,tone],axis=-1)
    arr=np.dstack([x,y,z,N,colour]).reshape(-1,9).astype('f4')
    base=np.arange(n*n).reshape(n,n)[:-1,:-1].reshape(-1,1)
    f=(base+np.array([0,1,n,n,1,n+1])).astype('i4').reshape(-1,3)
    np.savez(CACHE/'slope.npz',p=arr,f=f)
    print('Ground triangles',len(f),flush=True)
    p=np.load(CACHE/'single_take.npz')['p'];d=p[:,2]-ground(p[:,0],p[:,1])
    print('minimum analytic clearance',d.min(),d.argmin()/60)
    print('first 11 seconds AGL',d[:660:60].round(1))
if __name__=='__main__':terrain()
