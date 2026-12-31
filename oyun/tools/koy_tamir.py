# Tamir atölyesi (koy_kit ile): soldaki yüksek bölmeye tır ya da kamyon girer; ikinci bölmede motoru sökülmüş araba, sağda yazıhane.
# BOLGE=3 python koy_paket.py <assets> -> assets/tamir.js. Taban: x -8.7..8.7, z -9..5, ön yüz +z. Çalışma ekseni x = -5.1
from koy_sanayi import *
SX0,SX1,Z0,Z1,H,RY=-8.7,3.3,-9.,5.,5.9,1.75; AX=-5.1
SVA=(1.10,1.06,.96); LEKE=(.16,.15,.145)
def leke(g,x,z,r,y=.075,n=9,t=LEKE):   # yerde yağ lekesi
    P=[(x,y,z)]+[(x+r*g.u(.6,1.15)*math.cos(i/n*2*PI),y,z+r*g.u(.45,.95)*math.sin(i/n*2*PI)) for i in range(n)]; g.put(P,[(0,1,0)]*(n+1),[(p[0]/2.4,p[2]/2.4) for p in P],'BT',[[0,(i+1)%n+1,i+1] for i in range(n)],t)
def tezgah(g,x,z,w,a=0,t=MAV):   # iş tezgâhı: kalın tahta tabla, çelik ayak, alt raf; mengene ve takım
    with g.at(tr(x,0,z),ry(a)):
        for i in range([3,1,1][g.L]): n=[3,1,1][g.L]; g.tahta((0,.88,-.3+.6*(i+.5)/n),(w,.07,.6/n-.008),(.62,.50,.40))
        if g.L==2: g.box((0,.44,0),(w*.96,.8,.5),'BP',cok(t,.5)); return
        for q in(-1,1):
            for b in(-1,1): g.box((q*(w/2-.07),.43,b*.25),(.07,.86,.07),'BP',t)
            g.box((q*(w/2-.07),.2,0),(.05,.05,.5),'BP',t)
        g.box((0,.22,0),(w-.12,.035,.5),'PS',PASK); g.box((0,.78,.27),(w-.1,.12,.03),'BP',t)
        if g.L: return
        r=g.r; m=w/2
        g.box((m-.35,1.0,.12),(.16,.16,.30),'BP',(.22,.36,.52)); g.box((m-.35,1.08,.24),(.20,.07,.05),'PS',(.7,.7,.7)); g.cyl((m-.35,1.0,.28),(m-.35,1.0,.46),.014,n=6,k='BP',t=CEL); g.cyl((m-.45,1.0,.46),(m-.25,1.0,.46),.008,n=5,k='BP',t=CEL)
        for i in range(max(2,int(w/.55))):
            q=-m+.3+i*.5; s=r.random()
            if q>m-.6: break
            if s<.3: g.box((q,1.03,-.08),(.34,.22,.22),'BP',r.choice([KIR,MAV,YES])); g.box((q,1.16,-.08),(.12,.04,.03),'BY',KOY)
            elif s<.5: varil(g,q,.915,-.1,r.choice([SAR,KIR,YES])) if 0 else g.cyl((q,.915,-.1),(q,1.14,-.1),.085,n=12,k='BP',t=r.choice([SAR,KIR,GRI]))
            elif s<.75: g.cyl((q,.95,0),(q+.05,.95,.02),.11,n=12,k='PS',t=(.7,.66,.62)); g.cyl((q+.2,.93,.1),(q+.2,.99,.1),.05,n=8,k='PS',t=(.6,.6,.6))
            else: [g.box((q+.05*j,.922,.08+.02*j),(.025,.012,.24+.05*j),'BP',(.66,.66,.66)) for j in range(4)]
        for i in range(max(2,int(w/.6))): q=-m+.35+i*.55; r.random()<.8 and g.box((q,.24+.13,0),(.36,.24,.34),'KT' if r.random()<.5 else 'BP',r.choice([(.7,.6,.5),YES,KIR,GRI]))
