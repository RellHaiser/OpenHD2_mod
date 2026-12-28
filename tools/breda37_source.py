"""The shape of the Breda M37 machine gun on its tripod, for Sculta (https://github.com/wrong-nebula/sculta).

    python tools/breda37_source.py LEVEL DIR [GROUP ...]

writes DIR/Breda37_LEVEL.sculta and has Sculta (SCULTA_EXE, or `sculta` from the PATH) make DIR/Breda37_LEVEL.glb of it, which tools/build_breda37.py reads.

LEVEL   0 to 3, the full gun to the plain shapes of `far`. The same description with fewer sides, fewer bevels and without the small parts
GROUP   only these: gun, strip, mount (the cradle and the two frames, all that tilts with the gun), arc, swivel, tripod, low (the tripod laid flat),
        column (for the standing gunner)

Millimetres, x to the muzzle, y to the left, z up. The gun is level, its bore at y = z = 0, and x = 0 is the hinge that the gun tilts about.
The side view was measured in a photograph, so the script gives places there in its pixels: X() and Z() turn them into millimetres.
`tripod` stands for the crouching gunner, `low` for the lying one; these and `column` stand aside, by ASIDE to the left, so that they do not shade each other.
"""
import math,os,subprocess,sys
L=int(sys.argv[1]); OUT=os.path.join(sys.argv[2],'Breda37_%d'%L); WANT=sys.argv[3:]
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
MATS={'brass':('Brass',(.45,.31,.12),1,.35),'paint':('PakPaint',(.17,.17,.15),.3,.6),'steel':('BareSteel',(.42,.41,.39),1,.38),'dark':('DarkSteel',(.09,.09,.09),.9,.5),'rubber':('Rubber',(.035,.035,.035),0,.85),
 'inner':('Inside',(.16,.10,.07),.2,.7),'wood':('WoodGrip',(.23,.13,.06),0,.6),'glass':('Glass',(.02,.02,.025),.1,.1)}
k=[0]
class Small(str): pass
def small(t): return (t[0],Small(t[1]))
def part(name,group,mat,items,cuts=(),place=''):
    """items: expressions or (last level that has it, expression); joined; then cuts."""
    if WANT and group not in WANT: return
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
MATS={'gun':('GunBlack',(.05,.05,.055),.8,.45),'barrel':('BarrelBlack',(.08,.08,.08),.8,.4),'grip':('Grip',(.06,.055,.05),.1,.7),'mount':('MountPaint',(.16,.17,.13),.3,.6),
 'pod':('TripodPaint',(.16,.17,.13),.3,.6),'steel':('WornSteel',(.22,.20,.18),1,.45),'plate':('NamePlate',(.30,.20,.12),.8,.5),'inner':('Inside',(.02,.02,.02),.2,.7),
 'strip':('StripSteel',(.06,.06,.06),.8,.45),'brass':('Brass',(.45,.31,.12),1,.35),'copper':('Bullet',(.42,.24,.14),1,.35)}
ASIDE={'tripod':6000,'low':3000,'column':-3000}
K=.761                                                   # millimetres a pixel; the muzzle at 0, the hinge at 1012, the bore's height at 90
def X(p): return (1012-p)*K
def Z(q): return (90-q)*K
def sp(p,a,b): return side(ccw([(X(x),Z(z)) for x,z in p]),a,b)                              # a shape seen from the side, from y a to b
def bp(p,q,a,b,t,u): return bx(X(q),X(p),a,b,Z(u),Z(t))                                      # a block: pixels ahead and behind, y, pixels above and below
def lx(p,n,z=0,y=0): return mv(rx([(r,X(x)) for x,r in p],n),0,y,z)                          # turned: (pixel, radius) from the rear on
def rr(p,q,t,u,r,a,b):                                                                      # a rounded recess or pad on a side
    if L: return bp(p,q,a,b,t,u)
    return 'side(rect2d(%.2f,%.2f,at=(%.2f,%.2f),r=%g,segs=3),%g,%g)'%((q-p)*K,(u-t)*K,(X(p)+X(q))/2,(Z(t)+Z(u))/2,r,a,b)
def yp(p,q,h):                                                                              # the same section all along: half of it, (y, pixel), from the top
    s=[(y,Z(z)) for y,z in h]; return yz(ccw(s+[(-y,z) for y,z in s[::-1]]),X(q),X(p))
