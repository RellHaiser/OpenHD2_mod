"""The shape of the Japanese Type 92 heavy machine gun on its tripod, for Sculta (https://github.com/wrong-nebula/sculta).

    python tools/type92_source.py LEVEL DIR [GROUP ...]

writes DIR/Type92_LEVEL.sculta and has Sculta (SCULTA_EXE, or `sculta` from the PATH) make DIR/Type92_LEVEL.glb of it, which tools/build_type92.py reads.

LEVEL   0 to 3, the full gun to the plain shapes of `far`. The same description with fewer sides, fewer bevels and without the small parts
GROUP   only these: gun, strip, case (an empty one, thrown out at a shot), swivel (the fork and the elevating gear, all that turns with the gun),
        arc (tilts with it), tripod, post (for the standing gunner, in the wall of a bunker)

Millimetres, x to the muzzle, y to the left, z up. The gun is level, its bore at y = z = 0, and x = 0 is the trunnion that the gun tilts about, a little below the bore.
The side view was measured in a photograph, so the script gives places there in its pixels: X() and Z() turn them into millimetres.
`tripod`, `post` and `case` stand aside, by ASIDE to the left, so that they do not shade the others.
"""
import math,os,subprocess,sys
L=int(sys.argv[1]); OUT=os.path.join(sys.argv[2],'Type92_%d'%L); WANT=sys.argv[3:]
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
MATS={'gun':('GunBlack',(.05,.05,.055),.8,.45),'barrel':('BarrelBlack',(.08,.08,.08),.8,.4),'grip':('GripWood',(.20,.11,.06),0,.6),'mount':('MountPaint',(.16,.17,.13),.3,.6),
 'pod':('TripodPaint',(.16,.17,.13),.3,.6),'steel':('WornSteel',(.22,.20,.18),1,.45),'cover':('CoverBrown',(.12,.09,.07),.8,.45),'inner':('Inside',(.02,.02,.02),.2,.7),
 'strip':('StripSteel',(.30,.25,.14),.8,.45),'brass':('Brass',(.45,.31,.12),1,.35),'copper':('Bullet',(.42,.24,.14),1,.35),'knob':('KnobWood',(.45,.28,.10),0,.6)}
ASIDE={'tripod':6000,'post':3000,'case':-3000}
K=.9686                                                  # millimetres a pixel; the muzzle at 1197, the trunnion at 563, the bore's height at 65.5
def X(p): return (p-563)*K
def Z(q): return (65.5-q)*K
def sp(p,a,b): return side(ccw([(X(x),Z(z)) for x,z in p]),a,b)                              # a shape seen from the side, from y a to b
def sm(p,a,b): return side(ccw(p),a,b)                                                       # the same in millimetres
def bp(p,q,a,b,t,u): return bx(X(p),X(q),a,b,Z(u),Z(t))                                      # a block: pixels behind and ahead, y, pixels above and below
def lx(p,n,z=0,y=0): return mv(rx([(r,X(x)) for x,r in p],n),0,y,z)                          # turned: (pixel, radius) from the rear on
def rr(p,q,t,u,r,a,b):                                                                      # a rounded recess or pad on a side
    if L: return bp(p,q,a,b,t,u)
    return 'side(rect2d(%.2f,%.2f,at=(%.2f,%.2f),r=%g,segs=3),%g,%g)'%((q-p)*K,(u-t)*K,(X(p)+X(q))/2,(Z(t)+Z(u))/2,r,a,b)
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

PITCH=12.7                                               # of the rounds on the strip
PIN=Z(70)                                                # the trunnion
SIGHT=(-46,52)                                           # the line of sight: y, z. Both sights stand on the gun's right
GAS=Z(112)
GROUND={'tripod':-954,'post':-1442}                      # below the bore

