"""The shape of the German 2 cm Flakvierling 38 with its shields, for Sculta (https://github.com/wrong-nebula/sculta).

    python tools/flakvierling_source.py LEVEL DIR [GROUP ...]

writes DIR/Flakvierling_LEVEL.sculta and has Sculta (SCULTA_EXE, or `sculta` from the PATH) make DIR/Flakvierling_LEVEL.glb of it, which
tools/build_flakvierling.py reads.

LEVEL   0 to 3, the full gun to the plain shapes of `far`. The same description with fewer sides, fewer bevels and without the small parts
GROUP   only these: base (the triangle on three feet) or socket (the ring on a deck), which stand still; mount (turns), near (turns: what the gunner has
        around his head), cradle (tilts), gun (one of the four, the upper left one; the others are its mirror images), view (the sight as the player sees it)

Millimetres, x to the muzzles from the axis about which the gun turns, y to the left, z up from the ground, the guns level. They tilt about (0, TZ).
The sizes are those of the drawings in the US Army's manual TM E9-228 of 1943.
"""
import math,os,subprocess,sys
L=int(sys.argv[1]); OUT=os.path.join(sys.argv[2],'Flakvierling_%d'%L); WANT=sys.argv[3:]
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
def euler(R): return [math.degrees(v) for v in(math.atan2(R[2][1],R[2][2]),-math.asin(max(-1,min(1,R[2][0]))),math.atan2(R[1][0],R[0][0]))]
def plate(p,t):
    """A flat plate through the points `p` (to the left about its face), `t` thick to its back."""
    sub=lambda a,b: [u-v for u,v in zip(a,b)]; cr=lambda a,b: [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]; dot=lambda a,b: sum(u*v for u,v in zip(a,b))
    un=lambda a: [v/math.sqrt(dot(a,a)) for v in a]
    n=[0,0,0]
    for i in range(len(p)): n=[a+b for a,b in zip(n,cr(sub(p[i],p[0]),sub(p[(i+1)%len(p)],p[0])))]
    n=un(n); u=un(sub(p[1],p[0])); v=cr(n,u); R=[[u[i],v[i],n[i]] for i in range(3)]
    return 'extrude2d(%s,%g,0) | rot(%.4f,%.4f,%.4f) | move(%.2f,%.2f,%.2f)'%(pts([(dot(sub(q,p[0]),u),dot(sub(q,p[0]),v)) for q in p]),-t,*euler(R),*p[0])
def both(f):                                             # a part for each side: f(s, name's end), s = 1 on the left
    for s,n in((1,'l'),(-1,'r')): f(s,n)
def about(e,a): return ro(e,0,-a,0)+' | move(0,0,%g)'%TZ # what lies ahead of the trunnions, raised by a
TZ=996                                                   # the trunnions
GY,GZ=337,140                                            # the bores, from the middle and from the trunnions
DECK=275                                                 # the underside of what turns
FRONT,REAR=394,-425                                      # its housing
FEET=((650,1015),(650,-1015),(-1600,0))
SEAT=(-1230,-30)
WHEEL=(-815,1100); HANDLE=(-100,24)
TRAVERSE=(-836,138,1090); TILT=36
# ============================== the lower carriage: a triangle on three feet, or a ring on a deck
def foot(i,x,y,g='base'):
    screw=[(0,20),(24,20),(24,90),(0,90)]
    part('jack_%d'%i,g,'steel',[mv(rz(screw,10),x,y,0)])
    part('pad_%d'%i,g,'low',[mv(rz([(0,0),(118,0),(125,6),(120,14),(44,36),(38,66),(0,66)] if L<2 else [(0,0),(125,0),(120,14),(40,40),(38,66),(0,66)],16),x,y,0)])
    part('jack_house_%d'%i,g,'low',[mv(rz([(0,84),(56,84),(56,206),(33,212),(33,244),(0,244)],12),x,y,0)])
def base():
    g='base'
    tri=fil([(660,-560),(660,560),(575,622),(250,622),(-930,172),(-1690,152),(-1770,84),(-1974,58),(-1974,-58),(-1770,-84),(-1690,-152),(-930,-172),(250,-622),(575,-622)],[24,24,30,90,120,40,40,16,16,40,40,120,90,30])
    part('triangle',g,'low',[bev(plan(tri,98,190),5)],[(2,'cyl(340,200,segs=%d,at=(0,0,140))'%S(32))])
    part('cover',g,'low',[mv(rz([(345,186),(652,186),(652,214),(642,214),(640,197),(345,197)],32),0,0,0)])
    for i,s in enumerate((1,-1)):
        x,y=FEET[i]
        arm=fil([(600,540),(690,960),(650,1072),(600,1040),(300,580)],[0,40,40,30,0])
        part('carrier_%d'%i,g,'low',[bev(plan([(a,s*b) for a,b in arm][::s],108,186),6),(1,bx(520,672,*ys(s,548,640),92,204)),(1,cz(30,190,222,590,s*600,12)),(1,cz(16,222,240,590,s*600,6))])
        part('carrier_pads_%d'%i,g,'pad',[(1,ro('bx(-60,60,-48,48,196,206)',0,0,s*8)+' | move(500,%g,0)'%(s*560))])
        # the ratchet bar of the levelling screw, the hooks for the trailer, the spirit level
        part('level_bar_%d'%i,g,'low',[(1,tube([(x,y,226),(x-40,y-s*60,232),(x-60,y-s*300,232),(x-58,y-s*330,214)],11,8)),(1,cy(20,y-52,y+52,x,226,10))])
        part('hooks_%d'%i,g,'low',[(1,bx(x+30,x+92,y-44,y-26,110,196)),(1,bx(x+30,x+92,y+26,y+44,110,196)),(1,cy(9,y-48,y+48,x+76,150,8))])
    part('rear_top',g,'low',[(1,bx(-1560,-1330,-92,92,188,199)),(1,cz(26,190,250,-1240,0,12)),(1,bx(-1940,-1800,-34,34,188,202)),(1,cz(20,190,232,-1850,0,10)),(1,tube([(-1600,0,240),(-1560,80,238),(-1420,150,236),(-1330,152,226)],11,6))])
    part('level',g,'low',[(1,cx(26,652,676,-420,150,12))])
    for i,(x,y) in enumerate(FEET): foot(i,x,y)
    part('ring_low',g,'low',[mv(rz([(330,182),(424,182),(430,196),(430,214),(410,222),(410,261),(330,261)],28),0,0,0)])
