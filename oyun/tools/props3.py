# Dış halkadaki yerlerin yapıları ve motorlu testere -> props3.glb   (kullanım: python props3.py cikti.glb)
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
P=[]; rnd=random.Random(23); u=rnd.uniform
def part(*a,**k): p=Part(*a,**k); P.append(p); return p
def win(p,x,y,z,w=1.0,h=1.2,fr='white'): p.box((x,y,z),(w+.16,h+.16,.08),fr,.01); p.box((x,y,z),(w,h,.1),'winglass',0); p.box((x,y,z),(.05,h,.12),fr,0); p.box((x,y-h/2-.1,z),(w+.3,.06,.24),'conc',.01)
def merdiven(p,x,z,y0,y1,s=.25):
    for q in(-s,s): p.rod((x+q,y0,z),(x+q,y1,z),.025,'yellow',5)
    for i in range(int((y1-y0)/.32)): p.rod((x-s,y0+.2+i*.32,z),(x+s,y0+.2+i*.32,z),.014,'yellow',4,cap=False)
def halka(p,r,y,m='yellow',n=28,t=.022,c=(0,0)):
    for i in range(n): a,b=i/n*math.tau,(i+1)/n*math.tau; p.rod((c[0]+math.cos(a)*r,y,c[1]+math.sin(a)*r),(c[0]+math.cos(b)*r,y,c[1]+math.sin(b)*r),t,m,5,cap=False)
# --- rüzgâr türbini: direk + nasel, dönen kanat takımı ayrı (merkezi göbekte)
p=part('turbin'); p.lathe([(-.6,3.1),(.25,3.1),(.35,2.3)],'conc',32,'y'); p.lathe([(.3,1.75),(1.2,1.62),(15,1.42),(15.05,1.47),(15.25,1.47),(15.3,1.4),(30,1.15),(30.05,1.2),(30.25,1.2),(30.3,1.13),(43.6,.88),(43.8,.001)],'white',36,'y')
p.box((0,1.55,1.66),(.9,2.1,.12),'steel',.04,sub=0); p.box((0,.55,2.2),(1.1,.1,1.2),'steel',.02); [p.box((0,.42-i*.18,2.85+i*.26),(1.1,.05,.28),'steel',.01) for i in range(3)]
p.box((0,44.75,-.9),(2.3,2.3,6.0),'white',.45); p.box((0,46.0,-2.4),(1.5,.25,1.8),'white',.08); p.rod((0,46.1,-3.0),(0,47.1,-3.0),.03,'steel',5); p.box((.4,46.25,-1.4),(.18,.22,.18),'beacon',.05)
q=part('turbin_kanat'); q.lathe([(-.9,1.02),(.3,1.02),(.9,.8),(1.35,.42),(1.55,.001)],'white',26,'z')
def kanat(p,an):
    N=16; S=[]; n=12
    for i in range(N+1):
        t=i/N; r=1.0+t*18.5; ch=(.95+1.35*math.sin(min(1,t*4.6)*math.pi/2)*(1-max(0,t-.2)*1.12)) if t<.97 else .32; th=(.95*(1-min(1,t*4.6)))+ch*(.24-.12*t)*min(1,t*4.6+.02); tw=math.radians(22*(1-t)**2+2); ring=[]
        for j in range(n):
            a=j/n*math.tau; x=(math.cos(a)*.5+.18*min(1,t*5))*ch; z=math.sin(a)*.5*th*(1+.35*math.cos(a)); xx=x*math.cos(tw)-z*math.sin(tw); zz=x*math.sin(tw)+z*math.cos(tw); c,s=math.cos(an),math.sin(an); ring.append(Vector((xx*c-r*s,xx*s+r*c,zz+t*t*.5)))
        S.append(ring)
    v=[a for r in S for a in r]; f=[[i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j] for i in range(N) for j in range(n)]+[[N*n+j for j in range(n)]]; p.add(v,f,'white')
