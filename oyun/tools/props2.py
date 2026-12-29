# Büyüyen haritanın yapıları, yıkama istasyonu ve kurtarma takımı -> props2.glb   (kullanım: python props2.py cikti.glb)
import sys,os; sys.path.insert(0,os.path.dirname(__file__))
from kit import *
P=[]; rnd=random.Random(11); u=rnd.uniform
class Parca(Part):      # çift yüzlü levhalar ayrı köşelerle eklenir
    def add(s,v,f,m):
        if len(f)==2 and f[1]==f[0][::-1]: Part.add(s,v,f[:1],m); return Part.add(s,v,f[1:],m)
        return Part.add(s,v,f,m)
def part(*a,**k): p=Parca(*a,**k); P.append(p); return p
def win(p,x,y,z,ax,w=1.0,h=1.2,fr='white'):
    if ax=='z': p.box((x,y,z),(w+.16,h+.16,.08),fr,.01); p.box((x,y,z),(w,h,.1),'winglass',0); p.box((x,y,z),(.05,h,.12),fr,0); p.box((x,y-h/2-.1,z),(w+.3,.06,.24),'conc',.01)
    else: p.box((x,y,z),(.08,h+.16,w+.16),fr,.01); p.box((x,y,z),(.1,h,w),'winglass',0); p.box((x,y,z),(.12,h,.05),fr,0); p.box((x,y-h/2-.1,z),(.24,.06,w+.3),'conc',.01)
def merdiven(p,x,z,y0,y1,s=.25,yon=1):      # korumalı dik merdiven
    for q in(-s,s): p.rod((x+q,y0,z),(x+q,y1,z),.025,'yellow',5)
    for i in range(int((y1-y0)/.32)): p.rod((x-s,y0+.2+i*.32,z),(x+s,y0+.2+i*.32,z),.014,'yellow',4,cap=False)
    for i in range(int((y1-y0-2.4)/.9)): y=y0+2.4+i*.9; pts=[(x-s,z),(x-s*1.3,z+.35*yon),(x,z+.7*yon),(x+s*1.3,z+.35*yon),(x+s,z)]; [p.rod((a[0],y,a[1]),(b[0],y,b[1]),.014,'yellow',4,cap=False) for a,b in zip(pts,pts[1:])]
def korkuluk(p,q,h=1.05):
    for a,b in zip(q,q[1:]):
        a,b=Vector(a),Vector(b); n=max(1,int((b-a).length/1.5))
        for i in range(n+1): c=a.lerp(b,i/n); p.rod(c,c+Vector((0,h,0)),.022,'yellow',5)
        for y in(h,h*.55): p.rod(a+Vector((0,y,0)),b+Vector((0,y,0)),.022,'yellow',5,cap=False)
# --- silo: ayaklı çelik silo
p=part('silo')
for i in range(8): a=i/8*math.tau; x,z=math.cos(a)*2.5,math.sin(a)*2.5; b=(i+1)/8*math.tau; p.rod((x,0,z),(x,5.2,z),.13,'steel',8); p.rod((x,.4,z),(math.cos(b)*2.5,3.8,math.sin(b)*2.5),.05,'steel',5)
p.lathe([(2.4,.35),(5.0,2.72),(5.2,2.78),(14.6,2.78),(14.8,2.72),(16.2,.7),(16.6,.68),(16.6,.001)],'corr',30,'y'); p.lathe([(2.3,.001),(2.3,.34),(2.6,.5)],'steel',16,'y')
for y in(5.2,7.5,9.8,12.2,14.6): p.lathe([(y-.08,2.8),(y-.05,2.86),(y+.05,2.86),(y+.08,2.8)],'steel',30,'y')
merdiven(p,0,2.92,.2,15.4); korkuluk(p,[(math.cos(a)*2.3,15.3,math.sin(a)*2.3) for a in[i/10*math.tau for i in range(11)]]); p.box((0,9.6,2.83),(.9,2.6,.03),'signB',0)
for i in range(6): p.box((0,.12,0),(6.4,.24,6.4),'concD',.04) if i==0 else None
# --- çimento fabrikası gövdesi
p=part('fabrika'); p.box((0,9,0),(12,18,10),'conc',0,sub=4); p.box((0,18.2,0),(12.6,.4,10.6),'concD',.05); p.box((-9.5,5.5,0),(7,11,9),'corr',0,sub=4); p.box((-9.5,11.1,0),(7.4,.25,9.4),'corrB',.03); p.box((8.6,3.2,.5),(5.4,6.4,8),'corrB',0,sub=3); p.box((8.6,6.5,.5),(5.8,.25,8.4),'corr',.03)
for x in(-3.6,0,3.6):
    for y in(4,8,12,15.6): win(p,x,y,5.02,'z',1.7,1.3)