def band(p,wd):                                                                             # a strap about a line
    l,r=[],[]
    for i,(x,y) in enumerate(p):
        a,b=p[max(i-1,0)],p[min(i+1,len(p)-1)]; d=math.hypot(b[0]-a[0],b[1]-a[1]); n=(-(b[1]-a[1])/d*wd/2,(b[0]-a[0])/d*wd/2)
        l.append((x+n[0],y+n[1])); r.append((x-n[0],y-n[1]))
    return ccw(l+r[::-1])
def hexa(x,y,z,ax,s=1,r=8,h=5):                                                             # a bolt's head on a face, along ax to the side s
    return 'cyl(%g,%g,segs=6,axis="%s",at=(%g,%g,%g))'%(r,h+1,ax,*{'x':(x+s*(h/2-.5),y,z),'y':(x,y+s*(h/2-.5),z),'z':(x,y,z+s*(h/2-.5))}[ax])

PITCH=15.0                                               # of the rounds on the strip
PIN=Z(279)                                               # the hinge
HEIGHT={'tripod':760,'low':245}                          # the bore over the ground

# ============================== the gun
def gun():
    part('barrel','gun','barrel',[lx([(968,0),(968,21.2),(684,21.2),(626,21.2),(624,17),(161,17),(159,19),(157,19.3),(123,19.3),(120,17),(3,17),(0,16),(0,13.2),(118,13.2),(118,4.2),(190,4.2),(190,0)],30)])
    part('front_sight','gun','gun',[lx([(328,16.5),(326,19.6),(293,19.6),(291,16.5)],30),bev(bp(298,320,-7,7,40,72),1),
        yz([(-5.8,Z(42)),(5.8,Z(42)),(4.6,Z(35)),(2.6,Z(24)),(1.7,Z(12)),(1.6,Z(8)),(-1.6,Z(8)),(-1.7,Z(12)),(-2.6,Z(24)),(-4.6,Z(35))],X(316),X(302))])
    part('gas_block','gun','gun',[(2,cx(22.8,X(687),X(620),0,0,30)),bev(bp(620,687,-14.5,14.5,100,150),2),cx(17,X(687),X(620),0,Z(139.5),24),(1,bp(626,650,-9,9,150,162)),(1,bp(655,662,-4,4,150,167)),(0,cz(4.6,Z(166),Z(150),X(693),0,8)),(0,cz(2.4,Z(173),Z(160),X(695),0,6))])
    part('gas_tube','gun','gun',[lx([(968,0),(968,13.2),(806,13.2),(805,14.3),(680,14.3),(676,13.4),(592,13.4),(591,11.2),(587.5,11.2),(587,14.6),(583,14.6),(582.5,12.2),(571,12.2),(570.5,14.6),(566.5,14.6),(566,11.2),(557,11.2),(556,10),(556,6.5),(578,6.5),(578,0)],22,Z(139.5)),
        (0,bp(562,625,-3.5,3.5,157.6,159.4)),(0,cz(2,Z(159),Z(155),X(575),0,6))],[(0,'cy(1.9,-20,20,%.1f,%.1f,6)'%(X(p),Z(q))) for p in(812,830,848) for q in(133,146)])
    nut=[(24,56),(29.5,66),(29.5,112),(24,124)]
    part('front_ring','gun','gun',[bev(yp(950,968,nut),1.5),bp(948,968,-15,15,40,60),bp(950,968,-19,19,120,166)])
    # the receiver: one section all along, sloped down at the rear, and what stands out of it
    half=[(30,28.5),(31,30),(31,47),(37.4,53),(37.4,60),(36,63),(36,160)]
    rec=[yp(966,1596,half),bp(1552,1596,-35.5,35.5,158,165),(1,sp([(964,42),(966,35),(972,29),(985,27.5),(991,31),(1006,64),(1006,118),(964,118)],-39.4,39.4))]
    rec+=[(1,rr(1141,1148,74,111,2,34,39)),(1,rr(1070,1102,72,101,2,-39,-34))]
    rec+=[(1,bp(1540,1566,-38.6,38.6,42,57)),(0,bp(1300,1542,-38.4,-35,86,92)),(0,bp(1300,1542,-38.4,-35,140,147))]
    # the way of the strip: its trough on the left, the way out on the right
    rec+=[sp([(1148,72),(1160,57),(1184,52),(1290,52),(1304,60),(1304,117),(1148,117)],30,60),sp([(1165,60),(1176,45),(1284,45),(1292,60),(1292,117),(1165,117)],-49,-30)]
    cut=[bp(1168,1284,-80,80,72,110),sp([(1418,0),(1418,30),(1546,40),(1572,40),(1580,47),(1610,47),(1610,0)],-60,60)]
    cut+=[(1,bp(1014,1190,-20.5,20.5,0,40)),(1,bp(1202,1398,-20.5,20.5,0,41)),(1,sp([(1424,0),(1424,42),(1534,50),(1534,0)],-20.5,20.5)),(0,cz(5.5,Z(60),Z(35),X(1030),0,10)),(0,bp(1050,1080,-12,12,30,46))]
    cut+=[(1,rr(974,1058,115,153,5,a,b)) for a,b in((33.6,45),(-45,-33.6))]
    cut+=[(1,rr(1306,1490,104,152,4,34.3,45)),(1,rr(1306,1490,72,101,4,33.4,45)),(1,rr(1506,1529,67,131,2,33,45)),(1,bp(1306,1575,-45,-33.4,126,135)),(1,rr(1310,1500,98,121,3,-45,-34.2)),(1,rr(1310,1535,66,83,3,-45,-34.2))]
    cut+=[(0,bp(1541+4.2*i,1543+4.2*i,37.8,41.8,40,60) if s_>0 else bp(1541+4.2*i,1543+4.2*i,-42,-37.8,40,60)) for i in range(1,6) for s_ in(1,-1)]
    cut+=[(0,bp(1174,1278,55,90,60,80))]                 # the trough is open above at its outer edge
    part('receiver','gun','gun',rec,cut)
    part('feed_blocks','gun','inner',[bp(1160,1290,-22,22,66,87.4),bp(1160,1290,-22,22,89.9,114)])      # (what one sees of the bolt and the strip's way)
    part('left_fittings','gun','gun',[(2,cy(10.8,30,43.5,X(1584),Z(102),18)),(0,cy(5,43,45,X(1584),Z(102),10)),(0,cy(3.4,30,37.8,X(1612),Z(100),8)),(1,bp(1264,1285,34,43.5,118,154)),(1,sp([(1289,117),(1308,117),(1308,138),(1297,136)],34,46)),
        (1,bp(1266,1280,29,40,38,54)),(1,bp(1279,1322,30,41,49,54)),(0,cy(3.6,30,43,X(1313),Z(47),8)),(0,cy(4.6,34,41.5,X(980),Z(45),10)),(0,cy(3.6,28,32.6,X(1410),Z(40),8)),(1,bp(1186,1260,48,62.5,54,60)),
        (0,bp(1144,1150,52,63,74,116)),(0,bp(1302,1307,52,63,74,116))],[(0,cy(8.2,42,50,X(1584),Z(102),14))])
    part('right_fittings','gun','gun',[(1,yz(ccw([(-47,Z(114)),(-51,Z(111)),(-66,Z(121)),(-88,Z(146)),(-86.4,Z(147.4)),(-65,Z(123))]),X(1280),X(1172))),(0,'cx(2.6,%.1f,%.1f,-49,%.1f,8)'%(X(1286),X(1168),Z(113.5))),
        (0,cy(4.6,-41.5,-34,X(980),Z(45),10)),(1,cy(6,-39.5,-34,X(1585),Z(104),12)),(1,bp(1200,1222,-46,-36,40,49)),(0,bp(1246,1262,-46,-36,40,49))],
        [(0,bp(1160,1184,-100,-72,100,160)),(0,bp(1262,1290,-100,-78,100,160))])
    x=X(1562)
    part('charging_handle','gun','gun',[(2,sp([(1468,133),(1552,127),(1572,140),(1572,166),(1554,166),(1546,148)],-42.5,-35)),cz(8.3,Z(194),Z(112),x,-50,16)],[(1,cz(5.2,Z(140),Z(105),x,-50,12)),(1,cz(5.2,Z(200),Z(180),x,-50,12))])
    # ---- the back plate, the grips and the trigger
    part('back_plate','gun','gun',[bev(bp(1594,1621,-34.5,34.5,46,166),2),(1,bp(1590,1608,-7,7,43,50)),(0,bp(1617,1624,-12,12,64,140)),(0,hexa(X(1621),-24,Z(76),'x',-1,4,2.5)),(0,hexa(X(1621),24,Z(76),'x',-1,4,2.5)),(0,hexa(X(1621),-24,Z(140),'x',-1,4,2.5)),(0,hexa(X(1621),24,Z(140),'x',-1,4,2.5))])
    gx,gy=X(1656),57
    # above, two arms, each folded down onto the back plate, with the safety and the trigger between them; below, one strap
    bend=[(X(1614),43),(X(1628),53),(X(1642),57)] if L<2 else [(X(1620),46)]
    arm=pts(band([(X(1604),13.5),(X(1604),24)]+([(X(1607),34)] if L<2 else [])+bend+[(gx,gy)],15))
    arm='extrude2d(%s,%.2f,%.2f)'%(arm,Z(36)-2,Z(36)+2)
    part('strap_top','gun','gun',[arm,'(%s | scale(1,-1,1))'%arm]+[(1,bp(1596,1612,min(s_*13.9,s_*18),max(s_*13.9,s_*18),36,52)) for s_ in(1,-1)])
    way=[(X(1600),18)]+([(X(1605),30)] if L<2 else [])+bend+[(gx,gy)]
    part('strap_bottom','gun','gun',['extrude2d(%s,%.2f,%.2f)'%(pts(band([(x,-y) for x,y in way[::-1]]+way,15)),Z(167)-2,Z(167)+2)])
    ends,mid=[(0,Z(171)),(6,Z(171)),(10,Z(168)),(10.4,Z(163)),(9,Z(161))],[]
    if L==0:
        for i in range(15): t=158-7.6*i; r=8.6+3.4*math.sin(math.pi*(162-t)/122); mid+=[(r,Z(t)),(r+.55,Z(t-1.6)),(r+.55,Z(t-5.2)),(r,Z(t-6.6))]
    else: mid=[(8.6+3.4*math.sin(math.pi*(162-t)/122),Z(t)) for t in((150,130,101,72,52) if L==1 else (140,101,62))]
    prof=ends+mid+[(9,Z(41)),(10.4,Z(39)),(10.4,Z(33)),(8,Z(30.5)),(0,Z(30))]
    for n,s_ in(('l',1),('r',-1)): part('grip_'+n,'gun','grip',[mv('revolve(%s,segs=%d)'%(pts(prof),S(16)),gx,s_*gy,0)])
    part('trigger','gun','gun',[(2,sp([(1618,66),(1632,60),(1643,47),(1646,42),(1649,43),(1647,50),(1637,65),(1620,72)],-13,13)),(0,cy(4,-10,10,X(1620),Z(68),8))])
    part('safety','gun','gun',[(1,bev(bp(1576,1588,-8,8,40,50),1))])
    # ---- the rear sight, its leaf folded forward
    part('rear_sight','gun','gun',[(2,bp(1398,1416,-13,13,20,44)),(1,bp(1204,1404,7.2,11.4,21.5,28.5)),(1,bp(1204,1404,-11.4,-7.2,21.5,28.5)),(1,bp(1204,1214,-12.5,12.5,20.5,29.5)),(0,cx(1.8,X(1400),X(1206),0,Z(25),6)),(0,cx(4.6,X(1206),X(1196),0,Z(24.5),12)),(0,bp(1190,1203,-20.4,20.4,30,41))])
    ears=[(-13,Z(20)),(13,Z(20)),(13,Z(9)),(9.5,Z(3)),(3,Z(3)),(3,Z(11)),(2,Z(12.6)),(-2,Z(12.6)),(-3,Z(11)),(-3,Z(3)),(-9.5,Z(3)),(-13,Z(9))]
    part('sight_slider','gun','gun',[bev(bp(1350,1385,-16,16,17,30.5),1),yz(ears,X(1377),X(1368)),(1,cy(4.6,-22,22,X(1366),Z(25),12)),(0,cy(4.2,-19.5,19.5,X(1380),Z(19),10))])

