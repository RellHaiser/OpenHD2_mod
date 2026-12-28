"""The shape of the 7.5 cm PaK 40, for Sculta (https://github.com/wrong-nebula/sculta).

    python tools/pak40_source.py LEVEL DIR [GROUP ...]

writes DIR/PaK40_LEVEL.sculta and has Sculta (SCULTA_EXE, or `sculta` from the PATH) make DIR/PaK40_LEVEL.glb of it, which tools/build_pak40.py reads.

LEVEL   0 to 3, the full gun to the plain shapes of `far`. The same description with fewer sides, fewer bevels and without the small parts
GROUP   only these: barrel, cradle, upper, shield, lower, wheel, trail_l, trail_r

Millimetres, x to the muzzle from the axle, y to the left, z up from the ground, the gun level.
"""
import math,os,subprocess,sys
L=int(sys.argv[1]); OUT=os.path.join(sys.argv[2],'PaK40_%d'%L); WANT=sys.argv[3:]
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
B=930                                                    # the bore's height
TX=-310                                                  # the trunnions
# ============================== barrel, recoiling
if 1:
    r=[(-560,0),(-560,84),(-300,82),(-190,76),(540,75),(543,77.5),(562,77.5),(566,75),(576,67.5),(1200,63.5),(2255,57.5),(2256,64),(2262,66),(2296,66),(2302,64),(2302,57.5),(2468,57.5),(2470,55),(2470,37.5),(2200,37.5),(2200,0)]
    part('barrel','barrel','paint',[mv(rx([(b,a) for a,b in r],48),0,0,B)])
    f=2712
    o=[(0,50),(0,66),(-3,80),(-12,98),(-28,115),(-48,126),(-60,128),(-86,128),(-91,125),(-104,104),(-112,101),(-182,101),(-192,106),(-203,125),(-208,128),(-224,128),(-229,126),(-246,110),(-300,86),(-352,72),(-396,67.5),(-400,69),(-404,71),(-444,71),(-448,69),(-448,57),
       (-240,57),(-240,46),(-206,46),(-206,50),(-196,88),(-104,88),(-78,82),(-74,50)]
    ch='rx(%s,%d)'%(pts([(0,-316),(62,-316),(84,-262),(84,-240),(0,-240)]),S(32))
    part('muzzle_brake','barrel','paint',[mv(rx([(b,a) for a,b in o],48),f,0,B)],
      [mv(ch,f,0,B), bx(f-184,f-108,-200,200,B-63,B+63), bx(f-318,f-246,-200,200,B-50,B+50)])
    # breech ring
    b=[(-104,-140),(104,-140),(125,-122),(125,72),(92,139),(-40,139),(-125,88),(-125,-122)]
    blk=bev('yz(%s,-980,-512)'%pts([(y,z+B) for y,z in b]),3,'all')
    T='rx(%s,%d)'%(pts([(0,-10),(88,-10),(82,16),(66,34),(63,46),(63,196),(0,196)]),S(36))
    part('breech_ring','barrel','paint',[blk,cx(98,-530,-490,0,B,40),
        (1,bev(bx(-700,-516,-131,-60,B+38,B+80),4)),(1,bev(bx(-640,-516,-132,132,B-118,B-40),4))],
      [mv(T,-980,0,B),mv(yz([(-140,-66),(0,-63),(0,63),(-140,66)],-1000,-800),0,0,B),bx(-862,-744,-150,36,B-60,B+60),(0,bx(-618,-590,-150,-122,B-104,B-64))])
    part('breech_block','barrel','steel',[bev(bx(-858,-748,-112,34,B-58,B+58),2)],
      [mv(rx([(0,-20),(63,-20),(63,58),(58,62),(0,62)],36),-862,0,B)] )
    part('breech_face','barrel','steel',[mv(rx([(0,0),(48,0),(48,-3),(40,-5),(33,-5),(33,-3),(30,-3),(30,-7),(0,-7)][::-1],32),-800,0,B)],[(0,bx(-812,-804,-5,5,B-20,B-8)),(0,bx(-812,-804,-5,5,B+8,B+20))])
    # closing gear on the breech
    part('closing_cylinder','barrel','paint',[mv(rx([(0,-990),(33,-990),(36,-986),(36,-960),(33,-957),(33,-676),(35,-672),(35,-660),(30,-654),(0,-654)],24),0,100,B+134)],[(0,mv(rx([(0,-1000),(20,-1000),(20,-982),(0,-982)],16),0,100,B+134))])
    part('closing_rod','barrel','steel',[cx(12,-660,-590,100,B+134,14),(0,cx(9,-985,-978,100,B+134,6))])
    part('closing_link','barrel','paint',[bev(bx(-606,-566,82,124,B+112,B+154),3),mv(ro('extrude2d(slot2d(170,52,segs=%d),0,18)'%S(16),90,90,0),-588,146,B+30),mv(ro('extrude2d(slot2d(96,30,segs=%d),0,9)'%S(12),90,90,0),-588,154,B+20),bx(-602,-574,112,140,B+70,B+130),(1,cy(15,120,160,-588,B-30,14))])
    part('breech_crank','barrel','dark',[bev(bx(-985,-880,-46,36,B+138,B+146),3,'vertical'),cz(25,B+140,B+176,-935,-6,24),(1,cz(20,B+176,B+186,-935,-6,20)),bev(mv(ro(bx(0,250,-14,14,B+150,B+170),0,0,-8),-935,-6,0),3),cz(17,B+146,B+178,-688,-41,16),
        mv('revolve(%s,segs=%d)'%(pts([(0,0),(11,0),(13,40),(11,84),(7,90),(0,90)]),S(14)),-688,-41,B+172),(0,bev(bx(-716,-702,-46,-36,B+170,B+232),3)),
        hexb(-975,-34,B+146,'z'),hexb(-895,-34,B+146,'z')])
    part('breech_fittings','barrel','paint',[(1,bev(bx(-845,-700,20,62,B+138,B+150),3)),(0,cz(14,B+150,B+164,-820,42,12)),(0,bev(bx(-800,-735,30,50,B+150,B+166),3)),(0,cz(9,B+160,B+192,-742,40,10)),(0,bev(bx(-590,-540,-60,10,B+136,B+160),3)),(0,bev(bx(-660,-610,-30,10,B+136,B+152),3)),
        (0,bev(bx(-930,-800,124,130,B-86,B+74),3,'all')),(1,cy(12,118,160,-866,B-20,10)),(1,mv(ro(bev(bx(-8,8,0,14,-70,10),2),0,18,0),-866,142,B-20)),(0,cy(8,120,146,-700,B-60,8)),
        (0,mv('torus(26,8,segs=%d,rings=8) | rot(20,0,0) '%S(18),-1002,-88,B-128))])
    # the slide that carries the barrel on the cradle
    part('barrel_shoe','barrel','paint',[bev(bx(372,536,-104,104,792,846),4),(1,bev(bx(380,528,88,112,846,884),4)),(1,bev(bx(380,528,-112,-88,846,884),4)),bx(384,524,-92,92,840,880)]+[(1,Small('cyl(13,14,segs=6,axis="y",at=(%d,%d,866))'%(x,s*117))) for x in(418,490) for s in(1,-1)],[cx(70,300,600,0,B,32)])
    part('breech_runners','barrel','steel',[bx(-976,-520,s*70-24,s*70+24,786,796) for s in(1,-1)])
