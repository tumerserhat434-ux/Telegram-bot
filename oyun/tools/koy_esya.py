# Köy eşyaları (koy_kit): kuyu, el arabası, çit, kümes, çamaşır, traktör, fener, saman...
from koy_kit import *
A1=(.86,.74,.62); A2=(.62,.55,.49); GR=(.80,.77,.73); KIR=(.40,.055,.035)
def lathe(g,P,k='BY',t=(1,1,1),n=16,m=None,**q):   # P: (y ekseni boyunca konum, yarıçap); eksen x
    n=n if g.L==0 else max(6,n//2); V_=[];N=[];U=[];F=[]
    for i in range(len(P)-1):
        (a,r),(b,s)=P[i],P[i+1]; l=math.hypot(b-a,s-r) or 1; nx,nr=-(s-r)/l,(b-a)/l; o=len(V_)
        for j in range(n+1):
            w=j/n*2*PI; c,z=math.cos(w),math.sin(w); V_+=[(a,r*c,r*z),(b,s*c,s*z)]; N+=[(nx,nr*c,nr*z)]*2; U+=[(j/n*3,a+r),(j/n*3,b+s)]
        for j in range(n): A=o+j*2; F+=[[A,A+1,A+3],[A,A+3,A+2]]
    f=F[0]; p=[np.array(V_[z],float) for z in f]
    # her halkada yön ayrı denetlenir
    G_=[]
    for f in F:
        p=[np.array(V_[z],float) for z in f]; c=np.cross(p[1]-p[0],p[2]-p[0]); G_.append(f if c@np.array(N[f[0]],float)>=0 else f[::-1])
    with g.at(*([m] if m is not None else [])): g.put(V_,N,U,k,G_,t,**q)
def tekerlek_ahsap(g,m,R=.42,n=10):
    with g.at(m):
        k=18 if g.L==0 else 10
        for i in range(k): a,b=i/k*2*PI,(i+1)/k*2*PI; g.cyl((0,R*math.cos(a),R*math.sin(a)),(0,R*math.cos(b),R*math.sin(b)),.035,n=5,t=A1,kap=False)
        lathe(g,[(-.022,R+.036),(.022,R+.036)],'PS',(.8,.75,.7),20); lathe(g,[(-.09,0),(-.09,.07),(.09,.07),(.09,0)],'RW',A2,10)
        for i in range(n if g.L==0 else 5): a=i/(n if g.L==0 else 5)*2*PI; g.cyl((0,.05*math.cos(a),.05*math.sin(a)),(0,R*math.cos(a),R*math.sin(a)),.02,n=4,t=A1,kap=False)
def kuyu(g):
    n=14
    for i in range(n):
        a=i/n*2*PI
        for j in range(4 if g.L==0 else 1):
            h=.23 if g.L==0 else .92
            with g.at(ry(a+(j%2)*PI/n),tr(0,h/2+j*.225,.72)): g.box((0,0,0),(.36*g.u(.94,1.06),h*.96,.26*g.u(.9,1.1)),'TS' if j%3 else 'TY',tuple(g.u(.85,1.12) for _ in[0])*3)
    lathe(g,[(.93,.60),(.95,.62),(.99,.70),(.99,.88),(.93,.90)],'TY',(1.1,1.1,1.05),18,rz(PI/2)@np.diag([1,1,1,1.])); lathe(g,[(.62,.0),(.62,.62)],'BY',(.03,.04,.04),14,rz(PI/2))
    for s in(-1,1): g.box((s*.86,1.15,0),(.13,2.3,.13),'RW',A2); g.cyl((s*.8,1.5,0),(s*.3,2.05,0),.03,n=5,t=A2) if g.L==0 else 0
    g.cyl((-1.05,1.55,0),(1.05,1.55,0),.045,n=7,t=A1,uc='UC'); g.cyl((-.35,1.55,0),(.35,1.55,0),.085,n=9,t=(.75,.68,.55)); g.cyl((1.05,1.55,0),(1.05,1.25,0),.022,n=5,k='PS'); g.cyl((1.05,1.25,0),(1.25,1.25,0),.022,n=5,k='PS')
    g.cati(-.86,.86,.72,.55,2.25,'HC',(.85,.82,.76),sacak=.22,yan=.22,kal=.045,cok=.02,kiris=False); g.cyl((.05,1.5,.02),(.05,1.12,.02),.012,n=4,t=(.8,.7,.5)); lathe(g,[(.80,.001),(.80,.12),(1.10,.155),(1.10,.14)],'RW',A1,12,tr(.05,0,.02)@rz(PI/2))
    return dict(r=1.0)
def araba(g):   # iki tekerlekli ahşap el arabası
    for s in(-1,1): tekerlek_ahsap(g,tr(s*.62,.46,.0),.42)
    g.cyl((-.6,.46,0),(.6,.46,0),.035,n=6,k='PS')
    for i in range(6): g.tahta(((-.5+i*.2),.62,.05),(.19,.03,1.6),A1)
    for s in(-1,1):
        for j in range(2): g.tahta((s*.6,.74+j*.17,.05),(.03,.155,1.6),A1)
        g.box((s*.42,.55,-.25),(.07,.08,2.6),'RW',A2)
        for z in(-.7,.05,.8): g.box((s*.63,.75,z),(.05,.42,.06),'RW',A2)
    for j in range(2): g.tahta((0,.74+j*.17,.84),(1.2,.155,.03),A1)
    g.cyl((-.42,.55,-1.5),(-.42,.02,-1.35),.03,n=5,t=A2); g.cyl((.42,.55,-1.5),(.42,.02,-1.35),.03,n=5,t=A2)
    if g.L==0:
        for i in range(9): x=g.u(-.4,.4); z=g.u(-.5,.6); y=.74+g.u(0,.12); a=g.u(-.3,.3); g.cyl((x-.2,y,z),(x+.2,y+a*.2,z+a*.3),.06,n=6,uc='UC')
    return dict(kutu=[[0,0,.7,1.0]])
def cit(g):   # 3 m kaba sırık çit
    for x in(-1.5,0): g.cyl((x,-.6,0),(x+g.u(-.03,.03),1.12,g.u(-.03,.03)),.07,.055,7 if g.L==0 else 4,t=A2,uc='UC')
    for y in(.3,.64,.96): g.cyl((-1.58,y+g.u(-.05,.05),.06),(1.56,y+g.u(-.05,.05),.06),.045*g.u(.85,1.15),.036,6 if g.L==0 else 4,t=A1,uc='UC',seg=3 if g.L==0 else 1,yamuk=.02)
    return dict()
def cit2(g):   # 2.4 m tahta çit
    for x in(-1.2,): g.box((x,.3,-.04),(.1,1.7,.1),'RW',A2)
    for y in(.32,.86): g.box((0,y,-.01),(2.44,.08,.04),'RW',A2)
    n=15 if g.L==0 else 5
    for i in range(n):
        h=g.u(1.02,1.14); 
        with g.at(tr(-1.2+2.4*(i+.5)/n,h/2+.04,.025),rz(g.u(-.02,.02))): g.tahta((0,0,0),(2.4/n*.72,h,.022),GR,e=.2)
    return dict()
def odunluk(g):
    for x in(-1.3,1.3):
        for z in(-.45,.45): g.cyl((x,-.3,z),(x,1.75 if z<0 else 1.95,z),.055,n=6,t=A2)
    g.odun(2.45,0,11,y=.06,z=0,r=.075,boy=.75); 
    with g.at(tr(0,1.9,0),rx(-.2)): g.box((0,0,0),(3.0,.03,1.4),'SC',(.95,.85,.78)); [g.box((0,-.05,z),(2.9,.07,.07),'RW',A2) for z in(-.45,.45)]
    return dict(kutu=[[0,0,1.4,.5]])
def kutuk_balta(g):
    g.cyl((0,-.05,0),(0,.48,0),.30,.27,12 if g.L==0 else 7,'RW',(.6,.5,.42),'UC')
    with g.at(tr(.05,.50,0),rz(.55)): g.cyl((0,0,0),(0,.72,0),.017,n=6,t=(1.1,.9,.65)); g.box((-.05,.02,0),(.17,.10,.022),'PS',(1,1,1))
    for i in range(16 if g.L==0 else 5): a=g.u(0,6.28);d=g.u(.45,1.2);x,z=math.cos(a)*d,math.sin(a)*d;b=g.u(0,3.1); g.cyl((x-math.cos(b)*.2,.06,z-math.sin(b)*.2),(x+math.cos(b)*.2,.06+g.u(0,.1),z+math.sin(b)*.2),g.u(.05,.075),n=5,uc='UC',t=(1.1,.98,.85))
    return dict(r=.32)
def bank(g):
    g.box((0,.44,0),(1.6,.055,.36),'RW',A1); [g.box((s*.6,.2,0),(.09,.44,.3),'RW',A2) for s in(-1,1)]; g.box((0,.2,0),(1.2,.07,.05),'RW',A2); return dict(kutu=[[0,0,.8,.2]])
def fener(g):   # ahşap direkte gemici feneri; cam yüzü gece parlar (win=255)
    g.cyl((0,-.6,0),(.02,2.25,0),.075,.06,8 if g.L==0 else 5,t=A2,uc='UC'); g.box((.24,2.12,0),(.62,.07,.07),'RW',A2); g.cyl((.02,1.75,0),(.35,2.09,0),.03,n=5,t=A2); g.cyl((.5,2.08,0),(.5,1.98,0),.008,n=4,k='BY',t=(.1,.1,.1))
    m=tr(.5,1.72,0)@rz(PI/2); lathe(g,[(0,.02),(.0,.085),(.03,.085),(.045,.06)],'BY',(.13,.12,.11),12,m); lathe(g,[(.05,.055),(.10,.075),(.16,.07),(.19,.05)],'BY',(1,.74,.36),12,m,win=255); lathe(g,[(.19,.052),(.20,.08),(.23,.05),(.27,.028),(.27,.001)],'BY',(.13,.12,.11),12,m)
    if g.L==0: [g.cyl((.5+math.cos(a)*.08,1.75,math.sin(a)*.08),(.5+math.cos(a)*.075,1.92,math.sin(a)*.075),.005,n=4,k='BY',t=(.12,.11,.1)) for a in(0,1.57,3.14,4.71)]
    return dict(r=.12,isik=[.5,1.83,0])
def varil(g,m=None):
    n=16 if g.L==0 else 9; P=[(0,.001),(0,.27),(.12,.305),(.42,.335),(.72,.305),(.84,.27),(.84,.25),(.78,.24),(.78,.001)]
    lathe(g,P,'RW',A1,n,rz(PI/2)); lathe(g,[(.775,.001),(.775,.245)],'BY',(.05,.07,.07),n,rz(PI/2))
    for y,r in((.1,.302),(.26,.326),(.58,.326),(.74,.303)): lathe(g,[(y-.022,r),(y+.022,r+.003)],'PS',(.75,.7,.68),n,rz(PI/2))
    return dict(r=.34)
def kumes(g):
    for x in(-.8,.8):
        for z in(-.5,.5): g.box((x,.2,z),(.09,1.0,.09),'RW',A2)
    with g.at(tr(0,.55,0)):
        g.yuzler(-.85,.85,-.55,.55,lambda i,w: g.duvar(-w/2,w/2,0,1.0,'GT',[(-.55,-.2,.05,.55)] if i==0 else (),(1.1,1.05,1.0),ust=(.45,.55) if i in(1,3) else None)); g.quad((-.85,.02,.5),(.85,.02,.5),(.85,.02,-.5),(-.85,.02,-.5),'SM'); g.quad((-.55,.05,.40),(-.2,.05,.40),(-.2,.55,.40),(-.55,.55,.40),'BY',(.04,.035,.03)); g.cati(-.85,.85,.55,.45,1.0,'SC',(.9,.85,.8),sacak=.2,yan=.18,kal=.025,cok=0,kiris=False)
        g.box((.3,.62,.57),(.7,.42,.02),'BY',(.10,.10,.10)); [g.box((.0+i*.1,.62,.585),(.012,.42,.01),'BY',(.5,.5,.48)) for i in range(7 if g.L==0 else 0)]
    with g.at(tr(-.38,.27,.95),rx(.62)): g.tahta((0,0,0),(.28,.025,1.0),A1); [g.box((0,.025,-.4+i*.16),(.26,.02,.025),'RW',A2) for i in range(6 if g.L==0 else 0)]
    return dict(kutu=[[0,0,.9,.6]])
def kopekev(g):
    g.yuzler(-.45,.45,-.6,.6,lambda i,w: g.duvar(-w/2,w/2,0,.7,'DT',[(-.22,.22,.05,.55)] if i==0 else (),(1.1,.9,.72),ust=(.38,.45) if i in(0,2) else None)); g.quad((-.4,.06,.45),(.4,.06,.45),(.4,.7,.45),(-.4,.7,.45),'BY',(.03,.028,.025))
    with g.at(ry(PI/2)): g.cati(-.6,.6,.45,.38,.7,'HC',(.9,.85,.8),sacak=.14,yan=.12,kal=.03,cok=0,kiris=False)
    return dict(kutu=[[0,0,.5,.65]])
def camasir(g):   # iki direk, sarkık ip, sallanan çamaşırlar
    for s in(-1,1): g.cyl((s*2.6,-.6,0),(s*2.62,2.15,0),.06,.05,6,t=A2,uc='UC'); g.box((s*2.62,2.05,0),(.08,.07,.8),'RW',A2)
    f=lambda x:2.05-.16*(1-(x/2.6)**2); n=12 if g.L==0 else 4
    for i in range(n): a,b=-2.6+5.2*i/n,-2.6+5.2*(i+1)/n; g.cyl((a,f(a),0),(b,f(b),0),.007,n=3,k='BY',t=(.7,.7,.66),kap=False)
    # (x, en, boy, atlas karesi, renk)
    for x,w,h,q,t in((-1.95,.9,1.15,0,(1.1,1.1,1.08)),(-.95,.55,.75,3,(1,1,1)),(-.2,.62,.8,0,(.42,.55,.72)),(.55,.5,.95,0,(.24,.28,.38)),(1.45,.95,1.05,2,(1,1,1))):
        nx,ny=(5,5) if g.L==0 else (2,2); P=[];U=[];F=[];S=[]
        for j in range(ny+1):
            for i in range(nx+1): X=x-w/2+w*i/nx; P.append((X,f(X)-h*j/ny,.0+.035*math.sin(i*1.9+x*3)*(j/ny))); U.append(((q%2+.02+.96*i/nx)/2,(q//2+.02+.96*(1-j/ny))/2)); S.append((j/ny)**1.3*.85)
        for j in range(ny):
            for i in range(nx): A=j*(nx+1)+i; F+=[[A,A+nx+1,A+nx+2],[A,A+nx+2,A+1]]
        for z,sg in((.004,1),(-.004,-1)): g.put([(a,b,c+z) for a,b,c in P],[(0,0,sg)]*len(P),U,'YS',F if sg>0 else [v[::-1] for v in F],t,sw=np.array(S))
    return dict(kutu=[[-2.6,0,.1,.1],[2.6,0,.1,.1]])
def bayrak(g):   # ahşap direkte küçük bayrak
    g.cyl((0,-.5,0),(0,3.6,0),.035,.025,6,t=A1); nx,ny=(9,5) if g.L==0 else (3,1); P=[];U=[];F=[];S=[]
    for j in range(ny+1):
        for i in range(nx+1): P.append((.03+.95*i/nx,3.55-.63*j/ny,0)); U.append((.505+.49*i/nx,.005+.49*(1-j/ny))); S.append(.2+.8*i/nx if i else 0)
    for j in range(ny):
        for i in range(nx): A=j*(nx+1)+i; F+=[[A,A+nx+1,A+nx+2],[A,A+nx+2,A+1]]
    for z,sg in((.003,1),(-.003,-1)): g.put([(a,b,z) for a,b,c in P],[(0,0,sg)]*len(P),U,'YS',F if sg>0 else [v[::-1] for v in F],sw=np.array(S))
    return dict()
def balya(g): 
    n=20 if g.L==0 else 10; lathe(g,[(-.62,.001),(-.62,.6),(-.58,.68),(.58,.68),(.62,.6),(.62,.001)],'SM',(1,1,1),n,tr(0,.66,0)); return dict(r=.8)
def saman(g):   # direkli konik saman yığını
    g.cyl((0,0,0),(0,3.1,0),.05,.035,6,t=A2); lathe(g,[(0,1.35),(.35,1.5),(1.0,1.45),(1.7,1.12),(2.3,.62),(2.75,.12),(2.8,.001)],'SM',(1,.97,.92),18,rz(PI/2)); return dict(r=1.5)
def bahce(g):   # sebze tarhları
    for i in range(4):
        x=-2.1+i*1.4; n=8 if g.L==0 else 2
        lathe(g,[(-2.4,.001),(-2.3,.30),(2.3,.30),(2.4,.001)],'BY',(.13,.09,.06),8,tr(x,-.14,0)@ry(PI/2)@np.diag([1,1,1.25,1.]))
        for j in range(10 if g.L==0 else 5):
            z=-2.1+j*(4.2/(9 if g.L==0 else 4)); s=g.u(.75,1.15)
            if i%2==0:  # lahana: iç içe yapraklar
                for k in range(9 if g.L==0 else 4): a=k*2.4+j; r=(.06+.012*k)*s; e=.5+.10*k; P=[(0,.0),(-.09,.06),(0,.17),(.09,.06)]; g.quad(*[(x+math.cos(a)*(r+v*math.sin(e))-math.sin(a)*u*s,.17+v*math.cos(e)*s,z+math.sin(a)*(r+v*math.sin(e))+math.cos(a)*u*s) for u,v in((-.0,.0),(.12,.09),(0,.2),(-.12,.09))],'BY',(.20+.02*k,.36+.02*k,.17)); g.quad(*[(x+math.cos(a)*(r+v*math.sin(e))-math.sin(a)*u*s,.17+v*math.cos(e)*s,z+math.sin(a)*(r+v*math.sin(e))+math.cos(a)*u*s) for u,v in((-.12,.09),(0,.2),(.12,.09),(0,0))],'BY',(.16,.30,.13))
            else:       # sırıkta fasulye
                g.cyl((x,0,z),(x,1.5,z),.014,n=4,t=A1)
                for k in range(16 if g.L==0 else 5): a=k*2.4; y=.25+k*(1.15/(16 if g.L==0 else 5)); d=g.u(.05,.16); w=g.u(.06,.1); c,q=math.cos(a),math.sin(a); p=V(x+c*d,y,z+q*d); g.quad(p+V(-q*w,.0,c*w),p+V(c*w,-.05,q*w),p+V(q*w,.0,-c*w),p+V(-c*w,.05,-q*w),'BY',(.15,.29+g.u(0,.08),.09)); g.quad(p+V(-c*w,.05,-q*w),p+V(q*w,.0,-c*w),p+V(c*w,-.05,q*w),p+V(-q*w,.0,c*w),'BY',(.13,.25,.08))
    return dict()
def kovan(g):   # üç arı kovanı
    for i,t in enumerate(((.55,.68,.75),(.95,.90,.70),(.62,.72,.50))):
        with g.at(tr(-.8+i*.8,0,g.u(-.08,.08)),ry(g.u(-.12,.12))): [g.box((s*.17,.12,0),(.06,.24,.4),'RW',A2) for s in(-1,1)]; g.box((0,.42,0),(.46,.36,.5),'RW',t); g.box((0,.72,0),(.46,.2,.5),'RW',tuple(v*.95 for v in t)); g.box((0,.845,0),(.54,.05,.58),'SC',(1,.95,.9)); g.box((0,.27,.27),(.4,.02,.12),'RW',t); g.box((0,.30,.252),(.26,.03,.01),'BY',(.02,.02,.02))
    return dict(kutu=[[0,0,1.1,.32]])
def tomruk(g):
    for j,m in enumerate((5,4,3)):
        for i in range(m): r=.22*g.u(.85,1.08); g.cyl((-2+g.u(-.2,.2),.22+j*.39,(i-(m-1)/2)*.46),(2+g.u(-.2,.2),.22+j*.39,(i-(m-1)/2)*.46),r,r*.88,9 if g.L==0 else 5,t=(.62,.50,.40),uc='UC')
    return dict(kutu=[[0,0,2.1,1.15]])
def traktor(g):   # eski kırmızı traktör: arka 1.35 m, ön .72 m teker
    L=g.L; dm=(.12,.11,.10); lastik=(.045,.043,.04); jan=(.78,.70,.55)
    def teker(x,y,z,R,w,rj,s):
        m=tr(x,y,z); lathe(g,[(-w/2,rj),(-w/2,R*.93),(-w*.36,R),(w*.36,R),(w/2,R*.93),(w/2,rj)],'BY',lastik,28,m); lathe(g,[(s*w*.12,0),(s*w*.12,rj*.35),(s*w*.02,rj*.55),(s*w*.1,rj*.92),(s*w*.42,rj),(s*w*.42,rj*1.03)],'BY',jan,20,m); lathe(g,[(s*w*.12,.0),(s*w*.34,0),(s*w*.34,R*.12),(s*w*.12,R*.14)],'BY',dm,10,m)
        if L==0:
            n=22 if R>.5 else 16
            for i in range(n):
                for q in(-1,1):
                    if R>.5:
                        with g.at(m,rx((i+(q>0)*.5)/n*2*PI),tr(q*w*.22,R*1.0,0),ry(q*.72)): g.box((0,0,0),(w*.52,.075,.05),'BY',lastik)
                    elif q>0:
                        with g.at(m,rx(i/n*2*PI),tr(0,R,0)): g.box((0,0,0),(w*.8,.02,.05),'BY',lastik)
            for i in range(6): a=i/6*2*PI; g.cyl((x+s*w*.12,y+math.cos(a)*rj*.26,z+math.sin(a)*rj*.26),(x+s*w*.2,y+math.cos(a)*rj*.26,z+math.sin(a)*rj*.26),.018,n=6,k='BY',t=dm)
    for s in(-1,1): teker(s*.78,.68,-.62,.66,.36,.38,s); teker(s*.64,.37,1.35,.35,.17,.21,s)
    g.box((0,.68,-.55),(1.3,.26,.34),'BY',dm); g.box((0,.72,-.2),(.42,.46,1.1),'BY',(.16,.14,.13)); g.box((0,.74,.75),(.36,.50,.95),'BY',(.15,.13,.12)); g.box((0,.45,1.35),(1.1,.10,.12),'BY',dm); g.box((0,.58,1.32),(.2,.3,.22),'BY',dm)
    # kaput: yuvarlak sırtlı kesit
    S=[(-.27,.92),(-.29,1.1),(-.26,1.27),(-.17,1.36),(0,1.385),(.17,1.36),(.26,1.27),(.29,1.1),(.27,.92)]
    def kesit(z0,z1,k0=1,k1=1):
        for (a,b),(c,d) in zip(S,S[1:]): g.quad((a*k0,b,z0),(a*k1,b*1.-(1-k1)*.3,z1),(c*k1,d-(1-k1)*.3,z1),(c*k0,d,z0),'BY',KIR)
        for (a,b),(c,d) in zip(S,S[1:]): g.quad((c*k0,d,z0),(c*k1,d-(1-k1)*.3,z1),(a*k1,b-(1-k1)*.3,z1),(a*k0,b,z0),'BY',KIR)
    kesit(.16,1.42); kesit(1.42,1.55,1,.9)
    for (a,b),(c,d) in zip(S,S[1:]): g.quad((0,1.08,1.545),(c*.9,d-.03,1.545),(a*.9,b-.03,1.545),(0,1.08,1.545),'BY',(.10,.09,.085)); g.quad((0,1.08,.165),(a,b,.165),(c,d,.165),(0,1.08,.165),'BY',KIR)
    if L==0:
        for i in range(9): g.box((-.2+i*.05,1.12,1.555),(.014,.40,.015),'BY',(.62,.58,.5))
        for s in(-1,1):
            for i in range(7): g.box((s*.288,1.08,.45+i*.07),(.012,.16,.028),'BY',(.08,.05,.045))
            lathe(g,[(0,.0),(0,.085),(-.09,.075),(-.12,.03),(-.12,0)],'BY',(.5,.48,.45),14,tr(s*.36,1.02,1.5)@ry(PI/2)); lathe(g,[(-.004,0),(-.004,.075)],'BY',(.9,.88,.8),14,tr(s*.36,1.02,1.505)@ry(-PI/2)@ry(PI)@ry(PI))
    # çamurluk: kavisli sac
    for s in(-1,1):
        n=8 if L==0 else 4; A=[(-.95+ i/n*2.35) for i in range(n+1)]; R=.78
        for a,b in zip(A,A[1:]):
            p=lambda t,x:(x,.68+R*math.cos(t),-.62-R*math.sin(t)*-1*-1); x0,x1=s*.55,s*.98; q=[p(a,x0),p(b,x0),p(b,x1),p(a,x1)]
            g.quad(*q,'BY',KIR); g.quad(*q[::-1],'BY',tuple(v*.6 for v in KIR)); r=[p(a,x0),p(b,x0),(x0,.75,-.62),(x0,.75,-.62)]; g.quad(*r,'BY',KIR); g.quad(*r[::-1],'BY',KIR)
    g.box((0,.99,-.42),(.95,.06,.9),'BY',dm); g.box((0,1.12,-.62),(.30,.18,.24),'BY',dm)
    g.box((0,1.24,-.62),(.46,.08,.42),'BY',(.10,.085,.075)); 
    with g.at(tr(0,1.42,-.84),rx(-.2)): g.box((0,0,0),(.46,.34,.06),'BY',(.10,.085,.075))
    g.cyl((0,1.1,.12),(0,1.55,-.12),.025,n=7,k='BY',t=dm); n=14 if L==0 else 7
    with g.at(tr(0,1.56,-.13),rx(-.5)):
        for i in range(n): a,b=i/n*2*PI,(i+1)/n*2*PI; g.cyl((.2*math.cos(a),0,.2*math.sin(a)),(.2*math.cos(b),0,.2*math.sin(b)),.014,n=5 if L==0 else 3,k='BY',t=(.05,.05,.05),kap=False)
        for i in range(3): a=i/3*2*PI; g.cyl((0,-.02,0),(.2*math.cos(a),0,.2*math.sin(a)),.009,n=4,k='BY',t=dm)
    g.cyl((.16,1.3,.85),(.16,1.95,.85),.028,n=8,k='PS'); g.cyl((.16,1.45,.85),(.16,1.75,.85),.055,n=9,k='PS'); g.box((0,1.13,.12),(.5,.34,.08),'BY',tuple(v*.8 for v in KIR)); g.cyl((0,.5,-.95),(0,.5,-1.35),.035,n=6,k='BY',t=dm); g.box((0,.42,-1.2),(.7,.05,.08),'BY',dm)
    return dict(kutu=[[0,-.55,1.0,.75],[0,.85,.75,.95]])
def romork(g):  # tek dingilli ahşap römork, saman yüklü
    for s in(-1,1): lathe(g,[(-.09,.2),(-.09,.34),(-.06,.38),(.06,.38),(.09,.34),(.09,.2)],'BY',(.05,.047,.045),18,tr(s*.95,.38,-.1)); lathe(g,[(s*.03,0),(s*.02,.12),(s*.08,.2)],'BY',(.7,.62,.48),14,tr(s*.95,.38,-.1))
    g.box((0,.4,-.1),(1.8,.08,.08),'PS'); g.box((0,.62,0),(1.8,.10,3.0),'RW',A2)
    for s in(-1,1): [g.tahta((s*.9,.78+j*.2,0),(.035,.185,3.0),A1) for j in range(3)]; [g.box((s*.94,.95,z),(.06,.75,.08),'RW',A2) for z in(-1.4,0,1.4)]; [g.tahta((0,.78+j*.2,s*1.5),(1.8,.185,.035),A1) for j in range(3)]; g.cyl((s*.45,.58,1.5),(0,.5,2.7),.035,n=5,k='PS')
    g.cyl((0,.5,2.6),(0,0,2.6),.03,n=5,k='PS'); n=6; lathe(g,[(-1.42,.001),(-1.4,.75),(-.7,.95),(.5,.92),(1.38,.72),(1.42,.001)],'SM',(1,1,1),14,tr(0,1.0,0)@ry(PI/2)@np.diag([1,.75,1,1.]))
    return dict(kutu=[[0,0,1.0,1.6]])
ESYA=dict(kuyu=kuyu,arabacik=araba,cit=cit,cit2=cit2,odunluk=odunluk,kutukbalta=kutuk_balta,bank=bank,fener=fener,fici=varil,kumes=kumes,kopekev=kopekev,camasir=camasir,bayrak=bayrak,balya=balya,saman=saman,bahce=bahce,kovan=kovan,tomruk=tomruk,traktor=traktor,romork=romork)