def socket():
    g='socket'
    part('socket',g,'low',[mv(rz([(0,-96),(540,-96),(540,-58),(534,-52),(470,-50),(446,-30),(430,60),(430,196),(424,204),(410,214),(410,262),(0,262)],40),0,0,0)]
        +[(1,Small(turned('cyl(15,16,segs=6,at=(505,0,-46))',30*i))) for i in range(12)]+[(1,turned('bx(428,520,-6,6,-54,60)',30*i+15)) for i in range(12)]+[(0,Small(turned('cyl(9,10,segs=6,at=(421,0,209))',30*i+15))) for i in range(12)])
# ============================== what turns: housing, equilibrator, platforms, seats, shields
def dome(d=0,a0=20,a1=96,r=420): return [(r_*math.cos(math.radians(a)),TZ+r_*math.sin(math.radians(a))) for r_ in(r+d,) for a in[a0+(a1-a0)*i/S(16) for i in range(S(16)+1)]]
def mount():
    g='mount'
    part('turntable',g,'paint',[mv(rz([(0,262),(404,262),(404,278),(0,278)],32),0,0,0),bx(REAR-4,FRONT+4,-196,196,DECK+5,DECK+12)])
    prof=lambda d: [(REAR+45-d,DECK),(FRONT+d,DECK)]+dome(d,a1=126)+[(REAR-d,1216),(REAR-d,800),(REAR+45-d,700)]
    part('housing',g,'paint',[side(prof(0),-180,180)])
    def wall(s,n):
        part('wall_'+n,g,'paint',[bev(side(prof(12),*ys(s,179,188)),2),(1,mv(ry([(398,s*186),(414,s*186),(414,s*199),(398,s*199)][::s],36),0,0,TZ))]
            +[rivet(x,s*188,z,'y',s,7,4) for x,z in((-400,1130),(-400,880),(-340,480),(-340,320),(370,320),(370,560),(370,800),(20,320))])
        # doors, bearings and shafts of the trigger gear
        part('wall_fittings_'+n,g,'paint',[(1,bev(bx(230,330,*ys(s,187,197),330,430),3)),(1,bx(-60,40,*ys(s,187,200),470,530)),(1,cy(16,s*187,s*236,-270,560,8)),(1,cx(9,-330,300,s*212,560,8)),(1,bx(-346,-326,*ys(s,186,224),540,580)),(1,bx(286,306,*ys(s,186,224),540,580)),
            (1,rod((-270,s*230,560),(-330,s*230,470),8,8)),(1,rod((180,s*212,560),(230,s*214,470),7,6))])
        # the gusset with its tube, on which the shield hangs
        part('gusset_'+n,g,'paint',[(2,yz([(s*a,b) for a,b in((186,DECK+4),(470,DECK+4),(470,330),(352,470),(186,560))][::s],398,408)),(1,bx(300,402,*ys(s,186,470),DECK+2,DECK+14)),cz(27,DECK+4,540,426,s*330,12),(1,cz(33,500,524,426,s*330,12))])
    both(wall)
    part('hood_seams',g,'paint',[(1,side(dome(7,38,43)+dome(-3,38,43)[::-1],-179,179)),(1,side(dome(7,74,79)+dome(-3,74,79)[::-1],-179,179)),(1,tube([(-120,-46,1406),(-120,-46,1450),(-120,46,1450),(-120,46,1406)],8,6)),(1,bx(FRONT-4,FRONT+9,-150,150,930,1120))]
        +[(0,Small('cyl(6,5,segs=5,axis="x",at=(%g,%g,%g))'%(FRONT+10,y,z))) for y in(-135,135) for z in(945,1025,1105)])
    part('coupling',g,'paint',[side(fil([(236,1300),(330,1240),(362,1392),(330,1430),(298,1412)],[0,0,24,24,24]),150,178),cy(15,150,246,330,1400,12)])
    # ahead: the box for the empty cases, the spring drum over it, the guard round both
    part('case_box',g,'paint',[bev(bx(FRONT-2,826,-176,176,284,545),6),(1,bx(824,836,-168,168,300,530)),(1,bx(832,842,-160,160,352,360)),(1,bx(832,842,-160,160,486,494)),(1,cy(10,-182,182,832,290,8)),(1,bev(bx(FRONT,840,-184,184,540,552),3)),(0,cy(9,176,200,800,470,6)),(0,cy(9,-200,-176,800,470,6))])
    C=(588,690); R=186
    arch=lambda r,z0: [(C[0]-r,z0),(C[0]+r,z0)]+[(C[0]+r*math.cos(math.pi*i/S(16)),C[1]+r*math.sin(math.pi*i/S(16))) for i in range(S(16)+1)]
    part('spring_drum',g,'paint',[bev(side(arch(R,548),-72,62),4),mv(ry([(0,-84),(150,-84),(156,-80),(156,-70),(0,-70)] if L<1 else [(0,-84),(154,-84),(154,-70),(0,-70)],20),C[0],0,C[1]),(1,mv(ry([(0,-96),(32,-96),(34,-82),(0,-82)],10),C[0],0,C[1])),(2,mv(ry([(0,60),(70,60),(68,120),(0,120)],14),C[0],0,C[1])),(1,bx(430,650,60,150,548,640)),(1,side([(470,640),(650,640),(588,780),(500,780)],64,80)),(1,bx(FRONT-4,430,-60,60,640,820)),(1,bx(770,786,-40,30,570,650))]
        +[(1,ro('bx(34,148,-90,-83,-4,4)',0,45*i,0)+' | move(%g,0,%g)'%C) for i in range(8)]+[(0,Small('cyl(7,6,segs=4,axis="x",at=(787,%g,590))'%y)) for y in(-28,-5,18)]+[(0,Small('cyl(8,8,segs=6,axis="y",at=(%g,151,%g))'%(x,z))) for x in(450,630) for z in(570,620)])
    part('guard',g,'paint',[tube([(716,s*226,292),(690,s*230,470),(560,s*232,690),(474,s*214,812),(452,s*170,898)],15,6) for s in(1,-1)]+[bx(438,470,-176,176,868,908),(1,bx(430,500,-180,180,904,914)),(1,plate([(478,-216,806),(478,-150,850),(462,-150,900),(462,-172,900)],6)),(1,plate([(478,150,850),(478,216,806),(462,172,900),(462,150,900)],6))]
        +[(1,bx(FRONT,452,-20,20,872,892))]+[(1,bx(690,740,*ys(s,176,242),284,302)) for s in(1,-1)])
    both(lambda s,n: platform(s,n))
    seat(); shield(g)
