"""The shape of the German 8.8 cm Flak 36 on its cross-shaped platform, with its shield, for Sculta (https://github.com/wrong-nebula/sculta).

    python tools/flak88_source.py LEVEL DIR [GROUP ...]

writes DIR/Flak88_LEVEL.sculta and has Sculta (SCULTA_EXE, or `sculta` from the PATH) make DIR/Flak88_LEVEL.glb of it, which tools/build_flak88.py reads.

LEVEL   0 to 3, the full gun to the plain shapes of `far`. The same description with fewer sides, fewer bevels and without the small parts
GROUP   only these: base (stands still), mount (turns), shield (turns), band (the strip of the shield over the sight's opening), right (turns: dials, sight
        and handwheels), cradle (tilts), gun (runs back), block (the breech block), case (that of a shot), view (the sight as the player sees it)

Millimetres, x to the muzzle, y to the left, z up from the ground, the gun level. It turns about x = PIV and tilts about (TX, TZ).
Sizes: US War Department, TM E9-369A (1943): bore, lengths, heights of trunnions and platform, span of the outriggers, limits. The rest is measured in
its pictures and in photographs of guns in museums.
"""
import math,os,subprocess,sys
L=int(sys.argv[1]); OUT=os.path.join(sys.argv[2],'Flak88_%d'%L); WANT=sys.argv[3:]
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
def ccw(p): return p if sum(p[i-1][0]*p[i][1]-p[i][0]*p[i-1][1] for i in range(len(p)))>0 else p[::-1]
def side(p,a,b): return 'side(%s,%g,%g)'%(pts(ccw(p)),a,b)
def yz(p,a,b): return 'yz(%s,%g,%g)'%(pts(ccw(p)),a,b)
def plan(p,a,b): return 'extrude2d(%s,%g,%g)'%(pts(ccw(p)),a,b)
def loop(p): return list(p)+[p[0]] if p[0][0]>0 and p[-1][0]>0 else p     # (revolve would close it to the axis)
def rx(p,n): return 'rx(%s,%d)'%(pts(loop(ccw(p))),S(n))
def ry(p,n): return 'ry(%s,%d)'%(pts(loop(ccw(p)[::-1])),S(n))
def rz(p,n): return 'revolve(%s,segs=%d)'%(pts(loop(ccw(p))),S(n))
def rod(p,q,r,n=12): return 'rod((%.2f,%.2f,%.2f),(%.2f,%.2f,%.2f),%g,%d)'%(*p,*q,r,S(n))
def tube(p,r,n=10): return 'sweep(circle2d(%g,segs=%d),%s)'%(r,S(n),pts(p))
def bev(e,wd,edges='sharp',at=0,segs=1):          # bevelled only down to level `at`
    return e if L>at else '%s | bevel(%s,%g%s)'%(e,edges,wd,'' if segs==1 else ',segs=%d'%segs)
def mv(e,x,y,z): return '(%s | move(%.2f,%.2f,%.2f))'%(e,x,y,z)
def ro(e,x,y,z): return '(%s | rot(%.4f,%.4f,%.4f))'%(e,x,y,z)
MATS={'paint':('FlakPaint',(.42,.36,.22),.1,.6),'low':('LowPaint',(.42,.36,.22),.1,.6),'barrel':('Barrel',(.42,.36,.22),.1,.6),'black':('GunSteel',(.05,.05,.055),.8,.45),
 'brass':('Brass',(.45,.31,.12),1,.35),'steel':('BareSteel',(.42,.41,.39),1,.38),'pad':('Pad',(.03,.03,.03),0,.8),'wood':('Wood',(.18,.10,.06),0,.8),'dial':('Dial',(.03,.03,.03),0,.5),'glass':('Glass',(.05,.07,.09),0,.1)}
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
def spl(p,n):
    """A smooth line through the points, `n` steps from each to the next (fewer at lower levels)."""
    n=max(1,[n,round(n*.6),round(n*.4),1][L]); o=[]
    for i in range(len(p)-1):
        a,b,c,d=p[max(0,i-1)],p[i],p[i+1],p[min(len(p)-1,i+2)]
        for j in range(n):
            t=j/n; o.append(tuple(.5*(2*b[q]+(c[q]-a[q])*t+(2*a[q]-5*b[q]+4*c[q]-d[q])*t*t+(3*b[q]-a[q]-3*c[q]+d[q])*t**3) for q in range(len(b))))
    return o+[p[-1]]
def strip(p,t):
    """The line `p` as a band `t` thick to its left."""
    q=[]
    for i,c in enumerate(p):
        a,b=p[max(0,i-1)],p[min(len(p)-1,i+1)]; d=math.hypot(b[0]-a[0],b[1]-a[1]); q.append((c[0]-(b[1]-a[1])/d*t,c[1]+(b[0]-a[0])/d*t))
    return p+q[::-1]
def aim(e,phi,x,y,z): return '(%s | rot(0,90,0) | rot(0,0,%g) | move(%g,%g,%g))'%(e,phi,x,y,z)     # its z axis level, towards `phi` from ahead
PIV=90                                                   # the pivot
TX,TZ,BORE=-580,1585,1540                                # the trunnions, the bore
TOP=250                                                  # of the platform
FRONT=lambda z: 1085-(z-300)*495/1785                    # where the shield is at a height
PORT,PORT_Z=(-635,-385),(1330,1945)                      # the sight's opening in the shield
# ============================== the platform
JACK,OUT_=2430,2300                                      # the jacks, from the pivot
def stake(x0,x1,y,z,s):
    """A stake on the side of a beam: an angle iron with holes, and its rod."""
    n=8; h=[(0,'cyl(9,40,segs=6,axis="y",at=(%g,%g,%g))'%(x0+(x1-x0)*(i+.7)/(n+.8),y,z+26)) for i in range(n)]
    return [(1,bx(x0,x1,*ys(s,abs(y)-3,abs(y)+3),z-2,z+48)),(1,bx(x0,x1,*ys(s,abs(y),abs(y)+44),z-6,z))],h,[(1,cx(13,x0-60,x1+90,s*(abs(y)+20),z+14,8)),(1,rx([(0,x1+90),(13,x1+90),(0,x1+150)],8)+' | move(0,%g,%g)'%(s*(abs(y)+20),z+14))]
def jack(name,place,square):
    g='base'
    pad=rz([(0,0),(272,0),(275,7),(268,12),(70,34),(52,60),(50,72),(0,72)],24) if not square else bev(plan([(-270,-150),(-150,-250),(270,-250),(270,250),(-150,250),(-270,150)],0,12),3)
    ribs=[(1,turned('loft([(8,[(40,-5),(255,-5),(255,5),(40,5)]),(20,[(40,-5),(240,-5),(240,5),(40,5)]),(58,[(40,-5),(60,-5),(60,5),(40,5)])])',a)) for a in range(0,360,45)]
    part(name+'_pad',g,'low',[pad]+ribs+([cz(52,8,72,0,0,16)] if square else []),(),place)
    part(name+'_screw',g,'steel',[cz(40,60,300,0,0,14)],(),place)
    part(name,g,'low',[rz([(0,TOP-4),(92,TOP-4),(92,TOP+14),(78,TOP+16),(76,330),(86,334),(86,392),(80,398),(0,398)],20)]+[(0,Small('cyl(9,8,segs=6,at=(%.1f,%.1f,%g))'%(*polar(84.5,a),TOP+15))) for a in range(20,380,60)],(),place)
    part(name+'_handle',g,'low',[bev(yz([(-104,350),(-104,428),(-88,444),(88,444),(104,428),(104,350),(90,350),(90,420),(82,428),(-82,428),(-90,420),(-90,350)],-26,26),3),(2,cy(15,-104,-215,0,366,10)),(2,cy(15,104,215,0,366,10))],(),place)
