# On iki dağ evi + köy eşyaları (koy_kit ile). Her fonksiyon: f(g) -> bilgi sözlüğü (kutu çarpışmaları, baca, pencere sayısı)
# kutu: [x,z,yarım en,yarım boy] ; baca: [x,y,z] duman çıkışı
from koy_kit import *
A1=(.86,.74,.62); A2=(.62,.55,.49); A3=(.98,.93,.86); GRI=(.80,.80,.80)
def bosluk(L): return [(x-w/2,x+w/2,y-h/2,y+h/2) for x,y,w,h in L]
# 1: kütük dağ evi: verandalı, taş bacalı (örnek görseldeki ev)
def kutuk(g):
    W,D,Y,H=4.0,3.1,.55,2.75; g.temel(-W,W,-D,D,Y,'TS'); 
    P={0:[(-2.35,1.55,1.05,1.05),(2.35,1.55,1.05,1.05)],1:[(-1.0,1.55,.9,1.0),(1.3,1.55,.9,1.0)],2:[(0,1.6,.9,.8)],3:[(1.2,1.55,.9,1.0)]}; kap=(0,.0,1.0,2.05)
    def f(i,w):
        b=bosluk([(x,Y+y,a,h) for x,y,a,h in P[i]])+([(-.5,.5,Y,Y+2.05)] if i==0 else []); g.kutukduvar(-w/2,w/2,Y,Y+H,b,kay=i%2,t=(.98,.80,.63))
        if i in(1,3): g.duvar(-w/2,w/2,Y+H,Y+H+.001,'DT',ust=(1.75,D+.12),z=.0,t=(.9,.75,.6)); 
        if i in(1,3): g.pencere(0,Y+H+.62,.62,.62,z=.03)
        for x,y,a,h in P[i]: g.pencere(x,Y+y,a,h,z=.1,kep=(.52,.36,.24) if i==0 else None,der=.12)
        if i==0: g.kapi(0,Y,1.0,2.05,z=.1,ren=(.75,.52,.34))
    g.yuzler(-W,W,-D,D,f); g.cati(-W,W,D,1.75,Y+H,'HC',(.80,.74,.68),sacak=.6,yan=.55,cok=.06)
    # veranda
    vz=D+1.9; n=22 if g.L==0 else 1
    for i in range(n): g.tahta((0+(-W+W*2*(i+.5)/n),Y-.03,D+1.0),(W*2/n-.012,.05,1.95),(.80,.68,.56))
    g.box((0,Y-.15,vz-.03),(W*2,.17,.09),'RW',A2)
    for x in(-W+.1,-1.05,1.05,W-.1): g.cyl((x,-1.6,vz-.1),(x,Y+2.45,vz-.1),.095,.085,8,t=A1); g.L==0 and [g.cyl((x,Y+1.95,vz-.1),(x+q*.5,Y+2.42,vz-.1),.05,n=6,t=A1) for q in(-1,1) if abs(x+q*.5)<W]
    g.cyl((-W-.3,Y+2.52,vz-.1),(W+.3,Y+2.52,vz-.1),.1,n=8,t=A1,uc='UC')
    for a,b in((-W+.1,-1.05),(1.05,W-.1)): g.korkuluk((a,vz-.1),(b,vz-.1),Y,t=A1,cap=True)
    for x in(-W+.1,W-.1): g.korkuluk((x,D+.15),(x,vz-.1),Y,t=A1,cap=True)
    e=1.75/D; a=V(0,Y+H+.05-.0,D+.0); 
    with g.at(tr(0,Y+H-.05,D-.05),rx(math.atan2(.42,2.5))): g.box((0,.03,1.28),(W*2+.9,.07,2.65),'HC',(.80,.74,.68)); g.box((0,-.02,1.28),(W*2+.8,.03,2.55),'KT',A2); g.box((0,0,2.62),(W*2+.95,.16,.04),'RW',A2)
    g.merdiven(0,vz-.05,1.5,Y+.02,t=A1); g.baca(W+.42,-.6,.95,.85,-2.2,Y+H+2.5,'TS',(.92,.9,.88)); g.box((W+.5,1.0,-.6),(1.15,2.9,1.3),'TS',(.92,.9,.88))
    if g.L==0: # veranda eşyası
        g.odun(1.7,0,7,x=-2.7,y=Y,z=D+.45); g.box((2.7,Y+.42,D+.45),(1.6,.06,.4),'RW',A1); [g.box((2.7+q*.7,Y+.2,D+.45),(.08,.4,.36),'RW',A2) for q in(-1,1)]
    return dict(kutu=[[0,0,W+.25,D+.25],[0,D+1,W,1]],baca=[[W+.42,Y+H+2.95,-.6]],on=vz)