for y in(4,8,12,15.6): win(p,6.02,y,2.6 if y>7 else 9,'x',1.6,1.2)
p.box((0,1.9,5.06),(4.2,3.8,.14),'corrG',.03); p.box((8.6,2.1,4.56),(3.6,4.2,.12),'steel',.03); p.box((0,16.9,5.15),(9,1.5,.14),'signB',.03); p.box((0,16.9,5.23),(8.4,.3,.03),'white',0)
for i in range(4): p.rod((-6.4+i*.55,11,4.7),(-6.4+i*.55,17.6,4.7),.14,'steel',10)
p.rod((-9.5,11,-1),(-9.5,15.2,-1),.9,'steel',18); p.lathe([(15.2,.9),(16.4,.35),(17.6,.35)],'steel',18,'y',(-9.5,0,-1)); merdiven(p,4.8,5.2,.2,18.4); korkuluk(p,[(-6,18.4,-5),(6,18.4,-5),(6,18.4,5),(-6,18.4,5),(-6,18.4,-5)])
# --- eğik taşıyıcı bant
p=part('bant'); A,B=Vector((0,1.2,-13)),Vector((0,13.5,11)); d=(B-A).normalized(); L=(B-A).length; an=math.atan2(B.y-A.y,B.z-A.z)
p.box((A+B)/2,(1.5,.7,L),'corr',.03,rot=(-an,0,0),sub=3); p.box((A+B)/2+Vector((0,.75,-.0)),(1.7,1.0,L*.98),'corrB',.1,rot=(-an,0,0),sub=3)
for t in(.22,.5,.78,.97): c=A.lerp(B,t); [p.rod((s*1.5,0,c.z),(s*.6,c.y-.3,c.z),.11,'steel',7) for s in(-1,1)]; p.rod((-1.1,c.y*.45,c.z),(1.1,c.y*.45,c.z),.06,'steel',6)
p.prism([(-14.6,0),(-14.2,2.4),(-11.8,2.4),(-11.4,0)],-1.8,1.8,'rust',.04)
# --- baca
p=part('baca'); p.lathe([(0,1.7),(4,1.55),(20,1.15),(20.4,1.15)],'brick',24,'y'); 
for i,y in enumerate((20.4,22.2,24.0,25.8)): p.lathe([(y,1.15-.03*i),(y+1.8,1.12-.03*i)],'red' if i%2==0 else 'white',24,'y')
p.lathe([(27.6,1.03),(27.9,1.12),(28.1,1.12),(28.1,.85),(26,.8)],'concD',24,'y',auto=False); p.box((0,.3,0),(4.4,.6,4.4),'concD',.06); merdiven(p,0,1.75,.4,20)
# --- maden kuyusu kulesi
p=part('kuyu')
for s in(-1,1):
    for z,zt in((-3,-1.2),(3,1.2)): p.rod((s*2.4,0,z),(s*1.1,15,zt),.2,'rust',8)
    p.rod((s*1.1,15,0),(s*2.2,0,9.5),.22,'rust',8)
    for i in range(5): t,q=i/5,(i+1)/5; p.rod((s*(2.4-1.3*t),15*t,-3+1.8*t),(s*(2.4-1.3*q),15*q,3-1.8*q),.08,'rust',5); p.rod((s*(2.4-1.3*t),15*t,3-1.8*t),(s*(2.4-1.3*q),15*q,-3+1.8*q),.08,'rust',5)