def base():
    g='base'; P=' | move(%g,0,0)'%PIV; zb=62
    # the long beam: front and rear in one, with a low wedge at each end
    H=230; e=2895
    beam=fil([(-e,-150),(-e+130,-H),(-490,-H),(490,-H),(e-130,-H),(e,-150),(e,150),(e-130,H),(490,H),(-490,H),(-e+130,H),(-e,150)],[20,30,0,0,30,20,20,30,0,0,30,20])
    part('beam',g,'low',[bev(plan(beam,zb,TOP-6),6),(1,bev(plan([(x*.997,y*1.03) for x,y in beam],TOP-6,TOP),1.5)),(1,plan([(x*.997,y*1.03) for x,y in beam],zb-4,zb+4))]
        +[(0,rivet(x,s*(H-14),TOP,'z',1,7,4)[1]) for s in(1,-1) for x in[f*(640+95*i) for f in(1,-1) for i in range(21)]]
        +[(0,rivet(x,s*H,z,'y',s,6,4)[1]) for s in(1,-1) for z in(84,228) for x in[f*(640+190*i) for f in(1,-1) for i in range(9)]],(),P)
    eight=lambda p:'revolve(%s,segs=8) | rot(0,0,22.5)'%pts([(r_/math.cos(math.radians(22.5)),z) for r_,z in p])
    part('hub',g,'low',[eight([(0,zb-6),(529,zb-6),(535,zb),(535,TOP-2),(0,TOP-2)]),eight([(0,TOP-4),(558,TOP-4),(560,TOP-2),(560,TOP+6),(558,TOP+8),(0,TOP+8)])]
        +[(0,rivet(*polar(528,a),TOP+8,'z',1,9,5)[1]) for a in range(4,364,8)]+[(1,'cyl(%g,12,segs=%d,axis="x",at=(540,0,152)) | rot(0,0,%g)'%(84,S(20),a)) for a in(45,-45,135,-135)],(),P)
    # the stubs that hold the outriggers; the outriggers with their pins, handles and stakes
    for s,n in((1,'l'),(-1,'r')):
        Q=' | rot(0,0,%d) | move(%g,0,0)'%(90*s,PIV)
        part('stub_'+n,g,'low',[bev(bx(480,1010,-190,-172,zb+4,TOP-2),3),bev(bx(480,1010,172,190,zb+4,TOP-2),3),bev(bx(480,916,-190,190,TOP-8,TOP+2),2),bx(480,916,-180,180,zb,zb+10)]
            +[(1,cy(46,-214,-186,x,z,16)) for x,z in((660,166),(930,150))]+[(1,cy(46,186,214,x,z,16)) for x,z in((660,166),(930,150))]+[(0,hexb(x,f*214,z,'y',f,18,12)[1]) for f in(1,-1) for x,z in((660,166),(930,150))],(),Q)
        o=[(905,TOP-4),(905,zb+20),(960,zb),(1500,zb+14),(2140,120),(2400,130),(2400,TOP-26),(2100,TOP-4)]
        part('outrigger_'+n,g,'low',[bev(side(o,-160,160),6),(1,bev(plan(fil([(905,-168),(2130,-168),(2290,-120),(2430,-88),(2430,88),(2290,120),(2130,168),(905,168)],[0,80,60,40,40,60,80,0]),TOP-12,TOP-3),1.5)),cz(110,118,TOP-3,OUT_,0,20)]
            +[(0,rivet(x,f*150,TOP-3,'z',1,7,4)[1]) for f in(1,-1) for x in range(960,2130,90)]+[(1,rz([(0,TOP-6),(70,TOP-6),(70,TOP+1),(0,TOP+1)],16)+' | move(1650,0,0)'),(1,bx(1960,2060,-30,30,TOP-6,TOP+14))],(),Q)
        jack('jack_'+n,' | move(%g,0,0)'%OUT_+Q,False)
        for f in(1,-1):
            a,h,r=stake(1240,1960,f*166,150,f); part('stake_%s%d'%(n,f>0),g,'low',a,h,Q); part('stake_rod_%s%d'%(n,f>0),g,'steel',r,(),Q)
        part('lock_'+n,g,'steel',[(1,cy(17,-250,250,790,206,10)),(1,rod((790,-244,206),(790,-250,96),11,8)),(1,rod((790,244,206),(790,250,96),11,8))],(),Q)
    for f,n in((1,'front'),(-1,'rear')):
        Q=' | rot(0,0,%d) | move(%g,0,0)'%(0 if f>0 else 180,PIV)
        jack('jack_'+n,' | move(%g,0,0)'%JACK+Q,True)
        part('lugs_'+n,g,'low',[cy(44,-330,330,2660,150,16),(1,cy(54,-300,-226,2660,150,16)),(1,cy(54,226,300,2660,150,16)),(1,cy(30,-352,352,2660,150,12)),(1,bev(bx(2820,2910,-60,60,120,226),5)),(1,rod((2890,-40,196),(2985,-30,232),17,8)),(1,rod((2890,40,196),(2985,30,232),17,8)),(1,cy(17,-34,34,2985,232,8))]
            +[(1,rz([(0,TOP-2),(78,TOP-2),(78,TOP+4),(0,TOP+4)],18)+' | move(%g,%g,0)'%(x,y)) for x,y in((2140,90),(1760,0),(1150,0))],(),Q)
        for s in(1,-1):
            a,h,r=stake(1500,2220,s*236,140,s); part('stake_%s%d'%(n,s>0),g,'low',a,h,Q); part('stake_rod_%s%d'%(n,s>0),g,'steel',r,(),Q)
        part('hatch_'+n,g,'low',[(1,plan(fil([(760,-150),(1060,-150),(1060,150),(760,150)],110,4),TOP-2,TOP+4)),(1,bx(1380,1470,-190,-150,TOP-2,TOP+26)),(1,bx(1380,1470,150,190,TOP-2,TOP+26)),(0,tube([(1290,-60,TOP),(1290,-60,TOP+28),(1290,60,TOP+28),(1290,60,TOP)],7,6)),(0,tube([(1950,-60,TOP),(1950,-60,TOP+28),(1950,60,TOP+28),(1950,60,TOP)],7,6))],(),Q)
    # the rear end: junction box and its guard. The front: the muzzle's rest, laid down
    Q=' | rot(0,0,180) | move(%g,0,0)'%PIV
    part('junction',g,'low',[(1,rz([(0,TOP-2),(98,TOP-2),(98,TOP+90),(104,TOP+92),(104,TOP+116),(98,TOP+120),(0,TOP+120)],20)+' | move(2700,120,0)'),(1,bev(side([(2850,TOP-20),(2905,TOP-20),(2935,TOP+135),(2922,TOP+135)],-215,215),2)),(1,side([(2780,TOP),(2860,TOP),(2900,TOP+90)],-212,-204)),(1,side([(2780,TOP),(2860,TOP),(2900,TOP+90)],204,212))],(),Q)
    part('muzzle_rest',g,'low',[(1,rod((1425,s*170,TOP+34),(2290,s*86,TOP+52),19,8)) for s in(1,-1)]+[(1,rod((1900,-124,TOP+44),(1900,124,TOP+44),14,8)),(1,cy(15,-196,196,1425,TOP+34,8))],(),P)
    # the two handwheels that level the pedestal, between the arms
    for s in(1,-1):
        Q=' | rot(0,0,%d) | move(%g,0,0)'%(45*s,PIV)
        part('level_wheel_%d'%(s>0),g,'low',[ring_wheel(118,11,'x',640,0,158),(1,cx(26,556,652,0,158,12)),(1,cx(60,548,580,0,158,14))]+[(1,'bx(-7,7,-110,110,-11,11) | rot(%d,0,0) | move(640,0,158)'%a) for a in(20,110)],(),Q)
    # the pedestal
    part('pedestal',g,'low',[rz([(0,TOP+6),(392,TOP+6),(394,TOP+10),(394,TOP+26),(390,TOP+30),(352,TOP+30),(346,TOP+40),(266,700),(284,704),(288,712),(288,732),(0,732)],44)]+[(1,'loft([(%g,[(300,-7),(386,-7),(386,7),(300,7)]),(%g,[(300,-6),(366,-6),(366,6),(300,6)]),(%g,[(300,-5),(334,-5),(334,5),(300,5)])]) | rot(0,0,%g)'%(TOP+28,TOP+60,TOP+128,a)) for a in range(15,375,30)]
        +[(1,Small('cyl(15,16,segs=6,at=(%.1f,%.1f,%g))'%(*polar(371,a),TOP+37))) for a in range(0,360,30)]+[(0,cx(17,300,340,0,470,10)),(0,turned(cx(17,300,340,0,470,10),180)),(0,bev(bx(262,290,-60,60,664,700),3))],(),P)