def platform(s,n):
    g='mount'; yy=lambda a,b: ys(s,a,b)
    # slats in a frame, the rack for eight magazines ahead of it, the loader's seat at the edge
    part('deck_frame_'+n,g,'paint',[bx(-846,-822,*yy(212,838),296,326),bx(-246,-225,*yy(212,838),296,326),bx(-846,-225,*yy(814,838),296,326),bx(-846,-225,*yy(212,232),296,326),(1,bx(-640,-600,*yy(214,836),290,304)),(1,bx(-440,-400,*yy(214,836),290,304)),(2,bx(-420,-260,*yy(186,240),DECK+2,298))])
    part('deck_'+n,g,'floor',[(1,bx(-828,-240,*yy(a,a+62),304,331)) for a in[238+83*i for i in range(7)]]+([bx(-828,-240,*yy(230,816),306,322)] if L==2 else []))
    part('rack_'+n,g,'paint',[bx(-226,338,*yy(424,660),288,304),bx(-230,-222,*yy(424,664),288,470),bx(330,338,*yy(424,664),288,470),(1,bx(-226,334,*yy(650,656),304,330)),(1,bx(-226,334,*yy(424,430),304,400)),(1,bx(180,300,*yy(186,430),DECK+2,292)),(1,bx(-200,-80,*yy(186,430),DECK+2,292)),(1,cx(6,-226,334,s*654,440,6))]
        )
    for i in range(8 if L<2 else 1):
        x=-187+69.5*i; dz=(0,6,-3,4,0,-4,5,2)[i]
        part('stored_%d_%s'%(i,n),g,'gun',[bx(x-30,x+30,*yy(436,640),306,646+dz),(0,bx(x-4,x+4,*yy(638,645),320,630+dz))] if L<2 else [bx(-220,330,*yy(436,640),304,648)])
    # the footrest ahead of the rack, folded down
    part('footrest_'+n,g,'paint',[(1,bx(338,430,*yy(480,650),288,296))])
    P=' | rot(0,0,%g) | move(-290,%g,0)'%(-s*52,s*990)
    pan=lambda d: fil([(-135-d,-120-d),(-60,-172-d),(70,-160-d),(130+d,-60),(130+d,60),(70,160+d),(-60,172+d),(-135-d,120+d)],[50,60,60,40,40,60,60,50],3)
    part('loader_seat_'+n,g,'gun',['loft([(700,%s),(722,%s),(730,%s)])'%tuple(pts(pan(d)) for d in(-24,0,-8))],(),P)
    part('loader_back_'+n,g,'paint',[(2,tube([(-60,0,696),(-150,0,694),(-196,0,730),(-214,0,860)],11,8)),(1,bx(-100,40,-40,40,682,702))],(),P)
    part('loader_pad_'+n,g,'pad',['loft([%s])'%','.join('(%g,%s)'%(z,pts(fil([(-222+a,-110+d),(-196,-118+d),(-196,118-d),(-222+a,110-d)],8,3))) for z,a,d in((828,4,12),(842,0,0),(896,0,0),(908,4,12)))],(),P)
    q=(-290,s*990)
    part('loader_post_'+n,g,'paint',[tube([(-420,s*812,300),(-420,s*812,600),(-400,s*836,650),(q[0]-20,q[1]-s*20,688)],19,9),(1,cz(27,520,560,-420,s*812,10)),(0,cy(9,s*830,s*880,-420,534,8))])
