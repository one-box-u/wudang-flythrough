"""Wudang Skyway — single spline in real regional coordinates, with continuous speed ramps."""
from terrain4 import *
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.ndimage import gaussian_filter1d,maximum_filter1d
FPS=60;DUR=118;FRAMES=DUR*FPS
K=[]
def key(t,x,y,z,yaw,pitch,roll=0,lens=86,focus=91):
    K.append([t,x,y,z,yaw,pitch,roll,lens,focus])
def sitekey(n,t,x,y,z,yaw,pitch,roll=0,lens=86,focus=45):
    o,q=SITES[n]
    a=degrees(atan2(q[1,0],q[0,0]))
    key(t,*world(n,[x,y,z]),yaw-a,pitch,roll,lens,focus)
# 01 — Through the northern threshold. Down to the open central span of the stone arch.
def gate(*args):sitekey('gate',*args)
gate(0,-9,-156,30,5,-12,4,71,164)
gate(1.7,-1,-91,20,3,-11,-7,80)
gate(3.6,.776,-32,7,-2,-5,-7,81)
gate(4.72,.122,-9,3.76,-1,9,7,94,12)
gate(5.313,0,1.9,3.291,2,3,4,99,10)
gate(6.12,2.82,20,7.23,12,8,17,96)
gate(7.45,28.,61.,38.,31,2,23,91)
key(9.43,11841,11491,304,-64,-9,-9,96)
key(11.61,11254,11771,282,-99,-30,-24,90)
key(12.849,11054,11687,249,-135,-22,-9,92)
key(14.558,10636,11360,439,-124,-14,14,95)
# 02 — Huilong ridge, grinding well and Laojun.
key(17.847,8811,10338,614,-122,-12,-4,95)
key(19.24,8484,10144,499,-145,-25,-15,94)
key(20.52,8304,9848,577,-161,-9,-12,96)
key(23.15,7601,8391,665,-145,-8,15,90)
key(24.91,7251,7940,565,-136,-29,10,93)
key(25.864,7176,7848,534,-161,-19,-17,92)
key(27.268,7046,7484,587,-169,-15,4,94)
key(29.94,6461,6203,621,-154,-21,18,95)
key(31.983,5863,5611,643,-144,-23,-6,94)
# 03 — From the upper approach of Fuzhen to the sinuous red gallery.
def fz(*args):sitekey('fuzhen',*args)
fz(33.88,119.,253.,106.,-157,-31,-7,93)
fz(35.52,12.,127.,31.,-159,-24,-5,95)
fz(37.38,-18.268,61.,4.171,-171,-25,-11,98)
fz(38.33,-23.78,43.,4.537,-177,-31,6,97,20)
fz(39.632,-26.064,28.81,-1.691,-179,-12,9,97,12)
fz(40.606,-26.891,18.403,.097,-176,10,-5,94,15)
fz(41.548,-29.167,7.823,4.319,-190,22,-20,95,18)
fz(42.53,-29.152,-5.358,15.416,-228,3,-17,92)
fz(43.838,-19.134,-25.811,24.792,-300,-32,4,85)
fz(45.21,-4.141,-48.27,35.11,-357,-31,13,84)
fz(46.56,-37.18,-88.18,62.245,-419,-22,9,91)
key(47.735,5290,4742,542,-479,-21,21,98)
key(49.84,4874,4301,420,-509,-32,13,96)
key(51.476,4498,3902,616,-490,-6,8,97)
key(54.372,3296,3157,895,-474,-8,9,98)
# 04 — Bank through the Zi Xiao axis, over the plaque and upper roof.
def zx(*args):sitekey('zixiao',*args)
zx(56.85,42,-514,152,-1,-16,-4,93)
zx(58.353,1.6,-258,59,-2,-24,-7,91)
zx(59.531,-4.56,-174,-4.41,0,-26,5,95)
zx(60.622,-1.37,-141.96,-15.41,3,-12,13,94)
zx(61.812,1.475,-110.91,-17.12,0,7,-8,92)
zx(63.232,.451,-81.43,-4.443,-4,13,-8,96)
zx(64.24,-1.66,-59.74,1.736,-3,5,8,96)
zx(65.157,-1.665,-39.492,-.201,5,9,12,94)
zx(66.473,1.331,-22.89,3.974,-3,11,2,87,24)
zx(67.483,5.996,-16.163,7.3,-22,5,-14,91,14)
zx(68.493,10.932,-15.766,10.913,-43,-1,-18,89,16)
zx(69.44,17.551,-12.496,16.782,-63,-14,4,88)
zx(70.776,18.608,2.66,26.44,-94,-34,16,87)
zx(72.179,-14.381,22.586,47.18,-132,-22,6,92)
key(73.677,1949,2914,915,-150,-14,14,91)
key(75.099,1646,2678,1046,-126,-6,8,97)
# 05 — Sunlit cliff of the Nanyan stone shrine and the projecting dragon.
def ny(*args):sitekey('nanyan',*args)
ny(76.884,164,-64,58,-76,-18,17,91)
ny(78.138,75,-28,22,-76,-16,6,95)
ny(79.724,29,-13,6.27,-67,-10,-7,91,28)
ny(80.975,10.965,-10.798,3.096,-53,-7,3,88,13)
ny(81.83,1.161,-9.331,1.67,-23,-4,12,87,9)
ny(82.61,-7.653,-9.931,2.741,11,-4,9,89,11)
ny(83.91,-25.31,-17.747,6.912,52,-9,1,90,21)
ny(85.665,-55.06,-40.571,24.26,92,-17,9,94)
ny(87.35,-59.04,-108.2,53.,142,-20,12,96)
key(89.28,1191,2072,1001,179,-15,17,93)
key(92.163,941,1095,1271,194,-2,-14,95)
key(93.7,855,694,1302,211,-17,8,96)
key(95.619,600,535,1408,236,7,17,95)
key(96.941,428,439,1453,218,13,-10,95)
key(98.76,203,260,1514,171,19,-16,95)
# 06 — Climb to the bronze sanctuary, orbit it and reveal the long line of mountains.
def jd(*args):sitekey('jinding',*args)
jd(100.38,-161,58,-57,115,12,-11,98)
jd(101.58,-103,-36,-18,76,4,-14,97)
jd(102.85,-57,-61,-12,47,4,-12,96)
jd(104.51,2.39,-42.61,-4.16,4,7,-8,95)
jd(105.77,11.75,-21.614,2.97,-26,5,-19,91,28)
jd(107.1,13.947,-8.284,4.38,-61,-4,3,84,14)
jd(108.33,10.841,-1.302,3.967,-81,-4,4,78,11)
jd(109.578,8.456,3.702,4.482,-112,-8,9,81,12)
jd(111.06,5.021,9.606,6.743,-150,-16,14,81,14)
jd(112.566,-4.869,12.453,9.836,-200,-24,13,83,16)
jd(114.049,-20.018,6.351,15.231,-251,-29,5,85)
jd(115.637,-31.346,-26.154,29.827,-307,-33,-3,87)
jd(117.06,-34.361,-76.452,54.224,-335,-29,-4,81)
jd(118.,-36.878,-141.825,89.839,-345,-25,-2,74,147)
keys=np.array(K,float)
keys[:,4]=np.degrees(np.unwrap(np.radians(keys[:,4])))
# Smoothed shape-preserving Hermite prevents overshoots near corners.
T=np.arange(-24,FRAMES+25,dtype=float)/60
def mixed(grid,a):
   return lerp(PchipInterpolator(grid[:,0],grid[:,1:],axis=0)(T),CubicSpline(grid[:,0],grid[:,1:],axis=0,bc_type='natural')(T),a)