# ============================== the gun
def fin(i):
    n=[12,7,5,4][L]
    if i<8:                                              # beside the trunnion the sides are flat
        a=math.degrees(math.acos(27/43)); return arcp(43,a,180-a,max(n//2,3))+[(-27,-35.5),(-25,-38),(25,-38),(27,-35.5)]
    top=arcp(43,-32,212,n)
    if i<11: return top+[(-25,-36),(-20,Z(112)),(20,Z(112)),(25,-36)]
    return top+[(-24,-36.5)]+arcp(19.5,175,365,max(n//2,3),0,GAS)+[(24,-36.5)]
def gun():
    ribs=[]
    for i in range(22):
        p=968+9.68*i; ribs+=[(p,12.8),(p+3.2,15.3),(p+6.4,15.3)] if L==0 else []
    part('barrel','gun','barrel',[lx([(900,0),(900,12.6)]+(ribs or [(968,14.4)])+[(1181,14.4),(1192,14.4),(1196,12.6),(1197.5,10),(1197.5,5.4),(1194,3.9),(1150,3.9),(1150,0)],20)],
        [(0,bx(X(1191),X(1199),-1.3,1.3,-16,16)),(0,bx(X(1191),X(1199),-16,16,-1.3,1.3))])
    part('barrel_nut','gun','gun',[(1,'cyl(15.4,%.2f,segs=6,axis="x",at=(%.2f,0,0))'%(8*K,X(964)))])
    top=arcp(24.7,0,180,[12,8,5,4][L])
    part('casing','gun','gun',[lx([(600,0),(600,24.7),(896,24.7),(899,28),(955,28),(961,21.5),(966,17.5),(966,0)] if L<3 else [(600,0),(600,38),(868,38),(868,28),(966,26),(966,0)],30),
        yz(ccw(top+[(-24.7,-38),(24.7,-38)]),X(480),X(622)),(0,'yz(%s,%.2f,%.2f)'%(pts(gearp(24,27.6,29.3)),X(905),X(953)))])
    if L<3:
        e=[]
        for i in range(25):
            p=515.5+14.46*i; e.append('extrude2d(%s,%.2f,%.2f%s) | rot(90,0,90)'%(pts(ccw(fin(i))),X(p)-1.7,X(p)+1.7,''))
        for i in range(0,25,5): part('fins_%d'%i,'gun','gun',['(%s)'%x for x in e[i:i+5]])
    part('trunnion_pad','gun','gun',[(2,x) for s in(1,-1) for x in(sp([(545.5,49),(549,46),(555,49),(562,42),(569,49),(575,46),(578.5,49),(578.5,89),(545.5,89)],*yy(s,22,31)),)]+[(1,cy(13,-33.5,33.5,0,PIN,18))])
    # the gas block, the piston's rod, the cylinder with its regulator
    part('gas_block','gun','gun',[yz(ccw([(-20,-37),(-20,Z(114)),(-17.5,Z(116)),(-16.5,-55),(-11,Z(129)),(11,Z(129)),(16.5,-55),(17.5,Z(116)),(20,Z(114)),(20,-37)]),X(474),X(622)),(1,cx(6.5,X(615),X(629),0,Z(117),14))])
    part('gas_rod','gun','steel',[(2,cx(4.6,X(618),X(690),0,Z(115),12))])
    part('gas_cylinder','gun','gun',[lx([(668,0),(668,10.7),(909,10.7),(912,13.2),(966,13.2),(967.5,12.2),(969,13.2),(973,13.2),(975,11.5),(975,0)] if L<2 else [(622,0),(622,10.7),(909,10.7),(911,13.2),(974,13.2),(974,0)],22,GAS),(1,bx(X(970),X(983),-5,5,GAS-5,GAS+5)),(1,cz(6.4,Z(137.5),Z(128),X(792),0,12)),(1,bp(814,838,-6,6,126,134)),
        (1,cx(4.4,X(866),X(890),30,-8,10)),(1,bp(866,872,10,34,58,88)),(1,cx(6.6,X(882),X(900),31.5,-9,12))],[(0,cx(3,X(980),X(985),0,GAS,8))])
    y_,z_=SIGHT
    if L<3: part('front_sight','gun','gun',[(2,bx(X(866),X(881),y_-6,-12,13,30)),(2,bx(X(867),X(881),y_-14,y_+15,24,33.5)),bev(bx(X(864),X(893),y_-16,y_+16,31.5,35.5),.8),
        yz(ccw([(y_-2.6,35),(y_+2.6,35),(y_+1.6,44),(y_+.75,z_),(y_-.75,z_),(y_-1.6,44)]),X(876),X(885))])
    if L<3:
        ear=[(X(866),35),(X(865),50),(X(868),57),(X(874),59.5),(X(884),58),(X(891),51),(X(893),42),(X(893),35)] if L<2 else [(X(866),35),(X(866),58),(X(886),58),(X(893),35)]
        hole=[(X(871),40),(X(870.5),50),(X(873),54.5),(X(882),53.5),(X(887),48.5),(X(888),40)]
        part('front_sight_ears','gun','gun',[sm(ear,y_+s*13.4-2.4,y_+s*13.4+2.4) for s in(1,-1)],[(1,sm(hole,y_-20,y_+20))])
    # the ring that joins barrel and receiver
    part('breech_ring','gun','gun',[lx([(464,0),(464,43.5),(467,45.5),(480,45.5),(482,43.5),(482,0)],26)]+[(1,cx(5.6,X(480),X(486),s*31,30,12)) for s in(1,-1)]+[(1,cx(4.6,X(480),X(486),s*39,-3,10)) for s in(1,-1)])
    # ---- the feed's housing, its rounded cover to the left, and the lid
    cowl=arcp(33,0,90,[8,5,3,2][L],15,15)
    part('feed_housing','gun','gun',[yz(ccw(arcp(29.5,0,90,[8,5,3,2][L],15,15)+[(-36,44.5),(-39,41),(-41,30),(-41,Z(111)),(41,Z(111)),(41,-12),(44.5,-9)]),X(352),X(468)),yz(ccw([(-34,-72),(34,-72),(34,-40),(-34,-40)]),X(352),X(474)),(1,sp([(352,20),(359,20),(359,120),(352,120)],-43,-40))],
        [(2,bx(X(362),X(456),-90,90,-40,-16.5)),(1,rr(362,460,46,97,3,-60,-37.5)),(1,bx(X(362),X(456),36,60,-41,-15))])
    part('feed_cover','gun','cover',[yz(ccw(cowl+[(-37,48),(-40.5,44),(-40.5,33),(15,33),(15,-9.5),(48,-9.5)]),X(357),X(464)),(2,bev(bp(318,362,-37,26,16.8,31),1.5)),(1,sp([(316,24),(319,22),(319,29),(316,28)],-30,20)),(0,cy(4.4,-42.4,-39,X(457),Z(25),12)),(0,bx(X(357),X(464),47,49.4,-9.5,-5))])
    part('oil_cap','gun','gun',[(2,cz(9.8,48,Z(9),X(399),6,20)),(1,cz(7.4,Z(10),Z(8),X(399),6,16)),(1,cz(9.8,Z(8.6),Z(4),X(399),6,20)),(0,cz(8,Z(4.4),Z(3),X(399),6,16)),(0,tube([(X(406),6,Z(9)),(X(414),6,Z(8)),(X(420),6,Z(11)),(X(421),6,48)],1.5,6))])
    hinge=(-43,Z(39)); d=math.radians(52); end=(hinge[0]-56*math.sin(d),hinge[1]-56*math.cos(d)); f=(math.cos(d)*2,-math.sin(d)*2)
    part('flap_hinges','gun','gun',[(1,cx(5.4,X(a),X(b),*hinge,12)) for a,b in((360,369.6),(370.4,386),(386.8,396),(423,432),(432.8,449),(449.8,460))]+[(1,bx(X(362),X(394),-42,-36,Z(56),Z(33))),(1,bx(X(425),X(458),-42,-36,Z(56),Z(33)))])
    plate=[(hinge[0]-f[0],hinge[1]-f[1]),(hinge[0]+f[0],hinge[1]+f[1]),(end[0]+f[0],end[1]+f[1]),(end[0]-3,end[1]-7),(end[0]-6,end[1]-6),(end[0]-f[0],end[1]-f[1])]
    part('strip_flap','gun','cover',[yz(ccw(plate),X(363),X(458))],[(1,bx(X(396),X(423),-52,-30,16,40))])      # opened by the strip on its way out
    part('strip_roller','gun','gun',[cx(9.6,X(372),X(478),57,-52,12),(1,cx(11,X(388),X(446),57,-52,12)),(1,cx(6,X(369),X(481),57,-52,10)),(2,bx(X(455),X(463),30,60,-60,-41)),(2,bx(X(374),X(382),30,60,-60,-41)),(1,bx(X(366),X(470),33,50,-46.5,-41.5))])
    # ---- the receiver: one section all along, with the grooves and ribs of its sides
    half=[(19,33),(27,31),(32,25),(33,18),(33,-71.5)] if L<2 else [(24,33),(33,24),(33,-71.5)]
    rec=[yz(ccw(half+[(-y,z) for y,z in half[::-1]]),X(48),X(354))]
    cut=[sp([(40,20),(77,20),(77,31.4),(67,34),(57,41),(51,50),(48.6,62),(48,80),(40,80)],-60,60)]
    for s in(1,-1):
        rec+=[(1,bp(282,358,*yy(s,30,35.4),42,85)),(1,rr(280,338,59,82,2,*yy(s,30,38))),(1,bp(168,474,*yy(s,28,36.2),112,139)),(1,cx(6,X(100),X(274),s*31.5,Z(94),12)),(0,ball(6,X(274),s*31.5,Z(94),12)),(2,bp(48,172,*yy(s,28,35),110,146))]
        cut+=[(1,rr(118,272,47,67,3,*yy(s,31.4,50))),(0,bp(118,278,*yy(s,31.6,50),80.5,86)),(0,bp(118,278,*yy(s,31.6,50),101.5,109)),(0,bp(170,470,*yy(s,34.9,50),131.5,134)),(0,bp(170,470,*yy(s,34.9,50),114,116.5))]
    part('receiver','gun','gun',rec,cut)
    part('receiver_floor','gun','gun',[sp([(48,138),(124,138),(122,153),(113,174),(80,174),(72,160),(48,153)],-27,27),(2,bp(118,172,-27,27,138,147)),(2,cz(15.4,Z(177),Z(144),X(156),0,18)),(0,cy(3,-17,17,X(153),Z(168),8)),(0,cz(4,Z(185),Z(172),X(96),-12,8)),
        (2,bp(372,423,-17,17,137,144)),(1,sp([(387,143),(412,143),(412,163),(407,170),(392,170),(387,163)],-9,9)),(1,cy(7.6,-14.5,14.5,X(399),Z(158),14)),(0,cy(5,-18.4,-14,X(399),Z(158),10)),(0,tube([(X(396),-17,Z(156)),(X(371),-17,Z(158)),(X(369),-17,Z(159)),(X(371),-17,Z(161)),(X(396),-17,Z(160))],1.3,6))],[(0,cz(11.5,Z(180),Z(168),X(156),0,16))])
    part('top_plate','gun','gun',[bev(bp(106,250,-24,24,24.5,34),1),(1,bp(104,251,-26,26,22.8,24.8)),(0,bp(249,268,-7,7,26.2,27.6)),(1,cy(4.4,-31,31,X(212),Z(29),10))]+[(0,cz(3,Z(23),Z(21.6),X(p),s*19,8)) for p in(114,178,240) for s in(1,-1)],[(0,bp(196,212,-5,5,20,24.4))])
    part('slide_bars','gun','gun',[(1,bp(230,292,-38.6,-34,118.5,130)),(1,bp(293,361,-39.6,-34,117,132)),(0,cy(3.8,-41.4,-38,X(307),Z(125),10)),(0,cy(3.8,-41.4,-38,X(342),Z(125),10)),(1,bp(362,397,-37.6,-34,118.5,130)),(1,bp(400,474,-38.4,-34,120,130))])
    part('charging_handle','gun','steel',[cz(5.6,Z(135),Z(41),X(321.5),-49,14),(1,ball(5.6,X(321.5),-49,Z(41),14)),(2,bp(314,329,-49.5,-36,121,134))])
    # ---- the block on the left for the telescope, the rear end, the trigger
    part('scope_block','gun','gun',[(2,bev(bx(-515,-457,31,41.5,-67,-32),1.5)),(1,cy(7.6,41,45,-505,-48,14)),(1,cy(7.6,41,45,-470,-48,14)),(0,bx(-505,-470,41,43.4,-50.5,-45.5))],[(0,cy(2.6,44,46,-505,-48,8)),(0,cy(2.6,44,46,-470,-48,8))])
    ear=[(76,82),(31,82),(22,87.5),(18.4,98),(22,109),(31,116),(76,116)] if L<2 else [(76,82),(24,82),(18.4,98),(24,116),(76,116)]
    part('rear_end','gun','gun',[sp(ear,-36.5,-27),sp(ear,27,35)]+[(2,sp([(26,88),(50,84),(50,150),(28,150),(22,132)],-28,28)),(1,cy(8.4,-38.5,37,X(37),Z(98),16)),(1,bp(40,56,-34,34,118,136))])
    part('trigger','gun','steel',[(2,cx(12.4,X(5),X(9),0,Z(151),18)),(1,cx(4.6,X(8),X(30),0,Z(151),10)),(1,bp(16,21,-8,8,126,160)),(0,cx(9,X(3.6),X(6),0,Z(151),14))])
    part('grip_forks','gun','gun',[bx(X(21),X(53),-58,58,Z(152),Z(139))]+[x for s in(1,-1) for x in((1,bx(X(21),X(28),*yy(s,38,57),Z(167),Z(148))),(1,bx(X(43),X(51),*yy(s,38,57),Z(167),Z(148))),(1,cx(5.2,X(18),X(54),s*48,Z(159),12)))])
    # the grips, hung on the forks and spread a little: a section that widens to the front below
    def oval(a,b,y,n): return [(x0+(b-a)/2*abs(math.cos(t))**.75*(1 if math.cos(t)>0 else -1)+(a+b)/2,y*abs(math.sin(t))**.75*(1 if math.sin(t)>0 else -1)) for t in [2*math.pi*(i+.5)/n for i in range(n)]]
    x0,n=X(37),[16,12,8,6][L]
    lay=[(0,-14,12,9.5),(-5,-17,15,11.5),(-30,-17.5,15,12),(-58,-18,15,12.4),(-80,-18.5,18,13),(-96,-19,22.5,13.6),(-105,-18,22.5,13),(-109,-14,18,10)] if L<2 else [(30 if L==3 else 0,-16,14,11),(-58,-18,15,12.4),(-96,-19,22.5,13.6),(-109,-14,18,10)]
    for nme,s in(('l',1),('r',-1)):
        w('_g = loft([%s])'%','.join('(%g,%s)'%(z,pts(oval(a,b,y,n))) for z,a,b,y in lay[::-1]))
        part('grip_'+nme,'gun','grip',['(_g | move(%.2f,0,0) | rot(%g,0,0) | move(%.2f,%g,%.2f))'%(-X(37),s*14,X(37),s*50,Z(172))])
        part('grip_tang_'+nme,'gun','steel',[(1,mv(ro(bx(X(30),X(41),-5,5,-8,20),s*14,0,0),0,s*50,Z(172)))])
    # ---- the rear sight: a peep on a post that a knob below screws up and down
    x=X(86)
    part('sight_tube','gun','gun',[cz(10.6,Z(158),Z(94),x,y_,18),cz(11.7,Z(95),Z(42),x,y_,18),(1,bp(69,117,-40,-31,43,70)),(1,bp(68,74,-47,-33,45,69)),(1,bp(98,104,-47,-33,45,69)),(2,cz(12,Z(163),Z(157),x,y_,16)),(1,bp(76,112,-44,-24,140,158))])
    part('sight_knob','gun','steel',[(2,mv('extrude2d(%s,%.2f,%.2f)'%(pts(gearp(18,16.2,17.6)) if L==0 else 'circle2d(17,segs=%d)'%S(20),Z(174.5),Z(163)),x,y_,0)),(0,cz(14,Z(178),Z(174),x,y_,18))])
    part('sight_post','gun','steel',[bx(x-6,x+6,y_-6,y_+6,Z(44),41)])
    ring=arcp(4.6,-40,220,10,y_,z_)
    part('sight_peep','gun','gun',[(2,bev(bx(x-12,x+13,y_-12.5,y_+12.5,38,44),1)),(1,cy(3.4,y_-17,y_+17,x-8,42.5,10)),(1,yz(ccw(ring+[(y_-3.6,43),(y_+3.6,43)]),x+4,x+6)),(0,bx(x+1,x+9,y_-6,y_+6,43,45.4))],[(1,cx(2.7,x,x+10,y_,z_,12))])

# ============================== the strip: rounds on it to the left, emptied to the right; and a case on its way out
ROUNDS=list(range(0,22)); EMPTY=list(range(-8,0))
def case(z,b,open_,n=12):
    p=[(b,0),(b,6.1),(b+1.4,6.1),(b+2.6,5.3),(b+44,5.5),(b+49,4.35),(b+58,4.3)] if L==0 else [(b,0),(b,6.1),(b+44,5.5),(b+49,4.3),(b+58,4.3)] if L==1 else [(b,0),(b,6),(b+46,5.2),(b+58,4)]
    return p+([(b+58,3.7),(b+46,3.7),(b+46,0)] if open_ and L<2 else [(b+58,0)])
FIRST=-188.0                                             # where the rounds' bases are
def strip():
    z=-33.2; y0,y1=-8.6*PITCH,21.6*PITCH
    part('strip_plate','strip','strip',[bx(FIRST+3,FIRST+62,y0,y1,z-1,z)]+[(0,bx(FIRST+a,FIRST+a+2,y0,y1,z-1,z+1.6)) for a in(3,60)])
    if L<1: part('strip_clips','strip','strip',[bx(FIRST+a,FIRST+a+6,PITCH*i+s*5.6-.5,PITCH*i+s*5.6+.5,z-.5,z+5.5) for i in EMPTY for a in(14,40) for s in(1,)])
    c=z+6.2; b=FIRST
    bullet=[(b+57,0),(b+57,3.95),(b+64,3.8),(b+73,2.5),(b+80,0)] if L==0 else [(b+57,0),(b+57,3.9),(b+68,3.4),(b+80,0)] if L==1 else [(b+57,0),(b+57,3.8),(b+80,.4),(b+80,0)]
    for i in ROUNDS: part('round_%d'%i,'strip','brass',[mv(rx([(r,x) for x,r in case(0,b,False)],9),0,PITCH*i,c)]); part('bullet_%d'%i,'strip','copper',[mv(rx([(r,x) for x,r in bullet],8),0,PITCH*i,c)])
    if L<3: part('case_out','case','brass',[mv(rx([(r,x) for x,r in case(0,b,True)],12),0,0,0)],(),' | move(0,%g,0)'%ASIDE['case'])

# ============================== what turns with the gun: the fork on its collar, and the gear that lifts the breech
def swivel():
    n=[10,7,5,4][L]
    arm=[(26,-94),(25,-60)]+arcp(23.5,0,180,n,0,PIN)+[(-22,-50),(-27,-85),(-39,-111),(-60,-125),(-72,-131),(-72,-140),(-40,-126),(-26,-112),(26,-112)]
    part('fork','swivel','mount',[sm(arm,34.5,48),sm(arm,-48,-34.5),bx(-26,26,-47,47,-112,-93.5),cz(33,-139,-111,0,0,28),(1,cz(34.4,-122,-115,0,0,28)),]+[(1,yz(ccw([(s*36,-95),(s*36,-66),(s*33,-78),(s*26,-88),(s*14,-93.5),(s*14,-95)]),-22,22)) for s in(1,-1)]
        +[(1,sm(p,*yy(s,46,55))) for s in(1,-1) for p in(band([(-13,-30),(5,-100)],5),band([(-1,-27),(17,-97)],5))]+[(1,bx(-19,24,*yy(s,46.5,50),-106,-26)) for s in(1,-1)],
        [(0,bx(-30,30,*yy(s,46.4,60),-17,-15.6)) for s in(1,-1)])
    part('fork_pins','swivel','steel',[(2,cy(10.4,*yy(s,33,50.5),0,PIN,18)) for s in(1,-1)]+[(1,cx(5,18,31,s*41,-24,10)) for s in(1,-1)]+[(1,sm([(22,-14),(33,-20),(36,-27),(31,-29),(24,-24)],s*41-4,s*41+4)) for s in(1,-1)]+[(1,hexa(0,s*32,-127,'y',s,6,5)) for s in(1,-1)])
    cheek=[(-24,-112),(-62,-119),(-150,-170),(-173,-189),(-173,-216),(-122,-227),(-62,-196),(-24,-142)]
    part('gear_housing','swivel','mount',[sm(cheek,19,33),sm(cheek,-33,-19),bx(-168,-66,-20,20,-212,-196),(2,bx(-173,-163,-32.8,32.8,-216,-190)),(1,sm(band([(-56,-150),(-120,-216)],8),-36.5,-32)),(1,sm(band([(-56,-150),(-120,-216)],8),32,36.5))])
    part('housing_screws','swivel','steel',[(0,cy(4,*yy(s,32,35),x,z,8)) for s in(1,-1) for x,z in((-52,-128),(-92,-150),(-156,-184))])
    cup=[(0,28),(34,28),(35,29.4),(76,29.4),(78,28),(78,26),(38,26),(38,0)] if L<2 else [(0,28),(78,28),(78,25),(50,25),(50,0)]
    part('elevating_drum','swivel','gun',[(2,mv('revolve(%s,segs=%d) | rot(-90,0,0)'%(pts([(0,0)]+[(r,y) for y,r in cup]),S(24)),-106,26,-184)),(1,cy(7,55,74,-106,-184,10)),(0,'(%s | move(-106,0,-184))'%('extrude2d(%s,-77,-62) | rot(90,0,0)'%pts(gearp(18,28.8,30.2))))])
    part('drum_lever','swivel','steel',[(1,tube([(-120,48,-174),(-140,52,-172),(-164,56,-176),(-188,60,-188),(-206,62,-204)],5,8)),(1,ball(8,-208,62,-205,12))])
    part('traverse_screw','swivel','steel',[(2,bx(-196,-168,-20,20,-234,-207)),(1,cx(12,-206,-194,8,-219,16)),(1,mv(ro(bx(-4,4,-8,8,-62,6),0,-14,0),-210,10,-219)),(1,ball(9,-196,10,-279,12))])
    part('traverse_arc','swivel','mount',[(2,'extrude2d(%s,-139,-130)'%pts(ccw([(-66*math.cos(math.radians(a)),66*math.sin(math.radians(a))) for a in range(-60,61,12)]+[(-20,28),(-20,-28)])))])
    if L==0:                                             # the chain of the trunnion's pin
        p=[(27,52,-32),(28,53,-46),(27,52.5,-60),(28,53,-74)]
        part('pin_chain','swivel','steel',['(torus(5,1.3,segs=7,rings=4) | scale(1,1.7,1) | rot(%g,0,0) | rot(0,0,%g) | move(%g,%g,%g))'%(90,0 if i%2 else 90,*q) for i,q in enumerate(p)])
def arc():
    r=182.0; a=[math.radians(t) for t in range(28,64,[5,7,11,17][L])]
    part('elevating_arc','arc','steel',[sm([(-(r-7)*math.cos(t),PIN-(r-7)*math.sin(t)) for t in a]+[(-(r+7)*math.cos(t),PIN-(r+7)*math.sin(t)) for t in a[::-1]],-5.5,5.5),(1,cy(12,-6.5,6.5,X(399),Z(158),16))])

# ============================== the tripod
TOP=-328                                                  # the head's upper edge; the column stands out of it
def leg(g,name,top_,end,A,r=20.5):
    d=[b-a for a,b in zip(top_,end)]; m=math.sqrt(sum(c*c for c in d)); u=[c/m for c in d]
    al,be=math.degrees(math.asin(u[1])),math.degrees(math.atan2(-u[0],-u[2]))
    Q=' | rot(%.4f,%.4f,0) | move(%.2f,%.2f,%.2f)'%(al,be,top_[0],top_[1]+ASIDE[g],top_[2])
    part('leg_'+name,g,'pod',[cz(r,-m+20,-20 if L<3 else 30,0,0,22),(2,cz(r+4.4,-86,-4,0,0,22)),(2,cz(r+4.4,-m-2,-m+76,0,0,22)),(1,cz(r+5.6,-86,-81,0,0,18)),(1,cz(r+5.6,-m+71,-m+76,0,0,18))],place=Q)
    part('leg_rivets_'+name,g,'pod',[(0,ball(4.6,(r+3)*math.cos(t),(r+3)*math.sin(t),z,7)) for z in(-68,-m+58) for t in(.5,2.6)],place=Q)
def tripod():
    g='tripod'; A=' | move(0,%g,0)'%ASIDE[g]; ground=GROUND[g]
    if WANT and g not in WANT: return
    part('column',g,'steel',[cz(23.5,-486,-112,0,0,26)],[(1,bx(-4,4,-30,-19,-318,-150)),(1,bx(-4,4,19,30,-318,-150))],place=A)
    z0,z1=TOP-4,-146; n=15; t=(z1-z0)/n; teeth=[(20,z0)]
    if L==0:
        for i in range(n): teeth+=[(24.5,z0+t*i),(28.5,z0+t*(i+.25)),(28.5,z0+t*(i+.6)),(24.5,z0+t*(i+.85))]
    else: teeth+=[(27,z0),(27,z1)]
    part('column_rack',g,'steel',[(1,sm(teeth+[(24.5,z1),(20,z1)] if L==0 else teeth+[(20,z1)],-7,7))],place=A)
    part('head',g,'pod',[cz(34,-440,TOP,0,0,28),(2,cz(37,TOP-3,TOP+9,0,0,28)),bev(bx(16,76,-32,30,-392,-337),4,'top_rim'),bev(bx(-104,-14,-30,30,-436,-352),5,'top_rim'),(1,cz(36,-440,-428,0,0,28)),(1,bx(-6,14,-46,-28,-368,-342))],[(1,cz(27,TOP-2,TOP+20,0,0,24))],place=A)
    part('head_bolts',g,'pod',[(1,cy(8.4,-34,34,-66,-372,14)),(1,cy(8.4,-34,34,-66,-416,14)),(1,cy(7,-36,34,50,-352,12)),(1,cx(8,70,80,10,-366,12)),(0,cy(4,-33,33,28,-382,8))],place=A)
    # the handwheel that raises the column, and the lever that clamps it
    x,y,z=106,-26,-352
    part('handwheel',g,'pod',[(2,mv(ro('torus(54,5.2,segs=%d,rings=%d)'%(S(24),[6,5,4,4][L]),0,90,0),x,y,z)),(2,cx(8,66,112,y,z,12)),(1,cx(12,98,114,y,z,14))]+[(1,rod((x-2,y,z),(x,y+53*math.sin(a),z+53*math.cos(a)),4.4,7)) for a in(.5,2.6,4.7)],place=A)
    a=2.6; part('handwheel_knob',g,'knob',[(1,mv(rx([(0,104),(5,104),(5.4,110),(8.6,118),(9.6,134),(8,146),(4,151),(0,152)],12),0,y+53*math.sin(a),z+53*math.cos(a)))],place=A)
    part('clamp_lever',g,'steel',[(1,cy(6,-80,-32,-2,-402,12)),(1,ball(10,-2,-80,-402,12)),(1,cx(4.6,-32,52,-80,-402,8)),(1,ball(6.4,-32,-80,-402,10)),(1,ball(6.4,52,-80,-402,10))],place=A)
    part('clamp_left',g,'steel',[(1,cy(6,30,46,-30,-398,10)),(1,mv(ro(bev(bx(-7,7,44,49,-46,8),2),0,24,0),-30,0,-398))],place=A)
    # the legs: one to the rear, two to the front, their feet with the sockets for the carrying poles
    s=math.radians(43); top_=(-72,0,-394); end=(top_[0]-(top_[2]-ground-44)/math.tan(s),0,ground+44)
    leg(g,'rear',top_,end,A); part('leg_joint_rear',g,'pod',[(2,ball(27,*top_,20))],place=A)
    e=end[0]; oval=[(e+34,40),(e+10,56),(e-70,56),(e-104,34),(e-112,0)]
    oval=oval+[(a,-b) for a,b in oval[-2::-1]]
    part('spade',g,'pod',[bev('extrude2d(%s,%.2f,%.2f)'%(pts(ccw(oval)),ground+1,ground+9),2.5,'top_rim'),bev(bx(e-78,e-18,-31,31,ground+6,ground+58),5),(2,sm([(e-22,ground+6),(e+46,ground+6),(e+30,ground+62),(e-22,ground+62)],-25,25)),(1,cz(15,ground+56,ground+63,e-50,0,14)),(0,cz(8,ground+62,ground+65,e-50,0,10)),(1,cy(9,-36,36,e-6,ground+34,12))],place=A)
    part('spade_tooth',g,'pod',[(2,yz(ccw([(-30,ground+2),(30,ground+2),(10,ground-42),(-10,ground-42)]),e-66,e-56))],place=A)
    for nme,sd in(('l',1),('r',-1)):
        az=math.radians(57); co,si=math.cos(az),sd*math.sin(az); s=math.radians(56); drop=402+ground+46; ln=-drop/math.tan(s)
        top_=(46*co,46*si,-402); end=(top_[0]+ln*co,top_[1]+ln*si,ground+46)
        leg(g,nme,top_,end,A)
        deg=math.degrees(az)*sd
        part('leg_joint_'+nme,g,'pod',[(2,'(%s | rot(0,0,%.2f))'%(bev(bx(18,50,-21,21,-420,-366),4),deg)),(2,ball(26,*top_,20)),(1,'(%s | rot(0,0,%.2f))'%(cy(10,-28,28,48,-384,14),deg))],place=A)
        fx,fy=end[0]+18*co,end[1]+18*si; m=[14,10,7,6][L]
        def el(a,b,dx): return [(dx+a*math.cos(2*math.pi*i/m),b*math.sin(2*math.pi*i/m)) for i in range(m)]
        w('_f = loft([%s]) | rot(0,0,%.2f) | move(%.2f,%.2f,%.2f)'%(','.join('(%g,%s)'%(z,pts(el(a,b,dx))) for z,a,b,dx in((0,60,39,4),(5,62,41,4),(9,58,37,3),(20,40,30,-4),(44,33,27,-8),(62,28,24,-6))),deg,fx,fy,ground+1))
        c=(fx+10,fy+4*si,ground+76)
        part('foot_'+nme,g,'pod',['_f',cx(29.5,c[0]-66,c[0]+66,c[1],c[2],24)],[(2,cx(25.5,c[0]-80,c[0]+80,c[1],c[2],24)),(0,bx(c[0]+42,c[0]+52,c[1]-34,c[1]+34,c[2]+12,c[2]+40)),(0,bx(c[0]+42,c[0]+80,c[1]-6,c[1]+6,c[2]+12,c[2]+40))],place=A)
def post():
    """For the standing gunner: a pillar in the wall under the opening, from the fork's collar to the ground."""
    g='post'; A=' | move(0,%g,0)'%ASIDE[g]; ground=GROUND[g]
    part('pillar',g,'pod',[mv('revolve(%s,segs=%d)'%(pts([(0,ground),(86,ground),(86,ground+10),(84,ground+12),(38,ground+12),(33,ground+18),(33,-640),(37,-636),(37,-606),(33,-602),(24,-602),(24,-112),(0,-112)] if L<3 else [(0,ground),(80,ground),(80,ground+12),(31,ground+12),(31,-602),(24,-602),(24,-112),(0,-112)]),S(26)),0,0,0)],place=A)
    part('pillar_fittings',g,'pod',[(1,cy(6.4,-46,46,0,-621,12)),(1,rod((0,46,-621),(-4,52,-674),4.8,8)),(1,ball(7,-4,52,-676,10))]+[(1,hexa(66*math.cos(a),66*math.sin(a),ground+12,'z',1,8,7)) for a in(.785,2.356,3.927,5.498)],place=A)
gun(); strip(); swivel(); arc(); tripod(); post()
os.makedirs(sys.argv[2],exist_ok=True)
with open(OUT+'.sculta','w',newline='\n') as f: f.write('\n'.join(out)+'\n')
sys.exit(subprocess.call([os.environ.get('SCULTA_EXE') or 'sculta','eval','--scene','--strict','--no-fs','--out',OUT+'.glb',OUT+'.sculta']))