# ============================== the strip: rounds under it on the left, empty cases on the right
ROUNDS=list(range(3,14)); EMPTY=[-6,-5,-4,-3]
def strip():
    z=Z(88); x0,x1=X(1282),X(1170)
    y0,y1=-6.6*PITCH,13.6*PITCH
    part('strip_plate','strip','strip',[bx(x0,x1,y0,y1,z,z+1.3),(1,bx(x0-.2,x0+1.6,y0,y1,z,z+3.4)),(1,bx(x1-1.6,x1+.2,y0,y1,z-3,z+1.3))],
        [(0,mv(ro(bx(-7,7,-2.6,2.6,z-5,z+5),0,0,24),(x0+x1)/2-6,PITCH*i,0)) for i in ROUNDS+EMPTY])
    if L<1:
        for i in ROUNDS+EMPTY: part('clip_%d'%(i+20),'strip','strip',[bx(x0+a,x0+a+4,PITCH*i+s_*6.6-.5,PITCH*i+s_*6.6+.5,z-9,z+.5) for a in(12,40) for s_ in(1,-1)]+[bx(x0+a,x0+a+3,PITCH*i-1.5,PITCH*i+1.5,z+1,z+2.3) for a in(24,58)])
    c=z-7.2; b=x0+2.5; n=12
    case=[(b,0),(b,6.2),(b+1.5,6.2),(b+1.6,5.4),(b+2.8,5.4),(b+3.4,6.2),(b+45,5.6),(b+48.5,4.55),(b+59,4.5)] if L==0 else [(b,0),(b,6.2),(b+45,5.6),(b+48.5,4.5),(b+59,4.5)] if L==1 else [(b,0),(b,6.1),(b+46,5.4),(b+59,4)]
    bullet=[(b+55,0),(b+55,4.1),(b+63,4.1),(b+71,3.1),(b+77,1.5),(b+80.4,0)] if L==0 else [(b+58.5,0),(b+58.5,4),(b+68,3.6),(b+80.4,0)] if L==1 else [(b+58,0),(b+58,3.8),(b+80,.4),(b+80,0)]
    for i in ROUNDS: part('round_%d'%i,'strip','brass',[mv(rx([(r,x) for x,r in case+[(case[-1][0],0)]],n),0,PITCH*i,c)]); part('bullet_%d'%i,'strip','copper',[mv(rx([(r,x) for x,r in bullet],n),0,PITCH*i,c)])
    for i in EMPTY: part('case_%d'%-i,'strip','brass',[mv(rx([(r,x) for x,r in case+[(case[-1][0],3.9),(case[-1][0]-14,3.9),(case[-1][0]-14,0)]],n),0,PITCH*i,c)])

