"""Courtyards, carved stonework, gates, burners and the bridge."""
from tiles import *
def rail(g,p,q,H=1.,detail=1,mat=granite):
    x,y,z=p;dx=q[0]-x;dy=q[1]-y;dz=q[2]-z
    L=hypot(dx,dy);n=max(1,round(L/(2.*H)))
    g.enter(x,y,z,degrees(atan2(dy,dx)))
    for j in range(n+1):
        u=L*j/n;t=dz*j/n
        if detail:
            g.box(u,0,t-.17,.232*H,.232*H,1.134*H,mat)
            g.box(u,0,t,.34*H,.34*H,.21*H,tone(mat,.82))
            g.box(u,0,t+.87*H,.268*H,.268*H,.105*H,mat)
            g.revolve(u,0,t,[(.104,.961),(.115,1.04),(.14,1.104),(.121,1.162),(.074,1.224),(.021,1.293)],mat,8,(H,H,H))
            if detail>1:
                g.box(u,0,t+H*.239,.239*H,.239*H,.053*H,pale)
                g.box(u,0,t+H*.755,.241*H,.241*H,.057*H,pale)
        else:g.box(u,0,t-.078,.21*H,.21*H,1.105*H,mat)
    for h,r in [(.115,.137),(.335,.086),(.814,.093)]:
        g.line((0,0,H*h),(L,0,dz+H*h),r*H,mat,6 if h>.7 else 5)
    if detail:
        for j in range(n):
            for k in [-1,1]:
                u=(j+.5+.222*k)*L/n;t=dz*u/L
                g.box(u,0,t+.389*H,.112*H,.118*H,.366*H,mat)
                g.box(u,0,t+.588*H,.215*H,.13*H,.105*H,mat)
            if detail>1:
                u=(j+.5)*L/n;t=dz*u/L
                g.hoop(u,0,t+.572*H,.151*H,.043*H,mat,8,'xz')
                for s in S:g.line((u+s*.133*H,0,t+.593*H),(u+s*.38*H,0,t+(.603+s*.38*dz/L)*H),.054*H,mat,5)
    g.back()
def ascend(g,x,y,z,y1,z1,w,rails=1):
    n=max(1,round((z1-z)/.172));dy=(y1-y)/n;dz=(z1-z)/n
    for j in range(n):
        g.box(x,y+dy*(j+.5),z-1,w,dy+.009,1+dz*(j+1),tone(stepmat,.89+.041*((j*3)%5)))
        if rails>0:g.box(x,y+j*dy+.045,z+dz*(j+1)-.037,w+.009,.113,.046,tone(pale,.915))
    for s in S:
        xx=x+s*w/2
        g.line((xx,y,z),(xx,y1,z1),.203,granite,6)
        if rails>=0:rail(g,(xx,y,z+.03),(xx,y1,z1+.03),.95 if w<3 else 1.12,rails)
def platform(g,x,w,y0,y1,z,h=9,c=pave,front=True):
    d=y1-y0
    g.box(x,(y0+y1)/2,z-h,w,d,h-.14,stone)
    g.box(x,(y0+y1)/2,z-.177,w+.052,d+.023,.177,c)
    if front:
        g.box(x,y0,z-.34,w+.22,.416,.268,granite)
        g.box(x,y0,z-.56,w+.143,.342,.227,darkstone)
        for j in range(round(w/2)):
            g.box(x+(j+.5-round(w/2)/2)*2,y0-.124,z-.59,.266,.44,.27,granite)
