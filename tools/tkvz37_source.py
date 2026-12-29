"""The shape of the Czechoslovak heavy machine gun TK vz. 37 (ZB-53) on its mount in a bunker's opening, for Sculta (https://github.com/wrong-nebula/sculta).

    python tools/tkvz37_source.py LEVEL DIR [GROUP ...]

writes DIR/TKvz37_LEVEL.sculta and has Sculta (SCULTA_EXE, or `sculta` from the PATH) make DIR/TKvz37_LEVEL.glb of it, which tools/build_tkvz37.py reads.

LEVEL   0 to 3, the full gun to the plain shapes of `far`. The same description with fewer sides, fewer bevels and without the small parts
GROUP   only these: gun; belt_in, belt_up (the rounds: level into the gun, and up from the box) and belt_out (the emptied belt); cradle (tilts with the gun) and sheet, the paper on it;
        scope (the telescope and its arms, tilts too); turn (turns with the gun); fixed (on the wall and on the floor)

Millimetres, x to the muzzle, y to the left, z up. The gun is level, its bore at y = z = 0, and x = 0 is the ball in the bunker's opening, about which it turns and tilts.
The gun is that of a drawing in a Czechoslovak manual (1096 mm long), so the script gives places on it in the drawing's pixels: X() and Z() turn them into millimetres.
It has the smooth, heavy barrel of the guns made for fortifications. The mount is after photographs of 1938: cradle, toothed arc, rail, handwheel, belt box, hose for
the cases, and above it the sketch of the terrain that moves with the gun behind a fixed pointer, to find a target in the dark.
`scope`, `turn` and `fixed` stand aside, by ASIDE to the left, so that they do not shade what moves against them, nor the gun, which is also built without the telescope.
"""
import math,os,subprocess,sys
L=int(sys.argv[1]); OUT=os.path.join(sys.argv[2],'TKvz37_%d'%L); WANT=sys.argv[3:]
out=[]; w=out.append
def S(n):                       # segments of a round of n at this level
    return max([n,round(n*.6),round(n*.36),round(n*.25)][L],[7,6,5,4][L])
w('''units("mm")
smooth(35)
def cy(r,y0,y1,x,z,n) = cyl(r,abs(y1-y0),segs=n,axis="y",at=(x,(y0+y1)/2,z))
def cx(r,x0,x1,y,z,n) = cyl(r,abs(x1-x0),segs=n,axis="x",at=((x0+x1)/2,y,z))
def cz(r,z0,z1,x,y,n) = cyl(r,abs(z1-z0),segs=n,at=(x,y,(z0+z1)/2))
def bx(x0,x1,y0,y1,z0,z1) = box(x1-x0,y1-y0,z1-z0,at=((x0+x1)/2,(y0+y1)/2,(z0+z1)/2))
def side(p,y0,y1) = extrude2d(p,-y1,-y0) | rot(90,0,0)
def yz(p,x0,x1) = extrude2d(p,x0,x1) | rot(90,0,90)
def rod(p,q,r,n) = sweep(circle2d(r,segs=n),[p,q])
def rx(p,n) = revolve(p,segs=n) | rot(0,90,0)
def ry(p,n) = revolve(p,segs=n) | rot(-90,0,0)
''')
def cx(r,a,b,y,z,n=16): return 'cx(%g,%g,%g,%g,%g,%d)'%(r,a,b,y,z,S(n))
def cy(r,a,b,x,z,n=16): return 'cy(%g,%g,%g,%g,%g,%d)'%(r,a,b,x,z,S(n))
def cz(r,a,b,x,y,n=16): return 'cz(%g,%g,%g,%g,%g,%d)'%(r,a,b,x,y,S(n))
def bx(*v): return 'bx(%g,%g,%g,%g,%g,%g)'%v
def pts(p): return '['+','.join('('+','.join('%.2f'%c for c in q)+')' for q in p)+']'
def side(p,a,b): return 'side(%s,%g,%g)'%(pts(p),a,b)
def yz(p,a,b): return 'yz(%s,%g,%g)'%(pts(p),a,b)
def loop(p): return list(p)+[p[0]] if p[0][0]>0 and p[-1][0]>0 else p     # (revolve would close it to the axis)
def rx(p,n): return 'rx(%s,%d)'%(pts(loop(p)),S(n))
def ry(p,n): return 'ry(%s,%d)'%(pts(loop(p)),S(n))
def rod(p,q,r,n=12): return 'rod((%.2f,%.2f,%.2f),(%.2f,%.2f,%.2f),%g,%d)'%(*p,*q,r,S(n))
def tube(p,r,n=10): return 'sweep(circle2d(%g,segs=%d),%s)'%(r,S(n),pts(p))
def bev(e,wd,edges='sharp',at=0,segs=1):          # bevelled only down to level `at`
    return e if L>at else '%s | bevel(%s,%g%s)'%(e,edges,wd,'' if segs==1 else ',segs=%d'%segs)
