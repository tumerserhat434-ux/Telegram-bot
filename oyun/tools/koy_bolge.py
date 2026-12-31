# Dış bölgelerin yapıları (koy_kit ile): yıkık köy evleri, eski gar, vagonlar, lokomotif, gözetleme kulesi, çadır, iskele evi, tünel ağzı, baraj binası...
# Her fonksiyon: f(g) -> bilgi sözlüğü (kutu çarpışmaları). Biçimler tools/foto/ içindeki örnek görsellere bakılarak kuruldu.
from koy_kit import *
from koy_esya import lathe
from koy_evler import A1,A2,A3,bosluk
from koy_sanayi import kir,boru,korku,dikmer,basamak,yazi,dpen,dkapi,kepenk,olukboru,lamba,varil,CEL,KOY,SAR,BEY,GRI,YES,KIR,BET as BE
PAS=(.95,.90,.86); BET=(1,1,1)
def cok(t,k): return tuple(v*k for v in t)
# yıkık duvar: üst kenarı kırık taş duvar, iki yüzlü; yuk(x) -> yükseklik
def kirik(g,w,yuk,k,bos=(),kal=.5,t=(1,1,1)):
    n=max(2,int(w/[.30,.9,2.2][g.L])); X=sorted({*np.linspace(-w/2,w/2,n+1),*[v for w_ in bos for v in w_[:2] if -w/2<v<w/2]}); h=[max(.12,yuk(x)+(g.u(-.13,.13) if 0<i<len(X)-1 else 0)) for i,x in enumerate(X)]; T=K[k][1]; o=(g.r.random(),g.r.random()); r=g.r; z=kal/2
    def yuz(a,b,y0,ya,yb,q,son):   # iki yüz, üst ve gerekirse yanlar
        for s in(1,-1):
            p=[(a,y0,s*z),(b,y0,s*z),(b,yb,s*z),(a,ya,s*z)]; uv=[(v[0]/T+o[0],v[1]/T+o[1]) for v in p]; g.quad(*(p if s>0 else p[::-1]),k,t,uv=uv if s>0 else uv[::-1])
        g.quad((a,ya,z),(b,yb,z),(b,yb,-z),(a,ya,-z),k,cok(t,.95))
        if q: g.quad((b,y0,-z),(a,y0,-z),(a,y0,z),(b,y0,z),k,cok(t,.8))
        for x,y,s in((a,ya,-1),(b,yb,1)):
            if son[0 if s<0 else 1]: p=[(x,y0,s*-z),(x,y0,s*z),(x,y,s*z),(x,y,s*-z)]; g.quad(*(p[::-1] if s>0 else p[::-1]),k,cok(t,.95)); g.quad(*p,k,cok(t,.95))
    for i in range(len(X)-1):
        a,b=X[i],X[i+1]; m=(a+b)/2; q=[w_ for w_ in bos if w_[0]<m<w_[1]]; ic=lambda j:0<=j<len(X)-1 and any(w_[0]<(X[j]+X[j+1])/2<w_[1] for w_ in bos); uc=(i==0 or ic(i-1)!=bool(q),i==len(X)-2 or ic(i+1)!=bool(q))
        if not q: yuz(a,b,-1.2,h[i],h[i+1],0,uc)
        else:
            yuz(a,b,-1.2,min(h[i],q[0][2]),min(h[i+1],q[0][2]),0,(0,0))
            if min(h[i],h[i+1])>q[0][3]+.2: yuz(a,b,q[0][3],h[i],h[i+1],1,(0,0))
        if g.L==0 and (not q or h[i]>q[0][3]+.2):
            for _ in range(2):
                f=r.random(); s_=r.uniform(.16,.34)
                with g.at(tr(a+(b-a)*f,h[i]+(h[i+1]-h[i])*f+s_*.16,r.uniform(-.5,.5)*(kal-s_)),ry(r.uniform(-.5,.5)),rz(math.atan2(h[i+1]-h[i],b-a)*.6+r.uniform(-.15,.15))): g.box((0,0,0),(s_*1.35,s_*.62,s_),k,cok(t,r.uniform(.86,1.12)))
    if g.L==0:
        for w_ in bos:
            if w_[3]<yuk((w_[0]+w_[1])/2): g.box(((w_[0]+w_[1])/2,w_[3]+.02,0),(w_[1]-w_[0]+.5,.17,kal*1.06),'RW',(.6,.56,.52))
