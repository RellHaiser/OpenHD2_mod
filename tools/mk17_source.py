"""The shape of the US Navy's twin .50 on its ring, the Mark 17 mount of the PT boats, for Sculta (https://github.com/wrong-nebula/sculta).

    python tools/mk17_source.py LEVEL DIR [GROUP ...]

writes DIR/Mk17_LEVEL.sculta and has Sculta (SCULTA_EXE, or `sculta` from the PATH) make DIR/Mk17_LEVEL.glb of it, which tools/build_mk17.py reads.

LEVEL   0 to 3, the full mount to the plain shapes of `far`. The same description with fewer sides, fewer bevels and without the small parts
GROUP   only these: gun (the left one, its middle at y = 0), cradle, cradle_s, swivel_s, mount, mount_s, tub_s, round

Millimetres, x to the muzzles from the ring's middle, y to the left, z up from the ring's lower face, the guns level. The groups in _s are the left half
of what is alike on both sides: the build script mirrors them, and the gun. The cradle tilts about (TX, BORE); the tub stands still.
"""
import math,os,subprocess,sys
L=int(sys.argv[1]); OUT=os.path.join(sys.argv[2],'Mk17_%d'%L); WANT=sys.argv[3:]
out=[]; w=out.append
def S(n):                       # segments of a round of n at this level
    return max([n,round(n*.62),round(n*.4),round(n*.25)][L],[7,6,4,4][L])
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
def plan(p,a,b): return 'extrude2d(%s,%g,%g)'%(pts(p),a,b)
def loop(p): return list(p)+[p[0]] if p[0][0]>0 and p[-1][0]>0 else p     # (revolve would close it to the axis)
def rx(p,n): return 'rx(%s,%d)'%(pts(loop(p)),S(n))
def ry(p,n): return 'ry(%s,%d)'%(pts(loop(p)),S(n))
def rz(p,n): return 'revolve(%s,segs=%d)'%(pts(loop(p)),S(n))
def rod(p,q,r,n=12): return 'rod((%.2f,%.2f,%.2f),(%.2f,%.2f,%.2f),%g,%d)'%(*p,*q,r,S(n))
def tube(p,r,n=10): return 'sweep(circle2d(%g,segs=%d),%s)'%(r,S(n),pts(p))
def bev(e,wd,edges='sharp',at=0,segs=1):          # bevelled only down to level `at`
    return e if L>at else '%s | bevel(%s,%g%s)'%(e,edges,wd,'' if segs==1 else ',segs=%d'%segs)
def mv(e,x,y,z): return '(%s | move(%.2f,%.2f,%.2f))'%(e,x,y,z)
def ro(e,x,y,z): return '(%s | rot(%.4f,%.4f,%.4f))'%(e,x,y,z)
MATS={'brass':('Brass',(.45,.31,.12),1,.35),'paint':('NavyGrey',(.30,.33,.38),.1,.6),'gun':('GunSteel',(.05,.05,.055),.8,.45),'steel':('BareSteel',(.42,.41,.39),1,.38),
 'pad':('Pad',(.03,.03,.03),0,.8),'wood':('WoodGrip',(.23,.13,.06),0,.6),'tub':('TubPaint',(.32,.34,.37),0,.7),'red':('RedLabel',(.5,.04,.03),0,.5),'round':('Cartridge',(.45,.31,.12),1,.35),'canvas':('Canvas',(.42,.40,.33),0,.9),'floor':('TubFloor',(.2,.2,.2),0,.8)}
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
def rivet(x,y,z,ax,s=1,r=4.5,h=2.2):
    f={'x':'cyl(%g,%g,segs=5,axis="x",at=(%g,%g,%g))'%(r,h+2,x+s*(h/2-1),y,z),'y':'cyl(%g,%g,segs=5,axis="y",at=(%g,%g,%g))'%(r,h+2,x,y+s*(h/2-1),z),'z':'cyl(%g,%g,segs=5,at=(%g,%g,%g))'%(r,h+2,x,y,z+s*(h/2-1))}[ax]
    return (0,Small(f))
