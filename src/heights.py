"""The stone sanctuary of Nanyan and the bronze Golden Hall on Tianzhu Peak."""
from monuments import *
from scipy.interpolate import CubicSpline
basalt=col('676E67',19);rubble=col('706A5F',21);streaks=col('806F5C',21)
cast=col('977344',22);brass=col('CC9947',22);gilt=col('E9BC58',22);giltbright=col('F7D376',22)
giltroof=col('EAC357',23);verdigris=col('586F63',8)
def incense_ledge(g):
    # The projecting slab faces the summit. Dragon relief follows the stone beam.
    g.enter(0,-3.014,.057,-11.56)
    g.box(0,-.129,.0,.413,.811,.317,basalt)
    g.box(0,-1.457,.041,.319,2.966,.237,basalt)
    g.box(0,-1.524,.231,.349,2.935,.077,granite)
    g.add([(-.152,0,-.515),(.152,0,-.515),(-.152,-2.89,.061),(.152,-2.89,.061),(-.152,0,.245),(.152,0,.245)],[(0,1,2),(2,1,3),(0,2,4),(4,2,5),(5,2,3),(1,5,3),(4,5,1),(4,1,0)],basalt)
    for sg in S:
        p=[]
        for i in range(47):
            y=-.18-i*.0529
            x=sg*(.164+.039*sin(i*.577+.11))
            z=.066+.0164*i*.189+.083*sin(i*.51+1)
            p.append((x,y,z))
            if i%3==0:
                g.orb(x+sg*.058,y,z+.097,.032,.061,.067,darkstone,9)
                g.hoop(.056*sg,y,.302,.045,.01,basalt,9,'xy',1.37)
        g.path(p,.051,basalt,9)
        for i in range(10):
            r=.248-i*.008
            x=sg*.196;z=.14+.051*sin(i*1.25)
            y=-.174-i*.25
            g.line((x,y,z),(x+sg*.025,y-.125,z+.134),.023,granite,6,.062)
            g.orb(x,y-.026,z-.025,.039,.102,.093,basalt,9,6)
        g.orb(sg*.137,-2.775,.354,.144,.218,.228,basalt,15,9)
        g.orb(sg*.155,-2.926,.429,.097,.136,.082,granite,12,7)
        g.orb(sg*.224,-2.956,.443,.032,.04,.044,darkstone,9)
        g.line((sg*.143,-2.735,.493),(sg*.248,-2.57,.651),.052,basalt,9,.014)
        g.orb(sg*.159,-3.011,.32,.083,.097,.06,darkstone,12,8)
    g.orb(0,-2.864,.264,.181,.281,.086,granite,13)
    g.revolve(0,-2.846,.446,[(.084,0),(.138,.041),(.103,.083),(.181,.166),(.227,.306),(.219,.38),(.237,.409),(.24,.457),(.171,.457),(.13,.319)],bronze,20)
    g.hoop(0,-2.846,.866,.239,.021,edger,26)
    g.pole(0,-2.846,.801,.021,.159,darkstone,21)
    for i in range(8):
        g.pole(.071*cos(i*2.47),-2.846+.096*sin(i*2.47),.814,.181+.1*abs(sin(i)),.004,red,5)
    for sg in S:
        g.box(sg*.551,-.072,0,.191,.251,1.553,iron)
        g.orb(sg*.551,-.072,1.551,.098,.119,.156,bronze,9)
        g.orb(sg*.523,-.072,1.012,.071,.117,.112,bronze,9)
    for z in (.421,.901,1.205):g.line((-.527,-.072,z),(.527,-.072,z),.049,bronze,7)
    for i in range(5):
        g.pole((i-2)*.174,-.068,.207,.791,.029,bronze,5)
        if i%2==0:
            p=(.174*(i-2),-.121,.963)
            g.line(p,(p[0]+.168,p[1]-.071,p[2]-.49),.021,red,4,.009)
            g.line(p,(p[0]+.062,p[1]-.008,p[2]-.589),.024,verm,4,.011)
    g.back()