# 2: taş temelli yayla evi: alt taş, üst yatay tahta, hartama çatı
def yayla(g):
    W,D,Y,H=3.9,3.3,1.55,2.55; g.temel(-W,W,-D,D,Y,'TE',tas=.12)
    P={0:[(-2.4,1.4,.95,1.15),(-.6,1.4,.95,1.15),(2.5,1.4,.95,1.15)],1:[(-1.4,1.4,.9,1.1),(1.4,1.4,.9,1.1)],2:[(-1.6,1.4,.8,.9),(1.6,1.4,.8,.9)],3:[(0,1.4,.9,1.1)]}
    def f(i,w):
        b=bosluk([(x,Y+y,a,h) for x,y,a,h in P[i]])+([(.55,1.55,Y,Y+2.05)] if i==0 else []); g.duvar(-w/2,w/2,Y,Y+H,'YT',b,(.92,.80,.70),ust=(1.9,D) if i in(1,3) else None)
        for x in(-w/2+.07,w/2-.07): g.box((x,Y+H/2,.03),(.17,H,.09),'RW',A2)
        g.box((0,Y+.06,.05),(w+.1,.16,.12),'RW',A2)
        for x,y,a,h in P[i]: g.pencere(x,Y+y,a,h,z=.03,ren=(.93,.90,.84),kep=(.33,.45,.42) if i in(0,) else None)
        if i==0: g.kapi(1.05,Y,1.0,2.05,z=.03,ren=(.55,.38,.26),cam=True)
        if i in(1,3): g.pencere(0,Y+H+.65,.55,.6,z=.03,ren=(.93,.9,.84),pan=(2,1))
    g.yuzler(-W,W,-D,D,f); g.cati(-W,W,D,1.9,Y+H,'HC',(.95,.92,.90),sacak=.75,yan=.6,cok=.08)
    # yan merdivenli taş sahanlık
    g.box((1.1,Y/2-.9,D+.75),(2.1,Y+1.8,1.5),'TE',yuz='xXyYzZ'); g.box((1.1,Y+.02,D+.78),(2.25,.09,1.6),'TY',(1.2,1.2,1.15))
    for i in range(7): h=Y*(7-i)/7.5; g.box((2.15+.32*(i+.5),h/2-.9,D+.7),(.34,h+1.8,1.25),'TE'); 
    g.korkuluk((.1,D+1.45),(2.15,D+1.45),Y+.06,t=A1); g.korkuluk((.1,D+.1),(.1,D+1.45),Y+.06,t=A1)
    for x in(.15,2.05): g.cyl((x,Y,D+1.4),(x,Y+2.35,D+1.4),.07,n=7,t=A1)
    with g.at(tr(1.1,Y+2.6,D-.1),rx(.24)): g.box((0,0,.85),(2.6,.07,1.85),'HC',(.95,.92,.90)); g.box((0,-.06,.85),(2.5,.03,1.75),'KT',A2)
    g.baca(-1.9,-1.0,.62,.62,Y+H,Y+H+2.35,'TE'); 
    if g.L==0:
        g.odun(2.6,0,9,x=-2.3,y=0,z=D+.42); g.box((-2.3,1.32,D+.5),(2.9,.05,.75),'SC',(.9,.85,.8))
        # bodrum kapısı
        with g.at(tr(-W-.13,0,.6),ry(-PI/2)): g.kapi(0,.0,1.05,1.3,z=0,ren=(.6,.55,.5))
    return dict(kutu=[[0,0,W+.2,D+.2],[1.1,D+.75,1.1,.8],[3.2,D+.7,1.2,.7]],baca=[[-1.9,Y+H+2.8,-1.0]],on=D+1.6)
# 3: iki katlı ahşap köy evi, kiremit çatı, üstte sofa balkonu
def ikikat(g):
    W,D,Y,H=4.6,3.7,.5,5.3; g.temel(-W,W,-D,D,Y,'TS'); h1=2.65
    P={0:[(-3.3,1.4),(-1.6,1.4),(3.2,1.4),(-3.3,4.1),(3.3,4.1)],1:[(-2.1,1.4),(0,1.4),(2.1,1.4),(-2.1,4.1),(0,4.1),(2.1,4.1)],2:[(-3,1.4),(3,1.4),(-3,4.1),(0,4.1),(3,4.1)],3:[(-2.1,1.4),(2.1,1.4),(-2.1,4.1),(0,4.1),(2.1,4.1)]}
    def f(i,w):
        b=bosluk([(x,Y+y,.95,1.25) for x,y in P[i]])+([(-.2,.95,Y,Y+2.15),(-1.4,1.5,Y+h1+.02,Y+h1+2.3)] if i==0 else [])
        g.duvar(-w/2,w/2,Y,Y+h1,'SV' if i!=0 else 'SV',b,(.98,.94,.86)); g.duvar(-w/2,w/2,Y+h1,Y+H,'DT',b,(1.0,.80,.62),ust=(1.75,D) if i in(1,3) else None)
        g.box((0,Y+h1,.05),(w+.16,.22,.16),'RW',A2)
        for x in(-w/2+.08,w/2-.08): g.box((x,Y+H/2,.03),(.18,H,.09),'RW',A2)
        if i!=0 and g.L==0:
            for x in np.arange(-w/2+1.15,w/2-.5,2.1): g.box((x,Y+h1/2,.012),(.13,h1,.05),'RW',A2)
        for x,y in P[i]: g.pencere(x,Y+y,.95,1.25,z=.03,ren=(.95,.93,.88),pan=(2,3),kep=(.50,.30,.18) if y>3 and i in(0,2) else None)
        if i==0: g.kapi(.38,Y,1.12,2.12,z=.03,ren=(.48,.30,.19),cam=True)
    g.yuzler(-W,W,-D,D,f); g.cati(-W,W,D,1.75,Y+H,'KR',(1,.92,.86),sacak=.7,yan=.55,cok=.04)
    # içeri çekik sofa + balkon
    y=Y+h1; g.quad((-1.4,y,D-1.3),(1.5,y,D-1.3),(1.5,y+2.3,D-1.3),(-1.4,y+2.3,D-1.3),'DT',(.75,.6,.46)); g.quad((-1.4,y+.03,D),(1.5,y+.03,D),(1.5,y+.03,D-1.3),(-1.4,y+.03,D-1.3),'AT',A2); g.quad((-1.4,y,D),(-1.4,y,D-1.3),(-1.4,y+2.3,D-1.3),(-1.4,y+2.3,D),'DT',(.75,.6,.46)); g.quad((1.5,y,D-1.3),(1.5,y,D),(1.5,y+2.3,D),(1.5,y+2.3,D-1.3),'DT',(.75,.6,.46)); g.quad((-1.4,y+2.3,D-1.3),(1.5,y+2.3,D-1.3),(1.5,y+2.3,D),(-1.4,y+2.3,D),'KT',A2)
    with g.at(tr(0,0,D-1.3)): g.kapi(-.5,y,.95,1.95,z=.03,ren=(.5,.33,.21)); g.pencere(.75,y+1.25,.8,1.0,z=.03,ren=(.95,.93,.88))
    n=14 if g.L==0 else 1; [g.tahta((-1.6+3.3*(i+.5)/n,y-.04,D+.55),(3.3/n-.01,.05,1.15),A1) for i in range(n)]
    for x in(-1.55,1.65): g.cyl((x,y-.05,D+1.05),(x,y-.95,D+.05),.07,n=6,t=A2); g.cyl((x,y,D+1.05),(x,y+2.4,D+1.05),.065,n=7,t=A1)
    g.korkuluk((-1.55,D+1.05),(1.65,D+1.05),y,t=(.85,.68,.5)); g.korkuluk((-1.55,D+.05),(-1.55,D+1.05),y,t=(.85,.68,.5)); g.korkuluk((1.65,D+.05),(1.65,D+1.05),y,t=(.85,.68,.5))
    g.merdiven(.38,D+.05,1.7,Y,k='TS'); g.baca(2.2,-1.2,.7,.7,Y+H,Y+H+2.2,'TS'); g.baca(-3.0,.9,.55,.55,Y+H,Y+H+1.9,'TS')
    return dict(kutu=[[0,0,W+.2,D+.2]],baca=[[2.2,Y+H+2.65,-1.2]],on=D+1.2)
