"""Fixed world-space trees. Branches and alpha-tested leaf sprays for near plants, reduced crowns in the distance."""
from slope import *
from collections import defaultdict
from take import spline
CLR=np.array([[.239,.345,.206],[.341,.407,.199],[.141,.262,.212],[.191,.309,.204],[.304,.394,.166],[.443,.342,.159],[.163,.304,.191],[.197,.316,.214]])
# 0 oak, 1 deciduous tips, 2 fir, 3 pine, 4 small shrubs, 5 coloured canopy, 6 columnar cypress
WIDTH=[.37,.36,.196,.313,.591,.415,.127,.181]
BASE=[.31,.329,.19,.548,.039,.304,.069,.617]
def specimen(spec,level,seed=0):
    rnd=random.Random(2191+spec*503+level+seed*616);un=rnd.uniform
    a=WIDTH[spec];base=BASE[spec]
    con=spec in (2,6,7)
    shrub=spec==4;pine=spec==3
    g=Block();placements=[]
    def branch(p,q,r1,r2,n=5):
        g.line(p,q,r1,bark,n,r2,False)
    def fan(x,y,z,angle,tilt,sx,sy,col,k,twist=0,fade=.91):
        d=np.array([cos(angle),sin(angle),0])
        side=np.array([-d[1],d[0],0]);up=np.array([0,0,1.])
        h=cos(tilt)*d+sin(tilt)*up
        perp=normal(np.cross(h,side))
        t=side*cos(twist)+perp*sin(twist)
        C=np.array([x,y,z])
        p0=C-t*sx*.5;p1=C+t*sx*.5;p2=p1+h*sy;p3=p0+h*sy
        placements.append((np.array([p0,p1,p2,p3]),col,k,fade))
    c=CLR[spec]
    if level==0:
        for i in range(3):
            k={2:5,6:6}.get(spec,4)
            fan(0,0,-.053,pi*i/3,pi/2,a*2.6,1.121,c,k+(7 if i==1 else 0))
    else:
        v=[(un(-.009,.009),un(-.008,.008),h) for h in (-.081,.186,.451,.653,.883,.982)]
        for j,(p,q) in enumerate(zip(v,v[1:])):
            r=(.0192 if spec!=6 else .028) if not shrub else .016
            branch(p,q,r*(1-j*.193),r*(.84-j*.192),10 if level==3 else 6)
        count=([0,12,24,39][level] if not con else [0,14,31,54][level])
        if shrub:count=[0,9,18,29][level]
        for j in range(count):
            r=(j+un(.18,.98))/count
            u=base+r*(1.-base)
            theta=tau*.382*j+un(-.29,.29)
            aa=a*un(.624,1.132)
            width=aa*((.986-r*.9)**.712 if con else sqrt(1.-((r-.393)*1.567)**2))
            angle=-.066 if con else (un(.18,.48) if not pine else un(-.26,.096))
            root=(.003*cos(theta),.003*sin(theta),u-width*(.226 if pine else .413))
            stem=(cos(theta)*width*.453,sin(theta)*width*.466,u-.035)
            tip=(cos(theta)*width*.773,sin(theta)*width*.773,u+angle*.17)
            if level>=2:
                branch(root,stem,.00733,.00471,5)
                branch(stem,tip,.00475,.00181,5)
            kk={0:0,1:1,2:2,3:3,4:0,5:1,6:3,7:2}[spec]
            col=c*un(.712,1.164)*(.875+.198*r)
            n=[0,2,4,8][level]
            for jj in range(n):
                f=jj/(n-.22)
                da=un(-.19,.19)+(-1 if jj%2 else 1)*(.41+un(.02,.86))*(1-f)
                ang=theta+da
                q0=np.array(root)*(1-f)+np.array(tip)*f
                if level>1:q0[2]+=un(-.04,.019)
                light=un(.78,1.167)
                if con:L=(.048+.541*width)*[1,1.53,1.22,.974][level]
                else:L=(.032+.493*width)*[1,1.841,1.329,1.112][level]
                if shrub:L*=1.394
                el=angle+un(-.12,.957)+.47*r
                if level==1:el=un(.23,1.58)
                tip2=q0+np.array([cos(ang),sin(ang),sin(el)*1.15])*.345*L
                if level>=3:
                    branch(tuple(q0),tuple(tip2),.00242,.00086,4)
                for iy in range(2 if level>1 else 1):
                    fan(*q0,ang,el+iy*.314,L*un(.741,1.26),L*un(.976,1.422),col*light,kk+rnd.choice((0,7)),twist=un(-.35,.35)+iy*1.449,fade=un(.744,1.009))
        for j in range(6):
            ang=tau*j/6
            fan(0,0,.759,ang,1.256 if con else 1.043,.183 if con else .271,.27,c*1.07,kk+rnd.choice((0,7)),twist=j*.69)
    # Static components. Keep materials in exactly the same vertex layout as the buildings.
    V=np.empty((0,13),'f4');I=np.empty((0,3),'i4')
    if g.v:
        a0=np.array(g.v,'f4')[np.asarray(g.f,'i4')]
        P=a0.reshape(-1,3)
        N=normal(np.cross(a0[:,1]-a0[:,0],a0[:,2]-a0[:,0])).repeat(3,axis=0)
        C=np.tile(bark[:3],(len(P),1))
        V=np.column_stack([P,N,C,P[:,0]*2.1,P[:,2]*6.3,np.full(len(P),16),np.full(len(P),.872)]).astype('f4')
        I=np.arange(len(V),dtype='i4').reshape(-1,3)
    q=np.asarray([x[0] for x in placements]).reshape(-1,3);cl=np.array([v[1] for v in placements]).repeat(4,axis=0)
    nn=q.copy();nn[:,2]=(nn[:,2]-base-(1-base)*.454)*.73+.124
    N=normal(nn);uv=np.tile([[0,0],[1,0],[1,1],[0,1]],(len(placements),1))
    idx=np.repeat([30+x[2] for x in placements],4);ao=np.repeat([x[3] for x in placements],4)
    t=np.column_stack([q,N,cl,uv,idx,ao]).astype('f4')
    ff=(np.arange(len(placements),dtype='i4')[:,None]*4+np.array([0,1,2,0,2,3],'i4')).reshape(-1,3)+len(V)
    return np.vstack([V,t]),np.vstack([I,ff])