part('case','case','brass',[mv(rx([(0,-740),(50,-740),(50,-734),(46,-730),(46,-726),(49.5,-722),(46,-180),(39.5,-120),(39.5,-26),(37.5,-26),(37.5,-120),(43,-182),(43,-700),(0,-700)],20),0,0,B)])
# ============================== cradle, elevating
if 1:
    o=[(118,790),(118,779),(108,779),(108,694),(84,658),(46,644),(-46,644),(-84,658),(-108,694),(-108,779),(-118,779),(-118,790),(-66,790),(-66,780),(-100,780),(-100,697),(-79,665),(-44,652),(44,652),(79,665),(100,697),(100,780),(66,780),(66,790)]
    it=['yz(%s,-1525,545)'%pts(o)]
    it+=[(1,bev(bx(-1528,-1440,s*110-4,s*110+4,650,778),3)) for s in(1,-1)]
    it+=[(1,bev(bx(-1560,-1494,s*122-13,s*122+13,694,732),4)) for s in(1,-1)]+[(1,side([(-1528,652),(-1470,652),(-1482,612),(-1512,606)],s*104-9,s*104+9)) for s in(1,-1)]
    it+=[rivet(x,s*108,764,'y',s) for x in range(-1420,-440,98) for s in(1,-1)]+[rivet(x,s*114,z,'y',s) for x in(-1510,-1462) for z in(680,765) for s in(1,-1)]
    it+=[rivet(x,s*99,z,'y',-s,5,3) for x in range(-1420,-960,98) for z in(764,) for s in(1,-1)]
    part('cradle','cradle','paint',it)
    part('recoil_cylinders','cradle','paint',[cx(31,-985,500,s*36,706,20) for s in(1,-1)]+[(1,cx(20,-1012,-984,s*36,706,14)) for s in(1,-1)])
    n=[(546,628),(576,622),(660,742),(660,838),(546,846)]
    part('cradle_nose','cradle','paint',[bev(side(n,-122,122),5),bev(bx(392,556,-116,116,632,780),4),(1,bev(bx(552,580,-128,128,630,850),4))]+[(1,cy(11,s*116,s*136,520,700,10)) for s in(1,-1)]+[hexb(566,s*127,z,'y',s) for z in(680,800) for s in(1,-1)]
        +[(1,bev(bx(250,372,s*112-4,s*112+4,648,776),3)) for s in(1,-1)]+[rivet(x,s*115,z,'y',s,8,6) for x in(268,354) for z in(666,758) for s in(1,-1)])
    part('trunnion_arms','cradle','paint',[bev(side([(-470,672),(-150,672),(-222,850),(-246,B+30),(-268,B+52),(-352,B+52),(-374,B+30),(-392,850)],s*131-19,s*131+19),6) for s in(1,-1)]+[bev(bx(-480,-140,-112,112,650,700),5)]+[cy(40,s*146,s*236,TX,B,24) for s in(1,-1)])
    a=[(-1498,150,790),(-1498,182,790),(-690,196,800),(-690,164,800)]
    part('loader_rail','cradle','paint',[bev(bx(-1500,-700,150,186,776,788),2),(1,bev(bx(-1500,-700,180,187,752,788),2))]+[(2,cy(9,104,182,x,770,10)) for x in(-1450,-1260,-1070,-880,-730)]+[(0,Small('cyl(11,8,segs=6,axis="y",at=(%d,190,766))'%x)) for x in(-1450,-1260,-1070,-880,-730)])
    g=[(-440,196,986),(-560,196,996),(-700,180,1002),(-1120,180,984),(-1160,180,970),(-1180,180,936),(-1180,180,790),(-1166,180,752),(-1130,180,733),(-1040,180,732),(-920,180,748),(-820,180,776)]      # (nearer to the breech than the real one: the gunner's arm is there)
    if L>1: g=[g[0],g[2],g[4],g[6],g[8],g[11]]
    part('recoil_guard','cradle','paint',[tube(g,12,10),(3,'side(%s | cut2d(circle2d(48,at=(-1062,858),segs=%d)),177,183)'%(pts([(-1174,790),(-1162,755),(-1130,738),(-1040,736),(-940,748),(-930,800),(-950,880),(-930,950),(-890,994),(-1120,980),(-1174,936)]),S(24))),(1,mv('torus(48,6,segs=%d,rings=6) | rot(90,0,0)'%S(24),-1062,180,858)),(2,bev(bx(-840,-800,100,178,744,772),3))])
    # the shutter that follows the barrel in the shield's slot
    sh=[(126,890),(126,1010)]+[(126*math.cos(math.radians(t)),1010+95*math.sin(math.radians(t))) for t in range(15,180,[15,15,33,55][L])]+[(-126,1010)]
    n_=[12,8,6,4][L]; sh=sh+[(-126,890),(-88,890)]+[(-88*math.cos(math.pi*t/n_),B+88*math.sin(math.pi*t/n_)) for t in range(n_+1)]+[(88,890)]
    part('shutter','cradle','paint',['yz(%s,-164,-159)'%pts(sh)])
    part('shutter_arms','cradle','paint',[(2,bev(bx(-240,-157,s*120-5,s*120+5,894,918),2)) for s in(1,-1)])
    part('chin_plate','cradle','paint',[(2,ro(bev(bx(-3,3,-86,86,-95,20),2,'all'),0,-18,0)+' | move(300,0,632)')])