# 4: küçük orman kulübesi: dik çatı
def kulube(g):
    W,D,Y,H=2.1,2.3,.35,1.95; g.temel(-W,W,-D,D,Y,'TY')
    with g.at(ry(PI/2)):   # alın önde
        def f(i,w):
            j={1:'on',3:'arka',0:'yan',2:'yan'}[i]; P=[(1.05,1.15,.7,.85)] if j=='on' else [(0,1.15,.7,.8)]; b=bosluk([(x,Y+y,a,h) for x,y,a,h in P])+([(-1.1,-.2,Y,Y+1.85)] if j=='on' else [])
            g.duvar(-w/2,w/2,Y,Y+H,'KT',b,(.95,.86,.78),ust=(2.1,W) if j in('on','arka') else None)
            for x in(-w/2+.05,w/2-.05): g.box((x,Y+H/2,.03),(.14,H,.08),'RW',A2)
            for x,y,a,h in P: g.pencere(x,Y+y,a,h,z=.03,ren=A1,kep=(.42,.30,.2) if j=='on' else None)
            if j=='on': g.kapi(-.65,Y,.9,1.85,z=.03,ren=(.62,.45,.32)); g.pencere(0,Y+H+.75,.45,.5,z=.03,pan=(2,1))
        g.yuzler(-D,D,-W,W,f); g.cati(-D,D,W,2.1,Y+H,'HC',(.62,.60,.55),sacak=.45,yan=.45,cok=.03)
    g.box((-.65,.1,D+.45),(1.5,.24,.8),'TS'); g.soba(-.9,Y+H+1.3,-.8,1.5)
    if g.L==0:
        with g.at(tr(W+.36,0,0),ry(PI/2)): g.odun(2.6,0,8,r=.07)
        with g.at(tr(W+.45,1.28,0),rz(-.18)): g.box((0,0,0),(.85,.04,3.1),'SC',(.9,.85,.8))
        with g.at(tr(-W-.14,0,.8),rx(0),rz(-.12)): [g.cyl((0,0,q),(0,2.6,q),.03,n=5,t=A1) for q in(-.2,.2)]; [g.cyl((0,.3+i*.32,-.2),(0,.3+i*.32,.2),.018,n=5,t=A1) for i in range(7)]
    return dict(kutu=[[0,0,W+.15,D+.15]],baca=[[-.9,Y+H+3.0,-.8]],on=D+.9)