def scatter():
    rng=np.random.default_rng(2507)
    tr=spline(np.arange(0,45,.035))[:,:3]
    path=cKDTree(tr);items=[]
    for lo,hi,gap in [(0,226,3.96),(226,631,4.782),(631,1250,8.55),(1250,2410,15.544)]:
        u=np.arange(-hi,hi,gap)
        y,x=np.meshgrid(u-60,u)
        x=x.ravel()+rng.random(x.size)*gap*.941;y=y.ravel()+rng.random(y.size)*gap*.946
        idx=np.maximum(abs(x),abs(y+60))>=lo;x=x[idx];y=y[idx]
        a=sample(x,y,'ch')
        land=sample(x,y,'land')
        w=noise(x,y,35.,9)
        r=rng.random(len(x))
        typ=np.select([w>.423,r<.462,r<.632,r<.822,r<.976],[2,0,1,3,2],default=5).astype(int)
        z=ground(x,y)
        valid=np.where(a>=0,(a>2.32)|((a>1)&(r>.58)),(land==10)&(w<.955))
        valid|=(land==10)&(a>=0)&(w<.844)
        valid&=~((abs(x)<35.5)&(y>-168.)&(y<40.))
        valid&=~((abs(x)<83.)&(y>-74)&(y<-4.))
        valid&=~((abs(x)<39.5)&(y<-135)&(y>-252))
        for cx,cy,l,d in [(-53,-89,39,34),(69,-138,34,36),(56,-179,37,42),(74,-49,36,42)]:
            valid&=(abs(x-cx)>l/2)|(abs(y-cy)>d/2)
        # permit ordinary forest-grass boundaries, reserve steep cliff outcrops
        valid&=~((y>222)&(y<258)&(abs(x)<198)&(r<.48))
        u=np.where(a>=0,np.maximum(9.8+3.011*w+(r-.5)*3.21,a+1.89),12.779+3.842*w)
        h=np.clip(u*rng.uniform(.689,1.257,len(z)),2.715,28.21)
        if gap>6:h*=1.223
        if gap>12:h*=1.314
        wide=rng.uniform(.793,1.169,len(z))*(1.267 if gap>6 else 1.)
        v=rng.uniform(.843,1.167,len(z))
        valid&=(path.query(np.c_[x,y,z+h*.515])[0]>h*.69+1.135)
        for arr in np.column_stack([x,y,z-1.241,h,typ,wide,v])[valid]:items.append(tuple(arr))
        if hi<300:
            t=valid&(r>.45)&(y<131)&(y>-215)
            for arr in np.column_stack([x+1.5,y,z-.399,h*.293,np.full(len(x),4),wide,v])[t]:items.append(tuple(arr))
    # Architectural plantings constrained to the reference photographs and plan
    def add(x,y,z,h,k=0,w=1.,v=1.):
        items.append((x,y,z-.128,h,k,w,v))
    for s in S:
        for x,y,z,h,k,w in [(5.367,-151.143,-32.1,20.04,7,.805),(12.49,-149.194,-32.12,8.92,6,.944),(17.04,-147.189,-32.12,12.35,2,1.),
         (21.6,-150.093,-32.12,14.62,3,.96),(27.83,-154,-32.38,9.234,0,.845),
         (9.47,-125,-27.64,10.74,6,1.09),(5.472,-116.695,-24.995,9.756,6,1.011),
         (21.7,-117.14,-24.995,9.48,6,1.),(25.3,-117.89,-24.995,12.08,2,.934),
         (5.56,-108.59,-23.91,8.67,6,.998),(6.806,-99.312,-20.8,11.76,2,.896),
         (5.94,-93.33,-18.975,12.95,6,1.024),(6.51,-87.212,-17.246,14.02,3,.891),
         (8.713,-82.016,-14.942,11.614,0,1.126),(12.167,-75.88,-12.541,15.739,2,1.074),
         (19.33,-81.2,-14.831,18.724,3,.876),(22.02,-87.231,-17.31,14.372,1,.877),
         (11.94,13.953,-.72,9.541,2,.893),(21.05,22.974,5.32,9.52,3,.948),
         (18.41,34.05,5.32,14.508,6,1.013),(27.53,17.,3.8,13.535,0,.971),
         (41.721,-77.816,-17.,14.534,1,1.014),(31.656,-96.41,-21.65,12.33,2,.897)]:
            if s==-1 and y==-108.59:continue
            if s==1 and -93<y<-69 and x<14:x+=4.34
            if -114<y<-76:z=ground(x*s,y)
            if x>=26 and y<20:z=ground(x*s,y)
            add(x*s,y,z,h*rng.uniform(.936,1.075),k,w,rng.uniform(.863,1.09))
        for i in range(7):
            add((i*2.6+6.76)*s,-153.113,-32.172,rng.uniform(1.22,2.395),6,1.969)
        for x in [4.198,6.091,8.045,10.21,12.038]:
            for y,z in [(-36.954,-11.22),(-29.726,-7.487)]:
                add(s*x,y,z+.646,rng.uniform(1.041,1.287),4,1.076)
        for u in (-75.43,-71.617):add(s*6.197,u,-11.88,1.418,4,1.06)
        for j in range(65):
            x=s*rng.uniform(3.467,6.168);y=rng.uniform(-110.78,-77.8)
            if s==-1 and -108<y<-99:continue
            add(x,y,ground(x,y),rng.uniform(.575,1.767),4,rng.uniform(.816,1.4))
        for j in range(51):
            x=s*rng.uniform(9.723,24.08);y=rng.uniform(-95.12,-78.041)
            add(x,y,ground(x,y),rng.uniform(.754,3.817),4,rng.uniform(.694,1.278))
        for j in range(14):
            x=s*rng.uniform(21,28);y=rng.uniform(-230,-176.14)
            add(x,y,ground(x,y),rng.uniform(4.3,11.01),rng.choice((0,3,2,1,6)),rng.uniform(.764,1.224))
        for j in range(9):
            add(s*rng.uniform(28.,32.),-132.+j*6.13,ground(s*30,-132.+j*6.13),rng.uniform(7.4,13.995),6,1.092)
    for s in S:
        for i in range(12):
            ty=-172.8-i*3.36;tx=s*(13.4+sin(i*.6)*1.62)
            add(tx,ty,-32.18,10.62+rng.uniform(-3.,6.43),[1,0,2,0,3][i%5],rng.uniform(.67,1.023))
            add(tx+s*2.944,ty+.315,-32.18,rng.uniform(1.69,4.63),4)
        for j in range(8):
            tx=s*rng.uniform(11.22,19.46);ty=rng.uniform(-135.,-129.4)
            if s<0 and tx>-17.34:continue
            add(tx,ty,-27.669,rng.uniform(2.,5.25),6)
        for tx,ty,h in [(20,-117,8.15),(10.27,-115.974,6.39),(21.49,-121.38,6.02),(12.42,-120.42,1.43),(18.43,-119.9,1.9)]:
            add(s*tx,ty,-25.,h,6,.916)
        for tx,ty in [(34,9.392),(43,5.122),(35.24,14.204),(37.97,27.821),(29.423,36.121),(29.176,-7.115)]:
            add(s*tx,ty,ground(s*tx,ty),rng.uniform(12.,19.567),0,1.071)
        for i in range(65):
            tx=s*rng.uniform(3.641,6.962);ty=rng.uniform(-113.754,-89.111)
            if s==-1 and -108.7<ty<-101.745:continue
            add(tx,ty,ground(tx,ty),rng.uniform(1.29,3.96),4,.92)
        add(s*11.469,-15.876,-.609,6.004 if s<0 else 8.224,0,.764)
    # Hedge ribbons and banks around the outer forecourt.
    for side in S:
        for j in range(91):
            ty=rng.uniform(-212.1,-166.241);tx=(14.081+sin((ty+176)*.166)*1.29+rng.uniform(-1.133,5.441))*side
            add(tx,ty,-32.13,rng.uniform(.967,2.96),4,rng.uniform(.711,1.15))
        for j in range(31):
            tx=rng.uniform(5.,24.)*side;ty=rng.uniform(-147.51,-145.692)
            add(tx,ty,-32.151,rng.uniform(.764,1.933),4)
        for j in range(32):
            tx=rng.uniform(41.11,48)*side;ty=rng.uniform(-209,-160.)
            add(tx,ty,ground(tx,ty)-.32,rng.uniform(3.212,10.1),int(rng.choice((0,2,4))))
        for j in range(19):
            tx=rng.uniform(3.43,9.53)*side;ty=rng.uniform(-243,-216.6)
            if np.hypot(tx,ty+238)<18: continue
            add(tx,ty,ground(tx,ty)-.15,rng.uniform(.809,1.49),4)
    return np.array(items)