# ============================== what tilts with the gun: the cradle and the two frames under it
def mount():
    lug=[(964,166),(985,163),(1018,163),(1018,186),(1014,194),(1005,197.5),(996,195),(985,187),(970,176)]
    part('cradle','mount','mount',[bp(968,1352,-37,37,160,164.5),sp([(1000,163),(1352,163),(1352,176),(1322,186.5),(1000,186.5)],27,37),sp([(1000,163),(1352,163),(1352,176),(1322,186.5),(1000,186.5)],-37,-27),sp(lug,25,37),sp(lug,-37,-25),
        (1,bp(1120,1140,-30,30,164,186)),(1,sp([(1320,170),(1351,170),(1351,192),(1346,199),(1330,199),(1322,188)],14,24)),(1,sp([(1320,170),(1351,170),(1351,192),(1346,199),(1330,199),(1322,188)],-24,-14))])
    part('cradle_pins','mount','steel',[(1,cy(9,-40,40,X(1005),Z(184),16)),(0,cy(6.6,-39,39,X(1207),Z(175),12)),(1,cy(6.2,-29,29,X(1341),Z(190),14)),(0,cy(3,-30.5,30.5,X(1341),Z(190),8)),
        (2,rod((X(985),-30,Z(180)),(X(968),-52,Z(186)),5.5,10)),(2,rod((X(970),-49,Z(185)),(X(905),-74,Z(226)),6.2,10)),(1,'sphere(8,segs=%d,at=(%.1f,-74,%.1f))'%(S(12),X(905),Z(226)))])
    # the frame that carries the fine setting screw
    up=[(1025,206),(1040,206),(1047,197),(1077,197),(1082,206),(1200,205),(1225,191),(1288,190),(1337,212),(1337,226),(1282,226),(1282,240),(1025,240)]
    part('upper_frame','mount','mount',[sp(up,22,34),sp(up,-34,-22),bp(1025,1282,-24,24,212,240),bp(1205,1335,-24,24,206,224),(1,bev(bp(1255,1288,-40,40,214,245),2))])
    part('upper_pins','mount','steel',[(2,cy(11.4,33,38.5,X(1062),Z(203),18)),(2,cy(11.4,-38.5,-33,X(1062),Z(203),18)),(2,cy(5,-37,37,X(1062),Z(190),10)),(2,bp(1046,1078,-22,22,184,208)),(1,cy(10,-46,46,X(1272),Z(229),16)),(1,hexa(X(1272),45,Z(229),'y',1,7.6,6)),(1,hexa(X(1272),-45,Z(229),'y',-1,7.6,6))],[(0,cy(3.6,36,42,X(1062),Z(203),10)),(0,cy(3.6,-42,-36,X(1062),Z(203),10))])
    x=X(1337); ridge=[]
    if L==0:
        for i in range(30): a=math.pi*2*i/30; ridge+=[(x+21.2*math.cos(a),21.2*math.sin(a)),(x+20.2*math.cos(a+math.pi/30),20.2*math.sin(a+math.pi/30))]
    part('setting_screw','mount','steel',[mv('revolve(%s,segs=%d)'%(pts([(0,Z(226)),(19,Z(226)),(20,Z(237)),(20,Z(252)),(18,Z(254)),(0,Z(254))][::-1]),S(24)),x,0,0),cz(6,Z(214),Z(188),x,0,10),(1,cz(15.5,Z(212),Z(205),x,0,18)),(0,'extrude2d(%s,%.2f,%.2f)'%(pts(ccw(ridge)),Z(251.5),Z(239)) if ridge else '')])
    # the lower frame, wide at the rear for the traverse, with its scale
    fan=[(X(1060)-176*math.cos(math.radians(a)),176*math.sin(math.radians(a))) for a in range(28,-29,-7 if L<2 else -14)]
    pl=[(X(988),34),(X(1190),34),(X(1235),52)]+fan+[(X(1235),-52),(X(1190),-34),(X(988),-34)]
    fan2=[(X(1060)-179*math.cos(math.radians(a)),179*math.sin(math.radians(a))) for a in range(28,-29,-7)]; fan3=[(X(1060)-168*math.cos(math.radians(a)),168*math.sin(math.radians(a))) for a in range(-28,29,7)]
    part('lower_frame','mount','mount',['extrude2d(%s,%.2f,%.2f)'%(pts(ccw(pl)),Z(255),Z(242)),bp(988,1215,24,34,244,265),bp(988,1215,-34,-24,244,265),sp([(986,243),(1045,243),(1040,262),(1032,268),(1027,285),(1018,294),(1006,294),(998,287),(986,262)],25,34),sp([(986,243),(1045,243),(1040,262),(1032,268),(1027,285),(1018,294),(1006,294),(998,287),(986,262)],-34,-25),
        (1,cz(13,Z(280),Z(254),X(1060),0,16)),(1,bev(bp(1206,1242,-15,15,252,286),2))])
    part('traverse_scale','mount','steel',[(1,'extrude2d(%s,%.2f,%.2f)'%(pts(ccw(fan2+fan3)),Z(266),Z(248))),(1,hexa(X(1060),0,Z(280),'z',-1,8,6)),(1,hexa(X(1262),0,Z(255),'z',-1,9,14)),(2,cy(10.4,33,37.5,0,PIN,18)),(2,cy(10.4,-37.5,-33,0,PIN,18)),(0,cy(5.4,-40,40,0,PIN,12))])
    if L<3: part('traverse_clamp','mount','mount',[(1,rod((X(1262),-20,Z(268)),(X(1330),-66,Z(276)),4.6,8)),(0,'sphere(6.4,segs=8,at=(%.1f,-66,%.1f))'%(X(1330),Z(276)))])
