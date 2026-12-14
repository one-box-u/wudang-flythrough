from halls import *
def palace():
    g=Block()
    mainhall(g)
    # altar and three successive stone terraces; the lower landing is continuous.
    platform(g,0,51.09,-56.648,-35.857,-11.22,7.545)
    platform(g,0,34.77,-35.844,-28.715,-7.487,8.23)
    platform(g,0,34.121,-28.677,-21.307,-3.551,10.145)
    platform(g,0,45.077,-21.272,17.43,-.607,9.947)
    platform(g,0,18.49,-18.764,-9.17,0.,4.87)
    platform(g,0,29.06,-11.149,12.037,0.,3.8)
    for x in [0,-14.495,14.495]:
        w=3.868 if not x else 2.639
        # side stairs against the flanks of the terraces
        if x:
            ascend(g,x,-41.982,-11.22,-35.739,-7.487,w,1)
            ascend(g,x,-34.982,-7.487,-28.661,-3.551,w,1)
            ascend(g,x,-27.746,-3.551,-21.181,-.607,w,1)
        else:
            ascend(g,x,-42.346,-11.22,-35.763,-7.487,w,2)
            ascend(g,x,-35.411,-7.487,-28.635,-3.551,w,2)
            ascend(g,x,-27.872,-3.551,-21.243,-.607,w,2)
            ascend(g,x,-20.358,-.607,-18.751,0,w,1)
            ascend(g,x,-10.943,0,-9.765,.431,5.205,-1)
    for s in S:
        for y,z,w in [(-35.78,-7.487,13.053),(-28.62,-3.551,13.046),(-21.157,-.607,12.988),(-18.704,0,9.18)]:
            rail(g,(s*2.079,y,z),(s*w,y,z),1.064,2)
        for x in [9.18]:
            rail(g,(s*x,-18.7,0),(s*x,-11.063,0),1.054,1)
        lion(g,s*2.594,-42.04,-11.22,s,.977)
        burner(g,s*4.29,-14.74,0,.962,False)
        wing(g,s*20.892,-43.546,-11.22,23.57,7.59,-s*90,2,7,wall,tclay,1)
        wing(g,s*19.424,-13.491,-.607,14.32,6.065,-s*90,1,5,wall,tclay,1)
        # short return walls join the yards to the terrace galleries
        retwall(g,(s*16.734,-32.103),(s*17.037,-21.39),-7.51,2.43,.49,stone,tclay,-.607)
        retwall(g,(s*16.911,-56.344),(s*8.327,-56.344),-11.22,2.639,.48,stone,tclay)
        for x in [4.198,6.091,8.045,10.21,12.038]:
            for y,z in [(-36.954,-11.22),(-29.726,-7.487)]:
                g.revolve(s*x,y,z,[(.385,0),(.473,.492),(.48,.557),(.526,.57),(.484,.665)],stone,9)
    # round fire cistern, fenced off at the east end
    g.pole(9.765,-39.665,-11.23,.277,2.045,granite,32)
    g.pole(9.765,-39.665,-11.052,.117,1.785,stream,32)
    for j,(a,b) in enumerate(RINGS[12]):
        u,v=RINGS[12][(j+1)%12]
        rail(g,(9.765+2.125*a,-39.665+2.125*b,-11.22),(9.765+2.125*u,-39.665+2.125*v,-11.22),.791,1)
    burner(g,0,-16.813,.0,1.141,False)
    burner(g,-.11,-32.272,-7.487,.811,False)
    g.flush('月台与东西配殿 / stone dais and side corridors')
    rear(g);g.flush('父母殿、重楼 / ancestral hall')
    gate(g,False)
    g.flush('朝拜殿 / Hall of Worship')
    platform(g,0,51.32,-76.94,-56.71,-12.541,10.437)
    ascend(g,0,-70.211,-12.541,-67.566,-11.109,6.091,1)
    for s in S:
        lion(g,3.439*s,-70.308,-12.541,s,1.171)
        for yy in (-75.43,-71.617):
            g.revolve(s*6.197,yy,-12.541,[(.392,0),(.552,.449),(.599,.618),(.612,.653)],darkstone,9)
    # garden fall along the grand stair
    ascend(g,0,-92.511,-18.81,-76.871,-12.541,3.925,2)
    platform(g,0,45.11,-94.272,-92.508,-18.81,7.224)
    ascend(g,0,-112.097,-24.991,-94.217,-18.81,4.0,2)
    platform(g,0,53.53,-123.99,-111.965,-24.991,8.493)
    ascend(g,0,-128.842,-27.63,-123.936,-24.991,3.968,1)
    platform(g,0,54.22,-142.506,-123.98,-27.63,10.917)
    for s in S:
        retwall(g,(s*26.9,-138.2),(s*26.9,-123.9),-27.63,2.687)
        retwall(g,(s*26.9,-123.9),(s*26.9,-112.1),-24.99,2.538)
        retwall(g,(s*26.9,-112.1),(s*26.044,-77.041),-24.99,2.828,.64,stone,green,-12.59)
        retwall(g,(s*26.044,-77.041),(s*25.59,-60.55),-12.59,2.739)
        lion(g,s*2.5,-112.569,-24.991,s,.888)
        # thread of festival lanterns in the trees
        for j in range(2):
            x=s*3.46;y=-112.39+j*17.881;z=-24.991+j*6.189
            if j==1:y+=1.903
            L=17.884 if not j else 15.608
            def p(u):return (x,y+L*u,z+5.399+6.215*u-.942*sin(pi*u))
            g.path([p(i/20) for i in range(21)],.014,cord,4)
            for i in range(6):lantern(g,*p((i+.5)/6),.191,.244)
            for pt in [p(0),p(1)]:g.pole(pt[0],pt[1],pt[2]-5.399,5.719,.051,wood,7)
    g.flush('古柏夹道 / processional staircase')
    for s in S:
        stele(g,s);g.flush(('西' if s==-1 else '东')+'御碑亭 / imperial stele pavilion')
    gate(g,True);g.flush('龙虎殿 / Dragon and Tiger Hall')
    bridge(g);g.flush('金水桥与禹迹池方向 / bridge and approach')
    precinct(g)
    from undergrowth import dress
    dress(g);g.finish()
if __name__=='__main__':palace()