# 5: terk edilmiş, yıpranmış ev: delik çatı, düşmüş tahtalar, çakılmış pencere
def terk(g):
    W,D,Y,H=3.7,3.0,.5,2.6; g.temel(-W,W,-D,D,Y,'TY'); r=g.r; gr=(.86,.84,.82)
    P={0:[(-2.2,1.35,.95,1.1),(2.2,1.35,.95,1.1)],1:[(-1.3,1.35,.85,1.0),(1.3,1.35,.85,1.0)],2:[(0,1.35,.9,.9)],3:[(0,1.35,.9,1.0)]}
    def f(i,w):
        b=bosluk([(x,Y+y,a,h) for x,y,a,h in P[i]])+([(-.5,.5,Y,Y+2.0)] if i==0 else []); g.duvar(-w/2,w/2,Y,Y+H,'BY',b,(.05,.045,.04),z=-.06,ust=(1.75,D-.1) if i in(1,3) else None)
        if g.L==0:   # tek tek dikey tahtalar; bazıları eksik, eğik, kısa
            n=int(w/.2)
            for q in range(n):
                x=-w/2+w*(q+.5)/n; top=H+(1.75*(1-abs(x)/D) if i in(1,3) else 0); 
                if r.random()<.055: continue
                parca=[(0,top)]
                for a,e,c,d in b:
                    if a-.05<x<e+.05: parca=[p for u0,u1 in parca for p in((u0,min(u1,c-Y)),(max(u0,d-Y),u1)) if p[1]-p[0]>.15]
                for u0,u1 in parca:
                    if r.random()<.05: u0+=r.uniform(.2,.7)
                    if u1-u0<.2: continue
                    with g.at(tr(x,Y+(u0+u1)/2,r.uniform(0,.02)),rz(r.uniform(-.012,.012) if r.random()<.9 else r.uniform(-.1,.1))): v=r.uniform(.6,1.15); g.box((0,0,0),(w/n-.012,u1-u0,.028),'RW',tuple(c*v for c in gr),yuz='xXyYZ')
        else: g.duvar(-w/2,w/2,Y,Y+H,'GT',b,gr,ust=(1.75,D) if i in(1,3) else None)
        for q,(x,y,a,h) in enumerate(P[i]): g.pencere(x,Y+y,a,h,z=.03,ren=(.7,.68,.65),kapali=(q+i)%3!=1)
        if i==0: g.kapi(0,Y,1.0,2.0,z=.03,ren=(.62,.58,.54),ces=(.7,.68,.65),acik=.75)
    g.yuzler(-W,W,-D,D,f); dl={(1,2,1),(1,3,1),(1,3,2),(1,7,3),(-1,5,0),(-1,6,1),(-1,6,0),(1,2,2)} if g.L==0 else {(1,1,0)} if g.L==1 else ()
    g.cati(-W,W,D,1.75,Y+H,'HC',(.66,.68,.60),sacak=.5,yan=.4,cok=.26,delik=dl,ah=(.5,.48,.45)); g.baca(1.6,-.6,.6,.6,Y+H-1,Y+H+1.75,'TY',sap=False)
    if g.L==0:
        for i in range(9):
            with g.at(tr(r.uniform(-W-1,W+1),.03+.03*i%.1,D+r.uniform(.4,1.8)),ry(r.uniform(0,PI)),rz(r.uniform(-.05,.05))): g.tahta((0,0,0),(r.uniform(.9,2.2),.03,.17),gr,e=.3)
        with g.at(tr(-W-.5,.9,.4),rz(.5)): [g.tahta((0,0,q*.22),(.03,2.3,.2),gr,e=.3) for q in range(-2,3)]
    g.box((0,.1,D+.4),(1.6,.3,.8),'TY')
    return dict(kutu=[[0,0,W+.2,D+.2]],baca=[],on=D+.9,terk=1)
# 6: çiftlik evi: sıvalı taş alt, ahşap üst yarım kat, yosunlu kiremit, camlı sundurma
def ciftlik(g):
    W,D,Y,H=5.2,3.5,.45,3.3; g.temel(-W,W,-D,D,Y,'TE')
    P={0:[(-4.0,1.45,1.0,1.2),(-2.3,1.45,1.0,1.2),(2.4,1.45,1.0,1.2),(4.1,1.45,1.0,1.2)],1:[(-1.7,1.45,1.0,1.2),(1.7,1.45,1.0,1.2)],2:[(-3.4,1.45,.9,1.0),(0,1.45,.9,1.0),(3.4,1.45,.9,1.0)],3:[(0,1.45,1.0,1.2)]}
    def f(i,w):
        b=bosluk([(x,Y+y,a,h) for x,y,a,h in P[i]])+([(-.55,.55,Y,Y+2.1)] if i==0 else []); g.duvar(-w/2,w/2,Y,Y+H,'SV',b,(1.05,1.02,.96)); 
        if i in(1,3): g.duvar(-w/2,w/2,Y+H,Y+H+.001,'DT',ust=(2.2,D),z=.05,t=(.95,.78,.62)); g.pencere(-.8,Y+H+.7,.7,.85,z=.08,ren=(.9,.87,.8)); g.pencere(.8,Y+H+.7,.7,.85,z=.08,ren=(.9,.87,.8)); g.box((0,Y+H,.08),(w+.1,.18,.14),'RW',A2)
        if g.L==0:   # köşe taşları
            for x in(-w/2,w/2):
                for q in range(9): g.box((x+(-.12 if x>0 else .12)*(1+q%2*.5),Y+.18+q*.36,.0),(.3+q%2*.18,.3,.07),'TS',(1.05,1.03,1),yuz='xXyYZ')
        for x,y,a,h in P[i]: g.pencere(x,Y+y,a,h,z=.02,ren=(.93,.92,.88),pan=(2,3),kep=(.27,.38,.30) if i in(0,1) else None)
        if i==0: g.kapi(0,Y,1.1,2.1,z=.02,ren=(.35,.42,.33),cam=True)
    g.yuzler(-W,W,-D,D,f); g.cati(-W,W,D,2.2,Y+H,'KY',(1,1,1),sacak=.65,yan=.5,cok=.07)
    for x in(-1.6,1.6): g.cyl((x,-1.2,D+1.7),(x,Y+2.45,D+1.7),.085,n=8,t=A1); g.cyl((x,Y+2.0,D+1.7),(x*.62,Y+2.45,D+1.7),.05,n=6,t=A1)
    g.box((0,Y/2-.6,D+.95),(3.6,Y+1.2,1.75),'TE'); g.box((0,Y+.01,D+.95),(3.7,.06,1.85),'TS',(1.1,1.08,1.05)); g.box((0,Y+2.52,D+1.7),(3.7,.14,.12),'RW',A1); g.merdiven(0,D+1.85,1.6,Y,k='TS')
    with g.at(tr(0,Y+2.95,D-.05),rx(.21)): g.box((0,0,.98),(4.0,.09,2.1),'KY'); g.box((0,-.08,.98),(3.9,.04,2.0),'KT',A2)
    g.baca(-2.6,-.8,.75,.75,Y+H+.5,Y+H+2.9,'TS'); g.baca(3.2,.6,.6,.6,Y+H+.5,Y+H+2.6,'TS')
    if g.L==0:
        for x in(-3.2,3.3):   # pencere önü çiçekliği
            g.box((x,.28,D+.4),(1.9,.4,.45),'RW',A2)
    return dict(kutu=[[0,0,W+.2,D+.2],[0,D+.95,1.8,.9]],baca=[[-2.6,Y+H+3.35,-.8]],on=D+2.6)