def moloz(g,x,z,R,n,k='TS',ah=6):
    r=g.r
    if g.L==2: g.box((x,.12,z),(R*1.2,.3,R*1.1),k); return
    for i in range(n if g.L==0 else n//4):
        a=r.uniform(0,2*PI); d=R*math.sqrt(r.random()); s=r.uniform(.16,.44)*(1 if g.L==0 else 1.7)
        with g.at(tr(x+d*math.cos(a),(1-d/R)*R*.22+s*.12,z+d*math.sin(a)),ry(r.uniform(0,PI)),rz(r.uniform(-.5,.5)),rx(r.uniform(-.4,.4))): g.box((0,0,0),(s*1.3,s*.7,s),k,cok((1,1,1),r.uniform(.8,1.1)))
    for i in range(ah if g.L==0 else ah//3):
        with g.at(tr(x+r.uniform(-R,R)*.7,.3+r.random()*R*.25,z+r.uniform(-R,R)*.7),ry(r.uniform(0,PI)),rz(r.uniform(-.45,.45))): g.box((0,0,0),(r.uniform(1.4,3.2),.14,.13),'RW',cok((.55,.5,.46),r.uniform(.7,1.1)))
# 1: iki katlı yıkık köy evi: altta taş, üstte kararmış ahşap; çatının yarısı çökmüş, mertekler açıkta
def yikik1(g):
    W,D,Y,H=4.7,3.6,.35,5.1; h1=2.55; g.temel(-W,W,-D,D,Y,'TE'); gr=(.62,.56,.50); r=g.r
    P={0:[(-3.2,1.3),(3.2,1.3),(-3.2,3.9),(-1.5,3.9),(1.5,3.9),(3.2,3.9)],1:[(-1.8,1.3),(1.8,3.9),(-1.8,3.9)],2:[(-3,3.9),(0,3.9),(3,3.9)],3:[(1.6,1.3),(-1.8,3.9),(1.8,3.9)]}
    def f(i,w):
        b=bosluk([(x,Y+y,.9,1.2) for x,y in P[i]])+([(-.6,.6,Y,Y+2.1)] if i==0 else [])
        g.duvar(-w/2,w/2,Y,Y+h1,'TE',b,(.96,.92,.86)); g.duvar(-w/2,w/2,Y+h1,Y+H,'BY',b,(.05,.045,.04),z=-.07)
        if g.L==2: g.duvar(-w/2,w/2,Y+h1,Y+H,'YT',(),gr)
        else:   # sıva yer yer dökülmüş; dikme ve payandalar görünür
            g.duvar(-w/2,w/2,Y+h1,Y+H,'YT' if i!=2 else 'DT',b,gr)
            for q in range(3 if g.L==0 else 1): x=r.uniform(-w/2+.8,w/2-.8); s=r.uniform(.7,1.3); any(a-s/2<x<e+s/2 for a,e,c,d in b if c>Y+h1) or g.quad((x-s/2,Y+h1+.2,.012),(x+s/2,Y+h1+.3,.012),(x+s*.4,Y+H-.25,.012),(x-s*.45,Y+H-.4,.012),'SV',(.92,.88,.80))
            for x in np.linspace(-w/2+.08,w/2-.08,6 if w>8 else 5): g.box((x,Y+(h1+H)/2,.03),(.15,H-h1,.09),'RW',cok(gr,.7))
            g.box((0,Y+h1+1.3,.028),(w,.12,.07),'RW',cok(gr,.7))
            if g.L==0:
                for sx in(-1,1):
                    with g.at(tr(sx*(w/2-.75),Y+h1+.65,.028),rz(sx*.8)): g.box((0,0,0),(.12,1.7,.06),'RW',cok(gr,.72))
        g.box((0,Y+h1,.05),(w+.16,.24,.2),'RW',cok(gr,.65))
        for x,y in P[i]:
            if g.L==0:
                for sx in(-1,1): g.box((x+sx*.48,Y+y,0),(.09,1.3,.12),'RW',gr)
                g.box((x,Y+y+.63,0),(1.05,.09,.12),'RW',gr); g.box((x,Y+y-.63,.02),(1.2,.07,.18),'RW',gr)
                if r.random()<.6: g.box((x,Y+y,-.03),(.04,1.2,.04),'RW',gr)
                if r.random()<.5: g.box((x,Y+y+r.uniform(-.2,.3),-.03),(.9,.035,.04),'RW',gr)
                if r.random()<.35:
                    with g.at(tr(x-.5,Y+y-.05,.05),ry(-r.uniform(.5,1.9)),rz(r.uniform(-.1,.1))): g.tahta((.22,0,0),(.42,1.2,.03),gr,'DT')
        if i==0: g.kapi(0,Y,1.2,2.1,z=.02,ren=(.5,.46,.42),ces=gr,acik=1.1)
    g.yuzler(-W,W,-D,D,f); g.quad((-W,Y+H-.1,D),(W,Y+H-.1,D),(W,Y+H-.1,-D),(-W,Y+H-.1,-D),'KT',(.25,.22,.2))
    dl={(1,i,j) for i in range(6,11) for j in range(0,5)}-{(1,6,4),(1,10,4),(1,10,3)}|{(-1,8,0),(-1,9,0),(-1,9,1),(1,3,2),(1,2,3)} if g.L==0 else {(1,2,0),(1,3,0),(1,2,1),(1,3,1)} if g.L==1 else ()
    g.cati(-W,W,D,1.9,Y+H,'KR',(.92,.84,.78),sacak=.75,yan=.7,cok=.24,delik=dl,ah=(.5,.44,.39))
    if g.L==0:
        for i in range(8):
            with g.at(tr(r.uniform(-1,3.4),Y+H+.15+r.random()*.5,r.uniform(.4,D-.4)),ry(r.uniform(0,PI)),rz(r.uniform(-.4,.4))): g.box((0,0,0),(r.uniform(.8,2.2),.09,.1),'RW',cok(gr,.8))
    moloz(g,W+.6,1.0,1.5,26,'TE',5); moloz(g,1.6,D+1.0,1.1,16,'KR',3)
    return dict(kutu=[[0,0,W+.2,D+.2]],baca=[],on=D+1.6,terk=1)
# 2: çatısı çökmüş taş ev: bir alın duvarı ve bacası ayakta
def yikik2(g):
    W,D=4.1,3.3; k='TS'; tp=lambda x:3.4+1.5*max(0,1-abs(x)/D)
    with g.at(tr(-W,0,0),ry(-PI/2)): kirik(g,D*2,tp,k,[(-1.6,-.7,1.1,2.2),(.7,1.6,1.1,2.2),(-.4,.4,3.3,4.0)])
    with g.at(tr(W,0,0),ry(PI/2)): kirik(g,D*2,lambda x:1.1+.9*math.sin(x*1.1+1)+max(0,-x)*.45,k)
    with g.at(tr(0,0,D)): kirik(g,W*2,lambda x:3.1-.16*(x+W)-1.3*(x>1.2)*(x-1.2)*.55,k,[(-2.9,-2.0,1.0,2.2),(-.6,.55,-.2,2.1),(1.9,2.8,1.0,2.2)])
    with g.at(tr(0,0,-D)): kirik(g,W*2,lambda x:3.0-.30*abs(x-1)*(1+.2*math.sin(x*3)),k,[(-1.6,-.8,1.1,2.1)])
    g.box((-W+.55,2.6,-1.0),(.95,7.6,1.15),k); g.box((-W+.55,6.45,-1.0),(1.12,.14,1.32),k,(.9,.9,.9))
    g.quad((-W,.1,D),(W,.1,D),(W,.1,-D),(-W,.1,-D),'TY',(.45,.42,.38)); moloz(g,1.4,-.4,2.4,60,k,16); moloz(g,W+.7,-.8,1.3,22,k,3); moloz(g,-1.6,D+1.0,1.0,12,'KR',2)
    if g.L<2:   # hâlâ duran iki makas
        for x in(-W+1.3,-W+2.9):
            for s in(1,-1): g.cyl((x,4.75-.3*(x>-2),0),(x,3.2-.2*(x>-2),s*(D+.2)),.09,n=6,t=(.5,.45,.4))
            g.cyl((x,3.3,-D),(x,3.3,D),.09,n=6,t=(.5,.45,.4))
    return dict(kutu=[[-W,0,.35,D+.2],[W,0,.35,D+.2],[-2.4,D,1.9,.35],[2.4,D,1.9,.35],[0,-D,W,.35]],baca=[],on=D+1.2,terk=1)
# 3: köşesi ayakta kalmış harabe
def yikik3(g):
    W,D=3.4,2.9; k='TY'
    with g.at(tr(-W,0,0),ry(-PI/2)): kirik(g,D*2,lambda x:2.9-.35*(x+D),k,[(-.5,.4,1.0,2.0)])
    with g.at(tr(0,0,-D)): kirik(g,W*2,lambda x:.7+.38*max(0,x*-1+W)*.95,k,[(-1.9,-1.0,1.0,2.0)])
    with g.at(tr(W,0,0),ry(PI/2)): kirik(g,D*2,lambda x:.55+.35*math.sin(x*2),k)
    with g.at(tr(0,0,D)): kirik(g,W*2,lambda x:.8+.5*math.sin(x*1.3+2),k,[(-.6,.6,-.2,2.4)])
    moloz(g,.6,.2,2.3,46,k,10); moloz(g,-W-.6,1.4,1.0,14,k,1)
    return dict(kutu=[[-W,0,.35,D+.2],[0,-D,W,.35],[W,0,.35,D],[-2,D,1.4,.35],[2,D,1.4,.35]],baca=[],on=D+1,terk=1)
# 4: eski gar binası: sıvası dökülen iki katlı taş yapı, yanında ahşap peron sundurması, saat
def gar(g):
    W,D,Y,H=6.2,4.0,.55,6.4; h1=3.4; g.temel(-W,W,-D,D,Y,'TS'); sr=(1.12,.94,.62); r=g.r
    P={0:[(-4.6,1.75,1.1,2.0),(-2.4,1.75,1.1,2.0),(2.4,1.75,1.1,2.0),(4.6,1.75,1.1,2.0)]+[(x,4.9,1.0,1.5) for x in(-4.6,-2.4,0,2.4,4.6)],1:[(-2,1.75,1.1,2.0),(2,1.75,1.1,2.0),(-2,4.9,1.0,1.5),(2,4.9,1.0,1.5)],3:[(-2,1.75,1.1,2.0),(2,4.9,1.0,1.5),(-2,4.9,1.0,1.5)]}; P[2]=P[0]
    def f(i,w):
        kp=i in(0,2); b=bosluk([(x,Y+y,a,h) for x,y,a,h in P[i]])+([(-.75,.75,Y,Y+2.5)] if kp else [])
        g.duvar(-w/2,w/2,Y,Y+H,'SV',b,sr,ust=(1.9,D) if i in(1,3) else None); g.box((0,Y+.35,.03),(w+.12,.75,.12),'TS'); g.box((0,Y+h1+.1,.05),(w+.18,.2,.16),'TS',(1.1,1.08,1.04)); g.box((0,Y+H-.05,.06),(w+.2,.2,.2),'TS',(1.1,1.08,1.04))
        if g.L==0:
            for x in(-w/2,w/2):
                for q in range(16): g.box((x+(-.14 if x>0 else .14)*(1+q%2*.5),Y+.9+q*.36,.0),(.34+q%2*.2,.32,.1),'TS',(1.08,1.05,1),yuz='xXyYZ')
            for q in range(4): x=r.uniform(-w/2+1,w/2-1); y=Y+r.choice([.95,3.65]); s=r.uniform(.5,.9); any(a-s/2<x<e+s/2 for a,e,c,d in b) or g.quad((x-s/2,y,.012),(x+s*.6,y+.05,.012),(x+s*.3,y+r.uniform(.5,1.4),.012),(x-s*.4,y+r.uniform(.4,1.2),.012),'TS',(.95,.92,.88))
        for q,(x,y,a,h) in enumerate(P[i]):
            g.pencere(x,Y+y,a,h,z=.03,ren=(.55,.50,.42),pan=(2,4),kapali=(q*3+i)%5==1)
            if g.L<2: g.box((x,Y+y+h/2+.17,.04),(a+.4,.22,.14),'TS',(1.12,1.08,1.0)); g.L==0 and g.box((x,Y+y+h/2+.2,.07),(.26,.3,.16),'TS',(1.12,1.08,1.0))
        if kp: g.kapi(0,Y,1.5,2.5,z=.03,ren=(.36,.42,.34),ces=(.55,.5,.42),cam=True,acik=.5 if i==0 else 0)
    g.yuzler(-W,W,-D,D,f); g.cati(-W,W,D,1.9,Y+H,'KR',(.98,.90,.84),sacak=.8,yan=.6,cok=.09,delik={(1,3,2),(1,12,3)} if g.L==0 else ()); g.baca(-3.4,-1.2,.75,.75,Y+H+.6,Y+H+2.9,'TS'); g.baca(3.6,.8,.7,.7,Y+H+.6,Y+H+2.7,'TS')
    # peron ve sundurma
    g.box((0,Y-.6,D+2.3),(W*2+6,1.2,4.6),'BT'); g.box((0,Y+.02,D+4.5),(W*2+6,.1,.35),'TS',(1.1,1.1,1.05))
    for x in np.linspace(-W-1.6,W+1.6,6):
        g.cyl((x,Y,D+3.3),(x,Y+3.1,D+3.3),.09,n=8,k='BY',t=(.24,.33,.27)); 
        if g.L<2:
            for s in(-1,1): g.cyl((x,Y+2.4,D+3.3),(x+s*.75,Y+3.05,D+3.3),.045,n=5,k='BY',t=(.24,.33,.27))
            g.cyl((x,Y+2.6,D+3.3),(x,Y+3.45,D+1.4),.045,n=5,k='BY',t=(.24,.33,.27)); g.box((x,Y+3.4,D+2),(.12,.16,4.0),'RW',A2)
    g.box((0,Y+3.1,D+3.3),(W*2+3.4,.2,.14),'RW',A2)
    with g.at(tr(0,Y+3.75,D-.05),rx(.10)): g.box((0,0,2.1),(W*2+4.0,.05,4.3),'SC',(.95,.9,.86)); g.box((0,-.06,2.1),(W*2+3.8,.03,4.2),'KT',A2); g.box((0,-.06,4.24),(W*2+4.0,.26,.05),'RW',(.55,.5,.42))
    if g.L<2:   # saat ve banklar
        g.cyl((2.0,Y+2.9,D+.05),(2.0,Y+2.9,D+.35),.42,n=18 if g.L==0 else 8,k='BY',t=(.12,.13,.12)); g.cyl((2.0,Y+2.9,D+.35),(2.0,Y+2.9,D+.37),.36,n=18 if g.L==0 else 8,k='BY',t=(.86,.84,.76)); g.box((2.0,Y+3.0,D+.385),(.03,.24,.01),'BY',(.03,.03,.03)); g.box((2.07,Y+2.87,D+.385),(.16,.03,.01),'BY',(.03,.03,.03))
        for x in(-4.2,4.6): g.box((x,Y+.45,D+.7),(1.9,.07,.42),'RW',A1); g.box((x,Y+.78,D+.5),(1.9,.32,.05),'RW',A1); [g.box((x+q*.75,Y+.22,D+.7),(.08,.45,.4),'BY',(.15,.16,.15)) for q in(-1,1)]
    return dict(kutu=[[0,0,W+.2,D+.2],[0,D+2.3,W+3,2.3]],baca=[],on=D+5,terk=1)
def tekerray(g,z,r=.46,ax=.75):   # dingil: iki flanşlı teker + aks (ray açıklığı 1.5 m)
    n=18 if g.L==0 else 9
    for s in(-1,1): lathe(g,[(0,0.),(0,r*.35),(.02,r*.4),(.02,r*.82),(-.03,r*.86),(-.03,r),(.09,r*.985),(.09,r*1.09),(.12,r*1.08),(.12,r*.5),(.12,0.)] if s<0 else [(0,0.),(0,r*.5),(0,r*1.08),(.03,r*1.09),(.03,r*.985),(.15,r),(.15,r*.86),(.10,r*.82),(.10,r*.4),(.12,r*.35),(.12,0.)],'PS',(.62,.58,.56),n,m=tr(s*ax-(.12 if s<0 else .0),r,z))
    g.cyl((-ax,r,z),(ax,r,z),.075,n=8,k='PS',t=(.5,.46,.44))
def sasi(g,L,Y=1.0,t=(.42,.38,.36),Z=None,W=1.3):   # vagon alt çerçevesi: kirişler, tamponlar, kanca, yaprak yaylar
    for s in(-1,1): g.box((s*W*.82,Y,0),(.1,.24,L),'PS',t); 
    for z in(-1,1): 
        g.box((0,Y,z*(L/2-.06)),(W*2,.3,.14),'PS',t)
        for s in(-1,1): g.cyl((s*.88,Y,z*L/2),(s*.88,Y,z*(L/2+.42)),.085,n=8,k='PS',t=t); g.cyl((s*.88,Y,z*(L/2+.42)),(s*.88,Y,z*(L/2+.48)),.22,n=14 if g.L==0 else 7,k='PS',t=cok(t,1.2))
        g.L==0 and g.box((0,Y-.05,z*(L/2+.16)),(.09,.13,.34),'PS',t)
    if g.L==2: return
    for i in range(5): g.box((0,Y-.02,-L/2+L*(i+.5)/5),(W*1.7,.16,.1),'PS',t)
    for z in Z:
        for s in(-1,1):
            if g.L==0:
                for q in range(4): g.box((s*1.02,.80-q*.035,z),(.09,.03,1.5-q*.3),'PS',cok(t,.8))
            g.box((s*1.0,.55,z),(.16,.32,.3),'PS',t); [g.box((s*1.02,.72,z+q*.32),(.05,.5,.06),'PS',t) for q in(-1,1)]
def vagon(g):   # kapalı yük vagonu
    L=8.6; Y=1.2; H=2.45; W=1.42; r=g.r; b=(1.12,.44,.33); Z=(-2.5,2.5); dk=(.56,.22,.16)
    sasi(g,L,1.05,Z=Z); [tekerray(g,z) for z in Z]; g.box((0,Y+.0,0),(W*2,.09,L),'DT',(.5,.45,.4))
    for s in(-1,1):
        with g.at(ry(s*PI/2),tr(0,0,W)):
            if g.L==0:
                for i in range(13):
                    y=Y+.05+H*(i+.5)/13
                    for a,e in((-L/2,-1.05),(1.05,L/2)): 
                        if r.random()>.03: q=r.random(); g.tahta(((a+e)/2,y,0),(e-a,H/13-.012,.04),b if q<.62 else (.98,.60,.48) if q<.8 else (1.05,1.0,.92),'RW',e=.18)
            g.duvar(-L/2,L/2,Y,Y+H,'DT',(),cok(b,.8 if g.L==0 else 1.0),z=-.02)
            for x in np.linspace(-L/2+.05,L/2-.05,9): abs(x)<1 or g.box((x,Y+H/2,.05),(.09,H,.07),'BP',dk)
            if g.L<2:
                for sx in(-1,1): 
                    for a in(1.75,3.2):
                        with g.at(tr(sx*(a+.05),Y+H*.5,.045),rz(sx*.62*(1 if a<2 else -1))): g.box((0,0,0),(.07,H*1.1,.04),'BP',dk)
            g.box((.25,Y+H/2,.09),(2.2,H-.08,.06),'DT',cok(b,1.12)); [g.box((.25+q,Y+H/2,.13),(.08,H-.1,.04),'BP',dk) for q in(-1.02,0,1.02)]; [g.box((.25,Y+q,.13),(2.1,.08,.04),'BP',dk) for q in(.35,H-.35)]
            g.box((.6,Y+H+.02,.10),(4.6,.07,.09),'PS',(.5,.34,.3)); g.box((.6,Y-.05,.10),(4.6,.06,.09),'PS',(.5,.34,.3)); g.L==0 and g.box((-.7,Y+H*.48,.18),(.06,.36,.05),'PS',(.4,.36,.34))
            if g.L==0: g.box((-3.1,Y+H-.42,.05),(.75,.42,.04),'BP',(.92,.90,.84)); g.box((3.4,Y+H-.42,.05),(.75,.42,.04),'BP',(.92,.90,.84))
    for z in(-1,1):
        with g.at(ry(0 if z>0 else PI),tr(0,0,L/2)):
            g.duvar(-W,W,Y,Y+H,'DT',(),b); [g.box((x,Y+H/2,.03),(.1,H+.2,.07),'BP',dk) for x in(-W+.05,-.5,.5,W-.05)]; 
            if g.L==0: [g.box((W-.25,Y+.3+i*.36,.12),(.36,.03,.03),'PS',(.5,.44,.4)) for i in range(7)]
    N=[10,6,3][g.L]
    for i in range(N):   # kavisli sac çatı
        a0,a1=PI*(.18+.64*i/N),PI*(.18+.64*(i+1)/N); R=(W+.12)/math.cos(PI*.18); yb=Y+H-R*math.sin(PI*.18)*.62+.02; p=lambda a:(R*math.cos(a),yb+R*math.sin(a)*.62); A,B=p(a0),p(a1); g.quad((A[0],A[1],L/2+.1),(A[0],A[1],-L/2-.1),(B[0],B[1],-L/2-.1),(B[0],B[1],L/2+.1),'BP',(.62,.62,.60))
        for z in(-1,1): q=[(A[0],A[1],z*(L/2+.02)),(B[0],B[1],z*(L/2+.02)),(B[0],Y+H-.02,z*(L/2+.02)),(A[0],Y+H-.02,z*(L/2+.02))]; g.quad(*(q if z<0 else q[::-1]),'DT',b)
    if g.L==0: [g.box((0,Y+H+.42,z),(W*1.5,.05,.07),'PS',(.5,.44,.4)) for z in np.linspace(-L/2,L/2,7)]
    return dict(kutu=[[0,0,W+.1,L/2+.4]])
def vagon2(g):   # açık yük vagonu, içinde kömür kalıntısı
    L=8.0; Y=1.2; H=1.35; W=1.42; b=(.36,.34,.32); Z=(-2.3,2.3); sasi(g,L,1.05,Z=Z); [tekerray(g,z) for z in Z]; g.box((0,Y,0),(W*2,.09,L),'GT',(.4,.36,.32))
    for a,w,l in((PI/2,L,W),(-PI/2,L,W),(0,W*2,L/2),(PI,W*2,L/2)):
        with g.at(ry(a),tr(0,0,l)):
            g.duvar(-w/2,w/2,Y,Y+H,'BP',(),(.34,.44,.52)); g.quad((w/2,Y,-.05),(-w/2,Y,-.05),(-w/2,Y+H,-.05),(w/2,Y+H,-.05),'PS',(.5,.44,.42)); g.box((0,Y+H,-.01),(w+.06,.1,.13),'BP',(.28,.37,.44))
            for x in np.linspace(-w/2+.06,w/2-.06,8 if w>4 else 4): g.box((x,Y+H/2,.04),(.09,H,.08),'BP',(.28,.37,.44))
    moloz(g,0,0,1.0,0); r=g.r
    for i in range([50,14,0][g.L]):
        with g.at(tr(r.uniform(-1.2,1.2),Y+.12+r.random()*.22,r.uniform(-3.6,2)),ry(r.random()*3),rz(r.random())): s=r.uniform(.2,.42); g.box((0,0,0),(s,s*.7,s*.9),'BT',(.10,.10,.105))
    return dict(kutu=[[0,0,W+.1,L/2+.4]])
def loko(g):   # terk edilmiş manevra lokomotifi: uzun kaporta, arkada kabin, üç dingil, yan biyel
    L=9.0; W=1.42; Y=1.25; ye=(.30,.44,.34); sa=(.95,.70,.16); kz=(.62,.17,.12); r=g.r; Z=(-2.4,-.4,1.6); [tekerray(g,z,.56) for z in Z]
    for s in(-1,1):
        g.box((s*1.10,.90,-.4),(.07,.50,6.6),'BP',(.34,.34,.34))
        if g.L<2:
            g.box((s*1.27,.50,-.4),(.05,.10,4.15),'PS',(.75,.70,.66)); [g.cyl((s*1.05,.50,z),(s*1.31,.50,z),.09,n=9,k='PS',t=(.7,.65,.6)) for z in Z]
            for z in Z: g.box((s*1.18,.58,z),(.12,.34,.36),'PS',(.55,.5,.47)); g.L==0 and [g.box((s*1.17,.98-q*.035,z),(.08,.03,1.25-q*.22),'PS',(.5,.46,.44)) for q in range(5)]
            for z in(-3.3,.6): g.box((s*1.16,.98,z),(.24,.36,.42),'BP',ye); g.L==0 and boru(g,[(s*1.16,.8,z),(s*1.0,.45,z+.12),(s*.86,.2,z+.22)],.018,(.5,.48,.46),'PS')
    g.box((0,Y,0),(W*2.05,.22,L),'PS',(.66,.58,.54)); g.box((0,Y-.17,0),(W*1.9,.14,L-.3),'BP',(.34,.34,.34))
    for z in(-1,1):
        g.box((0,Y-.22,z*(L/2)),(W*2.05,.66,.12),'BP',kz)
        for s in(-1,1):
            lathe(g,[(0,.15),(.06,.15),(.07,.11),(.30,.10),(.31,.07),(.44,.07),(.45,.24),(.49,.255),(.51,.24),(.53,0)],'PS',(.55,.5,.47),16 if g.L==0 else 8,m=tr(s*.88,Y-.17,z*L/2)@ry(-z*PI/2))
            if g.L<2: boru(g,[(s*1.36,Y+.1,z*(L/2-.05)),(s*1.36,Y+1.12,z*(L/2-.05)),(s*.62,Y+1.12,z*(L/2-.05)),(s*.62,Y+.1,z*(L/2-.05))],.02,sa); [g.box((s*1.28,Y-.42-q*.30,z*(L/2-.45)),(.30,.035,.46),'PS',(.7,.66,.63)) for q in range(3)]; [g.box((s*1.42,Y-.60,z*(L/2-.45)+q*.23),(.03,.85,.05),'BP',(.34,.34,.34)) for q in(-1,1)]
        g.L==0 and (g.box((0,Y-.2,z*(L/2+.14)),(.10,.12,.26),'PS',(.5,.45,.42)),boru(g,[(.32,Y-.2,z*(L/2+.05)),(.32,Y-.5,z*(L/2+.16)),(.24,Y-.72,z*(L/2+.12))],.025,(.08,.08,.08),'BY'))
    # kaporta: yuvarlatılmış omuzlar
    z0,z1=-L/2+.55,1.5; w=.98; h=1.66; y=Y+.11; m=[7,3,1][g.L]; R=.34; pr=[(w,0),(w,h-R)]+[(w-R+R*math.cos(a),h-R+R*math.sin(a)) for a in np.linspace(0,PI/2,m+2)[1:]]; pr=pr+[(-a,b) for a,b in pr[::-1]]; nz=[8,3,1][g.L]; tp=(.52,.50,.46)
    for (a,b),(c,d) in zip(pr,pr[1:]):
        for i in range(nz):
            q0,q1=z0+(z1-z0)*i/nz,z0+(z1-z0)*(i+1)/nz; g.quad((a,y+b,q1),(a,y+b,q0),(c,y+d,q0),(c,y+d,q1),'BP',tp if b>h-.05 and d>h-.05 else ye) if a>=c else 0
    g.put([(a,y+b,z0) for a,b in pr],[(0,0,-1)]*len(pr),[(a/2.6,b/2.6) for a,b in pr],'BP',[[0,i+1,i] if 1 else 0 for i in range(1,len(pr)-1)][::1],sa); g.put([(a,y+b,z0+.004) for a,b in pr],[(0,0,-1)]*len(pr),[(a/2.6,b/2.6) for a,b in pr],'BP',[[0,i,i+1] for i in range(1,len(pr)-1)],sa)
    if g.L<2:
        g.box((0,y+.74,z0-.03),(1.36,1.06,.05),'BY',(.035,.035,.035)); [g.box((0,y+.26+i*.082,z0-.07),(1.32,.028,.05),'BP',sa) for i in range(13 if g.L==0 else 5)]; [g.box((x,y+.74,z0-.07),(.06,1.12,.07),'BP',cok(sa,.8)) for x in(-.70,0,.70)]   # radyatör ızgarası
        for s in(-1,1): lathe(g,[(0,.15),(.12,.15),(.13,.125),(.05,.11),(.03,0)],'BP',(.4,.4,.4),16,m=tr(s*.70,y+h*.90,z0-.02)@ry(PI/2)); g.cyl((s*.70,y+h*.90,z0-.02),(s*.70,y+h*.90,z0-.08),.115,n=12,k='BY',t=(.72,.76,.74) if s>0 else (.04,.04,.04))
        for s in(-1,1):
            for i in range(6):
                zz=z0+.46+i*.86; g.box((s*(w+.010),y+.70,zz),(.024,1.12,.80),'BP',cok(ye,r.uniform(.94,1.12)))
                if g.L==0:
                    [g.box((s*(w+.024),y+.30+q*.075,zz),(.022,.03,.60),'BP',cok(ye,.55)) for q in range(6 if i%2 else 3)]; g.box((s*(w+.034),y+.98,zz+.30),(.035,.13,.028),'PS',(.55,.5,.46)); [g.cyl((s*(w+.02),y+e,zz-.40),(s*(w+.02),y+e+.10,zz-.40),.017,n=5,k='BP',t=cok(ye,.7)) for e in(.25,1.0)]
            boru(g,[(s*(w+.07),y+h-.16,z0+.25),(s*(w+.07),y+h-.16,z1-.05)],.02,sa); g.L==0 and [g.cyl((s*(w-.01),y+h-.16,zz),(s*(w+.07),y+h-.16,zz),.014,n=4,k='BP',t=sa) for zz in np.linspace(z0+.3,z1-.1,5)]
            g.box((s*1.20,y+.30,-1.7),(.40,.60,1.9),'BP',cok(ye,.9)); g.L==0 and [g.box((s*1.405,y+.30,-2.35+q*.65),(.02,.46,.56),'BP',ye) for q in range(3)]
        g.cyl((0,y+h-.02,-2.0),(0,y+h+.40,-2.0),.15,.13,n=12,k='PS',t=(.42,.38,.36)); g.box((0,y+h+.04,-.3),(.72,.11,1.5),'BP',tp); g.L==0 and [g.box((0,y+h+.10,-.9+i*.24),(.6,.03,.05),'BY',(.05,.05,.05)) for i in range(6)]; g.box((0,y+h+.05,.95),(.5,.12,.5),'BP',tp); g.L==0 and [g.cyl((x,y+h+.18,.95),(x,y+h+.18,1.35),.045,.07,8,k='BP',t=sa) for x in(-.1,.1)]
    # kabin
    kz0,kz1=1.5,L/2-.35; kh=2.55; kw=1.40; ky=Y+.11
    for i,(a,ww,m,b) in enumerate(((0,kw*2,tr(0,0,kz1),[(-1.12,-.18,1.35,2.1),(.18,1.12,1.35,2.1)]),(PI,kw*2,tr(0,0,kz0),[(-1.26,-.66,1.75,2.25),(.66,1.26,1.75,2.25)]),(PI/2,kz1-kz0,tr(kw,0,(kz0+kz1)/2),[(-.98,.12,1.3,2.1),(.40,1.05,.12,2.1)]),(-PI/2,kz1-kz0,tr(-kw,0,(kz0+kz1)/2),[(-.12,.98,1.3,2.1),(-1.05,-.40,.12,2.1)]))):
        with g.at(m,ry(a)):
            bb=[(x0,x1,ky+y0,ky+y1) for x0,x1,y0,y1 in b]; g.duvar(-ww/2,ww/2,ky,ky+kh*.90,'BP',bb,ye,c=.5); g.duvar(-ww/2+.05,ww/2-.05,ky,ky+kh*.90,'BY',(),(.045,.05,.05),z=-.16)
            for x0,x1 in((-ww/2,ww/2),): 
                if i>1: q=bb[1]; [g.box(((e+f)/2,ky+.95,.012),(f-e,.15,.022),'BP',sa) for e,f in((x0,q[0]),(q[1],x1)) if f-e>.05]
                elif i==0: g.box((0,ky+.95,.012),(ww,.15,.022),'BP',sa)
            for n_,(x0,x1,y0,y1) in enumerate(bb):
                if g.L==0: [g.box(((x0+x1)/2,q,.012),(x1-x0+.12,.06,.05),'BP',(.2,.24,.2)) for q in(y0,y1)]; [g.box((q,(y0+y1)/2,.012),(.06,y1-y0,.05),'BP',(.2,.24,.2)) for q in(x0,x1)]
                if y1-y0<1: g.quad((x0,y0,-.05),(x1,y0,-.05),(x1,y1,-.05),(x0,y1,-.05),'CM',uv=[(0,0),(x1-x0,0),(x1-x0,y1-y0),(0,y1-y0)],win=r.randint(1,250),t=((x1-x0)/2.55,(y1-y0)/2.55,1.)) if (i+n_)%3 else g.quad((x0,y0,-.05),(x1,y0,-.05),(x0+.1,y0+.34,-.05),(x0,y0+.5,-.05),'BY',(.30,.34,.34))
                else: g.box(((x0+x1)/2,(y0+y1)/2-.42,-.05),(x1-x0,1.12,.04),'BP',cok(ye,.8)); g.L==0 and [boru(g,[(q+e,ky+.3,.05),(q+e,ky+1.7,.05)],.016,sa) for q,e in((x0,-.08),(x1,.08))]
    N=[9,5,3][g.L]
    for i in range(N):
        a0,a1=PI*i/N,PI*(i+1)/N; p=lambda a:((kw+.12)*math.cos(a),ky+kh*.88+.42*math.sin(a)); A,B=p(a0),p(a1); g.quad((A[0],A[1],kz1+.22),(A[0],A[1],kz0-.18),(B[0],B[1],kz0-.18),(B[0],B[1],kz1+.22),'BP',tp); g.quad((B[0],B[1]-.03,kz1+.22),(B[0],B[1]-.03,kz0-.18),(A[0],A[1]-.03,kz0-.18),(A[0],A[1]-.03,kz1+.22),'BP',cok(tp,.5))
        [g.quad(*(q if z>0 else q[::-1]),'BP',ye) for z,q in((1,[(A[0],A[1],kz1+.0),(B[0],B[1],kz1+.0),(B[0],ky+kh*.86,kz1+.0),(A[0],ky+kh*.86,kz1+.0)][::1]),(-1,[(A[0],A[1],kz0-.0),(B[0],B[1],kz0-.0),(B[0],ky+kh*.86,kz0-.0),(A[0],ky+kh*.86,kz0-.0)]))]
    if g.L==0: g.box((0,ky+.62,kz1+.02),(.9,.26,.02),'BP',BEY); lathe(g,[(0,.12),(.1,.12),(.1,0)],'BP',(.4,.4,.4),12,m=tr(0,ky+kh*.88+.18,kz1+.2)@ry(-PI/2)); [g.cyl((s*.45,ky+kh+.13,2.6),(s*.45,ky+kh+.28,2.6),.09,n=9,k='BP',t=(.4,.4,.4)) for s in(-1,1)]
    return dict(kutu=[[0,0,W+.1,L/2+.4]])
def durdurucu(g):   # hat sonu durdurma takozu
    for s in(-1,1): g.cyl((s*.75,-.3,0),(s*.75,1.5,0),.09,n=7,k='PS',t=(.6,.5,.46)); g.cyl((s*.75,1.3,0),(s*.75,.0,-1.5),.07,n=6,k='PS',t=(.6,.5,.46))
    g.box((0,1.15,.08),(2.5,.42,.2),'RW',(.62,.25,.18)); g.box((0,1.15,.19),(.5,.42,.02),'BY',(.85,.83,.78))
    return dict(kutu=[[0,0,1.25,.3]])
# gözetleme kulesi: dört ayak, çaprazlar, zikzak merdiven, camlı kabin
def kule(g):
    H=11.4; a,b=2.35,1.55; t=(.66,.54,.43); kat=4; hy=lambda f:a+(b-a)*f
    for sx in(-1,1):
        for sz in(-1,1): g.cyl((sx*a,-1.6,sz*a),(sx*b,H,sz*b),.17,.14,8 if g.L==0 else 5,t=t); g.L<2 and g.box((sx*a,.0,sz*a),(.62,.5,.62),'BT')
    for i in range(kat+1):
        y=H*i/kat+(.5 if i==0 else 0); q=hy(y/H)
        for s in(-1,1): g.cyl((-q,y,s*q),(q,y,s*q),.095,n=6,t=t); g.cyl((s*q,y,-q),(s*q,y,q),.095,n=6,t=t)
        if i<kat and g.L<2:
            y2=H*(i+1)/kat; p=hy(y2/H)
            for s in(-1,1):
                for d in(-1,1): g.cyl((-d*q,y,s*q),(d*p,y2,s*p),.06,n=5,t=cok(t,.9)); g.cyl((s*q,y,-d*q),(s*p,y2,d*p),.06,n=5,t=cok(t,.9))
    if g.L<2:   # merdivenler
        for i in range(kat):
            y0,y1=H*i/kat,H*(i+1)/kat; s=1 if i%2==0 else -1; x=.62*s; z0,z1=-s*1.25,s*1.05
            for q in(-1,1): g.cyl((x+q*.38,y0,z0),(x+q*.38,y1,z1),.055,n=5,t=cok(t,.85)); g.L==0 and g.cyl((x+q*.38,y0+.95,z0),(x+q*.38,y1+.95,z1),.03,n=5,t=t)
            n=[13,5][g.L]
            for k in range(n): f=(k+.5)/n; g.tahta((x,y0+(y1-y0)*f,z0+(z1-z0)*f),(.76,.045,.24),t)
            g.box((0,y1-.03,z1+s*.38),(2.3,.06,.75),'KT',t)
    # platform ve kabin
    R=2.9; g.box((0,H+.05,0),(R*2,.12,R*2),'KT',t); [g.box((0,H-.1,z),(R*2,.2,.14),'RW',cok(t,.85)) for z in np.linspace(-R+.1,R-.1,5)]
    for p,q in(((-R+.08,R-.08),(R-.08,R-.08)),((-R+.08,-R+.08),(R-.08,-R+.08)),((R-.08,-R+.08),(R-.08,R-.08)),((-R+.08,-R+.08),(-R+.08,R-.08))): g.korkuluk(p,q,H+.1,h=1.0,t=t,ara=.2)
    if g.L<2:
        for sx in(-1,1):
            for sz in(-1,1): g.cyl((sx*(b+.05),H-1.5,sz*(b+.05)),(sx*(R-.15),H-.05,sz*(R-.15)),.07,n=5,t=t)
    W=1.75; Y=H+.11; hk=2.35
    def f(i,w):
        P=[(-1.0,1.5,.95,1.05),(0,1.5,.95,1.05),(1.0,1.5,.95,1.05)] if i else [(-1.0,1.5,.95,1.05),(1.0,1.5,.95,1.05)]
        g.duvar(-w/2,w/2,Y,Y+hk,'YT',bosluk([(x,Y+y,c,h) for x,y,c,h in P])+([(-.4,.4,Y,Y+1.95)] if i==0 else []),(.72,.60,.48)); [g.pencere(x,Y+y,c,h,z=.02,ren=(.8,.72,.6),pan=(2,2)) for x,y,c,h in P]; i==0 and g.kapi(0,Y,.8,1.95,z=.02,ren=(.5,.38,.27))
    g.yuzler(-W,W,-W,W,f); y=Y+hk; E=2.75; T=1.45   # kırma çatı
    for i in range(4):
        with g.at(ry(i*PI/2)): n=V(0,E,T)/math.hypot(E,T)*.06; g.quad((-E,y,E),(E,y,E),(0,y+T,0),(0,y+T,0),'HC',(.78,.72,.66)); g.quad((E,y-.06,E),(-E,y-.06,E),(0,y+T-.06,0),(0,y+T-.06,0),'KT',cok(t,.7)); g.box((0,y-.03,E),(E*2+.05,.12,.05),'RW',cok(t,.7))
    g.soba(.7,y+.5,.5,1.3); g.cyl((-.8,y+.7,-.6),(-.8,y+3.3,-.6),.025,n=5,k='BY',t=(.5,.5,.5))
    return dict(kutu=[[sx*2.3,sz*2.3,.3,.3] for sx in(-1,1) for sz in(-1,1)],isik=[0,Y+1.4,0])
def cadir(g):   # branda duvar çadırı
    W,D,h1,H=1.75,2.3,1.35,2.45; t=(.52,.55,.40); n=[8,4,1][g.L]; kt='BR'; bel=lambda f:-.10*math.sin(f*PI)
    for s in(-1,1):
        for i in range(n):
            z0,z1=-D+2*D*i/n,-D+2*D*(i+1)/n; b0,b1=bel(i/n)*(g.L==0),bel((i+1)/n)*(g.L==0); A=[(s*(W+.22),h1-.10,z0),(s*(W+.22),h1-.10,z1),(0,H+b1,z1),(0,H+b0,z0)]; g.quad(*(A[::-1] if s<0 else A)[::-1],kt,t); g.quad(*(A if s<0 else A[::-1])[::-1],kt,cok(t,.6)); B=[(s*W,-.1,z0),(s*W,-.1,z1),(s*W,h1,z1),(s*W,h1,z0)]; g.quad(*(B if s<0 else B[::-1]),kt,cok(t,.95)); g.quad(*(B[::-1] if s<0 else B),kt,cok(t,.55))
    q=[(-W,-.1,-D),(W,-.1,-D),(W,h1,-D),(0,H,-D)]; g.quad((W,-.1,-D),(-W,-.1,-D),(-W,h1,-D),(W,h1,-D),kt,t); g.quad((W,h1,-D),(-W,h1,-D),(0,H,-D),(0,H,-D),kt,t); g.quad((-W,-.1,-D+.02),(W,-.1,-D+.02),(W,h1,-D+.02),(-W,h1,-D+.02),kt,cok(t,.4)); g.quad((-W,h1,-D+.02),(W,h1,-D+.02),(0,H,-D+.02),(0,H,-D+.02),kt,cok(t,.4))
    for s in(-1,1): A=[(s*W,-.1,D),(s*.62,-.1,D+.1),(s*.40,H-.55,D+.06),(s*W,h1,D)]; g.quad(*(A[::-1] if s>0 else A),kt,cok(t,1.05)); A=[(s*W,h1,D),(s*.40,H-.55,D+.06),(0,H,D),(0,H,D)]; g.quad(*(A[::-1] if s>0 else A),kt,cok(t,1.05)); g.cyl((s*.62,.0,D+.12),(s*.44,H-.65,D+.1),.07,n=6,k=kt,t=t)
    if g.L<2:
        for z in(-D,D): g.cyl((0,0,z),(0,H+.12,z),.035,n=6,t=A1)
        g.cyl((0,H,-D-.1),(0,H,D+.35),.035,n=6,t=A1)
        for s in(-1,1):
            for z in(-D,-.8,.8,D): g.cyl((s*(W+.2),h1-.08,z),(s*(W+1.25),.0,z),.010,n=4,k='BY',t=(.62,.58,.48)); g.cyl((s*(W+1.25),-.1,z),(s*(W+1.30),.16,z),.022,n=5,t=A1)
        g.soba(.9,1.6,-1.2,1.35); 
        for x,y,z,s in((1.15,.0,2.95,.62),(1.75,.0,3.0,.55),(1.3,.6,2.95,.5)): g.box((x,y+s*.4,z),(s,s*.8,s),'KT',A1); [g.box((x,y+s*q,z),(s+.03,.06,s+.03),'RW',A2) for q in(.08,.72)]
    return dict(kutu=[[0,0,W+.1,D+.1]],on=D+1)
def ates(g):   # taş çevrili kamp ateşi + kütük oturaklar
    r=g.r
    for i in range(11): 
        a=i/11*2*PI
        with g.at(tr(.62*math.cos(a),.08,.62*math.sin(a)),ry(-a+r.uniform(-.3,.3)),rz(r.uniform(-.2,.2))): g.box((0,0,0),(.24,r.uniform(.2,.3),.30),'TS',cok((1,1,1),r.uniform(.6,1)))
    for i in range(6): a=i*1.05; g.cyl((.42*math.cos(a),.06,.42*math.sin(a)),(-.06*math.cos(a),.36,-.06*math.sin(a)),.055,n=6,t=(.18,.15,.13))
    g.cyl((0,.0,0),(0,.05,0),.5,n=10,k='BY',t=(.05,.045,.04),win=0)
    for a,d in((.6,2.0),(2.8,2.1),(4.6,1.95)): 
        with g.at(ry(a),tr(0,.24,d)): g.cyl((-.95,0,0),(.95,0,0),.24,.22,8,t=A1,uc='UC')
    return dict(r=.7,isik=[0,.35,0])
def masa(g):   # piknik masası
    [g.tahta((0,.76,-.33+i*.165),(1.9,.045,.155),A1) for i in range(5)]; [g.tahta((0,.46,s*(.72+q*.15)),(1.9,.045,.14),A1) for s in(-1,1) for q in(0,1)]
    for x in(-.68,.68):
        for s in(-1,1): g.cyl((x,0,s*.72),(x,.74,s*.22),.05,n=5,t=A2)
        g.box((x,.42,0),(.07,.1,1.7),'RW',A2); g.box((x,.71,0),(.07,.08,.75),'RW',A2)
    return dict(kutu=[[0,0,.95,.8]])
def iskeleev(g):   # göl kıyısında kazıklar üstünde balıkçı kulübesi
    W,D,Y,H=2.2,2.6,1.7,2.15; t=(.80,.76,.70)
    for x in(-W-.2,0,W+.2):
        for z in(-D,0,D,D+1.7): g.cyl((x+g.u(-.05,.05),-2.4,z),(x,Y,z),.11,n=7,t=(.5,.46,.42))
        g.L<2 and g.cyl((x,-.6,-D),(x,Y-.2,0),.05,n=5,t=(.5,.46,.42))
    n=[20,6,1][g.L]; [g.tahta((-W-.4+(W*2+.8)*(i+.5)/n,Y+.03,.85),((W*2+.8)/n-.012,.06,D*2+2.0),t,'KT' if g.L==2 else 'RW') for i in range(n)]; [g.box((0,Y-.09,z),(W*2+.9,.18,.13),'RW',A2) for z in(-D,0,D,D+1.7)]
    y=Y+.06
    def f(i,w):
        P={0:[(1.1,1.2,.8,.8)],1:[(0,1.2,.9,.8)],2:[],3:[(.6,1.2,.8,.8)]}[i]; g.duvar(-w/2,w/2,y,y+H,'YT',bosluk([(x,y+q,a,h) for x,q,a,h in P])+([(-1.2,-.3,y,y+1.85)] if i==0 else []),(.92,.88,.82),ust=(.95,D) if i in(1,3) else None); [g.pencere(x,y+q,a,h,z=.02,ren=(.62,.70,.70)) for x,q,a,h in P]; i==0 and g.kapi(-.75,y,.9,1.85,z=.02,ren=(.50,.62,.62))
        [g.box((x,y+H/2,.03),(.13,H,.07),'RW',A2) for x in(-w/2+.05,w/2-.05)]
    g.yuzler(-W,W,-D,D,f); g.cati(-W,W,D,.95,y+H,'SC',(.95,.9,.86),sacak=.45,yan=.35,cok=.05); g.soba(1.2,y+H+.5,-.9,1.2)
    g.korkuluk((-W-.3,D+1.75),(-.6,D+1.75),y,t=t); g.korkuluk((.6,D+1.75),(W+.3,D+1.75),y,t=t); g.korkuluk((W+.3,D),(W+.3,D+1.75),y,t=t); g.korkuluk((-W-.3,D),(-W-.3,D+1.75),y,t=t); g.merdiven(0,D+1.85,1.1,Y,t=t)
    if g.L==0:   # ağ ve şamandıra
        for i in range(12): a=-2.3+i*.15; g.cyl((a,y+.95,D+1.8),(a+.1,y+.25+.12*math.sin(i),D+1.84),.012,n=3,k='BY',t=(.32,.42,.36))
        for i in range(5): g.cyl((-2.2+i*.34,y+.5,D+1.86),(-2.12+i*.34,y+.5,D+1.86),.07,n=7,k='BY',t=(.75,.30,.14))
    return dict(kutu=[[0,0,W+.4,D+.3],[0,D+1,W+.4,.9]],baca=[[1.2,y+H+1.9,-.9]],on=D+2)
def iskele(g):   # 6 m ahşap yürüme iskelesi parçası
    n=[30,8,1][g.L]; [g.tahta((0,1.0+g.u(-.008,.008),-3+6*(i+.5)/n),(1.5*g.u(.97,1.02),.05,6/n-.02),(.74,.70,.64),'KT' if g.L==2 else 'RW') for i in range(n)]
    for z in(-2.6,0,2.6):
        for x in(-.68,.68): g.cyl((x,-2.2,z),(x+g.u(-.04,.04),1.25+g.u(-.1,.25),z),.09,n=7,t=(.52,.48,.44))
        g.box((0,.88,z),(1.55,.14,.12),'RW',A2)
    return dict(kutu=[[-.72,0,.12,3],[.72,0,.12,3]])
def portal(g):   # tünel ağzı: kesme taş kemer. Açıklık yarı genişliği 4.3, yan duvar 2.9, tepe 5.9; arkaya 3 m gömülü
    R=4.3; h=2.0; yk=lambda x:h+math.sqrt(max(0,R*R-x*x))*.90; n=[22,12,7][g.L]; W=8.6; T=8.1; r=g.r; k='TS'
    A=[PI*i/n for i in range(n+1)]; p=lambda a,q=1:(q*R*math.cos(a),h+q*R*.90*math.sin(a))
    for sx in(-1,1):   # kemerin iki yanı ve üstü: yüz
        g.duvar(*((R,W) if sx>0 else (-W,-R)),-2.0,h,k,z=.0,c=1.2)
    for a0,a1 in zip(A,A[1:]):
        A_,B=p(a0),p(a1); g.quad((B[0],B[1],0),(A_[0],A_[1],0),(A_[0],T,0),(B[0],T,0),k) if 1 else 0
        with g.at(): q=(a0+a1)/2; c=p(q,1.09); 
        with g.at(tr(c[0],c[1],.05),rz(q-PI/2)): g.box((0,0,0),(R*PI/n*1.02,.78,.30),k,cok((1.08,1.05,1.0),r.uniform(.88,1.05)))
        g.quad((A_[0],A_[1],.2),(B[0],B[1],.2),(B[0],B[1],-3),(A_[0],A_[1],-3),k,(.7,.68,.66))
    for sx in(-1,1):
        g.duvar(*((R,W) if sx>0 else (-W,-R)),h,T,k,z=0,c=1.2); q=[(sx*R,-2,.2),(sx*R,-2,-3),(sx*R,h,-3),(sx*R,h,.2)]; g.quad(*(q if sx<0 else q[::-1])[::-1],k,(.7,.68,.66))
        for y in range(0,8): g.L==0 and g.box((sx*(R+.28),-.2+y*.31,.05),(.56+(y%2)*.2,.30,.30),k,cok((1.08,1.05,1.0),r.uniform(.88,1.05)))
        g.box((sx*(W-.35),T/2-1.0,.25),(1.1,T+2.2,.9),k,(1.04,1.02,.98)); g.box((sx*(W-.35),T+.2,.25),(1.35,.3,1.15),k,(1.12,1.1,1.05))
        with g.at(tr(sx*(W+.1),0,.3),ry(sx*.55)): g.box((sx*2.4,.9,0),(4.8,5.8,.55),k); g.box((sx*2.4,3.85,0),(4.9,.2,.75),k,(1.1,1.08,1.04))
    g.box((0,T+.12,.1),(W*2-.6,.36,.75),k,(1.1,1.08,1.04)); g.box((0,T-.75,.06),(2.6,.7,.12),k,(1.2,1.18,1.12))
    return dict(kutu=[[s*(R+2.4),-.2,2.2,.9] for s in(-1,1)])
def santral(g):   # barajın eteğindeki türbin binası
    W,D,Y,H=9.0,5.0,.3,6.2; g.temel(-W,W,-D,D,Y,'BT')
    def f(i,w):
        P=[(x,3.6,1.5,2.6) for x in(np.linspace(-w/2+1.9,w/2-1.9,6 if w>12 else 3))]; b=bosluk([(x,Y+y,a,h) for x,y,a,h in P])+([(-1.7,1.7,Y,Y+1.9)] if 0 else [])
        g.duvar(-w/2,w/2,Y,Y+H,'SI',b,(.88,.86,.79)); [dpen(g,x,Y+y,a,h,ren=(.30,.40,.37),pan=(3,5)) for x,y,a,h in P]
        with g.suz(): [g.box((x,Y+H/2,.12),(.45,H,.3),'SI',(.80,.79,.74)) for x in np.linspace(-w/2+.2,w/2-.2,7 if w>12 else 4)]
        g.box((0,Y+H+.1,.12),(w+.5,.5,.5),'SI',(.76,.75,.71)); i==0 and (kepenk(g,0,Y-.2,2.4,2.0,.2,(.55,.66,.62)),lamba(g,-1.9,Y+2.3,.27),lamba(g,1.9,Y+2.3,.27)); i==1 and dkapi(g,0,Y,1.0,2.1,.02,YES)
    g.yuzler(-W,W,-D,D,f); g.quad((-W,Y+H+.3,D),(W,Y+H+.3,D),(W,Y+H+.3,-D),(-W,Y+H+.3,-D),'SI',(.42,.42,.41))
    for x in(-5,0,5): g.box((x,Y+H+.75,0),(1.4,.9,1.4),'PS',(.8,.78,.75)); g.L<2 and g.cyl((x,Y+H+1.2,0),(x,Y+H+1.6,0),.5,n=10,k='PS',t=(.7,.68,.66))
    if g.L<2:
        dikmer(g,W+.05,-3.4,Y,Y+H+.3,PI/2,GRI) if 0 else 0; [olukboru(g,x,Y,Y+H,D+.12) for x in(-W+.7,W-.7)]; korku(g,[(-W+.3,Y+H+.34,D-.2),(W-.3,Y+H+.34,D-.2),(W-.3,Y+H+.34,-D+.2),(-W+.3,Y+H+.34,-D+.2),(-W+.3,Y+H+.34,D-.2)],.95,GRI,2.4)
        for x in(-5.4,0,5.4): g.cyl((x,2.6,-D-3.4),(x,1.5,-D+.1),.75,n=18 if g.L==0 else 9,k='BP',t=(.55,.64,.62)); g.L==0 and [lathe(g,[(-.09,.75),(-.09,.90),(.09,.90),(.09,.75)],'BP',(.45,.54,.52),18,m=tr(x,1.55+.32*q,-D-.05-1.0*q)@ry(PI/2)@rz(-.31)) for q in(0,1.4,2.8)]
        for q,x in enumerate((W+2.6,W+5.4)):   # trafo
            g.box((x,.0,0),(2.2,.6,2.8),'BT',BE); g.box((x,1.25,0),(1.3,1.9,1.9),'BP',(.55,.62,.58)); [g.box((x+s*.82,1.2,-.7+i*.2),(.3,1.4,.05),'BP',(.50,.57,.53)) for s in(-1,1) for i in range(8 if g.L==0 else 2)]
            for i in range(3): z=-.6+i*.6; lathe(g,[(0,.10)]+[(.08+k*.09+e,.13 if e else .07) for k in range(6) for e in(0,.03)]+[(.62,.03),(.72,.03),(.72,0)],'BP',(.42,.24,.18),10,m=tr(x,2.2,z)@rz(PI/2)); g.L==0 and g.cyl((x,2.9,z),(x-1.6,4.6+.1*i,z*1.4),.012,n=3,k='BY',t=(.1,.1,.1),kap=False)
            g.cyl((x+.2,2.45,-.75),(x+.2,2.45,.75),.22,n=12,k='BP',t=(.55,.62,.58))
        [ [g.cyl((x,-.2,z),(x,1.9,z),.035,n=5,k='BP',t=GRI) for x in np.linspace(W+.9,W+7.1,5)] for z in(-2.4,2.4)]; [boru(g,[(W+.9,y,-2.4),(W+7.1,y,-2.4),(W+7.1,y,2.4),(W+.9,y,2.4)],.014,GRI) for y in(.4,1.1,1.85)]; yazi(g,W+4,1.35,2.46,1.5,.38,6,0,.5)
    return dict(kutu=[[0,0,W+.3,D+.3],[W+4,0,3.2,2.5]])
def kapakkule(g):   # baraj üstündeki kapak odası
    W,D,H=2.3,1.7,3.0
    def f(i,w): P=[(0,1.8,1.1,1.0)] if i!=0 else [(.95,1.8,.8,.9)]; g.duvar(-w/2,w/2,-3,H,'BT',bosluk(P)+([(-1.35,-.35,0,2.0)] if i==0 else []),(1.05,1.04,1.0)); [g.pencere(*q,z=.02,ren=(.3,.38,.36)) for q in P]; i==0 and g.kapi(-.85,0,1.0,2.0,z=.02,ren=(.35,.42,.40),k='SC')
    g.yuzler(-W,W,-D,D,f); g.box((0,H+.1,0),(W*2+.7,.24,D*2+.7),'BT',(.9,.89,.86)); g.cyl((W-.5,H+.2,-D+.5),(W-.5,H+3.2,-D+.5),.04,n=6,k='BY',t=(.7,.7,.7)); g.box((W-.5,H+3.2,-D+.5),(.12,.18,.12),'BY',(.8,.12,.08),win=255)
    return dict(kutu=[[0,0,W,D]],isik=[W-.5,H+3.2,-D+.5])
def karcit(g):   # yol kenarı kar siperi
    [g.tahta((0,.45+i*.30,.02),(3.1,.2,.035),(.72,.68,.62),e=.2) for i in range(6)]; 
    for x in(-1.3,0,1.3): g.cyl((x,-.5,0),(x,2.3,-.0),.07,n=6,t=A2); g.cyl((x,1.9,-.03),(x,-.1,-1.1),.05,n=5,t=A2)
    return dict(kutu=[[0,0,1.55,.12]])
def karkazik(g):   # kırmızı-beyaz kar kazığı
    for i in range(6): g.cyl((0,-.4+i*.5,0),(0,.1+i*.5,0),.045,n=6,k='BY',t=(.72,.10,.07) if i%2 else (.88,.87,.84),kap=i==5)
    return dict(r=.08)
def gecit(g):   # hemzemin geçit çarpı levhası
    g.cyl((0,-.4,0),(0,3.0,0),.05,n=7,k='BY',t=(.62,.62,.60))
    for s in(-1,1):
        with g.at(tr(0,2.65,.06+.02*s),rz(s*.62)): g.box((0,0,0),(1.5,.20,.03),'BY',(.86,.84,.80)); g.box((0,0,.004),(1.36,.09,.03),'BY',(.70,.10,.07))
    g.box((0,1.95,.05),(.72,.34,.03),'BY',(.86,.84,.80)); [g.cyl((s*.2,1.55,.02),(s*.2,1.55,.12),.12,n=10,k='BY',t=(.45,.05,.04)) for s in(-1,1)]
    return dict(r=.12)
def manzara(g):   # seyir noktası: ahşap platform, dürbün, bank, pano
    [g.tahta((0,.22,-1.5+3*(i+.5)/16),(4.4,.05,.175),A1) for i in range(16)] if g.L==0 else g.box((0,.22,0),(4.4,.05,3),'KT',A1); [g.box((x,.05,0),(.14,.3,2.9),'RW',A2) for x in(-2,0,2)]
    g.korkuluk((-2.15,-1.42),(2.15,-1.42),.24,h=1.0,t=A1,cap=True); g.korkuluk((-2.15,-1.42),(-2.15,1.4),.24,h=1.0,t=A1,cap=True); g.korkuluk((2.15,-1.42),(2.15,1.4),.24,h=1.0,t=A1,cap=True)
    g.cyl((.9,.24,-.95),(.9,1.35,-.95),.06,n=8,k='BY',t=(.22,.32,.36)); [g.cyl((.9+s*.09,1.48,-1.18),(.9+s*.09,1.48,-.72),.075,.06,9,k='BY',t=(.22,.32,.36)) for s in(-1,1)]; g.box((.9,1.4,-.95),(.3,.12,.16),'BY',(.22,.32,.36))
    g.box((-1.1,.68,.3),(1.6,.06,.4),'RW',A1); [g.box((-1.1+s*.65,.45,.3),(.08,.44,.36),'RW',A2) for s in(-1,1)]
    [g.cyl((-1.5+s*.65,.2,-1.1),(-1.5+s*.65,1.75,-1.1),.05,n=6,t=A2) for s in(-1,1)]; g.box((-1.5,1.4,-1.05),(1.35,.75,.05),'KT',(.95,.85,.7)); g.box((-1.5,1.84,-1.02),(1.55,.05,.3),'HC')
    return dict(kutu=[[0,-1.42,2.2,.1],[-2.15,0,.1,1.4],[2.15,0,.1,1.4]])
def hayrat(g):   # taş köy çeşmesi: kesme taş kemerli niş, hâlâ akan lüle, yosunlu yalak
    g.box((0,1.05,0),(2.4,2.9,.6),'TE'); g.box((0,2.58,.02),(2.75,.18,.85),'TS',(1.12,1.1,1.05)); g.box((0,2.76,.0),(2.3,.2,.6),'TS',(1.0,.98,.94)); r=g.r
    g.quad((-.5,.55,.302),(.5,.55,.302),(.5,1.45,.302),(-.5,1.45,.302),'TY',(.95,.95,.9)); n=[10,6,3][g.L]
    for i in range(n):
        a0,a1=PI*i/n,PI*(i+1)/n; c=(a0+a1)/2; g.quad((0,1.45,.302),(.5*math.cos(a0),1.45+.5*math.sin(a0),.302),(.5*math.cos(a1),1.45+.5*math.sin(a1),.302),(0,1.45,.302),'TY',(.95,.95,.9))
        if g.L<2:
            with g.suz(),g.at(tr(.62*math.cos(c),1.45+.62*math.sin(c),.33),rz(c-PI/2)): g.box((0,0,0),(1.95/n,.25,.14),'TS',cok((1.12,1.1,1.04),r.uniform(.88,1.06)))
    with g.suz(): g.L<2 and [g.box((s*.62,.62+i*.30,.33),(.25,.28,.14),'TS',cok((1.12,1.1,1.04),r.uniform(.88,1.06))) for s in(-1,1) for i in range(3)]
    if g.L<2: g.box((0,1.12,.32),(.24,.24,.06),'TS',(1.1,1.08,1.04)); g.cyl((0,1.13,.32),(0,1.09,.62),.035,n=8,k='PS',t=(.8,.7,.6)); g.box((0,2.16,.31),(.62,.3,.05),'TS',(1.25,1.22,1.16))
    for z,w in((1.32,.18),(.40,.10)): g.box((0,.2,z),(2.2,.78,w),'TS')
    for x in(-1.01,1.01): g.box((x,.2,.86),(.18,.78,.98),'TS')
    g.quad((-.94,.50,1.24),(.94,.50,1.24),(.94,.50,.42),(-.94,.50,.42),'BY',(.035,.045,.04)); g.box((0,-.05,1.95),(2.6,.22,1.0),'TS',(.9,.9,.86)); return dict(kutu=[[0,.5,1.25,1]])
EVLER=dict(yikik1=yikik1,yikik2=yikik2,yikik3=yikik3,gar=gar,vagon=vagon,vagon2=vagon2,loko=loko,kule=kule,iskeleev=iskeleev,portal=portal,santral=santral,kapakkule=kapakkule)
ESYA=dict(durdurucu=durdurucu,cadir=cadir,ates=ates,masa=masa,iskele=iskele,karcit=karcit,karkazik=karkazik,gecit=gecit,manzara=manzara,hayrat=hayrat)
