"""Layered slaty cliff erosion, historic stairs, tapering scrub and gilded shrine detail."""
from monuments import *
from scipy.spatial import cKDTree
from route import getroute
from heights import cast,brass,gilt,verdigris,rubble,basalt
q,_=getroute()
path=cKDTree(q[:,:3])
def cliff(g,x,y,z,ax,ay,az,theta,mat,seed=0,finest=False):
    rng=np.random.default_rng(seed)
    n,j=(16,15) if finest else (9,7)
    v=[];f=[]
    ss=np.sin;cc=np.cos
    alpha=rng.uniform(.1,.38);beta=rng.uniform(-.5,.4)
    ridges=rng.uniform(.8,1.17,n);cuts=rng.uniform(-.074,.095,j)
    for k in range(j):
        t=k/(j-1)
        h=-.93+1.876*t
        width=(1.-abs(h)**3.326)**.31
        for l in range(n):
            a=2*pi*l/n+sin(k*1.591+seed)*.059
            w=ridges[l]*(width+cuts[k])*rng.uniform(.899,1.092)
            u=ax*(w*copysign(abs(cos(a))**.621,cos(a))+alpha*h)
            v0=ay*(w*copysign(abs(sin(a))**.657,sin(a))+beta*h)
            z0=az*(h+rng.uniform(-.066,.066)+.161*u/ax-.043*v0/ay)
            v.append((x+cos(theta)*u-sin(theta)*v0,y+sin(theta)*u+cos(theta)*v0,z+z0))
            if k>0:
                i=(k-1)*n+l;r=(k-1)*n+(l+1)%n
                f.extend([(i,r,i+n),(r,r+n,i+n)])
    for k in range(1,n-1):
        a=(j-1)*n;f.extend([(0,k+1,k),(a,a+k,a+k+1)])
    g.add(v,f,mat)
def summit_detail():
    g=Precinct('jinding')
    rng=np.random.default_rng(7069)
    xx,yy=np.meshgrid(np.linspace(-74,51,140),np.linspace(-59,41,137));xy=np.column_stack([xx.ravel(),yy.ravel()])
    v=world('jinding',np.column_stack([xy,np.zeros(len(xy))]))
    ground=slope(v[:,0],v[:,1])-1612.
    v[:,2]=ground+1612.
    near=path.query(v)[0]
    idx=rng.permutation(len(xy))
    # irregular layers flanking the terraces, densely packed flora on the slope.
    n=0
    for ii in idx:
        x,y=xy[ii];z=ground[ii]
        if abs(x)<9.843 and abs(y)<11.544:continue
        if abs(y)<5 and -6<x<21:continue
        if abs(y+49)<16.8 and -75<x<28:continue
        if -28.8<y<-4 and -9.6<x<19.45 and z>-25:continue
        if near[ii]<6.34 or z>-.043:continue
        n+=1
        if n>1660:break
        if n<560 or rng.uniform()<.48:
            # arching ridges with elongated, uneven rock spurs
            size=rng.uniform(1.18,3.71) if n<521 else rng.uniform(.341,1.65)
            if near[ii]<11:size=min(size,1.81)
            rock=tone(col('706B60',25),rng.uniform(.677,1.061))
            cliff(g,x,y,z-size*.572,size*.674,size*.581,size*1.293,rng.uniform(.011,.62),rock,ii,near[ii]<32.)
        if rng.uniform()<.78:
            ht=rng.uniform(1.46,4.875)
            if near[ii]<14:ht*=.651
            g.tree(x,y,z-.392,ht,int(rng.choice([4,4,4,0,2,3])),rng.uniform(.821,1.349),rng.uniform(.736,1.051))
    # Stairs climb the exposed south spur on alternating switchbacks
    ledges=[(17.2,-3.1,-8.611),(9.9,-9.8,-10.511),(2.43,-14.36,-13.821),(-3.91,-20.194,-18.246),(-8.55,-25.758,-24.498),(-7.093,-30.122,-31.46)]
    for i in range(len(ledges)-1):
        x,y,z=ledges[i];u,v,h=ledges[i+1];L=hypot(u-x,v-y)
        g.enter(u,v,h,degrees(atan2(u-x,y-v)))
        g.box(0,L*.5,-21.416,4.311,L+.917,21.31,stone)
        ascend(g,0,0,.0,L,z-h,2.612,1);g.back()
    # small shrubs and silver grasses in the gaps among the southern crags
    for i in range(504):
        x=rng.uniform(-14.78,20.36);y=rng.uniform(-33.2,-7.61)
        if min([hypot(x-a,y-b)for a,b,_ in ledges])<2.1:continue
        a,b,c=world('jinding',[x,y,0]);z=slope(a,b)-1612.
        if path.query([a,b,z+1612])[0]<6.5:continue
        if -7<x<9 and y<-25:continue
        size=rng.uniform(.43,2.321)
        cliff(g,x,y,z-size*.184,.814*size,.49*size,size,rng.uniform(-.731,.284),tone(col('746D5E',25),rng.uniform(.65,1.156)),i+11,True)
        g.tree(x,y,z-.193,rng.uniform(.715,2.617),4,rng.uniform(.74,1.278))
    g.dump('strata')
    # cast bronze lintels, gilded panels and intricate quatrefoil relief
    g.enter(0,0,.0,79.7)
    g.box(0,-2.261,2.596,1.722,.092,.343,tone(cast,.924))
    for z in (2.613,2.912):g.box(0,-2.338,z,1.784,.041,.026,gilt)
    for x in (-.805,.802):g.box(x,-2.347,2.589,.041,.051,.344,brass)
    for j in range(6):
        x=-.698+.277*j
        g.hoop(x,-2.34,2.768,.099,.017,gilt,14,'xz')
        g.orb(x,-2.358,2.768,.041,.027,.047,cast,9,4)
        for k in range(5):
            g.orb(x+.067*cos(k*tau/5),-2.36,2.768+.067*sin(k*tau/5),.023,.013,.025,gilt,6,4)
    for s in S:
        x=s*1.21
        for z in (1.093,1.658,1.848):
            g.box(x,-2.424,z,.716,.05,.031,gilt)
        for q1 in S:g.box(x+.345*q1,-2.417,1.074,.036,.042,.609,gilt)
        g.hoop(x,-2.413,1.372,.218,.026,cast,22,'xz')
        for a,b in RINGS[9]:
            g.orb(x+.142*a,-2.421,1.369+.142*b,.076,.025,.054,gilt,9)
        g.orb(x,-2.44,1.371,.057,.036,.06,verdigris,8)
        g.line((x,-2.419,1.735),(x,-2.489,1.735),.041,cast,12)
        g.hoop(x,-2.491,1.693,.061,.011,brass,14,'xz')
        for j in range(4):
            g.box(s*(.23+.39*j),-2.344,1.039,.321,.083,.536,tone(cast,.84))
            g.orb(s*(.23+.39*j),-2.396,1.284,.114,.043,.166,brass,14,8)
        for j in range(5):
            x1=s*(.346+.563*j)
            g.enter(x1,-2.32,4.183,0)
            at=len(g.c);bracket(g,0,0,0,.311,True)
            for t in range(at,len(g.c)):g.c[t]=tone(gilt,.869+.031*(t%7))
            g.back()
    # slight warm depth behind the ceremonial opening
    for z,r in [(1.67,.55),(1.758,.423),(1.844,.238)]:
        g.box(0,-2.204,z,r*2.026,.033,.088,cast)
    g.box(0,-2.201,1.917,.687,.052,.492,tone(black,.477))
    for sg in S:
        g.pole(sg*.626,-2.168,1.682,.651,.048,brass,10)
        g.pole(sg*.611,-2.185,2.315,.157,.071,paper,10,.027)
    g.back()
    g.dump('bronze_relief')
