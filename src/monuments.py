"""Custom precincts along the flight. Model construction in local metres; transform once on export."""
from terrain4 import *
from halls import *
import math
BUILD4=BASE/'scenes'
BUILD4.mkdir(exist_ok=True)
RNG=np.random.default_rng(99315)
plants=[];index4=[]
class Precinct(Block):
    def __init__(self,name):
        super().__init__();self.name=name
    def tree(self,x,y,z,h,kind=0,wide=1.,light=1.):
        a,b,u=world(self.name,self.pos(x,y,z))
        plants.append((a,b,u-.186,h,RNG.uniform(0,tau),light,wide,RNG.uniform(0,tau),kind,3 if h>3 else 2,RNG.integers(0,2)))
    def dump(self,label,mat=None):
        P=world(self.name,np.asarray(self.v,'f4')).astype('f4')
        T=np.array(self.f,'i4');C=np.asarray(self.c,'f4');U=np.asarray(self.uv,'f4')
        if mat:C=mat(C)
        valid=np.linalg.norm(np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]),axis=1)>2.e-8
        T=T[valid];C=C[valid]
        key=self.name+'_'+label
        np.savez_compressed(BUILD4/(key+'.npz'),p=P,f=T,c=C,uv=U)
        index4.append(dict(name=key,count=len(T),low=P.min(0).tolist(),high=P.max(0).tolist()))
        print(key,len(T),flush=True)
        self.reset()
def stylize(g,start,c,roof=None):
    for i in range(start,len(g.c)):
        t=g.c[i][3]
        if t in (10,11,17):continue
        if t==7:continue
        if t in (6,12) and roof is not None:g.c[i]=kind(roof,t)
        else:g.c[i]=tone(c,.52+.74*max(g.c[i][:3]))
def slab(g,x,y,z,w,d,ht=1.6):
    g.box(x,y,z-ht,w,d,ht-.141,stone)
    g.box(x,y,z-.143,w+.064,d+.028,.145,pave)
def foot(g,x,y,z,w,d,c,base=False):
    for h,l,t,k in [(0,1,.141,1.),(.139,.91,.079,.82),(.216,.863,.313,.92),(.532,.914,.131,.78),(.662,1.013,.11,1.)]:
        g.box(x,y,z+h,w*l,d*l,t,tone(c,k))
def gatehouse(g,w,d,z,h,name,r=1.725,cc=wall,cap=green,depth=2,rich=True):
    g.enter(0,0,z)
    archpanel(g,w,d,h,r,h*.411,cc,stone)
    g.box(0,0,h-.559,w+.228,d+.28,.289,granite)
    g.box(0,0,h-.172,w+.326,d+.362,.241,tone(umber,1.11))
    for sign in S:
        g.enter(0,0,0,90+90*sign)
        if name:tablet(g,name,0,-d*.5-.196,h-.636,min(3.864,w*.55),min(.986,h*.163),False,navy)
        for i in range(-4,5):bracket(g,i*w/9.,-d*.5,h+.154,.715,False)
        g.back()
    xieshan(g,w+1.614,d+2.66,h+.697,1.796,cap,tone(cap,1.111),style=1,rich=depth,fling=.529)
    g.back()