def ring_wheel(R,r,ax,x,y,z):
    """The rim of a handwheel, its axis along x."""
    n=[8,6,4,4][L]; c=[(R+r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n)) for i in range(n)]
    return mv(rx(c,26),x,y,z)
# ============================== what turns
PLATE_FRONT=[(380,775),(498,800),(518,870),(516,990),(470,1140),(388,1250),(150,1407),(-165,1565),(-400,1655)]
PLATE_REAR=[(-500,1486),(-370,1345),(-244,1190),(-196,1060),(-184,950),(-205,775)]
def cap(r,a0,a1): return [(TX+x,TZ+y) for x,y in arc(r,a0,a1,S(18))]
def mount():
    g='mount'; P=' | move(%g,0,0)'%PIV
    part('skirt',g,'pad',[rz([(250,722),(300,718),(306,724),(304,748),(296,756),(250,756)],44)],(),P)
    part('turn_ring',g,'paint',[rz([(0,748),(300,748),(302,752),(302,778),(298,784),(0,784)],44)],(),P)
    front=spl(PLATE_FRONT[1:],5); rear=spl(PLATE_REAR,5)
    prof=[(-205,775),(440,775),(480,782)]+front+cap(96,72,212)+rear[:-1]
    for s,n in((1,'l'),(-1,'r')):
        a=lambda u,v: ys(s,u,v)
        part('plate_'+n,g,'paint',[side(prof,*a(248,260)),(2,side(strip([(380,775),(460,779)]+front,13),*a(259,304))),(2,side(strip(rear,13),*a(259,300))),
              (1,ry([(0,s*258),(58,s*258),(55,s*276),(40,s*294),(18,s*303),(0,s*304)],18)+' | move(-318,0,1398)'),(1,side([(-60,1130),(40,1040),(120,1130),(40,1230)],*a(259,268))),
              (1,bev(side(fil([(300,1010),(420,1010),(420,1130),(300,1130)],16),*a(259,274)),2)),(1,bx(-190,440,*a(259,290),776,790)),(2,side(strip([(-190,1040),(120,1290),(330,1240)],8),*a(259,282)))]
            +[rivet(x+dx,s*260,z+dz,'y',s,8,5) for x,z in((-420,1560),(-280,1520),(-130,1440),(0,1380),(130,1310),(250,1230),(350,1130),(430,1010),(470,900),(-430,1450),(-330,1340),(-240,1240),(-160,1110),(-130,980),(-140,860),(0,820),(130,820),(260,820),(380,830)) for dx,dz in((-10,-12),)]
            +[(0,hexb(x,s*274,z,'y',s,10,8)[1]) for x,z in((320,1030),(400,1030),(320,1110),(400,1110))])
        part('trunnion_cap_'+n,g,'paint',[mv(ry([(0,s*258),(98,s*258),(98,s*300),(94,s*304),(70,s*304),(68,s*322),(62,s*326),(0,s*326)],28),TX,0,TZ),(1,side([(TX-126,TZ-26),(TX-86,TZ-26),(TX-86,TZ+26),(TX-126,TZ+26)],*a(262,298))),(1,cy(30,s*324,s*346,TX,TZ,6))]
            +[(0,Small('cyl(9,9,segs=6,axis="y",at=(%.1f,%g,%.1f))'%(TX+83*math.cos(q),s*307,TZ+83*math.sin(q)))) for q in(0.4,1.45,2.5,3.55,4.6,5.65)])
    part('webs',g,'paint',[(2,side(strip([(-196,1050),(-184,950),(-205,784)],8),-249,249)),(2,bx(470,486,-249,249,800,1046)),(2,bx(-180,470,-249,249,784,792)),(1,bev(bx(300,480,-249,249,986,1000),2)),(2,cy(26,-250,250,-159,1083,14)),(1,cy(20,-250,250,300,1090,10))])
    part('pinion',g,'steel',[(2,ry([(0,-26),(44,-26),(44,26),(0,26)],12)+' | move(-159,0,1083)')])
    # the two spring cylinders that carry the gun's weight, in their forks
    K=' | rot(0,3.5,0) | move(480,0,1102)'
    for s,n in((1,'l'),(-1,'r')):
        prof_=[(0,-440),(60,-440),(80,-430),(84,-420),(84,-60),(96,-54),(98,-40),(98,40),(94,54),(84,60),(84,640),(88,644),(88,664),(84,668),(84,1010),(78,1034),(56,1046),(0,1048)]
        part('spring_'+n,g,'paint',[mv(rx(prof_,30),0,s*160,0),(1,cy(30,s*160-112,s*160+112,0,0,14))],(),K)
        part('spring_rod_'+n,g,'steel',[(2,rod((60,s*160,1128),(-170,s*160,1140),15,8))])
        part('fork_'+n,g,'paint',[bev(yz([(s*160+y,z) for y,z in[(-122,1142),(-122,1040),(-58,984),(-42,954),(-42,800),(42,800),(42,954),(58,984),(122,1040),(122,1142),(103,1142),(103,1050),(50,1004),(-50,1004),(-103,1050),(-103,1142)]],448,512),5),
            (1,mv(rz([(0,794),(46,794),(46,812),(40,818),(40,958),(48,974),(0,984)],14),500,s*160,0)),(1,bx(450,520,*ys(s,100,262),786,806)),(1,cy(18,s*160-134,s*160+134,480,1102,6))])
    # boxes in front, between the forks: the terminal box and the one with the round plug
    part('terminals',g,'black',[bev(bx(524,650,-108,108,800,1024),5),(1,bev(bx(520,656,-114,114,1010,1026),3)),(1,bx(652,664,-20,20,960,1012)),(0,bx(640,658,-114,-98,820,990))])
    part('plug_box',g,'paint',[bev(bx(486,620,-128,128,640,788),6),(1,bx(470,500,-100,100,650,800)),(0,bx(616,626,-118,118,650,662))]+[(0,hexb(621,y,z,'x',1,8,6)[1]) for y in(-112,112) for z in(676,766)])
    part('plug',g,'black',[(1,cx(48,616,650,0,712,18)),(1,cx(38,648,664,0,712,14)),(0,bx(660,672,-30,30,706,718))])
    part('cables',g,'black',[(1,tube([(560,60,650),(540,150,610),(420,250,680),(300,290,730)],15,6)),(1,tube([(560,-60,650),(540,-150,612),(420,-250,680),(300,-292,730)],15,6)),(1,tube(spl([(-60,-285,800),(60,-300,770),(200,-300,790),(330,-292,830),(400,-300,900)],3),11,6)),(1,tube(spl([(420,285,1060),(330,284,1180),(200,284,1280),(60,284,1330)],3),12,6))])
    fuze(g)
    # the shield's stays
    for s in(1,-1):
        part('stays_%d'%(s>0),'shield','paint',[(2,rod((490,s*290,840),(FRONT(640)-8,s*420,640),17,8)),(2,rod((505,s*290,1000),(FRONT(1010)-8,s*430,1010),17,8)),(2,rod((370,s*290,1240),(FRONT(1420)-8,s*330,1420),17,8)),(1,bx(466,512,*ys(s,300,312),800,1040))])
