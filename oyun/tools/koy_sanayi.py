# Saha yapıları (koy_kit ile): atölye, ofis, ambar, hangar, konteyner, silo, kırıcı, bant, maden kulesi, su kulesi, hızar, tank... Taban ölçüleri eski düz modellerle aynı.
# Her fonksiyon: f(g) -> bilgi sözlüğü. BOLGE=2 python koy_paket.py <assets> -> assets/sanayi.js
from koy_kit import *
from koy_esya import lathe
from koy_evler import bosluk
CEL=(.50,.52,.53); KIR=(.62,.22,.16); MAV=(.24,.38,.55); YES=(.26,.42,.32); SAR=(.90,.62,.12); TUR=(.85,.40,.10); BEY=(.98,.97,.93); GRI=(.74,.77,.78); KOY=(.20,.21,.22); PASK=(.62,.56,.54); BET=(1.25,1.25,1.25); BGR=(.62,.63,.62)
def cok(t,k): return tuple(v*k for v in t)
def yon(a,b,ust=(0,1,0)):   # a'dan b'ye z ekseni
    a=V(*a);b=V(*b);d=b-a;L=np.linalg.norm(d);d=d/L;u=V(*ust); u=u if abs(d@u)<.95 else V(0,0,1); x=np.cross(u,d);x/=np.linalg.norm(x);y=np.cross(d,x);m=np.eye(4);m[:3,0]=x;m[:3,1]=y;m[:3,2]=d;m[:3,3]=a;return m,L
def kir(g,a,b,w,h,t=CEL,k='BP',ust=(0,1,0),I=1):   # çelik kiriş: I kesit
    m,L=yon(a,b,ust)
    with g.at(m):
        if g.L or not I: g.box((0,0,L/2),(w,h,L),k,t,yuz='xXyY' if g.L else 'xXyYzZ'); return
        q=min(.022,h*.12); g.box((0,0,L/2),(q,h-2*q,L),k,cok(t,.86),yuz='xX'); [g.box((0,s*(h/2-q/2),L/2),(w,q,L),k,t) for s in(-1,1)]
def boru(g,P,r,t=CEL,k='BP',n=8):
    for a,b in zip(P,P[1:]): g.cyl(a,b,r,n=n if g.L==0 else 5,k=k,t=t)
    if g.L==0:
        for p in P[1:-1]: g.cyl((p[0],p[1]-r*1.05,p[2]),(p[0],p[1]+r*1.05,p[2]),r*1.05,n=n,k=k,t=t)
def korku(g,Q,h=1.05,t=SAR,ara=1.4):   # boru korkuluk: noktalar 3B
    for a,b in zip(Q,Q[1:]):
        a,b=V(*a),V(*b); L=np.linalg.norm(b-a); n=max(1,round(L/ara)); up=V(0,1,0)
        for y in((h,h*.52) if g.L==0 else (h,)): g.cyl(a+up*y,b+up*y,.021,n=5 if g.L==0 else 3,k='BP',t=t,kap=False)
        g.L==0 and g.box((a+b)/2+up*.06,(max(.03,abs(b-a)[0]),.12,max(.03,abs(b-a)[2])),'BP',t) if abs((b-a)[1])<.01 else 0
        for i in range(n+1 if g.L==0 else 2): p=a+(b-a)*(i/(n if g.L==0 else 1)); g.cyl(p,p+up*h,.021,n=5 if g.L==0 else 3,k='BP',t=t,kap=False)
def dikmer(g,x,z,y0,y1,a=0,t=SAR):   # kafesli dik merdiven, dışarı bakan yön +z
    with g.at(tr(x,0,z),ry(a)):
        for s in(-1,1): g.box((s*.23,(y0+y1)/2,0),(.05,y1-y0,.05),'BP',t)
        if g.L: return
        for i in range(int((y1-y0)/.32)): g.cyl((-.23,y0+.2+i*.32,0),(.23,y0+.2+i*.32,0),.013,n=5,k='BP',t=t,kap=False)
        for i in range(int((y1-y0)/2.6)+1): y=min(y1-.2,y0+.5+i*2.6); [g.box((s*.23,y,-.13),(.04,.05,.26),'BP',t) for s in(-1,1)]
        pt=[(.36*math.cos(q),.05+.62*math.sin(q)) for q in np.linspace(0,PI,7)]
        for y in np.arange(y0+2.3,y1+.9,.85):
            for p,q in zip(pt,pt[1:]): g.cyl((p[0],y,p[1]),(q[0],y,q[1]),.013,n=4,k='BP',t=t,kap=False)
        for p in pt[1:-1]: g.cyl((p[0],y0+2.3,p[1]),(p[0],y1+.8,p[1]),.012,n=4,k='BP',t=t,kap=False)
def basamak(g,a,b,w=.8,t=KOY,tk=SAR):   # çelik merdiven a (alt) -> b (üst), 3B
    a,b=V(*a),V(*b); d=b-a; yat=math.hypot(d[0],d[2]); u=V(d[0],0,d[2])/yat; s=V(u[2],0,-u[0]); n=max(2,round(d[1]/.2)); an=math.atan2(u[0],u[2])
    for q in(-1,1): kir(g,a+s*q*w/2,b+s*q*w/2,.05,.2,t,I=0)
    if g.L==0:
        for i in range(n): p=a+d*((i+.5)/n);  
        for i in range(n):
            p=a+d*((i+.6)/n)
            with g.at(tr(*p),ry(an)): g.box((0,0,0),(w,.03,.25),'PS',(.7,.66,.64))
    if g.L<2:
        for q in(-1,1): e=V(0,.95,0); g.cyl(a+s*q*w/2+e,b+s*q*w/2+e,.02,n=5,k='BP',t=tk,kap=False); [g.cyl(a+d*f+s*q*w/2,a+d*f+s*q*w/2+e,.02,n=5,k='BP',t=tk,kap=False) for f in((0,.5,1) if g.L==0 else (0,1))]
def yazi(g,x,y,z,w,h,s,u0=0,u1=1,cer=KOY,k='YZ'):   # tabela şeridi: s satır, u aralığı
    g.quad((x-w/2,y-h/2,z),(x+w/2,y-h/2,z),(x+w/2,y+h/2,z),(x-w/2,y+h/2,z),k,uv=[(u0+.002,(s+1)/8-.003),(u1-.002,(s+1)/8-.003),(u1-.002,s/8+.003),(u0+.002,s/8+.003)])
    if g.L<2: g.box((x,y,z-.045),(w+.08,h+.08,.08),'BP',cer)
def dpen(g,x,y,w,h,z=0,ren=GRI,pan=(3,2),iz=False,der=.12):   # demir doğramalı pencere
    W=g.r.randint(1,250); g.quad((x-w/2,y-h/2,z-der),(x+w/2,y-h/2,z-der),(x+w/2,y+h/2,z-der),(x-w/2,y+h/2,z-der),'CM',uv=[(0,0),(w,0),(w,h),(0,h)],win=W,t=(min(1,w/2.55),min(1,h/2.55),1.))
    if g.L==2: return
    for s in(-1,1): g.box((x+s*(w/2-.02),y,z-der/2),(.05,h,der+.02),'BP',ren); g.box((x,y+s*(h/2-.02),z-der/2),(w,.05,der+.02),'BP',ren)
    g.box((x,y-h/2-.04,z+.05),(w+.24,.07,.24),'SI',BGR)
    if g.L: return
    for i in range(1,pan[0]): g.box((x-w/2+w*i/pan[0],y,z-der+.02),(.03,h,.035),'BP',ren)
    for i in range(1,pan[1]): g.box((x,y-h/2+h*i/pan[1],z-der+.02),(w,.03,.035),'BP',ren)
    if iz: [g.cyl((x-w/2+w*(i+.5)/7,y-h/2-.02,z+.05),(x-w/2+w*(i+.5)/7,y+h/2+.02,z+.05),.010,n=4,k='BP',t=KOY,kap=False) for i in range(7)]; [g.box((x,y+q*h,z+.05),(w+.06,.03,.012),'BP',KOY) for q in(-.42,.0,.42)]
def dkapi(g,x,y,w,h,z=0,ren=MAV,acik=0,pen=False):
    if g.L==2: g.box((x,y+h/2,z-.02),(w,h,.06),'BP',ren); return
    g.box((x,y+h/2,z-.13),(w,h,.02),'BY',(.04,.04,.04))
    for s in(-1,1): g.box((x+s*(w/2+.03),y+h/2,z-.03),(.08,h+.08,.17),'BP',cok(ren,.7))
    g.box((x,y+h+.03,z-.03),(w+.14,.08,.17),'BP',cok(ren,.7))
    with g.at(tr(x-w/2,y,z-.04),ry(-acik)):
        g.box((w/2,h/2+.01,0),(w-.02,h-.03,.05),'BP',ren)
        if g.L==0: [g.box((w/2,h*q,.03),(w*.74,h*.34,.018),'BP',cok(ren,1.12)) for q in((.26,.70) if not pen else (.26,))]; pen and g.quad((w*.2,h*.55,.031),(w*.8,h*.55,.031),(w*.8,h*.9,.031),(w*.2,h*.9,.031),'CM',uv=[(0,0),(w*.6,0),(w*.6,h*.35),(0,h*.35)],win=g.r.randint(1,250),t=(w*.6/2.55,h*.35/2.55,1.)); g.cyl((w-.1,h*.48,.02),(w-.1,h*.48,.09),.014,n=5,k='BP',t=KOY); g.box((w-.15,h*.48,.09),(.13,.025,.02),'BP',(.8,.8,.8))
def kepenk(g,x,y,w,h,z=0,ren=GRI,acik=0,der=.18):   # sarmal kepenk; acik 0..1
    if g.L==2 and not acik: g.box((x,y+h/2,z-.03),(w,h,.06),'KL',ren); return
    a=h*acik; g.quad((x-w/2,y+a,z-der),(x+w/2,y+a,z-der),(x+w/2,y+h,z-der),(x-w/2,y+h,z-der),'KL',ren); g.box((x,y+a+.04,z-der+.02),(w,.09,.05),'BP',cok(ren,.7))
    for s in(-1,1): g.box((x+s*(w/2-.03),y+h/2,z-der/2),(.09,h,der+.06),'BP',cok(ren,.62)); g.quad(*[(x+s*w/2,y+q,z+e) for q,e in(((0,0),(0,-der),(h,-der),(h,0)) if s<0 else ((0,-der),(0,0),(h,0),(h,-der)))],'BT',BET)
    g.box((x,y+h+.16,z+.07),(w+.2,.36,.36),'BP',cok(ren,.8))
    if g.L==0: g.box((x+w/2+.22,y+1.25,z+.05),(.16,.24,.1),'BP',(.8,.8,.78)); g.box((x,y+a+.16,z-der+.05),(.24,.04,.04),'BP',KOY)
def klima(g,x,y,z): 
    g.box((x,y,z+.2),(.86,.6,.34),'BP',BEY); 
    if g.L==0: g.cyl((x-.12,y,z+.37),(x-.12,y,z+.385),.24,n=16,k='BY',t=(.10,.10,.10)); [g.box((x-.12,y-.2+i*.1,z+.39),(.46,.012,.012),'BP',(.8,.8,.8)) for i in range(5)]; [g.box((x+s*.3,y-.36,z+.18),(.04,.1,.4),'BP',GRI) for s in(-1,1)]; boru(g,[(x+.4,y-.1,z+.1),(x+.5,y-.1,z+.05),(x+.5,y+1.1,z+.05)],.022,BEY)
def olukboru(g,x,y0,y1,z,t=GRI):
    if g.L==2: return
    boru(g,[(x,y1,z+.3),(x,y1-.25,z+.09),(x,y0+.25,z+.09),(x,y0+.12,z+.22)],.045,t); g.L==0 and [g.box((x,y,z+.05),(.13,.03,.12),'BP',t) for y in np.arange(y0+.7,y1-.3,1.5)]
def lamba(g,x,y,z,t=KOY):   # duvar aydınlatması: gece yanar
    if g.L==2: return
    boru(g,[(x,y,z),(x,y+.18,z+.12),(x,y+.14,z+.4)],.018,t); lathe(g,[(0,.05),(.08,.07),(.16,.19),(.17,.19)],'BP',t,12,m=tr(x,y+.14,z+.42)@rz(-PI/2)); g.cyl((x,y-.03,z+.42),(x,y+.0,z+.42),.13,n=10,k='BY',t=(1,.95,.8),win=255)
