# Şehir, gümrük, çimento ve tuğla sahalarının yapıları (koy_sanayi.py içinden pakete girer). Ön yüz +z, ölçüler eski düz modellerin taban ölçüsü.
from koy_kit import *
from koy_esya import lathe
from koy_evler import bosluk
from koy_sanayi import *
BZ=(.86,.85,.81); KREM=(1.16,1.08,.90); SOM=(1.08,.74,.58); BEYZ=(1.14,1.13,1.08); FIST=(.80,.92,.82)
def dort(W,D): return ((0,2*W,tr(0,0,D)),(PI/2,2*D,tr(W,0,0)),(PI,2*W,tr(0,0,-D)),(-PI/2,2*D,tr(-W,0,0)))
def canak(g,x,y,z,a=0,r=.38):   # çanak anten
    if g.L==2: return
    with g.at(tr(x,y,z),ry(a),rx(-.55)): lathe(g,[(0,.02),(.03,r*.5),(.10,r)],'BP',GRI,16,m=rx(0)@ry(-PI/2)); lathe(g,[(.105,r),(.035,r*.5),(.005,.02)],'BP',GRI,16,m=ry(-PI/2)); g.cyl((0,-.1,.05),(0,.0,.36),.012,n=4,k='BP',t=GRI)
    g.cyl((x,y-.45,z-.05),(x,y,z-.02),.025,n=5,k='BP',t=CEL)
def gunes(g,x,y,z,a=0):   # çatıda güneş enerjisi: iki toplayıcı ve su deposu
    if g.L==2: g.box((x,y+.7,z),(1.9,1.2,1.4),'BP',(.55,.58,.62)); return
    with g.at(tr(x,y,z),ry(a)):
        for s in(-1,1):
            with g.at(tr(s*.52,.75,.15),rx(.75)): g.box((0,0,0),(.96,.07,1.8),'BP',(.10,.13,.20)); g.L==0 and [g.box((q,.0,0),(.03,.10,1.84),'BP',GRI) for q in(-.48,.48)]
        g.cyl((-.95,1.62,-.62),(.95,1.62,-.62),.27,n=14 if g.L==0 else 8,k='BP',t=BEY); [g.cyl((q,0,-.62),(q,1.4,-.62),.025,n=5,k='BP',t=CEL) for q in(-.8,.8)]; [g.cyl((q,0,.85),(q,.2,.85),.025,n=5,k='BP',t=CEL) for q in(-.8,.8)]
        if g.L==0: [g.cyl((q,0,.85),(q,1.45,-.62),.02,n=4,k='BP',t=CEL) for q in(-.8,.8)]; boru(g,[(.95,1.5,-.62),(1.1,1.5,-.62),(1.1,.05,-.62)],.02,BEY)
def bayrak(g,x,z,H=9.,w=1.7,y=0):   # direkte hafif dalgalı bayrak
    g.cyl((x,y,z),(x,y+H,z),.055,.035,n=8 if g.L==0 else 4,k='BP',t=GRI); g.L==0 and g.cyl((x,y+H,z),(x,y+H+.12,z),.07,.02,n=8,k='BP',t=SAR); h=w*2/3; n=[8,3,1][g.L]; f=lambda u:V(x+.05+w*u*.97,y+H-.12-.10*u*u,z+.11*math.sin(u*7.)*u**.6*.55)
    for i in range(n):
        a,b=i/n,(i+1)/n; p,q=f(a),f(b); e=V(0,h,0); uv=lambda u,v:(.003+u*.182,(7+.02+.96*v)/8)
        g.quad(p-e,q-e,q,p,'Y2',uv=[uv(a,1),uv(b,1),uv(b,0),uv(a,0)]); g.quad(q-e,p-e,p,q,'Y2',uv=[uv(b,1),uv(a,1),uv(a,0),uv(b,0)])
def balkon(g,x,y,w,d=1.15,tip=0,t=BEYZ):   # döşeme + korkuluk; duvarın önünde (+z)
    g.box((x,y-.07,d/2),(w,.14,d),'SI',cok(BGR,1.25))
    if g.L==2: g.box((x,y+.5,d-.03),(w,.9,.05),'SI' if tip==0 else 'BP',t if tip==0 else CEL); return
    if tip==0: g.box((x,y+.42,d-.05),(w,.84,.09),'SI',t); [g.box((x+s*(w/2-.045),y+.42,d/2-.05),(.09,.84,d-.1),'SI',t) for s in(-1,1)]; g.box((x,y+.87,d-.05),(w+.06,.05,.17),'SI',BGR)
    else:
        c=KOY if tip==1 else (.42,.24,.18); [g.box((x,y+q,d-.04),(w-.02,.035,.035),'BP',c) for q in(.08,.98)]; [g.box((x+s*(w/2-.03),y+q,d/2),(.035,.035,d-.06),'BP',c) for s in(-1,1) for q in(.08,.98)]
        n=round(w/.16) if g.L==0 else 5; [g.box((x-w/2+.03+(w-.06)*i/n,y+.53,d-.04),(.014,.9,.014) if g.L==0 else (.03,.9,.03),'BP',c,yuz='xXzZ') for i in range(n+1)]
        if g.L==0: [g.box((x+s*(w/2-.03),y+.53,d*i/6),(.014,.9,.014),'BP',c,yuz='xXzZ') for s in(-1,1) for i in range(1,6)]
    if g.L==0:
        r=g.r; q=r.random()
        if q<.35:   # asılı çamaşır
            [g.cyl((x-w/2+.1,y+1.55+k*.0,d-.12-k*.22),(x+w/2-.1,y+1.55,d-.12-k*.22),.006,n=3,k='BY',t=(.3,.3,.3),kap=False) for k in(0,1)]; [g.box((x+s*(w/2-.08),y+1.3,d-.2),(.03,.6,.03),'BP',CEL) for s in(-1,1)]; u=x-w/2+.25
            while u<x+w/2-.5: e=r.uniform(.28,.55); h=r.uniform(.45,.85); g.box((u+e/2,y+1.55-h/2,d-.12),(e,h,.015),'BR',r.choice([(.92,.9,.86),(.45,.52,.66),(.66,.32,.28),(.82,.74,.5),(.36,.42,.38)])); u+=e+.06
        elif q<.7: [(lathe(g,[(0,0),(0,.10),(.2,.14),(.2,.0)],'KR',(.95,.8,.7),8,m=tr(x+s,y,d-.28)@rz(PI/2)),lathe(g,[(.18,.02),(.30,.17),(.46,.13),(.54,.0)],'BR',(.24,.36,.16),7,m=tr(x+s,y,d-.28)@rz(PI/2))) for s in((-w/2+.35,-w/2+.8) if q<.5 else (w/2-.4,))]