def fuze(g):
    """The fuze setter and its man's seat, on the left."""
    y0,y1=312,452
    part('fuze_box',g,'paint',[bev(side([(-138,1050),(275,1050),(275,700),(30,490),(-138,490)],y0,y1),6),(1,bev(side([(-142,1040),(281,1040),(281,1056),(-142,1056)],y0-5,y1+5),2)),(1,bx(-120,250,y1-2,y1+4,740,744)),(1,bev(bx(120,236,y1-4,y1+52,800,1010),8)),(0,bx(-100,90,y1-2,y1+5,1000,1012)),(1,bx(-150,-136,330,430,560,700)),(1,bx(-100,40,255,316,900,960)),(1,bx(60,240,255,316,900,960))]
        +[(0,rivet(x,y1,z,'y',1,7,4)[1]) for x,z in((-118,1020),(-118,900),(-118,770),(-118,640),(-118,520),(250,1020),(250,900),(250,770),(20,520),(140,620))]+[(0,tube([(-60,y1,860),(-60,y1+30,850),(-60,y1+30,960),(-60,y1,950)],6,6))])
    part('fuze_head',g,'paint',['loft([(1050,%s),(1096,%s),(1176,%s)])'%tuple(pts(q) for q in([(10,312),(250,312),(250,440),(10,440)],[(10,312),(250,312),(250,440),(10,440)],[(10,312),(250,312),(250,372),(10,372)]))])
    part('fuze_dial',g,'dial',[(1,'bx(28,232,-40,40,0,5) | rot(-49.6,0,0) | move(0,406,1136)')])
    part('fuze_glow',g,'black',[(1,cy(40,300,330,-40,1290,14)),(1,cy(30,328,350,-40,1290,12)),(0,bx(-86,6,262,304,1244,1336))])
    part('pots',g,'paint',[bev(bx(-352,-150,322,470,470,640),6),(1,bev(bx(-358,-144,316,476,628,642),3)),(1,bx(-300,-190,468,496,520,590)),(1,tube([(-352,400,560),(-392,400,560),(-392,460,540)],8,6))]+[x for px in(-304,-200) for x in((2,rz([(0,640),(47,640),(47,700),(52,702),(52,718),(47,722),(47,738),(0,738)],18)+' | move(%d,396,0)'%px),(0,'bx(-60,60,-6,6,738,744) | move(%d,396,0)'%px))]+[(1,bx(-330,-170,250,330,600,624))])
    part('crank_l',g,'steel',[(1,cy(11,440,520,200,920,8)),(1,bx(188,212,512,524,820,932)),(1,cy(10,520,590,200,834,8))])
    part('gear_l',g,'paint',[bev(bx(360,476,300,400,810,930),7),(1,cy(30,398,424,420,870,12)),(1,cz(24,740,812,420,350,12))]+[(0,hexb(x,400,z,'y',1,9,7)[1]) for x in(376,460) for z in(826,914)])
    part('seat_l',g,'wood',[(2,rz([(0,652),(168,652),(172,658),(172,672),(166,678),(0,678)],24)+' | move(430,640,0)')])
    part('seat_l_arm',g,'paint',[(2,rod((430,640,650),(430,640,560),17,8)),(2,rod((430,640,576),(420,330,800),20,8)),(1,cz(60,640,654,430,640,12)),(1,rod((430,640,570),(560,700,330),14,8)),(1,rod((540,580,330),(580,820,330),12,8))])
# ============================== the shield
def lean(e): return e+' | rot(0,%.4f,0) | move(1085,0,300)'%-math.degrees(math.atan2(495,1785))
K_=1785/math.hypot(495,1785); V=lambda z: (z-300)/K_
def shield():
    g='shield'; T=9; top=V(2085); a,b_=V(985),V(1330); edge=lambda v: 890-80*v/top
    q=PORT; pv=[V(z) for z in PORT_Z]
    left=fil([(4,0),(890,0),(810,top),(272,top),(272,a),(4,a)],[0,30,40,30,40,0])
    right=[(-4,0),(-890,0),(-810,top),(q[0],top),(q[0],pv[0]),(q[1],pv[0]),(q[1],top),(-272,top),(-272,a),(-4,a)]
    dots=lambda s,l: [(0,Small(lean('cyl(7,5,segs=5,axis="x",at=(%g,%g,%g))'%(1.5,s*y,v)))) for y,v in l]
    rows=[(860-80*v/top,v) for v in range(60,1840,110)]+[(300,v) for v in range(1130,1840,110)]+[(y,30) for y in range(60,860,110)]
    part('shield_l',g,'paint',[lean(yz(left,-T,0))]+dots(1,rows+[(y,v) for y in(420,440) for v in(330,350,690,710,1120,1140)]))
    part('shield_r',g,'paint',[lean(yz(right,-T,0))]+dots(-1,[(y,v) for y,v in rows if not(y<645 and v>pv[0]-30 and y>370)]+[(y,v) for y in(420,440) for v in(330,350,690,710)]))
    # what stiffens it behind, the seam, handles
    part('shield_ribs',g,'paint',[(2,lean(bx(-40,-T+1,s*560-4,s*560+4,40,1000))) for s in(1,-1)]+[(2,lean(bx(-40,-T+1,*ys(s,276,284),a+20,top-20))) for s in(1,-1)]+[(2,lean(bx(-36,-T+1,-850,850,a-60,a-52))),(1,lean(bx(-T-7,8,-40,40,10,a-6)))]
        +[(0,lean(tube([(0,s*600,400),(38,s*600,400),(38,s*760,400),(0,s*760,400)],8,6))) for s in(1,-1)]+[(0,lean(tube([(0,s*330,v),(38,s*330,v),(38,s*330,v+150),(0,s*330,v+150)],8,6))) for s in(1,-1) for v in(1500,)])
    # the open lid of the port, on its hinges
    fl='bx(-3,4,-272,-2,%g,%g) | rot(0,0,%g) | move(%g,%g,0)'%(pv[0]-16,pv[1]+12,38,10,q[0]-4)
    part('port_lid',g,'paint',[lean(fl),(1,lean('bx(4,12,-240,-30,%g,%g) | rot(0,0,38) | move(10,%g,0)'%((pv[0]+pv[1])/2-14,(pv[0]+pv[1])/2+14,q[0]-4)))]+[(1,lean(cz(11,v-40,v+40,9,q[0]-4,8))) for v in(pv[0]+110,pv[1]-110)])
    part('port_rim',g,'paint',[(1,lean(bx(-T-10,6,q[0]-14,q[0]+3,pv[0]-14,pv[1]))),(1,lean(bx(-T-10,6,q[1]-3,q[1]+14,pv[0]-14,pv[1]))),(1,lean(bx(-T-9,5,q[0]+3,q[1]-3,pv[0]-14,pv[0]+3)))])
    # a small closed lid on the left; the wings
    part('lid_l',g,'paint',[(1,lean(bev(bx(0,7,450,640,1230,1560),2))),(0,lean(cz(9,1260,1330,8,644,8))),(0,lean(cz(9,1460,1530,8,644,8)))])
    for s,n in((1,'l'),(-1,'r')):
        k=math.degrees(math.atan2(80,1785)); w_=[(1088,0),(594,1787),(500,1787),(500,0)]
        part('wing_'+n,g,'paint',['side(%s,-4,5) | rot(%.3f,0,0) | move(0,%g,300)'%(pts(ccw(w_)),s*k,s*(888))]+[(1,'side(%s,-20,20) | rot(%.3f,0,0) | move(0,%g,300)'%(pts(ccw([(500,0),(508,0),(508,1787),(500,1787)])),s*k,s*888)),
            (1,'side(%s,%g,%g) | rot(%.3f,0,0) | move(0,%g,300)'%(pts(ccw([(1040,20),(1072,20),(584,1770),(556,1770)])),*ys(-s,2,9),s*k,s*888))]
            +[(0,Small('cyl(7,6,segs=5,axis="y",at=(%g,%g,%g)) | rot(%.3f,0,0) | move(0,%g,300)'%(1060-z*495/1785,s*5.5,z,s*k,s*888))) for z in range(60,1760,125)])