[kanat(q,k*math.tau/3) for k in range(3)]
# --- petrol pompası (at başı)
p=part('pompa_at'); p.box((0,.16,-.4),(2.2,.32,8.4),'concD',.04,sub=2); p.box((.62,.42,-.4),(.18,.24,7.6),'frame',.02); p.box((-.62,.42,-.4),(.18,.24,7.6),'frame',.02)
for s in(-1,1): p.rod((s*.72,.5,1.2),(s*.14,4.35,.2),.1,'yellow',8); p.rod((s*.72,.5,-1.1),(s*.14,4.35,.0),.1,'yellow',8); p.rod((s*.52,1.9,.85),(s*.52,1.9,-.75),.05,'yellow',6)
p.rod((-.72,1.0,1.0),(.72,1.0,1.0),.05,'yellow',6); p.box((0,1.25,-2.6),(.8,1.4,1.1),'corrG',.06); p.box((0,.95,-4.0),(1.0,.85,1.0),'black',.08); p.lathe([(-.12,.5),(-.1,.55),(.1,.55),(.12,.5)],'black',20,'x',(.62,1.0,-4.0)); p.rod((-.7,4.4,.1),(.7,4.4,.1),.11,'steel',10); merdiven(p,.0,.92,.5,4.2,.18)
p.rod((0,0,4.35),(0,1.5,4.35),.16,'rust',12); p.lathe([(1.5,.3),(1.62,.3),(1.62,.16),(2.0,.16),(2.0,.22),(2.1,.22),(2.1,.05)],'rust',14,'y',(0,0,4.35)); p.rod((-.7,1.2,4.35),(.7,1.2,4.35),.09,'rust',8); p.rod((.7,1.2,4.35),(.7,.1,4.35),.09,'rust',8)
p=part('pompa_kol'); p.box((0,.1,.15),(.34,.5,8.2),'yellow',.03,sub=2); p.box((0,.38,.15),(.44,.05,8.2),'yellow',.01); p.box((0,-.17,.15),(.44,.05,8.2),'yellow',.01)
p.prism([(4.0,-.9),(4.15,-1.5),(4.42,-1.1),(4.62,-.3),(4.62,.5),(4.4,1.1),(4.05,1.45),(3.9,.9)],-.2,.2,'yellow',.02); [p.rod((s*.12,-.4,4.62),(s*.05,-2.6,4.3),.02,'steel',5) for s in(-1,1)]; p.box((0,-2.65,4.3),(.4,.12,.16),'steel',.02); p.rod((0,-2.65,4.3),(0,-3.0,4.3),.03,'chrome',6); p.box((0,.02,-3.7),(1.3,.18,.3),'steel',.03)
p=part('pompa_krank'); 
for s in(-1,1): p.box((s*.62,.0,.0),(.14,.36,1.9),'frame',.04); p.prism([(-1.25,-.62),(-1.35,-.1),(-1.2,.5),(-.55,.62),(-.45,-.62)],s*.7,s*.96,'yellow',.05); p.rod((s*.62,0,.75),(s*.9,0,.75),.08,'chrome',10)
p.rod((-.7,0,0),(.7,0,0),.12,'steel',12)
# --- akaryakıt tankı
p=part('tank'); p.lathe([(-.3,6.6),(.1,6.6),(.1,6.02)],'concD',40,'y'); p.lathe([(.1,6),(2.4,6),(2.42,6.05),(2.5,6.05),(2.52,6),(4.8,6),(4.82,6.05),(4.9,6.05),(4.92,6),(7.2,6),(7.25,6.12),(7.4,6.12),(7.45,5.95),(8.35,.6),(8.4,.001)],'plasterW',48,'y')
for i in range(26): a=i/26*2.6+.3; b=(i+1)/26*2.6+.3; y0=.2+i*.27; p.box((math.cos((a+b)/2)*6.4,y0,math.sin((a+b)/2)*6.4),(.8,.05,.6),'steel',.01,rot=(0,-(a+b)/2,0)); p.rod((math.cos(a)*6.75,y0+1,math.sin(a)*6.75),(math.cos(b)*6.75,y0+1.27,math.sin(b)*6.75),.022,'yellow',5,cap=False); (i%2==0 and p.rod((math.cos(a)*6.75,y0,math.sin(a)*6.75),(math.cos(a)*6.75,y0+1.05,math.sin(a)*6.75),.02,'yellow',5))
halka(p,5.8,8.35); halka(p,5.8,7.95); [p.rod((math.cos(i/16*math.tau)*5.8,7.4,math.sin(i/16*math.tau)*5.8),(math.cos(i/16*math.tau)*5.8,8.35,math.sin(i/16*math.tau)*5.8),.02,'yellow',5) for i in range(16)]
p.rod((0,.7,6),(0,.7,7.6),.16,'red',12); p.lathe([(7.0,.28),(7.1,.28)],'steel',14,'z',(0,.7,0)); p.lathe([(7.5,.28),(7.62,.28),(7.62,.001)],'steel',14,'z',(0,.7,0)); p.box((0,4.4,6.03),(3.4,1.1,.04),'signB',.0); p.box((0,4.4,6.06),(2.8,.18,.02),'white',0)
# --- liman vinci (portal)
p=part('liman_vinc')
for sx in(-1,1):
    for sz in(-1,1): p.box((sx*4.2,.45,sz*3.6),(1.1,.7,2.2),'frame',.06); [p.lathe([(-.18,.32),(.18,.32)],'steel',14,'x',(sx*4.2,.32,sz*3.6+k)) for k in(-.6,.6)]; p.rod((sx*4.2,.8,sz*3.6),(sx*2.0,10.5,sz*1.8),.34,'orange',10,.28)
    p.rod((sx*3.5,3.8,-2.95),(sx*3.5,3.8,2.95),.18,'orange',8); p.rod((sx*3.9,2.0,-3.3),(sx*2.5,8.4,2.2),.1,'orange',6)