def polar(r,a): return (r*math.cos(math.radians(a)),r*math.sin(math.radians(a)))
def arc(r,a0,a1,n): return [polar(r,a0+(a1-a0)*i/n) for i in range(n+1)]
def sector(r0,r1,a0,a1,n): return arc(r1,a0,a1,n)+arc(r0,a1,a0,n)
def left(e): return '%s | cut(bx(-900,900,-900,0,-900,900))'%e          # the left half of something round
BORE,TX=677,323
GUN=82.5                                                 # the guns' distance from the middle
B=BORE
SIGHT=B+150
RING=56                                                  # the segments of the large rounds
# ============================== the gun: receiver, jacket, barrel (its middle at y = 0, fed from the left)
def gun():
    bb=B
    part('receiver','gun','gun',[bev(yz([(-37,bb-66),(37,bb-66),(37,bb+47),(-37,bb+47)],-70,455),2.5),
        bev(bx(-74,-52,-41,41,bb-60,bb+50),3),(1,bx(120,440,37,42,bb-62,bb-22)),(1,bx(120,440,-42,-37,bb-62,bb-22)),
        (1,bx(20,115,37,40.5,bb-58,bb+8)),
        bev(bx(432,500,-41,41,bb-58,bb+44),6),(1,bev(bx(446,486,-46,46,bb-40,bb+26),4,'vertical'))]
        +[rivet(x,37,z,'y',1) for x,z in((-50,bb+30),(-10,bb+30),(40,bb+34),(90,bb+34))]
        +[rivet(x,42,z,'y',1) for x in(140,232,324,416) for z in(bb-52,bb-32)]+[rivet(460+d,46,bb+z,'y',1,5,3) for d,z in((-6,14),(14,14),(14,-28),(-6,-28))],
        [(1,bx(150,350,20,60,bb-14,bb+10)),(1,bx(150,350,-60,-20,bb-14,bb+10)),(1,bx(-40,118,33,60,bb-7,bb-1))])
    part('cover','gun','gun',[bev(yz([(-36,bb+45),(36,bb+45),(36,bb+58),(28,bb+67),(-28,bb+67),(-36,bb+58)],112,448),1.5),(1,bx(-66,110,-33,33,bb+45,bb+53)),
        (1,cy(8,-44,44,446,bb+56,10)),(0,bev(bx(118,150,-12,12,bb+64,bb+75),3)),(0,bx(212,300,-30,30,bb+66,bb+70)),(0,cz(9,bb+52,bb+56,40,0,8)),(0,bx(-50,-14,-14,14,bb+52,bb+60))]
        +[rivet(x,y,bb+67,'z',1,4,2) for x in(180,) for y in(-18,18)])
    part('feed_lips','gun','gun',[(2,bx(240,410,s*36,s*58,bb+20,bb+27) if s>0 else bx(240,410,-46,-36,bb+20,bb+27)) for s in(1,-1)]
        +[(1,bx(x,x+8,36,56,bb+22,bb+50)) for x in(240,402)])
    # the jacket, slotted all round (each slot lies in one of its 18 faces); the barrel's end in its bearing
    slots=[(0,'bx(%g,%g,-3.7,3.7,19.5,40) | rot(%g,0,0) | move(0,0,%g)'%(x-17,x+17,60*row+10,bb)) for row in(0,1,2,4,5) for i in range(9) for x in[552+76*i+(38 if row%2 else 0)] if x<1200]
    jk=[(0,498),(33,498),(33,512),(30,516),(30,534),(24.5,538),(24.5,1226),(26.5,1228),(26.5,1246),(24,1250),(20,1250),(20,1236),(0,1236)]
    part('jacket','gun','gun',[mv('rx(%s,%d)'%(pts(jk),[18,12,8,5][L]),0,0,bb)],slots)
    part('barrel_','gun','steel',[mv(rx([(0,1234),(13.5,1234),(13.5,1262),(12,1265),(6.5,1265),(6.5,1245),(0,1245)],14),0,0,bb)])
    # the charging handle, on the outside
    part('charger','gun','gun',[(1,side([(150,bb-18),(212,bb-18),(222,bb-4),(214,bb+14),(150,bb+6)],40,50)),(1,cy(8,46,60,204,bb-2,10))])
    part('charger_knob','gun','wood',[mv(ry([(0,58),(10,58),(13,64),(14.5,84),(14,104),(11,118),(6,122),(0,122)],14),204,0,bb-2)])
    # what holds it to the slides
    part('gun_lugs','gun','steel',[(2,cy(8,-46,46,548,B-52,10)),(1,cy(6,-46,46,132,B-72,8))])
    part('gun_foot','gun','gun',[(2,side([(446,B-52),(560,B-40),(562,B-66),(446,B-69)],-20,20)),(1,bx(118,146,-16,16,B-82,B-62))])