def band():
    q=PORT
    part('band','band','paint',[lean(yz([(q[0]-1,V(PORT_Z[1])),(q[1]+1,V(PORT_Z[1])),(q[1]+1,V(2085)),(q[0]-1,V(2085))],-8.4,-.6)),(1,lean(bx(-19,6,q[0]-14,q[1]+14,V(PORT_Z[1]),V(PORT_Z[1])+14)))])
# ============================== the right side: dials, quadrant, sight, handwheels
EL,TR=(-330,-560,1000),(100,-620,970)                    # the wheels' middles: elevation, traverse
EL_AX,TR_AX=-113,-118                                    # where their axes look
def wheel(n,c,phi,h):
    """A handwheel with four spokes and its handle, `h` degrees from the top."""
    g='right'; at=lambda e: aim(e,phi,*c); u=(-122*math.cos(math.radians(h)),122*math.sin(math.radians(h)))
    m=[10,6,4,4][L]; c_=[(150+13*math.cos(2*math.pi*i/m),13*math.sin(2*math.pi*i/m)) for i in range(m)]
    part('wheel_'+n,g,'black',[at(rz(c_,32))])
    part('wheel_spokes_'+n,g,'paint',[at(cz(30,-46,30,0,0,16)),(1,at(cz(22,28,42,0,0,14)))]+[at('loft([(18,[(-20,-8),(20,-8),(20,4),(-20,4)]),(146,[(-13,-6),(13,-6),(13,4),(-13,4)])]) | rot(90,0,0) | rot(0,0,%d)'%a) for a in(45,135,225,315)]+[(0,at('cyl(6,6,segs=6,at=(%.1f,%.1f,10))'%polar(40,a))) for a in(45,135,225,315)])
    part('wheel_grip_'+n,g,'steel',[at('cyl(9,60,segs=%d,at=(%g,%g,30))'%(S(8),*[v*150/122 for v in u])),at(rz([(0,36),(12,36),(15,46),(16,110),(12,128),(0,130)],10)+' | move(%g,%g,0)'%tuple(v*150/122 for v in u))])
def dials(n,x0,x1,z0,z1,y0,y1):
    g='right'; c,h=(x0+x1)/2,(z0+z1)/2
    part('dials_'+n,g,'paint',[bev(bx(x0,x1,-y1,-y0,z0,z1),7),(1,bev(bx(x0-6,x1+6,-y1-10,-y1+2,z0-6,z1+6),4)),(1,cz(36,z1-2,z1+44,c-20,-(y0+y1)/2,16)),(1,cz(40,z1+36,z1+46,c-20,-(y0+y1)/2,16))]+[(0,hexb(x,-y1-10,z,'y',-1,9,5)[1]) for x in(x0+10,x1-10) for z in(z0+10,z1-10)])
    r=(z1-z0)*.40; d=(x1-x0)*.225
    part('dial_face_'+n,g,'dial',[(2,side(fil([(c-d-r,h-r),(c+d+r,h-r),(c+d+r,h+r),(c-d-r,h+r)],r*.96,6),-y1-13,-y1-8))])