def apart(g,W,D,kat,ren,yan,bt,dkk):
    r=g.r; Y=.35; h=3.05; H=Y+kat*h; g.box((0,-.7,0),(2*W+.5,2.05,2*D+.5),'SI',(.95,.94,.9)); kor=[-W+1.9,W-1.9]; nb=2
    for i,(a,w,m) in enumerate(dort(W,D)):
        with g.at(m,ry(a)):
            P=[];K=[];B=[]; e=w/2
            for f in range(kat):
                y=Y+f*h
                if i==0:
                    if f==0: continue
                    for s in(-1,1): x=s*(e-2.0); K.append((x-s*.62,y+.12,.85,2.2)); P.append((x+s*.55,y+1.62,1.05,1.3)); B.append((x,y))
                    P.append((0,y+1.62,1.25 if W<6 else 1.5,1.3)); W>6 and [P.append((s*(e-4.75) if e>5.6 else 0,y+1.62,.9,1.3)) for s in()]
                elif i==2: P+=[(s*(e-1.6),y+1.65,1.25,1.25) for s in(-1,1)]+[(s*e*.28,y+1.85,.6,.75) for s in(-1,1)]
                else: P+=[(s*e*.48,y+1.62,1.15,1.3) for s in(-1,1)] if f or 1 else []
            z=[]
            if i==0: z=[(-W+.45,-1.05,Y,Y+2.55),(1.05,W-.45,Y,Y+2.55),(-.62,.62,Y,Y+2.35)]
            b=bosluk(P)+[(x-q/2,x+q/2,y,y+k) for x,y,q,k in K]+z; t=ren if i in(0,2) else yan; g.duvar(-e,e,Y,H,'SI',b,t,c=1.1)
            with g.suz(): g.L<2 and g.duvar(-e-.03,e+.03,Y-.1,Y+.62,'TS',[(p,q,u,v) for p,q,u,v in z],(.74,.72,.70),z=.045)
            with g.suz(): [g.box((0,Y+f*h-.06,.03),(w+.12,.20,.10),'SI',cok(BGR,1.15)) for f in range(1,kat)]
            [dpen(g,*p,ren=BEY if r.random()<.75 else (.52,.36,.26),pan=(2,1) if p[2]>.8 else (1,1)) for p in P]
            for x,y,q,k in K: dkapi(g,x,y,q,k,0,BEY,pen=True)
            for x,y in B: balkon(g,x,y+.06,3.1 if W>=5.3 else 2.9,1.2,bt,cok(ren,1.02))
            if i==0:
                for (x0,x1,_,_),ds in zip(z[:2],dkk):
                    x=(x0+x1)/2; q=x1-x0
                    if ds is None: kepenk(g,x,Y,q-.02,2.5,0,(.62,.66,.68)); continue
                    s,u0,u1=ds; V_=g.r.randint(1,250); g.quad((x0,Y+.45,-.16),(x1,Y+.45,-.16),(x1,Y+2.5,-.16),(x0,Y+2.5,-.16),'CM',uv=[(0,0),(q,0),(q,2.05),(0,2.05)],win=V_,t=(1.,2.05/2.55,1.)); g.box((x,Y+.22,-.08),(q,.46,.16),'TS',(.8,.78,.75)); g.box((x,Y+2.53,-.06),(q,.06,.14),'BP',KOY)
                    if g.L<2: [g.box((v,Y+1.25,-.09),(.06,2.5,.13),'BP',KOY) for v in(x0+.03,x1-.03,x0+q*.62)]; g.box((x0+q*.82,Y+1.2,-.12),(q*.34,2.3,.03),'BP',KOY) if g.L==9 else 0; g.L==0 and g.cyl((x0+q*.68,Y+.9,-.05),(x0+q*.68,Y+1.4,-.05),.015,n=6,k='BP',t=(.85,.85,.82))
                    yazi(g,x,Y+2.83,.17,min(q+.1,2.7),.66,s,u0,u1,k='Y2')
                    if g.L==0:   # tente
                        c=r.choice([(.62,.20,.16),(.24,.40,.30),(.70,.62,.46)]); n=6; [g.quad((x0+q*j/n,Y+2.16,1.15),(x0+q*(j+1)/n,Y+2.16,1.15),(x0+q*(j+1)/n,Y+2.5,.12),(x0+q*j/n,Y+2.5,.12),'BR',c if j%2 else (.86,.84,.78)) for j in range(n)]; [g.quad((x0+q*(j+1)/n,Y+2.15,1.15),(x0+q*j/n,Y+2.15,1.15),(x0+q*j/n,Y+2.49,.12),(x0+q*(j+1)/n,Y+2.49,.12),'BR',cok(c if j%2 else (.86,.84,.78),.6)) for j in range(n)]; [g.box((x0+q*(j+.5)/n,Y+2.07,1.15),(q/n,.18,.012),'BR',c if j%2 else (.86,.84,.78)) for j in range(n)]; [g.cyl((v,Y+2.0,.02),(v,Y+2.16,1.13),.014,n=4,k='BP',t=CEL) for v in(x0+.05,x1-.05)]
                dkapi(g,0,Y,1.2,2.3,0,(.24,.22,.21),pen=True); g.box((0,Y+2.62,.45),(1.9,.12,.9),'SI',BGR); [g.box((0,Y-.1-j*.17,.28+j*.32),(1.9,.17,.34),'SI',BZ) for j in range(2)]; lamba(g,.85,Y+2.1,0)
                if g.L==0: g.box((-.82,Y+1.45,.03),(.2,.32,.05),'BP',CEL); g.quad((-W+.05,Y+2.62,.02),(-W+.05,Y+2.6,.02),(W,Y+2.6,.02),(W,Y+2.62,.02),'BY',(.1,.1,.1)) if 0 else 0
            if g.L==0 and i!=0: [klima(g,x+q/2+.55,y-.5,0) for x,y,q,k in P if q>1 and r.random()<.35 and abs(x+q/2+.55)<e-.5]
            if i==0: [klima(g,s*(e-.5),Y+f*h+2.45,0) for f in range(1,kat) for s in(-1,1) if g.L==0 and r.random()<.3]
            i in(0,2) and [olukboru(g,s*(e-.14),Y,H+.2,0,(.80,.78,.74)) for s in((-1,1) if i==0 else (1,))]
            g.box((0,H+.36,-.10),(w+.16,.78,.22),'SI',cok(t,.95)); g.box((0,H+.78,-.08),(w+.24,.07,.36),'SI',BGR)
    g.box((0,H+.03,0),(2*W-.1,.1,2*D-.1),'SI',(.8,.8,.78)); g.box((-W*.35,H+1.25,-D*.45),(2.8,2.5,2.6),'SI',yan); g.box((-W*.35,H+2.55,-D*.45),(3.2,.14,3.),'SI',BGR); gunes(g,W*.45,H+.08,D*.15,.0); W>5.4 and gunes(g,-W*.55,H+.08,D*.45,.0)
    if g.L<2: dkapi(g,0,0,.1,.1) if 0 else 0; [g.box((x,H+.95,z),(.55,1.8,.55),'TG',(1,1,1)) for x,z in((W*.7,-D*.6),)]; canak(g,W*.75,H+1.35,D*.72,.5); canak(g,-W*.1,H+3.1,-D*.45,-.4,.45); canak(g,-W*.8,H+1.3,D*.8,.2)
    if g.L==0: boru(g,[(W*.1,H,-D*.7),(W*.1,H+2.8,-D*.7)],.022,GRI); [g.cyl((W*.1-.5+q*.04,H+2.0+q*.16,-D*.7),(W*.1+.5-q*.04,H+2.0+q*.16,-D*.7),.010,n=4,k='BP',t=GRI) for q in range(5)]
    return dict()
def apart0(g): return apart(g,5.5,4.5,4,KREM,cok(KREM,.92),1,((0,0,1),None) if 0 else ((5,0,.5),(6,.5,1)))
def apart1(g): return apart(g,6.5,4.5,5,BEYZ,cok(FIST,1.05),0,((6,0,.5),(5,.5,1)))
def apart2(g): return apart(g,5.,5.,3,SOM,cok(SOM,.9),2,(None,(5,0,.5)))
# ---- bakkal
def dukkan(g):
    W,D,H=4.6,3.6,3.35; Y=.18; g.box((0,-.6,0),(9.5,1.56,7.5),'SI',(.95,.94,.9)); z=[(-3.1,2.1,.62,2.5),(-4.25,-3.3,Y,2.45)]
    for i,(a,w,m) in enumerate(dort(W,D)):
        with g.at(m,ry(a)):
            P={0:[],1:[(1.2,1.7,1.1,1.)],2:[(-2.4,2.,1.,.8),(1.4,2.,1.,.8)],3:[(-.8,1.7,1.1,1.)]}[i]; g.duvar(-w/2,w/2,Y,H,'SI',bosluk(P)+(z if i==0 else []),KREM); [dpen(g,*p,ren=(.52,.36,.26),pan=(2,1),iz=True) for p in P]
            with g.suz(): g.L<2 and g.duvar(-w/2-.02,w/2+.02,Y-.05,.60,'TS',[(-4.25,-3.3,0,1)] if i==0 else (),(.8,.78,.75),z=.04); g.box((0,H+.2,-.1),(w+.14,.5,.22),'SI',cok(KREM,.92)); g.box((0,H+.48,-.08),(w+.26,.07,.36),'SI',BGR)
            i in(1,) and klima(g,-1.9,2.5,0)
    g.box((0,H+.02,0),(9.,.1,7.),'SI',(.8,.8,.78)); zf=D; r=g.r
    for x,q in((-1.35,3.5),(1.25,1.7)): g.quad((x-q/2,.62,zf-.16),(x+q/2,.62,zf-.16),(x+q/2,2.5,zf-.16),(x-q/2,2.5,zf-.16),'CM',uv=[(0,0),(q,0),(q,1.88),(0,1.88)],win=r.randint(1,250),t=(min(1,q/2.55),1.88/2.55,1.))
    if g.L<2: [g.box((x,1.56,zf-.09),(.07,1.9,.14),'BP',(.52,.36,.26)) for x in(-3.07,-1.35,.40,2.07)]; [g.box((-.5,y,zf-.09),(5.2,.07,.14),'BP',(.52,.36,.26)) for y in(.65,2.47)]; g.box((-.5,.58,zf+.06),(5.4,.07,.26),'SI',BGR)
    dkapi(g,-3.775,Y,.95,2.25,zf,(.42,.26,.18),pen=True); yazi(g,-.6,3.12,zf+.09,6.4,.8,0,k='Y2'); lamba(g,3.2,2.9,zf); lamba(g,-4.2,2.9,zf)
    n=14 if g.L==0 else 1
    for j in range(n): c=(.66,.17,.15) if j%2 or n==1 else (.88,.86,.80); x0,x1=-4.6+8.4*j/n,-4.6+8.4*(j+1)/n; q=[(x0,2.32,zf+1.45),(x1,2.32,zf+1.45),(x1,2.72,zf+.06),(x0,2.72,zf+.06)]; g.quad(*q,'BR',c); g.quad(*[(x,y-.01,z) for x,y,z in q[::-1]],'BR',cok(c,.62)); g.box(((x0+x1)/2,2.22,zf+1.45),(x1-x0,.2,.012),'BR',c)
    if g.L<2: [g.cyl((x,0,zf+1.38),(x,2.33,zf+1.38),.028,n=6,k='BP',t=GRI) for x in(-4.5,3.7)]; g.cyl((-4.6,2.30,zf+1.42),(3.8,2.30,zf+1.42),.022,n=6,k='BP',t=GRI)
    R=[(.80,.16,.10),(.90,.46,.10),(.34,.52,.16),(.92,.74,.20),(.44,.14,.22)]   # meyve kasaları
    for j,x in enumerate((-2.6,-1.75,-.9,-.05,.8)):
        with g.at(tr(x,.62,zf+.52),rx(.30)):
            if g.L: g.box((0,.03,0),(.72,.24,.52),'KT',(.86,.72,.54)); g.box((0,.17,0),(.66,.08,.46),'BR',R[j]); continue
            g.box((0,-.08,0),(.74,.03,.54),'KT',(.8,.66,.5)); [g.tahta((0,y,s*.265),(.76,.07,.018),(.92,.78,.58)) for s in(-1,1) for y in(-.02,.08)]; [g.tahta((s*.37,.03,0),(.018,.18,.54),(.92,.78,.58)) for s in(-1,1)]
            for a in range(6):
                for b in range(4): e=g.u(.052,.066); lathe(g,[(-e,0),(-e*.8,e*.62),(-e*.25,e),(e*.35,e*.97),(e*.85,e*.55),(e,0)],'BP',cok(R[j],g.u(.8,1.15)),7,m=tr(-.29+a*.117+g.u(-.01,.01),.09+g.u(-.01,.03),-.19+b*.125)@rz(PI/2)@rx(g.u(0,3)))
    if g.L<2: [g.box((x,.27,zf+.55),(.06,.54,.5),'RW',(.7,.6,.48)) for x in(-3.0,1.2)]; g.box((-.9,.5,zf+.55),(4.3,.05,.5),'RW',(.7,.6,.48))
    # buzdolabı, tüpler, sandalye
    g.box((2.9,.78,zf+.42),(.78,1.2 if g.L else 1.25,.62),'BP',(.66,.16,.14)) if 0 else 0; g.box((2.75,.55,zf+.45),(1.15,.75,.62),'BP',BEY); g.L<2 and g.quad((2.2,.94,zf+.74),(3.3,.94,zf+.74),(3.3,.94,zf+.16),(2.2,.94,zf+.16),'BP',(.42,.55,.66))
    if g.L==0: [(lathe(g,[(0,.0),(0,.13),(.05,.15),(.42,.15),(.52,.08),(.56,.05),(.62,.05),(.62,0)],'BP',c,12,m=tr(x,.18,z)@rz(PI/2))) for x,z,c in((3.75,zf+.3,(.30,.46,.62)),(4.1,zf+.32,(.62,.62,.60)),(3.95,zf+.62,(.30,.46,.62)))]; canak(g,3.6,H+1.0,-1.5,.3); gunes(g,-2.4,H+.08,-1.2)
    else: gunes(g,-2.4,H+.08,-1.2)
    return dict()