def mv(e,x,y,z): return '(%s | move(%.2f,%.2f,%.2f))'%(e,x,y,z)
def ro(e,x,y,z): return '(%s | rot(%.4f,%.4f,%.4f))'%(e,x,y,z)
k=[0]
class Small(str): pass
def small(t): return (t[0],Small(t[1]))
def part(name,group,mat,items,cuts=(),place=''):
    """items: expressions or (last level that has it, expression); joined; then cuts."""
    if WANT and group not in WANT: return
    if group in ASIDE: place+=' | move(0,%g,0)'%ASIDE[group]
    e=[x if isinstance(x,str) else x[1] for x in items if isinstance(x,str) or L<=x[0]]
    c=[x if isinstance(x,str) else x[1] for x in cuts if isinstance(x,str) or L<=x[0]]
    tiny=[x for x in e if isinstance(x,Small)]; e=[x for x in e if not isinstance(x,Small)]
    if tiny and e: part(name+'_bolts',group,mat,[str(x) for x in tiny],(),place)
    elif tiny: e=[str(x) for x in tiny]
    if not e: return
    N=[]
    for x in e: k[0]+=1; w('_p%d = %s'%(k[0],x)); N.append('_p%d'%k[0])
    s=N[0]
    if len(N)>1: s+=' | add([%s])'%', '.join(N[1:])
    if c:
        M=[]
        for x in c: k[0]+=1; w('_p%d = %s'%(k[0],x)); M.append('_p%d'%k[0])
        s+=' | cut([%s])'%', '.join(M)
    m=MATS[mat]
    w('%s = %s%s | mat("%s",color=(%g,%g,%g),metallic=%g,roughness=%g) | smooth(35) | group("%s")'%(name,s,place,m[0],*m[1],m[2],m[3],group))
def ccw(p): return p if sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p)))>0 else p[::-1]
MATS={'gun':('GunBlack',(.05,.05,.055),.8,.45),'barrel':('BarrelBlack',(.08,.08,.08),.8,.4),'grip':('GripWood',(.24,.12,.06),0,.6),'mount':('GreyPaint',(.52,.56,.57),.1,.5),
 'steel':('WornSteel',(.22,.20,.18),1,.45),'bright':('BrightSteel',(.5,.48,.45),1,.35),'scope':('ScopePaint',(.20,.19,.10),.2,.5),'glass':('Glass',(.03,.05,.08),.2,.1),'rubber':('Rubber',(.03,.03,.03),0,.8),
 'box':('BoxPaint',(.22,.19,.10),.2,.6),'hose':('Hose',(.09,.08,.07),.6,.5),'paper':('Sketch',(.75,.73,.66),0,.9),'link':('BeltSteel',(.32,.31,.29),.9,.45),'brass':('Brass',(.45,.31,.12),1,.35),'copper':('Bullet',(.42,.24,.14),1,.35)}
ASIDE={'scope':3000,'turn':-3000,'fixed':6000}
K=.6113                                                  # millimetres a pixel of the drawing: the muzzle at 83, the rear end at 1876; the bore's height at 527
P0=356                                                   # the ball: with it the grips are where the game's gunner has his hands
def X(p): return (P0-p)*K
def Z(q): return (527-q)*K
def sm(p,a,b): return side(ccw(p),a,b)                                                       # a shape seen from the side in millimetres, from y a to b
def sp(p,a,b): return sm([(X(x),Z(z)) for x,z in p],a,b)                                     # the same in pixels
def bp(p,q,a,b,t,u): return bx(X(q),X(p),a,b,Z(u),Z(t))                                      # a block: pixels ahead and behind, y, pixels above and below
def lx(p,n,z=0,y=0): return mv(rx([(r,X(x)) for x,r in p],n),0,y,z)                          # turned: (pixel, radius) from the rear on
def lm(p,n,z=0,y=0): return mv(rx([(r,x) for x,r in p],n),0,y,z)                             # the same in millimetres
def plan(p,a,b): return 'extrude2d(%s,%g,%g)'%(pts(ccw(p)),a,b)
def back(r,a): return (-r*math.cos(math.radians(a)),r*math.sin(math.radians(a)))             # behind the ball, a degrees to the left
def sector(r0,r1,a,b,n): return [back(r1,a+(b-a)*i/n) for i in range(n+1)]+[back(r0,b+(a-b)*i/n) for i in range(n+1)]
def along(e,p,q):                                                                           # what lies along x from the origin, laid from p towards q
    d=[b-a for a,b in zip(p,q)]; m=math.sqrt(sum(c*c for c in d)); u=[c/m for c in d]
    return '(%s | rot(0,%.3f,0) | rot(0,0,%.3f) | move(%.2f,%.2f,%.2f))'%(e,-math.degrees(math.asin(u[2])),math.degrees(math.atan2(u[1],u[0])),*p)