def right():
    g='right'
    dials('rear',-250,60,1268,1470,318,430); dials('front',110,330,1262,1430,318,436)
    part('dial_arms',g,'paint',[(1,bx(-200,-140,-322,-262,1300,1340)),(1,bx(-20,30,-322,-262,1290,1330)),(1,bx(190,250,-322,-262,1200,1320)),(1,bx(200,240,-420,-300,1180,1264))])
    # the quadrant: three arms and a graduated arc
    z=-352; ar=lambda a,r0,r1,h0,h1,t=7: 'loft([(%g,[(%g,-%g),(%g,-%g),(%g,%g),(%g,%g)]),(%g,[(%g,-%g),(%g,-%g),(%g,%g),(%g,%g)])]) | rot(0,%g,0) | move(%g,%g,%g)'%(r0,-h0,t,h0,t,h0,t,-h0,t,r1,-h1,t,h1,t,h1,t,-h1,t,90-a,TX,z,TZ)
    part('quadrant',g,'paint',[ar(a,40,432,19,13) for a in(-146,-133,-66)]+[(1,mv(ry([(0,z-14),(62,z-14),(66,z-8),(66,z+10),(0,z+10)],22),TX,0,TZ)),(1,cy(22,z-30,z-10,TX,TZ,6)),(1,side([(TX-18,TZ),(TX+18,TZ),(TX+12,TZ+128),(TX-12,TZ+128)],z-10,z+2)),(1,cy(16,z-34,z+4,TX,TZ+120,10))])
    part('quadrant_arc',g,'dial',[side([(TX+x,TZ+y) for x,y in sector(420,472,-152,-58,S(26))],z-13,z-5)])
    part('quadrant_link',g,'paint',[(2,rod((TX,z-24,TZ+120),(392,-430,1548),10,8)),(1,cy(15,-448,-412,392,1548,10))])
    # the gear of the elevation: column and case
    part('elevation_gear',g,'paint',[(1,bev(side(fil([(-110,1000),(60,1000),(60,1150),(-20,1180),(-110,1150)],26),-330,-262),4)),rod((-60,-320,1080),(-60,-420,1070),46,16),(1,rod((-60,-400,1070),(-250,-430,1030),40,14)),(1,rod((-150,-416,1050),(-170,-418,1046),52,14)),aim(bev('bx(-76,76,-70,70,-190,-44)',7),EL_AX,*EL),(1,aim('bx(-84,84,-78,78,-128,-114)',EL_AX,*EL)),(1,aim(cz(13,-170,-70,-84,40,8)+' | rot(90,0,0)',EL_AX,*EL))]
        +[(0,aim('cyl(9,10,segs=6,at=(%d,%d,-108))'%(x,y),EL_AX,*EL)) for x in(-74,74) for y in(-66,66)])
    part('sockets',g,'black',[x for i in(0,1) for x in((1,bev(bx(-126+i*92,-46+i*92,-398,-318,1158,1250),5)),(1,cy(30,-424,-396,-86+i*92,1196,14)))]+[(1,tube(spl([(-86,-400,1160),(-90,-412,1100),(-40,-380,1010),(60,-310,880)],3),8,6)),(1,tube(spl([(6,-400,1160),(0,-412,1100),(30,-380,1010),(110,-310,870)],3),8,6))])
    # the gear of the traverse, with its round dial
    part('traverse_gear',g,'paint',[aim(bev('bx(-84,84,-76,76,-270,-46)',8),TR_AX,*TR),(1,aim('bx(-96,96,-88,88,-196,-180)',TR_AX,*TR)),(1,aim('bx(-70,70,-64,64,-330,-260)',TR_AX,*TR)),(1,bx(190,330,-345,-240,880,1050)),(1,aim(cz(12,-150,-60,-100,40,8)+' | rot(0,0,0)',TR_AX,*TR)),(1,aim('bx(-112,-82,-50,-38,-150,-60)',TR_AX,*TR))]
        +[(0,aim('cyl(9,10,segs=6,at=(%d,%d,-174))'%(x,y),TR_AX,*TR)) for x in(-86,86) for y in(-78,78)])
    d=[TR[i]+(-225)*v for i,v in enumerate((math.cos(math.radians(TR_AX)),math.sin(math.radians(TR_AX)),0))]
    part('traverse_dial',g,'dial',[(1,cz(66,1006,1026,d[0],d[1],20))]); part('traverse_dial_rim',g,'steel',[(0,cz(14,1024,1034,d[0],d[1],10))])
    wheel('e',EL,EL_AX,EL_H); wheel('t',TR,TR_AX,TR_H)
    # the arm for the sight, its drum and disc, the small wheel; the double telescope
    part('sight_arm',g,'paint',[bev(yz(fil([(-262,1180),(-330,1180),(-480,1400),(-480,1500),(-400,1520),(-262,1300)],[0,10,30,20,30,20]),340,366),4),(1,side([(250,1180),(366,1180),(366,1330)],-318,-300)),(1,bx(330,420,-460,-400,1498,1566))])
    part('sight_drum',g,'paint',[mv(rx([(0,240),(112,240),(116,246),(116,262),(112,268),(84,268),(80,280),(80,392),(88,396),(88,412),(76,418),(0,420)],26),0,-455,1440),(1,cz(20,1262,1350,254,-455,12)),(1,cz(28,1296,1330,254,-455,12)),(1,rz([(0,1240),(60,1240),(64,1246),(64,1256),(58,1262),(0,1264)],20)+' | move(254,-455,0)'),(1,'cyl(8,46,segs=8,at=(254,-410,1222))')]+[(0,Small('cyl(8,7,segs=6,axis="x",at=(237.5,%.1f,%.1f))'%(-455+90*math.cos(q),1440+90*math.sin(q)))) for q in(.5,1.55,2.6,3.65,4.7,5.75)])
    part('telescope',g,'black',[(2,bev(bx(110,242,-505,-405,1392,1488),8)),(1,cx(38,20,130,-480,1420,16)),(1,cx(38,20,130,-420,1420,16)),(1,cx(30,96,236,-510,1476,14)),(1,cy(34,-560,-500,176,1420,16)),(1,cy(27,-574,-556,176,1420,14)),(1,cz(15,1486,1566,130,-440,10)),(1,cz(20,1486,1540,190,-440,12)),(0,rod((90,-520,1500),(160,-540,1380),9,8))])
    part('eyepieces',g,'pad',[(1,mv(rx([(0,22),(30,22),(38,10),(42,-16),(34,-30),(0,-30)],14),0,y,1420)) for y in(-480,-420)])
    part('seat_r',g,'wood',[rz([(0,SEAT[2]-28),(176,SEAT[2]-28),(180,SEAT[2]-22),(180,SEAT[2]-6),(174,SEAT[2]),(0,SEAT[2])],26)+' | move(%g,%g,0)'%SEAT[:2]]+[(0,Small('cyl(14,4,segs=8,at=(%g,%g,%g))'%(SEAT[0]+x,SEAT[1]+y,SEAT[2]+1))) for x,y in((50,0),(-50,0),(0,50),(0,-50))])
    x,y,h=SEAT; r=(x+FOOT[0],y+FOOT[1])
    part('seat_r_arm',g,'paint',[cz(18,h-150,h-26,x,y,10),(1,cz(60,h-40,h-27,x,y,14)),rod((x,y,h-136),(-150,-560,590),22,10),rod((-150,-560,590),(-60,-330,840),22,10),(1,'sphere(22,segs=10,at=(-150,-560,590))'),(1,bev(bx(-130,10,-350,-262,800,880),6)),(2,rod((x+16,y+10,h-140),(r[0],r[1],462),15,8)),(2,rod((r[0]-FOOT[2],r[1]+FOOT[3],462),(r[0]+FOOT[2],r[1]-FOOT[3],462),15,8))])