# ============================== upper carriage
if 1:
    c=[(-505,556),(-95,556),(-212,890),(-246,B+48),(-268,B+66),(-352,B+66),(-374,B+48),(-396,890)]
    it=[]
    for s in(1,-1):
        it+=[bev(side(c,min(s*158,s*196),max(s*158,s*196)),5),(1,bev(bx(-352,-268,min(s*150,s*204),max(s*150,s*204),B+30,B+76),4)),cy(47,s*196,s*232,TX,B,24),(1,cy(30,s*232,s*243,TX,B,20)),
             (0,cy(6,s*140,s*214,-352,B+52,8)),(0,cy(22,s*194,s*200,-250,680,16))]
        it+=[hexb(x,s*200,574,'z',1) for x in(-460,-380,-240,-140)]
    it+=[bev(bx(-548,-60,-238,238,540,562),5,'vertical'),cz(236,528,544,-290,0,40)]
    part('cheeks','upper','paint',it,[(0,side([(-330,B-60),(-290,B-60),(-290,B+90),(-330,B+90)],s*177-8,s*177+8)) for s in(1,-1)])
    # equilibrators, one each side
    for s,n in((1,'l'),(-1,'r')):
        part('equilibrator_'+n,'upper','paint',[side([(-338,B+22),(-300,B+36),(-214,B+92),(-196,B+84),(-196,B+62),(-280,B-24),(-326,B-28)],min(s*236,s*258),max(s*236,s*258)),cy(15,s*226,s*284,-206,B+74,14),
            mv('revolve(%s,segs=%d)'%(pts([(0,-250),(8,-250),(12,-236),(12,-214),(24,-208),(29,-196),(24,-184),(29,-172),(24,-160),(31,-152),(31,-26),(27,-14),(14,-8),(14,14),(0,14)]),S(18)),-206,s*272,B+74),bx(-222,-190,min(s*196,s*272),max(s*196,s*272),B-190,B-172)])
    # elevating and traversing gear, left
    part('gear_boxes','upper','paint',[bev(bx(-505,-395,196,300,706,800),5),cy(27,296,420,-452,752,18),(1,cy(33,296,312,-452,752,18)),bev(bx(-560,-470,196,250,600,690),5),rod((-470,250,640),(-590,300,650),20,14),(1,cx(26,-520,-480,232,752,14)),(0,cz(9,796,812,-452,250,8)),(0,cz(9,776,792,-452,360,8)),bev(bx(-470,-420,226,266,560,712),4)]
        +[hexb(x,300,z,'y',1,7,6) for x in(-492,-408) for z in(720,786)])
    def wheel(n,ax,c,sg):
        e=['torus(86,11,segs=%d,rings=%d)'%(S(28),S(10)),'cyl(20,30,segs=%d)'%S(16)]+['cyl(%d,80,segs=%d,axis="x",at=(46,0,0)) | rot(0,0,%d)'%(8,S(8),a) for a in(45,135,225,315)]
        R={'y':(-90,0,0),'x':(0,-90,0)}[ax]
        P=' | rot(%d,%d,%d) | move(%g,%g,%g)'%(*R,*c)
        part(n,'upper','paint',e,place=P)
        part(n+'_grip','upper','wood',[mv('revolve(%s,segs=%d)'%(pts([(0,8),(13,8),(15,30),(15,64),(12,72),(0,72)]),S(12)),0,-86,0)],place=P)
    wheel('elevating_wheel','y',(-452,434,752),1); wheel('traversing_wheel','x',(-606,306,654),1)
    part('firing_button','upper','steel',[cy(7,440,486,-452,752,10),mv(ry([(0,0),(27,0),(27,5),(18,14),(0,18)],18),-452,484,752)])
    part('sight_arm','upper','paint',[cy(33,232,268,TX,B,20),bev(side([(-352,B-62),(-292,B-72),(-262,B-30),(-262,B+40),(-352,B+40)],262,284),4),bev(bx(-352,-262,262,344,B+36,B+66),4),(1,bev(bx(-346,-268,276,356,B-88,B-64),4))])
    part('sight_drum','upper','dark',[mv(ry([(0,0),(62,0),(66,4),(66,34),(62,38),(0,38)],36),-318,300,B-14)]+[(1,mv(ro(bev(bx(48,72,-8,24,-9,9),3),0,a,0),-318,330,B-14)) for a in range(0,360,60)]+[(1,cy(34,280,304,-318,B-14,24))])
    part('sight','upper','dark',[mv(rx([(0,-640),(24,-640),(33,-634),(34,-604),(28,-590),(28,-566),(23,-560),(23,-300),(29,-292),(29,-196),(25,-192),(0,-192)],24),0,322,B+92),bev(bx(-440,-330,296,348,B+58,B+80),3),(1,bev(bx(-420,-350,308,336,B+76,B+128),3)),(0,cz(12,B+110,B+136,-500,322,12)),(0,cy(11,340,362,-470,B+92,12))])
    part('sight_glass','upper','glass',[cx(20,-642,-638,322,B+92,18),cx(24,-194,-190,322,B+92,18)])