def seat():
    g='mount'; P=' | move(%g,%g,0)'%SEAT; Q=' | move(%g,%g,-28)'%SEAT
    pan=lambda d: fil([(-165-d,-130-d),(-60,-196-d),(90,-170-d),(140+d,-70),(140+d,70),(90,170+d),(-60,196+d),(-165-d,130+d)],[60,70,60,40,40,60,70,60],4)
    part('seat',g,'gun',['loft([(678,%s),(704,%s),(712,%s)])'%tuple(pts(pan(d)) for d in(-26,0,-9))],[(0,'cyl(12,60,segs=5,at=(%g,%g,702))'%(x,y)) for x,y in((-60,-60),(-60,60),(30,0))],P)
    b=[(-20,0,692),(-190,0,688),(-236,0,730),(-250,0,880),(-256,0,980)]
    part('seat_back',g,'paint',[loop_ for loop_ in(tube(b,15,8),(1,tube([(-60,-110,698),(-150,-110,698),(-224,-120,740),(-246,-120,880),(-252,-60,905)],8,6)),(1,tube([(-60,110,698),(-150,110,698),(-224,120,740),(-246,120,880),(-252,60,905)],8,6)),(2,bx(-120,80,-46,46,676,708)))],(),Q)
    part('seat_pad',g,'pad',['loft([%s])'%','.join('(%g,%s)'%(z,pts(fil([(-266+a,-150+d),(-236,-166+d),(-228,0),(-236,166-d),(-266+a,150-d)],[14,0,0,0,14],3))) for z,a,d in((890,4,16),(906,0,0),(1010,0,0),(1026,4,16)))],(),Q)
    part('seat_arm',g,'paint',[side(fil([(REAR+30,430),(REAR+30,560),(-700,672),(-1010,672),(-1300,672),(-1300,632),(-1010,612),(-760,560),(-560,430)],[0,0,60,60,8,8,60,80,60]),-86,-14),(1,cy(40,-96,-4,-470,500,16)),(1,cy(24,-104,4,-1010,646,12)),(1,bx(REAR-10,REAR+50,-130,36,410,578))])
    # the pedals, each on a stirrup of the housing
    for i,y in enumerate((-155,92)):
        part('pedal_%d'%i,g,'paint',[(2,plate([(-668,y-52,560),(-668,y+52,560),(REAR+52,y+48,606),(REAR+52,y-48,606)],12)),(1,cy(12,y-62,y+62,-470,574,10)),(1,bx(-484,REAR+50,y-60,y-52,520,592)),(1,bx(-484,REAR+50,y+52,y+60,520,592)),(1,rod((-600,y,556),(-440,y,430),9,8))])
        part('tread_%d'%i,g,'floor',[(1,plate([(-660,y-46,562),(-660,y+46,562),(-460,y+44,601),(-460,y-44,601)],3))])
def shield(g):
    X=560; F=1010; BEND=720
    P=lambda s,y,z: (X-max(0,y-BEND)*.34-max(0,z-F)*.24,s*y,z)
    def one(s,n):
        q=lambda p: plate([P(s,*c) for c in p][::s],7)
        low=[(410,500),(BEND,500),(BEND,F),(410,F)]; lowo=fil([(BEND,500),(930,500),(1062,640),(1062,F),(BEND,F)],[0,30,30,0,0]); up=[(410,F),(BEND,F),(BEND,1620),(432,1620)]; upo=fil([(BEND,F),(1062,F),(1046,1620),(BEND,1620)],[0,0,130,0],5)
        part('shield_low_'+n,g,'paint',[q(low),q(lowo)]); part('shield_up_'+n,g,'paint',[q(up),q(upo)])
        part('shield_flap_'+n,g,'paint',[plate([(X-4,s*500,505),(X-4,s*900,505),(X-60,s*880,300),(X-60,s*510,300)][::-s],7)])
        part('shield_hinge_'+n,g,'paint',[(1,rod(P(s,414,F),P(s,BEND,F),9,6)),(1,rod(P(s,BEND,F),P(s,1058,F),9,6))]+[(1,tube([(X-2-(z-F)*.24-k0,s*(y-34),z) if y<BEND else (P(s,y-34,z)[0]-2,s*(y-34),z) for k0,z in((0,1052),)]+[(P(s,y-34,1050)[0]+34,s*(y-34),1062),(P(s,y+34,1050)[0]+34,s*(y+34),1062),(P(s,y+34,1052)[0]-2,s*(y+34),1052)],7,6)) for y in(480,985)])
        bolt=lambda y,z: (0,Small('cyl(8,5,segs=4,axis="x",at=(%.1f,%g,%g))'%(P(s,y,z)[0]+1.5,s*y,z)))
        part('shield_rivets_'+n,g,'paint',[bolt(y,z) for y in(450,690) for z in(560,770,960,1130,1330,1540)]+[bolt(y,z) for y in(752,1030) for z in(740,960,1130,1400)])
        # what holds it, on its back
        part('shield_ribs_'+n,g,'paint',[(1,bx(X-40,X-6,*ys(s,440,462),510,1000)),(1,bx(X-40,X-6,*ys(s,680,702),510,1000)),(1,plate([(X-7-.24*30,s*451,1040),(X-7-.24*560,s*451,1570),(X-34-.24*560,s*451,1570),(X-34-.24*30,s*451,1040)],8)),(1,plate([(X-7-.24*30,s*695,1040),(X-7-.24*560,s*695,1570),(X-34-.24*560,s*695,1570),(X-34-.24*30,s*695,1040)],8))])
        part('shield_stays_'+n,g,'paint',[(2,rod((426,s*330,512),(X-24,s*451,560),16,10)),(2,rod((404,s*452,300),(X-24,s*690,930),14,10)),(1,rod((426,s*330,312),(X-24,s*451,520),12,8)),(1,rod((X-24,s*690,930),(X-24-.24*230,s*695,1240),10,8))])
    both(one)