for i in range(1,5): t=i/5; X=2.4-1.3*t; Z=3-1.8*t; q=[(-X,15*t,-Z),(X,15*t,-Z),(X,15*t,Z),(-X,15*t,Z),(-X,15*t,-Z)]; [p.rod(a,b,.09,'rust',6) for a,b in zip(q,q[1:])]
p.box((0,15.1,0),(4.2,.2,4.0),'steel',.03); korkuluk(p,[(-2,15.2,-2),(2,15.2,-2),(2,15.2,2),(-2,15.2,2),(-2,15.2,-2)])
for x in(-.55,.55):
    n=28; [p.rod((x,16.9+math.cos(i/n*math.tau)*1.6,math.sin(i/n*math.tau)*1.6),(x,16.9+math.cos((i+1)/n*math.tau)*1.6,math.sin((i+1)/n*math.tau)*1.6),.09,'steel',6,cap=False) for i in range(n)]; [p.rod((x,16.9,0),(x,16.9+math.cos(i/8*math.tau)*1.6,math.sin(i/8*math.tau)*1.6),.04,'steel',5) for i in range(8)]; p.rod((x,16.9,1.6),(x*.6,2.0,12.5),.03,'dark',5); p.rod((x,16.9,-1.6),(x,1,-1.6),.03,'dark',5)
p.rod((-1.2,16.9,0),(1.2,16.9,0),.13,'steel',8); [p.box((s*1.0,16.0,0),(.2,1.8,.7),'rust',.02) for s in(-1,1)]; p.box((0,1.6,0),(4.2,3.2,4.6),'corrG',0,sub=2); p.box((0,1.4,2.33),(2.2,2.6,.08),'dark',0); p.box((0,2.2,12.6),(5.4,4.4,4.6),'brick',0,sub=2); p.box((0,4.55,12.6),(6,.3,5.2),'corrR',.04); win(p,1.5,2.2,14.92,'z',1.2,1.2); p.box((-1.2,1.1,14.93),(1.1,2.2,.08),'wood2',.02)
# --- kömür yığını ve maden arabası
p=part('komur'); p.rockify(1,(3.6,2.1,3.2),21,'dark',4,.32); 
p=part('vagon'); p.prism([(-.9,.55),(-1.05,1.4),(1.05,1.4),(.9,.55)],-.6,.6,'rust',.03); p.rockify(1,(.52,.5,.9),5,'dark',2,.4) if 0 else p.box((0,1.36,0),(1.05,.14,1.9),'dark',.06)
for z in(-.55,.55):
    for s in(-1,1): p.lathe([(-.05,.2),(.05,.2),(.05,.001)],'steel',14,'x',(s*.45,.2,z))
for s in(-.45,.45): p.box((s,-.02,0),(.07,.08,7),'rust',.01)
for i in range(10): p.box((0,-.06,-3.2+i*.71),(1.5,.08,.2),'wood2',.01)
# --- sanayi: tonozlu hangar + küçük dükkân sırası
p=part('hangar'); W,L=16,18; n=14; pr=[(math.cos(math.pi*i/n)*W/2,2.4+math.sin(math.pi*i/n)*4.6) for i in range(n+1)]
for (x0,y0),(x1,y1) in zip(pr,pr[1:]): p.slab([(x0,y0,L/2),(x0,y0,-L/2),(x1,y1,-L/2),(x1,y1,L/2)],.1,'corr')
for s in(-1,1): p.box((s*W/2,1.2,0),(.2,2.4,L),'corr',0,sub=3)
for z in(-L/2+.1,):
    for i in range(n): (x0,y0),(x1,y1)=pr[i],pr[i+1]; p.add([(x0,0,z),(x1,0,z),(x1,y1,z),(x0,y0,z)],[[0,1,2,3],[3,2,1,0]],'corrB')
for i in range(n):
    (x0,y0),(x1,y1)=pr[i],pr[i+1]; z=L/2-.1
    if abs((x0+x1)/2)<4.4: p.add([(x0,5,z),(x1,5,z),(x1,y1,z),(x0,y0,z)],[[0,1,2,3],[3,2,1,0]],'corrB')
    else: p.add([(x0,0,z),(x1,0,z),(x1,y1,z),(x0,y0,z)],[[0,1,2,3],[3,2,1,0]],'corrB')
