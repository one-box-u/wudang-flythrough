"""Zixiao precinct. Distinct main hall, altars, side galleries, the rear ancestral hall."""
from court import *
def door(g,x,y,z,w,h,N=4,cc=red,deep=False):
    g.box(x,y+.042,z,w,.164,h,tone(umber,.531))
    for j in range(N):
        t=x+w*((j+.5)/N-.5);b=w/N
        g.box(t,y-.049,z,b-.018,.13,h-.045,tone(cc,.894))
        g.box(t,y-.12,z+.11*h,b*.75,.035,h*.269,cc)
        g.face(t,y-.129,z+.448*h,b*.83,.482*h,kind(tone(cc,1.119),11),(b*.83/.164,.482*h/.164))
        for dz in [.041,.401,.438,.934]:
            g.box(t,y-.143,z+dz*h,b-.009,.062,.061,cc)
        for s in S:
            g.box(t+s*b*.443,y-.139,z+.024,b*.079,.058,h-.058,cc)
        if deep:
            for s in S:
                g.box(t+.39*b*s,y-.174,z+.086*h,.025,.038,h*.283,tone(verm,.84))
                g.box(t,y-.161,z+.237*h+s*.124*h,b*.679,.027,.036,tone(verm,.852))
            if j%2==0:
                g.line((t+.34*b,y-.164,z+.395*h),(t+.34*b,y-.235,z+.395*h),.062,bronze,10)
                g.hoop(t+.34*b,y-.244,z+.377*h,.078,.014,bronze,10,'xz')
    for s in S:g.box(x+s*w*.501,y-.095,z,.146,.215,h+.023,cc)
    for dz in (0,h):g.box(x,y-.108,z+dz-.066,w+.166,.241,.132,cc)