def pano(g,x,y,z,w,h,a=0):   # takım panosu: anahtarlar, çekiçler, testere, kayışlar
    with g.at(tr(x,y,z),ry(a)):
        g.box((0,0,.02),(w,h,.03),'KT',(.62,.55,.46))
        if g.L: return
        r=g.r; q=-w/2+.14
        while q<w/2-.1:
            s=r.random(); y0=h/2-.1
            if s<.5:
                L=r.uniform(.2,.42); g.box((q,y0-L/2,.045),(.028,L,.012),'BP',(.70,.71,.72)); [g.cyl((q,y0-L*e,.038),(q,y0-L*e,.054),.032,n=8,k='BP',t=(.70,.71,.72)) for e in(0,1)]; q+=.11
            elif s<.65: g.cyl((q,y0-.4,.05),(q,y0,.05),.014,n=6,t=(.8,.6,.4)); g.box((q,y0-.02,.06),(.15,.05,.05),'PS',(.55,.55,.55)); q+=.2
            elif s<.8: lathe(g,[(-.012,.16),(.012,.16),(.012,.14),(-.012,.14),(-.012,.16)],'BY',(.08,.08,.08),16,m=tr(q+.12,y0-.18,.05)@ry(PI/2)); q+=.34
            else: g.box((q+.05,y0-.2,.05),(.05,.38,.01),'BP',(.75,.75,.75)); g.box((q+.05,y0-.42,.05),(.07,.12,.03),'BP',KIR); q+=.2
        g.box((0,-h/2+.12,.09),(w-.1,.02,.16),'KT',(.6,.5,.42)); [g.cyl((-w/2+.15+i*.17,-h/2+.13,.09),(-w/2+.15+i*.17,-h/2+.13+r.uniform(.1,.2),.09),.045,n=8,k='BP',t=r.choice([KIR,SAR,MAV,GRI,YES])) for i in range(int((w-.2)/.17)) if r.random()<.8]
def raf(g,x,z,w,h,a=0,kat=4):   # yedek parça rafı
    with g.at(tr(x,0,z),ry(a)):
        for q in(-1,1):
            for b in(-1,1) if g.L<2 else (1,): g.box((q*(w/2-.03),h/2,b*.24),(.05,h,.05),'BP',MAV)
        for i in range(kat):
            y=.15+i*(h-.25)/(kat-1); g.box((0,y,0),(w,.03,.52),'PS',(.68,.64,.62))
            if g.L==2 or i==kat-1 and g.L: continue
            q=-w/2+.05; r=g.r
            while q<w/2-.22:
                e=r.uniform(.2,.42); hh=r.uniform(.14,.34); s=r.random(); m=min(q+e,w/2-.05)-q
                if s<.55: g.box((q+m/2,y+.016+hh/2,0),(m-.03,hh,.4),'KT' if r.random()<.55 else 'BP',r.choice([(.82,.68,.5),(.74,.62,.46),KIR,MAV,GRI]))
                elif s<.75 and g.L==0: g.cyl((q+m/2,y+.016,0),(q+m/2,y+.016+hh,0),min(.14,m/2-.01),n=12,k='BP',t=r.choice([SAR,GRI,KIR,YES]))
                elif s<.9 and g.L==0: lathe(g,[(0,.03),(0,.15),(.05,.15),(.05,.06),(.12,.06),(.12,.03)],'PS',(.7,.62,.56),14,m=tr(q+m/2,y+.017,0)@rz(PI/2))
                q+=e
def motor(g,x,y,z,a=0,t=(.42,.46,.44)):   # altı silindirli dizel motor bloğu
    with g.at(tr(x,y,z),ry(a)):
        g.box((0,0,0),(.46,.50,1.05),'PS',cok(t,1.3)); g.box((0,-.36,.02),(.36,.24,.92),'PS',(.30,.29,.28))
        if g.L==2: return
        for i in range(6 if g.L==0 else 0): g.box((0,.30,-.42+i*.165),(.34,.12,.14),'BP',(.52,.18,.14)); g.cyl((-.27,.12,-.42+i*.165),(-.42,.08,-.42+i*.165),.035,n=7,k='PS',t=(.62,.50,.42))
        g.cyl((-.44,.08,-.48),(-.44,.08,.48),.06,n=9,k='PS',t=(.60,.48,.40)); g.cyl((0,-.1,.53),(0,-.1,.62),.15,n=14,k='PS',t=(.5,.5,.5)); g.cyl((.02,.18,.53),(.02,.18,.60),.10,n=12,k='PS',t=(.55,.55,.55)); g.cyl((0,-.02,-.62),(0,-.02,-.52),.25,n=16,k='PS',t=(.45,.45,.45))
        g.cyl((.32,-.02,-.2),(.32,-.02,.16),.08,n=10,k='BP',t=(.35,.35,.36)); g.cyl((.31,-.3,.25),(.31,-.06,.25),.07,n=10,k='BP',t=SAR)