p.box((0,5.2,L/2),(9.6,.5,.3),'orange',.03); p.box((0,.03,0),(W,.06,L),'concD',0,sub=4); p.box((0,6.0,L/2+.02),(5,.8,.08),'signB',.02)
for i in range(3): p.box((-6.4,.6,-6+i*2.2),(1.8,1.2,1.6),rnd.choice(['card','steel','corrB']),.03); p.box((6.4,.8,-6+i*2.6),(1.6,1.6,1.8),rnd.choice(['yellow','corrG','steel']),.04)
p=part('atolye'); p.box((0,2.2,0),(18,4.4,8),'plaster',0,sub=2.5); p.box((0,4.55,.3),(18.8,.3,9.2),'corrR',.04)
for i in range(3): x=-6+i*6; p.box((x,1.75,4.03),(4.4,3.5,.1),['corrB','corr','corrG'][i],.03); p.box((x,3.95,4.1),(4.8,.62,.1),['signB','signG','red'][i],.02); p.box((x,3.95,4.16),(3.6,.16,.02),'white',0)
# --- ahır, balya, saman, silaj kulesi
p=part('ahir'); W,L=11,15; pr=[(-W/2,0),(-W/2,3.6),(-W*.34,6.0),(0,7.4),(W*.34,6.0),(W/2,3.6),(W/2,0)]
for z,f in((-L/2,1),(L/2,0)): v=[(x,y,z) for x,y in pr]; p.add(v,[list(range(7))[::-1] if f else list(range(7))],'red'); p.add(v,[list(range(7)) if f else list(range(7))[::-1]],'red')
for s in(-1,1): p.box((s*W/2,1.8,0),(.16,3.6,L),'red',0,sub=3)
for (x0,y0),(x1,y1) in zip(pr[1:],pr[2:-1]): p.slab([(x0,y0+.08,L/2+.5),(x0,y0+.08,-L/2-.5),(x1,y1+.08,-L/2-.5),(x1,y1+.08,L/2+.5)],.12,'corr')
z=L/2+.05; p.box((0,1.9,z),(4.4,3.8,.12),'wood2',.02); [p.box((x,1.9,z+.07),(.14,3.8,.05),'white',0) for x in(-2.2,0,2.2)]; [p.box((x,1.9,z+.07),(.14,4.3,.05),'white',0,rot=(0,0,s*.55)) for x,s in((-1.1,1),(1.1,-1))]; p.box((0,3.85,z+.07),(4.6,.16,.05),'white',0); p.box((0,5.6,z),(1.5,1.4,.1),'wood2',.02); p.box((0,5.6,z+.05),(1.7,.12,.04),'white',0)
for i in range(4): win(p,W/2+.03,2,-5.4+i*3.6,'x',1.0,.9); win(p,-W/2-.03,2,-5.4+i*3.6,'x',1.0,.9)
p=part('balya'); p.lathe([(-.62,.001),(-.62,.66),(-.56,.72),(.56,.72),(.62,.66),(.62,.001)],'card',22,'x',(0,.72,0)); [p.lathe([(x-.012,.722),(x,.728),(x+.012,.722)],'film',22,'x',(0,.72,0)) for x in(-.35,0,.35)]
p=part('kule'); p.lathe([(0,2.1),(12,2.1),(12.3,2.15)],'concD',28,'y'); p.lathe([(12.3,2.2),(13.4,1.5),(14.1,.5),(14.2,.001)],'corr',28,'y'); [p.lathe([(y-.05,2.12),(y,2.16),(y+.05,2.12)],'steel',28,'y') for y in(1.5,3.5,5.5,7.5,9.5,11.5)]; merdiven(p,0,2.2,.2,12.6)
# --- gümrük kapısı: yolun üstünde sundurma, kulübeler, bariyer kolları
p=part('gumruk_kapi')
for x in(-9,-3,3,9):
    for z in(-3.2,3.2): p.rod((x,0,z),(x,5.4,z),.2,'steel',12)
    p.box((x,.12,0),(1.5,.24,10.5),'yellow',.05)
p.box((0,5.75,0),(23,.75,10.5),'white',.08,sub=4); p.box((0,5.75,0),(23.1,.28,10.6),'red',.02); p.box((0,6.9,5.1),(11,1.4,.2),'signB',.04); p.box((0,6.9,5.22),(9.6,.36,.03),'white',0); p.box((0,6.9,-5.1),(11,1.4,.2),'signB',.04)
for x in(-3,3): p.box((x,1.5,-.2),(1.25,2.6,2.6),'white',.05); p.box((x,1.9,-.2),(1.29,.95,2.2),'winglass',.01); p.box((x,2.9,-.2),(1.6,.14,3),'red',.03)
for x in(-9,9): p.box((x,1.5,-.2),(1.25,2.6,2.6),'white',.05); p.box((x,1.9,-.2),(1.29,.95,2.2),'winglass',.01)
for i in range(8): p.box((-11+i*3.1,5.34,0),(1.2,.05,.4),'white',0)
for x,s in((-3.9,-1),(3.9,1)):
    p.box((x,.65,2.6),(.35,1.1,.35),'orange',.03)
    for i in range(6): p.box((x+s*(.1+i*.12),1.15+i*.62,2.6),(.09,.64,.06),'red' if i%2 else 'white',0,rot=(0,0,-s*.2))