# ---- resmî bina: iki kat, kırma taş etek, kiremit çatı, sütunlu giriş, bayrak
def resmi(g,u0,u1,ren):
    W,D=8,4.; Y=.6; h=3.4; H=Y+2*h; g.temel(-W,W,-D,D,Y,'TS')
    for i,(a,w,m) in enumerate(dort(W,D)):
        X={0:(-6.6,-4.6,-2.5,0,2.5,4.6,6.6),2:(-6.4,-4.,-1.4,1.4,4.,6.4)}.get(i,(-2.2,0,2.2)); P=[(x,Y+f*h+1.75,1.1,1.75) for f in(0,1) for x in X if not(i==0 and f==0 and abs(x)<3)]
        with g.at(m,ry(a)):
            z=[(-1.05,1.05,Y,Y+2.7)] if i==0 else []; g.duvar(-w/2,w/2,Y,H,'SI',bosluk(P)+z,ren,c=1.2)
            with g.suz(): g.L<2 and g.duvar(-w/2-.03,w/2+.03,Y-.05,Y+.55,'TS',z,(.85,.83,.80),z=.05)
            for p in P:
                dpen(g,*p,ren=BEY,pan=(2,2),iz=p[1]<3 and i==2)
                with g.suz():
                  if g.L==0: [g.box((p[0]+s*(p[2]/2+.09),p[1],.03),(.16,p[3]+.3,.08),'SI',BEYZ) for s in(-1,1)]; g.box((p[0],p[1]+p[3]/2+.13,.05),(p[2]+.5,.2,.14),'SI',BEYZ)
            with g.suz(): g.box((0,Y+h+.02,.04),(w+.14,.26,.12),'SI',BEYZ); g.box((0,H-.12,.08),(w+.3,.28,.24),'SI',BEYZ); g.L<2 and [g.box((s*(w/2-.2),(Y+H)/2,.04),(.44,H-Y,.09),'SI',BEYZ) for s in(-1,1)]; i in(0,2) and [olukboru(g,s*(w/2-.55),Y,H+.1,.06) for s in(-1,1)]
    g.cati(-W,W,D,2.1,H-.02,'KR',(1,1,1),sacak=.45,yan=.35,cok=.01,ah=(.72,.68,.62))
    for s in(-1,1):   # kalkan duvarı
        with g.at(tr(s*W,0,0),ry(s*PI/2)): g.put([(-D,H-.05,0),(D,H-.05,0),(0,H+2.05,0)],[(0,0,1)]*3,[(0,0),(2*D/2.4,0),(D/2.4,2.05/2.4)],'SI',[[0,1,2]],ren); dpen(g,0,H+.75,.7,.7,.02,BEY,(1,1))
    # giriş
    g.box((0,Y-.3,D+1.2),(5.2,.6,2.4),'TS',(.9,.88,.85)); [g.box((0,Y-.17-j*.17,D+2.4+j*.32),(5.2-.0,.17+.0,.34),'SI',BZ) for j in range(3)]; g.box((0,Y+3.15,D+1.15),(5.4,.34,2.5),'SI',BEYZ); g.box((0,Y+3.36,D+1.15),(5.6,.08,2.7),'SI',BGR)
    for x in(-2.3,-.95,.95,2.3) if g.L<2 else (-2.3,2.3): g.cyl((x,Y,D+2.1),(x,Y+3.,D+2.1),.17,.145,n=16 if g.L==0 else 6,k='SI',t=BEYZ); g.L<2 and [g.box((x,y,D+2.1),(.44,.13,.44),'SI',BEYZ) for y in(Y+.06,Y+2.93)]
    g.box((0,Y+1.35,D-.14),(2.1,2.7,.04),'BY',(.05,.05,.05)); [dkapi(g,s*.5,Y,.96,2.45,D,(.40,.25,.16),pen=True) for s in(-1,1)]; yazi(g,0,Y+3.75,D+2.2,3.6,.62,1,u0,u1,k='Y2',cer=GRI); lamba(g,-1.6,Y+2.3,D); lamba(g,1.6,Y+2.3,D)
    if g.L==0: [korku(g,[(s*2.55,Y,D+.1),(s*2.55,Y,D+2.3)],1.,KOY,1.1) for s in(-1,1)]; [g.box((x,H+2.2,-1.),(.6,1.6,.6),'TG') for x in(-4.6,4.2)]; canak(g,6.9,H+1.2,-3.2,.3); [klima(g,x,Y+h-.35,-D) for x in()]
    else: [g.box((x,H+2.2,-1.),(.6,1.6,.6),'TG') for x in(-4.6,4.2)]
    bayrak(g,8.45,D+1.2,9.6,1.9); return dict(baca=[[-4.6,H+3.,-1.]])