# ============================== the cradle: tilts, stays when a gun jumps back
BZ=B-80                                                  # the bearers' height
def cradle():
    # on the middle line: the link chute (a flat drum between the guns), the front sight's bracket, the back plate
    part('chute','cradle','paint',[mv(ry([(0,-30),(115,-30),(115,-33),(122.5,-33),(122.5,33),(115,33),(115,30),(0,30)] if L<2 else [(0,-31),(122,-31),(122,31),(0,31)],28),TX,0,B)]
        +[(1,bx(168,250,s*33-3,s*33+3,B+44,B+90)) for s in(1,-1)]+[(1,bx(164,172,-36,36,B+66,B+92)),(1,cz(8,B+80,SIGHT-9,174,0,10)),(0,cz(11,B+88,B+100,174,0,6))]
        )
    part('sight_bead','cradle','gun',[(1,mv(rz([(0,-20),(1.6,-20),(1.6,-4),(4,-2),(4.6,1),(3.5,3.6),(0,4.6)],10),174,0,SIGHT))])
    t=[(585,BZ),(632,BZ),(585,B+62),(588,B+84),(556,B+84),(552,B+66)]
    part('front_bracket','cradle','paint',[yz([(-44,BZ-6),(44,BZ-6),(11,B+78),(-11,B+78)],562,575),(1,side([(566,BZ),(618,BZ),(582,B+66),(566,B+66)],-4,4)),
        bx(545,590,-15,15,B+62,B+90),(0,cy(10,-22,22,568,B+76,10)),(0,cy(5,-28,28,568,B+76,6)),(1,cz(7,B+86,SIGHT-49,568,0,8))],
        [(1,yz([(-22,BZ+20),(22,BZ+20),(8,B+30),(-8,B+30)],540,566))])
    ring=lambda r,t,n: 'torus(%g,%g,segs=%d,rings=3) | rot(0,90,0) | move(568,0,%g)'%(r,t,S(n),SIGHT)
    part('ring_sight','cradle','gun',[(2,ring(48,1.9,26)),(1,ring(25,1.4,18)),(0,ring(5,1.3,8))]+[(1,'rod((568,%.2f,%.2f),(568,%.2f,%.2f),1.2,3)'%(5*math.cos(a),SIGHT+5*math.sin(a),48*math.cos(a),SIGHT+48*math.sin(a))) for a in[math.pi/2*i for i in range(4)]])
    part('front_cross','cradle','paint',[bev(bx(570,594,-140,140,BZ-13,BZ+13),3)]+[(1,cx(15,592,620,y,BZ,12)) for y in(42,-42,124,-124)])
    # the back plate: two caps over the guns' ends, joined below
    bp=[bev(bx(-138,-72,s*83-54,s*83+54,B-62,B+62),7) for s in(1,-1)]
    bp+=[bev(bx(-134,-86,-40,40,B-62,B-8),5),(1,bev(side([(-134,B+60),(-72,B+60),(-72,B+78),(-96,B+84),(-134,B+74)],-137,-29),3)),(1,bev(side([(-134,B+60),(-72,B+60),(-72,B+78),(-96,B+84),(-134,B+74)],29,137),3))]
    bp+=[(1,cy(9,-34,34,-104,B+72,12)),(0,cy(14,-14,18,-104,B+72,14))]
    part('back_plate','cradle','paint',bp,[bx(-84,-60,s*83-43,s*83+43,B-70,B+54) for s in(1,-1)])
    part('buffers','cradle','paint',[mv(rx([(0,-172),(16,-172),(22,-168),(24,-160),(24,-134),(0,-134)],12),0,s*83,B-2) for s in(1,-1)])
    part('safety','cradle','gun',[(1,bx(-141,-133,-42,42,B-48,B-14)),(0,bx(-154,-140,-14,-4,B-40,B-20))])
    part('safety_','cradle','red',[(0,bx(-142,-138,12,34,B-42,B-34))])
    # the low trigger: a bar across, with chequered ends; its fork
    part('low_trigger','cradle','paint',[bev(bx(-178,-168,-124,124,B+58,B+70),3),(1,cy(7,-60,60,-150,B+44,8)),(1,bev(side([(-176,B+66),(-166,B+66),(-138,B+36),(-138,B-6),(-150,B-6),(-154,B+36)],-26,26),3))],[(1,bx(-190,-130,-12,12,B-10,B+52))])
    part('support_bar','cradle','paint',[bx(-164,-124,-166,166,BZ-24,BZ+12),(1,cx(9,-170,-118,42,BZ+4,10)),(1,cx(9,-170,-118,-42,BZ+4,10)),(1,cz(16,BZ-46,BZ-20,-142,0,10))]
        +[],[(1,bx(-180,-110,s*83-24,s*83+24,BZ-2,BZ+30)) for s in(1,-1)])
    part('cradle_lights','cradle','brass',[(0,bx(-166,-163,-22,22,BZ-18,BZ-2))])