C=mixed(keys,np.array([.39,.39,.41,.66,.695,.69,.66,.12]))
C[:,:3]=gaussian_filter1d(C[:,:3],4.21,axis=0)
C[:,3:]=gaussian_filter1d(C[:,3:],10.25,axis=0)
# Vertical fit at high-speed connections: lift over intervening ridges continuously.
X,Y,Z=C[:,:3].T
H=slope(X,Y)
TIGHT=np.array([[0,25],[2,12],[3.6,3],[7.3,3],[8.5,31],[23,43],[27,43],[30,40],[34,33],[36.9,14],[38,6],[40,2.34],[42,2.5],[43.78,14],[46.2,25],[49,32],[53.9,45],[56,40],[58.7,24],[60,8],[61.5,3],[70,7],[72,26],[74,34],[76.9,24],[78.3,12],[79.7,2],[84.5,2],[86,11],[88.6,36],[97,32],[99,27],[102,14],[104.4,4],[106,3],[108,2],[112,3],[115.2,24],[118,37]])
buffer=np.interp(T,*TIGHT.T)
for width in [38,18,8]:
    dz=np.maximum(0,H+buffer-C[:,2])
    C[:,2]+=gaussian_filter1d(maximum_filter1d(dz,size=width),width*.613)*1.089
def camera(params):
    yaw,pitch,roll=np.radians(params[3:6])
    f=np.array([sin(yaw),cos(yaw),0]);r=np.array([cos(yaw),-sin(yaw),0]);up=np.array([0.,0.,1.])
    ahead=f*cos(pitch)+up*sin(pitch);u=-f*sin(pitch)+up*cos(pitch)
    return np.r_[params[:3],r*cos(roll)-u*sin(roll),u*cos(roll)+r*sin(roll),ahead,f,r,tan(radians(params[6]/2)),params[7]]
def getroute():
    path=C[24:24+FRAMES]
    return path,np.array([camera(m) for m in path],dtype='f4')
def export():
    (BASE/'work').mkdir(exist_ok=True)
    q,c=getroute();v=np.gradient(q[:,:3],axis=0)*60
    sp=np.linalg.norm(v,axis=1)
    intervals=np.linalg.norm(np.diff(q[:,:3],axis=0),axis=1)
    agl=q[:,2]-slope(q[:,0],q[:,1])
    np.savez_compressed(BASE/'work'/'route.npz',q=q,c=c,agl=agl)
    print('duration',DUR,'length',round(intervals.sum(),1),'speed',sp.min().round(2),sp.max().round(2),'min AGL',agl.min(),agl.argmin()/60)
    print('top heading rates',np.max(abs(np.gradient(q[:,3:6],axis=0)*60),axis=0).round(1))
    print('t | xyz | h / v | head, pitch / along path')
    for i in range(0,FRAMES,120):
        print(i//60,*q[i,:3].round(0).astype(int),':',round(agl[i]),round(sp[i]),'|',round(q[i,3]%360),round(q[i,4]),'|',round(degrees(atan2(v[i,0],v[i,1]))%360))
if __name__=='__main__':export()