# ============================== shield
A=(-95,250,1240);BB=(300,280,600);C=(-566,720,1110)
def sub(a,b): return [a[i]-b[i] for i in range(3)]
def cr(a,b): return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
def nz(a): m=math.sqrt(sum(c*c for c in a)); return [c/m for c in a]
def dot(a,b): return sum(p*q for p,q in zip(a,b))
def frame(o,u,n):                    # u: local x, n: local z (outwards)
    v=cr(n,u); M=[[u[i],v[i],n[i]] for i in range(3)]
    ry_=math.asin(-M[2][0]); rx_=math.atan2(M[2][1],M[2][2]); rz_=math.atan2(M[1][0],M[0][0])
    return u,v,' | rot(%.5f,%.5f,%.5f) | move(%.3f,%.3f,%.3f)'%(*[math.degrees(t) for t in(rx_,ry_,rz_)],*o)
# wing frame: origin A, u horizontal rearwards in the plane, normal outwards
nw=nz(cr(sub(BB,A),sub(C,A)))
if nw[0]<0: nw=[-c for c in nw]
uw=nz(cr(nw,(0,0,1)))                 # horizontal in the plane
if uw[0]>0: uw=[-c for c in uw]
uw_,vw,PW=frame(A,uw,nw)
sg=1 if vw[2]>0 else -1
def onw(p): d=sub(p,A); return (dot(d,uw),dot(d,vw))
def atw(u,v,h=0): return [A[i]+u*uw[i]+v*vw[i]+h*nw[i] for i in range(3)]
D=[-330,0,660]; D[1]=A[1]-(nw[0]*(D[0]-A[0])+nw[2]*(D[2]-A[2]))/nw[1]
a_,b_,c_,d_=onw(A),onw(BB),onw(C),onw(D)
def arc(p,q,r_,rad,n):                # rounded corner at q between p and r
    import cmath
    P=complex(*p);Q=complex(*q);R=complex(*r_); e1=(P-Q)/abs(P-Q);e2=(R-Q)/abs(R-Q); an=math.acos(max(-1,min(1,(e1*e2.conjugate()).real))); t=rad/math.tan(an/2); s=Q+e1*t; e=Q+e2*t
    m=Q+(e1+e2)/abs(e1+e2)*rad/math.sin(an/2); a0=cmath.phase(s-m); da=cmath.phase((e-m)/(s-m)); return [((m+rad*cmath.exp(1j*(a0+da*i/n))).real,(m+rad*cmath.exp(1j*(a0+da*i/n))).imag) for i in range(n+1)]
