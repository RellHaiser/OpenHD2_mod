"""The shape of the German 2 cm Flak 38 with its shield, for Sculta (https://github.com/wrong-nebula/sculta).

    python tools/flak38_source.py LEVEL DIR [GROUP ...]

writes DIR/Flak38_LEVEL.sculta and has Sculta (SCULTA_EXE, or `sculta` from the PATH) make DIR/Flak38_LEVEL.glb of it, which tools/build_flak38.py reads.

LEVEL   0 to 3, the full gun to the plain shapes of `far`. The same description with fewer sides, fewer bevels and without the small parts
GROUP   only these: base (stands still), mount (turns), right (turns: what the gunner has around him), cradle (tilts), gun (runs back), view (the sight as
        the player sees it)

Millimetres, x to the muzzle from the axis about which the gun turns, y to the left, z up from the ground, the gun level. It tilts about (TX, TZ).
"""
import math,os,subprocess,sys
L=int(sys.argv[1]); OUT=os.path.join(sys.argv[2],'Flak38_%d'%L); WANT=sys.argv[3:]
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
MATS={'paint':('FlakPaint',(.42,.36,.22),.1,.6),'low':('LowPaint',(.42,.36,.22),.1,.6),'floor':('Floor',(.25,.22,.15),.4,.6),'gun':('GunSteel',(.05,.05,.055),.8,.45),'barrel':('Barrel',(.05,.05,.055),.8,.45),
 'steel':('BareSteel',(.42,.41,.39),1,.38),'pad':('Pad',(.03,.03,.03),0,.8),'brass':('Brass',(.45,.31,.12),1,.35),'net':('Net',(.3,.28,.2),0,.9),'glass':('Glass',(.05,.07,.09),0,.1)}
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
    f={'x':'cyl(%g,%g,segs=4,axis="x",at=(%g,%g,%g))'%(r,h+2,x+s*(h/2-1),y,z),'y':'cyl(%g,%g,segs=4,axis="y",at=(%g,%g,%g))'%(r,h+2,x,y+s*(h/2-1),z),'z':'cyl(%g,%g,segs=4,at=(%g,%g,%g))'%(r,h+2,x,y,z+s*(h/2-1))}[ax]
    return (0,Small(f))
def polar(r,a): return (r*math.cos(math.radians(a)),r*math.sin(math.radians(a)))
def arc(r,a0,a1,n): return [polar(r,a0+(a1-a0)*i/n) for i in range(n+1)]
def sector(r0,r1,a0,a1,n): return arc(r1,a0,a1,n)+arc(r0,a1,a0,n)
def fil(p,r,n=3):
    """A polygon with its corners rounded by `r` (one for all, or one each)."""
    n=[n,max(2,n-1),2,1][L]; o=[]
    for i,q in enumerate(p):
        rr=r[i] if isinstance(r,(list,tuple)) else r
        a,b=p[i-1],p[(i+1)%len(p)]; u=(a[0]-q[0],a[1]-q[1]); v=(b[0]-q[0],b[1]-q[1]); lu,lv=math.hypot(*u),math.hypot(*v)
        if not rr or L==3: o.append(q); continue
        u=(u[0]/lu,u[1]/lu); v=(v[0]/lv,v[1]/lv); h=math.acos(max(-1,min(1,u[0]*v[0]+u[1]*v[1])))/2
        if h>1.54: o.append(q); continue
        t=min(rr/math.tan(h),lu*.48,lv*.48); rr=t*math.tan(h); A=(q[0]+u[0]*t,q[1]+u[1]*t); B=(q[0]+v[0]*t,q[1]+v[1]*t)
        m=(u[0]+v[0],u[1]+v[1]); k_=rr/math.sin(h)/math.hypot(*m); C=(q[0]+m[0]*k_,q[1]+m[1]*k_)
        a0=math.atan2(A[1]-C[1],A[0]-C[0]); d=math.atan2(B[1]-C[1],B[0]-C[0])-a0; d=(d+math.pi)%(2*math.pi)-math.pi
        o+=[(C[0]+rr*math.cos(a0+d*j/n),C[1]+rr*math.sin(a0+d*j/n)) for j in range(n+1)]
    return o