SEAT=(-430,-840,720); FOOT=(20,640,150,-20); EL_H,TR_H=80,80
# ============================== the cradle
def cradle():
    g='cradle'; B=1235; T=1352
    wall=[(-1700,1292),(-1360,B),(1242,B),(1242,T),(-1700,T)]
    fl=[(-1700,1292),(-1360,B),(1242,B),(1242,B+10),(-1358,B+10),(-1700,1302)]
    riv=[(0,rivet(x,s*93,z,'y',s,7,4)[1]) for s in(1,-1) for z in(B+16,T-24) for x in range(-1600+(0 if z<1290 else 45),1230,90) if not(x<-1500 and z<1300)]
    part('trough',g,'paint',[side(wall,82,93),side(wall,-93,-82),side(fl,-90,90),(1,bev(bx(-1712,-1690,-96,96,1290,1340),2)),(1,bx(-1690,1242,92,104,T-12,T-4)),(1,bx(-1690,1242,-104,-92,T-12,T-4))]+riv)
    part('rails',g,'steel',[bx(-1690,1240,52,100,T-4,T+4),bx(-1690,1240,-100,-52,T-4,T+4)])
    part('recoil',g,'paint',[cx(60,-600,1240,0,1298,18)]); part('recoil_nut',g,'steel',[(1,cx(34,-660,-598,0,1298,6)),(1,cx(20,-720,-655,0,1298,8))])
    part('front_cap',g,'paint',[bev(bx(1230,1262,-104,104,B-8,T+6),4),bev(yz(fil([(-62,1246),(62,1246),(74,1300),(56,1344),(-56,1344),(-74,1300)],[24,24,24,20,20,24]),1255,1490),8),(1,cx(40,1484,1506,0,1296,14)),(1,cx(22,1500,1520,0,1296,6)),(1,bev(bx(900,1232,-96,96,T-2,1396),8))]+[(0,hexb(1262,y,z,'x',1,9,8)[1]) for y in(-90,90) for z in(1246,1292,1338)])
    # the arms on the trunnions, down to the trough and up to the recuperator
    for s,n in((1,'l'),(-1,'r')):
        a=lambda u,v: ys(s,u,v)
        arm=fil([(-690,1240),(-420,1240),(-330,1400),(-250,1470),(-120,1500),(40,1500),(80,1640),(40,1760),(-60,1812),(-210,1812),(-330,1700),(-500,1672),(-640,1660),(-672,1585),(-660,1480),(-700,1380)],[14,14,60,40,60,20,60,60,30,30,90,50,60,60,60,40])
        part('arm_'+n,g,'paint',[bev(side(arm,*a(200,226)),5),mv(ry([(0,s*196),(86,s*196),(86,s*236),(80,s*242),(0,s*242)],26),TX,0,TZ),(1,side(strip([(-600,1300),(-560,1400),(-520,1480)],12),*a(224,240))),cy(44,s*236,s*262,TX,TZ,20),(1,bx(-690,-430,*a(88,212),1238,1256)),(2,bx(-690,-430,*a(88,206),1300,1316)),(1,cy(24,s*88,s*236,-560,1286,12)),(1,side([(-330,1400),(-250,1470),(40,1470),(-60,T-10),(-330,T-10)],*a(92,204)))]
            +[(0,hexb(x,s*226,z,'y',s,11,8)[1]) for x,z in((-640,1300),(-470,1290),(-10,1540),(0,1640),(-120,1760),(-440,1640))])
    box_=lambda x: [(-201,1490),(-201,1700),(-112,1830),(112,1830),(201,1700),(201,1490),(178,1490),(178,1690),(102,1806),(-102,1806),(-178,1690),(-178,1490)]
    part('saddle',g,'paint',[bev(yz(box_(0),-150,40),4),(2,bev(yz([(-160,1790),(160,1790),(130,1858),(-130,1858)],-330,60),6)),(1,yz(box_(0),-10,10)+' | move(0,0,6)'),(1,bx(-330,60,-10,10,1700,1800)),(1,bx(-340,-320,-120,120,1700,1850))],['cyl(171,900,segs=%d,axis="x",at=(-100,0,%d))'%(S(30),BORE)])
    # the recuperator over the barrel, with its strap at the front
    part('recuperator',g,'paint',[mv(rx([(0,-452),(58,-452),(58,-430),(96,-426),(98,-420),(98,-392),(92,-386),(92,60),(96,64),(96,84),(92,88),(92,700),(96,704),(96,720),(92,724),(92,1030),(98,1036),(98,1066),(92,1074),(60,1082),(46,1084),(46,1150),(40,1156),(0,1156)],32),0,0,1895),(1,cx(26,1150,1172,0,1895,6)),(1,bev(bx(-420,-330,-60,60,1970,2004),6))]+[(0,Small('cyl(9,8,segs=6,axis="x",at=(-429,%.1f,%.1f))'%(78*math.cos(q),1895+78*math.sin(q)))) for q in(.2,1.25,2.3,3.35,4.4,5.45)])
    part('strap',g,'paint',[mv(rx([(93,862),(100,862),(100,902),(93,902)],28),0,0,1895)]+[x for s in(1,-1) for x in((2,tube(spl([(882,s*98,1880),(882,s*134,1780),(882,s*140,1540),(882,s*128,1380),(882,s*108,1330)],3),13,8)),(1,side([(836,1262),(928,1262),(900,1350),(864,1350)],*ys(s,92,104))),(1,cy(15,s*100,s*128,882,1336,8)))])
    part('sight_foot',g,'black',[(1,cz(24,1984,2006,-120,0,12)),(1,cz(13,2000,2060,-120,0,10)),(1,cz(24,2036,2046,-120,0,12)),(1,cz(24,2060,2072,-120,0,12)),(1,bev(bx(-150,-90,-34,34,1976,1994),4))])
    # the toothed arc below, and its web
    c=lambda r,a: (TX+r*math.cos(math.radians(a)),TZ+r*math.sin(math.radians(a))); a0,a1=-141,-45; n=[46,24,0,0][L]
    teeth=[c(r,a0+(a1-a0)*(i+f)/n) for i in range(n) for f,r in((0,598),(.25,614),(.5,614),(.75,598))]+[c(598,a1)] if n else [c(610,a0+(a1-a0)*i/S(24)) for i in range(S(24)+1)]
    part('arc',g,'paint',[side(teeth+[c(570,a1-(a1-a0)*i/S(24)) for i in range(S(24)+1)],-22,22)])
    web=[c(576,a0+(a1-a0)*i/S(24)) for i in range(S(24)+1)]+[(-180,B+4),(-1040,B+4)]
    part('arc_web',g,'paint',[side(web,-7,7),(1,bx(-990,-200,-40,40,B-14,B+3))]+[(2,'bx(%g,%g,-20,20,-6,6) | rot(0,%g,0) | move(%d,0,%d)'%(360,572,-a,TX,TZ)) for a in(-126,-92,-58)],[(1,side([c(550,-133),c(550,-126-3),c(550,-97),(-660,B-24),(-900,B-24)],-30,30)),(1,side([c(550,-87),c(550,-63),(-290,B-24),(-600,B-24)],-30,30))])
    # levers at the breech
    part('levers',g,'paint',[(1,tube(spl([(-900,-104,1330),(-900,-190,1350),(-930,-250,1400),(-1000,-262,1410),(-1130,-262,1380)],3),15,8)),(1,bev(bx(-1010,-850,-150,-102,1280,1346),5)),(1,bev(bx(-900,-700,104,150,1270,1340),5)),(1,tube(spl([(-800,150,1300),(-800,190,1300),(-820,206,1240),(-850,210,1150)],3),14,8)),(1,cy(20,104,176,-800,1300,12))])
# ============================== the gun
def gun():
    g='gun'
    part('jacket',g,'barrel',[mv(rx([(0,-540),(160,-540),(163,-530),(163,-250),(150,-230),(148,40),(138,60),(130,1180),(134,1184),(134,1210),(128,1214),(127,1660),(137,1664),(139,1670),(139,1716),(137,1722),(126,1726),(126,1800),(133,1804),(133,1850),(126,1854),(124,2360),(120,2378),(101,2474),(99,2490),(84,2492),(0,2492)],40),0,0,BORE)])
    part('tube',g,'barrel',[mv(rx([(0,2480),(84,2480),(78,2900),(63,3940),(66,3950),(66,3982),(63,3988),(48,3988),(44.5,3982),(44,3680),(0,3680)],30),0,0,BORE)])
    y=186; z0,z1=BORE-184,BORE+182
    ring=[(-y,z0+22),(-y+22,z0),(y-22,z0),(y,z0+22),(y,z1-60),(y-60,z1),(-y+60,z1),(-y,z1-60)]
    cut=['cyl(66,460,segs=%d,axis="x",at=(-960,0,%d))'%(S(28),BORE),bx(-1000,-870,0,260,BORE-66,BORE+66),bx(-884,-747,-400,260,BORE-92,BORE+92),(1,'rx([(0,-960),(96,-960),(66,-900),(0,-900)],%d) | move(0,0,%d)'%(S(28),BORE)),]
    part('breech',g,'barrel',[bev(yz(ring,-950,-500),9),(1,bev(bx(-560,-440,-120,120,z1-20,z1+18),6)),(1,bx(-940,-520,-62,62,z0-3,z0+8))]+[(0,hexb(-950,s*150,z,'x',-1,10,7)[1]) for s in(-1,) for z in(z0+40,z1-90)],cut)
    part('breech_top',g,'barrel',[mv(rz([(0,z1-4),(92,z1-4),(94,z1+4),(94,z1+30),(98,z1+34),(98,z1+44),(90,z1+52),(40,z1+58),(0,z1+58)],26),-850,-60,0),(1,bev(bx(-960,-920,-60,0,z1-90,z1+22),5)),(1,cz(18,z1-60,z1+40,-962,-30,10)),(1,bev(bx(-770,-600,10,110,z1-6,z1+40),6)),(1,bev(bx(-690,-600,16,104,z1+20,1948),8)),(1,cy(30,0,120,-645,1895,14))])
    part('rod',g,'steel',[cx(24,-660,900,0,1895,14),(1,cx(38,-600,-560,0,1895,6))])
    part('slot_end',g,'steel',[(1,bev(bx(-883,-748,-190,-176,BORE-91,BORE+91),3))])
def block():
    """The breech block, closed, and the case before it: a shot slides the block to the left and throws the case out."""
    part('block_','block','steel',[bev(bx(-881,-750,-172,158,BORE-90,BORE+90),4),(1,cx(26,-889,-876,0,BORE,14)),(1,cx(12,-895,-884,0,BORE,10)),(1,cx(10,-889,-876,100,BORE+34,8)),(1,cx(10,-889,-876,100,BORE-34,8)),(1,bx(-886,-876,60,150,BORE-14,BORE+14))])
    part('case_','case','brass',[mv(rx([(0,-746),(56,-746),(56,-740),(52,-737),(52,-733),(54,-730),(51,-300),(46,-262),(45.5,-176),(43,-176),(43,-720),(0,-720)] if L<2 else [(0,-746),(55,-746),(51,-280),(45,-176),(0,-176)],20),0,0,BORE)])