for sz in(-1,1): p.rod((-3.1,5.6,sz*2.7),(3.1,5.6,sz*2.7),.18,'orange',8)
p.box((0,10.8,0),(5.2,.7,4.8),'orange',.08); p.lathe([(11.1,1.7),(11.8,1.7)],'frame',28,'y'); p.box((0,13.2,-1.2),(3.4,2.8,5.4),'white',.12,sub=2); p.box((1.2,13.4,2.2),(1.5,1.9,1.6),'white',.08); p.box((1.2,13.6,3.02),(1.25,1.2,.05),'winglass',0); p.box((1.97,13.6,2.2),(.05,1.1,1.2),'winglass',0); p.box((0,12.6,-4.4),(3.2,1.8,1.2),'concD',.08)
A,B=Vector((0,12.4,1.8)),Vector((0,30,21)); d=(B-A)
for sx in(-1,1):
    for sy in(-1,1): q=Vector((sx*.75,sy*.55,0)); p.rod(A+q,B+q*.4,.085,'orange',6)
for i in range(18):
    t,t2=i/18,(i+1)/18; w=lambda t:1-.6*t
    for sx in(-1,1): p.rod(A+d*t+Vector((sx*.75*w(t),.55*w(t),0)),A+d*t2+Vector((sx*.75*w(t2),-.55*w(t2),0)),.035,'orange',5,cap=False)
    p.rod(A+d*t+Vector((-.75*w(t),.55*w(t),0)),A+d*t2+Vector((.75*w(t2),.55*w(t2),0)),.035,'orange',5,cap=False)