def turned(e,a): return '%s | rot(0,0,%g)'%(e,a)
def ys(s,a,b): return (s*a,s*b) if s>0 else (s*b,s*a)            # the span a..b (a<b) of the side s
FLOOR=260                                                # the turntable's floor; the feet are screwed out
TX,TZ=322,860                                            # the trunnions: the middle of the two large rings
BORE=895
FOOT=1012                                                # the feet's distance from the middle
FEET=(52,-52,180)
# ============================== the platform: three arms with their feet
def base():
    g='base'
    part('ring_base',g,'low',[mv(rz([(392,152),(500,152),(506,158),(506,214),(484,234),(392,234)],36),0,0,0)])
    front=fil([(400,-262),(560,-176),(720,-84),(FOOT-20,-66),(FOOT+76,-40),(FOOT+76,40),(FOOT-20,66),(720,84),(560,176),(400,262)],[0,60,90,30,40,40,30,90,60,0])
    rear=fil([(396,-318),(480,-250),(600,-118),(740,-78),(FOOT+50,-66),(FOOT+50,66),(740,78),(600,118),(480,250),(396,318)],[0,90,140,60,0,0,60,140,90,0],5)
    hole=[(2,plan(fil([(512,-96),(668,-34),(668,34),(512,96)],16,3),120,260)),(2,plan(fil([(706,-36),(800,-32),(800,32),(706,36)],12,3),160,260))]
    for i,a in enumerate(FEET):
        arm=front if i<2 else rear
        it=[bev(plan(arm,140,228),6)]
        if i<2: it+=[(1,bx(800,812,-44,44,222,252)),(1,mv('cyl(26,10,segs=%d,axis="x")'%S(12),806,0,252)),(1,cx(12,806,900,0,250,10)),(1,bx(884,894,-30,30,222,262))]
        else: it+=[(0,turned('bx(-8,8,-95,95,227,231)',38)+' | move(690,0,0)'),(0,turned('bx(-8,8,-95,95,227,231)',-38)+' | move(690,0,0)')]
        it+=[cz(58,132,240,FOOT,0,16),(1,cz(44,240,250,FOOT,0,14))]
        part('arm_%d'%i,g,'low',it,hole if i<2 else [],' | rot(0,0,%g)'%a)
        u=lambda s: [(FOOT-190,s*60,196),(FOOT-190,s*104,196),(FOOT-178,s*116,196),(FOOT-72,s*116,196),(FOOT-60,s*104,196),(FOOT-60,s*56,196)]
        part('arm_handles_%d'%i,g,'low',[(1,tube(u(s),7.5,6)) for s in(1,-1)],(),' | rot(0,0,%g)'%a)
        x=FOOT
        screw=[(0,20),(17,20)]+([c for z in range(68,130,15) for c in((17,z),(20.5,z+5),(17,z+10))] if L==0 else [])+[(17,300),(0,300)]
        part('jack_%d'%i,g,'steel',[mv(rz(screw,8),x,0,0)],(),' | rot(0,0,%g)'%a)
        knob=[(0,292),(30,292),(31,304),(27,308),(31,312),(31,321),(27,325),(29,332),(20,338),(0,338)] if L<2 else [(0,292),(30,292),(30,336),(0,336)]
        part('jack_top_%d'%i,g,'low',[mv(rz(knob,10),x,0,0),mv(rz([(0,0),(84,0),(90,5),(88,10),(44,20),(30,34),(28,64),(0,64)] if L<2 else [(0,0),(88,0),(86,10),(30,34),(28,64),(0,64)],16),x,0,0)],(),' | rot(0,0,%g)'%a)
    # the spade below the rear arm
    r=lambda x0,x1,y,z: '(%g,[(%g,%g),(%g,%g),(%g,%g),(%g,%g)])'%(z,x0,-y,x1,-y,x1,y,x0,y)
    part('spade',g,'low',['loft([%s])'%','.join([r(1150,1172,128,30),r(1118,1150,84,120),r(1056,1130,62,190),r(1050,1108,62,225)]),(1,side([(1100,225),(1132,214),(1196,46),(1172,40)],-13,13))],(),' | rot(0,0,180)')
    # the eyes for the trailer, and star handles, between the arms
    for i,a in enumerate((0,116,-116)):
        part('lug_%d'%i,g,'low',[bx(496,566,-46,46,158,222),(1,bx(560,590,-34,-20,150,214)),(1,bx(560,590,20,34,150,214)),(1,cy(9,-52,52,576,176,8))],(),' | rot(0,0,%g)'%a)
        part('star_%d'%i,g,'low',[(1,cx(8,560,622,70,190,8)),(0,mv('box(12,58,15)',622,70,190)),(0,mv('box(12,15,58)',622,70,190))]+([(1,cx(24,615,629,70,190,8))] if L==1 else []),(),' | rot(0,0,%g)'%a)