# 7: ahşap ahır: açık kapı, saman, teneke çatı, samanlık
def ahir(g):
    W,D,H=4.4,6.0,3.1; g.temel(-W,W,-D,D,.35,'TE'); Y=.35; tm=(.92,.62,.50)
    def f(i,w):
        on=i==0; ar=i==2; b=[(-1.6,1.6,Y,Y+2.95)] if on else [(-1.5,1.5,Y,Y+2.8)] if ar else bosluk([(x,Y+1.9,.8,.55) for x in(-3.8,-1.3,1.3,3.8)])
        g.duvar(-w/2,w/2,Y,Y+H,'DT',b,tm,ust=(2.9,W) if on or ar else None)
        for x in(-w/2+.08,w/2-.08): g.box((x,Y+H/2,.03),(.2,H,.1),'RW',A2)
        g.box((0,Y+H,.05),(w,.2,.12),'RW',A2)
        if not on and not ar:
            for x in(-3.8,-1.3,1.3,3.8): g.pencere(x,Y+1.9,.8,.55,z=.03,ren=A2,pan=(3,1))
            if g.L==0: [g.box((x,Y+H/2,.02),(.12,H,.06),'RW',A2) for x in(-2.55,0,2.55)]
        if on:
            for s in(-1,1):
                with g.at(tr(s*1.6,Y+.05,.06),ry(-s*2.25)):
                    g.box((-s*.79,1.42,0),(1.56,2.8,.05),'DT',(.95,.66,.54))
                    if g.L==0:
                        for y in(.35,1.45,2.55): g.box((-s*.79,y,.04),(1.5,.15,.03),'RW',A1)
                        with g.at(tr(-s*.79,.9,.045),rz(s*.63)): g.box((0,0,0),(1.75,.13,.028),'RW',A1)
            g.quad((-.75,Y+H+.5,.02),(.75,Y+H+.5,.02),(.75,Y+H+1.75,.02),(-.75,Y+H+1.75,.02),'BY',(.05,.045,.04)); g.box((0,Y+H+.42,.08),(1.8,.12,.2),'RW',A1); [g.box((s*.8,Y+H+1.1,.05),(.12,1.4,.1),'RW',A1) for s in(-1,1)]; g.box((0,Y+H+1.8,.05),(1.75,.12,.1),'RW',A1)
            g.box((0,Y+H+2.35,.75),(.14,.16,1.6),'RW',A2)
    g.yuzler(-W,W,-D,D,f)
    with g.at(ry(PI/2)): g.cati(-D,D,W,2.9,Y+H,'SC',(1.0,.92,.86),sacak=.5,yan=.75,cok=.05)
    g.quad((-W,Y+.02,D),(W,Y+.02,D),(W,Y+.02,-D),(-W,Y+.02,-D),'SM',(.75,.7,.6))
    for x in(-1.9,1.9):
        for z in(-3.6,-.6,2.4): g.box((x,Y+H/2,z),(.2,H,.2),'RW',A2)
    g.box((-3.1,Y+.9,-1),(2.2,1.8,7.5),'SM'); g.box((3.0,Y+.55,-2.5),(2.0,1.1,5),'SM'); g.box((0,Y+2.75,-3),(8.4,.1,5.6),'KT',A2)
    return dict(kutu=[[-W,0,.2,D],[W,0,.2,D],[-3,D,1.4,.2],[3,D,1.4,.2],[-3,-D,1.4,.2],[3,-D,1.4,.2],[-3.1,-1,1.1,3.75],[3.0,-2.5,1.0,2.5]],baca=[],on=D+2)