def ledge_hall(g,x,y,w,d,h,cc,roof,text,stonehall=False):
    g.enter(x,y,0.)
    g.box(0,0,.051,w,d,.235,granite)
    g.box(0,.177,.213,w-.2,d-.431,h-.215,cc)
    g.box(0,-d/2-.004,.021,w+.156,.418,.316,darkstone)
    for sg in S:
        g.box(sg*w*.326,-d*.5,.338,w*.286,.261,h-.427,tone(cc,.931))
    g.box(0,-d*.446,.292,w*.316,.072,h*.72,black)
    for j in (-1,0,1):
        dx=j*w/3
        if j==0:
            g.box(0,-d*.52,.26,2.245,.08,h*.708,tone(black,.397))
            g.box(0,-d*.534,.269,2.271,.099,.771,rose)
            for i in range(-7,8):g.box(i*.147,-d*.567,.275,.058,.056,.853,wood)
            for sg in S:
                g.box(sg*1.189,-d*.545,.289,.244,.175,h*.737,stone if stonehall else wood)
                g.box(sg*1.359,-d*.543,.296,.231,.16,h*.728,darkstone)
            pts=[(1.123*cos(i*pi/20),-d*.569,2.014+.637*sin(i*pi/20))for i in range(21)]
            g.path(pts,.106,granite if stonehall else rose,8)
            g.strip(pts,[(x0,y0,h-.569)for x0,y0,z0 in pts],cc)
        else:
            g.box(dx,-d*.515,.81,.676*w/3,.161,h*.496,black)
            g.face(dx,-d*.55,.826,w*.619/3,h*.442,kind(tone(cc,1.271),11),(14,13))
            for sg in S:g.box(dx+sg*w*.112,-d*.546,.776,.122,.116,h*.529,cc)
            g.box(dx,-d*.562,.737,w*.746/3,.21,.11,tone(cc,1.11))
    g.box(0,-d*.5,h-.428,w+.481,.521,.281,cc if stonehall else umber)
    s=len(g.c)
    for i in range(10):
        xx=(i/9-.5)*w
        bracket(g,xx,-d*.5,h-.33,.654,True)
    if stonehall:stylize(g,s,basalt)
    if text:tablet(g,text,0,-d*.5-.491,h-.43,3.618,.682,False,darkstone if stonehall else umber)
    colonnade(g,w-.128,d+.124,h-.2,3,3,.119,basalt if stonehall else wood,True)
    s=len(g.c)
    xieshan(g,w+.95,d+1.219,h+.316,1.979 if stonehall else 1.464,roof,tone(roof,1.14),style=2,rich=2,fling=.528)
    if stonehall:stylize(g,s,basalt,tone(tclay,.871))
    g.back()