# ============================== what tilts
def cradle():
    g='cradle'
    def one(s,n):
        yy=lambda a,b: ys(s,a,b)
        part('drum_'+n,g,'paint',[mv(ry([(0,s*180),(392,s*180),(392,s*252),(384,s*260),(0,s*260)][::s] if L<2 else [(0,s*180),(392,s*180),(392,s*258),(0,s*258)][::s],36),0,0,TZ)])
        cover=fil([(-440,-236),(-330,-318),(300,-318),(404,-236),(404,236),(300,318),(-330,318),(-440,236)],[30,60,60,30,30,60,60,30])
        part('cover_'+n,g,'paint',[bev(side([(x,TZ+z) for x,z in cover],*yy(256,268)),3),(1,bx(-420,380,*yy(266,276),TZ-34,TZ-26)),(1,bx(-420,380,*yy(266,276),TZ+26,TZ+34)),(1,bx(-120,90,*yy(266,292),TZ-22,TZ+22)),(1,cy(20,s*266,s*300,-300,TZ,10)),(1,cy(20,s*266,s*300,250,TZ,10))])
        # the plate in an arc through which the barrels stick
        tilt=lambda a0,a1,r0,r1: [(x,TZ+z) for x,z in sector(r0,r1,a0,a1,max(2,round((a1-a0)/[6,9,14,22][L])))]
        holes=['cyl(60,240,segs=%d,axis="x",at=(420,%g,%g))'%(S(24),s*GY,TZ+z) for z in(GZ,-GZ)]
        part('arc_'+n,g,'paint',[side(tilt(-40,54,429,436),*yy(206,402))],holes)
        part('arc_ends_'+n,g,'paint',[side(tilt(54,72,429,436),*yy(206,330)),side(tilt(-58,-40,429,436),*yy(206,330)),side(tilt(-57.8,71.8,388,431),*yy(208,217))]+[(0,Small(about('cyl(7,5,segs=4,axis="x",at=(437.5,%g,0))'%(s*y),a))) for a in(-50,-34,0,34,50,66) for y in(222,312)]+[(0,Small(about('cyl(7,5,segs=4,axis="x",at=(437.5,%g,0))'%(s*386),a))) for a in(-34,0,34,50)])
        for k_,u in((1,'u'),(-1,'d')):
            z=TZ+k_*GZ; zz=lambda a,b: (z+k_*a,z+k_*b) if k_>0 else (z+k_*b,z+k_*a)
            # a gun's sleigh: rail, front bearing with its crank arm, rear strap, trigger bar
            part('sleigh_%s%s'%(u,n),g,'paint',[bx(-436,392,*yy(262,284),z-46,z+46),bev(bx(96,196,*yy(270,398),z-64,z+64),6),(1,bx(-420,-376,*yy(278,392),*zz(-70,-56))),(1,cy(24,s*396,s*420,146,z,10)),(1,bx(-430,60,*yy(286,298),*zz(-84,-62))),(1,cx(8,-440,150,s*304,z-k_*92,6)),(1,bx(-300,-280,*yy(284,312),*zz(-104,-58))),(1,bx(20,40,*yy(284,312),*zz(-104,-58)))])
            part('crank_%s%s'%(u,n),g,'steel',[(1,ro('bx(-16,122,%g,%g,-15,15)'%yy(418,430),0,(32 if k_>0 else -32),0)+' | move(146,0,%g)'%z),(1,cy(13,s*418,s*448,146+104*math.cos(math.radians(32)),z-k_*104*math.sin(math.radians(32)),8)),(0,rod((60,s*394,z+k_*52),(-60,s*380,z+k_*66),7,6))])
    both(one)
def magazine():
    """Of the upper left gun: sticks out to the left, a little bent."""
    z=TZ+GZ; w=113; y0=GY
    sec=[(62,0,32),(260,-12,32),(420,-41,31)]
    body='loft([%s]) | rot(90,0,0) | scale(1,-1,1)'%','.join('(%g,%s)'%(y0+y,pts([(MX-w,z+d-h),(MX+w,z+d-h),(MX+w,z+d+h),(MX-w,z+d+h)])) for y,d,h in sec)
    if L>1: return body
    ribs=['loft([%s]) | rot(90,0,0) | scale(1,-1,1)'%','.join('(%g,%s)'%(y0+y,pts([(x-7,z+d+f*(h-1)),(x+7,z+d+f*(h-1)),(x+4,z+d+f*(h+4)),(x-4,z+d+f*(h+4))][::int(f)])) for y,d,h in [(80,0,32),(260,-12,32),(404,-37,31)]) for x in range(MX-60,MX+61,60) for f in((1,-1) if L==0 else (1,))]
    return '(%s | add([%s]))'%(body,', '.join('(%s)'%r for r in ribs)+', bx(%g,%g,%g,%g,%g,%g)'%(MX-w-4,MX+w+4,y0+416,y0+425,z-76,z-6))
MX=-80; MUZZLE=1710
def gun():
    """The upper left one. `brake` is above the upper guns and below the lower ones; `magazine` never lies on its back."""
    g='gun'; b=TZ+GZ; o=-402; at=lambda e: mv(e,o,GY,b)
    part('sleeve',g,'gun',[at(rx([(0,470),(52,470),(52,774),(45,777),(45,956),(47,958),(47,984),(0,984)] if L==0 else [(0,470),(52,470),(52,774),(46,776),(46,984),(0,984)],14))])
    hid=[(0,1890),(23.5,1890),(25.5,1985),(40,2112),(33,2112),(20,1990),(0,1990)]
    slots=[ro('bx(1932,1976,-6,6,12,40)',a,0,0) for a in(0,180)]
    part('barrel',g,'barrel',[at(rx([(0,980),(24,980),(19,1892),(0,1892)],12))])
    part('flash_hider',g,'barrel',[rx(hid if L==0 else [(0,1890),(22,1890),(24,1960),(40,2110),(32,2110),(18,1990),(0,1990)],14)+(' | cut([%s])'%', '.join(slots) if L==0 else '')],(),' | move(%g,%g,%g)'%(o,GY,b))
    bb=lambda x0,x1,y0,y1,z0,z1: bx(o+x0,o+x1,GY+y0,GY+y1,b+z0,b+z1)
    part('receiver',g,'gun',[bev(bb(-130,520,-47,47,-52,46),4),(1,bb(205,440,-60,-44,-42,36)),bev(bb(196,448,44,74,-46,42),5),(1,bb(-150,-90,-38,38,-46,30)),(1,bb(-100,190,46,53,-20,4))])
    part('brake',g,'gun',[at(mv(rx([(0,30),(31,30),(31,526),(0,526)],12),0,0,74)),(1,at(cx(20,-60,34,0,74,10))),bev(bb(474,540,-34,34,36,88),5),(1,bb(20,60,-30,30,38,80))])
    part('cocking_handle',g,'gun',[(1,cx(9,o-190,o-120,GY,b-6,8)),(1,cy(11,GY-48,GY+48,o-192,b-6,8))])
    part('magazine',g,'gun',[magazine()])