def varil(g,x,y,z,t=MAV,yat=0,a=0):
    m=tr(x,y+.0,z)@ry(a)@(tr(0,.29,0) if yat else rz(PI/2)); lathe(g,[(0,0),(0,.28),(.03,.295),(.29,.285),(.30,.30),(.32,.285),(.58,.285),(.59,.30),(.61,.285),(.87,.29),(.89,.28),(.87,.26),(.87,0)],'BP',t,16 if g.L==0 else 8,m=m)
def lastik(g,x,y,z,r=.5,w=.28,m=None):
    lathe(g,[(-w/2,r*.55),(-w/2-.01,r*.8),(-w*.42,r*.97),(-w*.3,r),(w*.3,r),(w*.42,r*.97),(w/2+.01,r*.8),(w/2,r*.55),(0,r*.5),(-w/2,r*.55)],'BY',(.09,.09,.09),20 if g.L==0 else 10,m=(tr(x,y,z)@m) if m is not None else tr(x,y,z)@rz(PI/2))
def palet(g,x,y,z,a=0,yuk=None,h=.9):
    with g.at(tr(x,y,z),ry(a)):
        if g.L==0: [g.tahta((0,.13,-.42+i*.14),(1.15,.022,.11),(.86,.74,.60)) for i in range(7)]; [g.box((q,.065,0),(.1,.10,.95),'RW',(.7,.6,.5)) for q in(-.5,0,.5)]
        else: g.box((0,.07,0),(1.15,.14,.95),'KT',(.8,.7,.56))
        r=g.r
        if yuk=='kasa': [g.box((dx,.15+h/4+dy*h/2,dz),(.55,h/2-.02,.45),'KT',cok((.92,.78,.60),r.uniform(.8,1.1))) for dx in(-.29,.29) for dz in(-.24,.24) for dy in(0,1)]
        elif yuk=='cuval':
            for j in range([5,3,1][g.L]):
                for i in range(4 if g.L==0 else 1):
                    if g.L==0:
                        with g.at(tr((i%2-.5)*.56,.22+j*.16,(i//2-.5)*.46),ry(r.uniform(-.08,.08)+(j%2)*PI*0)): g.box((0,0,0),(.55,.15,.44),'BR',cok((.92,.88,.80),r.uniform(.85,1.05)))
                    else: g.box((0,.15+h*(j+.5)/[5,3,1][g.L],0),(1.1,h/[5,3,1][g.L],.9),'BR',(.88,.84,.76))
        elif yuk=='branda': g.box((0,.15+h/2,0),(1.1,h,.92),'BR',r.choice([(.42,.52,.46),(.45,.50,.60),(.62,.55,.42)])); g.L==0 and [g.box((q,.15+h/2,0),(.04,h+.03,.95),'BY',(.10,.10,.10)) for q in(-.3,.3)]
        elif yuk=='varil': [varil(g,sx*.29,.15,sz*.26,r.choice([MAV,YES,KIR])) for sx in(-1,1) for sz in(-1,1)] if g.L<2 else g.box((0,.6,0),(1.05,.88,.9),'BP',MAV)
def sacat(g,x0,x1,z0,z1,y0,y1,t,ic=(.55,.55,.54),kal=.06):   # z0 (y0) -> z1 (y1) tek eğimli sac örtü
    d=math.hypot(z1-z0,y1-y0); T=2.2; n=V(0,z1-z0,-(y1-y0))/d*(1 if z1>z0 else -1); m=max(1,[round((x1-x0)/2.4),round((x1-x0)/6),1][g.L]); k=max(1,[round(d/2.2),2,1][g.L]); o=g.r.random()
    for i in range(m):
        a,b=x0+(x1-x0)*i/m,x0+(x1-x0)*(i+1)/m; tt=cok(t,g.u(.94,1.05))
        for j in range(k):
            f0,f1=j/k,(j+1)/k; p=[V(a,y0+(y1-y0)*f0,z0+(z1-z0)*f0),V(b,y0+(y1-y0)*f0,z0+(z1-z0)*f0),V(b,y0+(y1-y0)*f1,z0+(z1-z0)*f1),V(a,y0+(y1-y0)*f1,z0+(z1-z0)*f1)]; uv=[(a/T+o,f0*d/T),(b/T+o,f0*d/T),(b/T+o,f1*d/T),(a/T+o,f1*d/T)]
            u=[q+n*kal for q in p]; s=1 if z1<z0 else -1; g.quad(*(u if s>0 else u[::-1]),'OL',tt,uv=uv if s>0 else uv[::-1]); g.L<2 and g.quad(*(p[::-1] if s>0 else p),'OL',ic,uv=uv[::-1] if s>0 else uv)
    for (y,z,q) in((y0,z0,0),(y1,z1,1)): g.box(((x0+x1)/2,y+n[1]*kal/2,z),(x1-x0,kal+.05,.05),'BP',cok(t,.75))
    if g.L<2:
        for x in(x0,x1): kir(g,(x,y0+.0,z0),(x,y1+.0,z1),.05,.2,cok(t,.75),I=0)
def makas(g,x0,x1,z,y,H,t=CEL,n=6,alt=0):   # çatı makası (x boyunca): alt başlık y, tepe y+H
    xm=(x0+x1)/2; f=lambda x:y+alt+(H-alt)*(1-abs(x-xm)/((x1-x0)/2)); kir(g,(x0,y,z),(x1,y,z),.1,.12,t); kir(g,(x0,f(x0),z),(xm,f(xm),z),.1,.14,t); kir(g,(xm,f(xm),z),(x1,f(x1),z),.1,.14,t)
    if g.L==0:
        X=np.linspace(x0,x1,n+1)
        for i,(a,b) in enumerate(zip(X,X[1:])): c=(a+b)/2; g.cyl((a,y,z),(c,f(c),z),.03,n=5,k='BP',t=t,kap=False); g.cyl((c,f(c),z),(b,y,z),.03,n=5,k='BP',t=t,kap=False)

# ---- depo ambarı: 24x14, önü açık çelik çerçeve, tuğla etek, rafta palet
def ambar(g):
    W,D,H=12,7,6.; t=(.70,.77,.80); r=g.r; g.box((0,-.6,0),(24.3,1.3,14.3),'BT',(.92,.91,.88)); Z=(-6.8,-2.3,2.2,6.75) if g.L==0 else (-6.8,6.75)
    for i,(a,w,m) in enumerate(((0,24,tr(0,0,-D)),(PI/2,14,tr(W,0,0)),(PI,24,tr(0,0,-D)),(-PI/2,14,tr(-W,0,0)))):
        with g.at(m,ry(a)):
            if i==0 or i==2: g.duvar(-W,W,.05,1.2,'TG' if i==2 else 'BT',(),(1.1,1.08,1.05) if i==2 else BET,z=.12 if i==2 else .10); g.duvar(-W,W,1.2,H,'OL',(),t if i==2 else cok(t,.75),z=.06 if i==2 else .04)
            else: g.duvar(-7,7,.05,1.2,'TG',(),(1.1,1.08,1.05),z=.12); g.duvar(-7,7,1.2,H,'OL',(),t,z=.06); g.quad((7,.05,-.1),(-7,.05,-.1),(-7,1.2,-.1),(7,1.2,-.1),'BT',BET); g.quad((7,1.2,-.04),(-7,1.2,-.04),(-7,H,-.04),(7,H,-.04),'OL',cok(t,.75))
            if i!=0 and g.L<2: g.box((0,1.23,.08),((24 if i==2 else 14)+.2,.06,.2),'BP',CEL)
    if g.L<2:
        for z in Z:
            for x in(-11.75,11.75): kir(g,(x,0,z),(x,H,z),.24,.26,TUR,ust=(1,0,0))
            makas(g,-11.9,11.9,z,H-.05,2.1,CEL,12,.12)
        for x in(-4,4): kir(g,(x,0,6.75),(x,H,6.75),.24,.26,TUR,ust=(1,0,0)); kir(g,(x,0,-6.75),(x,H,-6.75),.2,.2,CEL,ust=(1,0,0))
        for y in(2.4,4.0,5.6): kir(g,(-11.9,y,-6.88),(11.9,y,-6.88),.1,.12,CEL,I=0); [kir(g,(s*11.88,y,-6.9),(s*11.88,y,6.9),.1,.12,CEL,I=0) for s in(-1,1)]
        if g.L==0: [kir(g,(s*q,H+2.13-q*.172,-7.2),(s*q,H+2.13-q*.172,7.8),.07,.1,CEL,I=0) for s in(-1,1) for q in(1.,3.6,6.2,8.8,11.4)]
    else: [g.box((x,H/2,6.75),(.3,H,.3),'BP',TUR) for x in(-11.75,-4,4,11.75)]
    for s in(-1,1):
        with g.at(ry(s*PI/2)): sacat(g,-8.4,7.8,12.7,0,H-.05,H+2.22,KIR) if s>0 else sacat(g,-7.8,8.4,12.7,0,H-.05,H+2.22,KIR)
    kir(g,(0,H+2.3,-7.85),(0,H+2.3,8.45),.5,.1,cok(KIR,.8),I=0)
    for z,s in((-6.95,-1),(6.95,1)):
        for a,b in((-12,0),(0,12)): q=[(a,H,z),(b,H,z),(b,H+(2.05 if b==0 else 0),z),(a,H+(2.05 if a==0 else 0),z)]; uv=[(p[0]/2.2,p[1]/2.2) for p in q]; g.quad(*q,'OL',cok(t,1 if s>0 else .8),uv=uv); g.quad(*q[::-1],'OL',cok(t,.75 if s>0 else 1),uv=uv[::-1])
    g.box((0,H-.45,7.05),(24.2,.95,.16),'OL',MAV); yazi(g,0,H-.42,7.16,7.0,.86,4)
    # raflar
    for x in(-8.5,-4.5,0,4.5,8.5):
        for q in(-1.62,1.62):
            for z in(-6.15,-5.05): g.box((x+q,2.4,z),(.09,4.8,.08),'BP',MAV)
            if g.L==0: [g.cyl((x+q,y,-6.15),(x+q,y+.9,-5.05),.02,n=4,k='BP',t=MAV,kap=False) for y in(.3,1.2,2.1,3.0,3.9)]
        for y in(1.75,3.45):
            for z in(-6.15,-5.05): g.box((x,y,z),(3.2,.12,.05),'BP',TUR)
            g.L<2 and g.box((x,y+.08,-5.6),(3.15,.03,1.1),'KT',(.8,.72,.6))
        for y in(.05,1.85,3.55):
            for i in(-1,1):
                if r.random()<.82: palet(g,x+i*.78,y,-5.6,0,r.choice(['kasa','cuval','branda','varil','kasa']),r.uniform(.75,1.15))
    if g.L==0:
        for x in(-8,0,8):
            for z in(-2.3,2.2): boru(g,[(x,H-.1,z),(x,H-.5,z)],.012,KOY); lathe(g,[(0,.06),(.12,.09),(.34,.26),(.36,.26)],'BP',GRI,14,m=tr(x,H-.5,z)@rz(-PI/2)); g.cyl((x,H-.86,z),(x,H-.84,z),.2,n=10,k='BY',t=(1,.95,.8),win=255)
        for x in(-3.6,3.6): g.box((x,1.1,6.98),(.32,.42,.12),'BP',(.85,.12,.08))
    for s in(-1,1): olukboru(g,s*11.6,.05,H,7.0); 
    if g.L<2:
        for x in(-11.75,-4,4,11.75): [g.box((x,.3+i*.3,6.92),(.27,.15,.02),'BY',(.95,.75,.1) if i%2 else (.08,.08,.08)) for i in range(4)]
    return dict()
# ---- atölye: üç kepenkli, tuğla dolgu, sac çatı; soldaki kepenk açık
def atolye(g):
    W,D,H=9,4,4.4; r=g.r; g.box((0,-.7,0),(18.5,1.5,8.6),'BT',BET); X=(-6,0,6); ac=(.78,0,0)
    ON=[(x-2.1,x+2.1,.05,3.45) for x in X]
    for i,(a,w,m) in enumerate(((0,18,tr(0,0,D)),(PI/2,8,tr(W,0,0)),(PI,18,tr(0,0,-D)),(-PI/2,8,tr(-W,0,0)))):
        P=[(-6,2.7,2.2,1.),(-2,2.7,2.2,1.),(2,2.7,2.2,1.),(6,2.7,2.2,1.)] if i==2 else [(0,2.7,2.4,1.)] if i else []
        hh=H if i==0 else H-.5 if i==2 else H-.5
        with g.at(m,ry(a)):
            b=ON if i==0 else bosluk(P); g.duvar(-w/2,w/2,.05,1.1,'TG',b,(1.1,1.08,1.06),z=.03); g.duvar(-w/2,w/2,1.1,hh,'SI',b,(1.12,1.05,.92)); [dpen(g,*p,ren=YES,pan=(4,2),iz=i==2) for p in P]
            if g.L<2: g.box((0,1.12,.05),(w+.1,.08,.12),'SI',BGR) if i else 0; [g.box((x,.06+hh*(q+.5)/4,.05),(.34,hh/4,.14),'SI',BGR) for q in range(4) for x in((-8.85,-3,3,8.85) if i==0 or i==2 else (-3.85,3.85))]; g.box((0,hh-.12,.05),(w+.1,.26,.14),'SI',BGR)
            if i in(1,3): s=1 if i==1 else -1; q=[(-4,hh,0),(4,hh,0),(4,hh+(0 if s>0 else .5),0),(-4,hh+(.5 if s>0 else 0),0)]; g.quad(*q,'SI',(1.12,1.05,.92))
    for x,a,t,s in zip(X,ac,((1.15,1.18,1.2),(.62,.86,1.14),(.62,.95,.74)),(0,1,2)): kepenk(g,x,.05,4.2,3.4,D,t,a); yazi(g,x,4.02,D+.32,4.3,.54,s)
    # açık bölmenin içi
    g.box((-6,1.7,-.2),(5.4,3.6,.05),'TG',(.55,.53,.5)); [g.box((-6+s*2.7,1.7,1.8),(.05,3.6,4),'SI',(.55,.52,.48)) for s in(-1,1)]; g.quad((-8.7,.06,3.9),(-3.3,.06,3.9),(-3.3,.06,-.2),(-8.7,.06,-.2),'BT',(.5,.49,.47)); g.quad((-8.7,3.55,-.2),(-3.3,3.55,-.2),(-3.3,3.55,3.9),(-8.7,3.55,3.9),'KT',(.3,.28,.26))
    if g.L==0:
        g.box((-7.2,.86,.25),(2.2,.07,.7),'KT',(.6,.5,.4)); [g.box((-7.2+a,.44,.25+b),(.07,.82,.07),'BP',MAV) for a in(-1,1) for b in(-.28,.28)]; g.box((-7.5,1.0,.2),(.5,.24,.28),'BP',KIR); g.box((-6.7,1.02,.25),(.18,.3,.24),'BP',KOY)
        [lastik(g,-4.2,.17+i*.31,.7,.52,.3) for i in range(4)]; [g.cyl((-5.3+i*.26,.06,.12),(-5.3+i*.26,1.45,.12),.11,n=10,k='BP',t=(YES,KIR)[i]) for i in range(2)]
        [g.box((-7.6+i*.24,1.9+.1*(i%2),-.13),(.05,.42+.1*(i%3),.02),'BP',(.5,.5,.5)) for i in range(7)]
    sacat(g,-9.45,9.45,D+.75,-D-.45,H+.16,H-.5,KIR); [olukboru(g,x,.05,H-.2,-D-.1) for x in()]
    if g.L<2:
        g.box((0,H+.05,D+.78),(18.9,.14,.14),'BP',GRI); olukboru(g,8.9,.05,H,D+.45); olukboru(g,-8.9,.05,H,D+.45); [lamba(g,x,3.5,D+.1) for x in(-3,3)]
        [varil(g,x,.05,D+.7,t) for x,t in((-3.3,MAV),(-2.7,KIR))]; lastik(g,2.75,.58,D+.42,.54,.3,ry(PI/2)@rz(.22)); lastik(g,3.4,.2,D+.75,.52,.3)
        g.L==0 and [lastik(g,3.4,.5,D+.75,.52,.3),klima(g,-.6,3.1,-D-.5) if 0 else 0]
        boru(g,[(7.6,H-.2,-1.5),(7.6,H+1.3,-1.5)],.12,PASK,'PS'); lathe(g,[(0,.22),(.12,.02)],'PS',PASK,10,m=tr(7.6,H+1.36,-1.5)@rz(PI/2))
    return dict()
# ---- saha ofisi 8x5
def ofis(g):
    W,D,H=4,2.5,3.2; g.box((0,-.6,0),(8.3,1.5,5.3),'BT',BET)
    for i,(a,w,m) in enumerate(((0,8,tr(0,0,D)),(PI/2,5,tr(W,0,0)),(PI,8,tr(0,0,-D)),(-PI/2,5,tr(-W,0,0)))):
        P={0:[(-.5,1.8,1.6,1.15),(2.2,1.8,1.6,1.15)],1:[(0,1.8,1.5,1.15)],2:[(-2,2.1,1.,.7),(2,2.1,1.,.7)],3:[(0,1.8,1.5,1.15)]}[i]
        with g.at(m,ry(a)):
            b=bosluk(P)+([(-3.1,-2.1,.15,2.3)] if i==0 else []); g.duvar(-w/2,w/2,.15,H,'SI',b,(1.18,1.14,1.04)); g.L<2 and g.duvar(-w/2,w/2,.15,.62,'SI',b,(.40,.46,.52),z=.035); [dpen(g,*p,ren=BEY,pan=(2,1),iz=i in(1,2)) for p in P]
            i==0 and dkapi(g,-2.6,.15,1.,2.15,0,MAV,.0,True)
            if g.L==0: g.box((0,.66,.05),(w+.06,.04,.08),'SI',BGR)
    sacat(g,-4.5,4.5,D+.65,-D-.35,H+.28,H+.02,MAV); g.box((0,H+.03,0),(8.1,.12,5.1),'BT',BET)
    g.box((0,.05,D+.6),(8.,.2,1.25),'BT',BET); yazi(g,1.2,2.78,D+.06,2.5,.50,3,0,.5)
    if g.L<2:
        g.box((-2.6,2.62,D+.45),(1.5,.06,.95),'OL',MAV); [kir(g,(-2.6+s*.6,2.58,D+.85),(-2.6+s*.6,2.2,D+.02),.03,.03,CEL,I=0) for s in(-1,1)]; olukboru(g,3.85,.15,H+.1,D); klima(g,-3.0,2.6,-D-.0) if 0 else 0
        with g.at(tr(W,0,0),ry(PI/2)): klima(g,1.75,2.4,0); g.box((-1.8,1.5,.1),(.45,.6,.2),'BP',GRI)
        lamba(g,-1.7,2.4,D); g.box((-1.55,.55,D+.35),(.4,.7,.3),'BP',YES) if g.L==0 else 0
        boru(g,[(3.2,H+.1,-1.6),(3.2,H+2.1,-1.6)],.025,GRI)
        if g.L==0: [g.cyl((3.2-.5+q*.0,H+1.4+q*.25,-1.6),(3.2+.5,H+1.4+q*.25,-1.6),.012,n=4,k='BP',t=GRI) for q in range(3)]; lathe(g,[(0,.02),(.03,.2),(.10,.38)],'BP',BEY,16,m=tr(-2.6,H+.75,-1.2)@ry(.6)@rz(.6)); boru(g,[(-2.6,H,-1.2),(-2.6,H+.75,-1.2)],.025,GRI)
        g.box((.4,.52,D+.55),(1.4,.05,.36),'RW',(.8,.6,.42)); [g.box((.4+s*.55,.33,D+.55),(.06,.36,.32),'BP',KOY) for s in(-1,1)]
    return dict()
# ---- bekçi kulübesi 3.4x2.8
def kulube(g):
    W,D,H=1.7,1.4,2.75; g.box((0,-.5,0),(3.7,1.2,3.1),'BT',BET)
    for i,(a,w,m) in enumerate(((0,3.4,tr(0,0,D)),(PI/2,2.8,tr(W,0,0)),(PI,3.4,tr(0,0,-D)),(-PI/2,2.8,tr(-W,0,0)))):
        P={0:[(-.62,1.72,1.3,.95)],1:[(0,1.72,1.5,.95)],2:[],3:[(0,1.72,1.5,.95)]}[i]
        with g.at(m,ry(a)): b=bosluk(P)+([(.4,1.25,.1,2.15)] if i==0 else []); g.duvar(-w/2,w/2,.1,1.15,'BP',b,YES,z=.02); g.duvar(-w/2,w/2,1.15,H,'OL',b,(.95,.94,.86)); [dpen(g,*p,ren=BEY,pan=(2,1)) for p in P]; i==0 and dkapi(g,.825,.1,.85,2.05,0,YES,0,True); g.L<2 and [g.box((s*w/2,H/2+.05,0),(.1,H-.1,.1),'BP',YES) for s in(-1,1)]
    sacat(g,-2.0,2.0,D+.7,-D-.35,H+.2,H-.02,PASK); g.L<2 and (boru(g,[(-1.2,H-.1,-.9),(-1.2,H+1.0,-.9)],.06,KOY),lathe(g,[(0,.13),(.1,.02)],'BP',KOY,8,m=tr(-1.2,H+1.05,-.9)@rz(PI/2)),lamba(g,.1,2.25,D),g.box((.8,.02,D+.45),(1.1,.16,.7),'BT',BET))
    return dict()
# ---- 20'lik yük konteyneri: gerçek trapez oluk
def konteyner(g,ren=KIR):
    W,L,H=1.22,3.03,2.59; pr=.036; Y0,Y1=.18,H-.1; t=ren
    if g.L==0:
        for s in(-1,1):
            n=20; z0,z1=-L+.12,L-.12; dz=(z1-z0)/n; P=[]
            for i in range(n): a=z0+i*dz; P+=[(a,0),(a+dz*.32,0),(a+dz*.5,1),(a+dz*.82,1)]
            P.append((z1,0))
            for (a,e),(b,f) in zip(P,P[1:]): x=lambda e:s*(W-.015-pr*e); q=[(x(f),Y0,b),(x(e),Y0,a),(x(e),Y1,a),(x(f),Y1,b)]; g.quad(*(q if s>0 else q[::-1]),'BP',t,uv=[(p[2]/2.6,p[1]/2.6) for p in(q if s>0 else q[::-1])])
        for i in range(14): a=-W+.1+(2*W-.2)*i/14; b=a+(2*W-.2)/14; e,f=(0,1) if i%2 else (1,0); q=[(b,Y0,-L+.02+pr*f),(a,Y0,-L+.02+pr*e),(a,Y1,-L+.02+pr*e),(b,Y1,-L+.02+pr*f)]; g.quad(*q,'BP',t,uv=[(p[0]/2.6,p[1]/2.6) for p in q])
    else: g.box((0,H/2,0),(W*2-.06,H-.2,L*2-.08),'BP',t)
    g.quad((-W+.03,H-.03,L-.05),(W-.03,H-.03,L-.05),(W-.03,H-.03,-L+.05),(-W+.03,H-.03,-L+.05),'BP',cok(t,.9)); g.quad((W,.1,L),(-W,.1,L),(-W,.1,-L),(W,.1,-L),'KT',(.4,.36,.3))
    if g.L==2: return dict()
    for sx in(-1,1):
        for z in(-L+.06,L-.06): g.box((sx*(W-.05),H/2,z),(.12,H,.12),'BP',cok(t,.9)); [g.box((sx*(W-.07),y,z*1.0),(.18,.13,.18),'BP',cok(t,.75)) for y in(.06,H-.06)]
        g.box((sx*(W-.03),.1,0),(.07,.17,L*2-.2),'BP',cok(t,.85)); g.box((sx*(W-.03),H-.06,0),(.07,.09,L*2-.2),'BP',cok(t,.9))
        if g.L==0: [g.box((sx*(W+.007),.1,z),(.006,.1,.34),'BY',(.03,.03,.03)) for z in(-1.0,1.0)]
    for z in(-L+.05,L-.05): g.box((0,.09,z),(W*2-.2,.16,.09),'BP',cok(t,.85)); g.box((0,H-.06,z),(W*2-.2,.11,.09),'BP',cok(t,.9))
    for s in(-1,1): g.box((s*W/2,H/2,L-.03),(W-.13,H-.32,.045),'BP',cok(t,1.05)); g.box((s*.012,H/2,L+.0),(.012,H-.3,.05),'BY',(.03,.03,.03)) if g.L==0 else 0
    if g.L==0:
        for s in(-1,1):
            for q in(.3,.86): 
                x=s*q*(W-.1); g.cyl((x,.16,L+.045),(x,H-.14,L+.045),.018,n=7,k='BP',t=(.8,.8,.8)); [g.box((x,y,L+.03),(.09,.06,.05),'BP',cok(t,.8)) for y in(.22,.8,1.7,H-.2)]; g.box((x-s*.16,1.02+.1*(q>.5),L+.06),(.34,.035,.02),'BP',(.75,.75,.75))
            [g.box((s*(W-.1),y,L+.01),(.1,.12,.05),'BP',cok(t,.8)) for y in(.4,1.0,1.6,2.2)]; [g.box((s*W/2,y,L+.0),(W-.2,.10,.03),'BP',cok(t,.96)) for y in(.75,1.35,1.95)]
        for s in(-1,1):
            with g.at(ry(s*PI/2),tr(0,0,W+.004)): g.box((s*1.1*-1,1.75,-.012),(2.0,.52,.02),'BP',t); g.quad((-s*1.1-1.0,1.5,0),(-s*1.1+1.0,1.5,0),(-s*1.1+1.0,2.0,0),(-s*1.1-1.0,2.0,0),'YZ',uv=[(.004,.996),(.496,.996),(.496,.879),(.004,.879)])
    return dict()
def kont1(g): return konteyner(g,(.22,.34,.50))
def kont2(g): return konteyner(g,(.30,.42,.34))
def kont3(g): return konteyner(g,(.80,.78,.72))
# ---- tonoz hangar 16x18, önü açık
def hangar(g):
    W,L=8,9; r=g.r; n=[16,10,8][g.L]; pr=[(math.cos(PI*i/n)*W,2.4+math.sin(PI*i/n)*4.6) for i in range(n+1)]; t=(.80,.83,.84); T=2.2; g.box((0,-.6,0),(16.4,1.3,18.4),'BT',(.92,.91,.88))
    acc=0
    for i,((x0,y0),(x1,y1)) in enumerate(zip(pr,pr[1:])):
        d=math.hypot(x1-x0,y1-y0); m=max(1,[8,3,1][g.L])
        for j in range(m):
            a,b=L+.35-(2*L+.7)*j/m,L+.35-(2*L+.7)*(j+1)/m; q=[(x0,y0,a),(x0,y0,b),(x1,y1,b),(x1,y1,a)]; uv=[(a/T,acc/T),(b/T,acc/T),(b/T,(acc+d)/T),(a/T,(acc+d)/T)]; k=1.007; Q=[(p[0]*k,p[1]*k,p[2]) for p in q]; tt=cok(t,r.uniform(.92,1.05)); g.quad(*Q,'OL',tt,uv=uv); g.quad(*q[::-1],'OL',cok(t,.72),uv=uv[::-1])
        acc+=d
    for s in(-1,1):
        with g.at(ry(s*PI/2),tr(0,0,W)): g.duvar(-L,L,.05,1.0,'BT',(),BET,z=.08); g.duvar(-L,L,1.0,2.45,'OL',(),t,z=.03); g.quad((L,.05,-.06),(-L,.05,-.06),(-L,2.45,-.06),(L,2.45,-.06),'OL',cok(t,.72))
    y=lambda x:2.4+4.6*math.sqrt(max(0,1-(x/W)**2))
    for z,fr in((-L+.05,0),(L-.05,1)):
        X=np.linspace(-W,W,[17,9,9][g.L])
        for a,b in zip(X,X[1:]):
            y0=5.0 if fr and abs((a+b)/2)<4.4 else .05; q=[(a,y0,z),(b,y0,z),(b,max(y0,y(b)),z),(a,max(y0,y(a)),z)]; uv=[(p[0]/T,p[1]/T) for p in q]; c=MAV; g.quad(*q,'OL',c if fr else cok(c,.75),uv=uv); g.quad(*q[::-1],'OL',cok(c,.75) if fr else c,uv=uv[::-1])
    for s in(-1,1): g.box((s*5.9,2.5,L+.14),(3.6,4.9,.1),'OL',(.86,.87,.84)); g.L<2 and (g.box((s*5.9,4.98,L+.16),(3.7,.12,.1),'BP',KOY),g.box((s*5.9,2.5,L+.2),(3.6,.1,.05),'BP',GRI),g.box((s*4.12,2.5,L+.2),(.08,4.9,.05),'BP',GRI),g.box((s*7.68,2.5,L+.2),(.08,4.9,.05),'BP',GRI))
    kir(g,(-W+.2,5.14,L+.13),(W-.2,5.14,L+.13),.2,.2,KOY,I=0); yazi(g,0,6.0,L+.2,5.4,.68,4)
    if g.L<2:
        for z in(-6.6,-3.3,0,3.3,6.6,8.7):
            P=[(x*.985,yy*.985 if yy>2.41 else yy,z) for x,yy in pr]; [kir(g,a,b,.12,.18,CEL,ust=(0,0,1)) for a,b in zip(P,P[1:])]; [kir(g,(s*(W-.1),.05,z),(s*(W-.1),2.42,z),.14,.18,CEL,ust=(1,0,0)) for s in(-1,1)]
        if g.L==0:
            for i in(3,6,8,10,13): kir(g,(pr[i][0]*.99,pr[i][1]*.985,-8.8),(pr[i][0]*.99,pr[i][1]*.985,8.8),.06,.08,CEL,I=0)
    for i in range(3): [palet(g,-6.4+dx,.05,-6+i*2.2,0,r.choice(['kasa','branda','cuval']),r.uniform(.8,1.3)) for dx in((-.6,.6) if g.L==0 else (0,))]; palet(g,6.4,.05,-6+i*2.6,0,r.choice(['varil','branda','kasa']),1.1); g.L==0 and palet(g,6.4,1.2,-6+i*2.6,.05,'kasa',.8)
    g.L==0 and [(boru(g,[(0,6.7,z),(0,6.1,z)],.012,KOY),lathe(g,[(0,.06),(.12,.09),(.34,.28),(.36,.28)],'BP',GRI,14,m=tr(0,6.1,z)@rz(-PI/2)),g.cyl((0,5.74,z),(0,5.76,z),.22,n=10,k='BY',t=(1,.95,.8),win=255)) for z in(-5,0,5)]
    return dict()
# ---- çelik silo: H ayaklar, huni, kuşaklar, merdiven, taşma borusu
def silo(g):
    n=[28,16,10][g.L]; t=(.80,.83,.84); R=2.78; up=tr(0,0,0)@rz(PI/2); g.box((0,-.3,0),(6.4,1.0,6.4),'BT',BET)
    lathe(g,[(2.3,0),(2.3,.34),(2.75,.46),(5.0,2.72),(5.2,R),(5.31,R)],'BP',cok(t,.9),n,m=up)
    # gövde: sac oluğu düşey
    N=n; Y=[5.3,7.3,9.6,12.0,14.42] if g.L==0 else [5.3,14.42]
    for i in range(N):
        a,b=2*PI*i/N,2*PI*(i+1)/N; p,q=(math.cos(a),math.sin(a)),(math.cos(b),math.sin(b))
        for y0,y1 in zip(Y,Y[1:]):
            P=[V(q[0]*R,y0,q[1]*R),V(p[0]*R,y0,p[1]*R),V(p[0]*R,y1,p[1]*R),V(q[0]*R,y1,q[1]*R)]; no=[(q[0],0,q[1]),(p[0],0,p[1]),(p[0],0,p[1]),(q[0],0,q[1])]; g.put(P,no,[((N-i-1)*2*PI*R/N/2.2,y0/2.2),((N-i)*2*PI*R/N/2.2,y0/2.2),((N-i)*2*PI*R/N/2.2,y1/2.2),((N-i-1)*2*PI*R/N/2.2,y1/2.2)],'OL',[[0,1,2],[0,2,3]],t)
    lathe(g,[(14.40,R),(14.42,R+.05),(14.6,R+.05),(14.72,R+.06),(16.2,.7),(16.6,.68),(16.6,0)],'BP',cok(t,.95),n,m=up)
    if g.L==2: [g.box((math.cos(i*PI/2+.8)*2.5,2.6,math.sin(i*PI/2+.8)*2.5),(.25,5.2,.25),'BP',CEL) for i in range(4)]; return dict()
    for y in(5.2,7.5,9.8,12.2): lathe(g,[(y-.07,R),(y-.06,R+.07),(y+.06,R+.07),(y+.07,R)],'BP',CEL,n,m=up)
    for i in range(8):
        a=i/8*2*PI; b=(i+1)/8*2*PI; p=(math.cos(a)*2.55,math.sin(a)*2.55); q=(math.cos(b)*2.55,math.sin(b)*2.55); kir(g,(p[0],.2,p[1]),(p[0],5.25,p[1]),.2,.22,CEL,ust=(math.cos(a),0,math.sin(a))); g.box((p[0],.24,p[1]),(.42,.05,.42),'BP',CEL)
        if i%2==0 or g.L==0: g.cyl((p[0],.5,p[1]),(q[0],4.4,q[1]),.04,n=5,k='BP',t=CEL,kap=False); g.L==0 and i%2 and g.cyl((q[0],.5,q[1]),(p[0],4.4,p[1]),.04,n=5,k='BP',t=CEL,kap=False)
    dikmer(g,0,R+.16,.25,15.3); m=12 if g.L==0 else 6; korku(g,[(math.cos(i/m*2*PI)*2.35,15.25-.12,math.sin(i/m*2*PI)*2.35) for i in range(m+1)],.95,ara=2)
    boru(g,[(-R-.18,.3,-.9),(-R-.18,15.4,-.9),(-R+.8,16.3,-.9)],.09,GRI); yaz=[(math.sin(q)*(R+.05),math.cos(q)*(R+.05)) for q in(-.95,-.6)] 
    with g.at(ry(-.78)): g.box((0,9.6,R+.0),(1.9,.6,.06),'BP',MAV); yazi(g,0,9.6,R+.06,1.8,.5,7,0,.5)
    g.box((0,1.9,0),(.7,.7,.7),'BP',TUR); g.cyl((-.9,1.9,0),(.9,1.9,0),.06,n=6,k='BP',t=CEL)
    return dict()
# ---- eğik bant konveyör: kafes kirişli köprü, bant ve makaralar, yürüme yolu, ayaklar. A(1.2 m) -> B(13.5 m)
def bantkopru(g,A,B,w=.8,h=.7,yol=1,ort=0,t=TUR):
    A,B=V(*A),V(*B); m,L=yon(A,B); n=max(2,round(L/1.7)); 
    with g.at(m):
        if g.L==2: g.box((0,0,L/2),(w*2,h,L),'BP',t); g.box((0,h/2+.12,L/2),(w*1.4,.06,L),'BY',(.05,.05,.05)); return m,L
        for s in(-1,1):
            for y in(-h/2,h/2): g.box((s*w,y,L/2),(.09,.09,L),'BP',t)
            for i in range(n):
                a,b=L*i/n,L*(i+1)/n; g.L==0 and g.box((s*w,0,a+.03),(.06,h,.06),'BP',t); g.cyl((s*w,-h/2 if i%2 else h/2,a),(s*w,h/2 if i%2 else -h/2,b),.026,n=4,k='BP',t=t,kap=False)
        for i in range(n+1): g.box((0,-h/2,L*i/n),(w*2,.07,.07),'BP',cok(t,.8))
        # bant: oluklu taşıyıcı, dönüş kolu
        for x0,y0,x1,y1 in((-.52,.20,-.24,.10),(-.24,.10,.24,.10),(.24,.10,.52,.20)): g.quad((x0,h/2+y0,L),(x0,h/2+y0,0),(x1,h/2+y1,0),(x1,h/2+y1,L),'BY',(.05,.05,.052)) if 0 else g.quad((x0,h/2+y0,L),(x1,h/2+y1,L),(x1,h/2+y1,0),(x0,h/2+y0,0),'BY',(.055,.055,.057)); g.quad((x0,h/2+y0-.02,0),(x1,h/2+y1-.02,0),(x1,h/2+y1-.02,L),(x0,h/2+y0-.02,L),'BY',(.045,.045,.047))
        g.quad((.5,-h/2+.12,0),(-.5,-h/2+.12,0),(-.5,-h/2+.12,L),(.5,-h/2+.12,L),'BY',(.05,.05,.05)); g.quad((-.5,-h/2+.13,0),(.5,-h/2+.13,0),(.5,-h/2+.13,L),(-.5,-h/2+.13,L),'BY',(.05,.05,.05))
        if g.L==0:
            for i in range(round(L/1.2)): z=.6+i*1.2; g.cyl((-.24,h/2+.05,z),(.24,h/2+.05,z),.045,n=7,k='BP',t=CEL); [g.cyl((s*.25,h/2+.05,z),(s*.56,h/2+.17,z),.045,n=7,k='BP',t=CEL) for s in(-1,1)]; [g.box((s*.6,h/2+.09,z),(.05,.2,.06),'BP',CEL) for s in(-1,1)]
            for s in(-1,1): g.box((s*w*1.02,h/2+.25,L/2),(.03,.03,L),'BP',CEL)
            # bant üstündeki malzeme
            for i in range(round(L/.42)):
                with g.at(tr(g.u(-.16,.16),h/2+.15,i*.42+g.u(0,.3)),ry(g.u(0,3)),rz(g.u(-.5,.5))): s=g.u(.10,.2); g.box((0,0,0),(s,s*.7,s*.9),'BT',(.75,.74,.71))
        g.cyl((-.56,h/2-.18,.0),(.56,h/2-.18,.0),.26,n=14 if g.L==0 else 8,k='BP',t=CEL); g.cyl((-.56,h/2-.18,L),(.56,h/2-.18,L),.26,n=14 if g.L==0 else 8,k='BP',t=CEL)
        if ort:   # oluklu sac örtü
            N=6 if g.L==0 else 3
            for i in range(N):
                a0,a1=PI*(.06+.88*i/N),PI*(.06+.88*(i+1)/N); p=lambda a:((w+.02)*math.cos(a),h/2+.1+.62*math.sin(a)); P,Q=p(a0),p(a1); z0,z1=1.6,L-.8; T=2.2; q=[(P[0],P[1],z1),(P[0],P[1],z0),(Q[0],Q[1],z0),(Q[0],Q[1],z1)]; uv=[(z1/T,i*.12),(z0/T,i*.12),(z0/T,i*.12+.12),(z1/T,i*.12+.12)]; g.quad(*q,'OL',(.72,.78,.80),uv=uv); g.quad(*q[::-1],'OL',(.5,.53,.54),uv=uv[::-1])
        if yol:
            g.box((-w-.42,-h/2+.05,L/2),(.72,.05,L-.4),'PS',(.7,.66,.64)); g.L==0 and [g.box((-w-.42,-h/2-.03,L*i/n),(.8,.08,.06),'BP',cok(t,.8)) for i in range(n+1)]
            korku(g,[(-w-.76,-h/2+.08,.3),(-w-.76,-h/2+.08,L-.3)],1.0,SAR,1.9)
    return m,L
def bant(g):
    A,B=V(0,1.3,-13),V(0,13.5,11); bantkopru(g,A,B,ort=1); t=TUR
    for f in(.22,.5,.78,.97):
        c=A+(B-A)*f; y=c[1]-.42; [kir(g,(s*1.4,-.2,c[2]),(s*.72,y,c[2]),.18,.2,CEL,ust=(0,0,1)) for s in(-1,1)]; g.L<2 and [g.box((s*1.4,.0,c[2]),(.7,.4,.7),'BT',BET) for s in(-1,1)]
        k=max(1,round(y/2.6)); x=lambda h:1.4-.68*h/y
        for i in range(k+1): h=.5+(y-.6)*i/k; kir(g,(-x(h),h,c[2]),(x(h),h,c[2]),.09,.09,CEL,I=0)
        if g.L<2:
            for i in range(k): h0,h1=.5+(y-.6)*i/k,.5+(y-.6)*(i+1)/k; g.cyl((-x(h0),h0,c[2]),(x(h1),h1,c[2]),.035,n=5,k='BP',t=CEL,kap=False); g.L==0 and g.cyl((x(h0),h0,c[2]),(-x(h1),h1,c[2]),.035,n=5,k='BP',t=CEL,kap=False)
    # besleme hunisi ve tepe tahriki
    H=[(-1.75,3.0,-14.8),(1.75,3.0,-14.8),(1.75,3.0,-11.4),(-1.75,3.0,-11.4)]; h=[(-.45,1.9,-13.5),(.45,1.9,-13.5),(.45,1.9,-12.6),(-.45,1.9,-12.6)]
    for i in range(4): j=(i+1)%4; g.quad(H[j],H[i],h[i],h[j],'PS',PASK); g.quad(H[i],H[j],h[j],h[i],'PS',cok(PASK,.7)); g.L<2 and kir(g,H[i],H[j],.12,.12,cok(PASK,.9),k='PS',I=0)
    [kir(g,(s*1.7,-.2,z),(s*1.7,3.0,z),.16,.16,PASK,k='PS',ust=(1,0,0)) for s in(-1,1) for z in(-14.7,-11.5)]
    g.box((.95,13.2,10.7),(.55,.5,.8),'BP',MAV); g.L<2 and g.cyl((1.0,13.2,11.05),(1.0,13.2,11.7),.22,n=12,k='BP',t=MAV); boru(g,[(0,13.4,11.3),(0,12.4,11.7)],.42,PASK,'PS',10)
    return dict()
# ---- çeneli taş kırıcı: ayaklı platform, volan, huni, çıkış bandı
def kirici(g):
    r=g.r; [ (kir(g,(sx*1.8,-.2,sz*1.5),(sx*1.8,3.6,sz*1.5),.26,.28,CEL,ust=(1,0,0)),g.box((sx*1.8,.05,sz*1.5),(.7,.5,.7),'BT',BET)) for sx in(-1,1) for sz in(-1,1)]
    g.box((0,3.68,0),(5.4,.12,4.6),'PS',(.72,.68,.66)); [kir(g,(-2.7,3.55,z),(2.7,3.55,z),.16,.24,CEL) for z in(-2.2,-1.5,1.5,2.2)]; [kir(g,(x,3.55,-2.2),(x,3.55,2.2),.16,.24,CEL) for x in(-2.6,2.6)]
    if g.L<2:
        for s in(-1,1): g.cyl((s*1.8,.4,-1.5),(s*1.8,3.4,1.5),.045,n=5,k='BP',t=CEL); g.cyl((s*1.8,.4,1.5),(s*1.8,3.4,-1.5),.045,n=5,k='BP',t=CEL)
        korku(g,[(-2.6,3.74,2.2),(-2.6,3.74,-2.2),(2.6,3.74,-2.2),(2.6,3.74,2.2)]); basamak(g,(4.9,.05,1.7),(2.6,3.74,1.7),.8)
    # gövde
    g.box((0,4.55,0),(1.7,1.6,2.1),'BP',SAR); g.box((0,3.05,0),(1.3,1.2,1.5),'PS',PASK)
    if g.L<2:
        for s in(-1,1): lathe(g,[(0,0),(0,.78),(.02,.84),(.2,.84),(.22,.78),(.22,.62),(.12,.6),(.12,.2),(.26,.16),(.26,0)] if s>0 else [(-.26,0),(-.26,.16),(-.12,.2),(-.12,.6),(-.22,.62),(-.22,.78),(-.2,.84),(-.02,.84),(0,.78),(0,0)],'BP',KOY,24,m=tr(s*.95,4.7,-.35)); [g.box((s*.87,4.55,z),(.06,1.6,.12),'BP',cok(SAR,.85)) for z in(-.9,.0,.9)]
        g.box((1.12,4.35,-1.55),(.5,.55,.8),'BP',MAV); g.cyl((1.12,4.35,-1.95),(1.12,4.35,-2.15),.2,n=10,k='BP',t=MAV); g.L==0 and [g.box((1.17,4.7,-.95),(.05,.03,1.2),'BY',(.05,.05,.05)),g.box((1.17,4.2,-.95),(.05,.03,1.2),'BY',(.05,.05,.05))]
        g.box((-.88,4.55,.0),(.02,.5,1.0),'BP',(.95,.94,.9)); 
    # huni, içi taş
    U=[(-2.4,6.8,-2.3),(2.4,6.8,-2.3),(2.4,6.8,1.9),(-2.4,6.8,1.9)]; D_=[(-.8,5.35,-.9),(.8,5.35,-.9),(.8,5.35,.9),(-.8,5.35,.9)]
    for i in range(4):
        j=(i+1)%4; g.quad(U[j],U[i],D_[i],D_[j],'PS',PASK); g.quad(U[i],U[j],D_[j],D_[i],'PS',cok(PASK,.6)); g.L<2 and (kir(g,U[i],U[j],.12,.14,PASK,k='PS',I=0),kir(g,(V(*U[i])+V(*U[j]))/2,(V(*D_[i])+V(*D_[j]))/2,.1,.12,cok(PASK,.9),k='PS',I=0))
    [kir(g,(sx*2.1,3.7,sz*1.9-.2),(sx*2.1,6.4,sz*1.9-.2),.12,.12,CEL,I=0) for sx in(-1,1) for sz in(-1,1)] if g.L<2 else 0
    for i in range([46,10,0][g.L]):
        with g.at(tr(r.uniform(-1.6,1.6),6.3+r.uniform(-.1,.35),r.uniform(-1.7,1.3)),ry(r.random()*3),rz(r.uniform(-.6,.6))): s=r.uniform(.25,.55)*(1 if g.L==0 else 2); g.box((0,0,0),(s*1.2,s*.8,s),'BT',cok((1.0,.98,.93),r.uniform(.75,1.05)))
    # çıkış bandı ve altındaki yığın
    bantkopru(g,(0,2.3,.4),(0,6.4,12),w=.62,h=.5,yol=0); 
    for s in(-1,1): kir(g,(s*1.4,-.2,9),(s*.62,5.1,9),.14,.16,CEL,ust=(0,0,1))
    kir(g,(-1.1,2.2,9),(1.1,2.2,9),.08,.08,CEL,I=0); yigin(g,0,12.6,1.9,1.5,'BT',(1.05,1.02,.96),[60,14,0][g.L])
    return dict()
def yigin(g,x,z,R,H,k,t,n):   # taş/kömür yığını: dalgalı koni + yüzeyde parçalar
    r=g.r; N,M=[(28,7),(14,4),(9,2)][g.L]; f=[r.uniform(0,6) for _ in range(6)]; P=[];U=[];F=[]
    q=lambda a,d:(x+math.cos(a)*d*R*(1+.10*math.sin(3*a+f[0])+.06*math.sin(5*a+f[1])),max(-.25,H*(1-d)**1.15*(1+.10*math.sin(4*a+f[2]+d*5))+.05*math.sin(9*a+f[3])*math.sin(d*11+f[4])-.12*(d>.98)),z+math.sin(a)*d*R*(1+.10*math.sin(3*a+f[0])+.06*math.sin(5*a+f[1])))
    for j in range(M+1):
        for i in range(N+1): p=q(2*PI*i/N,j/M); P.append(p); U.append((p[0]/2.2,p[2]/2.2+p[1]/3))
    for j in range(M):
        for i in range(N): a=j*(N+1)+i; F+=[[a,a+1,a+N+2],[a,a+N+2,a+N+1]]
    P=np.array(P); No=np.zeros_like(P)
    for a in F: c=np.cross(P[a[1]]-P[a[0]],P[a[2]]-P[a[0]]); No[a]+=c
    if No[:,1].sum()<0: F=[a[::-1] for a in F]; No=-No
    No/=np.maximum(np.linalg.norm(No,axis=1,keepdims=True),1e-9); g.put(P,No,U,k,F,t)
    for i in range(n):
        a,d=r.uniform(0,2*PI),math.sqrt(r.random())*1.06; p=q(a,min(1,d)); s=r.uniform(.12,.34)*(1 if g.L==0 else 1.9)*(1+.5*(d>.8))
        with g.at(tr(p[0]*1+(d>1)*math.cos(a)*.2,max(p[1],0)+s*.12,p[2]),ry(r.random()*3),rz(r.uniform(-.6,.6)),rx(r.uniform(-.5,.5))): g.box((0,0,0),(s*1.25,s*.75,s),k,cok(t,r.uniform(.8,1.15)))
def komur(g): yigin(g,0,0,3.5,2.1,'BT',(.10,.10,.108),[170,30,0][g.L]); return dict()
# ---- maden kuyusu kulesi ve tuğla vinç dairesi
def kuyu(g):
    r=g.r; t=(.55,.24,.18); X=lambda h:2.4-1.3*h/15; Z=lambda h:3-1.8*h/15
    for s in(-1,1):
        for z in(-1,1): kir(g,(s*2.4,-.2,z*3),(s*1.1,15,z*1.2),.32,.34,t,ust=(0,0,1)); g.box((s*2.4,.05,z*3),(.9,.5,.9),'BT',BET)
        kir(g,(s*1.1,14.8,.6),(s*2.2,0,9.5),.34,.4,t); g.box((s*2.2,.05,9.6),(.9,.5,.9),'BT',BET)
    lv=[0.4,3.4,6.4,9.2,12,14.7]
    for a,b in zip(lv,lv[1:]):
        for s in(-1,1): kir(g,(-X(b),b,s*Z(b)),(X(b),b,s*Z(b)),.16,.18,t); kir(g,(s*X(b),b,-Z(b)),(s*X(b),b,Z(b)),.16,.18,t)
        if g.L<2:
            for s in(-1,1):
                for q in(-1,1): 
                    if g.L==0 or q>0: kir(g,(-q*X(a),a,s*Z(a)),(q*X(b),b,s*Z(b)),.10,.10,cok(t,.92),I=0); kir(g,(s*X(a),a,-q*Z(a)),(s*X(b),b,q*Z(b)),.10,.10,cok(t,.92),I=0)
                g.L==0 and [g.box((s*X(b)+0,b,q*(Z(b)+.02)),(.5,.45,.03),'BP',cok(t,.85)) for q in(-1,1)]
    if g.L<2:   # arka ayak bağlantıları
        for f in(.3,.55,.8): p=[V(s*(1.1+1.1*f),14.8*(1-f),.6+8.9*f) for s in(-1,1)]; kir(g,p[0],p[1],.14,.16,t); 
        for f0,f1 in((.3,.55),(.55,.8)): a,b=V(-(1.1+1.1*f0),14.8*(1-f0),.6+8.9*f0),V(1.1+1.1*f1,14.8*(1-f1),.6+8.9*f1); g.cyl(a,b,.05,n=5,k='BP',t=t)
    g.box((0,15.1,0),(4.2,.14,4.),'PS',(.7,.66,.64)); [kir(g,(-2.1,14.95,z),(2.1,14.95,z),.16,.2,t) for z in(-1.9,-.6,.6,1.9)]; g.L<2 and korku(g,[(-2,15.17,-1.9),(2,15.17,-1.9),(2,15.17,1.9),(-2,15.17,1.9),(-2,15.17,-1.9)])
    for x in(-.55,.55):   # makaralar
        lathe(g,[(-.09,1.45),(-.10,1.66),(-.05,1.68),(-.035,1.56),(.035,1.56),(.05,1.68),(.10,1.66),(.09,1.45),(-.09,1.45)],'BP',KOY,32,m=tr(x,16.95,0)); g.cyl((x-.16,16.95,0),(x+.16,16.95,0),.17,n=10,k='BP',t=KOY)
        g.L<2 and [g.cyl((x,16.95,0),(x,16.95+math.cos(i/8*2*PI)*1.5,math.sin(i/8*2*PI)*1.5),.04,n=5,k='BP',t=KOY,kap=False) for i in range(8)]
        g.cyl((x,16.95+.6,1.5),(x*.6,2.4,12.4),.022,n=4,k='BY',t=(.08,.08,.08),kap=False); g.cyl((x,16.9,-1.6),(x,1,-1.6),.022,n=4,k='BY',t=(.08,.08,.08),kap=False)
        [kir(g,(x+s*.26,15.15,-1.2),(x+s*.26,16.95,0),.1,.14,t,I=0) for s in(-1,1)]; [kir(g,(x+s*.26,15.15,1.2),(x+s*.26,16.95,0),.1,.14,t,I=0) for s in(-1,1)]
    dikmer(g,1.55,1.95,3.3,15.2,a=.0) if 0 else 0
    # kuyu başı sac dairesi
    for i,(a,w,l) in enumerate(((0,4.2,2.3),(PI/2,4.6,2.1),(PI,4.2,2.3),(-PI/2,4.6,2.1))):
        with g.at(ry(a),tr(0,0,l)): b=[(-1.1,1.1,.05,2.75)] if i==0 else []; g.duvar(-w/2,w/2,-.3,3.2,'OL',b,YES); i==0 and (kepenk(g,0,.05,2.2,2.7,0,GRI,.35,.3),g.box((0,.8,-.4),(2.3,1.7,.04),'BY',(.03,.03,.03)))
    g.box((0,3.25,0),(4.5,.12,4.9),'OL',cok(YES,.8)); yazi(g,-1.55,1.7,2.33,.95,.24,6,.5,1); 
    # vinç dairesi
    W,D,H=2.7,2.3,4.4
    with g.at(tr(0,0,12.6)):
        for i,(a,w,l) in enumerate(((0,5.4,D),(PI/2,4.6,W),(PI,5.4,D),(-PI/2,4.6,W))):
            P={0:[(1.3,2.3,1.5,1.5)],1:[(0,2.4,1.5,1.4)],2:[],3:[(0,2.4,1.5,1.4)]}[i]
            with g.at(ry(a),tr(0,0,l)): b=bosluk(P)+([(-1.7,-.7,.1,2.3)] if i==0 else [(-.9,.9,2.2,3.2)] if i==2 else []); g.duvar(-w/2,w/2,-.4,H,'TG',b,(1.12,1.08,1.05)); [dpen(g,*p,ren=YES,pan=(3,3)) for p in P]; i==0 and (dkapi(g,-1.2,.1,1.,2.2,0,YES),g.L<2 and lamba(g,-.35,2.6,0)); i==2 and g.quad((-.9,2.2,-.2),(.9,2.2,-.2),(.9,3.2,-.2),(-.9,3.2,-.2),'BY',(.03,.03,.03)); g.L<2 and g.box((0,H-.12,.03),(w+.1,.3,.12),'BT',BET)
        for s in(1,-1): sacat(g,-W-.35,W+.35,s*(D+.45),0,H-.05,H+1.1,KIR)
        for s in(-1,1): q=[(s*W,H,-D),(s*W,H,D),(s*W,H+1.0,0)]; q=q if s<0 else [q[1],q[0],q[2]]; g.quad(q[0],q[1],q[2],q[2],'TG',(1.12,1.08,1.05),uv=[(p[2]/1.9,p[1]/1.9) for p in(q[0],q[1],q[2],q[2])])
    return dict()
# ---- maden arabası (ray parçası üstünde)
def mvagon(g):
    r=g.r; t=PASK
    for s in(-.45,.45): g.box((s,.0,0),(.06,.12,7),'PS',(.55,.5,.47)); g.L==0 and g.box((s,-.05,0),(.13,.02,7),'PS',(.5,.45,.42))
    if g.L<2:
        for i in range(10): g.tahta((0,-.10,-3.2+i*.71),(1.5,.10,.2),(.5,.44,.38))
    U=[(-.62,1.45,-1.05),(.62,1.45,-1.05),(.62,1.45,1.05),(-.62,1.45,1.05)]; M=[(-.62,.95,-1.0),(.62,.95,-1.0),(.62,.95,1.0),(-.62,.95,1.0)]; D_=[(-.28,.42,-.85),(.28,.42,-.85),(.28,.42,.85),(-.28,.42,.85)]
    for A,B in((U,M),(M,D_)):
        for i in range(4): j=(i+1)%4; g.quad(A[j],A[i],B[i],B[j],'PS',t); g.quad(A[i],A[j],B[j],B[i],'PS',cok(t,.55))
    for i in range(4): kir(g,U[i],U[(i+1)%4],.06,.07,cok(t,.9),k='PS',I=0)
    if g.L<2:
        for z in(-.55,0,.55):
            for s in(-1,1): g.box((s*.64,1.2,z),(.04,.5,.07),'PS',cok(t,.85))
        g.box((0,.36,0),(.5,.1,2.3),'PS',cok(t,.8)); [g.cyl((0,.36,s*1.15),(0,.36,s*1.35),.05,n=6,k='PS',t=t) for s in(-1,1)]; [g.box((0,.36,s*1.36),(.24,.18,.05),'PS',t) for s in(-1,1)]
    for z in(-.55,.55):
        g.cyl((-.5,.23,z),(.5,.23,z),.035,n=6,k='PS',t=t)
        for s in(-1,1): lathe(g,[(-.05,0),(-.05,.17),(-.03,.2),(.03,.2),(.035,.24),(.055,.24),(.055,0)] if s<0 else [(-.055,0),(-.055,.24),(-.035,.24),(-.03,.2),(.03,.2),(.05,.17),(.05,0)],'PS',(.6,.55,.52),14,m=tr(s*.45,.23,z))
    g.quad((-.6,1.3,1.02),(.6,1.3,1.02),(.6,1.3,-1.02),(-.6,1.3,-1.02),'BT',(.09,.09,.095))
    for i in range([46,8,0][g.L]):
        x,z=r.uniform(-.5,.5),r.uniform(-.92,.92); s=r.uniform(.12,.26)*(1 if g.L==0 else 2)
        with g.at(tr(x,1.34+.22*(1-abs(x)/.6)*(1-abs(z)/1.1)*r.uniform(.4,1),z),ry(r.random()*3),rz(r.uniform(-.6,.6))): g.box((0,0,0),(s*1.2,s*.8,s),'BT',cok((.10,.10,.108),r.uniform(.8,1.4)))
    return dict()
# ---- su kulesi: altı ayak, perçinli sac hazne
def sukule(g):
    n=[28,14,10][g.L]; t=(.86,.88,.86); up=rz(PI/2); q=6; A=lambda i,h:(math.cos(i/q*2*PI)*(3-.8*h/14),h,math.sin(i/q*2*PI)*(3-.8*h/14))
    for i in range(q):
        a=i/q*2*PI; kir(g,A(i,-.2),A(i,13.8),.24,.26,CEL,ust=(math.cos(a),0,math.sin(a))); g.box((A(i,0)[0],.05,A(i,0)[2]),(.8,.5,.8),'BT',BET)
        for h0,h1 in((.6,4.6),(4.6,9.0),(9.0,13.4)):
            kir(g,A(i,h1),A(i+1,h1),.12,.14,CEL,I=0); g.L<2 and g.cyl(A(i,h0),A(i+1,h1),.028,n=4,k='BP',t=CEL,kap=False); g.L==0 and g.cyl(A(i+1,h0),A(i,h1),.028,n=4,k='BP',t=CEL,kap=False)
    lathe(g,[(12.7,0),(13.0,1.2),(13.5,2.2),(14.2,2.9),(14.6,3.08),(15.0,3.12)],'BP',cok(t,.9),n,m=up); lathe(g,[(15.0,3.12),(18.2,3.12)],'BP',t,n,m=up); lathe(g,[(18.19,3.12),(18.21,3.3),(18.5,3.3),(20.1,.5),(20.2,.42),(20.6,.4),(20.6,0)],'BP',(.55,.30,.24),n,m=up)
    if g.L==2: return dict()
    for y in(14.85,16.1,17.25): lathe(g,[(y-.05,3.12),(y-.04,3.17),(y+.04,3.17),(y+.05,3.12)],'BP',cok(t,.85),n,m=up)
    lathe(g,[(14.2,3.0),(14.2,3.95),(14.28,3.95),(14.28,3.0)],'PS',(.7,.66,.64),n,m=up); korku(g,[(math.cos(i/14*2*PI)*3.9,14.28,math.sin(i/14*2*PI)*3.9) for i in range(15)],1.05,GRI,3)
    boru(g,[(0,-.2,0),(0,13,0)],.2,(.5,.56,.6),n=12); g.box((0,.5,0),(1.4,1.4,1.4),'BT',BET); dikmer(g,0,3.05-.0,.2,14.4,0,GRI) if 0 else dikmer(g,*(lambda a:(a[0]*1.06,a[2]*1.06))(A(1.5,0)),.2,14.3,-PI/2+0 if 0 else PI/2-1.5/6*2*PI,GRI)
    return dict()
# ---- hızar: ahşap direkli sundurma, testere tezgâhı, tomruk arabası, kereste istifi
def hizar(g):
    r=g.r; t=(.78,.66,.54); H=4.5; X=(-7.6,-2.6,2.6,7.6)
    for x in X:
        for z in(-4.2,4.2):
            g.box((x,H/2-.1,z),(.26,H+.2,.26),'RW',cok(t,r.uniform(.85,1.05))); g.L<2 and g.box((x,.0,z),(.5,.5,.5),'BT',BET)
            if g.L==0: [kir(g,(x+s*.1,H-1.0,z),(x+s*1.0,H-.1,z),.12,.12,t,k='RW',I=0) for s in(-1,1)]
        kir(g,(x,H,-5.2),(x,H,5.2),.18,.24,t,k='RW',I=0); kir(g,(x,H-.1,-5.3),(x,H+1.7,0),.14,.2,t,k='RW',I=0); kir(g,(x,H-.1,5.3),(x,H+1.7,0),.14,.2,t,k='RW',I=0); g.L<2 and kir(g,(x,H,0),(x,H+1.6,0),.16,.16,t,k='RW',I=0)
    for z in(-4.2,4.2): kir(g,(-8.3,H-.18,z),(8.3,H-.18,z),.18,.22,t,k='RW',I=0)
    if g.L==0: [kir(g,(-8.6,H+1.72-q*.35,s*q),(8.6,H+1.72-q*.35,s*q),.08,.09,cok(t,.9),k='RW',I=0) for s in(-1,1) for q in(.3,1.6,2.9,4.2,5.1)]
    for s in(1,-1): sacat(g,-8.7,8.7,s*5.5,0,H-.12,H+1.82,PASK)
    kir(g,(-8.75,H+1.88,0),(8.75,H+1.88,0),.5,.08,cok(PASK,.8),I=0)
    if g.L==0: [g.tahta((-7.9+i*.262,H/2-.05,-4.38),(.245,H-.5+r.uniform(-.1,.1),.035),cok(t,.95),e=.2) for i in range(61)]
    else: g.duvar(-8,8,0,H-.3,'DT',(),t,z=-4.38); g.L==1 and g.quad((8,0,-4.40),(-8,0,-4.40),(-8,H-.3,-4.40),(8,H-.3,-4.40),'DT',t)
    if g.L==0: g.quad((8,0,-4.40),(-8,0,-4.40),(-8,H-.3,-4.40),(8,H-.3,-4.40),'DT',cok(t,.8))
    # tezgâh
    g.box((0,.62,0),(12,.1,.9),'PS',(.75,.72,.7)); [kir(g,(-6,.5,z),(6,.5,z),.1,.2,YES) for z in(-.42,.42)]; [g.box((x,.22,z),(.12,.5,.12),'BP',YES) for x in np.linspace(-5.8,5.8,7 if g.L==0 else 3) for z in(-.42,.42)]
    if g.L<2:
        lathe(g,[(-.004,0),(-.004,.74),(.004,.74),(.004,0)],'BP',(.95,.96,.98),36,m=tr(0,.80,0)@ry(PI/2)); g.cyl((0,.8,-.1),(0,.8,.1),.12,n=10,k='BP',t=KOY); g.L==0 and [g.box((math.cos(i/36*2*PI)*.75,.8+math.sin(i/36*2*PI)*.75,0),(.03,.03,.01),'BP',(.9,.9,.9)) for i in range(36)]
        g.box((.0,.5,-1.25),(1.0,.9,.7),'BP',YES); g.cyl((.2,1.1,-1.25),(.9,1.1,-1.25),.24,n=12,k='BP',t=MAV); g.box((0,1.72,-.3),(.6,.06,.6),'BP',SAR); g.box((-.3,1.2,-.62),(.06,1.0,.06),'BP',SAR)
        g.L==0 and [g.cyl((x,.70,-.4),(x,.70,.4),.05,n=8,k='BP',t=CEL) for x in np.linspace(-5.6,5.6,15) if abs(x)>.9]
    g.cyl((-4.2,1.04,0),(-.8,1.04,0),.30,.27,n=14 if g.L==0 else 7,k='GO' if 0 else 'RW',t=(.42,.34,.28),uc='UC')
    for j in range(3 if g.L<2 else 1): g.box((3.4,.72+j*.055,.0+j*.02),(3.6,.05,.55),'RW',(1.15,.95,.72))
    for x,z,n,m in((5.6,-2.9,5,9),(1.6,-3.1,5,6),(-5.2,-3.0,4,7)):   # kereste istifi
        if g.L==0: [g.box((x+r.uniform(-.05,.05),.18+j*.075,z+(i-(n-1)/2)*.2),(3.6,.055,.18),'RW',cok((1.15,.96,.74),r.uniform(.85,1.08))) for j in range(m) for i in range(n)]; [g.box((x+q,.10,z),(.1,.1,n*.2),'RW',t) for q in(-1.4,0,1.4)]
        else: g.box((x,.12+m*.0375,z),(3.6,m*.075,n*.2),'DT',(1.1,.92,.72))
    yigin(g,.3,1.9,1.1,.55,'SM' if 0 else 'RW',(1.25,1.05,.78),0); g.L==0 and yigin(g,-2.2,-1.9,.8,.4,'RW',(1.25,1.05,.78),0)
    return dict()
# ---- akaryakıt/ham petrol tankı: kaynaklı sac kuşaklar, sarmal merdiven
def tank(g):
    n=[44,22,12][g.L]; R=6; t=(.98,.97,.93); up=rz(PI/2); T=4.4; lathe(g,[(-.5,6.6),(.12,6.6),(.12,5.9)],'BT',BET,n,m=up); Y=[.12,2.3,4.7,7.2]
    for y0,y1 in zip(Y,Y[1:]):
        o=g.r.random()
        for i in range(n):
            if i%(n//4)==0: o=g.r.random(); ov=g.r.random()
            a,b=2*PI*i/n,2*PI*(i+1)/n; p,q=(math.cos(a),math.sin(a)),(math.cos(b),math.sin(b)); P=[(q[0]*R,y0,q[1]*R),(p[0]*R,y0,p[1]*R),(p[0]*R,y1,p[1]*R),(q[0]*R,y1,q[1]*R)]; u=lambda k:-k*2*PI*R/n/T+o+20; g.put(P,[(q[0],0,q[1]),(p[0],0,p[1]),(p[0],0,p[1]),(q[0],0,q[1])],[(u(i+1),y0/T+ov),(u(i),y0/T+ov),(u(i),y1/T+ov),(u(i+1),y1/T+ov)],'BP',[[0,1,2],[0,2,3]],t)
    lathe(g,[(7.19,R),(7.2,R+.1),(7.42,R+.1),(7.42,R-.05),(8.35,.6),(8.4,0)],'BP',cok(t,.92),n,m=up)
    if g.L==2: return dict()
    for y in(2.5,4.9): lathe(g,[(y-.03,R),(y-.02,R+.03),(y+.02,R+.03),(y+.03,R)],'BP',cok(t,.8),n,m=up)
    N=[34,12][g.L]; S=[(.3+i/N*2.5,.3+i/N*7.1) for i in range(N+1)]; K=lambda a,q:(math.cos(a)*q,math.sin(a)*q)
    for i in range(N):
        a,y=S[i]; b,y2=S[i+1]; c=(a+b)/2
        with g.at(tr(*V(K(c,6.42)[0],y,K(c,6.42)[1])),ry(-c)): g.box((0,0,0),(.8,.04,.30 if g.L==0 else .7),'PS',(.75,.72,.7))
        p,q=K(a,6.82),K(b,6.82); g.cyl((p[0],y+1,p[1]),(q[0],y2+1,q[1]),.02,n=4,k='BP',t=SAR,kap=False); g.cyl((p[0],y,p[1]),(q[0],y2,q[1]),.035,n=4,k='BP',t=CEL,kap=False); i%3==0 and g.cyl((p[0],y,p[1]),(p[0],y+1,p[1]),.018,n=4,k='BP',t=SAR,kap=False)
    m=20 if g.L==0 else 10; korku(g,[(math.cos(i/m*2*PI)*5.75,7.45,math.sin(i/m*2*PI)*5.75) for i in range(m+1)],1.0,SAR,3)
    boru(g,[(0,.75,5.9),(0,.75,7.6)],.17,KIR,n=12); [lathe(g,[(0,.17),(0,.3),(.06,.3),(.06,.17)],'BP',CEL,14,m=tr(0,.75,z)@ry(-PI/2)) for z in(6.1,6.7,7.5)]; g.cyl((0,.8,6.9),(0,1.35,6.9),.05,n=6,k='BP',t=KIR); lathe(g,[(-.015,.24),(.015,.24),(.015,.2),(-.015,.2),(-.015,.24)],'BP',KIR,14,m=tr(0,1.35,6.9)@rz(PI/2))
    with g.at(ry(.5)): g.cyl((0,.95,5.9),(0,.95,6.12),.42,n=16,k='BP',t=t); g.L==0 and [g.cyl((math.cos(i/12*2*PI)*.36,.95+math.sin(i/12*2*PI)*.36,6.12),(math.cos(i/12*2*PI)*.36,.95+math.sin(i/12*2*PI)*.36,6.15),.025,n=5,k='BP',t=CEL) for i in range(12)]
    with g.at(ry(-.1)): yazi(g,0,4.0,R+.06,3.0,.72,7,0,.5)
    return dict()
# ---- radyo ve görev merkezi: yayın binası, 34 m kafes direk, gergi halatları, çanaklar
def direk(g,x,z,H=34,w=.55):
    n=round(H/2) if g.L<2 else 1; P=[(x+w*math.cos(a),z+w*math.sin(a)) for a in(PI/2,PI/2+2*PI/3,PI/2+4*PI/3)]; R=(.72,.13,.09); B=(.95,.94,.9)
    g.box((x,.1,z),(2.2,1.0,2.2),'BT',BET)
    for i in range(n if g.L<2 else 6):
        m=n if g.L<2 else 6; y0,y1=.6+(H-.6)*i/m,.6+(H-.6)*(i+1)/m; t=R if int(y0/4.2)%2==0 else B
        for p in P: g.cyl((p[0],y0,p[1]),(p[0],y1,p[1]),.05 if g.L<2 else .09,n=5 if g.L==0 else 3,k='BP',t=t,kap=False)
        if g.L<2:
            for a,b in((0,1),(1,2),(2,0)): g.cyl((P[a][0],y0,P[a][1]),(P[b][0],y1,P[b][1]),.024,n=4 if g.L==0 else 3,k='BP',t=t,kap=False); g.L==0 and g.cyl((P[a][0],y1,P[a][1]),(P[b][0],y1,P[b][1]),.02,n=4,k='BP',t=t,kap=False)
    g.cyl((x,H,z),(x,H+3.2,z),.04,n=5,k='BP',t=BEY); g.box((x,H+3.2,z),(.22,.3,.22),'BY',(1,.12,.06),win=255); g.L<2 and [g.box((p[0],H*.52,p[1]),(.16,.2,.16),'BY',(1,.12,.06),win=255) for p in P[:2]]
    if g.L==2: return
    for a in(PI/6,PI/6+2*PI/3,PI/6+4*PI/3):
        q=(x+math.cos(a)*9.5,z+math.sin(a)*9.5); g.box((q[0],-.7,q[1]),(.7,1.9,.7),'BT',BET)
        for y in(H*.42,H*.78,H*.97): g.cyl((x+math.cos(a)*.3,y,z+math.sin(a)*.3),(q[0],.25,q[1]),.012 if g.L==0 else .016,n=3,k='BY',t=(.16,.16,.16),kap=False)
    for y,a in((14,.4),(20,2.2),(26,1.2)):   # radyolink çanakları
        with g.at(tr(x,y,z),ry(a)): g.cyl((0,0,.5),(0,0,.85),.55,n=18 if g.L==0 else 9,k='BP',t=BEY); g.box((0,0,.4),(.12,.5,.3),'BP',CEL)
    for y in(29,30.6,32.2): g.cyl((x-.9,y,z+.6),(x+.9,y,z+.6),.03,n=5,k='BP',t=GRI); [g.cyl((x+s*.9,y-.55,z+.6),(x+s*.9,y+.55,z+.6),.025,n=4,k='BP',t=GRI) for s in(-1,1)]
def radyo(g):
    W,D,H=5.2,3.2,3.5; t=(1.16,1.10,.98); g.box((0,-.7,0),(W*2+.4,1.7,D*2+.4),'BT',BET)
    for i,(a,w,l) in enumerate(((0,W*2,D),(PI/2,D*2,W),(PI,W*2,D),(-PI/2,D*2,W))):
        P={0:[(-3.2,1.85,2.6,1.5),(3.0,1.85,2.8,1.5)],1:[(0,1.85,2.8,1.5)],2:[(-3,2.2,1.4,.8),(0,2.2,1.4,.8),(3,2.2,1.4,.8)],3:[(.6,1.85,2.,1.4)]}[i]
        with g.at(ry(a),tr(0,0,l)):
            b=bosluk(P)+([(-.75,.55,.15,2.45)] if i==0 else []); g.duvar(-w/2,w/2,.15,.95,'TG',b,(1.12,1.08,1.05),z=.05); g.duvar(-w/2,w/2,.95,H,'SI',b,t); [dpen(g,*p,ren=(.16,.32,.34),pan=(3,1) if p[2]>2 else (2,1),iz=i==2) for p in P]
            g.L<2 and g.box((0,.97,.08),(w+.16,.07,.12),'SI',BGR); g.box((0,H+.18,.04),(w+.24,.5,.3),'SI',BGR)
            if i==0: dkapi(g,-.1,.15,1.3,2.3,0,(.16,.32,.34),0,True); yazi(g,0,H+.62,.12,6.2,.78,5); g.L<2 and (g.box((-.1,2.72,.7),(2.0,.1,1.5),'SI',BGR),[g.cyl((-.1+s*.85,.1,1.3),(-.1+s*.85,2.7,1.3),.045,n=7,k='BP',t=CEL) for s in(-1,1)],g.box((-.1,.0,1.0),(2.2,.3,1.6),'BT',BET),lamba(g,-1.15,2.6,0),lamba(g,1.0,2.6,0),[kir(g,(s*2.6,H+.2,-.4),(s*2.6,H+.9,.05),.06,.06,CEL,I=0) for s in(-1,1)])
            if i==1 and g.L<2: klima(g,-2.1,2.5,0); klima(g,2.2,2.5,0)
    g.quad((-W,H+.2,D),(W,H+.2,D),(W,H+.2,-D),(-W,H+.2,-D),'BT',(.62,.62,.6))
    if g.L<2:
        for x,z,r_,a in((-3.4,-.6,.95,.5),(-.6,-1.4,.7,-.4)): boru(g,[(x,H+.2,z),(x,H+1.3,z)],.06,CEL); m=tr(x,H+1.35,z)@ry(a-PI/2)@rz(-.7); lathe(g,[(0,.05),(.05,r_*.45),(.2,r_*.85),(.30,r_)],'BP',BEY,20,m=m); lathe(g,[(.28,r_),(.18,r_*.85),(.03,r_*.45),(-.02,0)],'BP',cok(BEY,.85),20,m=m); m2=m@tr(.0,0,0); 
        g.box((2.6,H+.55,-1.4),(1.5,.8,1.2),'BP',GRI); olukboru(g,W-.2,.15,H,D+.02); olukboru(g,-W+.2,.15,H,D+.02)
        # telsiz jeneratörü ve pano
        with g.at(tr(W+1.3,0,-1.4)): g.box((0,-.05,0),(1.9,.5,2.4),'BT',BET); g.box((0,.95,0),(1.3,1.5,1.9),'BP',(.30,.42,.34)); g.L==0 and [g.box((.66,.8+i*.09,.2),(.02,.05,1.0),'BY',(.04,.05,.045)) for i in range(8)]; boru(g,[(-.3,1.7,-.5),(-.3,2.3,-.5)],.06,PASK,'PS')
    direk(g,-1.5,-D-4.2); return dict(kutu=[[0,0,W+.2,D+.2],[W+1.3,-1.4,1.,1.3],[-1.5,-D-4.2,1.1,1.1]],isik=[-.1,2.6,D+.5])
# ---- terk edilmiş paslı araba: 1970'ler sedanı; çamurluk yayları, sökük kaput, kırık camlar, patlak lastikler
def hurda(g):
    t=(.52,.66,.66); r=g.r; Zc=(1.28,-1.22); R=.37; y0=.30
    st=[(2.02,.70,.70),(1.97,.765,.755),(1.80,.79,.79),(1.3,.805,.825),(.80,.81,.86),(.5,.815,.885),(0,.82,.895),(-.6,.82,.895),(-1.0,.815,.90),(-1.4,.80,.885),(-1.85,.775,.855),(-1.98,.755,.82),(-2.04,.70,.72)]
    Z=np.linspace(2.02,-2.04,[62,22,8][g.L]); f=lambda z,k:np.interp(-z,[-s[0] for s in st],[s[k] for s in st]); alt=lambda z:max([y0]+[.30+math.sqrt(max(0,R*R-(z-c)**2))*1.0 for c in Zc if abs(z-c)<R]) if g.L<2 else y0
    def kes(z): w,h=f(z,1),f(z,2); a=min(alt(z),h-.12); return [(w*.955,a),(w*.995,a+(h-a)*.35),(w,a+(h-a)*.62),(w*.975,a+(h-a)*.90),(w*.93,h)]
    for s in(1,-1):
        for z0,z1 in zip(Z,Z[1:]):
            A,B=kes(z0),kes(z1)
            for i in range(4):
                q=[(s*A[i][0],A[i][1],z0),(s*B[i][0],B[i][1],z1),(s*B[i+1][0],B[i+1][1],z1),(s*A[i+1][0],A[i+1][1],z0)]; uv=[(p[2]/2.6+.3,p[1]/2.6) for p in q]; g.quad(*(q if s>0 else q[::-1]),'BP',t,uv=uv if s>0 else uv[::-1])
            if g.L==0 and alt((z0+z1)/2)>y0+.01: q=[(s*A[0][0],A[0][1],z0),(s*.5,A[0][1],z0),(s*.5,B[0][1],z1),(s*B[0][0],B[0][1],z1)]; g.quad(*(q if s>0 else q[::-1]),'PS',(.3,.26,.24)); g.quad(*(q[::-1] if s>0 else q),'PS',(.3,.26,.24))
    ust=lambda za,zb,tt:[g.quad((-f(a,1)*.93,f(a,2),a),(f(a,1)*.93,f(a,2),a),(f(b,1)*.93,f(b,2),b),(-f(b,1)*.93,f(b,2),b),'BP',tt) for a,b in zip(np.linspace(za,zb,6 if g.L==0 else 2),np.linspace(za,zb,6 if g.L==0 else 2)[1:])]
    ust(-1.12,-2.04,t); ust(2.02,1.86,t); ust(.86,.72,t)   # bagaj, ön panel, torpido önü
    g.quad((-.70,.42,1.88),(.70,.42,1.88),(.72,.45,.84),(-.72,.45,.84),'PS',(.22,.19,.17)); [g.quad(*[(s*x,y,z) for x,y,z in(((.72,.42,1.88),(.74,.42,.84),(.74,.86,.84),(.72,.79,1.88)) if s<0 else ((.74,.42,.84),(.72,.42,1.88),(.72,.79,1.88),(.74,.86,.84)))],'PS',(.32,.28,.26)) for s in(-1,1)]
    g.quad((-.74,.42,.85),(.74,.42,.85),(.74,.88,.85),(-.74,.88,.85),'PS',(.3,.27,.25))
    if g.L<2: g.box((.0,.62,1.3),(.42,.30,.62),'PS',(.42,.38,.36)); g.cyl((0,.80,1.1),(0,.80,1.5),.10,n=8,k='PS',t=(.5,.42,.38)); g.box((.5,.6,1.05),(.2,.2,.28),'BY',(.08,.08,.08)); g.box((0,.62,1.76),(.62,.36,.06),'PS',(.4,.36,.34))
    with g.at(tr(0,.88,.84),rx(-.62),tr(0,0,.0)): g.box((0,.0,.52),(1.44,.03,1.04),'BP',t); g.L==0 and g.box((0,-.03,.52),(1.1,.04,.8),'PS',(.4,.34,.3))   # açık kaput
    g.L<2 and g.cyl((.6,.80,1.4),(.62,1.24,1.32),.012,n=4,k='PS',t=PASK)
    for z,s in((2.02,1),(-2.04,-1)):   # ön ve arka yüz
        w,h=f(z,1)*.955,f(z,2); q=[(-w,y0,z),(w,y0,z),(w*.97,h,z),(-w*.97,h,z)]; g.quad(*(q if s>0 else [q[1],q[0],q[3],q[2]]),'BP',t); kir(g,(-.84,.42,z+s*.09),(.84,.42,z+s*.09),.06,.13,(.80,.78,.76),I=0); g.L==0 and [g.box((x*.5,.42,z+s*.05),(.07,.08,.1),'PS',PASK) for x in(-1,1)]
        if g.L<2:
            if s>0: g.box((0,.60,z+.008),(1.28,.17,.02),'BY',(.04,.04,.04)); g.L==0 and [g.box((0,.54+i*.03,z+.02),(1.0,.008,.012),'BP',(.8,.78,.76)) for i in range(5)]; [(lathe(g,[(0,.095),(.03,.095),(.03,.08),(.012,0)],'BP',(.85,.83,.8),14,m=tr(x,.60,z+.01)@ry(-PI/2)),g.cyl((x,.6,z+.0),(x,.6,z+.024),.075,n=12,k='BY',t=(.62,.66,.66) if x<0 else (.03,.03,.03))) for x in(-.58,.58)]; g.box((0,.36,z+.02),(.5,.11,.02),'BP',BEY)
            else: [g.box((x,.62,z-.012),(.34,.13,.03),'BY',(.34,.04,.03)) for x in(-.55,.55)]; g.box((0,.60,z-.012),(.5,.11,.02),'BP',BEY)
    # kabin: tavan, direkler, camlar
    rw=.60; yb=.90; yt=1.385; rf,rr=.12,-.72
    P=lambda n:(np.linspace(rf,rr,n)); N=[8,4,2][g.L]; X=np.linspace(-1,1,[7,3,2][g.L]); ty=lambda x,z:yt+.03*(1-x*x)-.03*((z-(rf+rr)/2)/.42)**2*.6
    for a,b in zip(P(N),P(N)[1:]):
        for c,d in zip(X,X[1:]): q=[(c*rw,ty(c,a),a),(d*rw,ty(d,a),a),(d*rw,ty(d,b),b),(c*rw,ty(c,b),b)]; g.quad(*q,'BP',t); g.quad(*[(p[0],p[1]-.025,p[2]) for p in q][::-1],'PS',(.3,.27,.25))
    for s in(-1,1):
        A=[((s*.70,yb-.02,.76),(s*rw*.99,yt-.02,rf)),((s*.72,yb-.02,-.32),(s*rw,yt-.02,-.30)),((s*.70,yb-.02,-1.16),(s*rw*.99,yt-.02,rr))]
        for (a,b),w in zip(A,(.055,.075,.12)): kir(g,a,b,.05,w,t,I=0)
        kir(g,(s*rw,yt-.01,rf),(s*rw,yt-.01,rr),.05,.05,t,I=0); 
        if g.L==0:   # kapı aralıkları, kol, çıta
            for z in(.62,-.32,-1.02): g.quad(*[(s*.823*(1 if y<.8 else .985),y,z+e) for y,e in(((.36,.008),(.36,-.008),(.88,-.008),(.88,.008)) if s>0 else ((.36,-.008),(.36,.008),(.88,.008),(.88,-.008)))],'BY',(.03,.03,.03))
            [g.box((s*.832,.76,z),(.02,.03,.13),'BP',(.85,.83,.8)) for z in(-.14,-.88)]; g.box((s*.826,.62,-.1),(.012,.02,3.0),'BP',(.8,.78,.75))
    # ön cam çatlak, arka cam duruyor; yanlar yok
    g.quad((-.66,yb+.0,.75),(.66,yb+.0,.75),(rw*.93,yt-.03,rf+.01),(-rw*.93,yt-.03,rf+.01),'BY',(.05,.06,.06)); g.quad((.66,yb,-1.15),(-.66,yb,-1.15),(-rw*.93,yt-.03,rr),(rw*.93,yt-.03,rr),'BY',(.05,.06,.06))
    # iç: zemin, koltuklar, direksiyon
    g.quad((-.74,.40,.82),(.74,.40,.82),(.74,.40,-1.1),(-.74,.40,-1.1),'PS',(.25,.21,.19)); 
    if g.L<2:
        for x in(-.36,.36): g.box((x,.56,.05),(.5,.2,.5),'BR',(.36,.24,.16)); 
        for x in(-.36,.36):
            with g.at(tr(x,.86,-.22),rx(-.2)): g.box((0,0,0),(.5,.55,.13),'BR',(.36,.24,.16))
        g.box((0,.6,-.78),(1.3,.26,.5),'BR',(.34,.23,.15)); g.box((0,.9,-1.0),(1.3,.4,.12),'BR',(.34,.23,.15)); g.box((0,.84,.66),(1.36,.18,.2),'BY',(.05,.05,.05)); 
        with g.at(tr(-.36,.90,.42),rx(-1.1)): g.cyl((0,-.012,0),(0,.012,0),.19,n=14,k='BY',t=(.05,.05,.05),kap=False)
    for i,c in enumerate(Zc):
        for s in(-1,1):
            if i==1 and s>0: g.L<2 and g.cyl((.5,.24,c),(.68,.24,c),.11,n=9,k='PS',t=PASK); continue   # tekeri sökülmüş
            m=tr(s*.70,.24,c)@rz(.05*s)@(np.diag([1,.94,1,1])); lastik(g,0,0,0,.29,.17,m)
            q=1 if s>0 else -1; lathe(g,[(q*.075,.17),(q*.05,.15),(q*.055,.05),(q*.08,.045),(q*.08,0)][::1 if s>0 else -1] if 1 else 0,'PS',(.75,.70,.66),14,m=m)
    if g.L==0: g.box((1.2,.06,-1.1),(.5,.13,.34),'BT',(.8,.78,.74)); lastik(g,1.25,.1,-1.6,.29,.17); g.box((.72,.14,-1.22),(.28,.28,.34),'BT',(.8,.78,.74))
    return dict(kutu=[[0,0,.85,2.1]])
EVLER=dict(ambar=ambar,atolye=atolye,ofis=ofis,hangar=hangar,silo=silo,bant=bant,kirici=kirici,kuyu=kuyu,sukule=sukule,hizar=hizar,tank=tank,radyo=radyo)
KUCUK=dict(kulube=kulube,konteyner=konteyner,kont1=kont1,kont2=kont2,kont3=kont3,vagon=mvagon,komur=komur)
EVLER={'s_'+k:v for k,v in {**EVLER,**KUCUK,'hurda':hurda}.items()}; ESYA={}
if __name__=='koy_sanayi':
    from koy_sehir import SEHIR; EVLER.update({'s_'+k:v for k,v in SEHIR.items()})