def retwall(g,p,q,z,height=2.6,th=.56,base=stone,top=green,z1=None):
    x,y=p;a,b=q;L=hypot(a-x,b-y)
    g.enter((x+a)/2,(y+b)/2,z,degrees(atan2(b-y,a-x)))
    if z1==None:z1=z
    dz=z1-z
    if abs(dz)>.04:
        for H,c,d,h in [(0,wall,th,height),(height-.08,top,th+.44,.25),(height-.25,granite,th+.14,.16),(-2.6,base,th+.1,3.15)]:
            v=[(i*L/2,j*d/2,H+t+(i+1)*dz/2) for t in [0,h] for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
            g.add(v,BOX,c)
    else:
        g.box(0,0,-.12,L+.014,th,height+.12,wall)
        g.box(0,0,-2.57,L+.042,th+.053,3.029,base)
        g.box(0,0,.435,L+.072,th+.12,.152,granite)
        g.box(0,0,height-.202,L+.055,th+.145,.196,granite)
        g.box(0,0,height-.023,L+.15,th+.25,.145,top)
        for side in S:
            g.quad((-L/2,0,height+.416),(L/2,0,height+.416),(L/2,side*(th+.54)/2,height+.06),(-L/2,side*(th+.54)/2,height+.06),kind(top,12),[(0,0),(L/.217,0),(L/.217,2),(0,2)])
        g.box(0,0,height+.367,L+.12,.245,.135,top)
    g.back()
def fret(g,x,y,z,w,h=2.6,r=.61):
    g.face(x,y,z,w,h,mural,(1,1))
    g.line((x,y-.025,z+.51*h),(x,y-.088,z+.51*h),r*.943,tone(stone,1.06),23)
    g.hoop(x,y-.09,z+.51*h,r,.044,pale,28,'xz')
    for a,b in RINGS[10]:
        g.orb(x+a*r*.593,y-.129,z+.51*h+b*r*.593,.236*r,.067,.236*r,relief,7,4)
    g.hoop(x,y-.148,z+.51*h,.543*r,.043,green,14,'xz')
    g.orb(x,y-.148,z+.51*h,.285*r,.091,.285*r,relief,10,5)
    for a,b in RINGS[13]:
        g.line((x+a*r*.48,y-.139,z+.51*h+b*r*.48),(x+(a*.868-b*.248)*r,y-.135,z+.51*h+(b*.868+a*.248)*r),r*.057,pale,6,r*.032)
def burner(g,x,y,z,k=1.,tower=False):
    g.enter(x,y,z)
    def lat(p,c):g.revolve(0,0,0,p,c,18,(k,k,k))
    lat([(.72,0),(.72,.099),(.619,.197),(.615,.252)],granite)
    for u,v in RINGS[3]:
        g.line((.47*k*u,.47*k*v,.245*k),(.351*k*u,.351*k*v,.68*k),.09*k,bronze,8,.115*k)
        g.orb(.479*k*u,.479*k*v,.284*k,.127*k,.127*k,.062*k,iron,8,4)
    lat([(.223,.374),(.481,.467),(.653,.682),(.71,.927),(.623,1.023),(.658,1.172),(.73,1.203),(.73,1.265)],bronze)
    for r,h in [(.616,.64),(.685,.898),(.641,1.09),(.742,1.232)]:g.hoop(0,0,h*k,r*k,.027*k,edger if h>1 else iron,24)
    for s in S:
        g.path([(s*a*k,0,b*k) for a,b in [(.594,.841),(.855,1.085),(.92,1.513),(.853,1.686),(.743,1.63),(.789,1.489)]],.072*k,bronze,8)
    if tower:
        for u,v in RINGS[6]:
            g.pole(u*.582*k,v*.582*k,k*1.247,1.105*k,.052*k,iron,8)
            g.pole(u*.582*k,v*.582*k,k*2.15,.144*k,.083*k,bronze,8)
        lat([(.536,1.242),(.626,1.343),(.548,1.45),(.529,2.04),(.636,2.164)],iron)
        for i in range(3):
            for u,v in RINGS[14]:
                g.orb(u*.541*k,v*.541*k,(1.526+.18*i)*k,.076*k,.076*k,.054*k,black,5,3)
        for h,r in [(2.16,.84),(2.622,.568)]:
            lat([(r,h),(r,h+.081),(.489*r,h+.252),(.421*r,h+.625)],bronze)
            for u,v in RINGS[6]:
                g.path([(u*r*a*k,v*r*a*k,(h+q)*k) for a,q in [(.35,.348),(.807,.123),(1.095,.113),(1.268,.336)]],.06*k,bronze,6)
                g.orb(u*r*1.237*k,v*r*1.237*k,(h+.344)*k,.097*k,.062*k,.061*k,bronze,7)
        lat([(.217,3.102),(.16,3.29),(.057,3.6)],bronze)
        g.orb(0,0,3.35*k,.154*k,.154*k,.133*k,bronze,9)
        for u,v in RINGS[6]:
            g.line((u*k*.966,v*k*.966,2.334*k),(u*k*.966,v*k*.966,2.084*k),.016*k,bronze,5)
            g.revolve(u*k*.966,v*k*.966,1.962*k,[(.075,0),(.057,.081),(.023,.139)],edger,9,(k,k,k))
    else:
        lat([(.636,1.256),(.621,1.274)],darkstone)
        for i in range(11):
            a,b=RINGS[11][i];g.pole(a*k*.244,b*k*.244,k*1.259,k*(.39+i*.023),.0097,verm,4)
    g.back()
def lion(g,x,y,z,direction=1,k=1.):
    # Small seated carvings with a mantle of curls, fluted plinth and stone ball
    g.enter(x,y,z,direction*11)
    m=darkstone;mm=tone(granite,.84)
    for w,h,d,c in [(1,.14,0,granite),(.861,.46,.13,m),(1.01,.116,.573,granite),(.935,.081,.68,mm)]:
        g.box(0,0,k*d,k*w*.856,k*w,k*h,c)
    def oval(x,y,z,a,b,h,c):g.orb(k*x,k*y,k*z,k*a,k*b,k*h,c,8,5)
    oval(0,.097,1.113,.299,.329,.416,mm)
    oval(0,-.09,1.365,.272,.311,.421,mm)
    for s in S:
        oval(.175*s,.168,1.016,.181,.264,.261,m)
        oval(.214*s,-.209,1.079,.103,.117,.292,mm)
        oval(.214*s,-.296,.837,.131,.151,.096,mm)
    oval(0,-.176,1.634,.29,.281,.248,mm)
    for s in S:
        oval(.143*s,-.394,1.686,.071,.058,.073,m)
        oval(.157*s,-.394,1.724,.112,.046,.038,pale)
        oval(.226*s,-.259,1.836,.084,.065,.082,mm)
        for j in range(5):oval((.271-.019*j)*s,-.175+.061*j,1.54+.05*j,.083,.086,.077,m)
    oval(0,-.443,1.593,.213,.11,.112,mm);oval(0,-.51,1.646,.098,.079,.048,m)
    oval(0,-.427,1.49,.164,.048,.043,black)
    for u,v in RINGS[9]:oval(.24*u,.207*v-.085,1.792,.072,.062,.091,m)
    oval(0,-.328,.906,.141,.15,.15,mm)
    for i in range(-2,3):oval(.053*i,-.468,1.512,.029,.026,.037,granite)
    for t in range(2):
        for a,b in RINGS[12]:
            oval(a*.275,-.131+.242*b,1.543+t*.129,.072,.081,.087,m)
    for side in S:
        oval(side*.21,-.151,1.288,.082,.066,.123,mm)
        g.line((side*.062*k,-.451*k,.87*k),(side*.134*k,-.518*k,.483*k),.028*k,red,4,.047*k)
    g.hoop(0,-.434*k,.394*k,.149*k,.036*k,m,14,"xz")
    g.back()
def archpanel(g,w,d,h,r,spring,c=wall,frame=granite):
    # wall centred at local origin, passage faces -Y
    for s in S:
        g.box(s*(w+2*r)/4,0,0,w/2-r,d,h,c)
        g.box(s*(r+.09),0,0,.2,d+.096,spring,col("C1946A",0))
    N=60
    arc=[((r+.042*abs(sin(10*pi*i/N)))*cos(pi*i/N),spring+(r+.042*abs(sin(10*pi*i/N)))*sin(pi*i/N)) for i in range(N+1)]
    for s in S:
        g.strip([(x,s*d/2,z) for x,z in arc],[(x,s*d/2,h) for x,z in arc],c)
        for j in range(N):
            a,b=pi*j/N,pi*(j+1)/N
            v=[(l*cos(t),s*(d*.5+.046),spring+l*sin(t)) for l,t in [(r,a),(r,b),(r+.21,b),(r+.21,a)]]
            g.add(v,[(0,1,2),(0,2,3)],tone(frame,.915+(j%3)*.051))
    g.strip([(x,d/2,z) for x,z in arc],[(x,-d/2,z) for x,z in arc],col("BB8B5A",0))
    for s in S:
        g.box(s*(w/4+r/2),d*.5-.018,.15,w/2-r,.109,h-.281,col('B88049',0))
        for zz,dd,ht in [(0,.24,.154),(.152,.153,.273),(.426,.188,.079),(.507,.249,.143),(.671,.208,.045),(.724,.306,.096)]:
            g.box(s*(r-.004),0,zz,dd,d+.144,ht,stone if zz<.72 else granite)
    g.box(0,0,h-.074,w,d,.071,rose)
def stele(g,sg):
    x=15.25*sg;z=-23.16
    g.enter(x,-105,z)
    platform(g,0,15.8,-9,9,0,6,pave)
    ascend(g,0,-12.4,-1.84,-9,0,3.92,0)
    for j in range(4):
        g.enter(0,0,0,j*90)
        g.enter(0,-5.57,0)
        archpanel(g,12.25,1.16,6.348,2.05,3.135,tone(wall,.953),tone(stone,1.02))
        for s in S:
            g.box(s*4.2,0,-.031,3.869,1.226,.572,stone)
            g.box(s*4.2,0,.523,3.947,1.361,.136,granite)
        g.box(0,0,5.898,12.37,1.32,.34,wine)
        g.back();g.back()
    rafter(g,12.21,12.21,7.1,3,.914,True)
    xieshan(g,15.03,15.03,7.12,6.39,pool,cyan,style=0,top=False,rich=1,fling=1.11)
    g.box(0,0,8.,9.65,9.65,2.2,navy)
    for sg2 in S:
        for i in range(-3,4):
            for angle in [0,90]:
                g.enter(0,0,0,angle)
                g.box(i*1.57,sg2*4.82,8.072,.164,.219,2.315,red)
                g.back()
    rafter(g,9.54,9.54,10.35,3,.891,True)
    xieshan(g,12.58,12.51,10.35,3.181,cyan,pool,rich=1,fling=1.3)
    # Inner face is ochre lime plaster. Seal the high ceiling with timber coffering.
    for rot in (0,90,180,270):
        g.enter(0,0,0,rot)
        for y,z,w,d,H,c in [(-4.943,5.462,10.211,.149,2.899,col('B57A46',0)),(-4.816,6.701,10.3,.397,.366,wine),(-4.791,7.242,10.257,.457,.42,navy)]:
            g.box(0,y,z,w,d,H,c)
        for sg2 in S:
            g.box(sg2*3.594,-4.948,0,3.044,.162,5.512,col('BF8851',0))
            for dz,size,th,c in [(0,.377,.109,stone),(.35,.127,.157,granite),(.481,.099,.089,darkstone),(.589,.095,.115,stone),(.684,.109,.247,granite)]:
                g.box(sg2*3.615,-4.827,dz,3.023,th,size,c)
        g.box(0,-5.76,6.047,12.332,.844,.51,navy)
        g.back()
    g.box(0,0,7.783,12.53,12.53,.343,navy)
    for i in range(-5,6):
        g.box(i*.922,0,7.553,.11,10.61,.26,teal)
        g.box(0,i*.922,7.549,10.61,.106,.27,teal)
    for i in range(-5,5):
        for j in range(-5,5):
            x=i*.922;y=j*.922
            g.quad((x,y,7.741),(x+.922,y,7.741),(x+.922,y+.922,7.741),(x,y+.922,7.741),panel,[(0,0),(1,0),(1,1),(0,1)])
    # Worn blue-grey stone of the Ming stele and the bixi below it.
    m=col('677477',19);m2=col('536165',19);m3=col('768184',19)
    g.box(0,.18,.017,3.296,5.36,.184,m)
    g.box(0,.18,.194,3.106,5.16,.154,m2)
    g.orb(0,.233,1.006,1.364,1.991,.653,m,36,12)
    g.revolve(0,.24,0,[(1.205,.883),(1.334,.927),(1.436,1.07),(1.364,1.245),(1.21,1.43),(.937,1.587),(.508,1.715),(.135,1.753)],m2,42,(1,1.49,1))
    g.hoop(0,.24,1.067,1.427,.059,m3,46,'xy',1.483)
    # incised scutes follow the elliptic shell
    for j in range(13):
        pts=[]
        for i in range(7):
            t=pi*(j+.1*sin(i*pi/3.))/6.5;r=1.397-i*.116
            h=1.125+.545*sqrt(max(0,1-(r/1.422)**2))
            pts.append((r*cos(t),.24+r*1.49*sin(t),h-.038))
        g.path(pts,.019,m3,5)
    for side in S:
        for yy in [-1.038,1.462]:
            g.orb(side*1.027,yy,.793,.434,.531,.368,m,16,8)
            for n in range(4):
                g.orb(side*(.793+n*.163),yy-.228,.522,.109,.306,.167,m3,10,6)
                g.orb(side*(.793+n*.163),yy-.414,.473,.083,.188,.12,m2,8,5)
            g.orb(side*1.176,yy-.099,.641,.28,.371,.218,m,12,8)
    g.line((0,-1.093,.845),(0,-2.139,1.473),.53,m,22,.364)
    g.orb(0,-2.15,1.531,.382,.467,.374,m,21,13)
    g.orb(0,-2.428,1.619,.332,.341,.214,m,18,10)
    g.orb(0,-2.531,1.738,.248,.186,.152,m3,12,7)
    g.orb(0,-2.483,1.487,.288,.282,.087,m2,14,8)
    for s in S:
        g.orb(s*.267,-2.451,1.719,.123,.104,.078,m2,12,7)
        g.orb(s*.293,-2.495,1.722,.076,.045,.055,m3,12,7)
        g.line((s*.125,-2.599,1.751),(s*.285,-2.32,1.863),.059,m3,8,.075)
        g.orb(s*.123,-2.649,1.812,.035,.046,.03,m2,9,6)
        g.path([(s*.141,-2.746,1.549),(s*.234,-2.67,1.568),(s*.307,-2.531,1.582),(s*.353,-2.341,1.6)],.018,darkstone,6)
        for j in range(4):
            g.line((s*.35,-1.644-.124*j,1.061+j*.077),(s*.362,-1.638-.141*j,1.399+j*.074),.048,m2,8,.019)
    g.box(0,.13,1.298,2.213,.777,6.337,m2)
    g.box(0,.13,1.561,2.475,.996,.322,m)
    g.box(0,.13,1.835,2.31,.899,.089,m3)
    # Surface eroded in the available photographs. Keep the face muted without invented text.
    for s in S:
        g.box(0,.13+s*.386,2.073,1.961,.022,4.827,tone(m,.985))
        g.box(s*1.033,.13,1.839,.082,.807,5.228,m)
    for ti in (1.941,6.951,7.153):
        g.box(0,.13,ti,2.236,.845,.082,m)
    g.box(0,.13,7.018,2.487,.962,.196,m2)
    for sg2 in S:
        g.orb(.61*sg2,.149,7.57,.709,.436,.625,m2)
        g.hoop(sg2*.615,-.17,7.45,.373,.085,m,13,'xz')
    g.box(0,.14,7.113,1.103,1.02,.885,m2)
    if sg<0:calligraphy(g,'聖旨',0,-.376,7.475,.82,.45,m3)
    g.back()
def moongate(g,x,y,z,angle=0):
    g.enter(x,y,z,angle)
    archpanel(g,5.61,1.574,4.066,1.309,1.808)
    g.box(0,0,3.61,5.82,1.69,.467,red)
    tablet(g,'紫霄福地',0,-.923,3.627,1.84,.424)
    xieshan(g,6.418,3.23,4.11,1.21,green,tone(green,1.324),1,rich=1,fling=.48)
    g.back()
def bridge(g):
    # forecourt, three reaches of the curved canal, golden-water bridge
    platform(g,0,78,-213,-165,-32.12,9,pave,False)
    platform(g,0,64,-153.8,-142.4,-32.12,10,pave,False)
    g.box(0,-159.4,-33.903,66.15,11.51,.079,stream)
    for s in S:
        for yy in [-164.84,-153.88]:
            rail(g,(s*2.34,yy,-32.16),(s*29.001,yy,-32.16),.957,1)
        lion(g,2.64*s,-165.59,-32.12,s,1.09)
    def curve(t):return -32.12+.76*(1-t*t)
    for s in S:
        g.enter(0,-159.438,-34.012,90)
        # side wall extrados in bridge profile
        A=[];B=[]
        for n in range(33):
            t=n/16-1
            A.append((5.649*t,s*2.275,curve(t)+34.018))
            B.append((5.649*t,s*2.275,1.569*sqrt(max(0,1-(t/.757)**2))))
        g.strip(A,B,stone)
        for i in range(6):
            p=A[i*5];q=A[i*5+5] if i<5 else A[32]
            rail(g,p,q,.952,1)
        g.back()
    for i in range(24):
        t=i/12-1;e=(i+1)/12-1
        g.quad((-2.32,-159.438+5.656*t,curve(t)),(2.32,-159.438+5.656*t,curve(t)),(2.32,-159.438+5.656*e,curve(e)),(-2.32,-159.438+5.656*e,curve(e)),pave)
    burner(g,.0,-150.27,-32.12,1.225,True)
    ascend(g,0,-149.315,-32.12,-142.458,-27.63,5.08,2)
    # curved path and water at the base of the outer enclosure
    g.pole(0,-238,-35.34,1.905,16.78,stream,8)
    for j,(a,b) in enumerate(RINGS[8]):
        u,v=RINGS[8][(j+1)%8]
        g.enter((a+u)*8.3,-238+(b+v)*8.3,-32.14,degrees(atan2(v-b,u-a)))
        g.box(0,0,-4.612,13.351,1.87,4.866,stone)
        g.box(0,0,.196,13.27,1.94,.214,granite)
        rail(g,(-6.33,0,.355),(6.33,0,.355),.883,0)
        g.back()
    for s in S:
        g.box(22.8*s,-232,-38.,12.067,40,5.812,pave)
    g.box(0,-216.,-38.2,40,7.472,5.94,pave)
    for sg in S:
        g.box(sg*18.901,-189.02,-32.198,11.67,45.17,.151,dust)
        for tx in (12.987,24.835):
            g.box(sg*tx,-189.01,-32.152,.231,45.19,.262,granite)
        for ty in (-166.374,-211.563):g.box(sg*18.911,ty,-32.141,11.97,.222,.254,granite)
        for j in range(4):
            tx=sg*10.33;ty=-174.85-9.41*j
            g.box(tx,ty,-31.65,.734,2.336,.138,granite)
            for s2 in S:g.box(tx,ty+.817*s2,-32.132,.582,.271,.524,stone)
        for yy in (-196.71,-173.26,-184.13):
            tx=sg*11.919
            g.pole(tx,yy,-32.109,2.159,.089,wood,9)
            g.box(tx,yy,-30.002,.462,.49,.554,pale)
            for s2 in S:
                for q in S:g.pole(tx+s2*.205,yy+.201*q,-30.01,.6,.038,wood,5)
            g.box(tx,yy,-29.437,.621,.62,.149,tclay)
            g.pole(tx,yy,-29.287,.224,.178,bronze,7,.026)
        for xx in (4.39,8.43):
            g.box(sg*xx,-191.558,-32.106,.169,43.34,.017,granite)
        rail(g,(sg*30.2,-211.22,-32.11),(sg*30.2,-165.56,-32.11),.968,0)
    moongate(g,-32.6,-148,-32.12,57)
    retwall(g,(-31.2,-145.64),(-27.2,-138.47),-32.12,3.51)
    retwall(g,(-34,-150.33),(-31.33,-165.1),-32.12,3.1)
    for s in S:
        g.box(s*24,-143.095,-32.44,11,.517,5.9,stone)