def cradle_s():
    g='cradle_s'
    for i,y in enumerate((42,124)):
        part('bearer_%d'%i,g,'paint',[cx(9,-130,590,y,BZ,10),(1,cx(12.5,196,452,y,BZ,10))])
        part('bearer_bright_%d'%i,g,'steel',[(1,cx(9.6,480,556,y,BZ,10))])
    part('slides',g,'paint',[bx(520,560,28,138,BZ-13,BZ+13)]+[(1,side([(524,BZ),(558,BZ),(556,B-42),(540,B-38),(528,B-46)],y-5,y+5)) for y in(36+4,130-4)]
        +[bx(108,156,28,138,BZ-12,BZ+12),(1,bx(222,250,34,132,BZ-10,BZ+10)),(1,bx(398,426,34,132,BZ-10,BZ+10))],
        [(1,bx(500,580,58,108,BZ-30,BZ+30)),(2,bx(90,170,60,106,BZ-4,BZ+30))])
    part('shock_units',g,'paint',[(1,cx(12,-60,100,y,BZ-26,8)) for y in(70,97)])
    # the grip: a socket on the support bar, black hose over a hoop, its stay
    path=[(-146,154,B-40),(-146,154,B+80),(-143,154,B+104),(-134,154,B+128),(-119,154,B+150),(-98,154,B+168),(-73,154,B+180),(-46,154,B+186),(-20,154,B+187)]
    if L>1: path=[path[0],path[1],path[3],path[5],path[8]]
    part('grip',g,'pad',[tube(path,13.5,12)])
    part('grip_socket',g,'paint',[cz(18,BZ-28,B-34,-146,154,12),(1,cx(15,-22,-12,154,B+187,12)),(1,side([(-22,B+190),(-8,B+190),(-6,B+100),(-20,B+92)],150,158)),(1,bev(bx(-92,-8,118,160,B+82,B+94),3)),(1,side([(-90,B+84),(-20,B+84),(-20,B+94),(-84,B+122)],118,124)),(0,cx(9,-12,-2,154,B+187,6))])
    # the high trigger
    part('high_trigger',g,'paint',[(1,side([(-98,B+92),(-76,B+92),(-80,B+196),(-94,B+196)],88,100)),(1,bx(-104,-90,72,140,B+190,B+214)),(1,cy(8,66,130,-88,B+98,10)),(1,bx(-100,-74,60,68,B+76,B+110))])
    # the upper ammunition guide: a collar on an arm. The scoop swivels in it, about the trunnions, and hangs over the box whatever the guns do
    part('guide_arm',g,'paint',[bx(252,290,120,216,BZ-8,BZ+8),bx(356,394,120,216,BZ-8,BZ+8),(1,bx(252,394,197,217,BZ-10,BZ+4)),(1,side([(260,BZ),(280,BZ),(260,B-10),(244,B-10)],199,211)),(1,side([(366,BZ),(386,BZ),(402,B-10),(386,B-10)],199,211))])
    half=lambda y0,y1,r0,r1: mv(ry([(r0,y0),(r1,y0),(r1,y1),(r0,y1)],20),TX,0,B)
    part('guide_collar',g,'paint',[half(198,214,82,97),half(168,204,82,86)]+[(1,half(214,219,82,92))],
        [bx(200,460,150,206,B+34,B+140),(1,bx(200,460,206,240,B-140,B-52))])
    part('guide_rim',g,'steel',[(1,half(219,221.8,84,94))],[(1,bx(200,460,206,240,B-140,B-52))])
    part('guide_bolts',g,'brass',[(1,cy(13,206,221,TX+105*math.cos(math.radians(a)),B+105*math.sin(math.radians(a)),10)) for a in(12,60,120,168)])