p=part('bina'); p.box((0,3.4,0),(16,6.8,8),'plasterB',0,sub=2.5); p.box((0,6.95,0),(16.6,.3,8.6),'conc',.05); p.box((0,.25,4.6),(6,.5,1.6),'conc',.04); p.box((0,1.6,4.06),(2.4,2.7,.1),'winglass',.02); p.box((0,3.3,4.7),(5,.2,1.6),'conc',.03); p.box((0,6.1,4.1),(8,.7,.1),'signB',.02)
for x in(-6.4,-4,4,6.4):
    for y in(1.8,5): win(p,x,y,4.03,'z',1.5,1.3)
for x in(-2,0,2): win(p,x,5,4.03,'z',1.3,1.2)
for x in(-6,-2,2,6):
    for y in(1.8,5): win(p,x,y,-4.03,'z',1.4,1.2)
p.rod((8.6,0,5.2),(8.6,9.5,5.2),.05,'steel',8); p.box((7.75,8.8,5.2),(1.6,1.05,.02),'red',0)
# --- kasaba: apartmanlar, su kulesi, saat kulesi, park bankı
for i,(w,l,k,c) in enumerate(((11,9,4,'plasterP'),(13,9,5,'plasterW'),(10,10,3,'plasterY'))):
    p=part('apart%d'%i); H=.6+k*3; p.box((0,H/2,0),(w,H,l),c,0,sub=3); p.box((0,H+.12,0),(w+.5,.24,l+.5),'conc',.04); p.box((0,H+.6,-l*.2),(3,1.2,2.6),'plaster',.03); p.box((0,.3,0),(w+.1,.6,l+.1),'rock',.02); n=3 if w<12 else 4
    for f in range(k):
        y=2.2+f*3
        for q in range(n):
            x=(q-(n-1)/2)*(w-1.6)/n
            for s in(-1,1):
                if s>0 and f==0 and q==n//2: p.box((x,1.4,l/2+.03),(1.5,2.4,.1),'wood2',.02); p.box((x,2.9,l/2+.6),(2.4,.12,1.3),'conc',.03); continue
                win(p,x,y,s*(l/2+.02),'z',1.35,1.35)
                if s>0 and q%2==0 and f: p.box((x,y-1.0,l/2+.55),(2.1,.12,1.1),'conc',.02); korkuluk(p,[(x-1.0,y-.95,l/2+.1),(x-1.0,y-.95,l/2+1.05),(x+1.0,y-.95,l/2+1.05),(x+1.0,y-.95,l/2+.1)],.9)
        for z in(-l*.22,l*.22): win(p,w/2+.02,y,z,'x',1.2,1.3); win(p,-w/2-.02,y,z,'x',1.2,1.3)
    for q in range(2): p.lathe([(-.35,.3),(.35,.3)],'steel',14,'x',(u(-3,3),H+1.0,l*.25)); p.box((u(-3,3),H+.7,l*.3),(1.6,.06,1.0),'signB',.01,rot=(.6,0,0))