# ============================== what turns: turntable, side walls, shield
def ring(r0,r1,y0,y1,n=36): return mv(ry([(r0,y0),(r1,y0),(r1,y1),(r0,y1)],n),TX,0,TZ)
def mount():
    g='mount'
    part('turntable',g,'paint',[rz([(0,206),(388,206),(388,240),(476,240),(480,244),(480,252),(474,256),(452,256),(450,254),(0,254)],44)]+[(0,'cyl(5,7,segs=5,at=(%.1f,%.1f,256))'%polar(463,30*i+4)) for i in range(12)])
    part('floor',g,'floor',[cz(449,250,FLOOR,0,0,44)])
    t=math.radians
    top=[(TX+232*math.cos(t(a)),TZ+232*math.sin(t(a))) for a in([-26+i*158/S(20) for i in range(S(20)+1)])]
    tail=fil([(105,905),(30,848),(-505,848),(-505,806),(-352,768),(-222,640),(-205,560),(-232,440),(-410,300),(-410,256),(432,256)],[110,60,0,8,40,90,50,120,30,0,0])
    wall=top+tail
    front_=fil([(390,336),(404,500),(352,586),(190,560),(132,500),(120,336)],[34,40,30,40,30,34]); rear_=fil([(62,336),(28,556),(-112,556),(-150,466),(-292,336)],[34,34,40,60,26])
    high_=fil([(36,650),(8,792),(-178,792),(-186,704),(-112,650)],26)
    for s,n in((1,'l'),(-1,'r')):
        a,b=ys(s,150,164); r0,r1=ys(s,146,182)
        part('wall_'+n,g,'paint',[bev(side(wall,a,b),2.5),ring(191,235,r0,r1),(1,bx(-400,430,*ys(s,160,200),254,271)),(1,bx(-505,20,*ys(s,146.5,176),838,852)),(2,bx(96,108,*ys(s,162,178),270,600))]
            +[rivet(x,s*188,271,'z',1,7,5) for x in(-370,-250,-130,-10,110,230,350,410)]+[rivet(x,s*176,z,'y',s,6,4) for x,z in((-470,845),(-380,845),(-290,845))],
            ['cyl(192,60,segs=%d,axis="y",at=(%d,%g,%d))'%(S(36),TX,s*165,TZ)]+[side(p,a-5,b+5) for p in(front_,rear_,high_)])
        # the holes' turned-in edges
        if L<2: part('wall_rims_'+n,g,'paint',[(1,side(p,*ys(s,163,174))+' | cut(side(%s,-300,300))'%pts([(cx_+(x-cx_)*k1,cz_+(z-cz_)*k2) for x,z in p])) for p in(front_,rear_) for cx_,cz_,k1,k2 in[((min(x for x,_ in p)+max(x for x,_ in p))/2,(min(z for _,z in p)+max(z for _,z in p))/2,.945,.94)]])
        part('ring_bolts_'+n,g,'paint',[(0,Small('cyl(6,8,segs=5,axis="y",at=(%.1f,%g,%.1f))'%(TX+213*math.cos(t(a)),s*183,TZ+213*math.sin(t(a))))) for a in(0,60,120,180,240,300)])
    part('cross',g,'paint',[bx(396,426,-152,152,262,330),(1,cy(20,-152,152,-60,300,10)),bx(-404,-372,-152,152,258,330),(1,cx(26,-360,390,0,322,12)),(1,cy(15,-152,152,396,420,8))])
    # the plate over the walls' ends; battery box, pedestal and drum of the sight's arm
    part('bridge',g,'paint',[bx(-512,-282,-186,186,852,862)])
    part('battery',g,'paint',[bev(bx(-508,-292,-58,172,860,974),5),(1,bev(bx(-500,-300,-50,164,970,984),4)),(1,cz(24,980,1004,-400,56,10)),(1,cz(13,980,998,-450,110,8)),(1,cz(13,980,998,-350,110,8)),(0,bx(-511,-507,10,110,906,936))])
    part('pedestal',g,'paint',[bev(side(fil([(-500,861),(-280,861),(-296,900),(-318,1112),(-352,1160),(-448,1160),(-478,1110),(-484,900)],[0,0,20,30,40,40,30,20]),-184,-64),5),(1,bx(-440,-350,-190,-184,900,1060)),(1,bx(-508,-286,-182,-60,858,874))],[(1,'cyl(80,100,segs=%d,axis="y",at=(-400,-10,1166))'%S(24))])
    part('drum',g,'paint',[mv(ry([(0,24),(58,24),(68,16),(70,8),(70,-62),(76,-64),(76,-120),(70,-122),(70,-186),(0,-186)] if L<2 else [(0,24),(66,24),(74,-60),(74,-186),(0,-186)],24),-400,0,1166)]+[rivet(-400+44*math.cos(a),24,1166+44*math.sin(a),'y',1,6,4) for a in(0.5,1.55,2.6,3.6,4.7,5.8)])
    # the traverse: gear box, flat wheel, upright handle
    part('traverse_box',g,'paint',[bev(bx(-566,-404,-112,70,268,372),6),bx(-420,-396,-130,130,262,326),(1,cz(48,372,388,-500,-50,16)),cz(34,370,572,-500,-50,16),(1,cz(44,556,574,-500,-50,16)),(1,cx(9,-600,-560,30,320,8)),(1,cx(26,-612,-598,30,320,8))])
    part('traverse_wheel',g,'paint',[mv(rz([(0,572),(96,572),(108,580),(104,594),(88,598),(84,594),(40,594),(36,602),(0,602)] if L<2 else [(0,572),(108,574),(106,596),(0,600)],26),-500,-50,0),(1,bx(-560,-530,-150,-110,574,590))])
    part('traverse_handle',g,'steel',[cz(9,586,640,-556,-140,10)])
    part('traverse_grip',g,'pad',[mv(rz([(0,600),(13,600),(16,606),(16,704),(12,714),(0,714)],12),-556,-140,0)])
    # the magazines' tray on the left wall, with three in it
    tr=fil([(-300,560),(-50,560),(-50,800),(-300,800)],[14,14,8,8])
    part('tray',g,'paint',[bx(-302,-48,162,168,562,806),bx(-302,-48,164,372,556,563)]+['yz(%s,%g,%g)'%(pts(fil([(164,556),(372,556),(372,600),(270,650),(240,800),(164,806)],[0,20,14,50,20,0])),x,x+5) for x in(-302,-53)]
        +[(1,ro('bx(-140,140,166,174,-5,5)',0,a,0)+' | move(-175,0,684)') for a in(41,-41)]+[(1,cy(8,152,184,x,824,8)) for x in(-90,-260)])
    for i in range(3 if L<2 else 1): part('spare_%d'%i,g,'gun',[mv(magazine(1),-497+(0,5,-3)[i],116+(0,14,6)[i],-262+66*i)] if L<2 else [bx(-290,-62,176,500,566,760)])
    part('toolbox',g,'paint',[bev(bx(440,560,66,250,300,440),5),(1,bev(bx(436,564,62,254,436,452),4)),(1,cy(8,70,130,500,466,8)),(0,bx(556,566,110,130,410,446)),(0,bx(556,566,190,210,410,446)),bx(424,446,96,140,310,420)])
    part('strut',g,'paint',[(2,rod((-196,-190,320),(196,-190,600),18,10)),(1,bx(-222,-176,-206,-164,290,336)),(1,bx(176,216,-206,-164,580,622))])
    part('catch',g,'paint',[(1,bx(452,470,160,180,560,660)),(1,rod((462,176,650),(500,196,640),7,8)),(1,rod((470,176,570),(440,190,480),9,8)),(0,cy(14,164,192,20,440,10)),(0,rod((20,188,440),(40,190,360),8,8))])
    # the gunner's seat, its back rest, a tray for his feet
    P=' | rot(0,0,%g) | move(%g,%g,0)'%(-YAW,SEAT[0],SEAT[1])
    part('seat',g,'gun',['loft([(402,%s),(422,%s),(430,%s)])'%tuple(pts(fil([(-150-d,-150-d),(118+d,-132-d),(118+d,132+d),(-150-d,150+d)],36,4)) for d in(-16,0,-7))],(),P)
    part('seat_frame',g,'paint',[bx(-120,96,-24,24,378,404),rod((-150,-60,388),(-30,-60,388),14,10)],(),P)
    part('seat_arm',g,'paint',[(2,rod((SEAT[0]+40,SEAT[1],388),(-300,-330,322),24,12)),(2,rod((-300,-330,322),(-250,-180,300),24,12)),(1,cy(34,-207.5,-164,-250,300,14))])
    b=[(-150,-60,388),(-196,-60,392),(-226,-60,420),(-262,-60,560),(-292,-58,680),(-296,-40,716),(-292,0,728)]
    part('back_tube',g,'paint',[tube(b if L<2 else [b[0],b[2],b[4],b[6]],13,10),(1,cx(20,-160,-128,-60,388,10)),(0,bx(-166,-146,-104,-88,380,396)),(1,cy(8,-112,-40,-150,388,8))],(),P)
    part('back_pad',g,'pad',['loft([%s])'%','.join('(%g,%s)'%(z,pts(fil([(-296+a,-150+d),(-262-abs(a)*.4,-130+d),(-262-abs(a)*.4,130-d),(-296+a,150-d)],[14,8,8,14],3))) for z,a,d in((672,4,14),(684,0,0),(772,0,0),(786,4,14)))],(),P)
    part('foot_tray',g,'floor',[bx(-90,170,-750,-200,248,258),(1,bx(164,176,-750,-200,248,300)),(1,bx(-90,176,-756,-744,248,290))])
    part('foot_tray_arm',g,'paint',[bx(-40,-10,-740,-380,236,249),bx(110,140,-740,-360,236,249)])
    shield(g)
