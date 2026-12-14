"""Swept hip-and-gable roofs, barrel courses, chiwen, finials and interlocking brackets."""
from carve import *
def xieshan(g,w,d,z,h,tile,trim,style=2,top=True,rich=1,fling=.88,finial=False):
    a=w*.5;b=d*.5
    hinge=.47 if style==2 else (1 if style==1 else 0)
    A=a-(1-hinge)*b*.947 if style else a
    A=max(a*.38,A)
    start=0. if top else .49
    pitch=.245 if rich>1 else .285 if rich else .31
    rows=16 if rich>=2 else (10 if rich else 5)
    def wide(t):return A+(a-A)*max(0,t-hinge)/(1-hinge) if hinge<1 else a
    def elev(x,y,t):
        edge=(abs(x)/a)**4
        wing=(abs(x)/a)**8*(abs(y)/b)**5
        return z+h*max(0,1-t)**1.64+fling*(edge*.295+wing*.705+.105*(abs(y)/b)**5)
    def p(s,xy,t,u):
        r=wide(t)
        if xy==0:x=u*r;y=s*b*t
        else:x=s*r;y=u*t*b
        return (x,y,elev(x,y,t))
    def up(p,dz):return p[0],p[1],p[2]+dz
    for side in [0,1]:
        if side and style==1:continue
        t0=max(start,hinge) if side else start
        size=b if side else a
        cols=max(8,round(2*size/pitch))
        N=max(12,cols if rich>0 else 14);m=max(4,round(rows*(1-t0)))
        tt=[t0+(1-t0)*j/m for j in range(m+1)]
        if style==2 and t0<hinge and not any(abs(t-hinge)<.001 for t in tt):tt.sort();tt.append(hinge);tt.sort();m+=1
        for s in S:
            vs=[];uv=[];ff=[]
            for j,t in enumerate(tt):
                for i in range(N+1):
                    q=p(s,side,t,2*i/N-1);vs.append(q)
                    uv.append((q[1 if side else 0]/pitch,(t*b+.045*sin(q[0]))/.285))
                    if j*i:
                        ix=len(vs)-1
                        ff.extend([(ix-N-2,ix-N-1,ix),(ix-N-2,ix,ix-1)])
            g.add(vs,ff,kind(tile,12),uv)
            # lacquered soffits, rafter tips, alternating tile noses and pendant drip tiles
            border=vs[-N-1:]
            H=.28 if rich>1 else .215 if rich else .145
            mid=[up(u,-H*.53) for u in border];down=[up(u,-H) for u in border]
            g.strip(border,mid,tone(tile,.78));g.strip(mid,down,red if tile!=tclay else wood)
            inset=[(x*(1-1.65/a),y,dz+.08) if side else (x,y*(1-1.65/b),dz+.08) for x,y,dz in down]
            g.strip(inset,down,umber)
            if rich:
                count=round(size/pitch)
                for j in range(-count+1,count):
                    u=j*pitch/size
                    pt=p(s,side,1,u)
                    ex=s if side else 0;ey=0 if side else s
                    x,y,r=pt
                    if rich>=2:
                        # parallel rows, trimmed by the raised corners
                        lines=[]
                        for t in tt:
                            v=j*pitch/max(.01,b*t if side else wide(t))
                            if abs(v)<=1.:lines.append(up(p(s,side,t,v),.014))
                            elif lines:break
                        if len(lines)>1:g.path(lines,.058,tone(tile,1.08 if j%4 else .96),5)
                    r0=.076 if rich>1 else .058
                    g.line((x-ex*.11,y-ey*.11,r+.008),(x+ex*.075,y+ey*.075,r-.005),r0,tone(green if rich>1 and tile==cyan else tile,1.052),12,caps=True)
                    if rich>=2:
                        g.line((x+ex*.075,y+ey*.075,r-.005),(x+ex*.085,y+ey*.085,r-.005),.051,tone(trim,.807),8)
                        g.line((x+ex*.085,y+ey*.085,r-.005),(x+ex*.092,y+ey*.092,r-.005),.032,tone(tile,.71),8)
                        x1=x+ey*.118+ex*.02;y1=y+ex*.118+ey*.02
                        g.add([(x1-ey*.073,y1-ex*.073,r-.012),(x1+ey*.073,y1+ex*.073,r-.012),(x1,y1,r-.148)],[(0,1,2)],tone(tile,1.28))
                    if j%2==0:
                        g.line((x-ex*1.54,y-ey*1.54,r-H+.045),(x+ex*.018,y+ey*.018,r-H-.005),H*.28,red if rich>1 else wood,6)
                        if rich>1:g.line((x,y,r-H),(x+ex*.056,y+ey*.056,r-H),H*.217,plaster,6)
            if side==0:
                for so in S:
                    path=[p(s,side,t,so) for t in tt]
                    if style==1:
                        g.strip(path,[up(q,-H*2.1) for q in path],plaster if tile==tclay else wine)
                    g.path([up(q,.065) for q in path],.142 if rich else .108,trim,7)
                    g.path([up(q,.219 if rich else .155) for q in path],.082 if rich else .061,tile,6)
                    if rich:
                        # pierced glazed crest along hips
                        tmin=max(t0,hinge if style==2 else 0)
                        L=round((1-tmin)*b/.38)
                        for i in range(L):
                            t=tmin+(i+.45)/L*(1-tmin)
                            x,y,zz=p(s,side,t,so)
                            g.line((x-.133*so,y-.135*s,zz+.23),(x+.015*so,y+.026*s,zz+.342),.045,trim,5)
                            g.line((x+.015*so,y+.026*s,zz+.342),(x+.136*so,y+.12*s,zz+.18),.043,trim,5)
                        if style==2:
                            g.path([up(p(s,0,hinge,so),.015),up(p(s,0,hinge,so),.48)],.162,trim,7)
                        x,y,zz=path[-1]
                        g.line((x-.34*so,y-.39*s,zz-.085),(x+.205*so,y+.23*s,zz+.425),.17,trim,7,.088)
                        g.orb(x+so*.192,y+s*.225,zz+.47,.106,.087,.101,trim,7,4)
                        g.line((x+.19*so,y+.22*s,zz+.47),(x+.325*so,y+.33*s,zz+.48),.088,trim,5,.012)
                        if rich>=2:
                            # green-and-amber wing feathers and graduated little animals
                            for h0 in range(3):
                                g.line((x-.15*so,y-.13*s,zz+.168),(x-(.69+h0*.148)*so,y-(.65+h0*.14)*s,zz+.45-h0*.076),.094,green if h0%2==0 else amber,6,.038)
                            for h0 in range(4):
                                t=1-(.89+h0*.4)/b
                                if t<tmin:continue
                                xx,yy,q=p(s,0,t,so)
                                g.orb(xx,yy,q+.36,.152,.137,.092,trim,6,3)
                                g.line((xx+.056*so,yy+.051*s,q+.37),(xx+.084*so,yy+.081*s,q+.52),.064,green,6,.092)
                                g.line((xx-.096*so,yy-.07*s,q+.37),(xx-.165*so,yy-.21*s,q+.501),.054,trim,4,.012)
                            g.pole(x-so*.2,y-s*.14,zz-.74,.53,.013,iron,4)
                            g.revolve(x-so*.2,y-s*.14,zz-.838,[(.09,0),(.078,.063),(.031,.148)],bronze,7)
                            g.line((x-so*.2,y-s*.14,zz-.89),(x-so*.2,y-s*.14,zz-.768),.018,gold,5)
    if not top:return
    if style in (1,2):
        for s in S:
            g.enter(s*(A-.11),0,0,90*s)
            height=z+h*(1-hinge)**1.64
            g.box(0,.24,z-.5,b*2*hinge,.32,max(.48,height-z+.35),wine if tile!=tclay else wall)
            # gable at the centre line
            ridge=elev(A,0,0)
            for sg in S:
                edge=[(sg*b*hinge*i/10,0,elev(A,b*hinge*i/10,hinge*i/10)-.106) for i in range(11)]
                g.strip(edge,[(x,0,height-.41) for x,y,q in edge],wood if style==2 else (wall if tile==tclay else red))
                if rich:
                    g.path(edge,.114,plaster if not style==2 else red,6)
                    g.path([(x,-.02,q-.161) for x,y,q in edge],.065,oak,5)
            if style==2:
                g.box(0,-.08,height-.14,2*b*hinge,.18,.24,navy)
                if rich:
                    g.face(0,-.199,height-.099,2*b*hinge,.281,panel,(max(2,round(b*hinge*1.362)),1))
                    for j in range(-8,9):
                        u=j*(b*hinge)/9.39
                        h0=h*pow(1-abs(u)/b,1.64)+z-height-.041
                        if h0>.289:g.box(u,-.034,height+.024,.106,.129,h0,rose)
                    for j in range(-10,11):
                        xx=j*b*hinge/10.5
                        g.box(xx,-.122,height-.249,.094,.09,.76,teal)
                    g.box(0,-.144,height-.532,b*hinge*2,.125,.106,edger)
                    g.box(0,-.134,height+.382,b*hinge*1.97,.127,.095,ochre)
                g.box(0,-.083,height,.224,.23,ridge-height-.1,wine)
                for sc in S:g.line((0,-.076,ridge-.23),(sc*b*hinge*.69,-.076,height+.017),.097,oak,6)
            g.back()
    H=.292 if rich else .176
    X=[-A+A*i/12 for i in range(25)]
    path=[(x,0,elev(x,0,0)) for x in X]
    g.path([up(q,H*.34) for q in path],H,trim,8)
    g.strip([up(q,H*.43) for q in path],[up(q,H*1.85) for q in path],trim)
    g.path([up(q,H*1.68) for q in path],H*.57,tone(trim,1.17),7)
    if rich:
        g.path([up(q,H*1.13) for q in path],H*.74,tile,7)
        # fretwork set between the two gilt borders
        N=round(A/.22)
        for j in range(-N+1,N):
            x=j*A/N;q=elev(x,0,0)+H*1.96
            g.hoop(x,0,q+.144,.141,.055,green if rich>1 else tile,9,'xz',1.07)
            if rich>1:
                g.line((x-.12,-.016,q+.15),(x+.09,-.05,q+.314),.058,trim,5)
                g.orb(x+.017,-.061,q+.056,.074,.035,.064,amber,6,3)
        g.path([up(q,H*1.95+.32) for q in path],.059,trim,6)
    for s in S:
        x=s*A;q=elev(x,0,0)
        g.line((x,0,q+.063),(x+s*H*1.62,0,q+H*4.65),H*1.43,trim,8,H*.38)
        g.line((x-s*H*1.13,0,q+H*.9),(x+s*H*.34,0,q+H*2.52),H*1.29,trim,8,H*.82)
        if rich:
            for j in range(4):
                g.line((x+s*.09,-.015,q+.32+j*.22),(x+s*(.691-.091*j),-.015,q+.63+j*.215),.127,green if rich>1 else trim,6,.036)
            g.hoop(x-s*.02,-.19,q+.647,.252,.09,trim,12,'xz')
            g.orb(x-s*.21,-.29,q+.584,.131,.062,.086,green if rich>1 else navy,7,4)
        if finial:
            g.hoop(x+s*.311,-.085,q+1.562,.278,.062,edger,16,'xz')
            g.orb(x+s*.311,-.084,q+1.562,.141,.147,.143,cyan,13,7)
            for j in range(-3,4):
                g.line((x+s*(.051*j+.345),-.072,q+1.321),(x+s*(.106*j+.353),-.091,q+1.803),.033,green,5)
    if finial:
        q=z+h+.72
        g.revolve(0,0,q,[(.409,0),(.408,.15),(.238,.366),(.184,.59),(.233,.8),(.093,1.56),(.018,1.91)],edger,16)
        for i,(r,dz,c) in enumerate([(.34,.383,amber),(.28,.903,cyan),(.22,1.35,ochre),(.118,1.697,brasscol())]):
            g.orb(0,0,q+dz,r,r,r*.98,c,18,9)
        for s in S:g.line((s*1.46,0,q-.175),(0,0,q+1.5),.013,iron,5)
