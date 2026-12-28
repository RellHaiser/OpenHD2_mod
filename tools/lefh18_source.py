"""The shape of the 10.5 cm leFH 18/40, for Sculta (https://github.com/wrong-nebula/sculta).

    python tools/lefh18_source.py LEVEL DIR [GROUP ...]

writes DIR/LeFH18_LEVEL.sculta and has Sculta (SCULTA_EXE, or `sculta` from the PATH) make DIR/LeFH18_LEVEL.glb of it, which tools/build_lefh18.py reads.

LEVEL   0 to 3, the full gun to the plain shapes of `far`. The same description with fewer sides, fewer bevels and without the small parts
GROUP   only these: barrel, cradle, upper, shield, lower, wheel, trail_l, trail_r

Millimetres, x to the muzzle from the axle, y to the left, z up from the ground, the gun level. The real gun has the PaK 40's lower carriage on larger wheels,
and so has this one: those parts are tools/pak40_source.py's, UP higher.
"""
import math,os,subprocess,sys
L=int(sys.argv[1]); OUT=os.path.join(sys.argv[2],'LeFH18_%d'%L); WANT=sys.argv[3:]
out=[]; w=out.append
def S(n):                       # segments of a round of n at this level
    return max([n,round(n*.62),round(n*.36),round(n*.22)][L],[8,6,5,4][L])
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
HEAD=len(out)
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
def hexb(x,y,z,ax,s=1,r=9,h=7,at=0):          # a bolt head on a face, along ax (x y z), to the side s
    f={'x':'cyl(%g,%g,segs=6,axis="x",at=(%g,%g,%g))'%(r,h,x+s*h/2-s,y,z),'y':'cyl(%g,%g,segs=6,axis="y",at=(%g,%g,%g))'%(r,h,x,y+s*h/2-s,z),'z':'cyl(%g,%g,segs=6,at=(%g,%g,%g))'%(r,h,x,y,z+s*h/2-s)}[ax]
    return (at,Small(f))
def rivet(x,y,z,ax,s=1,r=6,h=3.5):
    p=[(0,h),(r*.55,h*.8),(r,0),(r,-2),(0,-2)]
    e='revolve(%s,segs=6)'%pts(p[::-1])
    e=e+{'x':' | rot(0,%d,0)'%(90*s),'y':' | rot(%d,0,0)'%(-90*s),'z':''}[ax]
    return (0,Small(mv(e,x,y,z)))
