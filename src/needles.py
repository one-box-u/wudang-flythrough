"""Procedural botanical opacity and relief masks. No photo cards, icons or external leaf assets."""
from carve import *
import cv2
def spray(seed,kind,size=512):
    rng=random.Random(seed);un=rng.uniform
    q=np.zeros((size,size,4),'u1')
    def px(x,y):return (int(x*size),int(size*(1-y)))
    pine=kind in (2,3)
    slim=kind==1
    def line(x,y,a,b,t,c):cv2.line(q,px(x,y),px(a,b),c,max(1,int(t*size)),cv2.LINE_AA)
    def leaf(x,y,theta,s,col):
        u=cos(theta)*s;v=sin(theta)*s;w=un(.11,.303)*(1.42 if not slim else .71)
        pt=[px(x,y),px(x+u*.32+v*w,y+v*.32-u*w),px(x+u*.65+v*w*.84,y+v*.65-u*w*.84),px(x+u,y+v),px(x+u*.56-v*w*.883,y+v*.56+u*w*.883)]
        cv2.fillConvexPoly(q,np.array(pt,'i4'),col,cv2.LINE_AA)
    def twig(x,y,l,a,w,depth,shade):
        a+=un(-.13,.13);co,si=cos(a),sin(a)
        bx=x+co*l;by=y+si*l
        line(x,y,bx,by,w,(121,89,55,255))
        if depth==0:
            num=23 if pine else 16
            for j in range(num):
                g=un(.026,1.05);s=un(.55,1.16)*l
                tx=x+g*co*l;ty=y+g*si*l
                angle=a+un(.29,1.56)*(-1 if j%2 else 1)
                val=int(min(248,un(.53,1.18)*shade*(.81+.265*g)))
                if pine:
                    s*=.81-.37*g
                    line(tx,ty,tx+s*cos(angle),ty+s*sin(angle),un(.0017,.0054),(val,int(val*.97),int(.8*val),255))
                else:
                    s*=.56 if not slim else .714
                    leaf(tx,ty,angle,s,(val,min(248,int(val*un(.914,1.108))),int(val*.83),255))
            return
        N=5 if depth>1 else 6
        for j in range(N):
            t=(j+un(.46,.86))/N
            k=(-1)**j
            ang=a+un(.423,1.254)*k*(1.-.56*t)
            new=l*un(.412,.695)*(1.06-.36*t)
            twig(x+t*l*co,y+t*l*si,new,ang,w*.54,depth-1,shade*un(.832,1.15))
        twig(bx,by,l*.429,a+un(-.35,.35),w*.461,depth-1,shade*1.042)
    if kind<4:
        for j in range(3):
            twig(.5,.035,un(.359,.438) if j==1 else un(.296,.371),pi*.5+.647*(j-1)+un(-.13,.13),.0085,2,154+27*j)
    else:
        # compound clusters for trees many hundreds of metres away
        conifer=(kind==5 or kind==6)
        f=1. if kind!=6 else .81
        line(.5,.036,.5,.89,.021,(92,79,57,255))
        for i in range(63 if conifer else 74):
            h=un(.12,.948)
            a=un(0,tau)
            extent=(.434*max(.0,(1-h)**.83)+.011) if conifer else (.339*sqrt(max(0,1-((h-.556)/.493)**2)))
            x=.5+extent*sin(a)*un(.189,1.09)*f
            y=h if conifer else h*.888+.052
            line(.5,max(.141,h-.136),x,y,.007,(88,76,48,255))
            v0=un(115,190)*(.645+.583*h)
            for j in range(95):
                t=un(0,tau);r=un(0,.081 if conifer else .105)
                u=x+cos(t)*r;p=y+sin(t)*r*(.624 if conifer else .889)
                v=int(min(255,un(.614,1.197)*v0*(.882+.235*cos(t))))
                cv2.circle(q,px(u,p),rng.randint(2,10),(v,v,int(v*.9),255),-1,cv2.LINE_AA)
    q[:2]=q[-2:]=0;q[:,:2]=q[:,-2:]=0
    a=q[:,:,3].astype('f4')/255.
    for j in range(3):
        v=q[:,:,j].astype('f4')
        q[:,:,j]=np.uint8(np.clip(np.where(a<.049,151.,v/np.maximum(.04,a)),0,255))
    return q[::-1].copy()
