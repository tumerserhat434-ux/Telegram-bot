# Dağ köyü modelleme kiti: kütük/taş/tahta duvar, çatı, pencere, kapı, soba bacası... Dokular katmanlı (sampler2DArray), uv metre cinsinden.
# Oyun koordinatı: x yan, y yukarı, z ön. Evin kökü zemin kotunda; temel eğimli yer için aşağı uzar.
import numpy as np, math, random
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
PI=math.pi
# katman: (sıra, bir tekrarın metre boyu)
K=dict(YT=(0,2.),DT=(1,2.),GT=(2,1.5),KT=(3,2.),AT=(4,1.6),RW=(5,.9),TS=(6,2.2),TE=(7,2.4),TY=(8,2.2),HC=(9,2.4),KR=(10,1.9),KY=(11,2.6),SC=(12,2.),SV=(13,2.6),MT=(14,1.5),YB=(15,1.5),SM=(16,1.2),UC=(17,1.),CM=(18,1.),PS=(19,1.),BY=(20,1.),YS=(21,1.),BT=(22,2.4),BR=(23,1.),OL=(24,2.2),BP=(25,2.6),TG=(26,1.9),SI=(27,2.4),KL=(28,1.8),YZ=(29,1.),Y2=(30,1.))
def V(*a): return np.array(a,float)
def ry(a): c,s=math.cos(a),math.sin(a); m=np.eye(4); m[0,0]=c;m[0,2]=s;m[2,0]=-s;m[2,2]=c; return m
def rx(a): c,s=math.cos(a),math.sin(a); m=np.eye(4); m[1,1]=c;m[1,2]=-s;m[2,1]=s;m[2,2]=c; return m
def rz(a): c,s=math.cos(a),math.sin(a); m=np.eye(4); m[0,0]=c;m[0,1]=-s;m[1,0]=s;m[1,1]=c; return m
def tr(x,y,z): m=np.eye(4); m[:3,3]=(x,y,z); return m
class G:
    def __init__(s,L=0,seed=1): s.L=L; s.r=random.Random(seed); s.M=[np.eye(4)]; s.P=[];s.N=[];s.U=[];s.K=[];s.C=[];s.I=[]; s.n=0; s.gs=0; s.sz=set()
    def u(s,a,b): return s.r.uniform(a,b)
    def suz(s):
        g=s
        class C:
            def __enter__(c): g.gs+=1
            def __exit__(c,*a): g.gs-=1
        return C()
    # with g.at(matris): alt eleman yerleştirme
    def at(s,*m):
        g=s
        class C:
            def __enter__(c):
                q=g.M[-1]
                for k in m: q=q@k
                g.M.append(q)
            def __exit__(c,*a): g.M.pop()
        return C()
    def put(s,P,N,U,k,F,t=(1,1,1),sw=0,win=0):
        P=np.asarray(P,float); N=np.asarray(N,float); m=s.M[-1]; n=len(P); s.P.append(P@m[:3,:3].T+m[:3,3]); s.N.append(N@m[:3,:3].T); U=np.asarray(U,float); s.U.append(U if k=='CM' else U-np.floor(U.min(0))); s.K.append(np.tile([K[k][0],win,sw if np.isscalar(sw) else 0],(n,1)).astype(float))
        if not np.isscalar(sw): s.K[-1][:,2]=sw
        s.gs and s.sz.update(range(len(s.I),len(s.I)+len(F))); s.C.append(np.tile(t,(n,1))); s.I+= [[i+s.n for i in f] for f in F]; s.n+=n
    # dörtgen: a,b,c,d saat yönünün tersine; uv metre (a köşesinden b yönü = u)
    def quad(s,a,b,c,d,k,t=(1,1,1),o=None,uv=None,**q):
        a,b,c,d=map(lambda p:np.asarray(p,float),(a,b,c,d)); n=np.cross(b-a,d-a); l=np.linalg.norm(n)
        if l<1e-9: n=np.cross(c-b,d-b); l=np.linalg.norm(n) or 1
        n/=l; T=K[k][1]; o=o or (s.r.random(),s.r.random()); e=(b-a); w=np.linalg.norm(e) or 1; e/=w; f=np.cross(n,e)
        if uv is None: uv=[((p-a)@e/T+o[0],(p-a)@f/T+o[1]) for p in(a,b,c,d)]
        s.put([a,b,c,d],[n]*4,uv,k,[[0,1,2],[0,2,3]],t,**q)
    # kutu: damar uzun eksen boyunca (RW gibi dikey damarlı dokular için v uzun eksene yatar)
    def box(s,c,d,k='RW',t=(1,1,1),yuz='xXyYzZ',uc=None,don=None,**q):
        c=np.array(c,float);h=np.array(d,float)/2; T=K[k][1]; ax=int(np.argmax(h)); o=(s.r.random(),s.r.random())
        for i,y in enumerate('xXyYzZ'):
            if y not in yuz: continue
            e=i//2; g=1 if i%2 else -1; a,b=[(1,2),(2,0),(0,1)][e]
            if g<0: a,b=b,a
            U_=np.zeros(3);U_[a]=h[a];W=np.zeros(3);W[b]=h[b];n=np.zeros(3);n[e]=g; m=c+n*h[e]; P=[m-U_-W,m+U_-W,m+U_+W,m-U_+W]
            kk,tt=(uc,(1,1,1)) if (uc and e==ax) else (k,t)
            if kk=='UC': uv=[(.08,.08),(.92,.08),(.92,.92),(.08,.92)]
            elif k in('RW','PS','SM') and b!=ax and a==ax: uv=[(-(p@(W/h[b]))/T+o[0]+i*.13,(p@(U_/h[a]))/T+o[1]) for p in P]
            else: uv=[((p@(U_/h[a]))/T+o[0]+i*.13,(p@(W/h[b]))/T+o[1]) for p in P]
            s.put(P,[n]*4,uv,kk,[[0,1,2],[0,2,3]],tt,**q)
    # eğri boyunca/düz silindir
    def cyl(s,a,b,r0,r1=None,n=8,k='RW',t=(1,1,1),uc=None,seg=1,kap=True,yamuk=0,**q):
        a=np.array(a,float);b=np.array(b,float); r1=r0 if r1 is None else r1; d=b-a; L=np.linalg.norm(d); d/=L; x=np.cross(d,(0,1,0) if abs(d[1])<.9 else (1,0,0)); x/=np.linalg.norm(x); y=np.cross(d,x); T=K[k][1]; o=(s.r.random(),s.r.random()); P=[];N=[];U_=[];F=[]; tur=max(1,round(2*PI*r0/T)) if 2*PI*r0>T*.7 else 2*PI*r0/T
        for i in range(seg+1):
            f=i/seg; m=a+(b-a)*f+(x*s.u(-1,1)+y*s.u(-1,1))*yamuk*(1 if 0<i<seg else 0); R=r0+(r1-r0)*f
            for j in range(n+1): w=j/n*2*PI; v=x*math.cos(w)+y*math.sin(w); P.append(m+v*R); N.append(v+d*(r0-r1)/L); U_.append((o[0]+j/n*tur,o[1]+f*L/T))
        for i in range(seg):
            for j in range(n): A=i*(n+1)+j; F+=[[A,A+n+1,A+n+2],[A,A+n+2,A+1]]
        # yön denetimi
        p=[P[z] for z in F[0]]; 
        if np.dot(np.cross(p[1]-p[0],p[2]-p[0]),N[0])<0: F=[f[::-1] for f in F]
        s.put(P,N,U_,k,F,t,**q)
        if kap:
            for m,R,z in((a,r0,-1),(b,r1,1)):
                kk=uc or k; P=[m]+[m+(x*math.cos(j/n*2*PI)+y*math.sin(j/n*2*PI))*R for j in range(n)]; U_=[(.5,.5)]+[(.5+.47*math.cos(j/n*2*PI),.5+.47*math.sin(j/n*2*PI)) for j in range(n)] if kk=='UC' else [((p@x)/T,(p@y)/T) for p in P]; F=[[0,j+1,(j+1)%n+1] for j in range(n)]; p=[P[c] for c in F[0]]
                if np.dot(np.cross(p[1]-p[0],p[2]-p[0]),d*z)<0: F=[f[::-1] for f in F]
                s.put(P,[d*z]*len(P),U_,kk,F,t if kk!='UC' else (1,1,1),**q)
    # xy düzleminde duvar (yüzü +z), dikdörtgen boşluklarla; hücrelere bölünür (köşe gölgesi için)
    def duvar(s,x0,x1,y0,y1,k,bos=(),t=(1,1,1),z=0,c=.75,ust=None,**q):
        T=K[k][1]; o=(s.r.random(),s.r.random()); c=[c,1.6,9][s.L]
        def b(a,e,S): A=sorted({a,e,*[v for v in S if a<v<e]}); R=[]; [R.extend(np.linspace(p,r,max(1,math.ceil((r-p)/c))+1)[:-1]) for p,r in zip(A,A[1:])]; return R+[e]
        X=b(x0,x1,[v for w in bos for v in w[:2]]+([0] if ust else [])); Y=b(y0,y1,[v for w in bos for v in w[2:4]])
        for a,e in zip(X,X[1:]):
            for f,g in zip(Y,Y[1:]):
                mx,my=(a+e)/2,(f+g)/2
                if any(w[0]<mx<w[1] and w[2]<my<w[3] for w in bos): continue
                s.quad((a,f,z),(e,f,z),(e,g,z),(a,g,z),k,t,uv=[(p/T+o[0],r/T+o[1]) for p,r in((a,f),(e,f),(e,g),(a,g))],**q)
        if ust:  # üçgen alın: ust=(tepe yüksekliği, yarım genişlik)
            H,W=ust; f=lambda x:y1+H*(1-abs(x)/W)
            for a,e in zip(X,X[1:]): s.quad((a,y1,z),(e,y1,z),(e,f(e),z),(a,f(a),z),k,t,uv=[(p/T+o[0],r/T+o[1]) for p,r in((a,y1),(e,y1),(e,f(e)),(a,f(a)))],**q)
    # kütük duvar: tek tek kütükler, köşede dışarı taşar
    def kutukduvar(s,x0,x1,y0,y1,bos=(),z=0,r=.125,tas=.28,t=(1,1,1),kay=0):
        if s.L: 
            s.duvar(x0,x1,y0,y1,'YT',bos,tuple(v*.92 for v in t),z=z+r*.6); return
        s.duvar(x0,x1,y0,y1,'RW',bos,(.33,.30,.27),z=z-.02,c=1.3); y=y0+r+kay*r
        while y<y1-r*.2:
            A=[(x0-tas+s.u(-.04,.05),x1+tas+s.u(-.05,.04))]
            for w in bos:
                if w[2]-r*.5<y<w[3]+r*.5: A=[q for a,b in A for q in((a,min(b,w[0])),(max(a,w[1]),b)) if q[1]-q[0]>.08]
            for a,b in A: q=s.u(.82,1.12); s.cyl((a,y,z),(b,y,z),r*s.u(.96,1.07),r*s.u(.92,1.02),8,'RW',(t[0]*q,t[1]*q,t[2]*q*s.u(.95,1.03)),'UC',seg=max(1,round((b-a)/1.6)),yamuk=.012)
            y+=2*r*.97
    def tahta(s,c,d,t=(1,1,1),k='RW',e=.12,**q): b=s.u(1-e,1+e); s.box(c,d,k,tuple(v*b for v in t),**q)
    # pencere: duvar düzleminde (xy, +z); bos listesi için dikdörtgen döner
    def pencere(s,x,y,w,h,z=0,ren=(.75,.62,.5),kep=None,pan=(2,2),kir=False,der=.09,kapali=False,yan=.0):
        L=s.L; W=s.r.randint(1,250)
        if kapali:   # tahtayla çakılmış
            s.quad((x-w/2,y-h/2,z-.1),(x+w/2,y-h/2,z-.1),(x+w/2,y+h/2,z-.1),(x-w/2,y+h/2,z-.1),'BY',(.03,.028,.025))
            for i in range([4,2,0][L]):
                with s.at(tr(x+s.u(-.04,.04),y-h/2+h*(i+.5)/[4,2,1][L]+s.u(-.05,.05),z+.03),rz(s.u(-.14,.14))): s.tahta((0,0,0),(w+.25,.13,.025),(.62,.58,.54))
        else: s.quad((x-w/2,y-h/2,z-der),(x+w/2,y-h/2,z-der),(x+w/2,y+h/2,z-der),(x-w/2,y+h/2,z-der),'CM',uv=[(0,0),(w,0),(w,h),(0,h)],win=W,t=(min(1,w/2.55),min(1,h/2.55),.5))
        if L==2: return
        c=.09 if not L else .1
        for sx in(-1,1): s.box((x+sx*(w/2+c/2-.01),y,z-.02),(c,h+c*2,.13),'RW',ren)
        s.box((x,y+h/2+c/2-.01,z-.015),(w+.02,c,.14),'RW',ren); s.box((x,y-h/2-.03,z+.02),(w+.3,.06,.2),'RW',ren)
        if L: return
        for i in range(1,pan[0]): s.box((x-w/2+w*i/pan[0],y,z-der+.012),(.045 if i*2==pan[0] else .028,h,.035),'RW',ren)
        for i in range(1,pan[1]): s.box((x,y-h/2+h*i/pan[1],z-der+.012),(w,.028,.03),'RW',ren)
        for a,b,d in((0,-1,1),(0,1,1),(-1,0,0),(1,0,0)): s.box((x+a*(w/2-.02),y+b*(h/2-.02),z-der+.012),(w if d else .045,.045 if d else h,.035),'RW',ren)
        if kep:
            for sx in(-1,1):
                with s.at(tr(x+sx*(w/2+.10),y,z+.045),ry(sx*(PI*0+s.u(.05,.32))*-1)):
                    q=w/2
                    for i in range(3): s.tahta((sx*(q*(i+.5)/3),0,0),(q/3-.008,h+.06,.028),kep)
                    for b in(-.32,.32): s.box((sx*q/2,b*h,.025),(q*.94,.07,.022),'RW',tuple(v*.85 for v in kep))
    def kapi(s,x,y,w,h,z=0,ren=(.62,.46,.33),ces=(.75,.62,.5),acik=0,k='DT',cam=False):
        s.quad((x-w/2,y,z-.14),(x+w/2,y,z-.14),(x+w/2,y+h,z-.14),(x-w/2,y+h,z-.14),'BY',(.05,.045,.04))
        if s.L==2: s.box((x,y+h/2,z-.05),(w,h,.05),k,ren); return
        for sx in(-1,1): s.box((x+sx*(w/2+.045),y+h/2+.03,z-.02),(.11,h+.12,.16),'RW',ces)
        s.box((x,y+h+.05,z-.02),(w+.2,.11,.16),'RW',ces); s.box((x,y-.02,z+.03),(w+.12,.07,.26),'RW',ces)
        with s.at(tr(x-w/2,y,z-.05),ry(-acik)):
            s.box((w/2,h/2,0),(w-.02,h-.02,.05),k,ren)
            if s.L==0:
                for b in(.16,.5,.84): s.box((w/2,h*b,.034),(w-.12,.11,.024),'RW',tuple(v*.8 for v in ren))
                for b in(.2,.8): s.box((.17,h*b,.052),(.32,.035,.012),'BY',(.09,.085,.08))
                s.box((w-.12,h*.47,.05),(.035,.16,.012),'BY',(.1,.095,.09)); s.cyl((w-.12,h*.49,.055),(w-.12,h*.49,.10),.018,n=6,k='BY',t=(.14,.13,.12))
                if cam: s.quad((w*.28,h*.62,.031),(w*.72,h*.62,.031),(w*.72,h*.86,.031),(w*.28,h*.86,.031),'CM',uv=[(0,0),(w*.44,0),(w*.44,h*.24),(0,h*.24)],win=s.r.randint(1,250),t=(w*.44/2.55,h*.24/2.55,.5))
    # beşik çatı: sırt x boyunca. W: eğim yönünde yarım açıklık (saçaksız), H: tepe yüksekliği, y: duvar üstü
    def cati(s,x0,x1,W,H,y,k,t=(1,1,1),sacak=.55,yan=.45,kal=.07,cok=.05,delik=(),kiris=True,z=0,ah=(.62,.52,.43),sirt=None,on=0,arka=0):
        L=s.L; e=H/W; X0,X1=x0-yan,x1+yan; T=K[k][1]; c=[.8,2.2,99][L]; nx=max(1,math.ceil((X1-X0)/c)); ro=s.r.random()*6
        for sz in(1,-1):
            S=W+sacak+(on if sz>0 else arka); Ls=math.hypot(S,S*e); ny=max(1,math.ceil(Ls/c)); o=(s.r.random(),s.r.random()); n=V(0,1,sz*e)/math.hypot(1,e); P={}
            for i in range(nx+1):
                for j in range(ny+1):
                    x=X0+(X1-X0)*i/nx; f=j/ny; b=S*f; yy=y+H-b*e+kal/e*0; f1=(x-X0)/(X1-X0); d=-cok*math.sin(f1*PI)*(1-f*.5)-(cok*.6*math.sin(x*1.7+ro)*math.sin(b*1.9+ro) if L<2 else 0); P[i,j]=V(x,yy+d+.05,z+sz*b)
            for i in range(nx):
                for j in range(ny):
                    if (sz,i,j) in delik: continue
                    q=[P[i,j],P[i,j+1],P[i+1,j+1],P[i+1,j]]
                    if sz<0: q=q[::-1]
                    uv=[((p[0]*sz)/T+o[0],-(abs(p[2]-z)/S*Ls)/T+o[1]) for p in q]; s.quad(*[p+n*kal for p in q],k,t,uv=uv)
                    if L<2: s.quad(*[p for p in q[::-1]],'KT',tuple(v*.8 for v in ah))
            for i in range(nx):   # saçak kenarı
                a,b=P[i,ny],P[i+1,ny]; q=[a,b,b+n*kal,a+n*kal]; s.quad(*(q if sz>0 else [b,a,a+n*kal,b+n*kal]),'RW' if k in('HC',) else 'BY' if k=='SC' else k,tuple(v*.62 for v in t))
            for i,g in((0,-1),(nx,1)):  # alın tahtası
                for j in range(ny):
                    a,b=P[i,j]+V(g*.02,-.1,0),P[i,j+1]+V(g*.02,-.1,0); u_=V(0,.1,0)+n*(kal+.02); q=[a,b,b+u_,a+u_]; s.quad(*(q if sz*g>0 else q[::-1]),'RW',ah,uv=[(0+.02*i,abs(p[2])/.9) if m<2 else (.21+.02*i,abs(p[2])/.9) for m,p in enumerate(q if sz*g>0 else q[::-1])])
                    if L==0: w=V(-g*.035,0,0); q=[a+w,b+w,b+u_+w,a+u_+w]; s.quad(*(q[::-1] if sz*g>0 else q),'RW',ah)
            if kiris and L==0:
                m=max(2,round((X1-X0)/.85))
                for i in range(m+1):
                    x=X0+.12+(X1-X0-.24)*i/m; a=V(x,y+H-.12-(W-.25)*e,z+sz*(W-.25)); b=V(x,y+H-.12-(S-.06)*e,z+sz*(S-.06)); s.cyl(a+V(0,.03,0),b+V(0,.03,0),.052,n=5,t=ah,uc='UC')
        d=(X1-X0); m=[max(2,round(d/1.1)),2,1][L]
        for i in range(m):  # mahya
            a,b=X0+d*i/m,X0+d*(i+1)/m; f=(i+.5)/m; yy=y+H+.05+kal-cok*math.sin(f*PI)
            if k in('KR','KY'): s.cyl((a,yy+.0,z),(b+.05,yy+.012,z),.115,n=7 if L<2 else 4,k=k,t=tuple(v*.92 for v in t))
            else:
                for sz in(1,-1):
                    with s.at(tr((a+b)/2,yy+.03,z),rx(sz*math.atan(e))): s.box((0,0,sz*.11),(b-a,.03,.24),'RW' if k!='SC' else 'SC',t if k=='SC' else ah)
    def baca(s,x,z,w,d,y0,y1,k='TS',t=(1,1,1),boru=False,sap=True):
        s0=s; n=[4,2,1][s.L]
        for i in range(n):
            a,b=y0+(y1-y0)*i/n,y0+(y1-y0)*(i+1)/n; c=1+.02*math.sin(i*2.1); s.box((x,(a+b)/2,z),(w*c,b-a,d*c),k,t,yuz='xXzZ')
        s.box((x,y1+.05,z),(w+.16,.11,d+.16),k,tuple(v*.9 for v in t))
        if s.L<2 and sap:
            for a in(-1,1):
                for b in(-1,1): s.box((x+a*w*.36,y1+.2,z+b*d*.36),(.13,.2,.13),k,t)
            s.box((x,y1+.33,z),(w+.12,.07,d+.12),k,tuple(v*.8 for v in t)); s.box((x,y1+.115,z),(w*.55,.02,d*.55),'BY',(.02,.02,.02))
    def soba(s,x,y,z,h=1.2,r=.075): s.cyl((x,y,z),(x,y+h,z),r,n=10 if s.L==0 else 5,k='BY',t=(.2,.17,.15)); s.L<2 and s.cyl((x,y+h+.05,z),(x,y+h+.16,z),r*1.9,.02,n=10 if s.L==0 else 5,k='BY',t=(.22,.18,.15))
    def korkuluk(s,a,b,y,h=.92,t=(.7,.6,.5),cap=False,ara=.13):
        a=V(*a);b=V(*b);d=b-a;L=math.hypot(*d); an=math.atan2(-d[1],d[0])
        with s.at(tr(a[0],y,a[1]),ry(an)):
            s.box((L/2,h,0),(L,.07,.1),'RW',t); s.box((L/2,.12,0),(L,.06,.06),'RW',t)
            if s.L==2: return
            if cap:
                n=max(1,round(L/1.3))
                for i in range(n): p=L/n; [s.cyl((i*p+.04,.14 if q else h-.04,.0),((i+1)*p-.04,h-.04 if q else .14,.0),.03,n=5,t=t) for q in(0,1)]
            elif s.L==0:
                n=max(1,round(L/ara)); [s.tahta((L*(i+.5)/n,h/2+.06,0),(.055,h-.16,.028),t) for i in range(n)]
    def merdiven(s,x,z,w,y,n=None,k='RW',t=(.7,.6,.5),yon=1):
        n=n or max(1,round(y/.19)); 
        for i in range(n): h=y*(n-i)/(n+0.0)-y/n*0; s.tahta((x,h-y/n+.0-.02+0*y,z+yon*(i+.5)*.29),(w,.05,.31),t) if k=='RW' else s.box((x,(h-y/n)/2-.3,z+yon*(i+.5)*.3),(w,h-y/n+.6,.32),k,t)
        if k=='RW' and s.L<2:
            for sx in(-1,1):
                with s.at(tr(x+sx*(w/2-.05),y/2-.1,z+yon*n*.145),rx(yon*math.atan2(y,n*.29))): s.box((0,0,0),(.06,.18,math.hypot(y,n*.29)),'RW',tuple(v*.85 for v in t))
    # taş temel: hafif eğri kaba taş kuşak
    def temel(s,x0,x1,z0,z1,y,k='TS',t=(1,1,1),dip=-2.4,tas=.06):
        x0-=tas;x1+=tas;z0-=tas;z1+=tas
        for a,w,m in((0,(x1-x0),tr((x0+x1)/2,0,z1)),(PI,(x1-x0),tr((x0+x1)/2,0,z0)),(PI/2,(z1-z0),tr(x1,0,(z0+z1)/2)),(-PI/2,(z1-z0),tr(x0,0,(z0+z1)/2))):
            with s.at(m,ry(a)): s.duvar(-w/2,w/2,dip,0,k,t=t,c=1.4); s.duvar(-w/2,w/2,0,y,k,t=t)
        s.quad((x0,y,z1),(x1,y,z1),(x1,y,z0),(x0,y,z0),k,tuple(v*.8 for v in t))
    # dört duvar: f(yüz, genişlik) -> her yüz için çizim; yüz 0 ön(+z) 1 sağ(+x) 2 arka 3 sol
    def yuzler(s,x0,x1,z0,z1,f):
        for i,(a,w,m) in enumerate(((0,x1-x0,tr((x0+x1)/2,0,z1)),(PI/2,z1-z0,tr(x1,0,(z0+z1)/2)),(PI,x1-x0,tr((x0+x1)/2,0,z0)),(-PI/2,z1-z0,tr(x0,0,(z0+z1)/2)))):
            with s.at(m,ry(a)): f(i,w)
    def odun(s,L,n,m,x=0,y=0,z=0,r=.075,boy=.42,t=(1,1,1)):   # istif: n sıra m kat
        if s.L: s.box((x,y+m*r*.88,z),(L,m*r*1.76,boy),'UC',(.8,.75,.7)); return
        n=int(L/(2*r))
        for j in range(m):
            for i in range(n-(j%2)):
                q=s.u(.8,1.15); R=r*s.u(.82,1.05); a=x-L/2+r+(j%2)*r+i*2*r; Y=y+r+j*r*1.74; d=s.u(-.04,.04); s.cyl((a,Y,z-boy/2+d),(a,Y,z+boy/2+d),R,n=6,t=tuple(v*q for v in t),uc='UC')
    # ---- çıktı: köşeleri birleştir, ortam gölgesi hesapla
    def bitir(s,yer=True,isin=40,uzak=2.6,ek=None):   # ek: yalnız gölge düşüren komşu parçalar
        P=np.concatenate(s.P);N=np.concatenate(s.N);U=np.concatenate(s.U);Kk=np.concatenate(s.K);C=np.concatenate(s.C);I=np.array(s.I,int); N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
        tri=[tuple(map(int,f)) for i,f in enumerate(I) if i not in s.sz]; pv=[tuple(p) for p in P]
        if yer: b=len(pv); pv+=[(-30,0,-30),(30,0,-30),(30,0,30),(-30,0,30)]; tri+=[(b,b+2,b+1),(b,b+3,b+2)]
        for e in ek or (): b=len(pv); pv+=[tuple(p) for p in np.concatenate(e.P)]; tri+=[tuple(int(j)+b for j in f) for f in e.I]
        B=BVHTree.FromPolygons(pv,tri); ao=np.ones(len(P)); D=[]
        for i in range(isin): u=(i+.5)/isin; f=i*2.399963; r_=math.sqrt(u); D.append((r_*math.cos(f),r_*math.sin(f),math.sqrt(1-u)))
        D=np.array(D); on={}; ky=[(*a,*b) for a,b in zip(np.round(P,2).tolist(),np.round(N,1).tolist())]
        # köşe başka bir parçanın içinde kalmasın: ölçüm noktası aynı yüzdeki üçgenlerin ortasına doğru biraz çekilir
        kay={}; M_=P[I].mean(1)
        for f,m in zip(I,M_):
            for i in f: e=kay.setdefault(ky[i],[np.zeros(3),0]); e[0]+=m-P[i]; e[1]+=1
        def kaydir(i): e=kay.get(ky[i]); v=e[0]/e[1] if e else np.zeros(3); l=np.linalg.norm(v); return P[i]+v*min(.3,.22/max(l,1e-6))
        for i in range(len(P)):
            key=ky[i]
            if key in on: ao[i]=on[key]; continue
            n=N[i]; x=np.cross(n,(0,1,0) if abs(n[1])<.9 else (1,0,0)); x/=np.linalg.norm(x); y=np.cross(n,x); o=Vector(kaydir(i)+n*.03); W=D@np.array([x,y,n]); h=0.
            if P[i][1]<-.05 and yer: ao[i]=on[key]=.6; continue
            for d in W:
                q=B.ray_cast(o,Vector(d),uzak)
                if q[0] is not None: h+=1-.55*q[3]/uzak
            ao[i]=on[key]=max(0,1-h/isin)**1.15
        return dict(P=P.astype('f4'),N=N.astype('f4'),U=U.astype('f4'),K=Kk.astype('f4'),C=np.clip(C,0,1.25).astype('f4'),A=ao.astype('f4'),I=I.astype('u4'))