def export():
    rng=np.random.default_rng(3675)
    items=scatter()
    x,y,z,h,s,w,v=items.T
    tr=spline(np.arange(0,45,.033))[:,:3]
    dist=cKDTree(tr).query(np.c_[x,y,z+h*.628])[0]
    seed=rng.integers(0,2,len(x));L=np.where(dist<38,3,np.where(dist<105,2,np.where(dist<337,1,0)))
    # no per-frame LOD changes
    print('Instances',len(items),np.bincount(L),flush=True)
    I=np.column_stack([x,y,z,h,rng.uniform(0,tau,len(x)),v,w,rng.uniform(0,tau,len(x))]).astype('f4')
    # Keep the flight clear of branch tips without clearing the forest strip.
    for ind in np.where(dist<h*1.22+4.2)[0]:
        tx,ty,tz,H,an,V,W,J=I[ind]
        typ=int(s[ind])
        if not (-117<ty<-72 or -20<ty<-10):continue
        if -111<ty<-99 and tx<0 and typ==4:
            I[ind,6]=W*.55;I[ind,3]=H*.56
        if 2.7<abs(tx)<9 and -117<ty<-72:
            I[ind,6]*=.749
            if abs(tx)<5.83:I[ind,0]+=np.sign(tx)*.782
        if abs(tx)<13.14 and -20<ty<-10:I[ind,6]*=.6;I[ind,0]+=np.sign(tx)*1.626
    np.save(CACHE/'stands.npy',np.column_stack([I,s,L,seed]).astype('f4'))
    docs=[];tri=0;allV=[];allI=[];base=0;counter=0
    for typ in range(len(CLR)):
        for lev in range(4):
            for ss in [0,1]:
                ok=(s==typ)&(L==lev)&(seed==ss)
                if not ok.any():continue
                verts,f=specimen(typ,lev,ss)
                inst=I[ok]
                file=f'grove_{typ}{lev}{ss}.npz'
                np.savez(CACHE/file,v=verts,f=f,inst=inst)
                docs.append(dict(file=file,species=typ,level=lev,variant=ss,count=len(inst),tri=len(f)))
                tri+=len(f)*len(inst)
                # Retain exact trunk and spray geometry near the flight, including cutout transparent margins.
                tight=I[ok&(dist<h*1.35+4.5)]
                if not len(tight):continue
                for tx,ty,tz,H,an,V,W,phase in tight:
                    R=np.array([[cos(an),sin(an),0],[-sin(an),cos(an),0],[0,0,1]])
                    vp=(verts[:,:3]*[W,W,1])@R*H+[tx,ty,tz]
                    allV.append(vp.astype("f4"));allI.append(f+base);base+=len(vp)
                    counter+=1
    (CACHE/'trees.json').write_text(json.dumps(docs,indent=1),'utf8')
    np.savez(CACHE/'forest_bounds.npz',p=np.vstack(allV),f=np.vstack(allI))
    print('Forest triangles',tri,'close trees',counter,'near triangles',sum(map(len,allI)),flush=True)
if __name__=='__main__':export()