def brasscol():return gold
def bracket(g,x,y,z,k=1.,rich=True):
    # Interlocking bearing blocks, outward arms, two perpendicular runs
    def box(dx,dy,dz,w,d,h,c):g.box(x+dx*k,y+dy*k,z+dz*k,w*k,d*k,h*k,c)
    box(0,0,0,.323,.35,.187,navy)
    box(0,-.035,.18,.83,.252,.131,teal)
    box(0,-.164,.297,.188,.733,.15,blue)
    for s in S:
        box(s*.36,-.06,.3,.187,.284,.113,mint)
        box(s*.36,-.18,.41,.151,.67,.154,blue)
        if rich:
            g.line((x+s*.024*k,y-.02*k,z+.26*k),(x+s*.477*k,y-.53*k,z+.569*k),.076*k,mint,4)
            box(s*.36,-.471,.495,.181,.201,.069,ochre)
    box(0,-.54,.41,.806,.197,.13,mint)
    if rich:
        box(0,-.632,.416,.706,.034,.028,ochre)
        for sg in S:
            box(sg*.326,-.57,.461,.088,.171,.131,teal)
            box(sg*.326,-.657,.496,.046,.033,.057,plaster)
            box(sg*.154,-.656,.43,.073,.032,.084,navy)
    box(0,-.023,.46,1.236,.215,.14,teal)
    box(0,-.55,.526,.23,.22,.19,teal)
    if rich:
        box(0,-.34,.006,.155,.574,.098,red)
        box(0,-.73,.614,.186,.551,.143,blue)
        box(0,-.94,.734,.355,.283,.094,teal)
        box(0,-1.015,.64,.124,.018,.085,amber)
        box(0,-1.023,.655,.086,.029,.052,teal)
        box(0,-.14,.676,1.194,.258,.17,mint)
        box(0,-.32,.828,1.455,.824,.104,red)