def rockwork(g):
    # Naturally irregular, undercut bedding planes. The outer lip protrudes over the roofline.
    A=np.array([[-82,-18.],[-47,-9.8],[-26,-6.51],[-18,-4.785],[-11,-3.914],[-5,-3.28],[-1.,-2.942],[.19,1.131],[4.33,4.466],[7.76,4.338],[9.83,-.36],[11.,-3.61],[13.42,-5.141],[16.13,-3.960],[19,-3.45],[25,-2.044],[31.81,1.664],[42.189,2.871],[47.,4.19],[53,12],[61.,25.3]])
    xs=np.linspace(-56.26,57.96,382);zs=np.linspace(-74.3,58.91,338)
    x,z=np.meshgrid(xs,zs)
    face=np.interp(z,A[:,0],A[:,1])
    wide=rand(x,z,10,14)*2.23+rand(x,z,3.8,2)*.971+rand(x,z,1.3,7)*.239+rand(x,z,.54,1)*.127
    tilt=z+x*.144
    lines=rand(x*.27,tilt,1.78,5)*.461+rand(x*.41,tilt,.852,6)*.431+rand(x*.3,tilt,.382,4)*.139
    y=face+wide+lines-.42
    y=np.maximum(y,4.255-.634*np.maximum(0,z-7.687)*2.311)
    y=np.where(z<-1,face+wide+lines,y)
    y=np.where((z>=-1.01)&(z<8.82),np.maximum(y,4.126+rand(x,z,3,10)*.547),y)
    # the cliff joins exposed banks on either end of the gallery
    y-=smooth(29.2,49.21,abs(x))*smooth(-1.2,3.37,z)*3.914
    y+=smooth(41.,57.,abs(x))*7.75
    x=x+rand(x,z,4.1,15)*.23+rand(x,z,1.49,16)*.105
    z=z+.21*rand(x,z,2.04,12)+.062*rand(x,z,.823,10)
    P=np.dstack([x,y,z]).reshape(-1,3);n=len(xs)
    ii=np.arange(len(P)).reshape(len(zs),n)[:-1,:-1].ravel()
    ff=(ii[:,None]+np.array([0,1,n,n,1,n+1])).reshape(-1,3)
    g.add(P,ff,rubble)
    C=np.array(g.c,'f4')
    colv=(.848+.137*wide+.132*lines+.16*rand(x,z,1.67,3)).ravel()[ff[:,0]]
    C[-len(ff):,:3]*=np.clip(colv,.46,1.32)[:,None]
    g.c=list(C)
    # detached outcrops, laid stone plinths, moss and ferns
    for j in range(138):
        ix=RNG.integers(6,len(xs)-4)
        iz=RNG.integers(206,len(zs)-1)
        px,py,pz=x[iz,ix],y[iz,ix],z[iz,ix]
        if pz>12.61 and RNG.random()>.57:g.tree(px,py-.061,pz-.313,RNG.uniform(.65,3.139),4,RNG.uniform(.571,1.331))
        else:
            r=RNG.uniform(.263,2.57)
            g.orb(px,py+.349,pz,r*1.8,r*.63,r*.478,tone(streaks,RNG.uniform(.686,1.27)),8,4)
    for sg in S:
        for j in range(64):
            x=sg*RNG.uniform(36.88,60.11);y=RNG.uniform(6.56,21.43);z=RNG.uniform(17.11,41.93)
            g.orb(x,y,z,RNG.uniform(3.11,8.71),RNG.uniform(5.42,9.45),RNG.uniform(4.345,9.11),tone(rubble,RNG.uniform(.715,1.16)),8,5)
    g.dump('overhang')