# 8: ormancı kulübesi: yeşil boyalı, kazık üstünde, terası ve tabelası
def ormanci(g):
    W,D,Y,H=3.0,2.4,1.0,2.45; ye=(.78,.86,.78)
    for x in(-W+.2,0,W-.2):
        for z in(-D+.2,0,D-.2,D+1.6): g.cyl((x,-2.2,z),(x,Y-.1,z),.12,n=7 if g.L<2 else 4,t=A2)
    g.box((0,Y-.08,.0),(W*2+.1,.2,D*2+.1),'RW',A2); g.box((0,Y-.12,D+.9),(W*2+.1,.14,1.8),'RW',A2)
    P={0:[(-1.7,1.35,1.1,1.05),(1.9,1.35,.9,1.05)],1:[(0,1.35,1.2,1.05)],2:[(0,1.4,.9,.8)],3:[(0,1.35,1.2,1.05)]}
    def f(i,w):
        b=bosluk([(x,Y+y,a,h) for x,y,a,h in P[i]])+([(-.25,.7,Y,Y+2.0)] if i==0 else []); g.duvar(-w/2,w/2,Y,Y+H,'YB',b,ye,ust=(1.35,D) if i in(1,3) else None)
        for x in(-w/2+.05,w/2-.05): g.box((x,Y+H/2,.03),(.14,H,.08),'RW',A3)
        for x,y,a,h in P[i]: g.pencere(x,Y+y,a,h,z=.03,ren=(1,.98,.93))
        if i==0: g.kapi(.22,Y,.95,2.0,z=.03,ren=(.75,.62,.48),ces=(1,.98,.93),cam=True)
    g.yuzler(-W,W,-D,D,f); g.cati(-W,W,D,1.35,Y+H,'SC',(.55,.62,.52),sacak=.5,yan=.45,cok=.02,on=1.55)
    n=20 if g.L==0 else 1; [g.tahta((-W+2*W*(i+.5)/n,Y+.0,D+.92),(2*W/n-.012,.05,1.78),A1) for i in range(n)]; vz=D+1.72
    for x in(-W+.08,W-.08): g.cyl((x,Y,vz),(x,Y+H-.72,vz),.075,n=7,t=A1)
    g.korkuluk((-W+.08,vz),(-.5,vz),Y,t=A1); g.korkuluk((.95,vz),(W-.08,vz),Y,t=A1); [g.korkuluk((x,D+.1),(x,vz),Y,t=A1) for x in(-W+.08,W-.08)]; g.merdiven(.22,vz,1.35,Y,t=A1); g.soba(1.7,Y+H+.5,-1.0,1.5)
    if g.L==0:
        with g.at(tr(-1.7,Y+2.25,D+.08)): g.box((0,0,0),(1.5,.34,.05),'RW',(.55,.42,.3))
        g.box((-2.0,Y+.42,D+.45),(1.2,.06,.4),'RW',A1); [g.box((-2.0+q*.5,Y+.2,D+.45),(.07,.4,.36),'RW',A2) for q in(-1,1)]
    return dict(kutu=[[0,.0,W+.1,D+.1],[0,D+.9,W,.9]],baca=[[1.7,Y+H+2.2,-1.0]],on=vz+1.2)
# 9: yamaç evi: önde yüksek taş bodrum, boydan boya balkon (arka tarafı yamaca oturur)
def yamac(g):
    W,D,Y,H=4.7,3.4,2.65,2.7; g.temel(-W,W,-D,D,Y,'TE',dip=-3.2,tas=.1)
    with g.at(tr(0,0,D+.1)):
        g.kapi(-2.6,.0,1.5,2.05,z=.02,ren=(.55,.42,.32)); g.pencere(.6,1.35,.7,.6,z=.02,ren=A2); g.pencere(2.9,1.35,.7,.6,z=.02,ren=A2)
    P={0:[(-3.4,1.4),(-1.5,1.4),(2.5,1.4),(3.9,1.4)],1:[(-1.8,1.4),(1.4,1.4)],2:[(-2.6,1.4),(2.6,1.4)],3:[(-1.4,1.4),(1.8,1.4)]}
    def f(i,w):
        b=bosluk([(x,Y+y,.9,1.2) for x,y in P[i]])+([(.0,1.0,Y,Y+2.08)] if i==0 else [])+([(-.5,.5,Y,Y+2.0)] if i==2 else []); g.duvar(-w/2,w/2,Y,Y+H,'KT',b,(1.15,.98,.84),ust=(1.95,D) if i in(1,3) else None)
        for x in(-w/2+.08,w/2-.08): g.box((x,Y+H/2,.03),(.18,H,.09),'RW',A2)
        g.box((0,Y+.05,.05),(w+.1,.18,.13),'RW',A2)
        for x,y in P[i]: g.pencere(x,Y+y,.9,1.2,z=.03,ren=(.96,.94,.9),pan=(2,3),kep=(.62,.36,.2) if i==0 else None)
        if i==0: g.kapi(.5,Y,1.0,2.08,z=.03,ren=(.6,.4,.25),cam=True)
        if i==2: g.kapi(0,Y,1.0,2.0,z=.03,ren=(.55,.38,.26))
        if i in(1,3): g.pencere(0,Y+H+.7,.8,.8,z=.03,ren=(.96,.94,.9))
    g.yuzler(-W,W,-D,D,f); g.cati(-W,W,D,1.95,Y+H,'KR',(.92,.80,.72),sacak=.6,yan=.6,cok=.05,on=1.15)
    n=30 if g.L==0 else 1; [g.tahta((-W+2*W*(i+.5)/n,Y+.0,D+.85),(2*W/n-.012,.06,1.6),A1) for i in range(n)]; vz=D+1.55
    for x in np.linspace(-W+.1,W-.1,5): g.cyl((x,Y-.05,vz),(x,Y+H-.7,vz),.075,n=7,t=A1); g.box((x,Y-.13,D+.85),(.14,.18,1.6),'RW',A2); g.cyl((x,Y-.15,vz-.1),(x,Y-1.25,D+.1),.075,n=6,t=A2)
    g.korkuluk((-W+.1,vz),(W-.1,vz),Y,t=(.92,.74,.55)); [g.korkuluk((x,D+.1),(x,vz),Y,t=(.92,.74,.55)) for x in(-W+.1,W-.1)]
    g.box((0,Y-.35,-D-.65),(2.0,.7,1.3),'TE'); g.baca(2.0,-1.0,.7,.7,Y+H+.3,Y+H+2.6,'TS')
    if g.L==0: g.odun(3.4,0,9,x=1.9,y=0,z=D+.42)
    return dict(kutu=[[0,0,W+.2,D+.2]],baca=[[2.0,Y+H+3.05,-1.0]],on=D+1.8,yamac=1)
