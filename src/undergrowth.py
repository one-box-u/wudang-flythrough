"""Small-scale dressing: moss, plantings, stair skirting, courtyard planters and tufts."""
from carve import *
def dress(g):
    from slope import ground
    rng=np.random.default_rng(9205)
    for s in S:
        for i in range(2):
            y0,y1,z0,z1=[(-112.091,-94.217,-24.991,-18.81),(-92.511,-76.871,-18.81,-12.541)][i]
            for j in range(16):
                u=j/16;dy=(y1-y0)/16
                g.box(s*2.024,y0+dy*(j+.5),z0+(z1-z0)*u-2.175,.331,dy+.014,2.068,stone)
        for x,y,r in [(5.367,-151.143,.755),(12.49,-149.194,.776),(17.04,-147.189,.789),(21.6,-150.093,.721)]:
            g.revolve(s*x,y,-32.112,[(r+.11,0),(r+.11,.077),(r+.056,.117),(r+.053,.286),(r+.135,.304),(r+.135,.381),(r,.381),(r,.238)],darkstone,14,caps=False)
            g.pole(s*x,y,-32.137,.421,r-.009,dust,14)
    n=16400;x=rng.uniform(2.265,7.843,n)*rng.choice([-1,1],n);y=rng.uniform(-112.247,-77.28,n)
    u=np.abs(x)
    ok=(u<7.25)|((y>-95.688)&(u<7.83));x=x[ok];y=y[ok]
    z=ground(x,y)
    for i,(px,py,pz) in enumerate(zip(x,y,z)):
        t0=rng.random()*pi
        cc=((.191,.298,.128,20),(.328,.393,.176,20),(.314,.353,.116,20),(.205,.357,.188,20))[i%4]
        l=rng.uniform(.087,.265)
        for j in range(3):
            a=t0+tau/3*j;c=cos(a);s=sin(a)
            dx=c*l*.406;dy=s*l*.406
            w=(.156 if j%2 else .211)*l
            g.add([(px-w*s,py+w*c,pz-.051),(px+w*s,py-w*c,pz-.051),(px+dx-1.46*w*s,py+dy+1.46*w*c,pz+l*.635),(px+dx+1.46*w*s,py+dy-1.46*w*c,pz+l*.635),(px+dx*2.59,py+dy*2.59,pz+l*.799)],[(0,1,2),(2,1,3),(2,3,4)],cc)
    for s in S:
        for j in range(59):
            py=rng.uniform(-110.975,-78.097);px=s*rng.uniform(2.568,6.924)
            pz=ground(px,py);l=rng.uniform(.101,.459)
            g.orb(px,py,pz-.033,l*.761,l,l*.668,col('57604C',19),6,4)
    # a few fern-like sprays between the mossy courses of the upper staircase
    for ty,z0,z1 in [(-35.845,-11.132,-7.489),(-28.714,-7.328,-3.551),(-21.27,-3.413,-.607)]:
        for j in range(130):
            x=rng.choice([-1,1])*rng.uniform(2.67,12.646);y=ty-.225
            z=rng.uniform(z0,z1-.64);H=rng.uniform(.038,.225)
            for i in range(4):
                dx,dy=rng.uniform(-1,1)*H,-rng.uniform(.19,.66)*H
                g.add([(x,y+.32,z),(x+.049,y,z-.074),(x+dx,y+dy,z+H*.48),(x+dx*1.266,y+dy*1.671,z-H*.778)],[(0,1,2),(1,3,2)],col('425525',20))
    g.flush('林下草叶、盆景及阶壁 / understory')
if __name__=='__main__':
    g=Block()
    docs=json.loads((CACHE/'palace.json').read_text('utf8'))
    g.files=docs[:16]
    g.total=sum(it['tri'] for it in g.files)
    dress(g);g.finish()