q=[8,5,3,1][L]
wing=[a_]+arc(a_,c_,d_,80,q)+arc(c_,d_,b_,60,q)+[b_]
def ccw(p): return p if sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p)))>0 else p[::-1]
# front panel frame: x' = across (left), y' = up along the plate
uf=[0,1,0]; vd=nz([A[0]-BB[0],0,A[2]-BB[2]]); nf=nz(cr(uf,vd))
if nf[0]<0: nf=[-c for c in nf]
OF=(A[0],0,A[2]); H=math.hypot(A[0]-BB[0],A[2]-BB[2])
uf,vf,PF=frame(OF,uf,nf)
s2=1 if vf[2]>0 else -1
def atf(y,down,h=0): return [OF[i]+y*uf[i]-s2*down*vf[i]+h*nf[i] for i in range(3)]
hA=lambda z:(A[2]-z)/(A[2]-BB[2])*H                       # how far down the plate a height is
top=hA(1150); AR=132; ar=[(AR*math.cos(math.radians(t)),-(top+AR)+AR*math.sin(math.radians(t))) for t in [180*i/[14,9,5,3][L] for i in range([14,9,5,3][L]+1)]]
front=[(250,0),(-250,0),(-280,-H),(-140,-H)]+ar[::-1]+[(140,-H),(280,-H)]
front=[(x,s2*y) for x,y in front]
port=onw([A[0]-(nw[1]*(322-A[1])+nw[2]*(B+92-A[2]))/nw[0],322,B+92])
if 1:
    def w2(e): return e
    def wingpart(name,mat,ex,hs,both=1):
        for s in(1,-1):
            if s<0 and not both: continue
            e=[x if isinstance(x,str) else x for x in ex(s)]
            part(name+('_l' if s>0 else '_r'),'shield',mat,e,place=PW+(' | scale(1,-1,1)' if s<0 else ''))
    P1=pts(ccw(wing))
    def plate(h0,h1,hole):
        return 'extrude2d(%s | cut2d(rect2d(%g,%g,at=(%.2f,%.2f))),%g,%g)'%(P1,*hole,h0,h1) if hole else 'extrude2d(%s,%g,%g)'%(P1,h0,h1)
    hole=(96,78,port[0],port[1])
    bolts=[onw(p) for p in(atw(*[a_[0]+60*(1 if c_[0]>0 else -1),a_[1]-sg*60]),)]
    ins=lambda fx,fy:( (1-fx)*((1-fy)*a_[0]+fy*b_[0])+fx*((1-fy)*c_[0]+fy*d_[0]), (1-fx)*((1-fy)*a_[1]+fy*b_[1])+fx*((1-fy)*c_[1]+fy*d_[1]) )
    BO=[ins(.10,.10),ins(.88,.13),ins(.90,.52),ins(.10,.50),ins(.86,.88),ins(.12,.88)]
    cone_=lambda h0:'revolve(%s,segs=%d)'%(pts([(0,h0-2),(13,h0-2),(13,h0+3),(5,h0+20),(0,h0+21)]),S(12))
    for nm,h0 in(('shield_outer',0),('shield_inner',-32)):
        def ex(s,h0=h0,nm=nm):
            e=[plate(h0,h0+5,hole if s>0 else None)]
            if nm=='shield_outer': e+=[(1,Small(mv(cone_(5),*p,0))) for p in BO]
            else:
                e+=[(0,Small('cyl(10,9,segs=6,at=(%.2f,%.2f,-36))'%p)) for p in BO]+[(1,'cyl(13,30,segs=%d,at=(%.2f,%.2f,-13.5))'%(S(10),*p)) for p in BO]
                # the stiffener under the top edge: a long wedge standing off the plate
                t0,t1=ins(.02,.13),ins(.80,.17); dx,dy=t1[0]-t0[0],t1[1]-t0[1]; ln=math.hypot(dx,dy); an=math.degrees(math.atan2(dy,dx))
                e+=[(2,mv('extrude2d(%s,-2,2) | rot(90,0,0) | rot(0,0,%.4f)'%(pts([(0,1),(0,-72),(40,-74),(ln,-6),(ln,1)]),an),*t0,-32))]
            return e
        wingpart(nm,'paint',ex,None)
        fh=[plate_ for plate_ in ()]
        e=['extrude2d(%s,%g,%g)'%(pts(ccw(front)),h0,h0+5)]
        FB=[(s*x,s2*-y) for s in(1,-1) for x,y in((205,55),(205,hA(960)),(210,hA(740)))]
        if h0==0: e+=[(1,Small(mv(cone_(5),*p,0))) for p in FB]
        else: e+=[(0,Small('cyl(10,9,segs=6,at=(%.2f,%.2f,-36))'%p)) for p in FB]+[(1,'cyl(13,30,segs=%d,at=(%.2f,%.2f,-13.5))'%(S(10),*p)) for p in FB]
        part(nm+'_front','shield','paint',e,place=PF)
    # the flap over the barrel, with its rivets
    e=[(2,bev('extrude2d(%s,4,9)'%pts(ccw([(-78,s2*8),(78,s2*8),(78,s2*-84),(-78,s2*-84)])),1.5))]+[(0,Small(mv('revolve(%s,segs=6)'%pts([(0,-2),(6,-2),(6,0),(3.4,2.8),(0,3.5)]),x,s2*-y,9))) for x in(-60,-36,36,60) for y in(6,26,52,72)]+[(0,Small(mv('revolve(%s,segs=6)'%pts([(0,-2),(6,-2),(6,0),(3.4,2.8),(0,3.5)]),x,s2*-y,9))) for x in(-12,12) for y in(6,72)]
    arc2=[(156*math.cos(math.radians(t)),-(top+AR)+156*math.sin(math.radians(t))) for t in [180*i/S(18) for i in range(S(18)+1)]]
    arc1=[(130*math.cos(math.radians(t)),-(top+AR)+130*math.sin(math.radians(t))) for t in [180*i/S(18) for i in range(S(18)+1)]]
    e+=[(1,'extrude2d(%s,4,7.5)'%pts(ccw([(x,s2*y) for x,y in arc2+arc1[::-1]])))]
    part('shield_flap','shield','paint',e,place=PF)
    part('shield_tray','shield','paint',[(2,bev(side([(-127,1236),(-262,1210),(-250,1150),(-80,1160)],-152,152),2))],[(1,side([(-151,1262),(-256,1240),(-243,1157),(-92,1167)],-147,147))])
    # the sliding cover of the sight's port, spare tubes, struts
    part('port_cover','shield','paint',[(1,mv('extrude2d(rect2d(132,8),5,13)',port[0],port[1]+46,0)),(1,mv('extrude2d(rect2d(132,8),5,13)',port[0],port[1]-46,0)),(1,mv('extrude2d(rect2d(10,84),5,9)',port[0]-54,port[1],0))],place=PW)
    for s,n in((1,'l'),(-1,'r')):
        o1,o2=ins(.22,.70),ins(.86,.62); p=atw(*o1,-88); q_=atw(*o2,-88); d=nz(sub(q_,p)); e2=[p[i]+300*d[i] for i in range(3)]
        cap=[p[i]+292*d[i] for i in range(3)]; ce=[p[i]+322*d[i] for i in range(3)]
        my=' | scale(1,-1,1)' if s<0 else ''
        part('spare_tube_'+n,'shield','paint',[rod(p,e2,43,24),(1,rod(cap,ce,47,24)),(1,rod([p[i]+60*d[i] for i in range(3)],[p[i]+78*d[i] for i in range(3)],47,24)),(1,rod([p[i]+215*d[i] for i in range(3)],[p[i]+233*d[i] for i in range(3)],47,24)),(2,rod([p[i]+68*d[i] for i in range(3)],[p[i]+68*d[i]+62*nw[i] for i in range(3)],14,8)),(2,rod([p[i]+224*d[i] for i in range(3)],[p[i]+224*d[i]+62*nw[i] for i in range(3)],14,8))],place=my)
        r1=atw(*ins(.46,.44),-34); r0=(-372,200,640); u1=nz(sub(r1,r0)); 
        part('shield_strut_'+n,'shield','paint',[rod(r0,r1,13,12),(1,rod(atw(*ins(.46,.44),-46),atw(*ins(.46,.44),-26),30,8)),(1,rod([r1[i]-34*u1[i] for i in range(3)],[r1[i]+2*u1[i] for i in range(3)],19,10)),(1,cy(22,192,214,-372,640,12))],place=my)
        f0=atf(170,hA(1130),-34); part('shield_stay_'+n,'shield','paint',[(2,rod((TX+40,182,B+60),f0,10,10)),(1,rod([f0[i]-14*nf[i] for i in range(3)],f0,24,8))],place=my)