# 10: eski kereste deposu: açık sundurma, istifli kalas ve tomruk
def kereste(g):
    W,D,H=6.0,3.4,3.3
    for x in np.linspace(-W,W,5):
        for z,h in((D,H+.0),(-D,H+.0)): g.box((x,h/2-.8,z),(.24,h+1.6,.24),'RW',A2); g.box((x,.12,z),(.5,.5,.5),'TS')
        if g.L==0:
            for s in(-1,1): 
                for z in(D,-D):
                    if abs(x+s*.8)<=W: g.cyl((x,H-.85,z),(x+s*.8,H-.05,z),.06,n=6,t=A2)
        g.box((x,H,0),(.16,.22,D*2+.3),'RW',A2)
    for z in(D,-D): g.box((0,H+.05,z),(W*2+.4,.24,.2),'RW',A2)
    g.duvar(-W,W,.1,H,'GT',(),(.92,.88,.84),z=-D-.1) if 0 else None
    with g.at(tr(0,0,-D-.12)): g.duvar(-W,W,.05,H,'GT',(),(.92,.88,.84)); 
    with g.at(tr(0,0,-D-.13),ry(PI)): g.duvar(-W,W,.05,H,'GT',(),(.92,.88,.84))
    for s in(-1,1):
        with g.at(tr(s*W,0,0),ry(s*PI/2)): g.duvar(-D,D,H,H+.001,'GT',ust=(1.7,D),t=(.92,.88,.84),z=.02); 
        with g.at(tr(s*W,0,0),ry(-s*PI/2)): g.duvar(-D,D,H,H+.001,'GT',ust=(1.7,D),t=(.7,.68,.64),z=.02)
    g.cati(-W,W,D,1.7,H,'SC',(1,.82,.7),sacak=.7,yan=.7,cok=.12)
    # kalas istifleri: aralarında çıta
    def istif(x,z,w,l,m,t):
        for j in range(m):
            y=.12+j*.105; 
            if g.L==0:
                [g.box((x+q*l*.36,y-.045,z),(.06,.03,w),'RW',A2) for q in(-1,0,1)]; n=int(w/.24); [g.tahta((x+g.u(-.08,.08),y,z-w/2+(i+.5)*w/n),(l,.055,w/n-.02),t,e=.16,uc='UC') for i in range(n)]
        if g.L: g.box((x,.12+m*.052,z),(l,m*.105,w),'AT',t)
    istif(-3.7,-.9,1.5,3.7,13,(1.15,.98,.78)); istif(.3,-1.2,1.3,3.7,9,(1.05,.88,.7)); istif(4.0,-.6,1.5,3.2,16,(1.1,.95,.8)); istif(.4,1.6,1.1,3.4,5,(1.2,1.02,.84))
    for j,m in enumerate((5,4,3)):  # önde tomruk yığını
        for i in range(m): z=D+1.5+(i-(m-1)/2)*.48; g.cyl((-4.9+g.u(-.15,.1),.24+j*.42,z),(-.6+g.u(-.15,.2),.24+j*.42,z),.24*g.u(.9,1.05),.2,8 if g.L==0 else 5,'RW',(.62,.50,.40),'UC',seg=2 if g.L==0 else 1)
    return dict(kutu=[[-3.7,-.9,1.9,.8],[.3,-1.2,1.9,.7],[4.0,-.6,1.7,.8],[.4,1.6,1.7,.6],[-2.75,D+1.5,2.2,1.3],[0,-D-.1,W,.2]]+[[x,D,.15,.15] for x in(-6,-3,0,3,6)],baca=[],on=D+3)