def undercliff():
    g=Precinct('nanyan');rng=np.random.default_rng(73130)
    for i in range(846):
        x=rng.uniform(-49.,48.91)
        z=rng.uniform(-55.,-1.754)
        u=np.interp(z,[-55.,-32.,-10.,-2.],[-13.2,-8.944,-5.374,-3.406])
        a,b=world('nanyan',[x,u,z])[:2]
        if path.query([a,b,z+941])[0]<6.2:continue
        depth=rng.uniform(.425,2.789)
        cliff(g,x,u+1.789,z,depth*1.76,depth,depth*.619,rng.uniform(-.281,.169),tone(col('84745F',21),rng.uniform(.626,1.18)),i,i<90)
        if i%7==0:g.tree(x,u,z,rng.uniform(.543,2.248),4,.953)
    g.dump('layers')
def grounddetails():
    # Fine floor courses, approach side stairs, terrace walls and planting around Taizipo
    g=Precinct('fuzhen')
    for i in range(18):
        x=-30.76+sin(i*.5)*1.611;y=41.38-i*3.37
        if y<-3:x-=3.146
        h=-5.431+(41.38-y)*.166
        g.tree(x-3.959,y,h-.606,RNG.uniform(2.039,4.257),4,.96)
    for y in (26.,14.,3.,-6.):
        for s in S:
            if s==1:
                x=-21.976;h=-1.711
                g.box(x,y,h-9.88,2.857,13.,11.392,stone)
    for j in range(72):
        x=RNG.uniform(-19.52,43.537);y=RNG.uniform(30.821,51.337)
        a,b,c=world('fuzhen',[x,y,0])
        if x<-16 and y>37:continue
        g.tree(x,y,slope(a,b)-c-.37,RNG.uniform(2.113,5.167),4,1.11)
    g.dump('banks')
    g=Precinct('gate')
    # symmetrical walk leading to and away from the freestanding stone torana
    for side in S:
        for i in range(51):
            y=RNG.uniform(-87.433,-21.791) if i<26 else RNG.uniform(25.446,85.832)
            x=side*RNG.uniform(11.43,17.383);z=-.679
            if y>8 and side>0:continue
            g.tree(x,y,z,RNG.uniform(6.738,13.96),int(RNG.choice([0,1,2,3])))
    for u0 in (0,180):
        g.enter(0,0,0,u0)
        g.box(0,-1.109,7.552,3.731,.193,1.116,granite)
        for j in S:
            g.box(0,-1.201,8.084+j*.486,3.511,.083,.095,darkstone)
            g.box(j*1.703,-1.204,7.562,.088,.118,1.136,darkstone)
        calligraphy(g,'治世玄嶽',0,-1.26,8.111,3.25,.931,tone(black,.761))
        g.back()
    g.dump('plaque')
def extra():
    path=BUILD4/'inventory.json'
    doc=json.loads(path.read_text('utf8'))
    main=[e for e in doc if not e['name'].endswith(('_strata','_bronze_relief','_layers','_banks','_plaque'))]
    allplants=np.load(BUILD4/'extra.npy')[:455]
    plants.extend(allplants.tolist())
    index4.extend(main)
    summit_detail();undercliff();grounddetails();save()
if __name__=='__main__':extra()