# ============================== lower carriage
HX,HY,HZ=-400,452,470
if 1:
    it=[bev(bx(-476,-324,-400,400,432,524),6),bev(side([(-330,436),(60,470),(250,480),(250,520),(-330,530)],-200,200),6)]
    for s in(1,-1):
        it+=[cz(66,398,416,HX,s*HY,24),cz(66,524,542,HX,s*HY,24),bev(bx(-452,-330,min(s*380,s*440),max(s*380,s*440),400,540),6),cz(40,542,552,HX,s*HY,20),(0,cz(20,550,560,HX,s*HY,6)),
             cy(53,s*430,s*748,-300,474,28),cy(60,s*740,s*772,-300,474,28),(1,cy(24,s*770,s*782,-300,474,6)),(0,cy(60,s*500,s*516,-300,474,28)),
             bev(bx(-366,-250,min(s*400,s*470),max(s*400,s*470),420,528),5),
             cx(44,-506,-470,s*330,478,20),(1,cx(26,-520,-504,s*330,478,6)),(1,cz(12,520,548,-430,s*330,6))]
    part('lower_carriage','lower','paint',it)
    part('cross_shafts','lower','paint',[cy(15,-404,404,-486,404,14)]+[cy(30,s*340,s*400,-486,408,14) for s in(1,-1)]+[(1,bev(bx(-512,-460,s*372-20,s*372+20,386,440),4)) for s in(1,-1)]+[(1,cx(18,-300,240,s*150,440,10)) for s in(1,-1)])
    for s,n in((1,'l'),(-1,'r')):
        my=' | scale(1,-1,1)' if s<0 else ''
        part('swing_arm_'+n,'lower','paint',[bev(side([(-352,444),(-352,504),(-310,520),(-40,492),(30,480),(50,430),(30,384),(-40,372),(-280,430)],700,742),6),cy(56,690,772,0,430,24),mv(ry([(0,742),(184,742),(188,746),(188,792),(180,796),(0,796)],44),0,0,430),(1,mv(ry([(0,728),(120,728),(126,744),(0,744)],28),0,0,430)),
            (1,bev(bx(-420,-350,664,724,430,470),5)),(1,cz(17,404,486,-392,694,10)),(1,cz(24,470,484,-392,694,6)),(1,tube([(-290,520,520),(-210,600,560),(-120,680,540),(-60,716,500)],9,8))]+[hexb(152*math.cos(math.radians(a)),743,430+152*math.sin(math.radians(a)),'y',-1,8,7) for a in range(15,360,45)],place=my)
        part('trail_lock_'+n,'lower','dark',[(1,cz(30,530,566,-318,476,16)),(1,cz(20,560,582,-318,476,12)),(1,rod((-318,476,560),(-420,520,480),9,8)),(1,bev(bx(-440,-404,510,530,430,482),3))],place=my)
    def ap(e): return ro(e,0,-6,0)+' | move(352,0,560)'
    def rp(x0,x1,y0,y1,z0,z1,r_): # rounded lower corners
        return 'yz(rect2d(%g,%g,at=(%g,%g)) | fillet2d(%g,segs=%d),%g,%g)'%(y1-y0,z1-z0,(y0+y1)/2,(z0+z1)/2,r_,[5,3,2,1][L],x0,x1)
    HI=(-560,-190,190,560)
    it=[rp(-3,3,-722,722,-88,86,10)]
    it+=[(1,bev(bx(-34,-3,s*250-22,s*250+22,-60,40),3)) for s in(1,-1)]
    for y in HI: it+=[(1,cy(8,y-34,y+34,5,-92,10)),(1,bx(2,8,y-34,y+34,-90,-50))]+[rivet(8,y+a,b,'x',1,6,4) for a in(-20,20) for b in(-60,-74)]
    it+=[rivet(3,y,z,'x',1,8,6) for y,z in((-400,-40),(-300,-40),(300,-40),(400,-40),(-80,-30),(80,-30))]+[(0,bev(bx(2,16,-14,14,-64,-20),3)),(0,cy(5,-24,24,14,-56,8))]
    part('apron_upper','lower','paint',it,place=' | rot(0,-6,0) | move(352,0,560)')
    it=[rp(-3,3,-722,722,-372,-91,36)]
    for y in HI: it+=[(1,bx(2,8,y-34,y+34,-134,-94))]+[rivet(8,y+a,b,'x',1,6,4) for a in(-20,20) for b in(-112,-126)]
    it+=[(1,bev(bx(2,8,-486,-456,-346,-190),2)),(1,bev(bx(2,20,470,566,-366,-340),3)),(0,cy(5,480,556,26,-352,8))]+[rivet(3,y,z,'x',1,7,5) for y,z in((-20,-180),(20,-180),(-20,-210),(20,-210),(-300,-180),(300,-180))]
    part('apron_lower','lower','paint',it,place=' | rot(0,-6,0) | move(352,0,560)')
    part('apron_stays','lower','paint',[(2,rod((210,s*150,500),(338,s*250,548),15,10)) for s in(1,-1)])