def swivel_s():
    g='swivel_s'
    arch=lambda r,z0: [(r,z0),(r,0)]+[(r*math.cos(t),r*math.sin(t)) for t in[math.pi*i/S(14) for i in range(1,S(14))]]+[(-r,0),(-r,z0)]
    def scoop(d,o0,o1):                                  # (sections across y, each an arch, sinking to the outside)
        s=[(222,90,-70,1.0,3),(262,90,-74,1.0,3),(306,88,-80,.70,-6),(346,84,-86,.30,-22),(366,78,-88,.12,-34)]
        out_=[]
        for y,r,z0,f,dz in s:
            p=[(a,(c*f if c>0 else c)+dz) for a,c in arch(r,z0)]
            if d: p=[(a*(1-d/r),(c-d if c>z0+dz+1 else c-20)) for a,c in p]
            out_.append((y+(o0 if y==222 else o1 if y==366 else 0),p))
        return 'loft([%s]) | rot(90,0,0) | scale(1,-1,1)'%','.join('(%g,%s)'%(y,pts(p)) for y,p in out_)
    win=side([(TX-56,B-31),(TX+56,B-31),(TX+56,B+31),(TX+40,B+57),(TX,B+67),(TX-40,B+57),(TX-56,B+31)],272,420)
    part('guide_scoop',g,'paint',[mv(scoop(0,0,0),TX,0,B)],[mv(scoop(4,-6,-5),TX,0,B),win])
    part('guide_flap',g,'paint',[(1,bx(TX-60,TX+60,347,352,B-49,B-19)),(1,bx(TX-9,TX+9,344,357,B-53,B-1))])
    part('guide_label',g,'red',[(0,bx(TX-20,TX+20,234,252,B+91,B+94.6))])