def vincg(g,x,z,a=0,t=KIR):   # motor vinci: ayaklar, direk, kol, hidrolik, zincir
    with g.at(tr(x,0,z),ry(a)):
        for s in(-1,1): g.box((s*.42,.13,.75),(.08,.09,1.7),'BP',t); g.L==0 and [g.cyl((s*.42-.03,.05,b),(s*.42+.03,.05,b),.05,n=8,k='BY',t=(.1,.1,.1)) for b in(-.05,1.52)]
        g.box((0,.14,-.05),(.95,.1,.12),'BP',t); g.box((0,.98,-.05),(.11,1.7,.11),'BP',t); kir(g,(0,1.80,-.08),(0,2.02,1.42),.09,.11,t,I=0)
        if g.L<2: g.cyl((0,.55,.03),(0,1.86,.62),.045,n=9,k='BP',t=KOY); g.cyl((0,2.0,1.36),(0,1.52,1.36),.014,n=5,k='BP',t=CEL); [g.cyl((0,1.52,1.36),(s*.18,1.24,1.36+b*.3),.010,n=4,k='BP',t=CEL) for s in(-1,1) for b in(-1,1)]
        motor(g,0,.93,1.36)
def tup(g,x,z,a=0):   # oksijen ve asetilen tüpü arabası, hortum ve şalomo
    with g.at(tr(x,0,z),ry(a)):
        for s,t,h in((-1,(.20,.34,.56),1.36),(1,(.62,.20,.14),1.1)): lathe(g,[(0,.0),(0,.115),(h*.86,.115),(h*.95,.08),(h,.035),(h+.1,.035),(h+.1,0)],'BP',t,12 if g.L==0 else 7,m=tr(s*.14,.14,0)@rz(PI/2))
        g.box((0,.12,0),(.6,.04,.32),'BP',KOY)
        if g.L: return
        [g.cyl((s*.32,.14,-.12),(s*.37,.14,-.12),.14,n=12,k='BY',t=(.09,.09,.09)) for s in(-1,1)]; boru(g,[(-.24,.1,-.14),(-.24,1.15,-.2),(.24,1.15,-.2),(.24,.1,-.14)],.016,KOY); lathe(g,[(-.02,.20),(.02,.20),(.02,.15),(-.02,.15),(-.02,.20)],'BY',(.5,.10,.08),16,m=tr(0,.85,-.2)@ry(PI/2))
def kompresor(g,x,z,a=0):
    with g.at(tr(x,0,z),ry(a)):
        lathe(g,[(-.65,0),(-.65,.16),(-.55,.25),(.55,.25),(.65,.16),(.65,0)],'BP',KIR,16 if g.L==0 else 8,m=tr(0,.42,0)); g.box((-.2,.80,0),(.42,.30,.32),'BP',(.35,.36,.37)); g.cyl((.26,.80,-.14),(.26,.80,.14),.13,n=12,k='BP',t=MAV)
        if g.L==0: g.cyl((-.2,.85,.2),(-.2,.85,.24),.21,n=16,k='BP',t=KOY); g.box((.03,.86,.27),(.5,.40,.02),'PS',(.6,.56,.5)); [g.box((s*.45,.1,b*.14),(.05,.2,.05),'BP',KOY) for s in(-1,1) for b in(-1,1)]; g.cyl((.5,.62,0),(.5,.74,0),.04,n=8,k='BP',t=SAR)
def dolap(g,x,z,a=0,t=KIR):   # tekerlekli takım dolabı
    with g.at(tr(x,0,z),ry(a)):
        g.box((0,.52,0),(.72,.80,.46),'BP',t); g.box((0,.94,0),(.74,.03,.48),'BY',(.10,.10,.10))
        if g.L: return
        for i in range(5): y=.20+i*.15; g.box((0,y,.236),(.66,.135,.012),'BP',cok(t,1.1)); g.box((0,y+.045,.25),(.5,.014,.02),'BP',(.8,.8,.8))
        [g.cyl((s*.28-.02,.06,b*.17),(s*.28+.02,.06,b*.17),.06,n=8,k='BY',t=(.1,.1,.1)) for s in(-1,1) for b in(-1,1)]; g.box((.42,.8,0),(.02,.03,.36),'BP',GRI); [g.box((-.2+i*.1,.962,.02*i),(.024,.012,.25),'BP',(.7,.7,.7)) for i in range(4)]
def tavanlamba(g,x,y,z,ip=.5):   # sarkan fabrika lambası; gece yanar
    if g.L==2: return
    g.cyl((x,y+ip,z),(x,y,z),.010,n=4,k='BY',t=(.08,.08,.08)); lathe(g,[(0,.05),(.08,.08),(.22,.27),(.24,.27)],'BP',YES,14 if g.L==0 else 8,m=tr(x,y,z)@rz(-PI/2)); g.cyl((x,y-.24,z),(x,y-.20,z),.12,n=10,k='BY',t=(1,.95,.8),win=255)