def nanyan():
    g=Precinct('nanyan')
    rockwork(g)
    # Continuous, inhabited ledge. Hanging masonry on stepped bedrock.
    for j in range(-15,15):
        x=2*j+.92
        low=RNG.uniform(-14.91,-7.68)
        g.box(x,.836,low,2.059,7.779,-low-.21,tone(stone,RNG.uniform(.789,.984)))
        g.box(x,.89,-.269,2.138,8.188,.273,pave)
        g.box(x,-3.061,-.38,2.143,.468,.216,granite)
        g.line((x,-3.091,-.426),(x,1.322,low),.347,darkstone,7,.566)
        if j%3==0:g.tree(x,-3.373,-1.827,RNG.uniform(.476,1.742),4,.636)
    for u,v in [(-29.5,-.71),(.71,29.46)]:rail(g,(u,-3.081,.023),(v,-3.081,.023),.955,2,darkstone)
    for x,y,w,d,h,stonehall,title in [(-24.37,1.281,10.15,4.343,3.7,False,''),(-14.164,1.326,9.426,4.67,4.83,False,'皇經堂'),(-3.511,1.511,10.95,4.873,4.,False,'兩儀殿'),(7.669,1.436,10.884,4.967,4.537,True,'天乙真慶宮'),(17.411,1.382,7.679,4.57,3.749,False,''),(24.75,1.679,6.124,4.361,4.79,False,'')]:
        ledge_hall(g,x,y,w,d,h,basalt if stonehall else (rose if x>15 else wood),tclay,title,stonehall)
    incense_ledge(g)
    for s in S:
        for j in range(13):
            x=s*(2.162+j*2.179)
            g.line((x,-3.02,.92),(x+.168,-3.149,.498),.024,verm,4,.053)
    g.dump('stone_shrine')
    # The cliff walk ascends behind the west corner. South-facing high court and entry.
    path=[(-29.55,0,0),(-34.89,1.931,2.261),(-42.96,6.875,6.403),(-50.334,13.934,11.481),(-56.31,20.455,17.375),(-61.579,29.392,21.912)]
    for A,B in zip(path,path[1:]):
        dx=B[0]-A[0];dy=B[1]-A[1];L=hypot(dx,dy)
        g.enter(*A,degrees(atan2(-dx,dy)))
        ascend(g,0,0,0,L,B[2]-A[2],3.5,1)
        g.box(0,L/2,-16.1,3.62,L+.131,15.896,stone)
        g.back()
    for s in S:
        g.enter(s*29.364,.03,0,-s*90)
        gatehouse(g,5.281,1.131,0,3.887,'',1.159,wall,tclay,1)
        g.back()
    slab(g,-77,62,21.56,48.11,67.479,31.913)
    slab(g,-78,58.466,26.444,40.83,36.482,9.134)
    slab(g,-79,84.773,32.65,41.19,22.071,8.721)
    ascend(g,-78,31.182,21.56,40.536,26.455,4.935,1)
    ascend(g,-78,63.057,26.444,73.811,32.659,5.22,1)
    wing(g,-76.54,43.42,26.447,17.213,6.212,180,1,5,wall,tclay,1)
    redhouse(g,-78.911,84.44,32.662,24.67,15.283,'南巖宮',0,2,True,pool)
    for s in S:
        wing(g,-78+s*16.55,57.,26.44,22.67,7.31,s*90,1,5,wall,tclay)
        for j in range(6):g.tree(-78+s*21.45,32.438+j*8.522,21.456,12.841,6,1.117)
    for j in range(6):
        a=j*pi/3;b=(j+1)*pi/3
        rail(g,(-78+cos(a)*1.34,55.317+sin(a)*1.34,26.444),(-78+cos(b)*1.34,55.317+sin(b)*1.34,26.444),.796,1,stone)
    g.pole(-78,55.317,26.444,.18,1.341,stream,6)
    for s in S:
        for i in range(8):
            g.tree(s*RNG.uniform(32.99,49.334),RNG.uniform(6.1,18.256),RNG.uniform(21.135,34.956),RNG.uniform(4.27,8.336),int(RNG.choice([0,2,3])))
    g.dump('courtyard')
def goldroof(g,w,d,z,h,top):
    at=len(g.c)
    xieshan(g,w,d,z,h,ochre,amber,0,top,2,.362 if top else .284)
    for i in range(at,len(g.c)):
        c=g.c[i]
        g.c[i]=giltroof if c[3]==12 else (tone(gilt,.912) if c[0]>.6 else tone(brass,.957))
    # Cast ridge crests with miniature animal figures and rafter end roundels.
    for side in S:
        for sy in S:
            for j in range(9 if top else 8):
                f=j/(8 if top else 7)
                t=1.-(.098+.611*f)/max(.741,d/2.)
                x=side*(w*.5-(1-t)*d*.473)
                y=sy*d*.5*t
                a=(x/(w*.5))**4
                zz=z+h*(1.-t)**1.64+(.362 if top else .284)*(.295*a+.705*a*a*t**5+.105*t**5)+.255
                g.orb(x,y,zz,.067,.049,.048,gilt,7,4)
                g.orb(x+side*.028,y+sy*.026,zz+.058,.041,.037,.044,giltbright,7,4)
                g.line((x+side*.041,y+sy*.031,zz+.052),(x+side*.079,y+sy*.079,zz+.067),.021,brass,5,.011)