def ornament_map(kind,w=1024,h=512):
    q=np.ones((h,w,4),dtype='u1')*255
    navy=(30,58,76,255);azure=(39,84,119,255);jade=(52,120,108,255);pale=(155,193,192,255);golden=(239,182,81,255)
    def draw(points,c,t=4,loop=False):
        cv2.polylines(q,[np.asarray(points,'i4')],loop,c,t,cv2.LINE_AA)
    def ellipse(x,y,a,b,rot,c,l):
        cv2.ellipse(q,(round(x),round(y)),(max(1,round(a)),max(1,round(b))),rot,0,360,c,l,cv2.LINE_AA)
    if kind==0:
        q[:]=azure
        for j in range(0,90,12):
            c=[navy,pale,jade,navy,golden,jade,navy][j//12%7]
            cv2.rectangle(q,(j,j),(w-1-j,h-j-1),c,10)
        for t in [0,1]:
            sx=(-1)**t;tx=w*t
            pts=[(tx+sx*88,90),(tx+sx*319,90),(tx+sx*380,166),(tx+sx*413,256),(tx+sx*380,346),(tx+sx*319,422),(tx+sx*88,422)]
            draw(pts,golden,7)
            for dx,dy,r in [(209,244,91),(309,148,36),(311,354,38)]:
                x=tx+dx*sx
                for j in range(10):
                    a=tau*j/10
                    ellipse(x+.74*r*cos(a),dy+.74*r*sin(a),r*.495,r*.214,36*j,jade,-1)
                    ellipse(x+.74*r*cos(a),dy+.74*r*sin(a),r*.48,r*.214,36*j,pale,5)
                ellipse(x,dy,.41*r,.41*r,0,golden,6)
                ellipse(x,dy,.23*r,.23*r,0,navy,-1)
            for u in range(3):
                p=[(tx+(96+u*27+int(j*1.5))*sx,int(380+17*sin(j*.15))) for j in range(88)]
                draw(p,pale,4)
        ellipse(512,256,118,158,0,navy,-1)
        ellipse(512,256,103,139,0,golden,6)
        for i in range(2):
            for j in range(5):
                pts=[(512+int(79*cos(m*.048+pi*i)*(1-m/191)),256+int(103*sin(m*.048+pi*i)*(1-m/191)))for m in range(165)]
                draw(pts,golden,13)
    elif kind==1:
        # repeating carved diagonal grille
        q[:]=(25,22,20,255)
        for k in (-512,0,512,1024,1536):
            for s in [-1,1]:
                for dx in [-90,90]:
                    draw([(k+dx,0),(k+dx+s*512,512)],(127,123,116,255),38)
                    draw([(k+dx+11,0),(k+dx+s*512+11,512)],(235,225,215,255),22)
        for x in [0,512,1024]:
            for y in [0,512]:ellipse(x,y,60,60,0,(198,190,176,255),18)
    elif kind==2:
        q[:]=(174,58,41,255)
        for j in [0,8,14]:cv2.rectangle(q,(j,j),(w-1-j,h-j-1),pale,3)
        for i,j in [(0,0),(0,1),(1,0),(1,1)]:
            def xy(x,y):return (i*w+(1-i*2)*x,j*h+(1-2*j)*y)
            shape=[xy(x,y) for x,y in [(0,0),(227,0),(183,26),(67,181),(10,206),(0,206)]]
            cv2.fillConvexPoly(q,np.array(shape,'i4'),(176,156,127,255))
            for a in (22,58,96):
                x,y=xy(a,41);ellipse(x,y,19,21,0,navy,6)
            draw([xy(220,12),xy(185,21),xy(63,176),xy(10,191)],golden,5)
    return q[::-1].copy()
if __name__=='__main__':
    out=np.stack([spray(18+i,i%7) for i in range(14)])
    np.save(CACHE/'needles.npy',out)
    np.save(CACHE/'art.npy',np.stack([ornament_map(i) for i in range(3)]))
    from PIL import Image
    Image.fromarray(np.vstack([np.hstack(list(a)) for a in np.split(out,2)])[::-1]).resize((1400,400)).save(QA/'sprays.png')