EYE=(545,-510,1480)
def view():
    """Rings about the player's line of sight, 25 cm ahead of his eye."""
    x,y,z=EYE; x+=250
    part('view_ring','view','black',[mv(rx([(47,0),(50,-4),(54,-4),(56,0),(56,26),(52,30),(47,26)],44),x,y,z),(0,mv(rx([(50,6),(59,6),(59,12),(50,12)],44),x,y,z)),(0,rod((x+12,y,z-52),(x-130,y,z-165),12,8)),(0,cy(10,y+54,y+72,x+13,z,14)),(0,cy(7,y+70,y+76,x+13,z,12))])
def far():
    """Level 3: what is left of it at 45 m and more, in plain shapes."""
    P=' | move(%g,0,0)'%PIV
    part('beam','base','low',[bx(-2895,2895,-230,230,62,TOP),'cyl(560,196,segs=8,at=(0,0,158))'],(),P)
    for s,n in((1,'l'),(-1,'r')):
        Q=' | rot(0,0,%d) | move(%g,0,0)'%(90*s,PIV); part('outrigger_'+n,'base','low',[side([(480,TOP),(480,62),(1500,76),(2400,130),(2400,TOP-20)],-175,175),'cyl(80,390,segs=5,at=(%d,0,205))'%OUT_,'cyl(272,20,segs=8,at=(%d,0,10))'%OUT_],(),Q)
    for f in(1,-1): part('jack_%d'%(f>0),'base','low',['cyl(80,390,segs=5,at=(%d,0,205))'%(f*JACK),bx(f*JACK-270,f*JACK+270,-250,250,0,16),bx(f*2660-40,f*2660+40,-335,335,110,190)],(),P)
    part('pedestal','base','low',['revolve([(0,250),(392,250),(350,290),(268,700),(288,732),(0,732)],segs=11)'],(),P)
    part('turn_ring','mount','paint',['cyl(301,64,segs=11,at=(0,0,752))'],(),P)
    prof=[(-205,775),(510,775),(516,990),(388,1250),(150,1407),(-165,1565),(-400,1655)]+[(TX+96*math.cos(math.radians(a)),TZ+96*math.sin(math.radians(a))) for a in(80,130,180,220)]+[(-370,1345),(-244,1190),(-190,1000)]
    for s,n in((1,'l'),(-1,'r')):
        part('plate_'+n,'mount','paint',[side(prof,*ys(s,248,300))]); part('spring_'+n,'mount','paint',['cyl(86,1490,segs=6,axis="x",at=(800,%d,1084))'%(s*160),bx(448,512,*ys(s,60,262),790,1084)])
    part('webs','mount','paint',[bx(-190,480,-249,249,784,1040),bx(500,650,-120,120,640,1024)])
    part('fuze_box','mount','paint',[side([(-138,1050),(275,1050),(275,700),(30,490),(-138,490)],312,456),bx(10,250,312,410,1050,1176),bx(-352,-150,322,470,470,735)]); part('seat_l','mount','wood',['cyl(172,26,segs=8,at=(430,640,665))']); part('seat_l_arm','mount','paint',['rod((430,640,576),(420,330,800),24,4)'])
    a,t=V(985),V(2085); q=PORT; pv=V(PORT_Z[0])
    part('shield_l','shield','paint',[lean(yz([(0,0),(890,0),(810,t),(272,t),(272,a),(0,a)],-9,0))]); part('shield_r','shield','paint',[lean(yz([(0,0),(-890,0),(-810,t),(q[0],t),(q[0],pv),(q[1],pv),(q[1],t),(-272,t),(-272,a),(0,a)],-9,0))]); band()
    part('port_lid','shield','paint',[lean('bx(-3,4,-272,-2,%g,%g) | rot(0,0,38) | move(10,%g,0)'%(pv,V(PORT_Z[1]),q[0]-4))])
    for s,n in((1,'l'),(-1,'r')): part('wing_'+n,'shield','paint',['side(%s,-5,5) | rot(%.3f,0,0) | move(0,%g,300)'%(pts(ccw([(1088,0),(594,1787),(500,1787),(500,0)])),s*math.degrees(math.atan2(80,1785)),s*888)])
    part('dials','right','paint',[bx(-250,60,-440,-300,1262,1480),bx(110,330,-440,-300,1256,1440),bx(-126,46,-420,-262,1000,1250)]); part('quadrant','right','paint',[side([(TX,TZ+40),(TX-430,TZ-240),(TX-390,TZ-275),(TX,TZ-60),(TX+160,TZ-440),(TX+210,TZ-420)],-366,-340)])
    part('wheels','right','black',[aim('cyl(160,24,segs=8)',EL_AX,*EL),aim('cyl(160,24,segs=8)',TR_AX,*TR)]); part('gears','right','paint',[aim('bx(-76,76,-70,70,-190,-10)',EL_AX,*EL),aim('bx(-84,84,-76,76,-320,-10)',TR_AX,*TR)])
    part('sight','right','paint',['cyl(100,190,segs=8,axis="x",at=(330,-455,1440))',bx(330,370,-480,-262,1180,1500)]); part('telescope','right','black',[bx(20,250,-510,-400,1390,1490)])
    x,y,h=SEAT; part('seat_r','right','wood',['cyl(180,28,segs=8,at=(%g,%g,%g))'%(x,y,h-14)]); part('seat_r_arm','right','paint',['rod((%g,%g,%g),(-150,-560,590),26,4)'%(x,y,h-130),'rod((-150,-560,590),(-60,-330,840),26,4)','rod((%g,%g,%g),(%g,%g,462),18,4)'%(x,y,h-120,x+FOOT[0],y+FOOT[1])])
    part('trough','cradle','paint',[side([(-1700,1292),(-1360,1235),(1242,1235),(1242,1356),(-1700,1356)],-98,98),bx(1242,1500,-68,68,1246,1344),bx(-690,-430,-210,210,1238,1310),side([(TX+604*math.cos(math.radians(a)),TZ+604*math.sin(math.radians(a))) for a in(-141,-117,-93,-69,-45)]+[(-180,1240),(-1040,1240)],-20,20)])
    for s,n in((1,'l'),(-1,'r')): part('arm_'+n,'cradle','paint',[side([(-690,1240),(-420,1240),(-250,1470),(40,1500),(80,1640),(-60,1830),(-210,1830),(-330,1700),(-640,1660),(-660,1480)],*ys(s,196,240))])
    part('saddle','cradle','paint',[yz([(-226,1690),(226,1690),(120,1840),(-120,1840)],-240,40)]); part('recuperator','cradle','paint',['cyl(96,1530,segs=8,axis="x",at=(310,0,1895))'])
    part('gun_','gun','barrel',[bx(-950,-500,-186,186,1360,1722),'rx([(0,-540),(162,-540),(145,40),(126,1200),(124,2370),(82,2490),(63,3988),(0,3988)],8) | move(0,0,%d)'%BORE,'cyl(96,60,segs=7,at=(-850,-60,1750))',bx(-690,-600,16,104,1700,1945)]); part('block_','block','steel',[bx(-960,-930,-60,190,BORE-64,BORE+64)])
if L==3: far()
else:
    base(); mount(); shield(); band(); right(); cradle(); gun(); block()
    if L==0: view()
os.makedirs(sys.argv[2],exist_ok=True)
with open(OUT+'.sculta','w',newline='\n') as f: f.write('\n'.join(out)+'\n')
sys.exit(subprocess.call([os.environ.get('SCULTA_EXE') or 'sculta','eval','--scene','--strict','--no-fs','--out',OUT+'.glb',OUT+'.sculta']))