B=1240                                                   # the bore's height
TX=-420                                                  # the trunnions
UP=120                                                   # how much higher than on the PaK 40 the axle and the lower carriage are
R=550                                                    # the wheels'
RAIL=B-150                                               # the top of the cradle, on which the barrel runs back
def X(rel): return TX+rel
def arch(cx_,cz_,r,a0,a1,n): return [(cx_+r*math.cos(math.radians(a0+(a1-a0)*i/n)),cz_+r*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
# ============================== barrel, recoiling
if 1:
    r=[(X(-190),0),(X(-190),102),(X(-150),102),(X(-140),98),(838,96),(842,92),(860,88),(866,85),(1700,79.5),(1702,84),(1708,86),(1752,86),(1758,84),(1758,78),(1970,78),(1970,52.5),(1500,52.5),(1500,0)]
    part('barrel','barrel','paint',[mv(rx([(b,a) for a,b in r],48),0,0,B)])
    # the muzzle brake: a flat casting, wider than high, open to both sides
    sec=lambda a,b,p: pts([(b*math.copysign(abs(math.sin(t))**p,math.sin(t)),a*math.copysign(abs(math.cos(t))**p,math.cos(t))) for t in [2*math.pi*i/S(40) for i in range(S(40))]])
    sl=[(1838,88,88,1),(1842,94,94,1),(1884,94,94,1),(1888,91,91,1),(1935,102,99,.95),(2010,136,112,.85),(2090,160,119,.8),(2235,168,119,.76),(2268,164,115,.78),(2284,148,102,.83)]
    if L>1: sl=[sl[i] for i in(0,3,5,7,9)]
    body='loft([%s],t=0) | rot(0,90,0)'%','.join('(%g,%s)'%(x,sec(a,b,p)) for x,a,b,p in sl)
    win=lambda x0,x1,h0,h1,c: side([(x0+c,-h0),(x1-c,-h1),(x1,-h1+c),(x1,h1-c),(x1-c,h1),(x0+c,h0),(x0,h0-c),(x0,-h0+c)],-220,220)
    part('muzzle_brake','barrel','paint',[mv(body,0,0,B)],[cx(64,1960,2300,0,B,28),mv(win(1978,2092,50,68,14),0,0,B),mv(win(2134,2246,74,74,24),0,0,B)])
    part('brake_key','barrel','paint',[(1,bev(bx(1828,1882,-14,14,B+90,B+104),3)),(0,cz(8,B+100,B+110,1842,0,6)),(0,cz(8,B+100,B+110,1868,0,6))])
    # breech ring, with a slot for the block to the right; its lips reach over the cradle's rails
    a_,b_=X(-567),X(-183)
    blk=bev('yz(%s,%g,%g)'%(pts([(y,z+B) for y,z in [(-152,-178),(-122,-178),(-122,-143),(122,-143),(122,-178),(152,-178),(152,132),(112,186),(-112,186),(-152,132)]]),a_,b_),5,'sharp')
    kx0,kx1=a_+78,a_+262
    mouth='extrude2d(hull2d([circle2d(70,at=(0,0),segs=%d),circle2d(70,at=(62,0),segs=%d)]),%g,%g)'%(S(28),S(28),a_-10,kx0+4)
    mouth='yz(%s,%g,%g)'%(pts(arch(0,B,70,90,270,S(20)//2)[::1]+arch(64,B,62,-90,90,S(20)//2)),a_-10,kx0+6)
    part('breech_ring','barrel','paint',[blk,(1,mv(rx([(b_-10,0),(b_-10,128),(b_+30,122),(b_+44,104),(b_+44,0)][0:0] or [(0,-10),(130,-10),(124,34),(104,48),(0,48)],36),b_,0,B))],
      [mouth,bx(kx0,kx1,-170,64,B-88,B+88),cx(57,kx1-10,b_+20,0,B,32)])
    part('breech_block','barrel','steel',[bev(bx(kx0+4,kx1-4,-150,60,B-84,B+84),3)],[(1,mv(rx([(0,-30),(60,-30),(56,16),(0,16)],32),kx0,-64,B)),(2,cx(9,kx0-10,kx0+16,0,B,10))])
    part('breech_face','barrel','steel',[(1,mv(rx([(0,-3),(20,-3),(24,4),(0,4)],20),kx0+2,0,B)),(1,cx(6,kx0-6,kx0+4,0,B,8))])
    part('breech_lever','barrel','paint',[(2,bev(bx(kx0+30,b_+14,-172,-152,B-12,B+6),4)),(1,bev(bx(kx0+20,kx0+70,-176,-148,B-52,B+16),5)),(1,rod((kx0+44,-168,B-40),(b_-30,-172,B-58),9,10)),(1,cx(13,b_-90,b_-20,-172,B-60,12)),(0,cy(13,-182,-150,kx0+44,B-14,10)),(1,bev(bx(kx0+12,kx0+76,-162,-148,B+30,B+66),4))])
    # the lug on top that draws the recuperator's rod
    part('breech_lug','barrel','paint',[bev(side([(X(-520),B+180),(X(-300),B+180),(X(-330),B+212),(X(-362),B+252),(X(-420),B+256),(X(-452),B+216),(X(-520),B+200)],-46,46),5),(1,cy(26,-62,62,X(-392),B+226,16)),(0,cy(14,-72,72,X(-392),B+226,8)),(1,bev(bx(X(-505),X(-470),-30,30,B+196,B+214),3)),(1,rod((X(-440),30,B+200),(X(-505),38,B+262),9,8)),(0,cy(13,18,58,X(-507),B+264,8))])
    part('recuperator_rod','barrel','steel',[cx(17,X(-385),X(900),0,B+222,12)])
    # what the barrel lies on, on the cradle
    part('barrel_shoe','barrel','paint',[bev(bx(870,1050,-118,118,RAIL+3,RAIL+34),4),bev(bx(890,1030,-72,72,RAIL+30,B-60),5)]+[(1,Small('cyl(13,15,segs=6,at=(%d,%d,%d))'%(x,s*98,RAIL+40))) for x in(900,960,1020) for s in(1,-1)],[cx(87,860,1060,0,B,28)])
    part('breech_runners','barrel','steel',[bx(a_+10,b_-10,s*112-6,s*112+9,RAIL+2,B-140) for s in(1,-1)])
part('case','case','brass',[mv(rx([(0,-722),(59,-722),(59,-716),(55,-712),(55,-708),(58,-704),(55.5,-568),(52.5,-568),(52,-682),(0,-682)],24),0,0,B)])
# ============================== cradle, elevating
C0,C1=X(-1430),1180                                      # (the real one is about 20 cm longer behind: at 50 degrees it would be in the ground)
if 1:
    o=[(119,0),(119,-11),(108,-11),(108,-140),(92,-168),(-92,-168),(-108,-140),(-108,-11),(-119,-11),(-119,0),(-74,0),(-74,-8),(-100,-8),(-100,-137),(-88,-160),(88,-160),(100,-137),(100,-8),(74,-8),(74,0)]
    it=['yz(%s,%g,%g)'%(pts([(y,z+RAIL) for y,z in o]),C0,C1-40)]
    it+=[(1,bev(bx(C0-4,C0+92,s*111-4,s*111+4,RAIL-134,RAIL-12),3)) for s in(1,-1)]+[(1,bev(bx(-1500,-1040,s*112-4,s*112+4,RAIL-72,RAIL-50),2)) for s in(1,-1)]
    it+=[rivet(x,s*108,RAIL-26,'y',s) for x in range(-1700,-600,100) for s in(1,-1)]+[rivet(x,s*108,RAIL-124,'y',s) for x in range(-1700,-700,100) for s in(1,-1)]+[rivet(x,s*108,RAIL-26,'y',s) for x in range(-200,860,106) for s in(1,-1)]
    it+=[rivet(C0+x,s*115,RAIL+z,'y',s,7,5) for x in(22,66) for z in(-36,-74,-112) for s in(1,-1)]
    part('cradle','cradle','paint',it)
    part('cradle_floor','cradle','paint',[(1,bev(bx(C0-6,C0+60,-96,96,RAIL-161,RAIL-152),2)),(1,side([(C0+20,RAIL-158),(C0+150,RAIL-158),(C0+60,RAIL-90),(C0+20,RAIL-96)],-92,-84))]+[(0,rivet(C0+16,y,RAIL-152,'z')[1]) for y in(-60,-20,20,60)])
    part('recoil_cylinder','cradle','paint',[cx(44,-1250,1100,0,RAIL-88,20),(1,cx(52,-1262,-1216,0,RAIL-88,20)),(1,cx(20,-1290,-1258,0,RAIL-88,8))])
    # its nose: the box's end, the cylinder's cap
    part('cradle_nose','cradle','paint',[bev(bx(1010,C1,-114,114,RAIL-172,RAIL-14),6),bev(bx(1080,C1-30,-124,124,RAIL-152,RAIL-40),5),mv(rx([(0,0),(74,0),(74,16),(66,22),(66,50),(58,58),(30,60),(28,68),(0,68)],32),C1-2,0,RAIL-92)]+[(1,Small('cyl(9,12,segs=6,axis="x",at=(%g,%.2f,%.2f))'%(C1+4,94*math.cos(math.radians(a)),RAIL-92+64*math.sin(math.radians(a))))) for a in(40,140,220,320)]+[hexb(x,s*124,RAIL+z,'y',s) for x in(1100,1130) for z in(-70,-126) for s in(1,-1)],[bx(1000,1060,-100,100,RAIL-150,RAIL)])
    # yoke: from the trunnions around the barrel up to the recuperator
    yo=[(-150,-300),(150,-300),(158,-60),(158,34),(132,96)]+arch(0,222,84,12,168,S(24)//2)+[(-132,96),(-158,34),(-158,-60)]
    part('yoke','cradle','paint',[bev('yz(%s,%g,%g)'%(pts([(y,z+B) for y,z in yo]),X(-34),X(34)),5)]+[bev(side([(X(-170),B-322),(X(200),B-322),(X(70),B-60),(X(50),B+30),(X(-50),B+30),(X(-70),B-60)],s*130-18,s*130+18),6) for s in(1,-1)]+[cy(44,s*146,s*238,TX,B,28) for s in(1,-1)]+[(1,cy(58,s*146,s*160,TX,B,28)) for s in(1,-1)]+[(1,bev(bx(X(-24),X(24),-18,18,B+296,B+318),4)),(0,cz(8,B+316,B+328,TX,0,6))],
      [mv(cx(110,X(-60),X(60),0,0,36),0,0,B),bx(X(-60),X(60),-110,110,B-160,B+4),bx(X(-60),X(60),-109,109,RAIL-170,B-140),cx(66.5,X(-60),X(60),0,B+222,28)])
    arm=[(-40,60),(40,60),(58,0),(30,-110),(-60,-250),(-175,-330),(-215,-402),(-262,-425),(-300,-402),(-296,-352),(-190,-262),(-120,-170),(-84,-60),(-62,20)]
    part('trunnion_arms','cradle','paint',[x for s in(1,-1) for x in(bev(side([(TX+x,B+z) for x,z in arm],min(s*132,s*161),max(s*132,s*161)),4),(1,cy(24,s*150,s*163.5,X(-264),B-387,14)),(0,cy(12,s*158,s*166,X(-264),B-387,6)),rivet(X(-60),s*161,B-150,'y',s,9,6),rivet(X(-130),s*161,B-240,'y',s,9,6))])
    part('recuperator','cradle','paint',[mv(rx([(0,X(-150)),(40,X(-150)),(44,X(-146)),(56,X(-128)),(72,X(-126)),(74,X(-122)),(74,X(-84)),(66,X(-80)),(66,X(1330)),(71,X(1334)),(73,X(1338)),(73,X(1384)),(66,X(1394)),(40,X(1398)),(36,X(1410)),(18,X(1412)),(16,X(1424)),(0,X(1424))],36),0,0,B+222)]+[(1,Small('cyl(9,20,segs=6,axis="x",at=(%g,%.2f,%.2f))'%(X(1390),53*math.cos(math.radians(a)),B+222+53*math.sin(math.radians(a))))) for a in range(30,390,60)]+[(1,cz(12,B+282,B+302,X(1300),0,10)),(1,cx(26,X(-164),X(-148),0,B+222,14))])
    # the hoop ahead of the shield, from the cradle to the recuperator
    hx=822
    for s,n in((1,'l'),(-1,'r')):
        part('hoop_'+n,'cradle','paint',[tube([(hx,s*136,B-316),(hx,s*138,B-150),(hx,s*137,B-20),(hx,s*123,B+60),(hx,s*94,B+120),(hx,s*66,B+158),(hx,s*56,B+184)],14,12),(1,bev(bx(hx-24,hx+24,s*108 if s>0 else -150,150 if s>0 else s*108,B-300,B-262),4)),(1,cy(16,s*106,s*155,hx,B-232,6))])
    part('hoop_collar','cradle','paint',[mv(rx([(65,hx-26),(76,hx-26),(78,hx-22),(78,hx+22),(76,hx+26),(65,hx+26)],28),0,0,B+222),bev(bx(hx-20,hx+20,-66,66,B+134,B+160),4),(1,bev(bx(hx-15,hx+15,-24,24,B+294,B+322),4)),(0,cy(8,-34,34,hx,B+310,6))])
    # the guard beside the breech: a loop with bars
    g=[(X(-24),147,B+34),(X(-110),155,B+62),(X(-235),180,B+90),(X(-300),180,B+92),(X(-760),180,B+92),(X(-808),180,B+78),(X(-828),180,B+38),(X(-808),180,B-2),(X(-760),180,B-16),(X(-300),180,B-16),(X(-235),180,B-15),(X(-110),155,B-8),(X(-24),147,B-2)]
    if L>1: g=[g[0],g[1],g[2],g[4],g[6],g[8],g[10],g[11],g[12]]
    part('breech_guard','cradle','paint',[tube(g,10,10)]+[(2,rod((X(x),180,B-16),(X(x),180,B+92),7,8)) for x in(-300,-450,-600,-740)])
    # the toothed arc of the elevating gear, left of the cradle
    a0,a1=(-128,-42)                                     # (degrees about the trunnions, from the muzzle's side down)
    ar_=arch(TX,B,372,a0,a1,S(28)//2)+arch(TX,B,322,a1,a0,S(28)//2)
    part('elevating_arc','cradle','dark',[(2,side(ar_,118,134))]+[(0,Small(mv(ro(bx(-9,9,118,134,-6,6),0,-(90+t),0),TX+374*math.cos(math.radians(t)),0,B+374*math.sin(math.radians(t))))) for t in range(a0+3,a1,5)])
# ============================== upper carriage
if 1:
    base=640+UP-98                                       # the turntable's top
    c=[(X(-34),base),(X(410),base),(X(300),base+150),(X(92),B-60),(X(66),B+44),(X(44),B+64),(X(-44),B+64),(X(-66),B+44),(X(-72),B-80),(X(-60),base+200)]
    it=[]
    for s in(1,-1):
        it+=[bev(side(c,min(s*168,s*200),max(s*168,s*200)),5),(1,bev(bx(X(-46),X(46),min(s*160,s*210),max(s*160,s*210),B+28,B+76),4)),cy(52,s*200,s*236,TX,B,28),(1,cy(33,s*236,s*250,TX,B,20)),(1,bev(side([(X(0),base),(X(380),base),(X(330),base+44),(X(20),base+44)],min(s*196,s*226),max(s*196,s*226)),4))]
        it+=[hexb(X(x),s*214,base+44,'z') for x in(60,140,220,300)]+[rivet(X(x),s*200,z,'y',s,9,6) for x,z in((-10,base+110),(60,base+110),(130,base+110),(10,B-120),(70,B-160))]
    it+=[bev(bx(X(-36),X(420),-236,236,base-18,base),5,'vertical'),cz(228,base-34,base-14,X(192),0,40),bev(bx(X(290),X(330),-170,170,base,base+70),5)]
    part('cheeks','upper','paint',it,[(0,cy(44,-260,260,X(150),base+190,24)),(0,cx(18,TX-2,TX+2,0,0,8))][:1]+[(0,cy(20,s*232,s*262,TX,B,16)) for s in(1,-1)])
    # equilibrators, one each side of the breech
    for s,n in((1,'l'),(-1,'r')):
        part('equilibrator_'+n,'upper','paint',[bev(bx(X(40),X(120),min(s*196,s*256),max(s*196,s*256),B+48,B+72),4),mv('revolve(%s,segs=%d)'%(pts([(0,-430),(10,-430),(14,-416),(14,-392),(34,-386),(38,-380),(38,-96),(34,-88),(20,-84),(20,10),(0,10)]),S(20)),X(82),s*246,B+60),(1,cz(22,B+66,B+82,X(82),s*246,14)),bev(bx(X(50),X(114),min(s*196,s*262),max(s*196,s*262),B-392,B-372),4)])
    # elevating and traversing gear, left: the wheels are as high as the crouching gunner's hands
    HWX,HWZ=-562,752
    part('gear_boxes','upper','paint',[bev(bx(-615,-470,196,300,700,806),6),cy(27,296,420,HWX,HWZ,18),(1,cy(33,296,312,HWX,HWZ,18)),bev(bx(-670,-580,200,254,600,692),5),rod((-580,254,640),(-700,300,650),20,14),(1,cx(26,-630,-590,236,752,14)),bev(bx(-520,-430,190,252,560+UP-20,900),5),(1,cz(24,796,B-300,-500,226,16)),(0,cz(9,806,822,-562,250,8)),(0,cz(9,776,792,-562,360,8))]
        +[hexb(x,300,z,'y',1,7,6) for x in(-602,-518) for z in(716,790)])
    def wheel(n,ax,c):
        e=['torus(86,11,segs=%d,rings=%d)'%(S(28),S(10)),'cyl(20,30,segs=%d)'%S(16)]+['cyl(%d,80,segs=%d,axis="x",at=(46,0,0)) | rot(0,0,%d)'%(8,S(8),a) for a in(45,135,225,315)]
        P=' | rot(%d,%d,%d) | move(%g,%g,%g)'%(*{'y':(-90,0,0),'x':(0,-90,0)}[ax],*c)
        part(n,'upper','paint',e,place=P)
        part(n+'_grip','upper','wood',[mv('revolve(%s,segs=%d)'%(pts([(0,8),(13,8),(15,30),(15,64),(12,72),(0,72)]),S(12)),0,-86,0)],place=P)
    wheel('elevating_wheel','y',(HWX,434,HWZ)); wheel('traversing_wheel','x',(-716,306,654))
    # the sight: a bracket on the trunnion, the aiming gear, the panoramic telescope
    sx,sy=X(-40),318
    part('sight_mount','upper','paint',[cy(36,236,292,TX,B,24),bev(bx(X(-86),X(12),270,300,B-70,B+30),5),bev(bx(sx-34,sx+34,288,350,B-60,B-6),6),cz(26,B-190,B+60,sx,sy,20),(1,cz(34,B-150,B-110,sx,sy,20)),(1,cz(32,B+18,B+44,sx,sy,20)),(1,cy(22,340,392,sx,B-34,16)),(1,cy(30,372,386,sx,B-34,20)),(1,cx(20,sx-92,sx-20,sy,B-130,14)),(1,cx(28,sx-100,sx-88,sy,B-130,18)),(0,cx(9,sx-60,sx+60,sy-24,B+34,8))])
    part('sight','upper','dark',[mv('revolve(%s,segs=%d)'%(pts([(0,60),(30,60),(32,64),(32,92),(27,98),(27,122),(20,128),(20,196),(26,200),(27,206),(27,226),(22,232),(22,262),(17,270),(0,270)]),S(24)),sx,sy,B),cx(15,sx-96,sx-10,sy,B+108,16),(1,mv(rx([(0,-128),(17,-128),(20,-122),(20,-98),(15,-92),(0,-92)],18),sx,sy,B+108)),(1,cy(13,sy+20,sy+52,sx,B+80,14)),(0,cy(19,sy+48,sy+58,sx,B+80,16)),(1,bev(bx(sx+6,sx+30,sy-15,sy+15,B+236,B+264),3))])
    part('sight_glass','upper','glass',[cx(13,sx-130,sx-126,sy,B+108,14),bx(sx+29,sx+31,sy-11,sy+11,B+240,B+260)])
# ============================== shield
def sub(a,b): return [a[i]-b[i] for i in range(3)]
def cr(a,b): return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
def nz(a): m=math.sqrt(sum(c*c for c in a)); return [c/m for c in a]
def dot(a,b): return sum(p*q for p,q in zip(a,b))
def frame(o,u,n):                    # u: local x, n: local z (outwards)
    v=cr(n,u); M=[[u[i],v[i],n[i]] for i in range(3)]
    ry_=math.asin(-M[2][0]); rx_=math.atan2(M[2][1],M[2][2]); rz_=math.atan2(M[1][0],M[0][0])
    return u,v,' | rot(%.5f,%.5f,%.5f) | move(%.3f,%.3f,%.3f)'%(*[math.degrees(t) for t in(rx_,ry_,rz_)],*o)
def ccw(p): return p if sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p)))>0 else p[::-1]
TOP,LEAN=B+690,.713                                      # its highest place; how far ahead a millimetre lower is
FX=X(41)                                                 # where that is
def fx(z): return FX+LEAN*(TOP-z)
FOLD,DROP=425,120                                        # where the wings begin, and how much lower than the middle
def crest(y): return DROP*(1-math.cos(math.pi*min(1,abs(y)/FOLD)))/2
nf=nz((1,0,LEAN)); uf=[0,1,0]; uf,vf,PF=frame((FX,0,TOP),uf,nf); vs=1 if vf[2]>0 else -1; K=math.sqrt(1+LEAN*LEAN)
def fr(y,drop): return (y,-vs*drop*K)                    # a place on the front plate, by how much lower than the top it is
def atf(y,drop,h=0): return [(FX,0,TOP)[i]+y*uf[i]-vs*drop*K*vf[i]+h*nf[i] for i in range(3)]
F1,F2,W1=[fx(TOP-DROP),FOLD,TOP-DROP],[fx(B+50),FOLD,B+50],[X(-75),705,B+530]
nw=nz(cr(sub(F2,F1),sub(W1,F1)))
if nw[0]<0: nw=[-c for c in nw]
uw=nz(cr(nw,(0,0,1)))
if uw[0]>0: uw=[-c for c in uw]
uw,vw,PW=frame(F1,uw,nw)
def inw(y,z): return [F1[0]-(nw[1]*(y-F1[1])+nw[2]*(z-F1[2]))/nw[0],y,z]             # the wing's plane there
def onw(p): d=sub(p,F1); return (dot(d,uw),dot(d,vw))
def wi(y,z): return onw(inw(y,z))
def atw(u,v,h=0): return [F1[i]+u*uw[i]+v*vw[i]+h*nw[i] for i in range(3)]
def corner(p,q,r_,rad,n):                                 # rounded at q
    import cmath
    P=complex(*p);Q=complex(*q);R_=complex(*r_); e1=(P-Q)/abs(P-Q);e2=(R_-Q)/abs(R_-Q); an=math.acos(max(-1,min(1,(e1*e2.conjugate()).real))); t=rad/math.tan(an/2); s=Q+e1*t; e=Q+e2*t
    m=Q+(e1+e2)/abs(e1+e2)*rad/math.sin(an/2); a0=cmath.phase(s-m); da=cmath.phase((e-m)/(s-m)); return [((m+rad*cmath.exp(1j*(a0+da*i/n))).real,(m+rad*cmath.exp(1j*(a0+da*i/n))).imag) for i in range(n+1)]
q=[7,4,2,1][L]
w1,w2,w3,w4,w5=wi(FOLD,TOP-DROP),wi(705,B+530),wi(705,B+290),wi(628,B+232),wi(FOLD,B+50)
wing=[w1]+corner(w1,w2,w3,46,q)+corner(w2,w3,w4,34,q)+[w4,w5]
PORT=(334,214,54,62)                                     # the sight's port: middle (y, drop), half its width and height
SLOT,AT,WIDE=104,46+104,138                              # the slot for barrel and recuperator: half its width, the middle of its arch; half its width at the cradle
n_=[12,8,5,3][L]
fold_top=[fr(FOLD-2*FOLD*i/(2*n_),crest(FOLD-2*FOLD*i/(2*n_))) for i in range(2*n_+1)]
arc_=[(SLOT*math.cos(math.radians(t)),AT-SLOT*math.sin(math.radians(t))) for t in [180-180*i/n_ for i in range(n_+1)]]
front=fold_top+[fr(-FOLD,TOP-B-50),fr(-322,TOP-B-50),fr(-306,TOP-B-34),fr(-258,868),fr(-WIDE,868),fr(-WIDE,520)]+[fr(y,d) for y,d in arc_]+[fr(WIDE,520),fr(WIDE,868),fr(258,868),fr(306,TOP-B-34),fr(322,TOP-B-50),fr(FOLD,TOP-B-50)]
if 1:
    def dome(x,y,h=6,r=7): return (0,Small(mv('revolve(%s,segs=6)'%pts([(0,-2),(r,-2),(r,0),(r*.6,3),(0,4)]),x,y,h)))
    def hook(x,y,up=1): return (1,'sweep(circle2d(6,segs=%d),%s)'%(S(8),pts([(x-22,y,4),(x-22,y,30),(x-22,y+vs*up*30,36)]))),(1,'sweep(circle2d(6,segs=%d),%s)'%(S(8),pts([(x+22,y,4),(x+22,y,30),(x+22,y+vs*up*30,36)]))),(0,'%s | move(%.2f,%.2f,5)'%(bev('box(64,22,8)',2),x,y))
    ph=fr(PORT[0],PORT[1]); hole='rect2d(%g,%g,at=(%.2f,%.2f))'%(2*PORT[2],2*PORT[3]*K,*ph)
    e=['extrude2d(%s | cut2d(%s),0,6)'%(pts(ccw(front)),hole)]
    e+=[dome(*fr(y,crest(y)+18)) for y in range(-400,401,50)]+[dome(*fr(s*(SLOT+22+(WIDE-SLOT)*max(0,min(1,(d-AT)/(520-AT)))),d)) for d in range(150,860,64) for s in(1,-1)]+[dome(*fr(s*240,d)) for d in(300,420,540,700,790) for s in(1,-1)]
    e+=[dome(*fr(s*(FOLD-20),d)) for d in range(150,630,68) for s in(1,-1)]
    e+=[x for y,d in((-190,330),(-350,180)) for x in hook(*fr(y,d))]+[x for y,d in((190,330),) for x in hook(*fr(y,d))]
    e+=[(1,bev('box(150,26,10) | move(%.2f,%.2f,10)'%fr(s*335,d),3)) for s in(-1,) for d in(395,575)]+[(0,Small('cyl(9,10,segs=6,at=(%.2f,%.2f,18))'%(fr(-335+t,d)))) for d in(395,575) for t in(-52,52)]
    # the port's cover, up, on its hinge
    e+=[(1,'cyl(9,%g,segs=%d,axis="x",at=(%.2f,%.2f,12))'%(2*PORT[2]+24,S(10),ph[0],ph[1]+vs*(PORT[3]*K+10)))]
    part('shield_front','shield','paint',e,place=PF)
    part('port_cover','shield','paint',[(2,bev('box(%g,%g,5) | move(0,%g,0) | rot(%g,0,0) | move(%.2f,%.2f,12)'%(2*PORT[2]+10,2*PORT[3]*K,vs*PORT[3]*K,vs*128,ph[0],ph[1]+vs*(PORT[3]*K+10)),1.5))],place=PF)
    # the hood behind the slot's arch
    hx0=fx(TOP-46-20); hr=arch(0,0,SLOT+4,0,180,S(24)//2); hi=arch(0,0,SLOT-2,180,0,S(24)//2)
    hood='yz(%s,-330,0)'%pts([(y,z) for y,z in [(SLOT+4,-90)]+hr+[(-SLOT-4,-90),(-SLOT+2,-90)]+hi+[(SLOT-2,-90)]])
    part('hood','shield','paint',['%s | rot(0,-9,0) | move(%g,0,%g)'%(hood,hx0-14,TOP-AT)],['%s'%side([(hx0-600,TOP-900),(hx0-600,TOP+300),(hx0-600,TOP+300)],-1,1)][:0]+[mv('box(500,400,500) | move(250,0,0) | rot(0,%.3f,0)'%(-math.degrees(math.atan(LEAN))),FX+3,0,TOP)])
    # wings
    for s,n in((1,'l'),(-1,'r')):
        my=' | scale(1,-1,1)' if s<0 else ''
        cut_=' | cut2d(rect2d(56,96,at=(%.2f,%.2f)) | fillet2d(14))'%wi(520,B+215) if s>0 else ''
        e=['extrude2d(%s%s,0,6)'%(pts(ccw(wing)),cut_)]
        e+=[dome(*wi(FOLD+24+i*46,TOP-DROP-22-i*6.6)) for i in range(6)]+[dome(*wi(y,z)) for y,z in((560,B+470),(600,B+465),(560,B+400),(600,B+395),(480,B+330),(480,B+260),(480,B+190),(580,B+320),(650,B+330))]
        e+=[(1,'torus(22,5,segs=%d,rings=6) | move(%.2f,%.2f,14)'%(S(14),*wi(650,B+470))),(0,bev('box(40,18,8) | move(%.2f,%.2f,8)'%wi(650,B+495),2))]
        part('wing_'+n,'shield','paint',e,place=PW+my)
        # the seam where they are bent, struts to the cheeks, clips
        part('fold_'+n,'shield','paint',[(2,rod(atf(FOLD,crest(FOLD)+4,3),atf(FOLD,TOP-B-54,3),4,8))],place=my)
        a=atw(*wi(560,B+400),-2); r0=(X(20),214,B+30); u1=nz(sub(a,r0))
        a2=atf(230,760,-2)
        part('shield_strut_'+n,'shield','paint',[rod(r0,a,14,12),(1,rod(atw(*wi(560,B+400),-16),atw(*wi(560,B+400),0),32,10)),(1,rod([a[i]-40*u1[i] for i in range(3)],[a[i]-6*u1[i] for i in range(3)],20,10)),(1,cy(24,200,226,X(20),B+30,14)),(2,rod((X(60),214,B-40),a2,12,10)),(1,rod(atf(230,760,-14),atf(230,760,0),26,8))],place=my)
        # the plate over the wheel's inner side
        part('fender_'+n,'shield','paint',[(2,bev(side([(X(140),B-190),(X(560),B-190),(X(640),B-250),(X(560),B-390),(X(140),B-390)],330,335),1.5)),(2,bev(bx(X(556),X(561),214,334,B-386,B-194),1.5)),(1,bev(bx(X(160),X(215),190,332,B-300,B-286),3)),(1,bev(bx(X(470),X(520),334,352,B-250,B-206),3)),(0,cx(9,X(460),X(530),346,B-228,8))]+[rivet(X(x),335,B-206,'y',1) for x in(180,260,340,420)],place=my)
    for i,d in enumerate((230,360)):
        c_=atf(-250,d,-22); part('clip_%d'%i,'shield','paint',[(1,'torus(44,5,segs=%d,rings=6) | move(%.2f,%.2f,-44)'%(S(20),*fr(-250,d))),(1,'box(16,16,42) | move(%.2f,%.2f,-22)'%(fr(-250,d)[0],fr(-250,d)[1]+vs*46))],place=PF)
    part('spare_tube','shield','paint',[(2,'cyl(34,240,segs=%d,axis="y") | move(%.2f,%.2f,-46)'%(S(20),*fr(196,300))),(1,'cyl(37,20,segs=%d,axis="y") | move(%.2f,%.2f,-46)'%(S(20),fr(196,300)[0],fr(196,300)[1]+vs*112)),(2,'box(20,20,44) | move(%.2f,%.2f,-22)'%fr(196,300))],place=PF)
# ============================== lower carriage: the PaK 40's, UP higher
HX,HY,HZ=-400,452,470+UP
if 1:
    U=UP
    it=[bev(bx(-476,-324,-400,400,432+U,524+U),6),bev(side([(-330,436+U),(60,470+U),(250,480+U),(250,520+U),(-330,530+U)],-200,200),6)]
    for s in(1,-1):
        it+=[cz(66,398+U,416+U,HX,s*HY,24),cz(66,524+U,542+U,HX,s*HY,24),bev(bx(-452,-330,min(s*380,s*440),max(s*380,s*440),400+U,540+U),6),cz(40,542+U,552+U,HX,s*HY,20),(0,cz(20,550+U,560+U,HX,s*HY,6)),
             cy(53,s*430,s*748,-300,474+U,28),cy(60,s*740,s*772,-300,474+U,28),(1,cy(24,s*770,s*782,-300,474+U,6)),(0,cy(60,s*500,s*516,-300,474+U,28)),
             bev(bx(-366,-250,min(s*400,s*470),max(s*400,s*470),420+U,528+U),5),
             cx(44,-506,-470,s*330,478+U,20),(1,cx(26,-520,-504,s*330,478+U,6)),(1,cz(12,520+U,548+U,-430,s*330,6))]
    part('lower_carriage','lower','paint',it)
    part('cross_shafts','lower','paint',[cy(15,-404,404,-486,404+U,14)]+[cy(30,s*340,s*400,-486,408+U,14) for s in(1,-1)]+[(1,bev(bx(-512,-460,s*372-20,s*372+20,386+U,440+U),4)) for s in(1,-1)]+[(1,cx(18,-300,240,s*150,440+U,10)) for s in(1,-1)])
    for s,n in((1,'l'),(-1,'r')):
        my=' | move(0,0,%g)'%U+(' | scale(1,-1,1)' if s<0 else '')
        part('swing_arm_'+n,'lower','paint',[bev(side([(-352,444),(-352,504),(-310,520),(-40,492),(30,480),(50,430),(30,384),(-40,372),(-280,430)],700,742),6),cy(56,690,772,0,430,24),mv(ry([(0,742),(204,742),(210,746),(210,794),(200,800),(0,800)],44),0,0,430),(1,mv(ry([(0,728),(130,728),(136,744),(0,744)],28),0,0,430)),
            (1,bev(bx(-420,-350,664,724,430,470),5)),(1,cz(17,404,486,-392,694,10)),(1,cz(24,470,484,-392,694,6)),(1,tube([(-290,520,520),(-210,600,560),(-120,680,540),(-60,716,500)],9,8))]+[hexb(168*math.cos(math.radians(a)),743,430+168*math.sin(math.radians(a)),'y',-1,8,7) for a in range(15,360,45)],place=my)
        part('trail_lock_'+n,'lower','dark',[(1,cz(30,530,566,-318,476,16)),(1,cz(20,560,582,-318,476,12)),(1,rod((-318,476,560),(-420,520,480),9,8)),(1,bev(bx(-440,-404,510,530,430,482),3))],place=my)
    AP=' | rot(0,-6,0) | move(352,0,%g)'%(560+U)
    def rp(x0,x1,y0,y1,z0,z1,r_): # rounded lower corners
        return 'yz(rect2d(%g,%g,at=(%g,%g)) | fillet2d(%g,segs=%d),%g,%g)'%(y1-y0,z1-z0,(y0+y1)/2,(z0+z1)/2,r_,[5,3,2,1][L],x0,x1)
    HI=(-540,-190,190,540)
    it=[rp(-3,3,-690,690,-88,86,10)]
    it+=[(1,bev(bx(-34,-3,s*250-22,s*250+22,-60,40),3)) for s in(1,-1)]
    for y in HI: it+=[(1,cy(8,y-34,y+34,5,-92,10)),(1,bx(2,8,y-34,y+34,-90,-50))]+[rivet(8,y+a,b,'x',1,6,4) for a in(-20,20) for b in(-60,-74)]
    it+=[rivet(3,y,z,'x',1,8,6) for y in range(-630,631,105) for z in(66,)]+[(0,bev(bx(2,16,-14,14,-64,-20),3)),(0,cy(5,-24,24,14,-56,8))]
    part('apron_upper','lower','paint',it,place=AP)
    it=[rp(-3,3,-690,690,-330,-88.4,36)]
    for y in HI: it+=[(1,bx(2,8,y-34,y+34,-134,-94))]+[rivet(8,y+a,b,'x',1,6,4) for a in(-20,20) for b in(-112,-126)]
    it+=[(1,bev(bx(2,8,-476,-446,-316,-180),2)),(1,bev(bx(2,20,450,546,-324,-298),3)),(0,cy(5,460,536,26,-310,8))]+[rivet(3,y,z,'x',1,7,5) for y,z in((-20,-180),(20,-180),(-20,-210),(20,-210),(-300,-180),(300,-180))]
    part('apron_lower','lower','paint',it,place=AP)
    part('apron_stays','lower','paint',[(2,rod((210,s*150,500+U),(338,s*250,548+U),15,10)) for s in(1,-1)])
# ============================== wheel (left; the right one is turned round): two rings of rubber on a pressed steel wheel with eight spokes
if 1:
    y0,y1=806,990; ym=(y0+y1)/2; ri=R-92
    t=[(ri,y0+12),(ri+12,y0+3),(R-24,y0),(R-8,y0+5),(R,y0+16)]
    if L<2: t+=[(R,ym-7),(R-26,ym-4),(R-26,ym+4),(R,ym+7)]
    t+=[(R,y1-16),(R-8,y1-5),(R-24,y1),(ri+12,y1-3),(ri,y1-12)]
    part('tyre','wheel','rubber',[ry(t,64)],place=' | move(0,0,%g)'%R)
    rim=[(ri+3,y0+10),(ri+14,y0-3),(ri+6,y0-8),(ri-20,y0+8),(ri-34,y0+44),(ri-34,y1-62),(ri-30,y1-36),(ri-16,y1-18),(ri+6,y1+7),(ri+14,y1+3),(ri+3,y1-10)]
    if L>1: rim=[(ri+6,y0),(ri+14,y0-6),(ri-32,y0+20),(ri-32,y1-20),(ri+14,y1+6),(ri+6,y1)]
    hub=[(0,800),(120,800),(128,812),(128,862),(200,878),(212,890),(212,940),(203,954),(86,964),(82,1004),(75,1014),(62,1016),(0,1016)]
    it=[ry(rim,56),ry(hub,36),(1,cy(46,1012,1040,0,0,6)),(0,cy(20,1038,1050,0,0,12)),(1,cy(25,950,984,-92,-104,14))]
    # the web between the spokes, with a hole between each two
    web=[(140,900),(ri-28,908),(ri-28,916),(140,908)]
    hole=lambda a:'extrude2d(%s | fillet2d(12,segs=%d),800,1000) | rot(-90,0,0) | rot(0,%g,0)'%(pts([(290,-13),(ri-56,-62),(ri-46,-52),(ri-46,52),(ri-56,62),(290,13)]),[3,2,1,1][L],a)
    sec_=lambda p,q_:pts([(p*math.cos(math.radians(g)),q_*math.sin(math.radians(g))) for g in range(0,360,[24,36,60,60][L])])
    it.append('%s | cut([%s])'%(ry(web,56),', '.join(hole(45*i+22.5) for i in range(8))))
    for i in range(8):
        a=45*i
        it+=['loft([(0,%s),(120,%s),(230,%s),(%g,%s)],t=0) | rot(0,90,0) | move(110,%g,0) | rot(0,%g,0)'%(sec_(74,34),sec_(70,38),sec_(60,37),ri-26-110,sec_(50,34),ym+12,a) if L<2 else 'bx(110,%g,-34,34,-58,58) | move(0,%g,0) | rot(0,%g,0)'%(ri-20,ym+12,a)]
    part('wheel_disc','wheel','paint',it,place=' | move(0,0,%g)'%R)
# ============================== trails: along -x from the hinge, then turned
YAW,PIT,LONG=40,7.9,500                                  # (LONG: longer than the PaK 40's)
for s,n in((1,'l'),(-1,'r')):
    PL=(' | scale(1,-1,1)' if s<0 else '')+' | rot(0,%g,%g) | move(%g,%g,%g)'%(-PIT,-s*YAW,HX,s*HY,HZ)
    far_=lambda p:[(q_[0]-LONG,*q_[1:]) for q_ in p]
    tubep=[(-150,0),(-150,66),(-420,65),(-1000,62),(-2440-LONG,52),(-2500-LONG,50),(-2500-LONG,0)]
    it=[cz(58,-52,52,0,0,24),bev(side([(20,-52),(20,52),(-60,68),(-330,66),(-330,-66),(-60,-74)],-50,50),8),rx([(b,a) for a,b in tubep[::-1]],32),
        bev(side([(-46,56),(-46,90),(-300,88),(-420,60)],-24,24),5),(1,rx([(0,-346),(73,-346),(73,-322),(0,-322)],24)),(1,bev(side([(-420,58),(-440,78),(-900,76),(-920,56)],-28,28),4)),
        (1,rx([(0,-2190),(63,-2190),(63,-2150),(0,-2150)],24)),(1,bev(bx(-2186,-2154,40,102,-16,16),4)),
        (1,tube([(-1480,20,54),(-1484,22,100),(-1500,24,114),(-1656,24,112),(-1672,22,98),(-1676,20,50)],9,10)),
        (1,tube([(-2480,20,50),(-2484,22,96),(-2500,24,110),(-2656,24,108),(-2672,22,94),(-2676,20,46)],9,10)),
        (1,bev(bx(-1042,-1006,40,110,-22,22),4)),(1,tube([(-1024,102,0),(-1024,128,-10),(-1024,130,-50),(-1024,110,-62)],8,8))]
    part('trail_tube_'+n,'trail_'+n,'paint',it,place=PL)
    # a broad spade with ribs
    sp=far_([(-2660,182),(-2642,190),(-2560,-10),(-2516,-60),(-2502,-116),(-2516,-176),(-2574,-226),(-2584,-216),(-2530,-170),(-2516,-116),(-2530,-64),(-2572,-20)])
    it=[bev(side(sp,-230,230),2,'sharp',-1),bev(side(far_([(-2440,-30),(-2440,-44),(-2470,-120),(-2512,-166),(-2512,-60),(-2560,0),(-2560,46),(-2440,46)]),-9,9),2)]
    it+=[(1,bev(side(far_([(-2430,40),(-2430,52),(-2610,96),(-2644,170),(-2632,140),(-2572,0)]),y-4,y+4),2)) for y in(-150,150)]+[(1,bev(side(far_([(-2596,0),(-2566,-20),(-2530,-70),(-2520,-116),(-2534,-168),(-2576,-206),(-2596,-190),(-2560,-116)]),y-4,y+4),2)) for y in(-170,-60,60,170)]
    it+=[bev(side(far_([(-2420,-40),(-2420,46),(-2570,52),(-2570,-6),(-2530,-44)]),-58,58),4),(2,rod((-2250-LONG,40,30),(-2560-LONG,200,30),12,8)),(2,rod((-2250-LONG,-40,30),(-2560-LONG,-200,30),12,8))]
    part('spade_'+n,'trail_'+n,'paint',it,[side(far_([(-2720,120),(-2580,120),(-2580,220),(-2720,220)]),-120,120)],place=PL)
    # the lifting lever, folded forward along the trail; on the right the towing eye, on the left what holds it
    part('lift_lever_'+n,'trail_'+n,'paint',[(2,tube(far_([(-2512,0,46),(-2505,0,96),(-2480,0,128),(-2400,0,142),(-2320,0,128),(-2260,0,104),(-2200,0,112),(-2050,0,196)]),15,12)),(1,cz(16,40,100,-2262-LONG,0,10)),(1,bev(bx(-2532-LONG,-2492-LONG,-24,24,40,72),4))],place=PL)
    if s>0:
        part('trail_lever_l','trail_l','paint',[(1,bev(bx(-2060,-1820,-80,-48,-16,16),3)),(1,cz(16,-20,70,-1940,-78,12)),(1,bev(bx(-2080,-2040,-98,-46,-24,24),4))],place=PL)
        part('tool_box','trail_l','paint',[(2,bev(bx(-1420,-1140,-92,92,62,190),6)),(1,bev(bx(-1426,-1134,-97,97,176,196),4)),(1,bev(bx(-1320,-1240,92,100,140,190),2)),(1,tube([(-1330,0,194),(-1330,0,216),(-1230,0,216),(-1230,0,194)],6,8))],place=PL)
    else:
        part('tow_bar','trail_r','paint',['extrude2d(%s | cut2d(circle2d(29,at=(-3000,0),segs=%d)),-14,14) | move(2540,0,0) | rot(0,-2,0) | move(%g,150,30)'%(pts(ccw([(-2540,-24),(-2540,24),(-2950,30)]+[(-3000+58*math.cos(math.radians(t)),58*math.sin(math.radians(t))) for t in [60+240*i/S(18) for i in range(S(18)+1)]]+[(-2950,-30)])),S(20),-2560-LONG),bev(bx(-2580-LONG,-2440-LONG,40,178,8,52),6),(1,cy(20,60,186,-2560-LONG,30,14))],place=PL)
def far():
    """Level 3: what is left of the gun at 100 m, in plain shapes: simplifying tears it to pieces."""
    def c(ax,r,a,b,p,q,n): return 'cyl(%g,%g,segs=%d,axis="%s",at=(%g,%g,%g))'%(r,b-a,n,ax,*{'x':((a+b)/2,p,q),'y':(p,(a+b)/2,q),'z':(p,q,(a+b)/2)}[ax])
    part('barrel','barrel','paint',[c('x',90,X(-190),1880,0,B,6),bev(bx(X(-567),X(-183),-152,152,B-150,B+186),40)]); part('brake','barrel','paint',[bx(1880,2284,-140,140,B-105,B+105)])
    part('cradle','cradle','paint',[bx(C0,1245,-114,114,RAIL-168,RAIL)]); part('recuperator','cradle','paint',[c('x',70,X(-150),X(1412),0,B+222,6),bx(X(-34),X(34),-150,150,B-150,B+150),bx(806,838,-128,128,B-150,B+160)])
    part('upper','upper','paint',[side([(X(-34),662),(X(410),662),(X(66),B+60),(X(-66),B+60)],a,b) for a,b in((168,206),(-206,-168))]+[bx(X(-36),X(420),-200,200,640,664)]); part('gears','upper','dark',[bx(-615,-450,195,420,640,820),bx(X(-100),X(0),285,350,B-190,B+230)])
    for s_ in(1,-1): part('wing_'+'lr'[s_<0],'shield','paint',['extrude2d(%s,-20,6)'%pts(ccw(wing))],place=PW+(' | scale(1,-1,1)' if s_<0 else ''))
    part('front','shield','paint',['extrude2d(%s,-20,6)'%pts(ccw(front))],place=PF); part('fenders','shield','paint',[bx(X(140),X(600),s_*332-5,s_*332+5,B-390,B-190) for s_ in(1,-1)])
    U=UP
    part('lower','lower','paint',[bx(-476,-324,-500,500,432+U,524+U),bx(-330,250,-190,190,440+U,524+U),c('y',53,430,760,-300,474+U,5),c('y',53,-760,-430,-300,474+U,5)]+[bx(-330,60,s_*721-22,s_*721+22,400+U,500+U) for s_ in(1,-1)])
    part('apron','lower','paint',[bx(345,357,-690,690,232+U,645+U)])
    part('tyre','wheel','rubber',[c('y',R,806,990,0,R,12)]); part('disc','wheel','paint',[c('y',ri+4,790,996,0,R,10),c('y',90,996,1030,0,R,6)])
    for s_,n in((1,'l'),(-1,'r')):
        PL=(' | scale(1,-1,1)' if s_<0 else '')+' | rot(0,%g,%g) | move(%g,%g,%g)'%(-PIT,-s_*YAW,HX,s_*HY,HZ)
        part('trail_'+n+'_tube','trail_'+n,'paint',[c('x',60,-2540-LONG,40,0,0,5)]+([bx(-1420,-1140,-92,92,50,190)] if s_>0 else []),place=PL); part('spade_'+n,'trail_'+n,'paint',[side([(a-LONG,b) for a,b in[(-2660,182),(-2540,-20),(-2502,-116),(-2580,-226),(-2470,-116),(-2500,20)]],-230,230)],place=PL)
        if s_<0: part('tow_bar','trail_r','paint',[bx(-3040-LONG,-2540-LONG,130,170,12,46)],place=PL)
if L==3: out[HEAD:]=[]; far()
os.makedirs(sys.argv[2],exist_ok=True)
with open(OUT+'.sculta','w',newline='\n') as f: f.write('\n'.join(out)+'\n')
sys.exit(subprocess.call([os.environ.get('SCULTA_EXE') or 'sculta','eval','--scene','--strict','--no-fs','--out',OUT+'.glb',OUT+'.sculta']))