def both(f): return [f(1),f(-1)]                                                            # f(side) for the left and the right
def yy(s,a,b): return (a,b) if s>0 else (-b,-a)
def arcp(r,a,b,n,y=0,z=0): return [(y+r*math.cos(math.radians(a+(b-a)*i/n)),z+r*math.sin(math.radians(a+(b-a)*i/n))) for i in range(n+1)]
def band(p,wd):                                                                             # a strap about a line
    l,r=[],[]
    for i,(x,y) in enumerate(p):
        a,b=p[max(i-1,0)],p[min(i+1,len(p)-1)]; d=math.hypot(b[0]-a[0],b[1]-a[1]); n=(-(b[1]-a[1])/d*wd/2,(b[0]-a[0])/d*wd/2)
        l.append((x+n[0],y+n[1])); r.append((x-n[0],y-n[1]))
    return ccw(l+r[::-1])
def gearp(n,r0,r1):                                                                         # a knurled round: n ribs between two radii
    p=[]
    for i in range(n):
        for f,r in((.0,r0),(.22,r1),(.55,r1),(.77,r0)): a=2*math.pi*(i+f)/n; p.append((r*math.cos(a),r*math.sin(a)))
    return p
def ball(r,x,y,z,n=10): return 'sphere(%g,segs=%d,rings=%d,at=(%.2f,%.2f,%.2f))'%(r,S(n),max(3,S(n)//2),x,y,z)
def hexa(x,y,z,ax,s=1,r=8,h=5):                                                             # a bolt's head on a face, along ax to the side s
    return 'cyl(%g,%g,segs=6,axis="%s",at=(%g,%g,%g))'%(r,h+1,ax,*{'x':(x+s*(h/2-.5),y,z),'y':(x,y+s*(h/2-.5),z),'z':(x,y,z+s*(h/2-.5))}[ax])

PITCH=19.0                                               # of the rounds in the belt
SIGHT=70.0                                               # the line of the iron sights over the bore
SCOPE=(62,64)                                            # the telescope: y, z
BOARD,HEIGHT=(500,17),(192,334)                          # the sketch: from the ball and degrees to each side; its edges' heights
GROUND=-1385

# ============================== the gun
def slots():
    r=[(807,503),(881,503),(961,503),(1025,503),(1098,503),(585,551),(647,551),(712,551),(775,551),(843,544),(912,544),(982,544),(1052,544),(685,582),(750,582),(812,582),(873,582),(953,582),(1023,582),(1098,582)]
    for p,q in r:
        x,z=X(p),Z(q)
        yield [(x-14.8,z+1.6),(x-12,z+3.8),(x+12,z+3.8),(x+14.8,z+1.6),(x+14.8,z-1.6),(x+12,z-3.8),(x-12,z-3.8),(x-14.8,z-1.6)] if L==0 else [(x-14,z-3.4),(x-14,z+3.4),(x+14,z+3.4),(x+14,z-3.4)]
def gun():
    part('barrel','gun','barrel',[lx([(1150,0),(1150,24),(575,24),(560,18.2),(310,16.6),(264,16.6),(264,0)],24)])
    part('flash_hider','gun','gun',[lx([(238,0),(238,14.4),(212,12.6),(186,13.2),(84,20),(83,19.4),(83,18),(150,12.6),(190,8),(190,0)] if L<2 else [(238,0),(238,14),(200,13),(83,20),(83,0)],18),
        (0,'yz(%s,%.2f,%.2f)'%(pts(gearp(16,14.4,16)),X(266),X(238))),(3,cx(15.4,X(266),X(238),0,0,18)) if L else (0,cx(14.6,X(266),X(238),0,0,18))],[(0,cz(1.8,-30,30,X(p),0,6)) for p in(182,204)]+[(0,cy(1.8,-30,30,X(p),0,6)) for p in(182,204)])
    # the front sight: a post on a collar, a blade between two ears
    part('front_sight','gun','gun',[(2,cx(19.4,X(306),X(271),0,0,20)),sm([(X(306),12),(X(303),30),(X(303),58),(X(277),58),(X(277),30),(X(273),12)],-7,7),(2,bx(X(304),X(276),-14.5,14.5,53,57))]
        +[(2,yz(ccw([(s*10.5,54),(s*14.5,54),(s*14.6,66),(s*17,75.5),(s*14.6,76),(s*11.6,67)]),X(303),X(277))) for s in(1,-1)])
    if L<3: part('front_blade','gun','gun',[yz(ccw([(-3.4,56),(3.4,56),(2.2,63),(.8,SIGHT),(-.8,SIGHT),(-2.2,63)]),X(296),X(284))])
    # the open trough about the barrel, with its slots
    nose=[(1146,481),(660,483),(612,488),(575,498),(550,512),(540,527),(540,545),(549,565),(575,583),(640,601),(662,605.5),(1146,605.5)] if L<2 else [(1146,481),(612,486),(540,520),(540,550),(640,605),(1146,605)]
    cut=[(1,sm(p,-60,60)) for p in slots()]
    part('trough','gun','gun',[sp(nose,33,38.5),sp(nose,-38.5,-33),bp(652,1146,-37,37,597,605.5)]+[(1,bp(640,1146,*yy(s,29,34),481,486)) for s in(1,-1)],cut)
    part('trough_pins','gun','steel',[small((0,cy(4.4 if p==620 else 3,*yy(s,37,39.4),X(p),Z(525),8))) for p in(572,620,670) for s in(1,-1)])
    part('gas_cylinder','gun','gun',[(2,lx([(1140,0),(1140,13),(700,13),(690,15),(655,15),(655,0)],14,-32))])
    part('lugs','gun','gun',[(2,sm([(X(752),-46),(X(740),-61)]+[(X(722)+13*math.cos(math.radians(a)),-61+13*math.sin(math.radians(a))) for a in range(200,341,28)]+[(X(704),-61),(X(692),-46)],-9,9)),
        (2,sm([(X(1262),-52),(X(1254),-64)]+[(X(1234)+14.6*math.cos(math.radians(a)),-64+14.6*math.sin(math.radians(a))) for a in range(200,341,28)]+[(X(1214),-64),(X(1196),-46)],-22,22))])
    # the breech: the block that holds the barrel, its catch, the handle that lifts it out, folded to the right
    part('breech','gun','gun',[bev(bp(1140,1296,-36,36,478,618),1.5),(2,bev(bp(1138,1192,-17,17,451,480),1.5)),(2,bp(1228,1296,-31,31,462,480)),(1,cy(8,-33,33,X(1262),Z(462),14)),(1,cy(5.2,-37.4,37.4,X(1170),Z(540),12))])
    part('handle_arm','gun','steel',[(2,cx(11,X(1224),X(1194),0,35,16)),(2,yz(ccw([(0,42),(-46,33),(-56,28),(-56,16),(-48,13),(0,27)]),X(1218),X(1200))),(2,cx(9.5,X(1222),X(1190),-54,21,14))])
    ribs=[]
    for i in range(6): p=1172-i*24; ribs+=[(p,11.2),(p-3,13.2),(p-18,13.2),(p-21,11.2)]
    part('handle_grip','gun','grip',[(2,lx([(1190,0),(1190,10.5)]+(ribs if L==0 else [(1172,13),(1036,13)])+[(1020,12.6),(1006,14.4),(996,12),(996,0)],12,21,-54))])
    # ---- receiver, feed and cover
    part('receiver','gun','gun',[bp(1290,1640,-27,27,500,620),(2,bp(1450,1606,-21,21,488,504)),sp([(1600,478),(1626,468),(1768,468),(1842,494),(1850,504),(1850,618),(1838,628),(1600,622)],-26,26)])
    wave=[(1452,612),(1452,548),(1528,546),(1556,532),(1592,514),(1640,512),(1676,524),(1704,522),(1740,503),(1842,519),(1842,612)]
    part('receiver_sides','gun','gun',[(2,sp(wave,*yy(s,25,30))) for s in(1,-1)]+[(1,bp(1452,1640,*yy(s,28,32.6),596,608)) for s in(1,-1)]+[(0,bp(1300,1440,*yy(s,26,31),560,612)) for s in(1,-1)])
    part('selector','gun','steel',[(1,cy(7,28,36.5,X(1726),Z(556),16)),(1,sp(band([(1726,556),(1756,538),(1796,527)],13),31.5,35)),(1,cy(4.4,30,42,X(1794),Z(528),12)),(1,cy(6,-34.5,-28,X(1726),Z(556),14)),(0,cy(3.4,-32,-28,X(1800),Z(590),8)),(0,cy(3.4,28,32,X(1800),Z(590),8))])
    part('buffer','gun','gun',[(2,lx([(1846,0),(1846,14),(1853,14),(1854,11.6),(1876,11.6),(1880,10),(1880,0)],20,-34)),(0,bp(1849,1853,-23,23,512,540)),(0,cx(3,X(1856),X(1846),16,-6,8)),(0,cx(3,X(1856),X(1846),-16,-6,8)),(1,bp(1848,1854,-9,9,585,616))])
    part('feed_block','gun','gun',[(2,bp(1292,1446,-48,50,514,552)),(1,bp(1292,1446,-36,40,548,576)),(1,cx(6.5,X(1440),X(1298),50,8,12))],[(1,bp(1306,1432,-60,20,500,519))])
    guide=band([(-44,7.5),(-62,7),(-70,4),(-75,-3),(-76,-14)],2) if L<2 else band([(-44,7),(-72,4),(-76,-14)],2)
    part('feed_guide','gun','bright',[(2,yz(guide,X(1444),X(1294)))])
    part('cover','gun','gun',[bev(bp(1296,1446,-58,54,460,488),2.2),bev(bp(1440,1604,-24,24,462,492),2),(1,cx(9.6,X(1440),X(1302),-56,33,14)),(0,bp(1330,1412,-46,40,457,461)),(0,bp(1448,1470,-30,-22,470,500)),(0,bp(1448,1470,22,30,470,500))]
        +[small((0,cz(3.2,Z(462),Z(458),X(p),y,8))) for p in(1310,1432) for y in(-42,34)])
    # the rear sight: the ladder lies flat, its foot stands up with the notch
    part('sight_base','gun','gun',[(2,cy(9,-19,19,X(1613),Z(478),18)),(1,bp(1590,1626,-22,22,466,486))])
    part('sight_ladder','gun','gun',[(2,bp(1378,1600,*yy(s,8.5,13),452,461)) for s in(1,-1)]+[(2,bp(1378,1392,-13,13,452,461))])
    part('sight_slide','gun','steel',[(1,bp(1532,1562,-17,17,440,458)),(1,cy(7,-26,26,X(1547),Z(445),16))]+[(0,mv('(extrude2d(%s,%g,%g) | rot(90,0,0))'%(pts(gearp(9,6.4,8)),*yy(s,18.5,25)),X(1547),0,Z(445))) for s in(1,-1)])
    n=2.8; t=SIGHT+1.6
    leaf=[(-9,36),(9,36),(9,t-3),(7.4,t),(n,t),(n,t-4),(n*.6,t-5.2),(-n*.6,t-5.2),(-n,t-4),(-n,t),(-7.4,t),(-9,t-3)] if L<2 else [(-9,36),(9,36),(9,t),(-9,t)]
    part('sight_leaf','gun','gun',[(2,yz(ccw(leaf),X(1604),X(1598)))])
    # ---- trigger housing and grips
    part('trigger_housing','gun','gun',[(2,bev(bp(1620,1812,-21,21,618,678),2)),(1,bp(1812,1838,-13,13,626,672)),(1,sp([(1812,672),(1840,672),(1842,690),(1836,700),(1830,692),(1812,688)],-15,15))])
    for nme,s in(('l',1),('r',-1)):
        p=(X(1763),s*44,-56); a=math.radians(33); d=(0,s*math.cos(a),-math.sin(a)); q=tuple(p[i]+d[i]*100 for i in range(3))
        part('grip_joint_'+nme,'gun','gun',[(2,bx(X(1792),X(1734),*yy(s,18,38),-70,-44)),(2,cx(14,X(1782),X(1744),p[1],p[2],18)),(1,cx(6,X(1790),X(1736),p[1],p[2],12)),(1,along(lm([(0,0),(0,9.5),(24,9.5),(24,0)],14),p,q))])
        rb=[]
        for i in range(7): x=28+i*12.5; rb+=[(x,11.4),(x+2,13.4),(x+9.6,13.4),(x+11.4,11.4)]
        part('grip_'+nme,'gun','grip',[along(lm([(18,0),(18,12.6),(26,12.6)]+(rb if L==0 else [])+[(117,12.6),(120,10.4),(120,0)] if L<3 else [(0,0),(0,12.6),(120,12.6),(120,0)],12),p,q)])

# ============================== the belt: metal links, a round in each on the right, empty on the left
BASE=X(1441)                                             # the rounds' bases
def place(s):                                            # y, z of what is s behind the round under the cover: level, round the guide, down into the box
    if s<=66: return (-s,16.0)
    a=(s-66)/22.0
    if a<math.pi/2: return (-66-22*math.sin(a),-6+22*math.cos(a))
    return (-88.0,-6-(s-66-22*math.pi/2))
def cartridge(y,z):
    b=BASE; c=[(b,0),(b,5.9),(b+2.4,5.9),(b+3,5.2),(b+4,5.9),(b+46,5.4),(b+50,4.4),(b+57,4.3),(b+57,0)] if L==0 else [(b,0),(b,5.9),(b+46,5.4),(b+50,4.3),(b+57,4.3),(b+57,0)]
    u=[(b+56.6,0),(b+56.6,4),(b+64,3.8),(b+73,2.5),(b+80,.5),(b+80,0)] if L==0 else [(b+56.6,0),(b+56.6,4),(b+80,0)]
    return lm(c,8,z,y),lm(u,7,z,y)
def link(y,z,empty=False):                                # empty: hollow at both ends
    b=BASE; r=7.2
    return lm([(b+27,0),(b+9,r-1.7),(b+9,r),(b+42,r-.3),(b+42,0)] if empty else [(b+9,0),(b+9,r),(b+42,r-.3),(b+42,0)],8,z,y)
def belt():
    if L==3: return
    for g,span in(('belt_in',range(0,5)),('belt_up',range(5,14))):
        at=[place(i*PITCH) for i in span]
        for i,(y,z) in zip(span,at):
            if L==2 and i%2: continue
            c,u=cartridge(y,z); part('round_%d'%i,g,'brass',[c]); part('bullet_%d'%i,g,'copper',[u])
        nxt=at+[place((span[-1]+1)*PITCH)] if g=='belt_up' else at
        part(g+'_links',g,'link',[(1,link(y,z)) for y,z in at]+[(1,rod((BASE+x,*p),(BASE+x,*q),1.7,4)) for p,q in zip(nxt,nxt[1:]) for x in(15,36)]+([(2,bx(BASE+10,BASE+42,-93,-83,-190,at[0][1]))] if L==2 and g=='belt_up' else []))
    out_=[(56,12),(66,3)]+[(67+1.2*math.sin(i*.9),-15-18*i) for i in range(9)]
    if L<2: part('belt_out_links','belt_out','link',[link(y,z,True) for y,z in out_]+[rod((BASE+x,*p),(BASE+x,*q),1.7,4) for p,q in zip(out_,out_[1:]) for x in(15,36)])
    else: part('belt_out_strap','belt_out','link',[bx(BASE+9,BASE+42,62,72,-160,8)])

# ============================== the cradle and what hangs on it
WHEEL=(-575,102,-166)
def cradle():
    g='cradle'
    part('ball',g,'steel',[(2,'sphere(42,segs=%d,rings=%d)'%(S(24),max(4,S(14)))),(3,'sphere(42,segs=6,rings=4)') if L==3 else (0,cx(27,-58,-20,0,0,22))]+[(2,cx(28,-62,-34,0,0,20))])
    arm=[(-198,45.6),(-198,50.6),(-140,50.6),(-64,37),(-40,37),(-40,26),(-68,26),(-142,45.6)]
    part('cradle_arms',g,'mount',[(2,plan([(x,s*y) for x,y in arm],-34,-12)) for s in(1,-1)])
    part('cradle_arm_bolts',g,'steel',[small((1,hexa(x,s*50.6,-23,'y',s,5,4))) for x in(-187,-160) for s in(1,-1)])
    sd=[(-566,-86),(-566,-52),(-550,-38),(-496,-34),(-470,-44),(-300,-44),(-262,-34),(-150,-10),(-140,-10),(-140,-36),(-172,-86)]
    part('cradle_sides',g,'mount',[bev(sm(sd,*yy(s,41,47)),1.2) for s in(1,-1)]+[bx(-566,-172,-46,46,-86,-80)]+[(1,bx(-566,-552,-46,46,-84,-62)),(1,bx(-190,-172,-46,46,-84,-62))],[(1,cy(14,-60,60,x,-65,14)) for x in(-270,-320,-430,-475)]+[(0,bx(-500,-260,-26,26,-90,-76))])
    part('cradle_pins',g,'steel',[(2,cy(7,-54,56,x,z,14)) for x,z in((X(722),-61),(X(1234),-64))]+[(1,cy(12,*yy(s,47,51),x,z,16)) for x,z in((X(722),-61),(X(1234),-64)) for s in(1,-1)]+[(1,bx(x-14,x+14,55,59,z-4,z+4)) for x,z in((X(722),-61),(X(1234),-64))])
    # the gear on the arc, its cross shaft and the handwheel
    part('gear_box',g,'mount',[(2,bev(bx(-397,-341,-76,-46,-128,-60),3)),(2,bev(bx(-400,-350,46,76,-128,-72),3))],[(1,bx(-405,-333,-65.4,-56.6,-140,-50))])
    part('gear_shaft',g,'steel',[(2,cy(8,-90,60,-375,-108,14)),(1,cy(12,-92,-76,-375,-108,16)),(2,rod((-396,61,-108),(WHEEL[0]+4,WHEEL[1],WHEEL[2]),7,12))]+[small((0,hexa(x,s*76,z,'y',s,4.4,3.4))) for s,x,z in((-1,-389,-68),(-1,-349,-68),(-1,-389,-121),(1,-392,-80),(1,-358,-80),(1,-392,-121),(1,-358,-121))])
    o=(-396,61,-108); q=WHEEL
    dish=[(-8,0),(-8,13),(2,14),(4,46),(-2,52),(-2,58),(4,61),(10,58),(9,50),(9,20),(12,16),(12,0)] if L<2 else [(-2,0),(-2,60),(8,60),(8,0)]
    m=math.dist(o,q); u=[(b-a)/m for a,b in zip(o,q)]; far_=tuple(q[i]+u[i]*50 for i in range(3))
    part('handwheel',g,'mount',[(2,along(lm(dish,22),q,far_))])
    k_=(q[0]-6,q[1]+44,q[2]-24); part('handwheel_knob',g,'grip',[(1,along(lm([(0,0),(0,5),(16,5.4),(20,9),(34,12),(50,11),(58,6),(59,0)],12),k_,tuple(k_[i]+u[i]*50 for i in range(3))))])
    # the funnel under the port, and the hose for the cases
    n=[16,12,8,6][L]; rect=lambda a,b,c,cx_: [(cx_+max(-a,min(a,1.42*a*math.cos(t))),max(-b,min(b,1.42*b*math.sin(t)))) for t in [2*math.pi*(i+.5)/n for i in range(n)]]
    rnd=lambda r,cx_: [(cx_+r*math.cos(t),r*math.sin(t)) for t in [2*math.pi*(i+.5)/n for i in range(n)]]
    w('_f = loft([%s])'%','.join('(%g,%s)'%(z,pts(p)) for z,p in((-168,rnd(39,-612)),(-146,rnd(39,-612)),(-100,rect(44,30,0,-616)),(-58,rect(46,30,0,-618)))))
    if L<3: part('funnel',g,'mount',['_f',(1,bx(-580,-556,-30,30,-84,-66)),(1,cz(43,-172,-158,-612,0,24))])
    c=[]
    for i in range(27): z=-748+i*21.2; c+=[(33,z),(38.2,z+10.6)]
    H=' | move(612,0,168) | rot(0,-6,0) | move(-612,0,-168)'
    part('hose',g,'hose',['revolve(%s,segs=%d) | move(-612,0,0)'%(pts([(0,-752)]+(c if L<2 else [(35.5,-752),(35.5,-172)])+[(33,-166),(0,-166)]),S(12))],place=H) if L<3 else None
    if L<2: part('hose_collar',g,'mount',['revolve(%s,segs=%d) | move(-612,0,0)'%(pts([(33,-780),(40,-780),(40,-744),(33,-744),(33,-780)]),S(22)),bx(-657,-647,-8,8,-770,-754)],place=H)
    # the box with the belt, open above, on its arm to the right
    part('belt_box',g,'box',[bev(bx(-672,-556,-196,-72,-222,-88),2.5,'vertical'),(1,bx(-674,-554,-198,-70,-104,-96)),(1,bx(-674,-554,-198,-70,-216,-208)),(0,bx(-640,-590,-200,-195,-180,-172))],[bx(-669,-559,-193,-75,-219,-60)])
    part('box_arm',g,'mount',[(2,bx(-655,-552,-49,-38,-96,-79)),(2,bx(-650,-590,-47.5,-41.5,-226,-86)),(2,bx(-656,-584,-76,-39,-233,-219)),(2,bx(-600,-586,-196,-60,-231,-222.4)),(1,bx(-650,-636,-196,-60,-231,-222.4))],[(1,bx(-635,-605,-60,-30,-205,-110))])
    # the sketch of the terrain on a post beside the gun
    q,u=BOARD
    part('sketch_post',g,'mount',[(2,bx(-490,-474,-86,-41,-72,-58)),(2,bx(-490,-474,-86,-80,-72,HEIGHT[1]-20)),(2,bx(-493,-484,-86,-80,HEIGHT[0]+20,HEIGHT[0]+32)),(2,bx(-493,-484,-86,-80,HEIGHT[1]-32,HEIGHT[1]-20))])
    n=[12,8,5,3][L]
    part('sketch_board',g,'mount',[(3,plan(sector(q-2.4,q,-u-.4,u+.4,n),HEIGHT[0]-3,HEIGHT[1]+3))])
    part('sketch','sheet','paper',[(3,plan(sector(q,q+1,-u,u,n),*HEIGHT))])
    part('sketch_clips',g,'steel',[(0,mv(ro(bx(-q-4,-q+5,-9,9,HEIGHT[1]-4,HEIGHT[1]+7),0,0,a),0,0,0)) for a in(-12,12)])

# ============================== the telescope
def scope():
    g='scope'; y,z=SCOPE
    prof=[(-890,0),(-890,23.4),(-806,23.4),(-803,25),(-803,33),(-801,34.4),(-789,34.4),(-787,33),(-787,20),(-706,20),(-698,15.6),(-296,15.6),(-288,18.6),(-204,20),(-200,20),(-200,17.4),(-228,17),(-228,0)] if L<2 else [(-890,0),(-890,23.4),(-803,23.4),(-803,34),(-788,34),(-788,20),(-700,16),(-290,16),(-200,20),(-200,0)]
    part('scope_tube',g,'scope',[lm(prof,20,z,y),(2,cz(9.4,z+14,z+36,-746,y,18)),(0,mv('extrude2d(%s,%g,%g)'%(pts(gearp(16,10.4,11.6)),z+25,z+35),-746,y,0)),(1,cy(8,y+16,y+30,-746,z,16)),(1,cx(17.4,-470,-452,y,z,22)),(0,cx(16.8,-310,-300,y,z,22)),(0,cx(21.6,-722,-712,y,z,22))])
    if L<2: part('scope_glass',g,'glass',[cx(17.2,-229,-226,y,z,20)]); part('eye_glass',g,'glass',[cx(16,-893,-889,y,z,20)])
    part('eye_cup',g,'rubber',[lm([(-890,19),(-890,24.6),(-900,24.6),(-926,28),(-931,27),(-930,24),(-904,19)][::-1] if L<2 else [(-930,0),(-930,27),(-890,24),(-890,0)],22,z,y)])
    for i,x in enumerate((-352,-520)):
        part('scope_arm_%d'%i,g,'mount',[(2,yz(ccw([(47,-66),(54,-66),(55,10),(66,40),(66,48),(56,50),(49,36),(47,16)]),x-11,x+11)),(2,cx(21,x-12,x+12,y,z,22)),(1,bx(x-8,x+8,y-5,y+5,z+18,z+30))])
        part('scope_bolts_%d'%i,g,'steel',[(0,hexa(x,54,q,'y',1,5,4)) for q in(-56,-34)]+[(1,cx(4,x-15,x+15,y,z+25,10))])

# ============================== what turns only: the shoe on the rail and the toothed arc; and what stands still
def turn():
    g='turn'; n=[8,6,4,2][L]
    part('shoe',g,'mount',[bev(plan(sector(337,413,-9,9,n),-240,-212),2,at=0),(1,plan(sector(321,343,-7,7,n),-262,-222)),(1,plan(sector(407,427,-7,7,n),-262,-222))])
    part('shoe_lever',g,'steel',[(1,cz(9,-214,-200,-393,34,14)),(1,rod((-393,34,-204),(-447,64,-196),4.6,8)),(1,ball(8,-449,65,-196,12))]+[small((0,hexa(*back(375,a),-212,'z',1,5,4))) for a in(-6,6)])
    a=[(-7+41*i/[22,11,6,3][L]) for i in range([22,11,6,3][L]+1)]; p=lambda r,t:(-r*math.cos(math.radians(t)),-r*math.sin(math.radians(t)))
    foot=[(-288,-214),p(354,31),p(354,27),p(380,27),p(380,29.5),(-414,-198),(-418,-214)]
    part('arc',g,'steel',[sm([p(359,t) for t in a]+[p(376,t) for t in a[::-1]],-64,-58)])
    part('arc_foot',g,'mount',[sm(foot,-67,-55),(2,bx(-412,-338,-68,20,-216,-206))])
    if L==0:
        part('arc_teeth',g,'steel',[sm([p(375,t-.45),p(380,t-.2),p(380,t+.2),p(375,t+.45)],-63.6,-58.4) for t in [-5.4+1.5*i for i in range(21)]])
def fixed():
    g='fixed'; n=[18,12,8,4][L]
    part('ring',g,'mount',[(2,lm([(-7,43),(-7,54),(7,54),(7,43)],28)),bx(-9,9,-20,20,-175,-48),(1,yz(ccw([(-34,-175),(34,-175),(20,-90),(-20,-90)]),-6,6))]+([lm([(-7,0),(-7,54),(7,54),(7,0)],8)] if L==3 else []))
    part('rail',g,'steel',[plan(sector(331,419,-37,37,n),-250,-240)])
    part('rail_scale',g,'bright',[(1,plan(sector(419,422,-37,37,n),-253,-238))])
    part('rail_bracket',g,'mount',[plan([back(397,-35+70*i/n) for i in range(n+1)]+[(-270,215),(-270,-215)],-266,-250),bev(bx(-286,-150,-232,232,-392,-210),2.5,at=0),(2,sm([(-284,-264),(-388,-264),(-284,-370)],-6,6))]+[(2,sm([(-284,-264),(-368,-264),(-284,-370)],*yy(s,104,114))) for s in(1,-1)])
    part('rail_bolts',g,'steel',[small((1,hexa(-286,y,z,'x',-1,10,8))) for y in(-206,-60,60,206) for z in(-230,-372) if not(z==-230 and abs(y)<100)]+[small((0,cz(5,-241,-236,*back(375,a_),10))) for a_ in(-34,34)])
    # above: the bar with its degrees, and the pointer
    a_=31; e=back(597,a_)
    part('upper_bar',g,'mount',[plan(sector(591,597,-a_,a_,n),498,534)]+[(3,plan([back(591,s*a_),back(597,s*a_),(e[0]+3,s*(e[1]+7)),(-215,s*(e[1]+13)),(-215,s*(e[1]+3))],500,532)) for s in(1,-1)]+[(2,bx(-300,-200,*yy(s,e[1]-4,e[1]+20),470,562)) for s in(1,-1)])
    part('upper_ticks',g,'gun',[small((0,plan(sector(596.4,597.6,b-.1,b+.1,1),500,518))) for b in range(-30,31,10)])
    part('pointer',g,'gun',[(2,bx(-605,-583,-8,8,488,542)),(2,rod((-594,0,490),(-576,0,396),3.4,8)),(2,rod((-576,0,398),(-558,0,276),2.2,6))])
    # on the floor under the hose: a crate for the empty cases
    x0,x1,y0,y1,z0=-752,-452,-112,112,GROUND
    part('crate',g,'box',[bx(x0,x1,y0,y1,z0,z0+176),(1,bx(x0-4,x1+4,y0-4,y1+4,z0+146,z0+158)),(1,bx(x0-4,x1+4,y0-4,y1+4,z0+14,z0+26))],[(2,bx(x0+5,x1-5,y0+5,y1-5,z0+6,z0+300))])
    import random; R=random.Random(37); e=[]
    if L==0:
        for i in range(6):
            r=R.uniform(0,1); t=R.uniform(0,6.28); x,y=(x0+x1)/2+105*r*math.cos(t),70*r*math.sin(t); zz=z0+26+34*(1-r); e.append(mv(ro(lm([(0,0),(0,5.9),(46,5.4),(57,4.3),(57,0)],5),R.uniform(-9,9),R.uniform(-16,16),R.uniform(0,360)),x,y,zz))
    if L<3: part('case_heap',g,'brass',[bx(x0+6,x1-6,y0+6,y1-6,z0+5,z0+22)]+e)
gun(); belt(); cradle(); scope(); turn(); fixed()
os.makedirs(sys.argv[2],exist_ok=True)
with open(OUT+'.sculta','w',newline='\n') as f: f.write('\n'.join(out)+'\n')
sys.exit(subprocess.call([os.environ.get('SCULTA_EXE') or 'sculta','eval','--scene','--strict','--no-fs','--out',OUT+'.glb',OUT+'.sculta']))