SEAT=(-725,-465); YAW=10                                  # the seat's middle, and how far it looks to the right
def shield(g):
    up=lambda e: e+' | rot(0,-32,0) | move(724,0,850)'
    T=7
    left_low=fil([(163,330),(640,330),(640,850),(163,850)],[0,26,0,0]); left_up=fil([(163,-2),(640,-2),(606,520),(163,520)],[0,0,46,0])
    right_low=fil([(-163,330),(-400,330),(-640,560),(-640,850),(-163,850)],[0,16,16,0,0]); right_up=fil([(-163,-2),(-640,-2),(-628,226),(-268,226),(-244,250),(-236,520),(-163,520)],[0,0,40,14,14,12,0])
    for n,lo,hi in(('l',left_low,left_up),('r',right_low,right_up)):
        s=1 if n=='l' else -1
        q=lambda y,z,u=0: [(0,Small((up if u else str)('cyl(5,5,segs=4,axis="x",at=(%g,%g,%g))'%((2 if u else 725.5),s*(y+dy),z+dz)))) for dy in(-13,13) for dz in(-13,13)]
        part('shield_'+n,g,'paint',[yz(lo,724-T,724),up(yz(hi,-T,0))]+q(215,420)+q(215,700)+q(560,700)+(q(560,420) if s>0 else [])+[x for y,z in((210,60),(590,60)) for x in q(y,z,1)[:2]],[(1,bx(700,740,-206,-198,400,430))] if s<0 else [])
        ey=lambda y,z: up(tube([(0,s*(y-12),z),(20,s*(y-9),z),(20,s*(y+9),z),(0,s*(y+12),z)],3.2,4))
        part('shield_eyes_'+n,g,'paint',[(0,ey(y,z)) for y,z in(((250,110),(590,110),(560,470)) if s>0 else((250,110),(590,110),(590,190)))])
        wing=fil([(452,1294),(640,1122),(792,930),(806,872),(796,760),(752,560),(694,338),(664,338),(704,560),(716,840),(690,880),(430,1290)],[10,60,80,60,60,120,8,8,60,30,60,8])
        part('wing_'+n,g,'paint',[side(wing,*ys(s,157,163.5))]+[x for a,b in((560,1168),(664,1060),(752,880),(742,700),(702,460)) for x in((0,Small(bx(a-20,a+20,*ys(s,163,169),b-9,b+9))),)])
        # what holds it: struts from the wall
        part('shield_stays_'+n,g,'paint',[(1,bx(520,722,*ys(s,168,192),800,812)),(1,side([(420,404),(720,420),(720,436),(420,424)],*ys(s,158,184))),(1,rod((470,s*196,1000),(612,s*196,1022),13,8)),(1,bx(440,484,*ys(s,180,206),968,1024))])
def magazine(k_=0):
    """Its middle at x = TX, sticking out to the left, a little bent."""
    z=BORE; w=113
    sec=[(62,0,32),(150,-2,32),(260,-12,32),(360,-28,32),(420,-41,31)]
    if L>0: sec=[sec[0],sec[2],sec[4]]
    body='loft([%s]) | rot(90,0,0) | scale(1,-1,1)'%','.join('(%g,%s)'%(y,pts([(TX-w,z+d-h),(TX+w,z+d-h),(TX+w,z+d+h),(TX-w,z+d+h)])) for y,d,h in sec)
    if L>1 or k_ and L: return body
    ribs=['loft([%s]) | rot(90,0,0) | scale(1,-1,1)'%','.join('(%g,%s)'%(y,pts([(x-7,z+d+f*(h-1)),(x+7,z+d+f*(h-1)),(x+4,z+d+f*(h+4)),(x-4,z+d+f*(h+4))][::int(f)])) for y,d,h in [(80,0,32),*sec[1:-1],(404,-37,31)]) for x in range(TX-90,TX+91,30) for f in((1,) if k_ or L else(1,-1))]
    return '(%s | add([%s]))'%(body,', '.join('(%s)'%r for r in ribs)+(', bx(%g,%g,416,425,%g,%g)'%(TX-w-4,TX+w+4,z-76,z-6)))