# ============================== wheel (left; the right one is turned round)
if 1:
    y0,y1=802,948; ym=(y0+y1)/2
    t=[(338,y0+18),(350,y0+4),(392,y0),(418,y0+4),(428,y0+14),(430,y0+20)]
    def gr(y): return [(430,y-6),(419,y-4),(419,y+4),(430,y+6)]
    t+=(gr(ym-26)+gr(ym+26) if L<2 else [])+[(430,y1-20),(428,y1-14),(418,y1-4),(392,y1),(350,y1-4),(338,y1-18)]
    part('tyre','wheel','rubber',[ry(t,64 if L else 60)])
    rim=[(341,y0+14),(352,y0-2),(345,y0-7),(318,y0+10),(306,y0+40),(306,y1-46),(297,y1-36),(297,y1-26),(322,y1-20),(345,y1+6),(352,y1+2),(341,y1-14)]
    if L>1: rim=[(345,y0),(352,y0-6),(303,y0+14),(303,y1-14),(352,y1+6),(345,y1)]
    hub=[(0,772),(96,772),(100,790),(84,830),(76,884),(72,930),(70,992),(66,998),(58,998),(56,1003),(0,1003)]
    it=[ry(rim,48),ry(hub,32)]; WB=[]
    for i in range(8):
        a=45*i+0.0; b_a=math.radians(a); n=[30,45][min(L,1)]
        if i%2:                              # round spokes, towards the outside
            sec=lambda p,q_:pts([(p*math.cos(math.radians(g)),q_*math.sin(math.radians(g))) for g in range(0,360,n)])
            it+=['loft([(0,%s),(150,%s),(225,%s),(262,%s)],t=0) | rot(0,90,0) | move(50,%g,0) | rot(0,%g,0)'%(sec(34,40),sec(27,29),sec(25,26),sec(22,36),ym+24,a) if L<2 else 'bx(56,320,-22,22,-28,28) | move(0,%g,0) | rot(0,%g,0)'%(ym+24,a)]
        else:                                # flat ones with two ribs, further in
            f=lambda y_a,y_b,w0,w1:'extrude2d(%s,%g,%g) | rot(-90,0,0) | move(0,%g,0) | rot(0,%g,0)'%(pts([(52,-w0),(312,-w1),(312,w1),(52,w0)]),y_a,y_b,ym-4,a)
            it+=[f(-8,8,40,27)]
            if L<2:
                for g in(1,-1): it+=['extrude2d(%s,-24,30) | rot(-90,0,0) | move(0,%g,0) | rot(0,%g,0)'%(pts(ccw([(52,g*30),(312,g*20),(312,g*29),(52,g*42)])),ym-4,a)]
        WB.append((0,'cyl(9,15,segs=6,axis="y",at=(%.2f,%g,%.2f))'%(313*math.cos(b_a),y1-20,313*math.sin(b_a))))
    part('wheel_disc','wheel','paint',it,place=' | move(0,0,430)')
    part('wheel_bolts','wheel','paint',WB,place=' | move(0,0,430)')
    out_=out[:]
    for i,l in enumerate(out):
        if l.startswith('tyre = '): out[i]=l.replace(' | mat(',' | move(0,0,430) | mat(',1)