def bina(g): return resmi(g,.5,1,(.86,.98,1.06))
def bina1(g): return resmi(g,0,.5,(1.16,1.04,.80))
# ---- çimento fabrikası: ön ısıtıcı kulesi, siklonlar, filtre binası, paketleme
def fabrika(g):
    r=g.r; W,D=6,5.; H=19.; TOZ=(.92,.91,.87); g.box((-.8,-.6,.2),(25.2,1.5,10.8),'SI',TOZ); X=(-5.7,0,5.7); Z=(-4.7,4.7); F=(.15,4.4,8.8,13.2,17.6)
    for x in X:
        for z in Z: g.box((x,H/2-.2,z),(.62,H,.62),'SI',TOZ)
    for y in F[1:]: g.box((0,y-.18,0),(12.2,.36,10.1),'SI',TOZ)
    for i,(a,w,m) in enumerate(dort(W-.18,D-.18)):   # alt iki kat dolu, üstte yer yer açık çelik kat
        with g.at(m,ry(a)):
            P=[(x,F[1]+2.2,1.7,1.5) for x in((-3.6,-1.5,1.5,3.6) if i in(0,2) else (-2,2))]; z=[(-4.3,-1.,.15,4.0)] if i==0 else []; g.duvar(-w/2,w/2,.15,F[1],'SI',z,TOZ,c=1.4); g.duvar(-w/2,w/2,F[1],F[2],'TG' if i%2 else 'SI',bosluk(P),(1,1,1) if i%2 else TOZ,c=1.4); [dpen(g,*p,ren=CEL,pan=(4,3)) for p in P]
            if i==0: kepenk(g,-2.65,.15,3.3,3.85,0,(.48,.60,.52),.0); dkapi(g,3.6,.15,1.,2.15,.02,KIR); lamba(g,3.6,2.9,.0); lamba(g,-.6,3.6,0)
            c=(.66,.72,.74); 
            if i in(1,2): g.duvar(-w/2-.1,w/2+.1,F[2]+.05,F[4],'OL',[(-1.2,1.2,F[2]+1.3,F[2]+2.7)],c,z=.24,c=2); dpen(g,0,F[2]+2.,2.4,1.4,.24,CEL,(4,2))
            elif i==0: g.duvar(.1,w/2+.1,F[2]+.05,F[4],'OL',[(2.,4.4,F[2]+1.3,F[2]+2.7)],c,z=.24,c=2); dpen(g,3.2,F[2]+2.,2.4,1.4,.24,CEL,(4,2)); g.quad((.1,F[2],.24),(.1,F[2],-3),(.1,F[4],-3),(.1,F[4],.24),'OL',c)
            if g.L<2 and i in(0,3):
                for y in F[2:4]: korku(g,[(-w/2,y,-.1),((.0 if i==0 else w/2),y,-.1)],1.05,SAR,2.)
    if g.L<2:   # çaprazlar
        for a,b in((8.8,13.2),(13.2,17.6)): kir(g,(-5.7,a,4.72),(0,b-.3,4.72),.14,.14,CEL,I=0); kir(g,(0,a,4.72),(-5.7,b-.3,4.72),.14,.14,CEL,I=0)
    def siklon(x,y,z,R,k=1.):   # siklon ayırıcı
        lathe(g,[(0,.0),(0,R*.28),(R*2.,R),(R*3.7,R),(R*3.75,R*1.06),(R*3.85,R*1.06),(R*3.9,R*.45),(R*4.3,R*.45),(R*4.3,0)],'BP',(.68,.68,.66),20 if g.L==0 else 10,m=tr(x,y,z)@rz(PI/2))
    siklon(-3.6,9.1,2.4,1.05); siklon(-2.6,13.4,1.6,1.0)
    boru(g,[(-3.6,13.4,2.4),(-3.6,14.4,3.6),(-5.0,16.4,3.6),(-4.4,20.4,2.2),(-1.4,21.2,.6)],.42,(.62,.62,.60),n=14); boru(g,[(-2.6,17.5,1.6),(-2.6,20.3,1.6),(1.6,20.8,-.4)],.40,(.66,.66,.64),n=14)
    with g.at(tr(2.2,17.6,-.8)):   # çatıdaki torbalı filtre
        g.box((0,2.4,0),(4.6,2.6,3.2),'BP',(.72,.73,.70)); [g.put([(-2.3+j*1.53,1.1,-1.55),(-.77+j*1.53,1.1,-1.55),(-.77+j*1.53,1.1,1.55),(-2.3+j*1.53,1.1,1.55),(-1.53+j*1.53,.1,0)],[(0,-.6,-.8),(0,-.6,-.8),(0,-.6,.8),(0,-.6,.8),(0,-1,0)],[(0,0),(.6,0),(.6,1),(0,1),(.3,.5)],'BP',[[0,4,1],[1,4,2],[2,4,3],[3,4,0]] if 0 else [[0,1,4],[1,2,4],[2,3,4],[3,0,4]],(.66,.67,.64)) for j in range(3)]; g.box((0,3.75,0),(4.8,.14,3.4),'BP',CEL)
        for x in(-2.2,2.2): [kir(g,(x,0,z),(x,1.2,z),.14,.14,CEL,I=0) for z in(-1.5,1.5)]
        if g.L==0: [g.box((-2.3+j*.46,2.4,1.62),(.05,2.5,.06),'BP',CEL) for j in range(11)]; korku(g,[(-2.35,3.8,1.6),(2.35,3.8,1.6),(2.35,3.8,-1.6),(-2.35,3.8,-1.6),(-2.35,3.8,1.6)],1.,SAR,1.6)
    if g.L<2: korku(g,[(-5.9,17.6,4.85),(5.9,17.6,4.85),(5.9,17.6,-4.85),(-5.9,17.6,-4.85),(-5.9,17.6,4.85)],1.05,SAR,2.)
    yazi(g,3.0,16.2,D+.17,5.4,1.05,3,k='Y2',cer=CEL)
    # sol ek bina (bant buraya döker) ve sağ paketleme
    for (x,z,a,b,h,c) in((-9.5,0,3.4,4.4,11.4,(.62,.68,.70)),(8.6,.5,2.6,3.9,6.4,(.42,.50,.56))):
        for i,(q,w,m) in enumerate(dort(a,b)):
            if (x<0 and i==1) or (x>0 and i==3): continue
            with g.at(tr(x,0,z),m,ry(q)): zz=[(-1.75,1.75,.15,4.2)] if (x>0 and i==0) else []; g.duvar(-w/2,w/2,.15,1.5,'SI',zz,TOZ,z=.03); g.duvar(-w/2-.05,w/2+.05,1.5,h,'OL',zz+([(-1.4,1.4,h-2.6,h-1.4)] if i%2==0 and x<0 else []),c,z=.06,c=2.); (i%2==0 and x<0) and dpen(g,0,h-2.,2.8,1.2,.06,CEL,(5,2)); zz and kepenk(g,0,.15,3.5,4.05,.05,(.62,.64,.64),.35); g.L<2 and g.box((0,1.52,.08),(w+.1,.07,.14),'BP',CEL); g.L<2 and [g.box((s*(w/2-.02),(1.5+h)/2,.08),(.2,h-1.5,.12),'BP',cok(c,.8)) for s in(-1,1)]
        sacat(g,x-a-.25,x+a+.25,z+b+.3,z-b-.3,h-.05,h+.75,cok(c,.9)); g.quad((x-a,h-.1,z-b),(x+a,h-.1,z-b),(x+a,h+.7,z-b),(x-a,h+.7,z-b),'OL',c) if 0 else 0; [g.put([(x+s*a,h-.05,z+b),(x+s*a,h-.05,z-b),(x+s*a,h+.75,z-b)],[(s,0,0)]*3,[(0,0),(2*b/2.2,0),(2*b/2.2,.8/2.2)],'OL',[[0,1,2]] if s>0 else [[0,2,1]],c) for s in(-1,1)]; g.quad((x+a,h-.05,z-b-.04),(x-a,h-.05,z-b-.04),(x-a,h+.72,z-b-.04),(x+a,h+.72,z-b-.04),'OL',c)
        x>0 and lamba(g,x+2.1,4.6,z+b+.06)
    dikmer(g,-9.5+3.0,D+.35 if 0 else 4.75,.1,11.6); 
    # dış merdiven kulesi (sağ arka) ve borular
    if g.L<2:
        for k in range(4): y0=F[k]; y1=F[k+1]; s=1 if k%2==0 else -1; basamak(g,(6.55,y0,-s*2.6-.6),(6.55,y1,s*2.6-.6),.8) if k>=2 else 0
        boru(g,[(.6,.3,5.35),(.6,8.2,5.35),(.6,8.2,4.6)],.16,(.70,.66,.40)); boru(g,[(1.15,.3,5.3),(1.15,17.2,5.3)],.09,GRI); [g.box((.87,y,5.2),(1.1,.07,.3),'BP',CEL) for y in(2.2,5.,7.4)]
        for x in(4.9,5.4): boru(g,[(x,.15,5.25),(x,16.,5.25)],.05,KOY)
        for x,z in((-8.6,5.3),(-7.6,5.2)): palet(g,x,.1,z,.1,'cuval',1.)
        g.box((-11.6,.9,5.0),(1.3,1.7,.7),'BP',(.42,.50,.46)); yazi(g,-11.6,1.35,5.37,.9,.22,6,0,.5)
    return dict(baca=[[1.6,21.5,-.4]])
# ---- tuğla ocağı bacası: 28 m, örme tuğla, çelik kuşaklı
def baca(g):
    H=28.; n=[24,14,8][g.L]; R=lambda y:2.0-.032*y; g.box((0,.35,0),(4.4,1.7,4.4),'TG',(.95,.92,.9)); g.box((0,1.25,0),(4.6,.14,4.6),'SI',BGR); Y=np.linspace(1.3,H-1.,[10,5,2][g.L]+1)
    for a,b in zip(Y,Y[1:]): f=a/H; g.cyl((0,a,0),(0,b,0),R(a),R(b),n=n,k='TG',t=cok((1,.96,.93),1-.45*max(0,f-.72)/.28),kap=False)
    q=R(H-1); lathe(g,[(H-1.6,q+.02),(H-1.35,q+.16),(H-.9,q+.20),(H-.85,q+.28),(H-.55,q+.28),(H-.5,q+.16),(H,q+.12),(H,q-.2),(H-1.5,q-.25)],'TG',(.52,.48,.46),n,m=rz(PI/2))
    for y in ((3.6,6.4,9.2,12,14.8,17.6,20.4,23.2,25.4) if g.L==0 else (6.4,14.8,23.2) if g.L==1 else ()): lathe(g,[(y-.05,R(y)-.01),(y-.05,R(y)+.03),(y+.05,R(y)+.03),(y+.05,R(y)-.01)],'BP',PASK,n,m=rz(PI/2)); g.L==0 and g.box((0,y,R(y)+.05),(.18,.16,.07),'BP',PASK)
    if g.L<2:
        N=78 if g.L==0 else 0
        for i in range(N): y=1.6+i*.33; [g.box((s*.2,y,R(y)+.09),(.022,.022,.2),'BP',PASK) for s in(-1,1)]; g.box((0,y,R(y)+.18),(.42,.024,.024),'BP',PASK)
        with g.at(tr(0,0,0)): [g.cyl((s*.38,3.4,R(3.4)+.55),(s*.38,H-1.2,R(H-1.2)+.55),.016,n=4,k='BP',t=PASK,kap=False) for s in(-1,1)]; [g.cyl((-.38,y,R(y)+.55),(.38,y,R(y)+.55),.014,n=4,k='BP',t=PASK,kap=False) for y in np.arange(3.4,H-1.2,1.3 if g.L==0 else 5)]; g.L==0 and [g.cyl((s*.38,y,R(y)+.55),(s*.38,y,R(y)-.02),.014,n=4,k='BP',t=PASK,kap=False) for y in np.arange(3.4,H-1.2,1.3) for s in(-1,1)]
        [g.cyl((math.cos(a)*(q+.1),H-.1,math.sin(a)*(q+.1)),(math.cos(a)*(q+.1),H+1.1,math.sin(a)*(q+.1)),.018,n=4,k='BP',t=CEL) for a in(.8,2.9,5.)]
        g.quad((-.55,1.3,R(1.3)+.0),(.55,1.3,R(1.3)+.0),(.55,1.3,R(1.3)),(-.55,1.3,R(1.3)),'BY') if 0 else 0; g.box((0,.65,-2.22),(1.1,1.1,.08),'BP',PASK)
    return dict(baca=[[0,H+.1,0]])