def arc():
    a=[math.radians(t) for t in range(0,79,6 if L<1 else 13 if L<2 else 26)]
    p=[(-171*math.cos(t),PIN-171*math.sin(t)) for t in a]+[(-153*math.cos(t),PIN-153*math.sin(t)) for t in a[::-1]]
    part('elevating_arc','arc','steel',[side(ccw([(-171,PIN+16)]+p+[(-153,PIN+16)]),-5,5)])

# ============================== the tripod; its tube slopes down to the rear from under the hinge
AXIS=62                                                   # the tube's axis under the hinge
def swivel():
    part('swivel','swivel','mount',[(2,cy(12,-23.5,23.5,0,PIN,18)),bx(-12,12,-23.5,23.5,PIN-20,PIN),(2,cz(26,PIN-24,PIN-17,0,0,24))])
def tripod(g,tilt,length,foot,spread):
    ground=-HEIGHT[g]; T=math.radians(tilt); z0=PIN-AXIS; y_=ASIDE.get(g,0)
    if WANT and g not in WANT: return
    P=' | rot(0,%g,0) | move(0,%g,%g)'%(-tilt,y_,z0); A=' | move(0,%g,0)'%y_
    def at(s,y=0,v=0): return (-s*math.cos(T)-v*math.sin(T),y,z0-s*math.sin(T)+v*math.cos(T))        # a place on the tube in the gun's space
    k=lambda n: n+'_'+g
    part(k('tube'),g,'pod',[lx_([(length+18,0),(length+18,17.6),(546,17.6),(545,21),(258,21),(256,23.6),(-40,23.6),(-42,22),(-42,0)],28),(1,cx(25.4,-563,-536,0,0,28)),bev(bx(-176,-58,-33,33,-29,29),2.5),(1,bx(-170,-106,32,38,-19,17)),
        cy(19,-57,57,-86,0,22),(2,cx(24.6,-length+26,-length+88,0,0,28)),(1,cx(26,-6,30,0,0,24))],
        [(1,bx(-150,-92,-6.4,6.4,8,40)),(1,bx(-158,-104,-6.4,6.4,-40,-8))],place=P)
    part(k('boss'),g,'pod',[mv(cz(25,z0,PIN-24.4,0,0,24),0,0,0)],place=A)
    part(k('tube_bolts'),g,'pod',[(1,cy(10,37,41,-138,0,16)),(0,cx(14,30,46,0,0,16)),(0,cy(5,20,34,-460,-10,8)),(0,'sphere(6,segs=8,at=(-460,34,-10))'),(0,cy(5,20,34,-550,-8,8)),(0,'sphere(6,segs=8,at=(-550,35,-8))'),
        (1,sp_([(-length+80,20),(-length+66,44),(-length+46,48),(-length+30,30),(-length+28,18)],-7,7)),(1,rod((-length+56,-6,40),(-length+92,-16,66),3.6,8)),(0,'sphere(6,segs=8,at=(%g,-16,66))'%(-length+92)),
        (1,cy(9,22,32,-length+58,-4,12)),(1,cy(9,-32,-22,-length+58,-4,12))],[(0,mv(ro(bx(-9,9,39.6,50,-1.4,1.4),0,35,0),-138,0,0))],place=P)
    part(k('name_plate'),g,'plate',[(1,cx(24.3,-54,-12,0,0,28))],[(1,bx(-60,0,-40,40,-40,-9)),(1,bx(-60,0,-40,2,-40,40))],place=P)
    part(k('arc_clamp'),g,'pod',[(1,cy(9,-42,-32,-132,-2,12)),(1,mv(ro(bev(bx(-7,7,-46,-41,-84,8),2),0,-10+tilt if g=='tripod' else 70,0),-132,0,-2))],place=P)
    # the spade
    e=at(length); q=' | rot(0,%g,0) | move(%.2f,%.2f,%.2f)'%(-8 if g=='tripod' else -3,e[0],y_,max(e[2],ground+(30 if g=='tripod' else 24)))
    n=9 if L<2 else 5; R=74
    ar=[(R*math.sin(math.radians(a)),R*math.cos(math.radians(a))-R) for a in [-58+116*i/(n-1) for i in range(n)]]; ar2=[((R-4.5)*math.sin(math.radians(a)),(R-4.5)*math.cos(math.radians(a))-R) for a in [58-116*i/(n-1) for i in range(n)]]
    top=[(22,30),(-20,50),(-60,63),(-112,60),(-150,34),(-158,0)]; top=top+[(x,-y) for x,y in top[-2::-1]]
    part(k('spade'),g,'pod',['yz(%s,-160,24) | intersect(extrude2d(%s,-90,20))'%(pts(ccw(ar+ar2)),pts(ccw(top)))],place=q)
    part(k('spade_tooth'),g,'pod',[yz(ccw([(-52,-14),(52,-14),(47,-48),(24,-70),(-24,-70),(-47,-48)] if g=='tripod' else [(-52,-14),(52,-14),(47,-34),(-47,-34)]),-8,-3)],place=q)
    # the front legs
    hinge=at(86)
    for s_,n in((1,'l'),(-1,'r')):
        top_=(hinge[0],s_*62,hinge[2]); end=(foot,s_*spread,ground+16)
        d=[b-a for a,b in zip(top_,end)]; m=math.sqrt(sum(c*c for c in d)); u=[c/m for c in d]
        al,be=math.degrees(math.asin(u[1])),math.degrees(math.atan2(-u[0],-u[2]))
        Q=' | rot(%.4f,%.4f,0) | move(%.2f,%.2f,%.2f)'%(al,be,top_[0],top_[1]+y_,top_[2])
        j=300                                              # where the inner tube comes out
        part(k('leg_'+n),g,'pod',[cz(17,-j,2,0,0,22),(2,'sphere(20.5,segs=%d)'%S(20)),cz(13.8,-m,-j+4,0,0,18),(1,cz(20.4,-j-4,-j+46,0,0,22)),(1,bx(8,30,-9,9,-j+8,-j+34)),(1,bx(-30,-14,-5,5,-j+12,-j+34))],place=Q)
        part(k('leg_clamp_'+n),g,'pod',[(1,mv(ro('extrude2d(slot2d(92,27,segs=%d)%s,-2,2)'%(S(16),' | cut2d(circle2d(5.5,at=(20,0),segs=8)) | cut2d(circle2d(5.5,at=(-20,0),segs=8))' if L==0 else ''),90,20,0),27,s_*12,-j+20)),(1,cy(5.5,-13,13,26,-j+20,10))],place=Q)
        part(k('hinge_bolt_'+n),g,'steel',[(1,hexa(hinge[0],s_*82,hinge[2],'y',s_,9,7)),(1,cy(13,s_*78 if s_>0 else -83,83 if s_>0 else s_*78,hinge[0],hinge[2],16))],place=A)
        z=ground+3
        part(k('foot_'+n),g,'pod',[mv('revolve(%s,segs=%d)'%(pts([(0,-3),(30,-3),(36,1),(35,3),(24,7),(16,16),(15,30),(0,30)] if L<2 else [(0,-3),(34,-3),(16,16),(0,16)]),S(24)),end[0],end[1],z),(1,mv('revolve(%s,segs=6)'%pts([(0,-24),(1.5,-24),(9,-2),(0,-2)]),end[0],end[1],z))],place=A)
        # the stay from the leg's clamp to the tube's
        lp=[t+c*(j-22) for t,c in zip(top_,u)]; lp[0]-=26; tp=at(length-58,s_*32,-4)
        mid=[a*.72+b*.28 for a,b in zip(lp,tp)]; mid[2]-=14 if g=='tripod' else 0
        ln=[lp,mid,tp] if L<3 else [lp,tp]
        part(k('stay_'+n),g,'pod',[tube(ln,5.4,10),(1,'sphere(7.6,segs=%d,at=(%.1f,%.1f,%.1f))'%(S(10),*lp)),(1,'sphere(7.6,segs=%d,at=(%.1f,%.1f,%.1f))'%(S(10),*tp))],place=A)