def beam(g,x,y,z,w,h,rich=False):
    g.box(x,y,z,w,.405,h,blue)
    g.face(x,y-.207,z+.02,w,h-.04,panel,(max(1,round(w/(4.8*h))),1.))
    for t in (z,z+h):g.box(x,y-.19,t-.04,w,.135,.092,teal if rich else wine)
    # Brass rosettes mark the meeting points of the painted members.
def rafter(g,w,d,z,n,k=1.,rich=True,allfaces=True):
    for rot in ([0,180,90,-90] if allfaces else [0,180]):
        g.enter(0,0,0,rot)
        a,b=(w,d) if rot in [0,180] else (d,w)
        beam(g,0,-b*.5,z-1.33*k,a+.48*k,.48*k,rich)
        g.box(0,-b*.5-.36*k,z-.174*k,a+.57,.863*k,.185*k,wine)
        count=round(a/((1.39 if rich else 2.17)*k))
        for i in range(count+1):
            x=(i/count-.5)*a
            bracket(g,x,-b*.5,z-.88*k,k,rich)
        g.back()
def colonnade(g,w,d,ht,n,m,k,cc=red,rich=True):
    for s in S:
        for i in range(n+1):
            x=(i/n-.5)*w;post(g,x,s*d*.5,0,ht,k,cc,rich)
        for i in range(1,m):
            post(g,w*s*.5,(i/m-.5)*d,0,ht,k,cc,rich)