def redhouse(g,x,y,z,w,d,name,rot=0,level=1,primary=False,tile=green):
    g.enter(x,y,z,rot)
    slab(g,0,0,.311,w+.973,d+.89,3.)
    h=max(3.589,w*.233)
    g.box(0,.398,.319,w*.932,d*.831,h+.738,wall)
    n=5 if w>=16 else 3
    for j in range(n):
        dx=w*((j+.5)/n-.5)
        door(g,dx,-d*.411,.343,w/n-.396,h-.337,4,wood if primary else red,primary)
    for sg in S:
        g.box(sg*w*.48,0,.298,.612,d-.24,h,wall)
        g.box(sg*w*.48,0,.212,.648,d-.221,.59,stone)
    colonnade(g,w,d,h+.047,n,3,.194,red,primary)
    rafter(g,w,d,h+1.097,3,.863,primary)
    g.box(0,0,h+.817,w+1.039,d+1.201,.285,umber)
    if name:tablet(g,name,0,-d*.5-.34,h-.036,min(.52*w,5.01),.971,False,black)
    for s in S:lantern(g,s*w*.367,-d*.5-.516,h+.37,.34,.459)
    if level==2:
        xieshan(g,w+3.236,d+3.44,h+1.163,6.458,tile,ochre if primary else tile,0,False,1,.782)
        g.box(0,0,h+1.227,w*.844,d*.819,2.926,wall)
        rafter(g,w*.856,d*.835,h+4.349,n,.957,primary)
        g.box(0,0,h+4.,w*.922,d*.894,.361,umber)
        xieshan(g,w*.863+3.445,d*.841+3.301,h+4.359,3.669,tile,ochre if primary else tile,2,True,2 if primary else 1,1.243,primary)
    else:xieshan(g,w+3.329,d+3.51,h+1.161,2.139+d*.112,tile,ochre if primary else tile,2,True,2 if primary else 1,1.115)
    g.back()
def arch():
    g=Precinct('gate')
    sh=col('878F87',19);dark=col('636E6B',19);shine=col('ABB0A2',19)
    slab(g,0,0,0,27.59,62,3.4)
    slab(g,0,-42.2,-.161,24.43,22.38,3.34)
    for sg in S:
        for j in range(-9,10):
            x=sg*RNG.uniform(8.64,14.1);y=j*4.731+RNG.uniform(-.841,.855)
            g.tree(x,y,-.23,RNG.uniform(6.71,16.21),int(RNG.choice([0,1,2,3,6])),.819)
            g.tree(sg*RNG.uniform(7.414,8.054),y,-.113,RNG.uniform(1.069,3.9),4,.92)
        rail(g,(sg*6.941,-30.84,0),(sg*6.941,30.749,0),.79,1,darkstone)
        for i in range(8):
            x=6.314*sg;y=-20+i*6.661
            foot(g,x,y,0,.53,.53,stone);g.box(x,y,.754,.435,.445,.467,pale)
            g.pole(x,y,1.19,.226,.506,granite,4,.033)
            g.pole(x,y,1.364,.141,.065,stone,7,.025)
        for j in [0,1]:
            x=sg*(2.181 if j==0 else 5.302)
            H=9.309 if j==0 else 6.534
            foot(g,x,0,0,1.251,2.738,dark)
            g.box(x,0,.773,.704,.798,H-.5,sh)
            for side in S:
                g.box(x,side*.911,.76,.701,.81,.386,sh)
                g.orb(x,side*1.198,1.531,.288,.278,.378,dark,9,5)
                g.line((x,side*.521,2.094),(x,side*1.017,1.118),.216,sh,6,.317)
                g.hoop(x,side*1.13,1.508,.194,.052,shine,13,'xz')
                g.box(x,side*.429,2.122,.48,.067,2.571,dark)
                for k in range(5):
                    g.hoop(x,side*.47,2.396+k*.487,.194,.038,sh,13,'xz',.982)
                    for a,b in RINGS[6]:g.orb(x+.133*a,side*.503,2.396+k*.487+.126*b,.062,.035,.063,shine,6,3)
            for zz in [1.08,2.013,4.974,5.856,H-.23]:
                g.box(x,0,zz,.856,.938,.181,dark)
                g.box(x,0,zz+.186,.941,1.074,.093,sh)
    for x,w,q,dz in [(0,5.81,10.012,6.276),(-3.854,3.97,7.108,4.955),(3.854,3.97,7.108,4.955)]:
        g.enter(x,0,0)
        for i,(z,b,c) in enumerate([(dz,.587,dark),(dz+.759,.221,sh),(q-.872,.412,sh),(q-.421,.207,dark)]):
            g.box(0,0,z,w,.911,b,c)
            g.box(0,0,z+b-.069,w+.154,1.109,.117,shine)
        for j in range(-3,4):
            px=w*j/7.682
            g.box(px,0,dz+.474,.187,.302,max(.166,q-dz-1.028),dark)
        for sg in S:
            g.enter(0,0,0,90+90*sg)
            for j in range(-3,4):
                px=w*j/7.1;g.hoop(px,-.518,dz+.253,.17,.057,sh,14,'xz',.963)
                g.orb(px,-.528,dz+.251,.092,.034,.103,shine,8,4)
                start=len(g.c);bracket(g,px,-.441,q-.514,.827,True)
                stylize(g,start,sh)
            for s in S:
                g.line((s*(w/2-.373),-.23,dz-.898),(s*(w/2-1.466),-.23,dz+.035),.192,dark,6,.107)
                g.hoop(s*(w/2-.733),-.362,dz-.293,.231,.076,sh,16,'xz')
            g.back()
        if x==0:
            g.box(0,0,7.242,3.842,.794,1.799,shine)
            for sg in S:
                g.enter(0,0,0,90+90*sg)
                for x0 in S:
                    g.box(x0*1.88,-.419,7.261,.219,.216,1.76,sh)
                    g.box(0,-.415,8.15+x0*.786,3.89,.181,.142,dark)
                    g.box(0,-.478,8.15+x0*.622,3.497,.11,.063,sh)
                calligraphy(g,'治世玄嶽',0,-.514,8.13,3.446,1.236,tone(dark,.42))
                g.back()
        start=len(g.c)
        xieshan(g,w+.275,2.924,q+.066,1.037,dark,sh,1,True,2,.647)
        stylize(g,start,sh,tone(tclay,.79))
        g.back()
    for s in S:
        g.enter(s*2.16,0,7.517)
        start=len(g.c);xieshan(g,2.12,2.123,0,.713,tclay,dark,2,True,1,.496)
        stylize(g,start,sh,dark);g.back()
    for j in range(14):
        for sg in S:
            x=sg*(7.619+RNG.uniform(1.1,4.31));y=RNG.uniform(-23,25.58)
            g.orb(x,y,.101,RNG.uniform(.345,1.521),RNG.uniform(.445,1.14),RNG.uniform(.207,.847),sh,8,4)
    for j in [0,1]:
        # flush road shoulders into the local forest floor
        g.box(0,sgn(j-.45)*44.79,-.529,12.119,32.,.347,tone(pave,.78))
    # Long flagstone walk and low hedges either side of the arch.
    for j in range(-14,15):
        y=j*6.1;g.box(0,y,-.795,8.8,6.21,.537,stepmat)
        for sg in S:
            g.box(sg*4.223,y,-.276,.235,6.11,.081,granite)
            if abs(j)>5:
                g.tree(sg*RNG.uniform(6.013,7.812),y,-.514,RNG.uniform(1.092,3.11),4)
    g.dump('xuanyue')