def tamir(g):
    r=g.r; X=(SX0+SX1)/2; W=(SX1-SX0)/2; D=(Z1-Z0); ZM=(Z0+Z1)/2; L=g.L
    # döşeme: çatlak, yağlı beton; giriş rampası ve park çizgileri
    n=[5,2,1][L]; m=[6,3,1][L]
    for i in range(n):
        for j in range(m): x0,x1=SX0+(8.7-SX0)*i/n,SX0+(8.7-SX0)*(i+1)/n; z0,z1=Z0+D*j/m,Z0+D*(j+1)/m; v=g.u(.80,.98); g.quad((x0,.07,z1),(x1,.07,z1),(x1,.07,z0),(x0,.07,z0),'BT',(v,v*.98,v*.95),uv=[(p[0]/2.4,-p[1]/2.4) for p in((x0,z1),(x1,z1),(x1,z0),(x0,z0))])
    g.box((X,-.27,Z1+.25),(2*W,.64,.55),'BT',(.9,.88,.85)); g.box((0,-.45,ZM),(17.9,.9,D+.1),'BT',(.8,.78,.75),yuz='xXzZ')
    if L<2:
        for s in(-1,1):
            for i in range(7 if L==0 else 1):
                l=1.55 if L==0 else 13.; zz=Z1+.1-.9-i*2.0 if L==0 else ZM; r.random()<.93 and g.box((AX+s*1.72,.072,zz),(.12,.012,l),'BP',(.92,.68,.10))
        g.box((AX,.073,-7.55),(3.6,.012,.14),'BP',(.92,.68,.10)); [g.box((AX+s*.95,.10,-7.3),(.5,.16,.2),'BY',(.75,.58,.10)) for s in(-1,1)]   # tekerlek takozu çizgisi
        for x,z,R in((AX,-5.8,.9),(AX+.6,-3.0,.6),(AX-.7,.4,.5),(.7,-.9,.8),(-1.,2.8,.55),(AX+1.9,-7.9,.5),(1.6,2.2,.35)): leke(g,x,z,R)
    # ana salon duvarları
    KA=(-7.95,-2.25,.03,5.05); KB=(-1.45,2.95,.03,4.15); pa=[(-3.6,3.0,2.6,1.2),(.6,3.0,2.6,1.2),(4.4,3.0,2.2,1.2)]
    for i,(w0,w1,mt) in enumerate(((SX0,SX1,tr(0,0,Z1)),(-5.,9.,tr(SX1,0,0)@ry(PI/2)),(-SX1,-SX0,tr(0,0,Z0)@ry(PI)),(Z0,Z1,tr(SX0,0,0)@ry(-PI/2)))):
        with g.at(mt):
            P=[] if i==0 else [(6.6,4.3,2.6,1.0)] if i==1 else [(-1.2,4.2,2.4,1.1),(3.0,4.2,2.4,1.1),(6.4,4.2,2.4,1.1)] if i==2 else [(-6.6,3.7,2.6,1.3),(-2.0,3.7,2.6,1.3),(2.6,3.7,2.6,1.3)]
            b=[KA,KB] if i==0 else bosluk(P); 
            g.duvar(w0,w1,.03,1.25,'TG',b,(1.08,1.02,.98),z=.05); g.duvar(w0,w1,1.25,H,'SI' if i in(0,3) else 'OL',b,SVA if i in(0,3) else (.72,.76,.76),z=.02)
            g.quad(*[(x,y,-.10) for x,y in((w1,.03),(w0,.03),(w0,1.25),(w1,1.25))],'TG',(.80,.74,.70)) if i else 0
            if i:   # iç yüz: badanalı, altı kirli yeşil boya
                bb=b; T=2.4
                g.duvar(w0,w1,.03,1.7,'SI',bb,(.34,.46,.40),z=-.12); 
            [dpen(g,*p,ren=YES,pan=(4,2),iz=0) for p in P]
            if L<2 and i: g.box(((w0+w1)/2,1.27,.06),(w1-w0+.1,.08,.14),'SI',BGR); g.box(((w0+w1)/2,H-.1,.05),(w1-w0+.1,.24,.16),'SI',BGR)
    for i,(w0,w1,mt) in enumerate(((-5.,9.,tr(SX1-.13,0,0)@ry(-PI/2)),(SX0,SX1,tr(0,0,Z0+.13)),(Z0,Z1,tr(SX0+.13,0,0)@ry(PI/2)))):   # iç yüzler (tek yüzlü duvarın arkası)
        with g.at(mt):
            q0,q1=(w0,w1) if i==1 else ((Z0,Z1) if i==0 else (-Z1,-Z0)); P=[(-1.2*-1,4.2,2.4,1.1),(-3.0,4.2,2.4,1.1),(-6.4,4.2,2.4,1.1)] if i==1 else [(-6.6,4.3,2.6,1.0)] if i==0 else [(6.6,3.7,2.6,1.3),(2.0,3.7,2.6,1.3),(-2.6,3.7,2.6,1.3)]
            b=bosluk(P); g.duvar(q0,q1,.03,1.65,'SI',b,(.42,.56,.48)); g.duvar(q0,q1,1.65,H,'SI',b,(1.02,1.0,.94)); L==0 and g.box(((q0+q1)/2,1.66,.0),(q1-q0,.04,.02),'BP',(.75,.22,.14))
            for p in P: g.quad((p[0]-p[2]/2,p[1]-p[3]/2,-.02),(p[0]+p[2]/2,p[1]-p[3]/2,-.02),(p[0]+p[2]/2,p[1]+p[3]/2,-.02),(p[0]-p[2]/2,p[1]+p[3]/2,-.02),'BY',(.62,.70,.74),win=255 if 0 else 0); L==0 and [g.box((p[0]-p[2]/2+p[2]*j/4,p[1],.0),(.03,p[3],.03),'BP',YES) for j in range(1,4)]
    # ön cephenin içi ve kapı kasaları
    for x0,x1,y0,y1 in((SX0,KA[0],0,H),(KA[1],KB[0],0,H),(KB[1],SX1,0,H),(KA[0],KA[1],KA[3],H),(KB[0],KB[1],KB[3],H)): g.quad((x1,y0+.03,Z1-.2),(x0,y0+.03,Z1-.2),(x0,y1,Z1-.2),(x1,y1,Z1-.2),'SI',(.9,.88,.82))
    for K_ in(KA,KB):
        for s,x in((1,K_[0]),(-1,K_[1])): g.box((x+s*.05,K_[3]/2,Z1-.10),(.12,K_[3],.34),'BP',(.26,.27,.28)); L<2 and [g.box((x+s*.02,.25+j*.32,Z1+.085),(.20,.16,.02),'BY',(.95,.72,.08) if j%2 else (.07,.07,.07)) for j in range(5)]
        g.box(((K_[0]+K_[1])/2,K_[3]+.02,Z1-.10),(K_[1]-K_[0]+.1,.14,.34),'BP',(.26,.27,.28))
    # sarılı kepenkler (içeride üstte) ve yarım inik ikinci kepenk
    g.cyl((KA[0],5.35,Z1-.42),(KA[1],5.35,Z1-.42),.24,n=12 if L==0 else 6,k='KL',t=(.62,.74,.80)); g.box(((KA[0]+KA[1])/2,5.02,Z1-.12),(KA[1]-KA[0]-.1,.10,.05),'BP',(.3,.4,.46))
    kepenk(g,(KB[0]+KB[1])/2,.03,KB[1]-KB[0],KB[3]-.03,Z1,(.72,.42,.30),.62)
    # çelik iskelet: direkler, makaslar, aşıklar, köprülü vinç rayı
    ZK=(-8.75,-4.4,.0,4.65) if L==0 else (-8.75,4.65)
    for z in ZK:
        for x in(SX0+.32,SX1-.32): kir(g,(x,.03,z),(x,H,z),.18,.22,(.34,.42,.46),ust=(1,0,0))
        makas(g,SX0+.1,SX1-.1,z,H-.02,RY-.12,(.40,.46,.50),8,.10)
    if L<2:
        for z in(-4.4,.0): kir(g,(-1.85,.03,z),(-1.85,H,z),.18,.22,(.34,.42,.46),ust=(1,0,0)); L==0 and [g.box((-1.85,.25+j*.3,z),(.24,.15,.28),'BY',(.95,.72,.08) if j%2 else (.07,.07,.07)) for j in range(4)]
        for x in(-8.05,-2.0): kir(g,(x,H-.32,Z0+.2),(x,H-.32,Z1-.5),.14,.24,SAR)
        kir(g,(-8.05,H-.10,-6.9),(-2.0,H-.10,-6.9),.18,.30,SAR); 
        if L==0: g.box((-7.3,H-.42,-6.9),(.42,.34,.40),'BP',KIR); g.cyl((-7.3,H-.6,-6.9),(-7.3,3.25,-6.9),.012,n=5,k='BP',t=CEL); g.box((-7.3,3.15,-6.9),(.10,.22,.10),'BP',SAR); lathe(g,[(-.015,.075),(.015,.075),(.015,.05),(-.015,.05),(-.015,.075)],'PS',(.6,.6,.6),12,m=tr(-7.3,2.97,-6.9)); boru(g,[(-7.7,H-.4,-6.9),(-7.95,2.75,-6.8)],.012,(.08,.08,.08)); g.box((-7.95,2.6,-6.8),(.10,.28,.08),'BP',SAR)
    # çatı
    for s in(-1,1):
        with g.at(tr(X,0,0),ry(s*PI/2)):
            a,b=(-Z1-.75,-Z0+.45) if s>0 else (Z0-.45,Z1+.75); sacat(g,a,b,W+.55,0,H-.06,H+RY,(.66,.38,.30) if s>0 else (.62,.40,.34))
    kir(g,(X,H+RY+.08,Z0-.5),(X,H+RY+.08,Z1+.8),.55,.10,(.5,.3,.25),I=0)
    for z,s in((Z0+.02,-1),(Z1-.02,1)):
        for q in(((SX0,H,z),(X,H,z),(X,H+RY-.05,z),(SX0,H+.0,z)),((X,H,z),(SX1,H,z),(SX1,H,z),(X,H+RY-.05,z))):
            u=[(p[0]/2.2,p[1]/2.2) for p in q]; g.quad(*(q if s>0 else q[::-1]),'OL',(.72,.76,.76),uv=u if s>0 else u[::-1]); g.quad(*(q[::-1] if s>0 else q),'OL',(.6,.62,.62),uv=u[::-1] if s>0 else u)
    if L<2:
        for s,x in((-1,SX0-.52),(1,SX1+.52)): g.box((x,H-.08,ZM+.1),(.14,.13,D+1.1),'BP',GRI)
        with g.at(tr(0,0,Z1)): olukboru(g,SX0+.16,.05,H-.05,.05)
        # çatıda döner baca ve soba borusu
        for z in(-6.,-1.): lathe(g,[(0,.18),(.25,.18),(.27,.27),(.40,.30),(.53,.27),(.6,.05)],'BP',(.8,.82,.82),12 if L==0 else 6,m=tr(X,H+RY+.08,z)@rz(PI/2))
    # tabela ve duvar yazıları
    yazi(g,AX,5.50,Z1+.13,5.6,.70,0); yazi(g,.75,4.72,Z1+.10,4.3,.52,2); g.L<2 and [lamba(g,x,6.15,Z1+.02) for x in(-7.2,-3.0)]
    # sağda alçak yazıhane ve depo
    HO=3.25; g.box((6.0,.10,.5),(5.4,.2,9.0),'BT',(.85,.83,.80))
    with g.at(tr(0,0,4.9)):
        P=[(6.95,1.72,2.0,1.25)]; b=bosluk(P)+[(4.0,5.0,.2,2.35)]; g.duvar(SX1,8.7,.2,1.0,'TG',b,(1.08,1.02,.98),z=.03); g.duvar(SX1,8.7,1.0,HO,'SI',b,(1.0,1.02,.94)); [dpen(g,*p,ren=YES,pan=(3,2),iz=L==0) for p in P]; dkapi(g,4.5,.2,1.0,2.12,0,YES,.0,True); yazi(g,6.2,2.86,.10,4.6,.55,1)
        if L<2: g.box((4.5,.1,.45),(1.5,.2,.7),'BT',(.8,.78,.75)); lamba(g,5.45,2.25,.02)
    with g.at(tr(8.7,0,.45),ry(PI/2)):
        P=[(1.6,1.8,1.6,1.1)]; g.duvar(-4.45,4.45,.2,1.0,'TG',bosluk(P),(1.08,1.02,.98),z=.03); g.duvar(-4.45,4.45,1.0,HO-.55,'SI',bosluk(P),(1.0,1.02,.94)); [dpen(g,*p,ren=YES,pan=(3,2),iz=L==0) for p in P]; q=[(-4.45,HO-.55,0),(4.45,HO-.55,0),(4.45,HO-.55,0),(-4.45,HO-.0,0)]
        if L<2: klima(g,-1.5,1.9,.02)
    with g.at(tr(6.0,0,-4.0),ry(PI)): g.duvar(-2.7,2.7,.2,HO,'SI',(),(.95,.96,.9)); L<2 and dkapi(g,-1.2,.2,.95,2.05,0,(.45,.40,.36))
    with g.at(tr(6.0,0,0),ry(PI/2)): sacat(g,-5.4,4.5,3.15,-2.7,HO-.38,HO+.32,(.60,.42,.36))
    g.quad((8.7,HO-.55,4.9),(8.7,HO-.55,-4.0),(8.7,HO-.2,-4.0),(8.7,HO-.2,4.9),'SI',(1.0,1.02,.94))
    if L<2: g.soba(6.8,HO,-1.6,1.5,.085)
    # --- çalışma bölmesinin eşyası: sol duvarda uzun tezgâh ve pano, arkada raf ve tüpler
    tezgah(g,-8.18,-5.2,3.4,PI/2); pano(g,-8.55,2.35,-5.2,3.3,1.1,PI/2); tezgah(g,-6.6,-8.45,2.2,0,YES); pano(g,-6.6,2.45,-8.83,2.1,1.1,0); raf(g,-4.35,-8.5,1.7,2.3,0); tup(g,-2.95,-8.35,.2)
    if L<2:
        dolap(g,-8.05,-1.6,PI/2,KIR); kompresor(g,-8.1,1.2,PI/2)
        for i in range([5,2][L]): lastik(g,-8.0,.17+i*.31,3.4,.52,.3)
        varil(g,-2.4,.03,-7.5,MAV); varil(g,-2.35,.03,-6.8,KIR)
        # kablo makarası ve hava hortumu
        if L==0:
            lathe(g,[(-.05,.26),(.05,.26),(.05,.18),(-.05,.18),(-.05,.26)],'BY',(.62,.22,.08),18,m=tr(-8.5,2.0,-.4)); boru(g,[(-8.45,1.75,-.4),(-8.35,.10,-.2),(-7.2,.05,.4),(-6.9,.05,-.6)],.014,(.62,.22,.08),n=5)
            g.box((-8.52,3.05,-8.0),(.03,.9,.65),'KT',(.9,.88,.8)); g.box((-8.5,1.55,2.3),(.10,.5,.34),'BP',(.62,.64,.64)); g.cyl((-8.3,1.0,2.35),(-8.3,1.42,2.35),.075,n=10,k='BP',t=(.72,.10,.07)); g.box((-2.9,3.2,-8.85),(.8,1.1,.02),'KT',(.92,.9,.84))
    # --- ikinci bölme: motoru sökülmüş araba takozlar üstünde, motor vinçte asılı
    with g.at(tr(.75,.36,-4.6)): hurda(g)
    if L<2:
        for s in(-1,1):
            for z in(-3.4,-5.9): g.box((.75+s*.62,.32,z),(.30,.58,.30),'BT',(.75,.72,.68)) if L==0 else 0
        vincg(g,.75,1.55,PI)
        raf(g,2.75,-7.2,2.6,2.5,-PI/2); tezgah(g,2.62,-1.2,2.6,-PI/2,SAR); pano(g,3.08,2.3,-1.2,2.5,1.0,-PI/2)
        [lastik(g,-.9,.17+i*.31,-8.2,.42,.3) for i in range([3,1][L])]; L==0 and lastik(g,.2,.42,-8.55,.42,.24,rx(0)@ry(PI/2)@rz(.16))
        dolap(g,-.9,.6,2.2,MAV); motor(g,1.9,.62,-8.2,.3); L==0 and g.box((1.9,.12,-8.2),(.8,.2,1.2),'KT',(.7,.58,.46))
    for x,z in((-5.1,-5.6),(-5.1,-.8),(.75,-5.0),(.75,1.0)): tavanlamba(g,x,4.95 if x<-2 else 4.7,z,H-4.95+.0 if x<-2 else H-4.7)
    # --- dışarıda: bidonlar, lastikler, hurda parçalar, bank ve çay masası
    if L<2:
        [lastik(g,-9.35,.17+i*.31,3.9,.52,.3) for i in range([4,2][L])]; lastik(g,-9.3,.17,2.7,.52,.3); 
        varil(g,9.15,.0,3.9,MAV); varil(g,9.2,.0,3.2,KIR); varil(g,9.15,.0,1.2,YES,1,.5)
        with g.at(tr(7.0,0,5.55)): g.box((0,.44,0),(1.6,.05,.34),'RW',(.62,.5,.4)); [g.box((s*.6,.21,0),(.07,.42,.3),'RW',(.5,.4,.32)) for s in(-1,1)]
        if L==0: g.cyl((8.2,.0,5.7),(8.2,.62,5.7),.03,n=6,k='BP',t=KOY); g.cyl((8.2,.62,5.7),(8.2,.65,5.7),.28,n=14,k='BP',t=(.8,.3,.2)); [g.cyl((8.2+a,.65,5.7+b),(8.2+a,.73,5.7+b),.028,n=8,k='CM' if 0 else 'BP',t=(.75,.28,.12)) for a,b in((.1,.05),(-.1,-.06))]
        # arka avlu: hurda yığını
        with g.at(tr(6.,0,-6.6)): motor(g,-1.6,.55,.2,.7); g.L==0 and ([kir(g,(-.4+i*.25,.08+.09*i,-1.),(.6+i*.2,.12+.1*i,1.3),.12,.12,(.55,.4,.34),'PS',I=1) for i in range(4)],[lastik(g,1.7,.17+i*.31,-.4,.5,.3) for i in range(3)],g.box((.4,.35,-1.6),(1.6,.7,.9),'PS',(.7,.6,.54)))
    return dict(kutu=[])