def goldenhall(g):
    # The front axis is eight degrees to the south of due east.
    g.enter(0,0,0,79.7)
    foot(g,0,0,.016,5.9,4.62,granite)
    g.box(0,0,.731,5.82,4.56,.213,pale)
    foot(g,0,-3.728,0,4.981,3.046,darkstone)
    g.box(0,-3.72,.688,4.982,3.04,.11,granite)
    ascend(g,0,-6.864,.0,-5.236,.795,2.321,1)
    for s in S:
        g.enter(s*2.497,-3.772,0,90*s)
        ascend(g,0,-.933,.004,0,.796,1.122,0)
        g.back()
    g.box(0,0,.916,5.445,3.971,2.225,tone(cast,.787))
    # Front central recess with a split grille, metal threshold and gilded swing doors.
    for j in range(-1,2):
        x=j*1.826
        g.box(x,-2.036,.952,1.762,.138,2.122,cast)
        if not j:g.box(0,-2.141,1.136,1.65,.086,1.772,black)
        for side in S:
            if j!=0:
                g.box(x+side*.451,-2.129,.994,.825,.117,1.893,brass)
                g.box(x+side*.447,-2.189,1.131,.732,.061,.632,tone(brass,.913))
                g.box(x+side*.451,-2.204,1.867,.734,.029,.963,black)
                for i in range(8):
                    g.box(x+side*.449+(i-3.5)*.092,-2.23,1.886,.018,.031,.921,brass)
                for i in range(8):g.box(x+side*.449,-2.218,1.918+i*.116,.726,.017,.019,brass)
            else:
                g.box(0,-2.275,.971,1.614,.071,.671,brass)
                g.box(side*1.225,-2.308,.98,.817,.11,1.967,cast)
                for i in range(10):g.box(side*1.225+(i-4.5)*.075,-2.369,1.786,.018,.03,1.08,gilt)
                g.box(side*1.225,-2.344,1.032,.765,.132,.717,brass)
                g.box(side*1.225,-2.39,1.829,.778,.039,.077,brass)
        g.box(x,-2.224,.957,1.851,.311,.096,gilt)
        g.box(x,-2.141,2.909,1.822,.198,.186,gilt)
    for s in S:
        for j in range(4):
            x=(j-1.5)*1.84
            g.pole(x,s*2.077,.935,2.331,.085,gilt,16)
            g.pole(x,s*2.077,.932,.174,.111,cast,14)
            g.pole(x,s*2.077,2.916,.176,.114,giltbright,12)
        for i in range(-6,7):
            g.box(s*2.746,i*.298,.93,.208,.053,2.165,brass)
        for j in range(6):
            g.box(s*2.741,0,.965+.379*j,.156,4.06,.062,gilt)
        for i in range(-9,10):g.box(.276*i,s*2.062,3.027,.097,.136,.319,cast)
    for ang in (0,180,90,270):
        g.enter(0,0,0,ang);w=5.7 if not ang%180 else 4.23;b=2.104 if not ang%180 else 2.868
        for i in range(14):
            x=(i/13-.5)*w;at=len(g.c)
            bracket(g,x,-b,3.068,.343,True)
            for u in range(at,len(g.c)):g.c[u]=tone(gilt,.791+.043*(u%5))
        g.box(0,-b,3.229,w+.321,.443,.127,gilt)
        g.back()
    g.box(0,0,3.317,6.098,4.643,.129,cast)
    goldroof(g,7.127,5.726,3.469,2.229,False)
    g.box(0,0,3.679,5.059,3.49,.948,cast)
    for a in (0,90,180,270):
        g.enter(0,0,0,a);w=5.111 if not a%180 else 3.58;b=1.79 if not a%180 else 2.558
        g.box(0,-b,3.776,w+.115,.211,.156,brass)
        for j in range(19):
            x=(j/18-.5)*w
            g.box(x,-b,3.808,.121,.168,.628,brass)
            g.box(x,-b-.159,4.291,.12,.447,.093,gilt)
        g.box(0,-b-.136,4.416,w+.467,.441,.14,giltbright)
        g.back()
    goldroof(g,6.771,5.147,4.573,1.093,True)
    # simulated bronze grille around the outer platform
    for s in S:
        for j in range(16):g.pole(s*(1.718+j*.111),-2.486,.136,2.571,.031,verdigris,8)
        for h in (.193,1.292,2.373):g.line((s*1.714,-2.49,h),(s*3.414,-2.49,h),.052,bronze,9)
        for i in range(27):g.pole(s*3.314,-2.365+.184*i,.021,2.545,.028,verdigris,6)
        for h in (.279,1.318,2.316):g.line((s*3.307,-2.51,h),(s*3.307,2.614,h),.045,cast,7)
        g.line((s*2.312,-4.953,.831),(s*2.275,-2.787,.831),.074,bronze,6)
    g.back()
    g.dump('gilded_bronze')