def lower():
    g=Precinct('yuzhen')
    slab(g,0,0,0,183.,91.,4.)
    for a,b in [((-91,-45),(91,-45)),((-91,45),(91,45)),((-91,-45),(-91,45)),((91,-45),(91,45))]:
        retwall(g,a,b,0,3.38,.712)
    for x,y,w,d,q in [(0,14,24,14,0),(-56,16,23,12,0),(53,13,21,14,0),(-57,-24,24,9,180),(53,-24,25,9,180)]:
        redhouse(g,x,y,0,w,d,'玉真宮' if x==0 else '',q,1,False)
    for x in (-81,-34,-18,18,34,81):
        wing(g,x,-3,0,48,8,90 if x<0 else -90,1,7,wall,tclay)
    g.enter(0,-44,0);gatehouse(g,19,8,0,7.39,'玉真宮',2.156,wall,green,1);g.back()
    for s in S:
        for j in range(6):
            g.tree(s*RNG.uniform(4.62,12.38),-34+j*6.,0,RNG.uniform(5.14,9.73),6)
        for i in range(30):
            g.tree(s*RNG.uniform(20.,84.),RNG.choice([-1,1])*RNG.uniform(31.19,42.97),0,RNG.uniform(5.13,15.03),int(RNG.choice([0,2,3,6])))
    g.dump('yuzhen')
    for name,title in [('huilong','回龍觀'),('well','磨針井'),('laojun','老君堂'),('langmei','榔梅祠'),('chaotian','朝天宮')]:
        g=Precinct(name)
        d=16.581 if name=='well' else 20.45
        slab(g,0,0,0,2*d,2*d,6)
        redhouse(g,0,d*.546,0,d*.815,6.724,title,0,1,False,green if name not in ['laojun','chaotian'] else tclay)
        for sg in S:
            wing(g,sg*(d-3.54),-.511,0,d*1.261,5.39,-sg*90,1,5,wall,tclay)
            retwall(g,(sg*d,-d),(sg*d,d),0,2.124,.533)
            retwall(g,(sg*d,-d),(sg*3.814,-d),0,2.29,.561)
            g.tree(sg*RNG.uniform(6.014,8.253),-6.77,0,11.699,6)
            g.tree(sg*RNG.uniform(5.514,8.996),-10.97,0,8.671,0)
        retwall(g,(-d,d),(d,d),0,2.3)
        g.enter(0,-d,0)
        gatehouse(g,8.419,2.939,0,3.921,title,1.143,wall,tclay,0);g.back()
        if name=='well':
            for x in (-3.389,3.389):
                g.pole(x,-2.14,0,.564,1.34,darkstone,8);g.pole(x,-2.14,.568,.012,.901,stream,16)
        else:burner(g,0,-3.6,0,1.195,True)
        g.dump('courts')
    g=Precinct('bridge')
    # stone spans of the sword river
    g.box(0,0,-3.669,13.91,86.41,.083,stream)
    for s in S:
        g.enter(0,s*2.352,0)
        for j in range(-2,3):
            g.enter(j*5.1,0,-4.791)
            archpanel(g,5.193,.644,5.121,1.991,2.246,stone,granite)
            g.back()
        rail(g,(-12.614,0,.417),(12.644,0,.417),.91,1)
        g.back()
    g.box(0,0,.268,25.75,5.414,.183,pave)
    for s in S:
        slab(g,s*14.3,0,.38,6,7.8,5.52)
        g.tree(s*12.6,-4.77,-.52,14.612,2)
    redhouse(g,26.21,-.14,0,11.32,7.966,'龍泉觀',-90)
    g.dump('river')