p=part('sukule')
for i in range(6): a=i/6*math.tau; b=(i+1)/6*math.tau; p.rod((math.cos(a)*3,0,math.sin(a)*3),(math.cos(a)*2.2,14,math.sin(a)*2.2),.16,'steel',8); [p.rod((math.cos(a)*(3-.8*t),14*t,math.sin(a)*(3-.8*t)),(math.cos(b)*(3-.8*q),14*q,math.sin(b)*(3-.8*q)),.05,'steel',5) for t,q in((0,.33),(.33,.66),(.66,1))]
p.lathe([(12.6,.001),(13.2,1.6),(14.2,2.9),(15,3.1),(18.4,3.1),(18.6,3.2),(20,1.2),(20.4,.001)],'plasterB',30,'y'); p.rod((0,0,0),(0,13,0),.25,'steel',10); merdiven(p,0,2.95,.2,14.5)
p=part('saat'); p.box((0,.5,0),(3.4,1,3.4),'rock',.06); p.box((0,6,0),(2.4,10.4,2.4),'plaster',.04,sub=2.5); p.box((0,11.3,0),(3,.3,3),'conc',.05); p.box((0,13,0),(2.6,3.2,2.6),'plasterW',.03); p.lathe([(14.6,2.05),(14.8,2.05),(17.4,.12),(18.4,.03),(18.4,.001)],'tile',4,'y')
for s in(-1,1): p.lathe([(-.05,.9),(.05,.9),(.05,.001)],'white',28,'z',(0,13.1,s*1.31)); p.box((0,13.35,s*1.38),(.07,.6,.02),'black',0); p.box((.2,13.1,s*1.38),(.45,.07,.02),'black',0)
p=part('bank'); [p.box((0,.46,-.2+i*.12),(1.7,.035,.1),'wood',.008) for i in range(4)]; [p.box((0,.62+i*.14,-.3-i*.03),(1.7,.1,.035),'wood',.008) for i in range(3)]; [p.box((s*.7,.23,-.03),(.06,.46,.5),'black',.01) for s in(-1,1)]
# --- yıkama istasyonu: sabit zemin + gezen köprü + fırçalar
p=part('yikama'); p.box((0,.02,0),(7.4,.06,30),'concD',.01,sub=4)
for s in(-1,1): p.box((s*2.75,.1,0),(.14,.1,29),'steel',.01,sub=6); p.box((s*3.45,.2,0),(.3,.36,29),'yellow',.03,sub=6)
for z in range(-13,14,2): p.box((0,.055,z),(1.5,.012,.3),'dark',0)
for s in(-1,1):
    for z in(-14.4,14.4): p.box((s*3.45,1.9,z),(.4,3.8,.4),'signB',.03); p.box((s*3.45,3.9,z),(.5,.22,.5),'white',.03)