def gate(g,lhu):
    if lhu:z=-27.63;y=-138.28;w=14.23;d=8.16;h=4.96;txt='紫霄宮';gw=5.16
    else:z=-11.22;y=-61.91;w=16.12;d=11.67;h=5.535;txt='朝拜殿';gw=7.19
    g.enter(0,y,z)
    g.box(0,0,-.36,w+.51,d+.175,.47,granite)
    for s in S:
        g.box(s*(gw+w)*.25,0,.08,(w-gw)*.5,d,h-.66,paint)
        g.box(s*(gw+w)*.25,0,0,(w-gw)*.5+.019,d+.055,.867,stone)
        g.box(s*(gw+w)*.25,0,.86,(w-gw)*.5+.054,d+.099,.108,granite)
        g.box(w*s/2,0,.04,.331,d+.22,h-.351,rose)
        for t in S:
            g.box(s*gw/2,t*d/2,0,.32,.36,h-.56,wood)
            if not lhu:
                g.line((s*5.278,t*d/2,2.63),(s*5.278,t*(d/2+.116),2.63),.463,black,20)
                g.hoop(s*5.278,t*(d/2+.128),2.63,.467,.041,granite,26,'xz')
                for j in range(-2,3):g.box(s*5.278+j*.133,t*(d/2+.127),2.303,.043,.043,.654,wood)
    g.box(0,0,h-.986,w+.154,d+.23,.983,wood)
    g.box(0,0,h-.035,w+.606,d+.334,.163,umber)
    # Interior screen, central altar and candle lights. No camera tunnel through the shrine.
    g.box(0,d*.137,0,gw-.062,.236,h-.65,umber)
    for i in range(-2,3):
        post(g,i*.82,0,.02,3.9,.109,red,False)
        g.pole(i*.82,-.24,1.211,.494,.089,ochre,8,.066)
        g.orb(i*.82,-.24,1.75,.051,.051,.106,paper,6)
    g.box(0,-.25,.16,gw*.715,1.561,1.095,wood)
    g.box(0,-.25,1.218,gw*.77,1.73,.131,verm)
    for j in (0,180):
        g.enter(0,0,0,j)
        if lhu:
            # Hanging boards frame a clipped arch, leading to side aisles inside.
            for side in S:
                g.box(side*1.976,-d/2,0,1.159,.196,3.874,wood)
                g.box(side*2.412,-d/2-.21,.054,.26,.17,3.745,tone(black,1.2))
                g.box(side*2.412,-d/2-.302,.111,.026,.02,3.58,ochre)
                if j==0:
                    text='五百羽林儀仗分列鐵騎鳴處震威遠' if side>0 else '三千世界名山獨峙爐煙靄時流祚多'
                    calligraphy(g,text,side*2.412,-d/2-.338,1.918,.205,3.32,gold,True)
                for k in range(6):
                    g.box(side*(1.428+k*.174),-d/2-.11,0,.044,.051,3.929,umber)
                g.add([(side*1.443,-d/2-.018,2.516),(side*.233,-d/2-.018,3.316),(side*.233,-d/2-.018,3.922),(side*1.443,-d/2-.018,3.922)],[(0,1,2),(0,2,3)],wood)
            g.box(0,-d/2,3.285,3.418,.098,.704,wood)
            if j==0:
                g.box(0,-d*.5+.143,.049,2.843,.142,3.204,black)
                g.line((0,-d/2+.073,1.614),(0,-d/2+.026,1.614),1.176,pale,48)
                F=col('244A69',4)
                for i in range(30):
                    a=pi/2+pi*i/30;b=pi/2+pi*(i+1)/30
                    g.add([(0,-d/2+.021,1.614),(1.174*cos(a),-d/2+.021,1.614+1.174*sin(a)),(1.174*cos(b),-d/2+.021,1.614+1.174*sin(b))],[(0,1,2)],F)
                for sg,cc,oc in [(1,F,pale),(-1,pale,F)]:
                    hh=1.614+sg*.586
                    g.line((0,-d/2+.022,hh),(0,-d/2+.011,hh),.584,cc,32)
                    g.line((0,-d/2+.009,hh),(0,-d/2-.007,hh),.136,oc,18)
            for i in range(-3,4):
                post(g,i*w/6,-d*.5-.047,.055,h-.72,.136,wood,False) if abs(i)>=2 else None
        else:
            for t in S:door(g,t*2.385,-d/2,0.,2.411,3.85,3,wood,True)
            g.box(0,-d/2,3.788,gw,.24,.59,umber)
        if j==0:
            tablet(g,txt,0,-d*.5-.371,h-1.117,2.447 if lhu else 3.247,.791 if lhu else 1.036)
        for t in [-.366,-.137,.137,.366]:lantern(g,w*t,-d*.5-.92,h-.33,.33 if lhu else .374,.28)
        for i in range(-6,7):bracket(g,i*w/12,-d*.5,h-.755,.832,False)
        g.back()
    xieshan(g,w+1.035,d+2.789,h,2.537 if lhu else 3.472,green,tone(green,1.212),style=1,rich=2,fling=.467)
    for sg in S:
        end=26.91 if lhu else 25.74
        retwall(g,(sg*w/2,0),(sg*end,0),0,4.022 if lhu else 3.614,.691)
        for dx,L in [(w/2+3.789,6.816),(w/2+11.391,7.49)]:
            fret(g,sg*dx,-.376,.648,L,2.934 if lhu else 2.537,.995)
        # angled eight-shaped wing walls
        angle=sg*26
        g.enter(sg*w/2,-d*.413,0,angle)
        g.enter(0,-3.,0,90)
        retwall(g,(-3.567,0),(3.466,0),0,3.239,.553)
        for t in S:
            g.enter(0,0,0,90+90*t)
            fret(g,0,-.312,.596,5.82,2.253,.592);g.back()
        g.back();g.back()
        g.box(sg*(end+w*.5)*.5,-1.48,-6.306,end-w*.5,4.76,6.304,stone)
    g.back()