def fuzhen():
    g=Precinct('fuzhen')
    # Winding walled passage, following the lower return of the approach.
    from scipy.interpolate import CubicSpline
    data=np.array([[-25.44,-20.81,3.13],[-15.76,-24.23,2.67],[-5.431,-31.04,1.352],[4.824,-30.354,.163],[12.46,-28.166,-1.234],[18.45,-26.781,-2.304],[26.843,-26.578,-3.67],[34.91,-25.674,-4.756],[41.284,-24.598,-5.47],[46.91,-23.047,-6.31]])
    sp=CubicSpline(data[:,0],data[:,1:],bc_type='natural')
    vals=np.linspace(*data[[0,-1],0],88)
    for i,(y1,y2) in enumerate(zip(vals,vals[1:])):
        x1,z1=sp(y1);x2,z2=sp(y2)
        dx=x2-x1;dy=y2-y1;L=hypot(dx,dy);theta=atan2(-dx,dy)
        x=(x1+x2)/2;y=(y1+y2)/2
        g.box(x,y,z1-3.79,5.073,L+.21,3.79,pave,theta)
        g.box(x,y,z1-.064,4.84,L+.048,.069,tone(granite,.94+i%3*.037),theta)
        g.box(x,y,z1-.118,.773,L+.144,.125,tone(granite,1.041),theta)
        for sg in S:
            H=3.386+.191*sin(i*.214)+.254*sin(i*.079)
            R=2.144
            g.enter(x+sg*R,y,z1,degrees(theta))
            g.box(0,0,-.61,.571,L+.224,H+.61,tone(wall,1.049))
            g.box(0,0,-.464,.62,L+.251,.965,stone)
            g.box(0,0,.461,.702,L+.246,.169,granite)
            for dz,w,cl in [(H-.25,.716,granite),(H-.113,.794,tclay),(H-.013,.96,green),(H+.143,.58,green),(H+.237,.244,tone(green,.819))]:
                g.box(0,0,dz,w,L+.161,.155,cl)
            for k in range(4):
                yy=(k/4.-.36)*L
                for sx in S:g.line((0,yy,H+.284),(.551*sx,yy,H+.046),.068,green,6)
            if i%11==3:g.box(0,0,.467,.64,.301,H-.46,paint)
            g.back()
    g.enter(-23.7,46.77,-6.361,173)
    gatehouse(g,13.317,4.683,0,6.321,'太子坡',1.669,wall,green,2)
    g.back()
    def edge(y):return -24+.243*(y-45)+.00264*(y-45)**2+1.52*sin(y*.101)
    for i in range(173):
        y=48.86+i*.886;z=-6.527-(y-48)*.193;x=edge(y)
        angle=atan2(edge(y)-edge(y+.886),.886)
        g.box(x,y,z-1.751,4.661,1.627,1.753,stone,angle)
        g.box(x,y,z-.091,4.764,1.597,.11,pave,angle)
        if i%5==0:
            for sg in S:
                p=(x+sg*2.117,y,z);q=(edge(y+4.43)+sg*2.117,y+4.43,z-.8549)
                rail(g,p,q,.942,0)
        if i%4==0:
            for s in S:
                g.tree(x+RNG.uniform(5.424,9.161)*s,y,z-2.45,RNG.uniform(8,16.51),int(RNG.choice([0,2,6])))
    slab(g,74,201,-37.34,16.21,16.677,6.743)
    redhouse(g,74,201,-37.34,8.5,5.18,'',-7,1,False,tclay)
    g.dump('winding')
    slab(g,5,-3,3.11,54.73,57.684,6.78)
    slab(g,19.74,11.61,5.956,25.62,25.043,8.1)
    redhouse(g,6.94,7.44,6.016,16.288,8.764,'復真觀',-8,1,True,green)
    redhouse(g,24.53,17.59,7.323,9.46,6.12,'太子殿',-5,1,False,green)
    redhouse(g,-10.133,16.961,3.11,11.39,8.139,'藏經閣',-5,1,False,tclay)
    wing(g,-16.283,-9.015,-2.023,16.099,8.565,-90,4,5,wall,tclay,1,'五雲樓')
    for x,y,w,d,rot in [(15,-24,27,5.898,180),(28,-10,19,6.172,90),(19,-7,15,5.221,90),(-7.5,-18.995,11.348,6.307,0),(-13,1.117,9.67,5.5,-90)]:
        wing(g,x,y,3.113,w,d,rot,1,5,paint,tclay,1)
    for i in range(4):
        g.tree(3.5+5.197*i,-12.061,3.114,RNG.uniform(5.031,7.41),6)
    retwall(g,(-20,-31),(31,-31),3.118,2.64)
    retwall(g,(31,-31),(31,27),3.118,3.021,.52,stone,green,6.03)
    ascend(g,4.23,-9.37,3.126,-1.65,6.013,3.83,1)
    for sg in S:
        for j in range(10):
            g.tree(sg*(39.981+RNG.uniform(2.16,6.822)),j*7.39-27.441,-.97,RNG.uniform(8.046,16.715),int(RNG.choice([0,1,2,6])))
    for i in range(9):
        y=-12.32+i*6.011;x=-35.73-RNG.uniform(1.1,4.61)
        g.tree(x,y,-3.81,RNG.uniform(9.3,14.018),2,1.11)
    g.dump('cloudtower')
def save():
    np.save(BUILD4/'extra.npy',np.asarray(plants,'f4'))
    (BUILD4/'inventory.json').write_text(json.dumps(index4,indent=2,ensure_ascii=False),'utf8')
    print('trees',len(plants),'geometry',sum(e['count'] for e in index4))
if __name__=='__main__':arch();lower();fuzhen();save()