# ---- çiftlik yem silosu: beton çemberli gövde, galvaniz kubbe
def kule(g):
    H=11.6; n=[28,14,8][g.L]; R=2.05; Y=np.linspace(-.6,H,[9,4,1][g.L]+1); r=g.r
    for a,b in zip(Y,Y[1:]): g.cyl((0,a,0),(0,b,0),R,n=n,k='SI',t=cok((.88,.87,.82),r.uniform(.92,1.04)),kap=False)
    g.L<2 and [lathe(g,[(y-.02,R-.01),(y-.02,R+.022),(y+.02,R+.022),(y+.02,R-.01)],'BP',PASK,n,m=rz(PI/2)) for y in np.arange(.5,H,.72 if g.L==0 else 2.2)]
    D=[(H-.05,R+.02),(H-.05,R+.12),(H+.05,R+.12)]+[(H+.05+2.0*math.sin(a),(R+.08)*math.cos(a)) for a in np.linspace(.05,PI/2-.12,[7,4,2][g.L])]+[(H+2.1,.0)]; lathe(g,D,'BP',(.86,.88,.88),n,m=rz(PI/2)); lathe(g,[(H+1.95,.32),(H+2.3,.32),(H+2.32,.42),(H+2.5,.0)],'BP',GRI,12,m=rz(PI/2))
    if g.L==0: [g.cyl(*[(math.cos(a)*(R+.10)*math.cos(q),H+.06+2.*math.sin(q),math.sin(a)*(R+.10)*math.cos(q)) for q in(b,b+.24)],.018,n=4,k='BP',t=GRI,kap=False) for a in np.linspace(0,2*PI,14,endpoint=False) for b in(.05,.29,.53,.77,1.01,1.2)]
    dikmer(g,0,R+.26,.2,H+.1,0,CEL)
    with g.at(ry(2.3)):   # boşaltma bacası ve doldurma borusu
        g.box((0,H/2+.1,R+.30),(.85,H-.2,.75),'OL',(.80,.82,.82)); g.L<2 and [g.box((0,y,R+.69),(.6,.6,.03),'BP',PASK) for y in(1.2,3.6,6.,8.4)]
    with g.at(ry(-1.5)): boru(g,[(0,.9,R+.75),(0,.9,R+.24),(0,H+.9,R+.24),(0,H+2.2,R-.5),(0,H+2.25,.6)],.12,GRI,n=10); g.L==0 and [g.box((0,y,R+.12),(.36,.05,.24),'BP',CEL) for y in np.arange(1.6,H,2.4)]
    g.box((0,-.3,0),(4.9,.75,4.9),'SI',(.95,.94,.9)); return dict()