# ============================== what the gunner has about his head: the game hides it from his own eyes
def near():
    g='near'
    # the elevating gear with its upright wheel on the right
    part('elevation_box',g,'paint',[bev(bx(-880+20,REAR-8,-150,-62,1010,1150),8),(1,bev(bx(-700,REAR-8,-166,-50,960,1010),6)),(1,cy(30,-62,-40,-700,1080,14)),(1,cz(16,1148,1176,-640,-104,10)),(1,cz(26,1172,1184,-640,-104,10))])
    W=WHEEL
    part('elevation_wheel',g,'paint',[mv(ry([(0,-188),(30,-188),(36,-180),(104,-180),(110,-189),(131,-187),(131,-160),(0,-156)] if L<2 else [(0,-184),(130,-188),(132,-158),(0,-156)],24),W[0],0,W[1]),cy(24,-160,-140,*W,12)])
    h=(W[0]+HANDLE[0],W[1]+HANDLE[1])
    part('elevation_pin',g,'steel',[cy(8,-292,-180,*h,8),(1,cy(20,-194,-184,*W,12))])
    part('elevation_grip',g,'pad',[mv(ry([(0,-296),(11,-296),(15,-289),(15,-203),(12,-196),(0,-196)],12),h[0],0,h[1])])
    # the traversing gear with its slanting wheel on the left, and the shaft down to the ring
    T=' | rot(0,%g,0) | move(%g,%g,%g)'%(-TILT,*TRAVERSE)
    part('traverse_box',g,'paint',[bev(bx(-20,140,-112,10,-126,-26),8),(1,cz(40,-30,-10,0,0,14)),(1,cx(10,130,160,-50,-76,8)),(1,cx(24,156,168,-50,-76,10))],(),T)
    part('traverse_wheel',g,'paint',[rz([(0,-14),(132,-14),(145,-6),(142,14),(124,10),(48,10),(40,18),(0,18)] if L<2 else [(0,-14),(144,-12),(142,14),(0,14)],24)],(),T)
    part('traverse_pin',g,'steel',[cz(9,4,60,*TGRIP,10)],(),T)
    part('traverse_grip',g,'pad',[mv(rz([(0,20),(13,20),(16,26),(16,116),(12,126),(0,126)],12),*TGRIP,0)],(),T)
    part('traverse_arm',g,'paint',[side(fil([(REAR+6,900),(REAR+6,1040),(-700,1060),(-760,1010),(-690,960)],[0,0,40,40,60]),36,96),(1,rod((-700,46,990),(-540,46,440),16,10)),(1,rod((-676,46,908),(-662,46,860),26,8)),(1,rod((-572,46,550),(-558,46,502),26,8)),(1,bx(-590,REAR+44,6,86,340,450))])
    # battery and switches on the housing's back
    part('battery',g,'paint',[bev(bx(-630,-300,-176,52,1196,1392),6),(1,bev(bx(-640,-290,-182,60,1384,1402),4)),(1,bx(-637,-629,-100,-60,1290,1350)),(1,tube([(-560,-184,1240),(-560,-214,1240),(-560,-214,1340),(-560,-184,1340)],7,6))])
    part('switches',g,'paint',[bev(bx(-560,-290,64,176,1230,1406),5),(1,cx(20,-572,-556,120,1340,12)),(1,cx(12,-572,-556,95,1280,8)),(1,cx(12,-572,-556,145,1280,8))])
    # the sight's bracket, its hinged arm, the rod that raises it with the guns
    part('bracket',g,'paint',[bx(-440,-250,40,322,1402,1430),bev(side(fil([(-250,1428),(-250,1440),(-430,1462),(-1000,1562),(-1030,1430),(-900,1424),(-440,1356),(-430,1412)],[0,0,60,0,0,60,8,0]),222,318),5),mv(ry([(0,214),(66,214),(70,220),(70,390),(0,394)],16),-1030,0,1496),(1,tube([(-520,318,1500),(-520,318,1548),(-800,318,1592),(-800,318,1546)],8,6)),(1,cy(20,390,404,-1030,1496,10))])
    part('hinged_arm',g,'paint',[bev(side(fil([(-1090,1470),(-1050,1560),(-760,1590),(-712,1716),(-652,1760),(-606,1716),(-640,1590),(-560,1540),(-560,1470),(-700,1452),(-1020,1430)],[50,40,60,30,50,30,60,20,20,0,40],2),184,210),4),(1,cy(50,176,216,-1030,1496,16)),(1,cy(20,176,248,-652,1714,12))])
    part('rod',g,'paint',[rod((-652,234,1714),(330,234,1400),13,10),(1,rod((-560,234,1684.6),(-500,234,1665.4),19,10)),(1,cy(30,220,252,-652,1714,12)),(1,cy(28,220,248,330,1400,12))])
    D=' | move(-490,435,300)'
    part('head',g,'gun',[bev(bx(-150,-70,-420,-250,1160,1216),6),(1,cx(34,-60,-20,-310,1190,14)),(1,cx(26,-180,-140,-390,1186,12)),(1,cz(16,1210,1240,-120,-440,10)),(1,bx(-260,-140,-452,-428,1196,1222)),(1,cy(14,-470,-416,-110,1190,10))],(),D)
    part('hood',g,'gun',[bx(-190,-60,-388,-296,1212,1312)],[bx(-200,-50,-382,-302,1220,1306)],D)
    part('hood_glass',g,'glass',[(1,mv(ro('box(2,82,112)',0,38,0),-124,-342,1263))],(),D)
    part('telescope',g,'gun',[mv(rx([(0,-600),(24,-600),(30,-594),(30,-540),(26,-534),(26,-470),(17,-430),(15,-300),(15,-180),(19,-176),(19,-130),(0,-130)] if L<2 else [(0,-600),(29,-598),(28,-480),(16,-420),(16,-130),(0,-130)],12),0,-440,1250),(1,bx(-268,-200,-450,-430,1218,1240))],(),D)
    part('eyepiece',g,'pad',[(1,mv(rx([(0,-628),(16,-628),(30,-634),(34,-628),(30,-610),(24,-598),(0,-598)],12),0,-440,1250))],(),D)
    # the two plates before the gunner's face, with the gap for the sight
    U=' | rot(0,-9,0) | move(-392,0,1404)'
    part('sight_plate_r',g,'paint',[yz(fil([(-300,0),(-64,0),(-64,300),(-92,330),(-270,330),(-300,300)],[0,0,20,20,30,30]),-5,1),(1,bx(-44,-4,-200,-160,0,8)),(1,bx(-8,-4,-200,-160,0,120))],(),U)
    part('sight_plate_l',g,'paint',[yz(fil([(262,60),(400,60),(400,290),(370,330),(286,330),(262,300)],[0,20,30,30,20,20]),-5,1),(1,bx(-60,-4,268,312,58,66))],(),U)