def summit():
    g=Precinct('jinding')
    goldenhall(g)
    # Outcrop and east-facing dais
    for j,(x,y,w,d,z) in enumerate([(0,0,17.92,14.41,-1.499),(.64,0,14.889,12.231,-.329),(1.247,0,13.788,11.617,.012)]):
        slab(g,x,y,z,w,d,7.241)
    for sx in S:
        rail(g,(-5.626,sx*5.742,.018),(7.643,sx*5.742,.018),.87,2,darkstone)
        rail(g,(8.031,sx*2.019,.018),(8.031,sx*5.743,.018),.881,2,darkstone)
        g.enter(-1.154,sx*8.795,-3.88,-sx*90)
        slab(g,0,0,0.,8.21,4.236,11.)
        wing(g,0,0,0,6.493,3.392,0,1,3,wall,tclay,1)
        g.back()
        burner(g,5.417,sx*3.632,.025,.773,False)
    rail(g,(-5.562,-5.837,.02),(-5.562,5.817,.02),.9,1,granite)
    g.enter(0,0,0,89.17)
    ascend(g,0,-15.837,-7.884,-7.943,0,3.176,2)
    platform(g,0,8.254,-19.01,-15.811,-7.884,12.454)
    for s in S:rail(g,(s*1.812,-18.887,-7.884),(s*3.974,-18.887,-7.884),1.,1)
    g.back()
    for j in range(4):
        x=15.912-j*7.388;y=-3.997-j*6.846;h=-13.423-5.537*j
        slab(g,x,y,h,10.441,6.723,19.867)
        ascend(g,x,y-3.291,h,y+3.58,h+5.536,3.361,1)
        for s in S:rail(g,(x+s*1.954,y-3.188,h),(x+s*5.099,y-3.188,h),.912,1)
    ascend(g,-6.516,-40.521,-46.217,-27.772,-30.053,3.483,1)
    # parapets along the irregular outline of the stone enclosure
    loop=[(-76,-16),(-76,5),(-72,14),(-59,27),(-41,37),(-26,36),(-12,28),(1,32),(16,30),(28,23),(43,11),(48,-5),(39,-16),(28,-20),(12,-34),(-11,-34),(-29,-23),(-61,-22),(-76,-16)]
    for (x,y),(u,v) in zip(loop,loop[1:]):
        dx=u-x;dy=v-y;L=hypot(dx,dy);n=ceil(L/1.365)
        for i in range(n):
            xx=x+dx*(i+.5)/n;yy=y+dy*(i+.5)/n
            a,b,c=world('jinding',[xx,yy,0]);h=slope(a,b)-c+4.142
            theta=atan2(dy,dx)
            g.box(xx,yy,h-16,L/n+.341,2.44,16,stone,theta)
            g.box(xx,yy,h-.286,L/n+.387,2.543,.322,granite,theta)
            for s in S:
                g.box(xx-s*sin(theta),yy+s*cos(theta),h-.084,L/n+.124,.524,.593,darkstone,theta)
                g.box(xx-s*sin(theta),yy+s*cos(theta),h+.471,.725,.552,.439,stone,theta)
    for x,y,a in [(-74,4,88),(47,-2,-77),(-11,-34,0),(1,32,178)]:
        xx,yy,zz=world('jinding',[x,y,0]);z=slope(xx,yy)-zz
        slab(g,x,y,z+2.,8.043,5.832,14)
        g.enter(x,y,z+2.,a)
        gatehouse(g,7.419,5.02,0,4.116,'',1.229,stone,tclay,1)
        g.back()
    g.dump('ramparts')
    # Taihe Palace lower shelf
    for x,y,w,d,z in [(0,-49,53.19,32.613,-46.217),(-50,-48,47.951,27.178,-49.795)]:slab(g,x,y,z,w,d,27.675)
    for x,y,w,d,z,r,txt in [(4,-40,15.986,7.936,-46.216,0,'朝聖殿'),(-16,-41,11.553,6.205,-46.217,0,'皇經堂'),(-49,-44,19.521,7.116,-49.788,0,'轉運殿')]:
        redhouse(g,x,y,z,w,d,txt,r,1,True,green)
    for x,y,w,d,h,a in [(3,-61,16.217,5.31,-46.21,180),(-21.558,-52,14.212,5.811,-46.21,-90),(19.655,-52,13.774,5.721,-46.21,90),(-68.131,-48,13.616,6.711,-49.78,-90),(-42.461,-56,24.088,5.637,-49.78,180)]:
        wing(g,x,y,h,w,d,a,1,5,wall,tclay,1)
    for sg in S:
        burner(g,sg*8.9,-51.16,-46.21,1.1,False)
        rail(g,(sg*1.777,-65.153,-46.22),(sg*26.34,-65.153,-46.22),1.,1)
        for i in range(17):
            x=sg*(RNG.uniform(12.116,33.317));y=RNG.uniform(-18.712,22.378)
            xx,yy,zz=world('jinding',[x,y,0]);z=slope(xx,yy)-zz
            g.tree(x,y,z-.349,RNG.uniform(1.643,5.17),int(RNG.choice([0,2,4,6])),.948)
    # summit geology, texture-bearing ledges
    for i in range(275):
        theta=RNG.uniform(0,tau);rad=RNG.uniform(10.467,49.392)
        x=1.296*rad*cos(theta);y=rad*sin(theta)
        if abs(y+45)<20 and abs(x)<34:continue
        xx,yy,zz=world('jinding',[x,y,0])
        z=slope(xx,yy)-zz
        if y<-10 and -12.<x<22:continue
        s=RNG.uniform(1.16,4.65)
        g.orb(x,y,z-.64*s,s*.838,s*.719,s*1.482,tone(rubble,RNG.uniform(.626,1.13)),7,5)
    g.dump('lower_precinct')
    for i,name in enumerate(('tian1','tian2','tian3')):
        g=Precinct(name)
        slab(g,0,0,0,8.7,6.72,14.4)
        ascend(g,0,-16.02,-7.42,-3.317,.017,3.46,1)
        ascend(g,0,3.23,.011,13.244,6.333,3.153,1)
        gatehouse(g,7.92,4.14,0,5.69,['一天門','二天門','三天門'][i],1.625,wall,tclay,1)
        g.dump('sky_gate')
if __name__=='__main__':
    arch();lower();fuzhen();nanyan();summit();save()