# ============================== trails: along -x from the hinge, then turned
YAW,PIT=45,5.5                                          # (the real ones 32: the game's gunner needs the room)
for s,n in((1,'l'),(-1,'r')):
    PL=(' | scale(1,-1,1)' if s<0 else '')+' | rot(0,%g,%g) | move(%g,%g,%g)'%(-PIT,-s*YAW,HX,s*HY,HZ)
    tubep=[(-150,0),(-150,60),(-420,59),(-900,56),(-2440,47),(-2500,46),(-2500,0)]
    it=[cz(58,-52,52,0,0,24),bev(side([(20,-52),(20,52),(-60,62),(-330,60),(-330,-60),(-60,-68)],-46,46),8),rx([(b,a) for a,b in tubep[::-1]],32),
        bev(side([(-46,50),(-46,84),(-300,82),(-352,56)],-24,24),5),(1,rx([(0,-346),(67,-346),(67,-322),(0,-322)],24)),
        (1,rx([(0,-1990),(58,-1990),(58,-1950),(0,-1950)],24)),(1,bev(bx(-1986,-1954,40,96,-16,16),4)),
        (1,tube([(-1180,20,50),(-1184,22,96),(-1200,24,110),(-1356,24,108),(-1372,22,94),(-1376,20,48)],9,10)),
        (1,bev(bx(-742,-706,40,104,-22,22),4)),(1,tube([(-724,96,0),(-724,122,-10),(-724,124,-50),(-724,104,-62)],8,8))]
    part('trail_tube_'+n,'trail_'+n,'paint',it,place=PL)
    sp=[(-2690,150),(-2672,158),(-2560,-10),(-2516,-60),(-2502,-116),(-2516,-176),(-2574,-226),(-2584,-216),(-2530,-170),(-2516,-116),(-2530,-64),(-2572,-20)]
    it=[bev(side(sp,-168,168),2,'sharp',-1),bev(side([(-2440,-30),(-2440,-44),(-2470,-120),(-2512,-166),(-2512,-60),(-2560,0),(-2560,46),(-2440,46)],-9,9),2),(1,bev(side([(-2430,40),(-2430,52),(-2640,96),(-2668,140),(-2640,78),(-2540,0)],96,104),2)),(1,bev(side([(-2430,40),(-2430,52),(-2640,96),(-2668,140),(-2640,78),(-2540,0)],-104,-96),2)),
        bev(side([(-2420,-40),(-2420,46),(-2570,52),(-2570,-6),(-2530,-44)],-58,58),4)]
    part('spade_'+n,'trail_'+n,'paint',it,[side([(-2720,95),(-2600,95),(-2600,190),(-2720,190)],-92,92)],place=PL)
    if s>0:
        part('handspike_l','trail_l','paint',[(2,tube([(-2512,0,46),(-2505,0,96),(-2480,0,128),(-2400,0,142),(-2320,0,128),(-2260,0,104),(-2200,0,112),(-2050,0,196)],15,12)),(1,cz(16,40,100,-2262,0,10)),(1,bev(bx(-2532,-2492,-24,24,40,72),4))],place=PL)
        part('trail_lever_l','trail_l','paint',[(1,bev(bx(-1760,-1520,-74,-44,-16,16),3)),(1,cz(16,-20,70,-1640,-74,12)),(1,cz(9,0,128,-1540,-64,8)),(1,bev(bx(-1780,-1740,-92,-42,-24,24),4))],place=PL)
    else:
        part('tow_bar','trail_r','paint',['extrude2d(%s | cut2d(circle2d(29,at=(-3000,0),segs=%d)),-14,14) | move(2540,0,0) | rot(0,-2,0) | move(-2540,118,40)'%(pts(ccw([(-2540,-24),(-2540,24),(-2950,30)]+[(-3000+58*math.cos(math.radians(t)),58*math.sin(math.radians(t))) for t in [60+240*i/S(18) for i in range(S(18)+1)]]+[(-2950,-30)])),S(20)),bev(bx(-2560,-2440,60,146,16,62),6),(1,cy(20,50,160,-2540,40,14))],place=PL)
        part('tow_levers','trail_r','paint',[(1,rod((-2500,40,60),(-2000,34,78),17,12)),(1,cy(30,-110,-50,-2250,30,16)),(1,'sphere(34,segs=%d,at=(-2250,-124,34))'%S(14)),(1,cy(38,50,86,-2290,20,16)),(1,rod((-2550,96,60),(-2680,126,120),11,8)),(1,rod((-2550,120,60),(-2670,160,92),11,8)),(1,rx([(0,-2020),(56,-2020),(56,-1996),(0,-1996)],24))],place=PL)
def far():
    """Level 3: what is left of the gun at 100 m, in plain shapes: simplifying tears it to pieces."""
    def c(ax,r,a,b,p,q,n): return 'cyl(%g,%g,segs=%d,axis="%s",at=(%g,%g,%g))'%(r,b-a,n,ax,*{'x':((a+b)/2,p,q),'y':(p,(a+b)/2,q),'z':(p,q,(a+b)/2)}[ax])
    part('barrel','barrel','paint',[c('x',70,-560,2330,0,B,6),bev(bx(-980,-512,-125,125,790,1069),40)]); part('brake','barrel','paint',[c('x',104,2330,2712,0,B,8)])
    part('cradle','cradle','paint',[bx(-1525,560,-113,113,650,788)])
    part('upper','upper','paint',[side([(-505,556),(-95,556),(-268,985),(-352,985)],a,b) for a,b in((158,200),(-200,-158))]+[bx(-548,-60,-190,190,520,562)]); part('gears','upper','dark',[bx(-505,-395,195,420,640,800),bx(-640,-200,296,348,900,1060)])
    for s_ in(1,-1): part('wing_'+'lr'[s_<0],'shield','paint',['extrude2d(%s,-30,5)'%pts(ccw(wing))],place=PW+(' | scale(1,-1,1)' if s_<0 else ''))
    part('front','shield','paint',['extrude2d(%s,-30,5)'%pts(ccw(front))],place=PF)
    part('lower','lower','paint',[bx(-476,-324,-500,500,432,524),bx(-330,250,-190,190,440,524),c('y',53,430,760,-300,474,5),c('y',53,-760,-430,-300,474,5)]+[bx(-330,60,s_*721-22,s_*721+22,400,500) for s_ in(1,-1)])
    part('apron','lower','paint',[bx(345,357,-722,722,190,645)])
    part('tyre','wheel','rubber',[c('y',430,802,948,0,430,12)]); part('disc','wheel','paint',[c('y',330,785,955,0,430,10),c('y',72,955,1003,0,430,6)])
    for s_,n in((1,'l'),(-1,'r')):
        PL=(' | scale(1,-1,1)' if s_<0 else '')+' | rot(0,%g,%g) | move(%g,%g,%g)'%(-PIT,-s_*YAW,-400,s_*452,470)
        part('trail_'+n+'_tube','trail_'+n,'paint',[c('x',54,-2540,40,0,0,5)],place=PL); part('spade_'+n,'trail_'+n,'paint',[side([(-2690,150),(-2540,-20),(-2502,-116),(-2580,-226),(-2470,-116),(-2500,20)],-168,168)],place=PL)
        if s_<0: part('tow_bar','trail_r','paint',[bx(-3040,-2540,100,136,20,55)],place=PL)
if L==3: out[HEAD:]=[]; far()
os.makedirs(sys.argv[2],exist_ok=True)
with open(OUT+'.sculta','w',newline='\n') as f: f.write('\n'.join(out)+'\n')
sys.exit(subprocess.call([os.environ.get('SCULTA_EXE') or 'sculta','eval','--scene','--strict','--no-fs','--out',OUT+'.glb',OUT+'.sculta']))