# ---- Hoffmann tuğla fırını: kemerli yükleme gözleri, ahşap/çelik üst örtü
def firin(g):
    r=g.r; W,D=12.,4.6; Y=.0; H=4.1; t=(1.2,1.12,1.06); g.box((0,-.6,0),(24.6,1.3,9.9),'SI',(.95,.92,.88)); KM=(-10,-6,-2,2,6,10)
    def yuz(X,w,ks):   # kemer gözlü tuğla yüz
        rr=1.0; ys=1.25; o=(r.random(),r.random()); T=1.9; Q=lambda *p:g.quad(*[(a,b,0) for a,b in p],'TG',t,uv=[(a/T+o[0],b/T+o[1]) for a,b in p]); e=-w/2; n=[12,6,4][g.L]
        for x in ks:
            for a,b in zip(np.linspace(e,x-rr,3 if g.L==0 else 2),np.linspace(e,x-rr,3 if g.L==0 else 2)[1:]): Q((a,.05),(b,.05),(b,ys),(a,ys)); Q((a,ys),(b,ys),(b,H),(a,H))
            e=x+rr
            A=[(x-rr*math.cos(j/n*PI),ys+rr*math.sin(j/n*PI)) for j in range(n+1)]
            for p,q in zip(A,A[1:]): Q(p,q,(q[0],H),(p[0],H)); P=[(p[0],p[1],0),(p[0],p[1],-1.1),(q[0],q[1],-1.1),(q[0],q[1],0)]; g.quad(*P[::1],'TG',cok(t,.62))
            for s in(-1,1): P=[(x+s*rr,.05,0),(x+s*rr,.05,-1.1),(x+s*rr,ys,-1.1),(x+s*rr,ys,0)]; g.quad(*(P if s<0 else P[::-1]),'TG',cok(t,.62))
            k=r.random()
            if k<.40:   # örülüp sıvanmış göz
                g.quad((x-rr,.05,-.45),(x+rr,.05,-.45),(x+rr,ys+rr,-.45),(x-rr,ys+rr,-.45),'TG',(1.12,1.,.86))
            else:
                g.quad((x-rr,.05,-1.1),(x+rr,.05,-1.1),(x+rr,ys+rr,-1.1),(x-rr,ys+rr,-1.1),'BY',(.03,.022,.018))
                if g.L==0 and k<.75: [g.box((x+(i-1.5)*.42+g.u(-.02,.02),.05+.10*(j+.5),-.62),(.4,.095,.55),'TG',cok((1.1,.86,.74),g.u(.85,1.1))) for j in range(r.randint(5,12)) for i in range(4)]
            if g.L<2:   # kemer taşı
                m=17 if g.L==0 else 9
                for j in range(m): a=(j+.5)/m*PI; 
                for j in range(m):
                    a=(j+.5)/m*PI
                    with g.at(tr(x-math.cos(a)*(rr+.13),ys+math.sin(a)*(rr+.13),.0),rz(PI/2-a)): g.box((0,0,.02),(PI*(rr+.13)/m-.012,.26,.09),'TG',cok((.98,.88,.82),g.u(.8,1.08)))
        for a,b in((e,w/2),): Q((a,.05),(b,.05),(b,ys),(a,ys)); Q((a,ys),(b,ys),(b,H),(a,H))
    for i,(a,w,m) in enumerate(dort(W,D)):
        with g.at(m,ry(a)):
            yuz(0,w,KM if i%2==0 else (-2.,2.))
            for x in ([-12+.35,-8,-4,0,4,8,12-.35] if i%2==0 else (-4.3,0,4.3)): g.box((x,H/2,.10),(.55,H,.26),'TG',(.94,.86,.82)); g.L<2 and g.put([(x-.275,H*.62,.23),(x+.275,H*.62,.23),(x+.275,.05,.62),(x-.275,.05,.62)],[(0,.17,.98)]*4,[(0,1.3),(.29,1.3),(.29,0),(0,0)],'TG',[[0,2,1],[0,3,2]],(.94,.86,.82)); g.L<2 and [g.put([(x+s*.275,H*.62,.23),(x+s*.275,.05,.62),(x+s*.275,.05,.23)],[(s,0,0)]*3,[(0,1.3),(.2,0),(0,0)],'TG',[[0,1,2]] if s>0 else [[0,2,1]],(.9,.82,.78)) for s in(-1,1)]
            g.box((0,H+.06,.08),(w+.3,.16,.42),'SI',BGR); g.L<2 and korku(g,[(-w/2,H+.14,.1),(w/2,H+.14,.1)],1.,PASK,2.4)
    g.box((0,H+.02,0),(23.9,.16,9.1),'TG',(.80,.74,.70))
    # üst örtü: ahşap dikmeler ve paslı sac
    for x in ((-11.6,-7.7,-3.9,0,3.9,7.7,11.6) if g.L<2 else (-11.6,0,11.6)):
        for z in(-4.4,4.4): kir(g,(x,H+.1,z),(x,H+2.2,z),.16,.16,CEL,I=0)
        if g.L<2: makas(g,-4.6,4.6,0,H+2.2,1.75,CEL,6,.1) if 0 else 0; [kir(g,(x,H+2.2,s*4.6),(x,H+3.95,0),.12,.16,(.66,.52,.40),'RW',I=0) for s in(-1,1)]; kir(g,(x,H+2.25,-4.6),(x,H+2.25,4.6),.12,.16,(.66,.52,.40),'RW',I=0); g.L==0 and kir(g,(x,H+2.25,0),(x,H+3.9,0),.12,.12,(.66,.52,.40),'RW',I=0)
    sacat(g,-12.5,12.5,5.6,0,H+1.93,H+4.05,(.80,.60,.50)); sacat(g,-12.5,12.5,-5.6,0,H+1.93,H+4.05,(.80,.60,.50)); g.box((0,H+4.14,0),(25.1,.08,.5),'BP',PASK)
    if g.L<2:   # kömür delikleri, araba, tabela
        g.L==0 and [lathe(g,[(0,.0),(0,.16),(.12,.14),(.14,.0)],'BP',KOY,8,m=tr(x,H+.1,z)@rz(PI/2)) for x in np.arange(-10.5,11,2.1) for z in(-2.4,0,2.4)]
        yazi(g,0,H+1.55,D+.2,7.6,.95,4,k='Y2',cer=PASK); basamak(g,(-15.2 if 0 else 12.35,.05,4.0),(12.35,H+.1,-2.6),.8) if 0 else basamak(g,(12.75,.05,-4.4),(12.75,H+.14,2.6),.85,PASK,PASK)
        [lamba(g,x,3.4,D+.24) for x in(-8,0,8)]; g.box((12.6,H+.05,3.3),(1.3,.12,1.6),'PS',(.7,.62,.58)); [kir(g,(13.1,0,z),(13.1,H,z),.1,.1,PASK,I=0) for z in(2.7,4.0)]
        if g.L==0: [g.box((x+(i%4-1.5)*.31,.05+.055+(i//12)*.11,D+1.0+((i//4)%3)*.16),(.29,.10,.145),'TG',cok((1.12,.84,.70),g.u(.82,1.1))) for x in(-4.,4.,8.) for i in range(60) if r.random()<.97]
    else: yazi(g,0,H+1.55,D+.2,7.6,.95,4,k='Y2')
    return dict()
# ---- sınır kapısı: uzay kafes sundurma, memur kulübeleri, bariyerler
def gumruk(g):
    r=g.r; W,D=11.6,5.3; H=5.7; A=(-9,-3,3,9); g.L<2 and g.box((0,-.25,0),(23.2,.56,10.4),'SI',(.90,.90,.88)); 
    for k,x in enumerate(A):
        g.box((x,.16,0),(1.5,.34,10.5),'SI',(.95,.94,.90)); 
        if g.L==0: [g.box((x+s*.755,.2,z),(.012,.2,.62),'BP',SAR if j%2 else KOY) for s in(-1,1) for j,z in enumerate(np.arange(-4.9,5,.7))]
        for z in(-3.9,3.9):
            g.cyl((x,.3,z),(x,H,z),.16,n=[14,8,5][g.L],k='BP',t=(.60,.63,.66)); 
            if g.L<2: g.box((x,.38,z),(.5,.05,.5),'BP',CEL); [kir(g,(x,H-1.,z),(x+a*1.1,H+.05,z+b*.9),.08,.08,(.60,.63,.66),I=0) for a in(-1,1) for b in(-1,1)]; g.L==0 and [g.cyl((x+a*.18,.4,z+b*.18),(x+a*.18,.46,z+b*.18),.022,n=6,k='BP',t=GRI) for a in(-1,1) for b in(-1,1)]
        with g.at(tr(x,.33,-.4)):   # kulübe
            c=(.86,.87,.86); g.box((0,.5,0),(1.3,1.,2.4),'BP',c); g.box((0,2.32,0),(1.5,.16,2.7),'BP',MAV); g.box((0,2.18,0),(1.32,.14,2.42),'BP',c)
            for i,(a,w,m) in enumerate(dort(.65,1.2)):
                with g.at(m,ry(a)): q=w-.14; g.quad((-q/2,1.,-.03),(q/2,1.,-.03),(q/2,2.12,-.03),(-q/2,2.12,-.03),'CM',uv=[(0,0),(q,0),(q,1.12),(0,1.12)],win=r.randint(1,250),t=(min(1,q/2.55),1.12/2.55,1.)); [g.box((s*(w/2-.04),1.56,-.02),(.09,1.14,.09),'BP',c) for s in(-1,1)]; g.L==0 and i%2 and [g.box((-.2,1.56,0),(.045,1.12,.05),'BP',CEL),g.box((.35,1.02,.12),(.7,.04,.26),'BP',GRI)]
            if g.L==0: klima(g,0,2.75,.6) if 0 else g.box((0,2.62,-.3),(.7,.42,.6),'BP',BEY)
        # bariyer: gövde + kalkık kol
        with g.at(tr(x+.45,.33,2.6)):
            g.box((0,.52,0),(.34,1.04,.36),'BP',(.86,.42,.10)); s=1 if k<3 else 0
            if s:
                with g.at(tr(0,.92,.24),rz(1.20)):
                    n=8 if g.L==0 else 4; [g.box((.2+4.2*(j+.5)/n,0,0),(4.2/n,.10,.05),'BP',(.86,.86,.84) if j%2 else (.72,.16,.12)) for j in range(n)]; g.box((-.3,0,0),(.6,.2,.12),'BP',KOY)
        if g.L<2:   # ışıklı trafik lambası, uyarı, babalar
            boru(g,[(x-.45,.33,4.6),(x-.45,2.5,4.6)],.04,CEL); g.box((x-.45,2.75,4.6),(.3,.66,.2),'BP',KOY); [g.cyl((x-.45,2.75+q,4.7),(x-.45,2.75+q,4.72),.10,n=12,k='BY',t=c,win=w) for q,c,w in((.17,(.42,.06,.05),0),(-.17,(.30,.95,.45),255))]
            for z in(-5.05,5.05): lathe(g,[(0,.14),(.75,.14),(.86,.09),(.88,0)],'BP',SAR,12,m=tr(x,.33,z)@rz(PI/2)); g.L==0 and lathe(g,[(.35,.145),(.55,.145)],'BP',KOY,12,m=tr(x,.33,z)@rz(PI/2))
            k==1 and yazi(g,x,1.9,4.95,1.2,.36,7,.1875,.594,k='Y2'); k==2 and yazi(g,x,1.9,4.95,1.2,.36,7,.594,1,k='Y2')
    # sundurma: kafes + sac + alın bandı
    B=(.82,.84,.84)
    if g.L==0:
        X=np.linspace(-W+.5,W-.5,11); Z=np.linspace(-D+.4,D-.4,5)
        for z in Z: [g.cyl((a,H+.1,z),(b,H+.1,z),.032,n=5,k='BP',t=B,kap=False) for a,b in zip(X,X[1:])]
        for x in X: [g.cyl((x,H+.1,a),(x,H+.1,b),.032,n=5,k='BP',t=B,kap=False) for a,b in zip(Z,Z[1:])]
        for a,b in zip(X,X[1:]):
            for c,d in zip(Z,Z[1:]): m=((a+b)/2,H+.95,(c+d)/2); [g.cyl((x,H+.1,z),m,.022,n=4,k='BP',t=B,kap=False) for x in(a,b) for z in(c,d)]
        for x in X[::1]: [lathe(g,[(-.07,0),(-.04,.07),(.04,.07),(.07,0)],'BP',CEL,6,m=tr(x,H+.1,z)) for z in Z]
        for x in(-6,0,6): [ (g.box((x,H+.0,z),(1.3,.09,.22),'BP',CEL),g.quad((x-.62,H-.05,z-.09),(x+.62,H-.05,z-.09),(x+.62,H-.05,z+.09),(x-.62,H-.05,z+.09),'BY',(1,.97,.90),win=255)) for z in(-2.6,2.6)]
    g.box((0,H+1.05,0),(2*W,.08,2*D),'OL',(.72,.75,.77)); g.quad((-W,H+1.,-D),(W,H+1.,-D),(W,H+1.,D),(-W,H+1.,D),'OL',(.50,.52,.53))
    for i,(a,w,m) in enumerate(dort(W,D)):
        with g.at(m,ry(a)): g.box((0,H+.86,.0),(w+.12,.92,.10),'BP',(.88,.88,.86)); g.box((0,H+.62,.055),(w+.14,.16,.02),'BP',(.62,.14,.12)); i in(0,2) and yazi(g,0,H+1.82,.0,9.2,1.15,2,k='Y2',cer=CEL)
        if i==1 or i==3:
            continue
    if g.L==0: [olukboru(g,x+.0,.4,H+.3,3.9+.1) for x in(-9,9)]; [kir(g,(x,H+1.1,s*(D-.05)),(x,H+2.2,s*(D-.4)),.07,.07,CEL,I=0) for x in(-3.6,0,3.6) for s in(-1,1)]
    return dict()
SEHIR=dict(apart0=apart0,apart1=apart1,apart2=apart2,dukkan=dukkan,bina=bina,bina1=bina1,fabrika=fabrika,baca=baca,kule=kule,firin=firin,gumruk=gumruk)
# ---- kemerli duvar (revak) : ks göz merkezleri, rr yarıçap, ys kemer başlangıcı
def kemerli(g,x0,x1,H,ks,rr,ys,k='SI',t=BEYZ,der=.45,ic=None,y0=.0):
    T=K[k][1]; o=(g.r.random(),g.r.random()); Q=lambda *p:g.quad(*[(a,b,0) for a,b in p],k,t,uv=[(a/T+o[0],b/T+o[1]) for a,b in p]); n=[12,6,4][g.L]; e=x0; ic=ic or cok(t,.8)
    for x in ks:
        Q((e,y0),(x-rr,y0),(x-rr,ys),(e,ys)); Q((e,ys),(x-rr,ys),(x-rr,H),(e,H)); e=x+rr; A=[(x-rr*math.cos(j/n*PI),ys+rr*1.12*math.sin(j/n*PI)) for j in range(n+1)]
        for p,q in zip(A,A[1:]): Q(p,q,(q[0],H),(p[0],H)); g.quad((p[0],p[1],0),(p[0],p[1],-der),(q[0],q[1],-der),(q[0],q[1],0),k,ic)
        for s in(-1,1): P=[(x+s*rr,y0,0),(x+s*rr,y0,-der),(x+s*rr,ys,-der),(x+s*rr,ys,0)]; g.quad(*(P if s<0 else P[::-1]),k,ic)
    Q((e,y0),(x1,y0),(x1,ys),(e,ys)); Q((e,ys),(x1,ys),(x1,H),(e,H))
def kemerpen(g,x,y,w,h,z=0,t=BEYZ,ren=(.36,.30,.24)):   # kemerli pencere (alt orta nokta y): duvar yüzüne oturan taş söveli
    n=[10,5,3][g.L]; r_=w/2; A=[(x-r_*math.cos(j/n*PI),y+h+r_*1.1*math.sin(j/n*PI)) for j in range(n+1)]; g.put([(x,y+h,z+.015)]+[(a,b,z+.015) for a,b in [(x+r_,y)]+A[::-1]+[(x-r_,y)]],[(0,0,1)]*(n+4),[(0,0)]*(n+4),'BY',[[0,i+1,i+2] for i in range(n+2)]+[[0,n+3,1]],(.045,.055,.065))
    if g.L==2: return
    with g.suz():
        for p,q in zip(A,A[1:]): m=((p[0]+q[0])/2,(p[1]+q[1])/2); a=math.atan2(q[1]-p[1],q[0]-p[0]); l=math.hypot(q[0]-p[0],q[1]-p[1])
        for p,q in zip(A,A[1:]):
            a=math.atan2(q[1]-p[1],q[0]-p[0]); l=math.hypot(q[0]-p[0],q[1]-p[1])
            with g.at(tr((p[0]+q[0])/2,(p[1]+q[1])/2,z+.05),rz(a)): g.box((0,.07,0),(l+.05,.16,.12),'SI',t)
        [g.box((x+s*(r_+.07),y+h/2,z+.05),(.16,h,.12),'SI',t) for s in(-1,1)]; g.box((x,y-.06,z+.08),(w+.5,.13,.22),'SI',BGR)
        if g.L==0: [g.box((x-r_+w*i/4,y+(h+r_*.6)/2,z+.04),(.022,h+r_*(.9 if i==2 else .5),.022),'BP',KOY) for i in(1,2,3)]; [g.box((x,y+h*q,z+.04),(w,.022,.022),'BP',KOY) for q in(.25,.5,.75,1.)]; g.box((x,y+h,z+.03),(w,.05,.05),'RW',ren)
def cami(g):
    KUR=(.40,.46,.50); t=(1.10,1.07,.98); W=5.1; Zb=2.9; H=5.3; g.box((0,-.6,0),(10.6,1.7,10.6),'SI',BGR); Y=.25
    for i,(a,w,m) in enumerate(((0,2*W,tr(0,0,Zb)),(PI/2,W+Zb,tr(W,0,(Zb-W)/2)),(PI,2*W,tr(0,0,-W)),(-PI/2,W+Zb,tr(-W,0,(Zb-W)/2)))):
        with g.at(m,ry(a)):
            e=w/2; g.duvar(-e,e,Y,H,'SI',[(-.75,.75,Y,Y+2.6)] if i==0 else (),t,c=1.3); X=(-3.2,3.2) if i==0 else (-2.6,0,2.6) if i!=2 else (-3,3); [kemerpen(g,x,Y+.95,.95,1.55,0) for x in X]; [kemerpen(g,x,Y+3.65,.6,.45,0) for x in(X if i else ())]
            with g.suz(): g.L<2 and g.duvar(-e-.02,e+.02,Y-.05,.85,'TE',[(-.8,.8,0,1)] if i==0 else (),(.95,.92,.86),z=.05); g.box((0,H-.05,.12),(w+.4,.22,.34),'SI',BGR); g.box((0,H-.24,.06),(w+.2,.16,.2),'SI',BEYZ)
            g.L<2 and i!=0 and [g.box((s*(e-.25),(Y+H)/2,.05),(.5,H-Y,.14),'SI',cok(t,1.05)) for s in(-1,1)]
    g.box((0,H+.05,(Zb-W)/2),(2*W+.3,.12,W+Zb+.3),'BP',KUR); zc=(Zb-W)/2; n=[32,18,10][g.L]
    # köşe kubbecikleri, sekizgen kasnak, büyük kubbe
    R=3.55; lathe(g,[(H,R+.35),(H+.1,R+.35),(H+.1,R+.2),(H+1.35,R+.2),(H+1.38,R+.42),(H+1.55,R+.42),(H+1.58,R)],'SI',t,n if g.L else 16,m=tr(0,0,zc)@rz(PI/2))
    lathe(g,[(H+1.52+R*.92*math.sin(a),(R+.12)*math.cos(a)) for a in np.linspace(0,PI/2,[13,7,4][g.L])],'BP',KUR,n,m=tr(0,0,zc)@rz(PI/2))
    if g.L==0:
        for a in np.linspace(0,2*PI,24,endpoint=False):
            for b,c in zip(np.linspace(0,1.45,8),np.linspace(0,1.45,8)[1:]): g.cyl(*[((R+.13)*math.cos(q)*math.cos(a),H+1.52+(R*.92+.01)*math.sin(q),zc+(R+.13)*math.cos(q)*math.sin(a)) for q in(b,c)],.022,n=4,k='BP',t=cok(KUR,.9),kap=False)
    if g.L<2:
        for j in range(8):
            with g.at(tr(0,0,zc),ry((j+.5)*PI/4)): kemerpen(g,0,H+.35,.5,.5,R+.13)
    alem=lambda x,y,z,q=1.:(lathe(g,[(0,.05*q),(.12*q,.05*q),(.2*q,.13*q),(.32*q,.05*q),(.42*q,.09*q),(.52*q,.03*q),(.75*q,.025*q),(.76*q,0)],'BP',(.95,.70,.22),10,m=tr(x,y,z)@rz(PI/2)),g.L==0 and [g.cyl((x+.11*q*math.sin(a),y+.88*q-.11*q*math.cos(a),z),(x+.11*q*math.sin(b),y+.88*q-.11*q*math.cos(b),z),.017*q,n=5,k='BP',t=(.95,.70,.22)) for a,b in zip(np.linspace(-2.6,2.6,11),np.linspace(-2.6,2.6,11)[1:])])
    alem(0,H+1.5+R*.92,zc,1.25)
    for x in(-4.2,4.2):
        for z in(zc-3.1,zc+3.1): lathe(g,[(H+.1,.72),(H+.45,.72),(H+.5,.8)]+[(H+.5+.72*math.sin(a),.78*math.cos(a)) for a in np.linspace(0,PI/2,5)],'BP',KUR,14,m=tr(x,0,z)@rz(PI/2)) if g.L<2 else 0
    # son cemaat yeri: üç kemerli revak, üç küçük kubbe
    with g.at(tr(0,0,5.05)): kemerli(g,-W,W,4.1,(-3.35,0,3.35),1.25,2.15,t=t,y0=Y); g.box((0,4.12,.04),(2*W+.3,.18,.34),'SI',BGR)
    for s in(-1,1):
        with g.at(tr(s*W,0,3.95),ry(s*PI/2)): kemerli(g,-1.1,1.1,4.1,(0,),.72,2.15,t=t,y0=Y); g.box((0,4.12,.04),(2.3,.18,.34),'SI',BGR)
    g.quad((-W,Y+.02,5.0),(W,Y+.02,5.0),(W,Y+.02,2.9),(-W,Y+.02,2.9),'TE',(1.1,1.08,1.)); g.box((0,4.2,3.98),(2*W+.1,.14,2.3),'BP',KUR); g.quad((-W,4.1,2.9),(W,4.1,2.9),(W,4.1,5.),(-W,4.1,5.),'SI',t)
    for x in(-3.35,0,3.35): lathe(g,[(4.25,1.12),(4.5,1.12)]+[(4.5+.72*math.sin(a),1.08*math.cos(a)) for a in np.linspace(0,PI/2,[7,4,3][g.L])],'BP',KUR,[20,12,8][g.L],m=tr(x,0,3.98)@rz(PI/2)); g.L==0 and alem(x,5.2,3.98,.55)
    dkapi(g,0,Y,1.5,2.6,Zb,(.36,.24,.15)); g.L<2 and [g.box((0,Y+3.02,Zb+.04),(2.2,.5,.10),'TE',(1.15,1.12,1.05)),g.box((0,Y+3.02,Zb+.1),(1.7,.3,.03),'BP',(.16,.36,.28))]; [g.box((0,Y-.11-j*.09,5.2+j*.28),(3.,.12,.32),'SI',BGR) for j in range(2)]
    if g.L==0: [g.box((s*1.6,Y+.5,Zb+.25),(1.1,.95,.34),'RW',(.62,.44,.30)) for s in(1,)]; [g.box((1.6+(q-1)*.33,Y+.3+p*.42,Zb+.44),(.24,.09,.12),'BR',c) for q in range(3) for p,c in enumerate(((.18,.16,.15),(.42,.26,.16)))]; lamba(g,-1.1,Y+2.6,Zb)
    # minare
    mx,mz=6.,4.; M=lambda P,k,c,q=n:lathe(g,P,k,c,[16,12,8][g.L],m=tr(mx,0,mz)@rz(PI/2)); g.box((mx,2.2,mz),(2.2,6.,2.2),'TE',(1.12,1.08,1.)); g.box((mx,5.25,mz),(2.4,.2,2.4),'SI',BGR)
    M([(5.3,1.32),(6.5,.86)],'SI',t); yy=np.linspace(6.5,14.2,[8,4,1][g.L]+1); [M([(a,.84-.012*(a-6.5)),(b,.84-.012*(b-6.5))],'SI',cok(t,g.u(.95,1.03))) for a,b in zip(yy,yy[1:])]; M([(6.45,.92),(6.65,.92),(6.7,.84)],'SI',BGR)
    M([(14.0,.76),(14.2,.86),(14.35,.86),(14.45,1.0),(14.6,1.0),(14.7,1.16),(14.86,1.3),(15.0,1.3),(15.0,.7)],'SI',BEYZ); M([(15.0,1.27),(15.85,1.27),(15.85,1.18),(15.0,1.18)],'SI',t); M([(15.85,1.32),(15.92,1.32),(15.92,1.14),(15.85,1.14)],'SI',BGR); M([(15.,.66),(17.4,.62),(17.45,.78),(17.6,.80),(17.62,.76)],'SI',t); M([(17.6,.80),(18.3,.62),(20.6,.05),(20.62,0)],'BP',KUR); alem(mx,20.5,mz,.8)
    g.L==0 and [lathe(g,[(0,.03),(.12,.05),(.34,.17)],'BP',GRI,10,m=tr(mx+math.cos(a)*.75,16.6,mz+math.sin(a)*.75)@ry(-a)) for a in(.6,2.6,4.6)]; g.L<2 and dkapi(g,0,0,.01,.01) if 0 else 0
    return dict()
# ---- meydan saat kulesi: kesme taş gövde, dört yüzlü saat, kurşun külah
def saat(g):
    T=(1.12,1.08,.98); KUR=(.40,.46,.50); g.box((0,-.2,0),(4.4,1.2,4.4),'TE',(.95,.92,.86)); g.box((0,.5,0),(4.,.35,4.),'TE',T)
    kat=((.6,4.6,1.65),(4.6,9.4,1.42),(9.4,13.2,1.25))
    for j,(a,b,w) in enumerate(kat):
        for i,(q,l,m) in enumerate(dort(w,w)):
            with g.at(m,ry(q)):
                g.duvar(-w,w,a,b,'TE',(),T,c=1.2); 
                if j==0: i==0 and dkapi(g,0,.68,1.0,2.2,.06,(.34,.23,.15)); i and kemerpen(g,0,1.6,.6,1.2,0,T); i==0 and g.L<2 and kemerpen(g,0,3.35,.4,.35,0,T)
                elif j==1: kemerpen(g,0,5.6,.5,1.5,0,T); g.L<2 and kemerpen(g,0,8.0,.34,.45,0,T)
                else:   # saat yüzü
                    g.cyl((0,11.3,.0),(0,11.3,.09),1.02,n=[32,16,10][g.L],k='BP',t=KOY); g.cyl((0,11.3,.08),(0,11.3,.115),.9,n=[32,16,10][g.L],k='BY',t=(1.,.97,.88),win=255)
                    if g.L<2:
                        for h in range(12): c=h*PI/6; g.cyl((.76*math.sin(c),11.3+.76*math.cos(c),.12),((.64 if h%3 else .56)*math.sin(c),11.3+(.64 if h%3 else .56)*math.cos(c),.12),.022 if h%3 else .035,n=4,k='BP',t=(.08,.08,.08))
                        for c,l_,k in((-.95,.46,.036),(1.05,.70,.024)): g.cyl((-.1*math.sin(c),11.3-.1*math.cos(c),.14),(l_*math.sin(c),11.3+l_*math.cos(c),.14),k,k*.5,n=5,k='BP',t=(.07,.07,.07))
                with g.suz(): g.L<2 and [g.box((s*(w-.16),(a+b)/2,.03),(.34,b-a,.1),'TE',cok(T,1.05)) for s in(-1,1)]
        g.box((0,b-.02,0),(2*w+.62,.18,2*w+.62),'SI',BGR); g.L<2 and g.box((0,b-.2,0),(2*w+.36,.2,2*w+.36),'SI',BEYZ)
    # çan köşkü ve külah
    for x in(-1.05,1.05):
        for z in(-1.05,1.05): g.box((x,14.15,z),(.36,1.9,.36),'TE',T)
    g.box((0,15.15,0),(2.9,.2,2.9),'SI',BGR); q=1.55; ap=(0,17.7,0); C=[(-q,15.25,q),(q,15.25,q),(q,15.25,-q),(-q,15.25,-q)]
    for a,b in zip(C,C[1:]+C[:1]): m=V((a[0]+b[0])/2,0,(a[2]+b[2])/2); nn=m/np.linalg.norm(m)*.85+V(0,.52,0); g.put([a,b,ap],[nn]*3,[(0,0),(1.2,0),(.6,1.1)],'BP',[[0,1,2]],KUR)
    lathe(g,[(17.6,.10),(17.85,.10),(17.95,.18),(18.1,.06),(18.4,.02),(18.4,0)],'BP',(.95,.70,.22),10,m=rz(PI/2)); g.L<2 and lathe(g,[(13.6,.42),(13.66,.42),(13.85,.30),(14.3,.24),(14.42,.10),(14.45,0)],'BP',(.72,.52,.24),16,m=rz(PI/2))
    return dict()
# ---- inşaat: betonarme karkas, filiz demirleri, yarım örülmüş tuğla, iskele, kalıp dikmeleri
def insaat(g):
    r=g.r; BK_=(.90,.89,.86); X=(-7.4,-2.5,2.5,7.4); Z=(-5.2,0,5.2); h=3.3; g.box((0,-.6,0),(16.4,1.36,12.),'SI',BK_)
    for f in range(4):
        y=.08+f*h
        for x in X:
            for z in Z:
                ht=h-.3 if f<3 else (0 if (x>0 and z>0) else 1.1 if x>0 else 0)
                if ht: g.box((x,y+ht/2,z),(.42,ht,.42),'SI',cok(BK_,r.uniform(.92,1.04)))
                if f==3 and g.L==0: [g.cyl((x+a*.14,y+ht-.1,z+b*.14),(x+a*.14+r.uniform(-.05,.05),y+ht+r.uniform(.8,1.1),z+b*.14+r.uniform(-.05,.05)),.011,n=4,k='BP',t=PASK,kap=False) for a in(-1,0,1) for b in(-1,0,1) if a or b]
        if f<3:
            g.box((0,y+h-.12,0),(15.7,.24,11.3),'SI',cok(BK_,.96))
            if g.L<2: [g.box((0,y+h-.36,z),(15.2,.28,.34),'SI',BK_) for z in Z]
    def orgu(x0,x1,z,y,ht,bos=(),ax=0):   # tuğla dolgu
        with g.at(tr(0,y,0),*( [ry(PI/2)] if ax else [])):
            g.duvar(x0,x1,0,ht,'TG',bos,(1.2,.98,.86),z=z,c=1.4)
            with g.at(tr(0,0,2*z),ry(PI)) if 0 else g.at(tr(0,0,0)): 
                for a,b,c,d in [(x0,x1,0,ht)] if not bos else []: g.quad((b,c,z-.2),(a,c,z-.2),(a,d,z-.2),(b,d,z-.2),'TG',(1.1,.9,.8))
                if bos:
                    b=bos[0]; [g.quad((q,c,z-.2),(p,c,z-.2),(p,d,z-.2),(q,d,z-.2),'TG',(1.1,.9,.8)) for p,q,c,d in((x0,b[0],0,ht),(b[1],x1,0,ht),(b[0],b[1],b[3],ht),(b[0],b[1],0,b[2])) if q-p>.01 and d-c>.01]
            if not bos: g.quad((x0,ht,z),(x1,ht,z),(x1,ht,z-.2),(x0,ht,z-.2),'TG',(1.1,.9,.8))
    P=lambda x:[(x-.8,x+.8,.95,2.3)]; G_=.08
    orgu(-7.2,-2.7,-5.05,G_,3.,P(-5.)); orgu(-2.3,2.3,-5.05,G_,3.,P(0)); orgu(2.7,7.2,-5.05,G_,3.,P(5.)); orgu(-7.2,-2.7,-5.05,G_+h,3.,P(-5.)); orgu(-2.3,2.3,-5.05,G_+h,1.6); orgu(-7.2,-2.7,5.35,G_,3.,P(-5.)); orgu(2.7,7.2,5.35,G_,2.1)
    orgu(-5.,-.2,7.55,G_,3.,P(-2.6),1); orgu(.2,5.,7.55,G_,1.3,(),1); orgu(.2,5.,-7.35,G_,3.,P(2.6),1); orgu(-5.,-.2,-7.35,G_+h,2.2,(),1)
    if g.L<2:   # kalıp dikmeleri (2. kat) ve merdiven
        [g.cyl((x,.1+2*h,z),(x,2*h+h-.2,z),.045,n=5,k='BP',t=(.72,.34,.16)) for x in np.arange(-6.4,7,1.6) for z in(-3.6,-1.6,1.6,3.6)]; [g.box((0,3*h-.24,z),(14.8,.12,.12),'RW',(.92,.76,.54)) for z in(-3.6,-1.6,1.6,3.6)]
        for f in range(2): y=.08+f*h; n=16; [g.box((3.1+j*.27-.0,y+(j+.5)*h/n-.1,-2.6),(.3,h/n+.2,1.2),'SI',BK_) for j in range(n)]
    # iskele: ön yüz
    zi=6.9
    for x in np.linspace(-8.,8.,8 if g.L<2 else 3):
        for z in((zi-.95,zi) if g.L<2 else (zi,)): g.cyl((x,0,z),(x,11.4,z),.026,n=5 if g.L==0 else 3,k='BP',t=(.80,.62,.20),kap=False)
    for y in(2.,4.,6.,8.,10.):
        g.L<2 and [g.cyl((-8.1,y+q,z),(8.1,y+q,z),.022,n=4,k='BP',t=(.80,.62,.20),kap=False) for z in(zi-.95,zi) for q in((0,1.) if z==zi else (0,))]
        if g.L==0:
            for x in np.arange(-7.9,7.8,2.65): [g.tahta((x+1.3+r.uniform(-.1,.1),y+.05,zi-.78+j*.24),(2.75,.04,.22),(.90,.76,.56)) for j in range(4)]
        else: g.box((0,y+.05,zi-.45),(16,.05,.92),'RW',(.90,.76,.56))
    if g.L==0:
        XX=np.linspace(-8,8,8); [g.cyl((XX[j],y,zi+.02),(XX[j+1],y+2.,zi+.02),.018,n=4,k='BP',t=(.80,.62,.20),kap=False) for j,y in((0,0),(1,2),(2,4),(3,6),(4,8),(6,0),(5,2),(4,4),(3,8))]
        # yeşil güvenlik filesi ve malzeme
        for a in range(8):
            for b in range(3): f=lambda u,v:(-8+u*.86,4.+v*2.,zi+.07+.05*math.sin(u*2.1+v*1.3)); g.quad(f(a,b),f(a+1,b),f(a+1,b+1),f(a,b+1),'BR',(.15,.29,.22)); g.quad(f(a+1,b),f(a,b),f(a,b+1),f(a+1,b+1),'BR',(.13,.26,.20))
        palet(g,-5.,.1,2.4,.2,'cuval',.9); palet(g,.6,.1,3.,-.1); [g.box((.6+(i%4-1.5)*.28,.30+(i//12)*.19,3.+(i//4%3-1)*.29),(.27,.18,.28),'TG',cok((1.2,.92,.76),r.uniform(.85,1.05))) for i in range(48)]; [g.cyl((x_,.14+(j%3)*.05,-1.+j*.05),(x_+7.,.14+(j%3)*.05,-1.+j*.05),.014,n=4,k='BP',t=PASK) for j in range(9) for x_ in(-6.5,)]
    return dict()
SEHIR.update(cami=cami,saat=saat,insaat=insaat)