p.rod((-.6,14.6,-3),(0,21,-2.2),.14,'orange',7); p.rod((.6,14.6,-3),(0,21,-2.2),.14,'orange',7); [p.rod((s*.2,21,-2.2),(s*.3,30,21),.03,'dark',4) for s in(-1,1)]; p.rod((.12,30,21.1),(.12,9,21.1),.022,'dark',4); p.rod((-.12,30,21.1),(-.12,9,21.1),.022,'dark',4); p.box((0,8.7,21.1),(.6,.8,.35),'yellow',.05); p.rod((0,8.3,21.1),(0,7.7,21.1),.06,'steel',8); merdiven(p,-2.4,2.3,6,10.6)
# --- nehir mavnası
p=part('mavna'); prof=[(-13,1.6),(-11.6,-.7),(11.2,-.7),(13.4,1.7)]; p.prism(prof,-3.4,3.4,'rust',.08,seg=2); p.box((0,1.68,0),(7,.16,26),'steel',.02,sub=3); p.box((0,2.05,.8),(5.8,.7,17.5),'concD',.05,sub=3)
for i,(x,z,m) in enumerate(((-1.35,6.2,'corrB'),(1.35,6.2,'corrR'),(-1.35,-.2,'corrG'),(1.35,-.2,'corr'),(-1.35,-6,'corrR'))): p.box((x,3.65,z),(2.45,2.55,6.0),m,.03,sub=2)
p.box((1.35,6.2,3.2),(2.45,2.55,6.0),'corrB',.03,sub=2) if 0 else None
p.box((0,3.4,-10.6),(4.6,3.2,3.0),'white',.06,sub=2); p.box((0,5.1,-10.6),(5.2,.2,3.6),'signB',.03); [win(p,x,3.9,-9.06,.9,.9,'steel') for x in(-1.5,0,1.5)]; p.rod((0,5.2,-10.9),(0,7.6,-10.9),.05,'white',6)
for s in(-1,1):
    for i in range(9): p.rod((s*3.3,1.75,-11+i*2.75),(s*3.3,2.7,-11+i*2.75),.025,'white',5)
    p.rod((s*3.3,2.7,-11),(s*3.3,2.7,11),.025,'white',5); [p.lathe([(-.12,.25),(-.12,.45),(.12,.45),(.12,.25)],'rubber',14,'x',(s*3.5,.9,z)) for z in(-9,-5,-1,3,7)]; p.lathe([(1.7,.16),(2.0,.16),(2.05,.24),(2.15,.24),(2.15,.001)],'frame',12,'y',(s*2.9,0,11))
# --- tuğla fırını: kemerli uzun yapı
p=part('firin'); p.box((0,2.3,0),(24,4.6,9),'brick',0,sub=4); p.box((0,4.75,0),(25,.3,10),'concD',.05); p.prism([(-5.4,4.9),(0,7.6),(5.4,4.9)],-12.6,12.6,'corrR',.05,seg=3)
for i in range(6):
    x=-9.8+i*3.92
    for s in(-1,1):
        pts=[(x-1.05,0)]+[(x+math.cos(math.pi-k/8*math.pi)*1.05,1.75+math.sin(k/8*math.pi)*1.05) for k in range(9)]+[(x+1.05,0)]; z=s*4.52; v=[(a,b,z) for a,b in pts]; f=[list(range(len(v)))]; p.add(v,[f[0] if s<0 else f[0][::-1]],'dark')
        for a,b in zip(pts,pts[1:]): p.rod((a[0],a[1],z),(b[0],b[1],z),.13,'concD',6)
    p.box((x+1.96,2.3,4.6),(.5,4.4,.35),'brick',.03); p.box((x+1.96,2.3,-4.6),(.5,4.4,.35),'brick',.03)
for x in(-7,0,7): p.box((x,8.0,0),(1.2,1.2,1.2),'brick',.03); p.box((x,8.7,0),(1.5,.2,1.5),'concD',.03)
# --- istifli tuğla sırası
p=part('tugla_sira')
for i in range(5):
    for j in range(4): p.box((-3.2+i*1.6+u(-.03,.03),.2+j*.36,u(-.03,.03)),(1.45,.34,1.1),'brick',.02,rot=(0,u(-.02,.02),0),sub=.8)