def lx_(p,n): return rx([(r,-s) for s,r in p],n)          # turned about the tube: (way down it, radius) from its rear end on
def sp_(p,a,b): return side(ccw(p),a,b)
def column():
    """The mast between the tripod's boss and the swivel, for the standing gunner. Its foot stands where the swivel's does; it is ASIDE."""
    y_=ASIDE['column']; z=PIN-24.4; A=' | move(0,%g,0)'%y_; H=660
    part('mast','column','pod',[mv('revolve(%s,segs=%d)'%(pts([(0,0),(27,0),(27,14),(23,20),(23,360),(27,364),(27,408),(23,412),(19,412),(19,H-22),(27,H-14),(27,H),(0,H)]),S(26)),0,0,z)],place=A)
    part('mast_fittings','column','pod',[(1,bev(bx(-24,24,-34,34,z-8,z+16),3)),(1,cy(6,-40,40,24,z+385,10)),(1,rod((24,38,z+385),(34,44,z+320),4.6,8)),(0,'sphere(6.6,segs=8,at=(34,44,%g))'%(z+320)),(1,cz(29,z+288,z+316,0,0,26))],place=A)
    T=math.radians(TRIPOD[1]); s=455; tail=(-s*math.cos(T),0,PIN-AXIS-s*math.sin(T)+22)
    ends=[((-24,0,z+302),tail,'rear')]
    hx,hz=-86*math.cos(T),PIN-AXIS-86*math.sin(T)
    for s_,n in((1,'l'),(-1,'r')): f=.42; ends.append(((10,s_*24,z+302),(hx+f*(TRIPOD[3]-hx),s_*(62+f*(TRIPOD[4]-62)),hz+f*(16-HEIGHT['tripod']-hz)+10),n))
    for p,q,n in ends: part('mast_stay_'+n,'column','pod',[rod(p,q,6.4,10),(1,'sphere(9,segs=%d,at=(%.1f,%.1f,%.1f))'%(S(12),*q)),(1,'sphere(9,segs=%d,at=(%.1f,%.1f,%.1f))'%(S(12),*p))],place=A)
TRIPOD=('tripod',40,792,150,330)                          # group, slope, length to the spade, the front feet's places
LOW=('low',1.6,640,330,420)
gun(); strip(); mount(); arc(); swivel(); tripod(*TRIPOD); tripod(*LOW); column()
os.makedirs(sys.argv[2],exist_ok=True)
with open(OUT+'.sculta','w',newline='\n') as f: f.write('\n'.join(out)+'\n')
sys.exit(subprocess.call([os.environ.get('SCULTA_EXE') or 'sculta','eval','--scene','--strict','--no-fs','--out',OUT+'.glb',OUT+'.sculta']))
