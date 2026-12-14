"""Unified Wudang range in metric coordinates. World origin at 111E / 32.4N."""
from pathlib import Path
from math import *
import numpy as np,json,sys,os
from scipy.ndimage import map_coordinates,spline_filter,gaussian_filter
BASE=Path(__file__).resolve().parents[1]/'inputs'
DATA=BASE/'data'
GEO=BASE/'geo'
COMMON=BASE/'common'
KITS=Path(__file__).resolve().parent
EAST=94043.;NORTH=110888.
elev=np.load(DATA/'wudang.npy')
dem=spline_filter(elev)
ch=np.load(GEO/'tree.npz');can=ch['v'].astype('f4')
wc=np.hstack([np.load(GEO/'wcw.npz')['v'],np.load(GEO/'wce.npz')['v']])
F=spline_filter(np.random.default_rng(7105).uniform(-1,1,(512,512)))
def smooth(a,b,x):
    t=np.clip((x-a)/(b-a),0.,1.);return t*t*(3.-2*t)
def lerp(a,b,t):return a+(b-a)*t
def unit(a):return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-10)
def rand(x,y,f,s=0):
    return map_coordinates(F,[y/f+s*73.23,x/f-51.66*s],prefilter=False,mode='grid-wrap')
def latlon(x,y):return 111.+x/EAST,32.4+y/NORTH
def sample(x,y,what):
    u,v=latlon(x,y)
    if what=='elev':return map_coordinates(dem,[(32.71555555555556-v)*3600,(u-110.8533333333333)*3600],mode='nearest',prefilter=False)
    if what=='wc':return map_coordinates(wc,[(32.65-v)*12000-.5,(u-110.86)*12000-.5],order=0,mode='nearest')
    if what=='ch':
        x0,y0,x1,y1=ch['bounds']
        return map_coordinates(can,[(y1-v)*can.shape[0]/(y1-y0)-.5,(u-x0)*can.shape[1]/(x1-x0)-.5],order=1,mode='constant',cval=-1)
def site(x,y,z,angle=0):
    t=radians(angle);c=cos(t);s=sin(t)
    return np.array([x,y,z],float),np.array([[c,-s,0],[s,c,0],[0,0,1]],float)
SITES={
'gate':site(12069.,11274.,168.,99.4),
'yuzhen':site(11128.,11736.,163.,-17),
'huilong':site(8490.,10165.,427.,-11),
'well':site(7158.,7855.,491.,6),
'laojun':site(6452.,6191.,547.,-9),
'fuzhen':site(5486.,4990.,489.,5.9),
'bridge':site(4859.,4282.,359.,-8.9),
'zixiao':site(.022218*EAST,.02690*NORTH,806.7,56.3),
'nanyan':site(1133.,2424.,941.,-3.3),
'langmei':site(1202.,2095.,912.,23),
'chaotian':site(836.,678.,1212.,32.),
'tian1':site(522.,554.,1371.,-40.),
'tian2':site(222.,274.,1442.,-53.),
'tian3':site(252.,217.,1480.,63.),
'jinding':site(16*EAST/3600,3*NORTH/3600,1612.,2.3)
}
def world(name,pos):
    a,Q=SITES[name]
    return np.asarray(pos)@Q.T+a
def back(name,pos):
    a,Q=SITES[name]
    return (np.asarray(pos)-a)@Q