TGRIP=(-104,14)
# ============================== the sight in the player's view, by itself, about his line of sight (y = EYE[1], z = EYE[2])
EYE=(-500,0,1600)
def view():
    g='view'; y,z=EYE[1:]; x=EYE[0]+250
    part('view_hood',g,'gun',[bev(bx(x,x+90,y-60,y+60,z-48,z+50),4),(0,bev(bx(x-5,x+8,y-63,y+63,z-51,z+53),2)),(0,bx(x+20,x+74,y-67,y-58,z-20,z+20)),(0,cy(13,y+58,y+80,x+44,z-6,14)),(0,cy(9,y+78,y+90,x+44,z-6,14))]
        +[(0,Small('cyl(3,4,segs=6,axis="x",at=(%g,%g,%g))'%(x-5,y+a*58.5,z+1+b*47.5))) for a in(1,-1) for b in(1,-1)],[bx(x-20,x+120,y-54,y+54,z-43,z+45)])
    part('view_mount',g,'gun',[bev(bx(x+10,x+80,y-48,y+48,z-78,z-46),5),(0,bev(bx(x+24,x+66,y-26,y+26,z-240,z-76),5)),(0,cx(17,x-30,x+12,y-28,z-66,16)),(0,cx(8,x-41,x-28,y-28,z-66,12)),(0,cx(12,x-20,x+12,y+28,z-66,14)),(0,cy(14,y+46,y+70,x+40,z-66,14))])
    part('view_lens',g,'glass',[(0,cx(8.5,x-21.5,x-20,y+28,z-66,14))])