# ---- hareketli takımlar (oyunda tek tek ağ olarak kullanılır)
def lift(g):   # tekerlekli kolon lift: gövde; tekere +x yönünden girer
    t=(.86,.42,.08); g.box((-.38,.07,0),(.62,.12,.86),'BP',KOY); g.box((-.34,1.12,0),(.30,2.05,.40),'BP',t); g.box((-.18,1.12,0),(.04,2.0,.24),'BY',(.05,.05,.05)); [g.box((-.17,1.12,s*.15),(.07,2.02,.05),'BP',CEL) for s in(-1,1)]; g.box((-.34,2.20,0),(.36,.12,.46),'BP',KOY)
    [g.box((.10,.05,s*.44),(1.0,.08,.10),'BP',KOY) for s in(-1,1)]
    if g.L==0: [g.cyl((x-.03,.07,s*.44),(x+.03,.07,s*.44),.07,n=10,k='BY',t=(.1,.1,.1)) for x in(-.66,.56) for s in(-1,1)]; g.box((-.51,1.35,0),(.06,.42,.28),'BP',(.72,.73,.74)); [g.cyl((-.54,1.45-i*.1,-.06+.06*i),(-.56,1.45-i*.1,-.06+.06*i),.022,n=8,k='BP',t=c) for i,c in enumerate(((.1,.6,.2),(.8,.1,.08),(.9,.7,.1)))]; boru(g,[(-.52,.9,.24),(-.62,.95,.24),(-.62,.95,-.24),(-.52,.9,-.24)],.018,KOY); [g.box((-.187+.0,.3+i*.28,.21),(.31,.10,.012),'BY',(.95,.72,.08) if i%2 else (.07,.07,.07)) for i in range(5)]
    return {}