# 11: serender: kazıklar üstünde ahşap ambar (Karadeniz)
def serender(g):
    W,D,Y,H=2.3,2.0,2.5,2.0
    for x in(-W+.15,W-.15):
        for z in(-D+.15,D-.15): g.box((x,-.6,z),(.55,1.5,.55),'TS'); g.cyl((x,.1,z),(x,Y-.28,z),.15,.13,8,t=A1); g.cyl((x,Y-.36,z),(x,Y-.28,z),.42,n=12 if g.L==0 else 6,t=A2)   # fare tekeri
    for z in(-D+.15,D-.15): g.box((0,Y-.18,z),(W*2+1.6,.2,.2),'RW',A2)
    n=26 if g.L==0 else 1; [g.tahta((-W-.7+(2*W+1.4)*(i+.5)/n,Y-.05,.0),((2*W+1.4)/n-.01,.05,D*2+1.4),A1) for i in range(n)]
    def f(i,w):
        g.duvar(-w/2,w/2,Y,Y+H,'YT',[(-.4,.4,Y,Y+1.65)] if i==0 else [],(1.0,.84,.68),ust=(1.25,D) if i in(1,3) else None)
        for x in(-w/2+.06,w/2-.06): g.box((x,Y+H/2,.03),(.15,H,.08),'RW',A2)
        if i==0: g.kapi(0,Y,.8,1.65,z=.03,ren=(.6,.44,.3))
    g.yuzler(-W,W,-D,D,f); g.cati(-W,W,D,1.25,Y+H,'HC',(.88,.86,.80),sacak=.95,yan=.95,cok=.05); X,Z=W+.62,D+.62
    for a,b in(((-X,Z),(-.5,Z)),((.5,Z),(X,Z)),((-X,-Z),(X,-Z)),((-X,-Z),(-X,Z)),((X,-Z),(X,Z))): g.korkuluk(a,b,Y,h=.8,t=A1)
    for x in(-X,X):
        for z in(-Z,Z): g.cyl((x,Y,z),(x,Y+H-.25,z),.06,n=6,t=A1)
    with g.at(tr(0,Y/2-.03,Z+.62),rx(-.42)):
        for s in(-.32,.32): g.cyl((s,-Y*.56,0),(s,Y*.56,0),.045,n=6,t=A1)
        for i in range(8): g.cyl((-.32,-Y*.5+i*Y/7.4,0),(.32,-Y*.5+i*Y/7.4,0),.028,n=6 if g.L==0 else 3,t=A1)
    if g.L==0: # altında odun ve sepet
        g.odun(2.6,0,8,x=-.3,y=0,z=-1.0); 
        for i in range(5):   # kurutmalık mısır demetleri
            for q in range(4): g.cyl((-1.8+i*.85+q*.07,Y+1.55,D+.1),(-1.8+i*.85+q*.07,Y+1.28,D+.1+q%2*.05),.03,.018,5,'BY',(.86,.58,.12))
    return dict(kutu=[[x,z,.3,.3] for x in(-W+.15,W-.15) for z in(-D+.15,D-.15)]+[[0,-1,1.4,.3]],baca=[],on=Z+1.3)
# 12: mavi boyalı küçük ev + ek mutfak
def mavi(g):
    W,D,Y,H=3.3,2.9,.6,2.5; g.temel(-W,W,-D,D,Y,'TS'); mv=(.95,1,1)
    P={0:[(-2.1,1.4,1,1.15),(2.1,1.4,1,1.15)],1:[(-1.2,1.4,.9,1.1)],2:[(-1.6,1.4,.8,.9),(1.6,1.4,.8,.9)],3:[(1.1,1.4,.9,1.1),(-1.1,1.4,.9,1.1)]}
    def f(i,w):
        b=bosluk([(x,Y+y,a,h) for x,y,a,h in P[i]])+([(-.5,.5,Y,Y+2.05)] if i==0 else []); g.duvar(-w/2,w/2,Y,Y+H,'MT',b,mv,ust=(1.7,D) if i in(1,3) else None)
        for x in(-w/2+.05,w/2-.05): g.box((x,Y+H/2,.03),(.15,H,.08),'RW',(1.1,1.08,1.02))
        g.box((0,Y+.05,.04),(w+.06,.14,.1),'RW',(1.1,1.08,1.02))
        for x,y,a,h in P[i]: g.pencere(x,Y+y,a,h,z=.03,ren=(1.1,1.08,1.02),kep=(.95,.92,.85) if i==0 else None)
        if i==0: g.kapi(0,Y,1.0,2.05,z=.03,ren=(.62,.32,.22),ces=(1.1,1.08,1.02),cam=True)
        if i in(1,3): g.pencere(0,Y+H+.6,.5,.55,z=.03,ren=(1.1,1.08,1.02),pan=(2,1))
    g.yuzler(-W,W,-D,D,f); g.cati(-W,W,D,1.7,Y+H,'KY',(1.05,.92,.86),sacak=.5,yan=.4,cok=.05)
    with g.at(tr(W+1.35,0,-.5)):
        g.temel(-1.35,1.35,-1.6,1.6,.4,'TS')
        def h_(i,w): g.duvar(-w/2,w/2,.4,2.3,'TE',bosluk([(0,1.45,.7,.8)]) if i<2 else (),(1,1,1)); i<2 and g.pencere(0,1.45,.7,.8,z=.03,ren=(1.1,1.08,1.02))
        g.yuzler(-1.35,1.35,-1.6,1.6,h_)
        with g.at(tr(-1.3,2.85,0),rz(-.2)): g.box((1.45,0,0),(3.2,.07,3.9),'SC'); g.box((1.45,-.06,0),(3.1,.03,3.8),'KT',A2)
    g.box((0,.2,D+.5),(1.8,.75,1.0),'TS'); g.merdiven(0,D+1.0,1.7,.55,k='TS',n=3); g.box((0,Y+2.55,D+.55),(2.1,.07,1.2),'KY'); [g.cyl((x,Y-.05,D+.95),(x,Y+2.5,D+.95),.06,n=7,t=(1.1,1.08,1.02)) for x in(-.9,.9)]
    g.baca(-1.3,-.9,.6,.6,Y+H+.3,Y+H+2.35,'TS'); g.soba(W+2.0,2.4,-.9,1.4)
    return dict(kutu=[[0,0,W+.15,D+.15],[W+1.35,-.5,1.45,1.7],[0,D+.5,.95,.55]],baca=[[-1.3,Y+H+2.8,-.9]],on=D+2)
EVLER=dict(kutuk=kutuk,yayla=yayla,ikikat=ikikat,kulube=kulube,terk=terk,ciftlik=ciftlik,ahir=ahir,ormanci=ormanci,yamac=yamac,kereste=kereste,serender=serender,mavi=mavi)