def far():
    """Level 3: what is left of it at 45 m, in plain shapes."""
    part('triangle','base','low',[plan([(660,-560),(660,560),(250,620),(-930,170),(-1700,150),(-1974,58),(-1974,-58),(-1700,-150),(-930,-170),(250,-620)],98,197)]); part('cover_','base','low',['cyl(430,70,segs=12,at=(0,0,228))'])
    for i,(x,y) in enumerate(FEET): part('foot_%d'%i,'base','low',['cyl(50,230,segs=5,at=(%d,%d,130))'%(x,y),'cyl(122,18,segs=7,at=(%d,%d,9))'%(x,y)]+([plan([(600,540),(690,1040),(610,1050),(300,580)] if y>0 else [(300,-580),(610,-1050),(690,-1040),(600,-540)],108,186)] if y else []))
    part('socket','socket','low',['rz_([(0,-96),(540,-96),(540,-54),(440,-34),(420,262),(0,262)],14)'.replace('rz_','revolve').replace(',14)',',segs=14)')])
    d=[(420*math.cos(math.radians(a)),TZ+420*math.sin(math.radians(a))) for a in(20,45,70,96)]
    part('housing','mount','paint',[side([(REAR,DECK-12),(FRONT,DECK-12)]+d+[(-247,1336),(REAR,1216)],-186,186)])
    part('case_box','mount','paint',[bx(FRONT-2,832,-178,178,284,548)]); part('spring_drum','mount','paint',[side([(402,540),(774,540),(774,690),(719,821),(588,876),(457,821),(402,690)],-80,62)])
    part('guard','mount','paint',[bx(438,470,-190,190,868,908)]+['rod((700,%d,292),(560,%d,690),14,4)'%(s*228,s*228) for s in(1,-1)]+['rod((560,%d,690),(454,%d,890),14,4)'%(s*228,s*180) for s in(1,-1)])
    for s,n in((1,'l'),(-1,'r')):
        yy=lambda a,b: ys(s,a,b)
        part('deck_'+n,'mount','floor',[bx(-846,-222,*yy(212,838),298,328)]); part('rack_'+n,'mount','paint',[bx(-230,338,*yy(424,660),288,470)]); part('stored_'+n,'mount','gun',[bx(-220,328,*yy(436,650),460,648)])
        P=' | rot(0,0,%g) | move(-290,%g,0)'%(-s*52,s*990)
        part('loader_seat_'+n,'mount','gun',[bx(-130,125,-140,140,704,730),bx(-222,-198,-112,112,830,906)],(),P); part('loader_post_'+n,'mount','paint',['rod((-420,%d,300),(-400,%d,640),18,4)'%(s*812,s*830),'rod((-400,%d,640),(-300,%d,706),18,4)'%(s*830,s*980)]); part('loader_back_'+n,'mount','paint',['rod((-60,0,696),(-212,0,850),10,4)'],(),P)
        X=560; F=1010; B_=720; Q=lambda y,z: (X-max(0,y-B_)*.34-max(0,z-F)*.24,s*y,z)
        part('shield_low_'+n,'mount','paint',[plate([Q(*c) for c in p][::s],9) for p in([(410,500),(B_,500),(B_,F),(410,F)],[(B_,500),(930,500),(1062,640),(1062,F),(B_,F)])]); part('shield_up_'+n,'mount','paint',[plate([Q(*c) for c in p][::s],9) for p in([(410,F),(B_,F),(B_,1620),(432,1620)],[(B_,F),(1062,F),(1050,1500),(940,1620),(B_,1620)])])
        part('shield_flap_'+n,'mount','paint',[plate([(X-4,s*500,505),(X-4,s*900,505),(X-60,s*880,300),(X-60,s*510,300)][::-s],9)])
        part('shield_stays_'+n,'mount','paint',['rod((404,%d,300),(536,%d,930),14,4)'%(s*452,s*690),'rod((426,%d,280),(426,%d,540),26,5)'%(s*330,s*330)])
        part('drum_'+n,'cradle','paint',['cyl(392,82,segs=14,axis="y",at=(0,%d,%d))'%(s*219,TZ),bx(-436,400,*yy(258,284),TZ-300,TZ+300)]); 
        part('arc_'+n,'cradle','paint',[side([(r*math.cos(math.radians(a)),TZ+r*math.sin(math.radians(a))) for r,w_ in((436,(-56,-28,0,28,54,72)),(426,(72,54,28,0,-28,-56))) for a in w_],*yy(206,398))])
    part('seat','mount','gun',[bx(-1380,-1090,-200,140,680,710)]); part('seat_pad','mount','pad',[bx(-1496,-1464,-190,130,864,996)]); part('seat_arm','mount','paint',[side([(REAR,430),(REAR,560),(-1010,672),(-1300,672),(-1300,632),(-760,560)],-86,-14),'rod((-1400,-30,660),(-1478,-30,900),15,4)',bx(-668,REAR,-206,-104,555,585),bx(-668,REAR,40,144,555,585)])
    part('elevation','near','paint',[bx(-860,REAR,-150,-62,970,1150),'cyl(132,34,segs=10,axis="y",at=(%d,-172,%d))'%WHEEL]); part('elevation_grip','near','pad',['cyl(14,110,segs=4,axis="y",at=(%d,-240,%d))'%(WHEEL[0]+HANDLE[0],WHEEL[1]+HANDLE[1])])
    T=' | rot(0,%g,0) | move(%g,%g,%g)'%(-TILT,*TRAVERSE); part('traverse','near','paint',['cyl(145,28,segs=10)',bx(-20,140,-112,10,-126,-10)],(),T); part('traverse_grip','near','pad',['cyl(14,120,segs=4,at=(%g,%g,64))'%TGRIP],(),T); part('traverse_arm','near','paint',[bx(-740,REAR,36,96,930,1040),'rod((-700,46,990),(-520,46,380),18,4)'])
    part('battery','near','paint',[bx(-640,-290,-184,176,1200,1402)]); part('bracket','near','paint',[side([(-250,1390),(-250,1440),(-1030,1562),(-1096,1496),(-1030,1430),(-440,1356)],222,340)]); part('hinged_arm','near','paint',[side([(-1090,1470),(-1040,1560),(-760,1590),(-690,1750),(-606,1716),(-640,1590),(-560,1540),(-560,1470),(-1020,1430)],180,210),'rod((-652,234,1714),(330,234,1400),13,4)'])
    part('hood','near','gun',[bx(-690,-560,20,184,1460,1614),'cyl(26,480,segs=5,axis="x",at=(-860,-5,1550))']); part('sight_plate_r','near','paint',[yz([(-300,0),(-64,0),(-64,330),(-300,330)],-6,2)],(),' | rot(0,-9,0) | move(-392,0,1404)'); part('sight_plate_l','near','paint',[yz([(262,40),(400,40),(400,330),(262,330)],-6,2)],(),' | rot(0,-9,0) | move(-392,0,1404)')
    o=-402; b=TZ+GZ
    part('receiver','gun','gun',[bx(o-150,o+520,GY-56,GY+60,b-50,b+46),'cyl(50,516,segs=6,axis="x",at=(%d,%d,%d))'%(o+728,GY,b),'rx([(0,970),(24,970),(20,1900),(24,1950),(40,2110),(0,2100)],5) | move(%d,%d,%d)'%(o,GY,b)]); part('brake','gun','gun',[bx(o+20,o+530,GY-28,GY+28,b+44,b+104)]); part('magazine','gun','gun',[bx(MX-113,MX+113,GY+58,GY+420,b-58,b+30)])
if L==3: far()
else:
    base(); socket(); mount(); cradle(); gun(); near()
    if L==0: view()
os.makedirs(sys.argv[2],exist_ok=True)
with open(OUT+'.sculta','w',newline='\n') as f: f.write('\n'.join(out)+'\n')
sys.exit(subprocess.call([os.environ.get('SCULTA_EXE') or 'sculta','eval','--scene','--strict','--no-fs','--out',OUT+'.glb',OUT+'.sculta']))