def liftk(g):   # liftin çatalı: lastiği alttan kavrar (y=0 çatal yerde)
    g.box((-.12,.42,0),(.08,.62,.40),'BP',KOY); [g.box((.14,.13,s*.30),(.60,.08,.12),'BP',(.86,.42,.08)) for s in(-1,1)]; [g.box((-.09,.2,s*.24),(.08,.28,.22),'BP',(.86,.42,.08)) for s in(-1,1)]; return {}
def cekic(g):   # sap y boyunca: tutma noktası 0
    g.cyl((0,-.10,0),(0,.34,0),.017,.014,n=7,t=(.86,.64,.42)); g.box((0,.36,0),(.05,.055,.15),'PS',(.55,.55,.56)); g.cyl((0,.36,.07),(0,.36,.10),.032,n=9,k='PS',t=(.6,.6,.6)); return {}
def somun(g):   # havalı somun sökücü: namlu +z
    g.cyl((0,.05,-.10),(0,.05,.10),.042,n=10,k='BP',t=(.35,.36,.38)); g.cyl((0,.05,.10),(0,.05,.17),.026,n=8,k='BP',t=(.7,.7,.7)); g.box((0,-.05,-.03),(.036,.17,.05),'BY',(.10,.10,.10)); g.cyl((0,-.13,-.03),(0,-.36,-.10),.011,n=5,k='BY',t=(.62,.22,.08)); return {}
