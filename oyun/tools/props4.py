# Tır tamircisi: iki girişli atölye, ofis, tabela direği -> props4.glb   (kullanım: python props4.py cikti.glb)
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
P=[]; rnd=random.Random(31); u=rnd.uniform
def part(*a,**k): p=Part(*a,**k); P.append(p); return p
def yazi(p,t,x,y,z,h,mat,der=.03,ax=0):          # kabartma yazı (öne, +z'ye bakar)
    c=bpy.data.curves.new('y','FONT'); c.body=t; c.size=1; c.extrude=.5; c.align_x='CENTER'; c.align_y='CENTER'; c.resolution_u=3
    o=bpy.data.objects.new('y',c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    k=h/.7; vs=[]
    for v in me.vertices:
        a,b,d=v.co.x*k,v.co.y*k,v.co.z*der; vs.append((x+a,y+b,z+d) if not ax else (x+d*ax,y+b,z-a*ax))
    fs=[list(q.vertices) for q in me.polygons]; w=max(v.co.x for v in me.vertices)-min(v.co.x for v in me.vertices); p.add(vs,fs,mat); bpy.data.objects.remove(o); return w*k
def teker(p,x,y,z,ax='y',r=.52,w=.3):
    p.lathe([(-w/2,r*.58),(-w/2*1.02,r*.72),(-w/2*.86,r*.96),(-w/2*.6,r),(w/2*.6,r),(w/2*.86,r*.96),(w/2*1.02,r*.72),(w/2,r*.58),(-w/2,r*.58)],'rubber',20,ax,(x,y,z),auto=False)
def anahtar(p,x,y,z,s,mat,a=.785,d=.05):          # iki ağızlı anahtar simgesi
    pts=[]; L=.62
    for uc in(1,-1):
        for q in range(9): b=(-.62+q/8*1.24)*math.pi*.92; pts.append((math.sin(b)*.27*uc*1.0,uc*(L-math.cos(b)*.27)) if 0 else None)
    def al(q): return (q[0]*math.cos(a)-q[1]*math.sin(a),q[0]*math.sin(a)+q[1]*math.cos(a))
    n=20
    def halka(cx,cy,r0,r1,b0,b1):
        vs=[];fs=[]
        for i in range(n+1):
            b=b0+(b1-b0)*i/n
            for r in(r0,r1):
                for dz in(0,d): X,Y=al((cx+math.cos(b)*r,cy+math.sin(b)*r)); vs.append((x+X*s,y+Y*s,z+dz))
        for i in range(n):
            q=i*4; fs+=[[q+1,q+3,q+7,q+5],[q+2,q+6,q+7,q+3],[q,q+1,q+5,q+4]]
        fs+=[[0,2,3,1],[n*4,n*4+1,n*4+3,n*4+2]]; p.add(vs,fs,mat)
    halka(0,.62,.13,.3,math.pi*.5+.62,math.pi*2.5-.62); halka(0,-.62,.13,.3,-math.pi*.5+.62,math.pi*1.5-.62)
    vs=[]
    for X,Y in((-.1,-.4),(.1,-.4),(.1,.4),(-.1,.4)):
        X,Y=al((X,Y)); vs+=[(x+X*s,y+Y*s,z),(x+X*s,y+Y*s,z+d)]
    p.add(vs,[[1,3,5,7],[0,1,3,2][::-1],[2,3,5,4][::-1],[4,5,7,6][::-1],[6,7,1,0][::-1]],mat)
p=part('tamirci')
# zemin ve ön saha betonu
p.box((0,.05,0),(17.6,.14,10.6),'concD',.02,sub=3); p.box((-2.2,.015,8.2),(12.6,.07,6),'conc',.01,sub=3)
W=.28
def duvar(cx,cz,w,d,h=6.0,alt=1.15):              # alt beton, üst oluklu sac
    p.box((cx,alt/2+.1,cz),(w+.04,alt,d+.04),'concD',.02,sub=3); p.box((cx,(h+alt)/2+.1,cz),(w,h-alt,d),'corr',.0,sub=3)
duvar(0,-4.9,17,W); duvar(-8.4,0,W,9.7); duvar(8.4,0,W,9.7); duvar(3.45,-.1,.18,9.4,5.2)
for x in(-8.3,-2.5,3.45,8.3): p.box((x,3.1,4.8),(.42,6.0,.42),'concD',.03,sub=2)
p.box((5.9,3.1,4.78),(4.5,6.0,.2),'plasterW',.01,sub=2)
# alın: koyu bant + yazı
p.box((0,5.75,4.95),(17.3,1.35,.34),'black',.04,sub=3); p.box((0,5.02,5.0),(17.36,.12,.46),'orange',.02); p.box((0,6.46,4.95),(17.36,.08,.44),'steel',.01)
yazi(p,'TIR TAMİR',-3.4,5.78,5.13,.78,'white'); yazi(p,'YAĞ  ·  SU  ·  LASTİK  ·  FREN',5.0,5.78,5.13,.3,'white'); anahtar(p,-7.4,5.78,5.12,.52,'orange')
# çatı
p.box((0,6.25,-.2),(17.2,.16,10.0),'corr',.02,sub=3)
for i in range(3): p.rod((-6+i*5.5,6.35,-1.6),(-6+i*5.5,6.95,-1.6),.28,'steel',14); p.lathe([(6.95,.42),(7.12,.4),(7.25,.001)],'steel',14,'y',(-6+i*5.5,0,-1.6))
p.box((5.8,6.72,-2.2),(1.6,.78,1.0),'steel',.05); p.lathe([(.0,.36),(.06,.36),(.06,.001)],'dark',18,'z',(5.8,6.72,-1.7))
# sarmal kapı kutuları ve raylar, sarı-siyah köşeler
for cx in(-5.4,.48):
    p.box((cx,5.0,4.62),(5.3,.44,.5),'steel',.05)
    for s in(-1,1):
        p.box((cx+s*2.66,2.45,4.86),(.12,4.7,.16),'steel',.01)
        for i in range(6): p.box((cx+s*2.86,.35+i*.22,5.03),(.3,.11,.03),'yellow' if i%2==0 else 'black',0)
# aydınlatma, kiriş
for cx in(-5.4,.48):
    for z in(-2.8,.6,3.4): p.box((cx,5.75,z),(2.2,.09,.22),'head',.01); p.box((cx,5.82,z),(2.3,.06,.3),'steel',.01)
for z in(-3,0,3): p.box((-2.4,5.98,z),(11.8,.26,.16),'frame',.02)
# kanal (çukur) + kenar çizgileri + kriko kolonları
for cx in(-5.4,.48):
    p.box((cx,.1,-.3),(1.0,.05,7.4),'dark',0); [p.box((cx+s*.6,.128,-.3),(.12,.02,7.6),'yellow',0) for s in(-1,1)]
for s in(-1,1):
    for z in(-2.4,1.6): p.box((-5.4+s*1.95,1.55,z),(.42,2.9,.4),'orange',.04); p.box((-5.4+s*1.95,.2,z),(.8,.14,.8),'frame',.02); p.box((-5.4+s*1.6,.9,z),(.5,.1,.5),'frame',.02); p.box((-5.4+s*1.95,2.3,z+.22),(.24,.4,.05),'black',.01)
# arka duvar: takım panosu, tezgâh, dolap, raf
p.box((-6.3,.95,-4.25),(3.2,.08,.8),'wood2',.01,sub=1); [p.box((x,.5,-4.25),(.1,.86,.7),'frame',.01) for x in(-7.8,-6.3,-4.8)]; p.box((-6.3,2.1,-4.72),(3.1,1.3,.05),'steel',.01)
for i in range(13): x=-7.7+i*.23; h=u(.28,.75); p.box((x,2.55-h/2,-4.67),(.05,h,.03),'chrome' if i%3 else 'red',.008)
p.box((-7.2,1.13,-4.2),(.34,.26,.3),'corrB',.02); p.box((-5.5,1.08,-4.25),(.5,.18,.36),'red',.03); p.rod((-6.4,1.0,-4.1),(-6.4,1.28,-4.1),.07,'steel',10)
for k in range(2):
    x=-3.75+k*.0; 
p.box((-3.6,.72,-4.2),(1.1,1.2,.62),'red',.03); [p.box((-3.6,.32+i*.2,-3.88),(1.0,.02,.02),'dark',0) for i in range(6)]; [p.box((-3.6,.42+i*.2,-3.87),(.5,.02,.03),'chrome',0) for i in range(5)]; [p.rod((-3.6+s*.45,.06,-4.2),(-3.6+s*.45,.12,-4.2),.06,'rubber',8) for s in(-1,1)]
for y in(.35,1.15,1.95,2.75): p.box((1.2,y,-4.4),(3.4,.05,.62),'frame',.005)
for x in(-.5,1.2,2.9): p.box((x,1.5,-4.4),(.06,2.9,.6),'frame',.005)
kut=['corrB','red','yellow','card','white','corrG','card2','black']
for y in(.35,1.15,1.95):
    x=-.3
    while x<2.7:
        w=u(.2,.46); h=u(.2,.52); m=rnd.choice(kut)
        if rnd.random()<.3: p.rod((x+w/2,y+.03,-4.4),(x+w/2,y+.03+h,-4.4),w*.42,m,12)
        else: p.box((x+w/2,y+.03+h/2,-4.4+u(-.06,.06)),(w,h,.4),m,.01)
        x+=w+u(.04,.12)
# lastik istifi ve askıda lastikler
for i,(x,z,n) in enumerate(((2.75,-2.7,4),(2.7,-1.5,3),(2.75,2.9,2))): [teker(p,x+u(-.04,.04),.28+k*.31,z+u(-.04,.04)) for k in range(n)]
for i in range(4): teker(p,-8.0,3.7,-3.4+i*1.15,'x')
p.box((-8.15,3.1,-1.7),(.1,.08,4.8),'frame',.01)
# motor askısı: V blok, volan, zincir
p.rod((.48,5.8,-2.6),(.48,3.0,-2.6),.018,'chrome',5); p.box((.48,2.45,-2.6),(.62,.7,1.15),'frame',.06); p.box((.48,2.86,-2.6),(.5,.2,1.05),'steel',.03); [p.box((.48+s*.38,2.5,-2.9+i*.3),(.16,.12,.1),'rust',.02) for s in(-1,1) for i in range(3)]; p.lathe([(-.04,.34),(.04,.34),(.04,.001)],'steel',18,'z',(.48,2.35,-1.98)); p.box((.48,2.05,-2.6),(.46,.24,.95),'black',.04)
# kompresör, varil, hortum makarası
p.lathe([(-.75,.05),(-.68,.3),(.68,.3),(.75,.05),(.75,.001)],'orange',18,'z',(-7.7,.75,1.2)); p.box((-7.7,1.2,1.0),(.4,.34,.5),'black',.04); [p.box((-7.7,.27,1.2+q),(.5,.4,.06),'frame',.01) for q in(-.5,.5)]
p.lathe([(-.09,.36),(-.07,.36),(-.07,.2),(.07,.2),(.07,.36),(.09,.36)],'red',20,'x',(-8.12,2.6,3.2)); p.lathe([(-.06,.31),(.06,.31)],'rubber',20,'x',(-8.12,2.6,3.2))
# ofis cephesi: kapı, vitrin, saçak
p.box((4.65,1.2,4.9),(1.0,2.15,.08),'frame',.02); p.box((4.65,1.35,4.94),(.78,1.6,.04),'winglass',0); p.rod((5.0,1.1,4.98),(5.0,1.5,4.98),.018,'chrome',6)
p.box((6.75,1.95,4.9),(2.5,1.7,.08),'frame',.02); p.box((6.75,1.95,4.94),(2.32,1.52,.04),'winglass',0); p.box((6.75,1.95,4.96),(.06,1.52,.04),'frame',0); p.box((6.75,1.04,4.98),(2.7,.08,.26),'conc',.01)
p.slab([(4.0,3.25,6.0),(8.3,3.25,6.0),(8.3,3.5,4.9),(4.0,3.5,4.9)],.05,'corr'); [p.rod((x,3.24,5.95),(x,3.7,4.95),.02,'steel',5) for x in(4.1,8.2)]; yazi(p,'YEDEK PARÇA',6.15,4.1,4.89,.34,'black')
# saha: yağ varilleri, su tankı, hava-su ünitesi, bariyer
for x,z,m in((8.0,6.1,'corrB'),(7.35,6.25,'red'),(7.75,6.85,'corrB')): p.lathe([(.05,.001),(.05,.29),(.33,.29),(.35,.31),(.37,.29),(.63,.29),(.65,.31),(.67,.29),(.93,.29),(.95,.31),(.95,.27),(.92,.001)],m,18,'y',(x,0,z))
p.box((-9.6,.75,2.6),(1.1,1.05,1.1),'film',.06); [p.box((-9.6+a*.57,.75,2.6+b*.57),(.04,1.2,.04),'steel',0) for a in(-1,1) for b in(-1,1)]; [p.box((-9.6,.3+i*.3,2.6+b*.57),(1.16,.03,.03),'steel',0) for i in range(4) for b in(-1,1)]; [p.box((-9.6+b*.57,.3+i*.3,2.6),(.03,.03,1.16),'steel',0) for i in range(4) for b in(-1,1)]; p.box((-9.6,.12,2.6),(1.2,.16,1.2),'wood',.01)
for i in range(3): teker(p,-9.4+u(-.05,.05),.17+i*.31,.6)
teker(p,-9.2,.52,-.7,'x')
[p.box((x,.55,z),(.2,1.1,.2),'yellow',.04) for x,z in((-8.6,5.7),(-2.5,5.5),(3.45,5.5))]; [p.box((x,.62,z),(.21,.18,.21),'black',.01) for x,z in((-8.6,5.7),(-2.5,5.5),(3.45,5.5))]
for x0 in(-8.05,-2.95,3.0): p.box((x0,.035,8.2),(.12,.045,5.6),'yellow',0)
# --- direkli tabela
p=part('tamir_tabela'); p.box((0,.2,0),(1.5,.4,1.0),'concD',.04); [p.rod((s*.42,.3,0),(s*.42,6.6,0),.085,'steel',10) for s in(-1,1)]
p.box((0,5.75,0),(2.5,2.3,.26),'black',.06); p.box((0,4.35,0),(2.5,.36,.24),'orange',.03)
for q in(1,-1):
    n=len(p.v); anahtar(p,0,6.12,.131,.72,'orange'); yazi(p,'TAMİRCİ',0,5.0,.14,.34,'white')
    if q<0:
        for i in range(n,len(p.v)): p.v[i]=Vector((-p.v[i].x,p.v[i].y,-p.v[i].z))
for q in P: build([q],smooth=35)
export(sys.argv[-1])
