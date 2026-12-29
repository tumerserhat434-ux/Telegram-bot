import sys,os; sys.path.insert(0,os.path.dirname(__file__))
from kit import *
P=[]; rnd=random.Random(7); u=rnd.uniform
def part(*a,**k): p=Part(*a,**k); P.append(p); return p
def pallet(p):
    for x in(-.5,-.0,.5): p.box((x,.022,0),(.1,.022,.98),'wood',0)
    for x in(-.5,0,.5):
        for z in(-.42,0,.42): p.box((x,.075,z),(.1,.085,.1),'wood2',0)
    for z in(-.43,-.215,0,.215,.43): p.box((0,.13,z),(1.2,.022,.12),'wood',.003)
p=part('pal_kutu'); pallet(p)
for y in range(3):
    for x in range(3):
        for z in range(2): p.box((-.39+x*.39+u(-.008,.008),.32+y*.35,-.24+z*.48+u(-.008,.008)),(.375,.34,.465),'card' if (x+y+z)%3 else 'card2',.012); p.box((-.39+x*.39,.492+y*.35,-.24+z*.48),(.05,.004,.45),'film',0)
p=part('pal_cimento'); pallet(p)
for y in range(6):
    for i in range(4): x=(-.29 if i%2 else .29); z=(-.24 if i//2 else .24); p.box((x+u(-.01,.01),.215+y*.14,z),(.56,.145,.46),'sack' if (i+y)%2 else 'sack2',.05); p.box((x,.215+y*.14,z+(.232 if z>0 else -.232)),(.3,.07,.004),'signB',0)
p=part('pal_tugla'); pallet(p)
for y in range(7):
    for x in range(4):
        for z in range(3): p.box((-.42+x*.28,.215+y*.125,-.31+z*.31),(.27,.118,.3),'brick',.006)
for x in(-.3,.3): p.box((x,.58,0),(.02,.9,.955),'black',0)
p=part('pal_kereste'); pallet(p)
for y in range(7):
    for z in range(5): p.box((u(-.03,.03),.2+y*.105,-.38+z*.19),(1.7,.085,.17),'woodraw',.004)
for x in(-.5,.5): p.box((x,.51,0),(.03,.76,.97),'black',0)
p=part('pal_boru'); pallet(p)
for y in range(4):
    for z in range(4-y%2): zz=-.34+z*.225+(y%2)*.112; p.lathe([(-.8,.075),(-.8,.1),(.8,.1),(.8,.075),(-.8,.075)],'orange' if (y+z)%4 else 'steel',10,'x',(0,.245+y*.195,zz))
for x in(-.45,.45): p.box((x,.55,0),(.03,.84,.99),'black',0)
p=part('pal_varil'); pallet(p)
for x in(-.3,.3):
    for z in(-.25,.25): p.lathe([(0,.001),(0,.235),(.28,.235),(.3,.245),(.32,.235),(.58,.235),(.6,.245),(.62,.235),(.88,.235),(.86,.22),(.86,.001)][::1],'corrB' if 0 else 'signB',16,'y',(x,.145,z))
p.box((0,.62,0),(1.12,.03,.99),'black',0)
# çevre
for i,(s,a) in enumerate((((1.2,.8,1),.5),((.9,1.1,.8),.6),((1.5,.6,1.1),.45))): part('rock%d'%i).rockify(1,s,i+2,'rock',3 if i<2 else 3,a)
part('stone').rockify(1,(1,.7,.9),9,'gravel',1,.5)
p=part('stump'); p.lathe([(0,.42),(.1,.32),(.5,.28),(.5,.001)],'bark',12,'y'); p.lathe([(.505,.27),(.505,.001)],'endgrain',12,'y')
p=part('koni'); p.box((0,.02,0),(.38,.04,.38),'black',.01); p.lathe([(.04,.15),(.28,.1)],'orange',14,'y'); p.lathe([(.28,.1),(.42,.075)],'reflect',14,'y'); p.lathe([(.42,.075),(.7,.025),(.7,.001)],'orange',14,'y')
p=part('varil'); p.lathe([(0,.001),(0,.29),(.29,.29),(.31,.305),(.33,.29),(.58,.29),(.6,.305),(.62,.29),(.88,.29),(.86,.27),(.86,.001)],'rust',18,'y')
p=part('direk'); p.rod((0,0,0),(0,8,0),.15,'bark',10,.1); p.box((0,7.4,0),(2.0,.12,.12),'wood2',.01)
for x in(-.9,0,.9): p.rod((x,7.46,0),(x,7.66,0),.04,'plasterW',8)
p=part('lamba'); p.rod((0,0,0),(0,6.5,0),.09,'steel',10,.06); p.rod((0,6.4,0),(0,6.7,1.2),.05,'steel',8); p.box((0,6.7,1.35),(.3,.1,.6),'plastic',.03); p.box((0,6.645,1.35),(.24,.02,.5),'win' if 0 else 'winglass',0); p.box((0,.2,0),(.4,.4,.4),'conc',.03)
p=part('cit')
for x in(-1.5,0): p.rod((x,0,0),(x,1.3,0),.07,'bark',7,.06)
for y in(.5,1.0): p.box((0,y,.05),(3.02,.12,.035),'wood',.005,rot=(0,0,u(-.02,.02)))
p=part('bariyer')
for x in(-2,0): p.box((x,.35,0),(.12,.9,.1),'steel',.01)
p.prism([(.06,.52),(.1,.58),(.06,.66),(.1,.74),(.06,.82),(.03,.82),(.03,.52)],-2.02,2.02,'steel')
p=part('kazik'); p.box((0,.5,0),(.1,1.0,.06),'white',.01); p.box((0,.8,.0),(.105,.16,.065),'red',0)
p=part('konteyner'); p.box((0,1.3,0),(2.44,2.5,6.06),'corrB',.03,sub=1.5)
for x in(-1.2,1.2):
    for z in(-3.01,3.01): p.box((x,1.3,z),(.1,2.6,.1),'signB',.01)
for x in(-.4,.4): p.rod((x,.2,3.06),(x,2.4,3.06),.025,'steel',6)
def gable(p,w,h,l,rise,over,roof,wall,c=(0,0)):
    x0,z0=c
    p.prism([(z0-l/2,0),(z0+l/2,0),(z0+l/2,h),(z0-l/2,h)],x0-w/2,x0+w/2,wall)
    for z in(z0-l/2,z0+l/2-.02): p.add([(x0-w/2,h,z),(x0+w/2,h,z),(x0,h+rise,z)],[[0,1,2]],wall); p.add([(x0-w/2,h,z+.02),(x0+w/2,h,z+.02),(x0,h+rise,z+.02)],[[2,1,0]],wall)
    k=1+over/(w/2)
    for s in(-1,1):
        a=[(x0,h+rise+.12,z0-l/2-over),(x0,h+rise+.12,z0+l/2+over),(x0+s*w/2*k,h-rise*over/(w/2)+.12,z0+l/2+over),(x0+s*w/2*k,h-rise*over/(w/2)+.12,z0-l/2-over)]
        p.slab(a if s>0 else a[::-1],.12 ,roof)
    p.box((x0,h+rise+.14,z0),(.3,.08,l+2*over),roof,.03)
def win(p,x,y,z,ax,w=1.0,h=1.2,fr='white'):
    d=(lambda a,b:(a,h+.16 if 0 else b))
    if ax=='z': p.box((x,y,z),(w+.16,h+.16,.08),fr,.01); p.box((x,y,z),(w,h,.1),'winglass',0); p.box((x,y,z),(.05,h,.12),fr,0); p.box((x,y-h/2-.1,z),(w+.3,.06,.24),'conc',.01)
    else: p.box((x,y,z),(.08,h+.16,w+.16),fr,.01); p.box((x,y,z),(.1,h,w),'winglass',0); p.box((x,y,z),(.12,h,.05),fr,0); p.box((x,y-h/2-.1,z),(.24,.06,w+.3),'conc',.01)
# depo: açık cepheli büyük ambar
p=part('ambar'); W,L,H=24,14,6
p.box((0,H/2,-L/2),(W,H,.25),'corr',0,sub=5); p.box((-W/2,H/2,0),(.25,H,L),'corr',0,sub=5); p.box((W/2,H/2,0),(.25,H,L),'corr',0,sub=5); p.box((0,.03,0),(W,.06,L),'conc',0,sub=4)
for x in(-12,-4,4,12):
    p.box((x,H/2,L/2-.2),(.35,H,.35),'orange',.03)
    for z in(-3,): p.box((x,H/2,z),(.25,H,.25),'orange',.02)
for s in(-1,1): a=[(0,H+2.2,-L/2-.8),(0,H+2.2,L/2+1.6),(s*(W/2+.8),H-.1,L/2+1.6),(s*(W/2+.8),H-.1,-L/2-.8)]; p.slab(a if s>0 else a[::-1],.18,'corrR')
p.prism([(L/2-.05,H-.9),(L/2+.1,H-.9),(L/2+.1,H),(L/2-.05,H)],-W/2,W/2,'corrB'); 
for z in(-L/2,L/2-.1): p.add([(-W/2,H,z),(W/2,H,z),(0,H+2,z)],[[0,1,2]],'corr'); p.add([(-W/2,H,z+.02),(W/2,H,z+.02),(0,H+2,z+.02)],[[2,1,0]],'corr')
for x in(-8.5,-4.5,0,4.5,8.5):
    for y in(.1,1.9,3.6):
        p.box((x,y,-5.6),(3.2,.12,1.3),'orange',.02)
        for i in(-1,0,1):
            if u(0,1)>.25: p.box((x+i*1.0,y+.62,-5.6),(.86,1.0,.95),rnd.choice(['card','card2','sack','film','signB']),.03)
p=part('ofis'); p.box((0,1.6,0),(8,3.2,5),'plasterW',0,sub=2); p.box((0,3.3,0),(8.6,.25,5.6),'corrB',.05); p.box((-2.6,1.1,2.52),(1.0,2.2,.08),'signB',.02)
for x in(-.5,2.2): win(p,x,1.75,2.5,'z',1.6,1.1)
win(p,4.0,1.75,0,'x',1.6,1.1); win(p,-4.0,1.75,0,'x',1.6,1.1); p.box((0,.1,3.0),(8,.2,1.2),'conc',.02); p.box((1.2,2.85,2.55),(3.4,.5,.06),'signB',.01); p.box((1.2,2.85,2.59),(3.1,.14,.02),'white',0)
p=part('garaj'); W,L,H=12,10,5
p.box((0,H/2,-L/2),(W,H,.25),'corrB',0,sub=4); p.box((-W/2,H/2,0),(.25,H,L),'corrB',0,sub=4); p.box((W/2,H/2,0),(.25,H,L),'corrB',0,sub=4); p.box((0,H+.1,0),(W+.6,.25,L+.8),'corr',.03,sub=4); p.box((0,.03,0),(W,.06,L),'concD',0,sub=3)
p.box((0,H-.5,L/2),(W,1.0,.2),'red',.02); p.box((0,H-.5,L/2+.12),(5,.4,.02),'white',0); p.box((-4.8,.5,-4.2),(1.8,1.0,.8),'red',.03); p.box((-4.8,1.02,-4.2),(1.9,.05,.9),'steel',.01)
for i in range(4): p.lathe([(-.15,.3),(-.17,.45),(-.1,.52),(.1,.52),(.17,.45),(.15,.3)],'rubber',18,'y',(4.8,.2+i*.34,-3.8))
p=part('pompa')
for x in(-1.6,1.6): p.box((x,1.0,0),(.8,1.7,.55),'red',.04); p.box((x,1.45,.28),(.5,.35,.02),'dash',0); p.box((x,.95,.28),(.6,.4,.02),'white',0); p.rod((x+.42,1.2,.1),(x+.5,.5,.2),.03,'black',6); p.rod((x+.5,.5,.2),(x+.44,1.3,.25),.03,'black',6)
p.box((0,.1,0),(5.4,.2,1.4),'conc',.05)
for x in(-2.4,2.4): p.rod((x,0,0),(x,5,0),.14,'white',12)
p.box((0,5.15,0),(7,.5,4.6),'white',.06); p.box((0,5.15,0),(7.05,.2,4.65),'red',.02); p.box((0,4.88,0),(2.4,.04,.6),'winglass',0)
for i,(wall,w,l,h,two) in enumerate((('plaster',8,9,3.2,0),('plasterY',7,8,5.8,1),('plasterB',8.5,8,3.2,0),('plasterP',7.5,9,5.8,1))):
    p=part('ev%d'%i); gable(p,w,h,l,2.0,.6,'tile',wall); p.box((0,.2,0),(w+.2,.4,l+.2),'rock',.03); p.box((w*.25,h+1.9,-l*.2),(.6,1.6,.6),'brick',.03)
    p.box((0,1.15,l/2+.02),(1.0,2.1,.1),'wood2',.02); p.box((0,.1,l/2+.6),(1.8,.24,1.1),'conc',.02)
    for y in([1.8,4.5] if two else [1.8]):
        for x in(-w*.3,w*.3): win(p,x,y,l/2,'z',.95,1.15); win(p,x,y,-l/2,'z',.95,1.15)
        for z in(-l*.25,l*.25): win(p,w/2,y,z,'x',.95,1.15); win(p,-w/2,y,z,'x',.95,1.15)
    if two:
        p.box((0,3.05,l/2+.7),(w*.8,.14,1.4),'conc',.02)
        for k in range(9): p.box((-w*.38+k*w*.095,3.55,l/2+1.35),(.05,.9,.05),'wood2',0)
        p.box((0,4.0,l/2+1.35),(w*.8,.07,.09),'wood2',.01)
p=part('cami'); p.box((0,2.6,0),(10,5.2,10),'plasterW',0,sub=2.5); p.box((0,5.3,0),(10.5,.25,10.5),'conc',.05); p.lathe([(5.4,4.1),(6.1,4.1)],'plasterW',28,'y')
p.lathe([(6.1,4.2)]+[(6.1+math.sin(a/10*math.pi/2)*3.6,math.cos(a/10*math.pi/2)*4.1+.001) for a in range(11)],'lead',28,'y'); p.rod((0,9.6,0),(0,10.7,0),.05,'yellow',6)
for x in(-3,0,3):
    for z in(5.02,-5.02): p.box((x,2.6,z),(1.0,2.2,.08),'winglass',0) if (x or z<0) else p.box((0,1.4,z),(1.6,2.8,.1),'wood2',.03)
    for q in(5.02,-5.02): p.box((q,2.6,x),(.08,2.2,1.0),'winglass',0)
p.box((6,1.8,4),(2.2,3.6,2.2),'plasterW',.05); p.lathe([(3.6,.95),(4.2,.75),(14,.7),(14.1,1.2),(14.9,1.25),(14.9,1.1),(14.2,1.1),(14.2,.6),(17,.58),(17,.75),(20.5,.03),(21.2,.03)],'plasterW',16,'y',(6,0,4)); p.lathe([(17.0,.78),(20.6,.02)],'lead',16,'y',(6,0,4))
p=part('dukkan'); p.box((0,1.8,0),(9,3.6,7),'plasterY',0,sub=2); p.box((0,3.75,0),(9.5,.3,7.5),'conc',.04); p.box((0,1.5,3.52),(6,2.2,.08),'winglass',0); p.box((-3.8,1.15,3.52),(1.0,2.2,.1),'wood2',.02); p.box((0,3.1,3.6),(8.4,.6,.1),'signG',.02); p.box((0,3.1,3.67),(5.5,.22,.02),'white',0)
for i in range(9): x=-4+i*1.0; p.slab([(x-.5,2.75,3.55),(x+.5,2.75,3.55),(x+.5,2.3,5.0),(x-.5,2.3,5.0)],.04,'red' if i%2 else 'white')
for x in(-2,-.6,.8,2.2): p.box((x,.35,4.3),(1.1,.5,.7),'wood',.02); p.rockify if 0 else p.box((x,.62,4.3),(.95,.12,.55),rnd.choice(['red','yellow','orange','signG']),.05)
p=part('insaat')
for f in range(4):
    if f: p.box((0,f*3.3-.12,0),(16,.26,12),'conc',.03,sub=4)
    if f<3 or 1:
        for x in(-7.6,-2.6,2.6,7.6):
            for z in(-5.6,0,5.6):
                hh=3.05 if f<3 else rnd.choice([.9,3.05,2]); p.box((x,f*3.3+hh/2,z),(.45,hh,.45),'conc',.03)
                if f==3:
                    for a in(-.13,.13): p.rod((x+a,f*3.3+hh,z+a),(x+a,f*3.3+hh+.9,z+a),.018,'rust',4); 
for f in range(2): p.box((0,f*3.3+1.55,-5.7),(15,3.0,.2),'brick',0,sub=4); p.box((-7.7,f*3.3+1.55,-2.8),(.2,3.0,5.2),'brick',0)
for x in range(-8,9,2):
    for z in(6.5,7.5): p.rod((x,0,z),(x,10.8,z),.03,'steel',5)
for y in(2.1,4.2,6.3,8.4,10.5):
    p.box((0,y,7.0),(16.2,.05,.95),'wood',0)
    for z in(6.5,7.5): p.rod((-8.2,y+.9,z),(8.2,y+.9,z),.025,'steel',5)
p=part('vinc')
def lattice(p,a,b,w,n,mat):
    a,b=Vector(a),Vector(b); d=(b-a); up=Vector((0,1,0)) if abs(d.normalized().y)<.9 else Vector((1,0,0)); s=d.cross(up).normalized()*w/2; t=d.cross(s).normalized()*w/2; c=[s+t,s-t,-s-t,-s+t]
    for q in c: p.rod(a+q,b+q,.07,mat,5)
    for i in range(n):
        for k in range(4): A=a+d*(i/n)+c[k]; B=a+d*((i+1)/n)+c[(k+1)%4]; p.rod(A,B,.035,mat,4,cap=False)
lattice(p,(0,.6,0),(0,28,0),1.6,16,'yellow'); p.box((0,.3,0),(5,.6,5),'conc',.05)
q=part('vinc_kol',(0,28.4,0),'vinc'); q.box((0,.2,0),(2,1.0,2),'yellow',.05); q.box((1.3,.6,1.2),(1.1,1.6,1.4),'white',.05); q.box((1.3,.8,1.92),(.9,1.0,.04),'winglass',0)
lattice(q,(0,1.4,0),(0,1.4,32),1.1,20,'yellow'); lattice(q,(0,1.4,0),(0,1.4,-11),1.1,7,'yellow'); q.box((0,.6,-10),(1.8,2.2,1.6),'concD',.05); q.rod((0,1.4,0),(0,6.5,0),.25,'yellow',6); q.rod((0,6.5,0),(0,2,22),.03,'black',4); q.rod((0,6.5,0),(0,2,-10),.03,'black',4)
q.rod((0,.8,18),(0,-12,18),.025,'black',4); q.box((0,-12.3,18),(.4,.6,.3),'yellow',.04); q.box((0,.75,18),(1.2,.25,1.2),'black',.03)
p=part('hizar'); W,L,H=16,9,4.5
for x in(-7.6,-2.6,2.6,7.6):
    for z in(-4.2,4.2): p.box((x,H/2,z),(.3,H,.3),'wood2',.02)
for s in(-1,1): a=[(-8.6,H+1.8,0),(8.6,H+1.8,0),(8.6,H-.2,s*5.4),(-8.6,H-.2,s*5.4)]; p.slab(a if s<0 else a[::-1],.12,'rust')
p.box((0,H/2,-4.4),(16,H,.12),'wood',0,sub=3); p.box((0,.5,0),(12,.2,.9),'steel',.02); p.box((0,.25,0),(11.5,.4,.6),'frame',.02); p.lathe([(-.01,.75),(.01,.75),(.01,.001),(-.01,.001),(-.01,.75)],'chrome',28,'x' if 0 else 'z',(0,.75,0)); p.rod((-3.5,.85,0),(-.4,.85,0),.26,'bark',12); p.box((3.2,.68,0),(3.5,.1,.5),'woodraw',.01); p.box((.0,.9,-1.2),(1.2,1.6,.9),'corrG',.04)
p=part('tomruk')
for y in range(4):
    for i in range(6-y): z=(i-(5-y)/2)*.74; r=u(.3,.36); p.rod((-3.2+u(-.2,.2),.36+y*.63,z),(3.2+u(-.2,.2),.36+y*.63,z),r,'bark',12,r*.88,cap=False); p.rod((-3.42,.36+y*.63,z),(-3.40,.36+y*.63,z),r*.0+.001,'endgrain',12); 
for y in range(4):
    for i in range(6-y): z=(i-(5-y)/2)*.74; p.rod((-3.2,.36+y*.63,z),(3.2,.36+y*.63,z),.28,'endgrain',12)
p=part('kirici')
for x in(-1.8,1.8):
    for z in(-1.5,1.5): p.box((x,2,z),(.3,4,.3),'frame',.02)
p.box((0,4.4,0),(4.2,1.2,3.6),'yellow',.05); p.prism([(-2.4,6.6),(2.4,6.6),(1.5,5),(-1.5,5)],-2.4,2.4,'rust'); p.box((0,3.2,0),(2,1.6,2),'corr',.03)
a,b=Vector((0,2.2,1)),Vector((0,6.4,12)); p.xf=Matrix.Identity(4)
for s in(-.45,.45): p.rod(a+Vector((s,0,0)),b+Vector((s,0,0)),.08,'yellow',6)
p.slab([(.4,2.3,1),(-.4,2.3,1),(-.4,6.5,12),(.4,6.5,12)],.06,'black'); 
for s in(-.6,.6): p.rod((s*1.6,0,9),(s,5.1,9),.08,'frame',6)
p=part('kulube'); p.box((0,1.4,0),(3.4,2.8,2.8),'corrG',0,sub=1.5); p.box((0,2.9,.2),(3.9,.12,3.6),'rust',.02); p.box((.8,1.05,1.42),(.9,2.0,.06),'wood2',.02); win(p,-.7,1.6,1.4,'z',.9,.8)
p=part('kopru'); L=40; W=7
for i in range(66): p.box((0,.0,-L/2+.3+i*.606),(W,.14,.56),'wood' if i%3 else 'wood2',.01)
for s in(-1,1):
    p.box((s*2.6,-.45,0),(.4,.8,L),'rust',.02,sub=6); p.box((s*3.45,.2,0),(.25,.28,L),'wood2',.02,sub=6)
    for i in range(14): p.box((s*3.45,.7,-L/2+1+i*2.92),(.14,1.1,.14),'wood2',.01)
    p.box((s*3.45,1.2,0),(.1,.16,L),'wood',.01,sub=6); p.box((s*3.45,.75,0),(.07,.14,L),'wood',.01,sub=6)
for z in(-9,9):
    for x in(-2.4,2.4): p.rod((x,-7,z),(x,-.8,z),.35,'conc',12)
    p.box((0,-1.05,z),(6,.5,.9),'conc',.05)
p=part('tabela'); 
for x in(-.9,.9): p.rod((x,0,0),(x,2.9,0),.05,'steel',8)
p.box((0,2.3,.06),(2.5,1.2,.05),'signG',.03); p.box((0,2.3,.05),(2.6,1.3,.03),'white',.03)
p=part('uyari'); p.rod((0,0,0),(0,2.3,0),.04,'steel',8); p.prism([(.03,1.75),(.05,1.75),(.05,2.55),(.03,2.55)],-.02,.02,'steel'); 
p.add([(-.5,1.8,.05),(.5,1.8,.05),(0,2.66,.05)],[[0,1,2],[2,1,0]],'red'); p.add([(-.36,1.88,.056),(.36,1.88,.056),(0,2.5,.056)],[[0,1,2]],'white'); p.box((0,2.1,.06),(.06,.26,.004),'black',0); p.box((0,1.94,.06),(.06,.05,.004),'black',0)
p=part('traktor')
p.prism([(-.4,.75),(-.4,1.3),(1.5,1.25),(1.65,1.1),(1.65,.75)],-.3,.3,'red',.04); p.box((0,.8,-.7),(.6,.5,1.0),'frame',.04); p.box((0,1.25,-.85),(.5,.12,.45),'seat',.04); p.box((0,1.5,-1.08),(.48,.4,.08),'seat',.03); p.rod((.2,1.3,1.0),(.2,2.1,1.0),.04,'black',8); p.rod((0,1.2,-.2),(0,1.55,-.4),.02,'black',6)
for s in(-1,1):
    p.lathe([(-.18,.4),(-.2,.7),(-.12,.76),(.12,.76),(.2,.7),(.18,.4),(0,.38),(0,.001)],'rubber',22,'x',(s*.72,.76,-.8)); p.lathe([(-.03,.42),(.02,.4),(.03,.001)],'yellow',18,'x',(s*.86,.76,-.8)); p.lathe([(-.1,.22),(-.11,.36),(.11,.36),(.1,.22),(0,.2),(0,.001)],'rubber',18,'x',(s*.6,.38,1.2)); p.box((s*.68,1.55,-.85),(.4,.05,1.0),'red',.02)
# ağaç gövdeleri ve yaprak kartları (uv = doku koordinatı)
import numpy as np
LEAF=[]
def leafpart(name,cards):
    p=part(name); p.leaf=[]
    for q,uv in cards: p.quad(q,'signG'); p.leaf.append(uv)
def pine(name,h,r,n,seed):
    g=random.Random(seed); t=part(name+'_govde'); t.rod((0,-.5,0),(0,h*.55,0),h*.022,'bark',8,h*.013); t.rod((0,h*.55,0),(0,h*.97,0),h*.013,'bark',6,.01); C=[]
    for i in range(n):
        k=i/(n-1); y=h*(.16+.8*k); L=r*(1-k)**.8*g.uniform(.85,1.1)+.25; m=7 if k<.35 else 6 if k<.7 else 4
        for j in range(m):
            a=(j+g.random()*.5+i*.37)/m*math.tau; d=Vector((math.cos(a),-.32+.35*k,math.sin(a))).normalized(); s=Vector((-math.sin(a),0,math.cos(a))).normalized()
            w=L*.5; o=Vector((0,y,0)); e=o+d*L; b=Vector((0,-.10*L,0))
            C.append(([o-s*w*.55,o+s*w*.55,e+s*w+b,e-s*w+b],[(0,0),(1,0),(1,1),(0,1)]))
            u=Vector((0,1,0)); C.append(([o-u*w*.4,o+u*w*.4,e+u*w*.55+b,e-u*w*.8+b],[(.1,0),(.9,0),(.9,1),(.1,1)]))
    leafpart(name+'_yaprak',C)
pine('cam0',13,3.0,17,1); pine('cam1',9.5,2.5,14,2)
def broad(name,h,seed):
    g=random.Random(seed); t=part(name+'_govde'); t.rod((0,-.4,0),(.1,h*.45,0),.26,'bark',8,.16); C=[]
    for i in range(6):
        a=i/6*math.tau+g.random(); e=Vector((math.cos(a)*h*.24,h*g.uniform(.55,.85),math.sin(a)*h*.24)); t.rod((.1,h*.42,0),e,.1,'bark',5,.03)
        for j in range(9):
            c=e+Vector((g.uniform(-1,1),g.uniform(-.6,.8),g.uniform(-1,1)))*h*.12; q=Quaternion((g.random()-.5,g.random()-.5,g.random()-.5,g.random()-.5)).normalized(); S=h*.15
            C.append(([c+q@Vector(v)*S for v in((-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0))],[(0,0),(1,0),(1,1),(0,1)]))
    leafpart(name+'_yaprak2',C)
broad('mese',8,5); broad('cali',2.2,8)
reset()
for p in P:
    if p.parent: continue
    g=[p]+[q for q in P if q.parent==p.name]; leaf=hasattr(p,'leaf')
    big=p.name in('ambar','garaj','ofis','cami','insaat','hizar','dukkan','kopru') or p.name.startswith('ev')
    o=build(g,do_ao=not leaf and not p.name.startswith('vinc'),ground=p.name!='kopru')
    if leaf:
        me=o[p.name].data; me.uv_layers[0].data.foreach_set('uv',[c for q in p.leaf for v in q for c in v])
        # yaprakta tepe karartması: içeride koyu (AO)
        H=max(v.co.z for v in me.vertices); col=[]
        R=max(math.hypot(v.co.x,v.co.y) for v in me.vertices)
        for l in me.loops: c=me.vertices[l.vertex_index].co; q=.35+.65*min(1,math.hypot(c.x,c.y)/R*1.6)*(.6+.4*c.z/H); col+=[q,q,q,1]
        me.color_attributes[0].data.foreach_set('color',col)
export(sys.argv[-1])