# ============================== what turns with the ring
PT=375                                                   # the support's tube (25 mm lower than the drawing's 442: the game's guns point 30 degrees down)
def mount():
    g='mount'
    # the pedestal, open to the gunner; its cap with the pivot of the cradle's yoke
    c=[(502,405),(520,432),(560,436),(612,408),(636,PT+20),(632,PT-10),(600,58),(540,58),(494,330)]
    part('pedestal',g,'paint',[side(c,-76,76)],[side([(480,330),(480,404),(520,400),(596,PT+8),(618,PT-10),(589,60),(480,60)],-70,70)]+[(1,bx(585,660,-16,16,40,84))])
    part('yoke_pivot',g,'paint',[rod((352,0,573),(514,0,391),27,14),(1,rod((450,0,463),(477,0,433),34,14)),(1,rod((496,0,411),(530,0,373),35,14)),(1,bx(500,536,-46,46,398,420))])
    part('yoke_bright',g,'steel',[(1,rod((480,0,429),(498,0,409),30,14))])
    part('yoke_block',g,'paint',[(1,side([(316,B-70),(392,B-70),(400,B-104),(380,B-128),(328,B-120)],-24,24))])
    p=[(612,-250,PT),(612,250,PT)]
    part('tube_collar',g,'paint',[(1,cy(27,-84,84,612,PT,14))])
    fl=[(0,-262),(18,-262),(86,-130),(86,130),(18,262),(0,262)]
    part('flare',g,'paint',['extrude2d(%s,-2.5,2.5) | rot(0,37,0) | move(622,0,%g)'%(pts(fl),PT-6)],[(1,bx(640,668,-20,20,300,400))])
    part('latch',g,'paint',[(1,rod((556,20,230),(566,20,86),8,10)),(1,cy(8,-50,50,554,238,8)),(0,rod((566,20,86),(567,20,66),4,8))])
    # the back rest and the counterweight behind it
    f=lambda a,b: [(a+dx,y) for dx,y in((228,-262),(196,-262),(120,-254),(60,-226),(22,-176),(4,-110),(0,-50),(0,50),(4,110),(22,176),(60,226),(120,254),(196,262),(228,262))]+[(a+dx+b_,y*(1-b/262.)) for dx,y,b_ in((228,262,0),(196,262,0),(124,254,2),(66,226,4),(30,176,6),(14,110,8),(12,50,8),(12,-50,8),(14,-110,8),(30,-176,6),(66,-226,4),(124,-254,2),(196,-262,0),(228,-262,0))]
    lof=lambda s: 'loft([%s])'%','.join('(%g,%s)'%(z,pts(f(a,b))) for z,a,b in s)
    part('rest_plate',g,'paint',[lof([(-228,-534,10),(150,-534,10),(232,-546,10),(288,-572,10)])])
    part('rest_pad',g,'pad',[mv(lof([(-226,-523,14),(150,-523,14),(228,-534,14),(286,-560,14)]),0,0,0)+' | scale(1,.992,1)'])
    part('rest_roll',g,'pad',[tube([(a+6,y,z) for a,y,z in((-346,-258,284),(-436,-250,286),(-500,-222,288),(-538,-174,290),(-556,-110,291),(-560,-50,292),(-560,50,292),(-556,110,291),(-538,174,290),(-500,222,288),(-436,250,286),(-346,258,284))],15,10)])
    part('rest_edge',g,'pad',[(1,tube([(-306,s*262,-224),(-306,s*262,150),(-318,s*262,230),(-342,s*259,284)],9,6)) for s in(1,-1)])
    part('counterweight',g,'paint',[plan(sector(548,630,152,208,S(40)//3),62,186)])
    # the hopper for the spent cases below the guns; the gunner's feet stand on it
    part('hopper',g,'paint',[bx(322,526,-146,146,-216,-206),(2,bx(522,530,-146,146,-214,96)),(1,bx(322,328,-146,146,-214,-188)),])
    part('seat',g,'pad',[bev(plan([(-430,-120),(-400,-150),(-250,-176),(-196,-160),(-180,-90),(-178,90),(-196,160),(-250,176),(-400,150),(-430,120)],4,34),8)])
    part('seat_frame',g,'paint',[bx(-500,-200,s*90-12,s*90+12,-12,5) for s in(1,-1)]+[(1,bx(-516,-496,-130,130,-60,8))])
    # the hand brake, right
    part('brake',g,'paint',[(1,bx(-186,-120,-592,-552,56,92)),(1,cy(20,-596,-560,-152,110,16)),(1,side([(-160,104),(-146,122),(-36,112),(-30,100),(-40,94)],-568,-558))],place='')
    part('brake_spring',g,'steel',[(0,cy(12,-616,-594,-152,110,12))])
def mount_s():
    g='mount_s'
    n=S(RING)
    part('ring_fixed',g,'paint',[left(rz([(572,0),(634.5,0),(634.5,12),(572,12)],RING))]+[rivet(*polar(620,a),12,'z',1,9,5) for a in range(11,180,22)])
    part('ring_turning',g,'paint',[left(rz([(547,58),(547,16),(603,16),(603,57),(555,57),(555,100),(547,100)],RING))]
        )
    # the tube of the support, from the front down to the ring, and its strut
    pa=[(612,0,PT),(612,226,PT),(610,262,PT-3),(603,292,PT-10),(592,320,PT-20),(577,346,PT-32),(556,372,PT-46),(116,556,62)]
    if L>1: pa=[pa[0],pa[1],pa[3],pa[6],pa[7]]
    part('support_tube',g,'paint',[tube(pa,22,13),(2,rod((604,298,PT-12),(500,300,50),12,10))])
    # ammunition: a curved trough of two boxes, hung from the ring, rollers at its ends
    m=S(RING)//4
    a0,a1=46,137
    part('box',g,'paint',[plan(sector(362,518,a0,a1,m),-176,136)],[plan(sector(367,513,a0+.8,90-.4,m//2),30,150)])
    part('box_rim',g,'paint',[(1,plan(sector(357,362.5,a0,90.6,m//2),118,138))])
    rl=lambda a,z: rod((*polar(372,a),z),(*polar(508,a),z),12,10)
    part('box_rollers',g,'pad',[(1,rl(87.4,122)),(1,rl(a0+3.2,120))])
    # the rear box under its canvas, tied down
    lid=lambda d: sector(351+d,529-d,90.6+d*.09,a1+1-d*.09,m//2)
    part('box_cover',g,'canvas',['loft([%s])'%','.join('(%g,%s)'%(z,pts(lid(d))) for z,d in((104,0),(136,1),(147,10),(152,34)))])
    part('box_hangers',g,'paint',[(1,ro(bx(516,552,-14,14,-176,98),0,0,a)) for a in(56,122)])
    # the lower ammunition guide on its bracket
    q=lambda e: e+' | rot(0,0,63) | move(203,412,0)'      # (x outwards)
    part('low_guide',g,'paint',[q(bx(-84,84,s*50-3,s*50+3,238,290)) for s in(1,-1)]+[q(bx(-86,-80,-52,52,238,290)),q(bx(80,86,-52,52,238,290)),(1,q(bx(84,96,-46,-38,60,292))),(1,q(bx(84,96,38,46,60,292))),(2,q(bx(82,88,-46,46,100,292)))]
        +[(1,q(side([(90,60),(140,60),(120,120),(94,250),(90,250)],s*42-3,s*42+3))) for s in(1,-1)])
    part('low_guide_rollers',g,'pad',[(1,q(rod((-80,s*36,282),(80,s*36,282),9,10))) for s in(1,-1)])
# ============================== the tub's upper end: stands still
FLOOR=-318
def tub_s():
    g='tub_s'
    part('wall',g,'tub',[left(rz([(549,FLOOR),(588,FLOOR),(588,FLOOR+28),(559,FLOOR+32),(559,-14),(549,-14)] if L<2 else [(549,FLOOR),(559,FLOOR),(559,-14),(549,-14)],RING)),])
    part('rim',g,'tub',[left(rz([(543,-15),(654,-15),(654,-1),(543,-1)],RING)),(2,left(rz([(636,-68),(654,-68),(654,-14),(636,-14)],RING)))])
    part('rim_brackets',g,'tub',[(1,side([(557,-92),(560,-92),(640,-64),(640,-12),(557,-12)],-19,19)+' | rot(0,0,%g)'%a) for a in range(15,180,30)])
    part('floor',g,'floor',[plan(arc(551,0,180,S(20)),FLOOR-4,FLOOR)]+[(1,bx(-470,470,y,y+62,FLOOR-2,FLOOR+18)) for y in(8,96,184)]+[])
def cartridge():
    """A round in its link, the bullet ahead, about its middle; the belt runs to the right, to the guns. Two metres up, by itself."""
    # (the game sees level 1 near by, 2 farther off and in the box)
    n=[6,5,4,4][L]; q=lambda e: '(%s | move(0,0,2000))'%e; v=lambda p: 'rx(%s,%d)'%(pts(p),n)
    part('round_case','round','round',[q(v([(0,-69),(10,-69),(9.6,8),(7.1,18),(6.8,32),(4.6,51),(0,69)]))])      # (the bullet's copper is painted)
    part('round_link','round','gun',[q('cyl(11.8,22,segs=%d,axis="x",at=(-32,0,0))'%n)]+[(0,q(bx(-42,2,-22,0,6.5,9)))])
def far():
    """Level 3: what is left of the mount at 60 m, in plain shapes."""
    part('gun_','gun','gun',[bx(-72,498,-41,41,B-64,B+62),'cyl(26,750,segs=5,axis="x",at=(870,0,%d))'%B])
    part('cradle_','cradle','paint',['cyl(122,64,segs=8,axis="y",at=(%d,0,%d))'%(TX,B),bx(-172,-72,-136,136,B-86,B+72),bx(-130,600,-130,130,BZ-10,BZ+10),side([(560,BZ),(612,BZ),(582,B+90),(556,B+90)],-16,16)])
    part('grip','cradle_s','pad',['bx(-160,-132,140,168,%d,%d)'%(B-60,B+150),'bx(-150,-20,140,168,%d,%d)'%(B+150,B+188)])
    part('guide','swivel_s','paint',[yz([(170,B-70),(366,B-86),(366,B-20),(262,B+92),(170,B+92)],TX-88,TX+88)])
    part('pedestal','mount','paint',[side([(500,410),(560,436),(636,390),(600,58),(540,58)],-76,76),'rod((352,0,585),(530,0,390),32,5)'])
    part('flare','mount','paint',['extrude2d(%s,-3,3) | rot(0,37,0) | move(622,0,%g)'%(pts([(0,-262),(86,-130),(86,130),(0,262)]),PT-6)])
    part('rest','mount','pad',[plan(sector(500,552,152,208,3),-225,300)]); part('weight','mount','paint',[plan(sector(552,630,152,208,3),62,186)]); part('seat','mount','pad',[bx(-500,-180,-150,150,-10,34)]); part('hopper','mount','paint',[bx(322,530,-146,146,-216,-206)])
    part('ring','mount_s','paint',['revolve(%s,segs=20) | cut(bx(-900,900,-900,0,-900,900))'%pts(loop([(547,0),(634,0),(603,57),(555,100),(547,100)]))])
    part('support_tube','mount_s','paint',['sweep(circle2d(24,segs=5),%s)'%pts([(612,0,PT),(608,270,PT-4),(556,372,PT-46),(116,556,62)])])
    part('box','mount_s','paint',[plan(sector(362,518,46,137,4),-176,122)]); part('low_guide','mount_s','paint',['bx(-86,92,-52,52,238,290) | add(bx(80,96,-46,46,60,292)) | rot(0,0,63) | move(203,412,0)'])
    part('wall','tub_s','tub',['revolve(%s,segs=20) | cut(bx(-900,900,-900,0,-900,900))'%pts(loop([(549,FLOOR),(559,FLOOR),(559,-68),(654,-68),(654,-1),(543,-1),(549,-14)]))])
    part('floor','tub_s','floor',['cyl(552,8,segs=12,at=(0,0,%d)) | cut(bx(-900,900,-900,0,-900,900))'%(FLOOR-2)])
if L==3: far()
else: gun(); cradle(); cradle_s(); swivel_s(); mount(); mount_s(); tub_s(); cartridge()
os.makedirs(sys.argv[2],exist_ok=True)
with open(OUT+'.sculta','w',newline='\n') as f: f.write('\n'.join(out)+'\n')
sys.exit(subprocess.call([os.environ.get('SCULTA_EXE') or 'sculta','eval','--scene','--strict','--no-fs','--out',OUT+'.glb',OUT+'.sculta']))