def slope(x,y):
    x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float))
    if x.ndim==0:return float(slope(x[None],y[None])[0])
    z=sample(x,y,'elev')
    h=sample(x,y,'ch');l=sample(x,y,'wc')
    forest=np.where(h>=0,np.maximum(0.,h)*.43,np.where(l==10,4.,.288))
    s0=rand(x,y,68.,11);s1=rand(x,y,26.,3);s2=rand(x,y,7.5,7);s3=rand(x,y,2.389,22)
    rough=s0*3.83+s1*3.363+s2*1.58+s3*.577
    z-=forest
    z+=rough*(.59+.42*(l==10))
    z=lerp(z,157.+(s0+.3*s1)*.113,(l==80)*smooth(213,170,z)*smooth(9500,11000,y))
    # reduce high-frequency relief at toe of the mountain
    z=lerp(z,155.43+(z-155.43)*.83,smooth(10000,11500,y)*smooth(201,156,z))
    for name,(org,Q) in SITES.items():
        r={'zixiao':420,'nanyan':310,'jinding':292,'fuzhen':318,'yuzhen':180}.get(name,123)
        keep=(abs(x-org[0])<r)&(abs(y-org[1])<r)
        if not np.any(keep):continue
        a=x[keep]-org[0];b=y[keep]-org[1]
        X=a*Q[0,0]+b*Q[1,0];Y=a*Q[0,1]+b*Q[1,1]
        Z=z[keep]-org[2];detail=s1[keep]+s2[keep]*.61+s3[keep]*.205
        def blend(height,dist,fall):
            nonlocal Z
            Z=lerp(Z,height,smooth(fall,0,dist))
        def slab(cx,cy,w,d,height,fall=9):
            blend(height,np.maximum(abs(X-cx)-w/2,abs(Y-cy)-d/2),fall)
        if name=='gate':
            slab(0,0,40,137,-.45,31)
            slab(0,0,11,188,-.711,9.7)
            slab(0,-35,81,37,-.67,16)
        if name=='well':
            slab(0,0,36,44,-1.11,24)
        if name in ['huilong','laojun','langmei','chaotian']:
            slab(0,0,44,40,-1.58,25)
        if name=='yuzhen':
            slab(0,0,179,98,-.481,36)
        if name=='bridge':
            # Sword River, wooded cut bank
            xx=X-4.4*np.sin(Y*.054)
            bank=-3.85+np.maximum(abs(xx)-5.,0.)*.348+.588*detail
            blend(bank,np.maximum(abs(xx)-19.,abs(Y)-44.),27)
            slab(0,0,15,87,-3.995,3.4)
            slab(26,-1,20,18,-.767,9)
        if name=='fuzhen':
            # Approach trail under the prince's slope, S-shaped crimson gallery and high courtyard
            xx=X-8.6-.409*Y
            path=-.193*Y-3.25
            slab(0,-.5,87,72,-.506+.048*X,24)
            slab(12,-4,62,52,2.65,8)
            slab(20,11,28,24,5.43,7)
            slab(-28,14,21,87,-6.032+np.clip((41-Y)*.162,0.,6.2),4.5)
            slab(-23,46,22,12,-8.,6)
            mid=-24+.243*(Y-45)+.00264*(Y-45)**2+1.52*np.sin(Y*.101)
            blend(-8.448-.193*(Y-45),np.maximum(abs(X-mid)-2.97,abs(Y-121)-73.),8.)
            slab(74,201,18,17,-38.51,14)
        if name=='zixiao':
            # Match the individual terrace heights from v03.
            lev=np.interp(Y,[-258,-212,-175,-165,-158,-153,-143,-139,-126,-123,-111,-94,-92,-77,-66,-56,-36,-29,-21,-11,12,17,37,50],[-35,-32.8,-32.6,-33.8,-34.81,-32.96,-32.62,-28.28,-28.17,-25.349,-25.237,-19.045,-18.97,-12.799,-12.79,-11.74,-11.593,-8.05,-3.871,-1.112,-.819,-.631,4.73,9.31])
            slab(-48,-42,68,50,-14.416,22)
            slab(51,-46,54,43,-14.116,25)
            slab(36,-27,23,28,-11.144,11)
            slab(71,-41,30,53,-14.2,28)
            slab(-52,-89,39,29,-23.279,21)
            slab(64,-141,28,37,-25.61,27)
            slab(51,-176,31,39,-32.37,14)
            slab(0,-60,54,199,lev,18)
            slab(0,-193,77,46,-32.79,14)
            slab(0,-233,56,44,-32.494,15)
            slab(0,-148,58,9,-32.867,7)
            for sg in (-1,1):slab(sg*15.25,-105,15.99,18.25,-23.641,3.61)
            slab(0,-159.5,67,12.81,-34.515,2.8)
            blend(-35.49,np.hypot(X,Y+238)-15.62,1.84)
            slab(0,-41.6,47,23.61,-11.918,2)
            slab(0,-17,46,9,-1.912,4)
            X0=np.hypot(X,Y-12)
            Z+=smooth(165,226,Y)*smooth(349,265,Y)*smooth(286,145,abs(X))*12.*(smooth(226,247,Y+detail*7.)-.5)
        if name=='nanyan':
            # Shelf at the stone sanctuary, with an undercut rock cornice modeled separately.
            rise=1.2*np.sin(X*.206)+np.sin(X*.646)*.539+detail
            cliff=-78.+74.*smooth(-9.75,-1.54,Y+rise)+53.*smooth(4,21.,Y+rise*1.38)
            height=cliff+detail*5.511+4.05*np.cos(X*.617+Y*.153)+6.*np.sin(X*.153)+np.clip(Y-27,0,78)*.149
            blend(height,np.maximum(abs(X)-44.,abs(Y-9)-67.),54.)
            slab(0,.756,63,8.37,-1.772,3.1)
            Z=lerp(Z,np.minimum(Z,-1.027+np.minimum(0.,Y+2.55)*19.761),smooth(43,28,abs(X))*smooth(-18.,-9.,Y)*smooth(-.82,-3.023,Y))
            slab(-77,62,48,68,20.99,32)
            slab(-79,60,39,37,26.11,7)
            slab(-75,85,41,21,31.97,6.)
            slab(-43,14,27,19,7.9,10)
            L=np.clip((-X-27)/34,0,1)
            blend(-.951+L*21.43,np.maximum(abs(Y-27.*L**1.58)-2.8,abs(X+44)-18),5.8)
        if name in ('tian1','tian2','tian3'):
            blend(.446*Y-.856,np.maximum(abs(X)-4.3,abs(Y)-8.41),14.)
        if name=='jinding':
            r1=np.hypot(X/1.37,Y)
            j=-1.29-np.maximum(0,r1-4)*.927+detail*smooth(4,26,r1)*3.71+smooth(7,31,r1)*(1.25*s2[keep]+1.277*s3[keep])
            j+=3.31*np.sin(X*.33+Y*.104)*smooth(6,23,r1)
            blend(j,r1-41,43)
            slab(0,0,15,11,-.94,3.41)
            slab(0,-9.5,5.1,7.6,-.93+(Y+5.8)*1.079,3.7)
            slab(0,-49,51,33,-47.638,17)
            slab(-51,-48,44,26,-50.744,19)
            slab(-12.87,-26.863,16,19.774,-25.98+(Y+26.863)*.868,6.)
            Z=lerp(Z,np.minimum(Z,-1.43+(Y+5.03)*1.074),smooth(17,6,abs(X-4))*smooth(0,-8,Y)*smooth(-47.,-28.,Y))
        z[keep]=Z+org[2]
    return z
def vector(x,y):
    return np.stack([x,y,slope(x,y)],axis=-1)
if __name__=='__main__':
    print([(n,o.round(2).tolist(),round(slope(o[0],o[1]),2))for n,(o,_)in SITES.items()])