def mainhall(g):
    g.enter(0,.055,.0)
    w=25.26;d=18.83
    g.box(0,0,-.159,26.41,19.615,.425,granite)
    g.box(0,0,.209,26.55,19.735,.215,pave)
    g.box(0,.215,.391,24.369,17.747,6.59,paint)
    for sg in S:
        g.box(0,sg*9.15,.393,24.456,.597,5.91,red)
        g.box(sg*12.58,0,.419,.55,18.718,6.034,wall)
        g.box(sg*12.616,0,.402,.608,18.831,.53,granite)
    g.box(0,0,6.1,24.849,18.112,.431,umber)
    g.box(0,0,6.913,27.42,20.932,.171,umber)
    # six by six post lines, 5 bays each way
    colonnade(g,w,d,6.606,5,5,.319,red)
    for i in range(1,5):
        for j in range(1,5):g.pole((i/5-.5)*w,(j/5-.5)*d,.41,10.367,.273,red)
    for sg in S:
        g.enter(0,0,0,90+90*sg)
        for j in range(-2,3):
            door(g,w*j/5,-d*.5-.036,.45,w/5-.442,4.772,6,red,True)
        g.box(0,-d/2-.34,4.842,w+.81,.34,.324,wine)
        g.box(0,-d/2-.49,5.161,w+.819,.372,.112,teal)
        if sg==-1:
            for j,txt in enumerate(('協贊中天','雲外清都','始判六天')):
                xx=(j-1)*6.85
                tablet(g,txt,xx,-d*.5-.783,5.531,5.376 if j!=1 else 5.674,1.568 if j!=1 else 1.667)
            for i in [-2,-1,1,2]:
                lantern(g,3.78*i if abs(i)==1 else 5.542*i,-d*.5-1.029,6.821,.438,.56)
        g.back()
    rafter(g,w,d,7.084,5,1.234,True)
    g.flush('紫霄殿 · 五开间与三匾 / lower arcade')
    xieshan(g,30.128,23.517,7.094,8.61,cyan,ochre,style=0,top=False,rich=2,fling=1.311)
    g.flush('紫霄殿 · 下层琉璃檐 / skirt roof')
    # upper storey and exposed drum of the second roof
    g.box(0,0,7.39,21.478,15.548,3.253,wall)
    g.box(0,0,10.872,24.461,17.913,.12,umber)
    for deg in [0,90,180,270]:
        g.enter(0,0,0,deg)
        a,b=(21.601,15.71) if deg%180==0 else (15.71,21.601)
        for step in range(10):
            g.box(a*((step+.5)/10-.5),-b/2+.023,8.393,a/10-.161,.259,.7,wine)
        g.box(0,-b*.5-.085,8.522,a+.31,.2,.512,verm)
        for i in range(11):
            g.box(a*(i/10-.5),-b*.5-.124,8.368,.189,.181,1.649,red)
        if deg==0:
            tablet(g,'紫霄殿',0,-b*.5-1.243,9.942,1.292,3.011,True,blue)
        g.back()
    rafter(g,21.753,15.757,11.01,5,1.327,True)
    xieshan(g,27.041,20.507,11.017,5.105,cyan,ochre,style=2,rich=2,fling=1.315,finial=True)
    g.flush('紫霄殿 · 歇山上檐与琉璃宝顶 / upper crown')
    g.back()
def wing(g,x,y,z,w,d,ang=0,stories=1,bays=5,facade=wall,roof=tclay,detail=0,label=None,openfront=False):
    g.enter(x,y,z,ang)
    ht=3.411;H=ht*stories+.779;b=d*.5
    g.box(0,0,-1.54,w+.498,d+.403,1.716,stone)
    g.box(0,0,.116,w+.522,d+.487,.223,granite)
    g.box(0,.722,.339,w,d-1.317,H-.57,facade)
    for t in S:
        g.box(t*(w/2-.208),0,.31,.416,d+.026,H-.388,facade)
        g.box(t*(w/2-.197),0,.32,.473,d+.126,.448,stone)
    cc=rose if detail else wood
    for r in range(stories):
        h=r*ht+.339
        if r!=0:
            g.box(0,-b+.509,h-.8,w,.324,.947,facade if not detail else red)
            g.box(0,-b+.403,h-.261,w+.289,2.185,.251,cc)
            for j in range(bays*5+1):
                g.box(w*(j/(bays*5)-.5),-b-.019,h,.089,.093,.814,cc)
            for j in [.155,.722]:g.box(0,-b-.064,h+j,w,.129,.13,red)
        for j in range(bays+1):
            xx=w*(j/bays-.5)
            if detail:post(g,xx,-b+.079,h,ht,.128,cc,False)
            else:g.box(xx,-b+.121,h,.227,.214,ht,cc)
        for j in range(bays):
            w1=w/bays
            xx=w*((j+.5)/bays-.5)
            if detail and (not r or j%2==0):
                door(g,xx,-b+1.367,h+.029,w1-.45,ht-.64,4,red if stories>1 else wood)
            else:
                g.box(xx,-b+1.318,h+.464,w1*.759,.2,ht*.612,cc)
                g.face(xx,-b+1.214,h+.697,w1*.683,ht*.491,kind(cc,11),(w1*4.5,9.))
            if r==0 and detail and j%2==1:lantern(g,xx,-b-.342,h+ht-.098,.24,.21)
        g.box(0,-b+.081,h+ht-.368,w,.43,.459,cc)
    if label:tablet(g,label,0,-b-.274,H-.966,3.097,.873)
    if openfront:
        for i in range(-2,3):
            g.box(i*4.23,-b-.144,H-1.647,.183,.302,1.227,umber)
    g.box(0,0,H-.116,w+.025,d+.478,.125,umber)
    if detail==2:rafter(g,w,d,H,5,.735,False)
    xieshan(g,w+.526,d+2.27,H,1.711+d*.108,roof,tone(roof,1.179),style=1,rich=1 if detail else 0,fling=.325 if not detail else .479)
    g.back()