# ============================== what tilts, and stays when the gun runs back
def cradle():
    g='cradle'
    t=math.radians
    for s,n in((1,'l'),(-1,'r')):
        sec=[(TX+r*math.cos(t(a)),TZ+r*math.sin(t(a))) for r,a in[(182,198+i*150/S(16)) for i in range(S(16)+1)]+[(150 if 214<a<332 else 160,a) for a in[348-i*150/S(16) for i in range(S(16)+1)]]]
        part('ring_'+n,g,'steel',[ring(176,187.5,*ys(s,140,177))])
        part('sector_'+n,g,'paint',[side(sec,*ys(s,142,152)),(1,bx(208,436,*ys(s,96,143),706,718))]+[(0,Small('cyl(6,8,segs=5,axis="y",at=(%.1f,%g,%.1f))'%(TX+166*math.cos(t(a)),s*154,TZ+166*math.sin(t(a))))) for a in(212,235,258,281,304,327)])
    part('trough',g,'paint',[yz([(-104,752),(104,752),(104,836),(94,836),(94,762),(-94,762),(-94,836),(-104,836)],-70,640),(1,bx(150,500,-100,100,712,754)),(1,cx(20,-60,620,64,735,10)),(1,cx(20,-60,620,-64,735,10))])
    part('front_box',g,'paint',[bev(bx(560,668,-108,108,744,841),8),(1,bev(bx(590,650,-122,122,770,812),5)),(1,cy(13,-146,146,620,800,10)),(1,bev(bx(500,566,-70,70,828,840),6)),(0,cz(9,840,872,640,60,8)),(0,cz(9,840,872,640,-60,8))])
    # the shield's middle plate goes with the gun
    p=[(520,1240),(754,985),(764,800),(702,622)]; u=lambda a,b: (lambda d: (d[1]/math.hypot(*d)*7,-d[0]/math.hypot(*d)*7))((b[0]-a[0],b[1]-a[1]))
    c=[u(p[0],p[1]),(-6.5,-1),(-6.6,1.6),u(p[2],p[3])]; prof=p+[(a+dx,b+dz) for (a,b),(dx,dz) in zip(p,c)][::-1]
    part('middle_plate',g,'paint',[side(prof,-151,151)]+[(0,Small('cyl(5,5,segs=5,axis="x",at=(%g,%g,%g))'%(x,y,z))) for x,y,z in((764,-120,830),(764,120,830),(761,-120,870),(761,120,870))],['cyl(66,120,segs=%d,axis="x",at=(760,0,%d))'%(S(24),BORE)])
    part('plate_stays',g,'paint',[(1,bx(650,758,s*96-8,s*96+8,792,804)) for s in(1,-1)])
def gun():
    g='gun'; b=BORE
    part('sleeve',g,'gun',[mv(rx([(0,470),(52,470),(52,772),(50,776),(45,776),(45,955),(47,958),(47,980),(43,986),(0,986)] if L<2 else [(0,470),(52,470),(52,774),(46,776),(46,984),(0,984)],20),0,0,b)]+[(1,cz(9,b+38,b+56,930,0,8)),(1,bev(bx(500,560,-30,30,b+40,b+82),6))])
    hid=[(0,1890),(22.5,1890),(22.5,1902),(20,1905),(20,1908),(23.5,1912),(24,1940),(25.5,1985),(40,2108),(40,2112),(33,2112),(20,1990),(0,1990)]
    slots=[ro('bx(1932,1976,-6,6,12,40)',a,0,0) for a in(0,90,180,270)]
    part('barrel',g,'barrel',[mv(rx([(0,980),(24,980),(24,1010),(22.5,1300),(19,1892),(0,1892)],16),0,0,b)])
    part('flash_hider',g,'barrel',[mv(rx(hid if L<2 else [(0,1890),(22,1890),(24,1960),(40,2110),(32,2110),(18,1990),(0,1990)],16),0,0,0)+(' | cut([%s])'%', '.join(slots) if L==0 else '')],(),' | move(0,0,%g)'%b)
    part('receiver',g,'gun',[bev(bx(-130,520,-47,47,b-58,b+44),4),(1,bx(205,440,-60,-44,b-42,b+36)),bev(bx(196,448,44,74,b-46,b+42),5),(1,bx(-150,-90,-38,38,b-50,b+30)),(1,bx(-100,190,-53,-46,b-20,b+4)),(1,bx(-100,190,46,53,b-20,b+4))]
        +[rivet(x,s*47,b+z,'y',s,6,4) for s in(1,-1) for x in(-70,40,120,480) for z in(-44,30)],[(1,bx(216,430,-70,-40,b-30,b+26))])
    part('bolt',g,'steel',[(1,bx(214,432,-52,-38,b-31,b+27)),(0,cx(12,226,420,-47,b-2,8))])
    tb=[(0,30),(30,30),(30,60)]+([c for x in(150,270,390) for c in((30,x),(33.5,x+3),(33.5,x+11),(30,x+14))] if L==0 else [])+[(30,520),(24,528),(0,528)]
    part('recoil_tube',g,'gun',[mv(rx(tb,12),0,0,b+72),(1,cx(20,-60,34,0,b+72,12)),bev(bx(474,540,-34,34,b+36,b+84),5),(1,bx(20,60,-30,30,b+38,b+76))])
    part('cocking_handle',g,'gun',[(1,cx(9,-190,-120,0,b-6,8)),(1,cy(11,-48,48,-192,b-6,10))])
    part('magazine',g,'gun',[magazine()])