def post(g,x,y,z,h,r,c=red,rich=True):
    g.pole(x,y,z,h,r,c,16 if rich else 8,r*.947)
    g.box(x,y,z,r*3.18,r*3.18,r*.62,granite)
    g.revolve(x,y,z,[(1.48,.49),(1.48,.74),(1.2,.94),(1.15,1.19),(1.36,1.36),(1.16,1.59),(1,1.63)],pale,12,(r,r,r))
    if rich:
        g.pole(x,y,z+1.63*r,.072,1.056*r,bronze,12)
        g.pole(x,y,z+h-.71,.084,r*1.039,amber,12)
def lantern(g,x,y,z,r=.34,wire=.355):
    g.line((x,y,z),(x,y,z-wire),.013,cord,4)
    z-=wire+r
    g.revolve(x,y,z,[(.48,-.96),(.762,-.79),(.96,-.478),(1.016,0),(.96,.478),(.762,.79),(.48,.96)],lamp,16,(r,r,r))
    for sg in S:
        g.pole(x,y,z+sg*.934*r-.04,.093,r*.537,amber,12)
        g.pole(x,y,z+sg*.926*r-.021,.059,r*.571,red,12)
    g.pole(x,y,z-1.64*r,.619*r,.127*r,amber,8,.067*r)
    g.pole(x,y,z-1.161*r,.174*r,.139*r,red,8)
    for i,(a,b) in enumerate(RINGS[7]):
        g.line((x+a*r*.048,y+b*r*.048,z-1.246*r),(x+a*r*.158,y+b*r*.158,z-1.828*r),.013*r,amber,4)
    for a,b in RINGS[16]:
        g.path([(x+a*r*l,y+b*r*l,z+t*r) for (l,t) in [(.489,-.963),(.773,-.79),(.968,-.478),(1.022,0),(.968,.478),(.773,.79),(.489,.963)]],.011*r,rose,4)
    if r>.22:
        for a,b in RINGS[10]:
            g.path([(x+a*l*r,y+b*l*r,z+t*r) for l,t in [(.58,-.93),(.99,-.47),(1.021,0),(.99,.471),(.58,.93)]],.006,verm,4)