def saloma(g):   # kaynak pensesi ve elektrot: uç +z
    g.cyl((0,0,-.12),(0,0,.06),.020,n=8,k='BY',t=(.12,.12,.12)); g.box((0,0,.08),(.03,.045,.08),'BP',(.72,.36,.10)); g.cyl((0,0,.11),(0,-.05,.36),.005,n=4,k='BP',t=(.7,.68,.62)); g.cyl((0,0,-.12),(0,-.30,-.24),.012,n=5,k='BY',t=(.06,.06,.06)); return {}
def maske(g):   # kaynakçı maskesi: yüz +z, merkez kafa
    P=[(.125*math.sin(a),.135*math.cos(a)) for a in np.linspace(-1.25,1.25,7)]
    for (x0,z0),(x1,z1) in zip(P,P[1:]): g.quad((x0,-.17,z0+.02),(x1,-.17,z1+.02),(x1,.13,z1),(x0,.13,z0),'BP',(.10,.11,.12)); g.quad((x1,-.17,z1+.0),(x0,-.17,z0+.0),(x0,.13,z0-.015),(x1,.13,z1-.015),'BY',(.05,.05,.05))
    g.box((0,.04,.15),(.11,.055,.02),'BY',(.02,.05,.03)); return {}
EVLER=dict(s_tamir=tamir); ESYA=dict(t_lift=lift,t_liftk=liftk,t_cekic=cekic,t_somun=somun,t_saloma=saloma,t_maske=maske)