# ============================== what the gunner has around him on the right: the game hides it from his own eyes
def right():
    g='right'
    # the elevation: gear case on the wall, wheel, crank
    case=fil([(-60,700),(-60,812),(-130,842),(-300,846),(-452,838),(-482,800),(-478,742),(-420,700),(-300,690),(-200,650),(-110,650)],[30,30,30,20,30,40,40,30,60,50,40])
    sm=lambda p,k_: [(-268+(x+268)*k_,762+(z-762)*k_) for x,z in p]
    part('gear_case',g,'paint',['loft([%s]) | rot(90,0,0)'%','.join('(%g,%s)'%(y,pts(sm(case,f))) for y,f in((164,1),(186,1),(194,.95),(204,.90))),(1,side(fil([(-120,712),(-120,790),(-240,800),(-240,700)],22),-216,-200)),(1,side(fil([(-250,720),(-250,810),(-320,814),(-320,716)],18),-214,-200)),(1,cy(20,-250,-200,-160,752,12)),(0,cy(26,-262,-246,-160,752,8))])
    W=WHEEL
    part('elevation_wheel',g,'paint',[mv(ry([(0,-262),(34,-262),(38,-252),(86,-252),(102,-254),(106,-246),(106,-232),(0,-230)] if L<2 else [(0,-258),(104,-252),(106,-232),(0,-230)],24),W[0],0,W[1]),cy(30,-234,-198,W[0],W[1],14)]
        +[(0,'bx(%g,%g,-255,-248,-6,6) | rot(0,%g,0) | move(%g,0,%g)'%(46,78,a,*W)) for a in range(0,360,45)])
    h=(W[0]+HANDLE[0],W[1]+HANDLE[1])
    part('crank',g,'steel',[(1,mv(ro('bx(0,%g,-268,-260,-12,12)'%math.hypot(*HANDLE),0,-math.degrees(math.atan2(HANDLE[1],HANDLE[0])),0),W[0],0,W[1])),cy(8,-300,-258,*h,8),(1,cy(20,-270,-256,*W,12))])
    part('crank_grip',g,'pad',[mv(ry([(0,-388),(11,-388),(15,-380),(15,-284),(12,-276),(0,-276)][::-1],12),h[0],0,h[1])])
    # the sight's arm and head
    part('arm',g,'paint',[bev(side(fil([(-470,1166),(-452,1220),(-400,1240),(-330,1222),(-70,1204),(-58,1190),(-62,1160),(-80,1148),(-330,1110),(-400,1092),(-452,1112)],[30,30,40,40,8,8,8,10,40,40,30]),-262,-190),6),(1,cy(52,-276,-256,-400,1166,18)),(1,cy(22,-290,-256,-150,1180,12)),(0,tube([(-250,-226,1222),(-200,-226,1262),(-150,-226,1250),(-120,-226,1206)],5,6))])
    part('link',g,'paint',[(1,rod((-110,-226,1166),(-176,-172,858),12,10)),(1,rod((-126,-213,1090),(-146,-197,1000),17,10)),(1,bx(-196,-156,-190,-150,842,872))])
    part('head',g,'gun',[bev(bx(-150,-70,-420,-256,1160,1216),6),(1,cx(34,-60,-20,-310,1190,14)),(1,cx(26,-180,-140,-390,1186,12)),(1,cz(16,1210,1240,-120,-440,10)),(1,bx(-260,-140,-452,-428,1196,1222)),(1,cy(14,-470,-416,-110,1190,10))])
    part('hood',g,'gun',[bx(-190,-60,-388,-296,1212,1312)],[bx(-200,-50,-382,-302,1220,1306)])
    part('hood_glass',g,'glass',[(1,mv(ro('box(2,82,112)',0,38,0),-124,-342,1263))])
    part('telescope',g,'gun',[mv(rx([(0,-600),(24,-600),(30,-594),(30,-540),(26,-534),(26,-470),(17,-430),(15,-300),(15,-180),(19,-176),(19,-130),(0,-130)] if L<2 else [(0,-600),(29,-598),(28,-480),(16,-420),(16,-130),(0,-130)],14),0,-440,1250),(1,bx(-268,-200,-450,-430,1218,1240))])
    part('eyepiece',g,'pad',[(1,mv(rx([(0,-628),(16,-628),(30,-634),(34,-628),(30,-610),(24,-598),(0,-598)],14),0,-440,1250))])
    # the gunner's own plate, leaning back, cut out for the sight
    pl=lambda e: e+' | rot(0,%.3f,0) | move(122,0,650)'%-math.degrees(math.atan2(250,760))
    H=math.hypot(250,760)
    part('own_plate',g,'paint',[pl(yz(fil([(-250,0),(-560,0),(-770,150),(-770,H-60),(-700,H),(-478,H),(-478,520),(-284,520),(-284,H),(-250,H-30)],[8,20,30,60,90,8,16,16,8,40]),-5,1)),(1,pl(yz([(-500,150),(-508,150),(-508,500),(-500,500)],0,4)))]
        +[(0,Small(pl('bx(0,5,%g,%g,%g,%g)'%(y-38,y+38,z-10,z+10)))) for y,z in((-504,210),(-504,440))])
    part('own_plate_stays',g,'paint',[(1,rod((560,-222,1080),(20,-300,942),13,10)),(1,bx(92,120,-330,-160,700,716)),(1,rod((700,-560,720),(94,-560,712),10,8))])
    # the basket for the cases
    hoop=lambda y,r=9: mv(ry([(218+r*math.cos(a),y+r*math.sin(a)) for a in[2*math.pi*i/[5,4,4,4][L] for i in range([5,4,4,4][L])]],22),TX,0,TZ)
    e=lambda a: (TX+140*max(-1,min(1,1.35*math.cos(a))),-402-165*max(0,min(1,1.5*math.sin(a))),716)
    part('basket',g,'paint',[hoop(-200),hoop(-402)]+[(2,rod((TX+218*math.cos(a),-200,TZ+218*math.sin(a)),(TX+218*math.cos(a),-402,TZ+218*math.sin(a)),7,6)) for a in(.5,2.6,3.8,5.6)]
        +[tube([e(math.pi*i/12) for i in([0,2,3,4,8,9,10,12] if L<2 else[0,3,9,12])],8,8),(1,tube([(TX-60,-402,650),(TX-60,-480,590),(TX-60,-560,716)],6,6)),(1,tube([(TX+60,-402,650),(TX+60,-480,590),(TX+60,-560,716)],6,6)),(1,bx(TX+150,TX+186,-206,-178,960,990)),(1,bx(TX-190,TX-150,-206,-178,960,990))])
    if L<2:
        n=[10,6][L]; m=[3,2][L]
        def net(name,P,turns,a0,a1,k_,wrap,m=m):
            """Two families of slanting threads over the surface P(angle, 0..1)."""
            W_=[]
            for f in(1,-1):
                for i in range(k_):
                    c=[]
                    for j in range(m+1):
                        s=j/m; a=a0+(a1-a0)*(i+.5)/k_+f*turns*s*(a1-a0)/k_
                        if not wrap and not a0<=a<=a1: continue
                        c.append(P(a,s))
                    if len(c)>1: W_.append('sweep(circle2d(2.3,segs=3),%s)'%pts(c))
            for h in range(0,len(W_),24): part('%s_%d'%(name,h//24),g,'net',[W_[h]+' | add([%s])'%', '.join('(%s)'%x for x in W_[h+1:h+24])] if len(W_[h:h+24])>1 else [W_[h]])
        cyl_=lambda a,s: (TX+217*math.cos(a),-202-198*s,TZ+217*math.sin(a))
        hood=lambda a,s: tuple((1-s)*u+s*v+w_*4*s*(1-s) for u,v,w_ in zip((TX+217*math.cos(a),-402,TZ+217*math.sin(a)),e(a),(0,-26,30)))
        bag=lambda a,s: tuple((1-s)*u+s*v+w_*4*s*(1-s) for u,v,w_ in zip((TX+217*math.cos(a),-402,TZ-217*math.sin(a)*(.66+.34*math.sin(a))-0),e(a),(0,-30,-62)))
        net('net_ring',cyl_,2.4,0,2*math.pi,n+n//2,True,2); net('net_top',hood,2.2,0,math.pi,n,False); net('net_bag',bag,2.2,0.02,math.pi-.02,n,False)
        part('cases',g,'brass',[mv(ro(rx([(0,-69),(13,-69),(14.2,-62),(13.5,34),(10.6,44),(10.6,69),(0,62)],8),a,b_,c),x,y,z) for a,b_,c,x,y,z in((0,4,20,300,-452,611),(0,-6,-35,372,-470,618),(0,8,75,330,-500,640),(0,-3,-8,336,-440,640))] if L==0 else [])
WHEEL=(-380,808); HANDLE=(-75,62)
# ============================== the sight in the player's view, by itself, about his line of sight (y = EYE[1], z = EYE[2])
EYE=(155,-330,1172)
def view():
    g='view'; y,z=EYE[1:]; x=EYE[0]+250
    part('view_hood',g,'gun',[bev(bx(x,x+90,y-60,y+60,z-48,z+50),4),(0,bev(bx(x-5,x+8,y-63,y+63,z-51,z+53),2)),(0,bx(x+20,x+74,y-67,y-58,z-20,z+20)),(0,cy(13,y+58,y+80,x+44,z-6,14)),(0,cy(9,y+78,y+90,x+44,z-6,14))]
        +[(0,Small('cyl(3,4,segs=6,axis="x",at=(%g,%g,%g))'%(x-5,y+a*58.5,z+1+b*47.5))) for a in(1,-1) for b in(1,-1)],[bx(x-20,x+120,y-54,y+54,z-43,z+45)])
    part('view_mount',g,'gun',[bev(bx(x+10,x+80,y-48,y+48,z-78,z-46),5),(0,bev(bx(x+24,x+66,y-26,y+26,z-240,z-76),5)),(0,cx(17,x-30,x+12,y-28,z-66,16)),(0,cx(8,x-41,x-28,y-28,z-66,12)),(0,cx(12,x-20,x+12,y+28,z-66,14)),(0,cy(14,y+46,y+70,x+40,z-66,14))])
    part('view_lens',g,'glass',[(0,cx(8.5,x-21.5,x-20,y+28,z-66,14))])
def far():
    """Level 3: what is left of it at 45 m, in plain shapes."""
    for i,a in enumerate(FEET): part('arm_%d'%i,'base','low',[plan([(400,-240),(720,-80),(FOOT+70,-60),(FOOT+70,60),(720,80),(400,240)],140,232),'cyl(28,320,segs=5,at=(%d,0,170))'%FOOT,'cyl(88,18,segs=6,at=(%d,0,9))'%FOOT],(),' | rot(0,0,%g)'%a)
    part('ring_base','base','low',['cyl(500,90,segs=14,at=(0,0,190))']); part('spade','base','low',[bx(-1170,-1080,-90,90,30,200)])
    part('turntable','mount','floor',['cyl(470,24,segs=14,at=(0,0,248))'])
    r=[(TX+232*math.cos(math.radians(a)),TZ+232*math.sin(math.radians(a))) for a in(-26,20,65,110,140)]; w_=r+[(30,848),(-505,848),(-505,806),(-352,768),(-215,600),(-232,440),(-410,300),(-410,256),(432,256)]
    for s,n in((1,'l'),(-1,'r')): part('wall_'+n,'mount','paint',[side(w_,*ys(s,150,178))],['cyl(188,80,segs=10,axis="y",at=(%d,%g,%d))'%(TX,s*165,TZ),side([(390,336),(390,560),(190,560),(120,336)],-300,300),side([(62,336),(28,556),(-112,556),(-292,336)],-300,300)])
    part('battery','mount','paint',[bx(-508,-284,-184,172,852,980),bx(-480,-320,-184,-64,970,1160),'cyl(74,210,segs=8,axis="y",at=(-400,-80,1166))'])
    part('traverse','mount','paint',[bx(-566,-400,-112,70,268,372),'cyl(36,230,segs=5,at=(-500,-50,480))','cyl(106,26,segs=8,at=(-500,-50,586))'])
    part('tray','mount','paint',[bx(-302,-48,162,360,556,780)]); part('spares','mount','gun',[bx(-290,-62,240,500,566,760)]); part('toolbox','mount','paint',[bx(436,564,62,254,300,452)])
    P=' | rot(0,0,%g) | move(%g,%g,0)'%(-YAW,SEAT[0],SEAT[1])
    part('seat','mount','gun',[bx(-150,118,-146,146,402,430),bx(-298,-264,-146,146,672,786)],(),P); part('seat_arm','mount','paint',['rod((%g,%g,388),(-270,-190,310),24,4)'%SEAT,bx(-90,190,-790,-200,240,256)]); part('back_tube','mount','paint',['rod((-150,-60,388),(-290,-50,690),14,4)'],(),P)
    up=lambda e: e+' | rot(0,-32,0) | move(724,0,850)'
    part('shield_l','mount','paint',[yz([(157,330),(640,330),(640,850),(157,850)],714,724),up(yz([(157,-2),(640,-2),(606,520),(157,520)],-10,0))]); part('shield_r','mount','paint',[yz([(-157,330),(-400,330),(-640,560),(-640,850),(-157,850)],714,724),up(yz([(-157,-2),(-640,-2),(-628,226),(-244,226),(-236,520),(-157,520)],-10,0))])
    for s,n in((1,'l'),(-1,'r')): part('wing_'+n,'mount','paint',[side([(452,1294),(640,1122),(806,900),(796,760),(694,338),(664,338),(716,840),(430,1290)],*ys(s,155,165))])
    part('gear_case','right','paint',[side([(-60,700),(-60,812),(-130,842),(-452,838),(-482,760),(-420,700),(-150,650)],-206,-164),'cyl(106,40,segs=9,axis="y",at=(%d,-240,%d))'%WHEEL]); part('crank','right','steel',['cyl(14,120,segs=4,axis="y",at=(%d,-325,%d))'%(WHEEL[0]+HANDLE[0],WHEEL[1]+HANDLE[1])])
    part('arm','right','paint',[side([(-460,1200),(-400,1236),(-60,1200),(-60,1150),(-400,1096)],-262,-190)]); part('hood','right','gun',[bx(-190,-70,-420,-262,1160,1318),'cyl(24,480,segs=5,axis="x",at=(-380,-440,1250))'])
    part('own_plate','right','paint',['yz(%s,-7,1) | rot(0,%.3f,0) | move(122,0,650)'%(pts([(-250,0),(-560,0),(-770,150),(-770,740),(-700,800),(-478,800),(-478,520),(-284,520),(-284,800),(-250,770)]),-math.degrees(math.atan2(250,760)))])
    part('basket','right','net',['cyl(222,205,segs=9,axis="y",at=(%d,-302,%d))'%(TX,TZ),bx(TX-140,TX+140,-566,-400,610,724)])
    part('trough','cradle','paint',[bx(-70,660,-104,104,740,840)]); part('middle_plate','cradle','paint',[side([(520,1240),(754,985),(764,800),(702,622),(690,628),(752,802),(742,980),(512,1232)],-151,151)])
    part('ring_l','cradle','paint',[side([(150,840),(200,730),(322,682),(444,730),(494,840),(460,800),(322,722),(184,800)],*ys(s,140,176)) for s in(1,-1)])
    part('gun_','gun','gun',[bx(-150,540,-47,47,BORE-58,BORE+90),'cyl(50,520,segs=7,axis="x",at=(724,0,%d))'%BORE,'rx([(0,970),(24,970),(20,1900),(24,1950),(40,2110),(0,2100)],6) | move(0,0,%d)'%BORE,bx(TX-113,TX+113,62,420,BORE-60,BORE+30)])
if L==3: far()
else:
    base(); mount(); cradle(); gun(); right()
    if L==0: view()
os.makedirs(sys.argv[2],exist_ok=True)
with open(OUT+'.sculta','w',newline='\n') as f: f.write('\n'.join(out)+'\n')
sys.exit(subprocess.call([os.environ.get('SCULTA_EXE') or 'sculta','eval','--scene','--strict','--no-fs','--out',OUT+'.glb',OUT+'.sculta']))