# --- motorlu testere: x sol, y yukarı, z ileri; merkez ön tutamağın altında
p=part('t_testere'); p.box((0,.0,-.07),(.115,.115,.25),'orange',.032); p.box((-.004,.058,-.075),(.10,.05,.21),'orange',.022); p.box((-.062,-.004,-.02),(.022,.095,.17),'black',.014); p.box((.066,-.002,-.10),(.028,.10,.13),'plastic',.02); p.lathe([(.078,.042),(.086,.036),(.086,.001)],'black',20,'x',(0,-.002,-.10)); [p.box((.0885,-.002+math.cos(k/8*math.tau)*.024,-.10+math.sin(k/8*math.tau)*.024),(.003,.012,.004),'dark',0,rot=(k/8*math.tau,0,0)) for k in range(8)]
p.box((0,-.052,-.10),(.10,.02,.30),'black',.008); hp=[(0,.045,-.185),(0,.052,-.24),(0,.035,-.30),(0,-.01,-.335),(0,-.045,-.33),(0,-.056,-.27),(0,-.055,-.20)]; [p.rod(a,b,.0165,'black',10) for a,b in zip(hp,hp[1:])]; p.box((0,.028,-.262),(.012,.03,.035),'dark',.004); p.box((.0,.078,-.04),(.05,.02,.05),'black',.008)
hb=[(.075,-.04,.05),(.085,.03,.052),(.075,.10,.045),(.035,.128,.038),(-.04,.128,.038),(-.08,.10,.045),(-.085,.03,.05)]; [p.rod(a,b,.0115,'black',10) for a,b in zip(hb,hb[1:])]
p.prism([(.085,.03),(.10,.12),(.112,.155),(.12,.15),(.112,.10),(.10,.03)],-.055,.055,'black',.004); p.box((-.05,-.02,.09),(.03,.06,.05),'steel',.006); [p.rod((-.05,-.045+i*.022,.115),(-.05,-.045+i*.022,.135),.004,'steel',5,.001) for i in range(4)]
bar=[(.10,-.034),(.10,.030),(.50,.026),(.545,.018),(.562,-.002),(.545,-.022),(.50,-.030)]; p.prism(bar,-.0535,-.0485,'steel',0); n=len(bar)
def boy(k): 
    a=bar[k%n]; b=bar[(k+1)%n]; return a,b
pts=[]
for k in range(n):
    a,b=boy(k); L=math.hypot(b[0]-a[0],b[1]-a[1]); m=max(1,int(L/.017)); pts+=[(a[0]+(b[0]-a[0])*i/m,a[1]+(b[1]-a[1])*i/m) for i in range(m)]
cz,cy=.33,-.002
for i,(a,b) in enumerate(zip(pts,pts[1:]+pts[:1])):
    an=math.atan2(b[1]-a[1],b[0]-a[0]); c=((a[0]+b[0])/2,(a[1]+b[1])/2); p.box((-.051,c[1]+math.cos(an)*.003,c[0]-math.sin(an)*.003),(.0075,.007,.0145),'dark' if i%2 else 'frame',0,rot=(-an,0,0))
    if i%2==0: p.box((-.051,c[1]+math.cos(an)*.0085,c[0]-math.sin(an)*.0085),(.0085,.006,.007),'chrome',0,rot=(-an-.35,0,0))
p.box((.0585,.02,-.06),(.002,.022,.10),'white',0); p.box((-.0745,.012,-.02),(.002,.02,.09),'white',0)
reset()
for q in P:
    if q.name in('pompa_kol','pompa_krank'): pass
    build([q],do_ao=q.name not in('t_testere','turbin_kanat','turbin'),ground=q.name not in('t_testere','pompa_kol','pompa_krank','turbin_kanat','mavna'))
export(sys.argv[-1])