p.box((0,5.2,14.4),(7.6,1.1,.3),'signB',.04); p.box((0,5.2,14.57),(6.4,.34,.03),'white',0); p.box((0,5.2,14.23),(6.4,.34,.03),'white',0); [p.box((s*3.45,4.5,14.4),(.36,1.4,.36),'signB',.02) for s in(-1,1)]
p.box((4.6,1.3,-6),(1.5,2.6,2.4),'corrB',.03,sub=2); p.box((4.6,2.7,-6),(1.8,.16,2.7),'white',.02); p.lathe([(0,.62),(1.9,.62),(2.1,.45),(2.1,.001)],'film',20,'y',(4.6,0,-3.2)); p.lathe([(0,.62),(1.9,.62),(2.1,.45),(2.1,.001)],'signB',20,'y',(4.6,0,-1.6)); p.rod((4.6,1.2,-4.8),(4.6,1.2,-1.6),.06,'steel',8); p.box((3.9,1.25,12),(.35,1.5,.35),'red',.03); p.box((3.72,1.55,12),(.03,.4,.26),'dash',0)
p=part('yik_kopru')
for s in(-1,1): p.box((s*2.75,2.35,0),(.42,4.5,1.7),'signB',.05,sub=2); p.box((s*2.75,2.35,.87),(.3,4.0,.03),'white',0); p.box((s*2.75,.28,0),(.5,.4,2.1),'frame',.04); p.box((s*2.52,1.1,0),(.06,1.3,1.4),'plastic',.02)
p.box((0,4.75,0),(6,.6,1.7),'signB',.06,sub=2); p.box((0,4.75,.87),(5,.3,.03),'white',0); p.box((0,4.4,.6),(4.8,.08,.12),'steel',.02); p.box((0,4.4,-.6),(4.8,.08,.12),'steel',.02)
for i in range(9): p.rod((-2.1+i*.525,4.38,.6),(-2.1+i*.525,4.26,.56),.03,'chrome',6)
p.box((-2.75,4.95,.9),(.22,.22,.1),'beacon',.03); p.box((2.75,4.95,.9),(.22,.22,.1),'beacon',.03)
def firca(p,L,R,m1,m2,ax,n=20,k=26):      # kıl demetleri: helis dizili ince kanatlar
    for j in range(n):
        t=(j+.5)/n*L-L/2
        for i in range(k):
            a=(i+(j%2)*.5)/k*math.tau+j*.12; r=R*u(.92,1.05); w=.05; c,s=math.cos(a),math.sin(a); d=u(-.05,.05)
            q=[(c*.09-s*w,t-L/n*.5,s*.09+c*w),(c*r-s*w*1.6,t-L/n*.55+d,s*r+c*w*1.6),(c*r-s*w*1.6,t+L/n*.55+d,s*r+c*w*1.6),(c*.09-s*w,t+L/n*.5,s*.09+c*w)]
            if ax=='x': q=[(b,a_,c_) for a_,b,c_ in q]
            p.add(q,[[0,1,2,3],[3,2,1,0]],m1 if (j//2)%2 else m2)
p=part('yik_firca_d'); p.rod((0,-1.75,0),(0,1.9,0),.09,'steel',10); firca(p,3.5,.62,'signB','red','y',22,20)
p=part('yik_firca_y'); p.rod((-2.45,0,0),(2.45,0,0),.09,'steel',10); firca(p,4.5,.62,'signB','white','x',26,20)
# --- kurtarma takımı
p=part('t_kazik'); p.rod((0,-1.05,0),(0,.42,0),.034,'rust',10); p.rod((0,-1.25,0),(0,-1.05,0),.004,'steel',10,.034); p.lathe([(.40,.05),(.42,.066),(.46,.066),(.48,.05),(.48,.001)],'steel',14,'y')
n=12; [p.rod((math.cos(i/n*math.tau)*.06,.2+math.sin(i/n*math.tau)*.06,.05),(math.cos((i+1)/n*math.tau)*.06,.2+math.sin((i+1)/n*math.tau)*.06,.05),.012,'chrome',6,cap=False) for i in range(n)]
p=part('t_balyoz'); p.rod((0,-.42,0),(0,.42,0),.018,'wood',8,.016); p.box((0,.46,0),(.075,.085,.19),'steel',.012); p.lathe([(-.44,.02),(-.4,.024)],'rubber',8,'y')
p=part('t_kumanda'); p.box((0,0,0),(.085,.17,.034),'yellow',.012); p.box((0,.045,.019),(.055,.038,.004),'dash',0); p.lathe([(.017,.014),(.026,.014),(.026,.001)],'red',14,'z',(-.018,-.012,0)); p.lathe([(.017,.014),(.026,.014),(.026,.001)],'signG',14,'z',(.018,-.012,0)); p.lathe([(.017,.011),(.024,.011),(.024,.001)],'black',12,'z',(0,-.05,0)); p.rod((.028,.08,0),(.028,.17,0),.005,'black',6); p.box((0,0,-.02),(.06,.12,.012),'rubber',.004)
p=part('t_kanca'); pts=[(0,.09,0),(0,.02,0),(.035,-.02,0),(.04,-.07,0),(.0,-.105,0),(-.04,-.08,0),(-.045,-.045,0)]; [p.rod(a,b,.014,'steel',8) for a,b in zip(pts,pts[1:])]; p.lathe([(-.02,.024),(.03,.024)],'chrome',10,'y',(0,.09,0))
p=part('t_canta'); p.box((0,.0,-.0),(.32,.44,.17),'signG',.05); p.box((0,-.08,-.1),(.24,.2,.06),'signG',.025); p.box((0,.2,-.01),(.33,.07,.19),'black',.03); [p.box((s*.09,0,.1),(.045,.42,.02),'black',.006) for s in(-1,1)]; [p.box((s*.07,-.08,-.135),(.02,.2,.008),'trim',0) for s in(-1,1)]; p.rod((-.2,.235,-.02),(.2,.235,-.02),.045,'wood2',10)
p=part('t_makara'); p.lathe([(-.28,.17),(-.25,.17),(-.25,.1),(.25,.1),(.25,.17),(.28,.17),(.28,.001)],'steel',18,'x'); [p.lathe([(-.235+i*.047,.105),(-.212+i*.047,.128),(-.188+i*.047,.105)],'black',18,'x') for i in range(10)]; p.box((.36,0,0),(.14,.26,.26),'frame',.03); p.box((-.34,0,0),(.08,.24,.24),'frame',.02); p.box((0,-.17,0),(.8,.06,.34),'frame',.01); [p.rod((s*.2,-.02,.24),(s*.2,.1,.24),.02,'chrome',8) for s in(-1,1)]; p.rod((-.24,-.04,.24),(.24,-.04,.24),.022,'chrome',8); p.rod((-.24,.1,.24),(.24,.1,.24),.022,'chrome',8)
reset()
for p in P: build([p],do_ao=not p.name.startswith(('yik_firca','t_')),ground=not p.name.startswith(('yik_f','t_','yik_k')))
export(sys.argv[-1])