def rear(g):
    # The rear temple is a deeper brown with a projecting upper gallery.
    platform(g,0,47.6,17.25,38.85,5.32,14)
    for s in S:
        ascend(g,15.671*s,9.73,0,17.29,5.32,3.218,1)
        rail(g,(s*1.86,17.32,5.32),(s*13.935,17.32,5.32),1.02,1)
        retwall(g,(s*23.885,17.25),(s*23.885,38.85),5.32,2.43)
    retwall(g,(-24,38.67),(24,38.67),5.32,2.43)
    wing(g,0,28.4,5.32,20.375,12.24,0,2,5,umber,tclay,2,'父母殿',True)
    for s in S:
        g.enter(19.58*s,5.71,0.)
        archpanel(g,6.845,5.367,3.913,1.16,1.639)
        g.box(0,0,3.68,6.18,5.16,3.621,rose)
        for i in range(-3,4):
            g.face(i*.776,-2.604,4.593,.717,1.569,lattice,(4,9))
        xieshan(g,7.716,6.959,3.996,4.415,tclay,tclay,0,False,1,.67)
        xieshan(g,7.519,6.491,6.836,2.392,tclay,tclay,2,True,1,.73)
        g.back()
def precinct(g):
    # Outlying yards are fitted to the heritage boundary plan.
    for x,y,w,d,z in [(-40.51,-38,24.27,35.2,-11.73),(37,-28.99,23.17,23.143,-9.87),(39.57,-59.1,26.433,19.881,-13.45),(-69,-42,34.28,39.1,-13.91),(-52.5,-89,34,28,-22.84),(75.6,-39.83,25,38,-13.37),(67.64,-138.353,27.5,31.61,-24.417),(52,-181,25,32,-31.5)]:
        platform(g,x,w,y-d/2,y+d/2,z,13.3,pave)
    blocks=[
    (-40,-26.4,-11.73,16.13,9.212,0),(-48.78,-42,-11.73,18.97,6.127,-90),(-31.5,-42,-11.73,18.97,6.127,90),(-40,-52.45,-11.73,15.416,5.864,180),
    (37,-21.28,-9.87,21.594,7.58,-12),(29.33,-30.57,-9.87,15.394,5.3,-102),(45.12,-33.871,-9.87,14.673,5.3,78),(36.23,-39.21,-9.87,19.523,4.951,168),
    (46.486,-58.846,-13.45,18.445,7.,90),(35.241,-51.217,-13.45,15.311,5.159,0),(35.234,-66.083,-13.45,15.263,5.,180),
    (-74.53,-25.957,-13.91,15.512,7.761,0),(-65.161,-54.765,-13.91,18.321,6.,12),(-80,-43,-13.91,16,5,90),(-54.4,-89.15,-22.84,16,9,-11),
    (64,-24,-13.37,9.861,12.,-12),(76,-45.776,-13.37,23.9,6,3),(69.27,-137.338,-24.417,14.49,8.83,-18),(52,-172,-31.5,20.1,5,-12),(58,-186,-31.5,17.4,5.529,78)]
    for i,(x,y,z,w,d,rot) in enumerate(blocks):
        wing(g,x,y,z,w,d,rot,1 if i not in (4,11) else 2,3 if w<14.5 else 5,wall if i not in [7,10,12,14] else plaster,tclay)
        if i%5==4:g.flush('两翼道房 / residential courts '+str(i//5+1))
    for s in S:
        retwall(g,(24.268*s,-32),(24.268*s,18),-1.519,3.81,.67,stone,green,4.34)
    g.flush('外院及围墙 / peripheral yards')
