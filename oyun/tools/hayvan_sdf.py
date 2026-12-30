# Hayvan modelleme: anatomik ölçülerden (kesit istasyonları) işaretli uzaklık alanı -> üçgen örgü -> UV -> kürk dokusu + iskelet + yürüme/otlama/koşma klipleri
# Eksenler: x sol, y yukarı, z ileri (metre)
import numpy as np, math
from scipy.ndimage import map_coordinates, gaussian_filter
PI=math.pi
def tablo(P,n=6):   # Catmull-Rom ile sıklaştır
    P=np.array(P,float); 
    if len(P)<3: return P
    Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); o=[]
    for i in range(1,len(Q)-2):
        for j in range(n):
            t=j/n; a,b,c,d=Q[i-1:i+3]; o.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    o.append(P[-1]); o=np.array(o); o[:,3:]=np.maximum(o[:,3:],P[:,3:].min()*.6); return o
class Parca:   # P: [x,y,z, yanal yarıçap, dik yarıçap]; k birleşme yumuşaklığı; r renk
    def __init__(s,P,k=.05,r=0,n=6,us=2.): s.P=tablo(P,n); s.k=k; s.r=r; s.us=us
    def d(s,X):
        b=np.full(len(X),1e9); 
        for a,c in zip(s.P,s.P[1:]):
            v=c[:3]-a[:3]; L=v@v+1e-12; t=np.clip(((X-a[:3])@v)/L,0,1); q=X-(a[:3]+t[:,None]*v); rw=a[3]+(c[3]-a[3])*t; rh=a[4]+(c[4]-a[4])*t
            w=np.array([1,0,0.]); f=v/math.sqrt(L); w=w-f*(w@f); 
            if np.linalg.norm(w)<.2: w=np.array([0,0,1.])-f*f[2]
            w/=np.linalg.norm(w); u=np.cross(f,w); qx=np.abs(q@w); qy=np.abs(q@u); qf=np.abs(q@f)
            m=np.minimum(rw,rh); e=((qx/rw)**s.us+(qy/rh)**s.us+(qf/m)**s.us)**(1/s.us); b=np.minimum(b,(e-1)*m)
        return b
def ay(P): return [[-p[0],*p[1:]] for p in P]
def birles(X,parts):
    D=None; R=np.zeros(len(X),int); best=np.full(len(X),1e9)
    for p in parts:
        lo=p.P[:,:3].min(0)-p.P[:,3:].max()-.12*max(1,p.k*8); hi=p.P[:,:3].max(0)+p.P[:,3:].max()+.12*max(1,p.k*8); m=np.all((X>lo)&(X<hi),1); d=np.full(len(X),.5); d[m]=p.d(X[m])
        R[d<best]=p.r; best=np.minimum(best,d)
        if D is None: D=d
        else: k=p.k; h=np.clip(.5+.5*(D-d)/k,0,1); D=D*(1-h)+d*h-k*h*(1-h)
    return D,R
_N=np.random.default_rng(5).random((48,48,48)); _N=gaussian_filter(_N,.8,mode='wrap'); _N=(_N-_N.min())/(_N.max()-_N.min())
def nz(X,f): return map_coordinates(_N,((X*f)%48).T,order=1,mode='grid-wrap')
def mesh(parts,h,pad,disp=None):
    from skimage.measure import marching_cubes
    A=np.vstack([p.P for p in parts]); r=A[:,3:].max(1,keepdims=True); lo=(A[:,:3]-r).min(0)-pad; hi=(A[:,:3]+r).max(0)+pad; n=np.ceil((hi-lo)/h).astype(int)+1; g=[lo[i]+h*np.arange(n[i]) for i in range(3)]
    X=np.stack(np.meshgrid(*g,indexing='ij'),-1).reshape(-1,3); D=np.concatenate([birles(c,parts)[0]-(disp(c) if disp else 0) for c in np.array_split(X,8)]).reshape(n)
    v,f,_,_=marching_cubes(D,0,spacing=(h,)*3); return v+lo,f[:,::-1]
def seyrelt(v,f,hedef):
    import bpy
    me=bpy.data.meshes.new('m'); me.from_pydata(v.tolist(),[],f.tolist()); o=bpy.data.objects.new('m',me); bpy.context.scene.collection.objects.link(o); m=o.modifiers.new('d','DECIMATE'); m.ratio=min(1,hedef/len(f)); m.use_symmetry=False
    dg=bpy.context.evaluated_depsgraph_get(); e=o.evaluated_get(dg).to_mesh(); e.calc_loop_triangles(); V=np.array([x.co[:] for x in e.vertices]); F=np.array([t.vertices[:] for t in e.loop_triangles]); bpy.data.objects.remove(o); return V,F
def normaller(v,f):
    n=np.zeros_like(v); a=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); [np.add.at(n,f[:,i],a) for i in range(3)]; return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
def sdfN(parts,X,e): 
    g=np.stack([birles(X+d,parts)[0]-birles(X-d,parts)[0] for d in np.eye(3)*e],1); return g/np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-9)
def doku(parts,v,f,N,renk,disp=None,sz=1024,olc=1.):
    import xatlas
    vm,fi,uv=xatlas.parametrize(v.astype('f4'),f.astype('u4')); V=v[vm]; F=fi; NN=N[vm]; im=np.zeros((sz,sz,3)); wt=np.zeros((sz,sz)); 
    # üçgenleri tara
    for t in F:
        a,b,c=uv[t]*(sz-1); x0,y0=np.floor(np.minimum(np.minimum(a,b),c)-1.5).astype(int); x1,y1=np.ceil(np.maximum(np.maximum(a,b),c)+1.5).astype(int); x0=max(x0,0);y0=max(y0,0);x1=min(x1,sz-1);y1=min(y1,sz-1)
        yy,xx=np.mgrid[y0:y1+1,x0:x1+1]; d=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(d)<1e-9: continue
        l0=((b[1]-c[1])*(xx-c[0])+(c[0]-b[0])*(yy-c[1]))/d; l1=((c[1]-a[1])*(xx-c[0])+(a[0]-c[0])*(yy-c[1]))/d; l2=1-l0-l1; q=np.minimum(np.minimum(l0,l1),l2); T=max(1e-6,1.6/ (math.sqrt(abs(d))+1e-6)); m=(q>-T)&((wt[y0:y1+1,x0:x1+1]==0)|(q>=0))
        if not m.any(): continue
        P=l0[m][:,None]*V[t[0]]+l1[m][:,None]*V[t[1]]+l2[m][:,None]*V[t[2]]; im[yy[m],xx[m]]=P; wt[yy[m],xx[m]]=1
    I=np.argwhere(wt>0); X=im[I[:,0],I[:,1]]; o=np.zeros((sz,sz,3)); 
    for ch in np.array_split(np.arange(len(I)),12):
        x=X[ch]; d,R=birles(x,parts); n=sdfN(parts,x,.006*olc); 
        ao=np.ones(len(x)); 
        for s,w in((.03,.9),(.07,.7),(.14,.5)): ao-=w*np.clip(s*olc-birles(x+n*s*olc,parts)[0],0,None)/(s*olc)*.45
        c=renk(x,n,R); c=c*np.clip(ao,.35,1)[:,None]; o[I[ch,0],I[ch,1]]=c
    # kenar taşması
    w=wt.copy()
    for _ in range(6):
        W=np.zeros_like(w); O=np.zeros_like(o)
        for dx,dy in((1,0),(-1,0),(0,1),(0,-1)): W+=np.roll(w,(dy,dx),(0,1)); O+=np.roll(o*w[...,None],(dy,dx),(0,1))
        m=(w==0)&(W>0); o[m]=O[m]/W[m][:,None]; w[m]=1
    o[w==0]=o[wt>0].mean(0); return V,F,NN,np.stack([uv[:,0],uv[:,1]],1),np.clip(o,0,1)
# --- iskelet: {ad:(ebeveyn, başlangıç, bitiş)}; klip: kare -> {ad: (rx,ry,rz) ya da (rx,ry,rz,dx,dy,dz,olcek)}
def rot(r):
    x,y,z=r; cx,sx,cy,sy,cz,sz=math.cos(x),math.sin(x),math.cos(y),math.sin(y),math.cos(z),math.sin(z)
    return np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])@np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])
def poz(B,q):
    M={}
    for n,(p,a,b) in B.items():
        r=q.get(n,(0,0,0)); m=np.eye(4); s=r[6] if len(r)>6 else 1; R=rot(r[:3])*s; a=np.array(a,float); m[:3,:3]=R; m[:3,3]=a-R@a+(np.array(r[3:6]) if len(r)>3 else 0); M[n]=(M[p] if p else np.eye(4))@m
    return np.array([M[n] for n in B])
def agirlik(V,B,sig,yan=1):
    D=[]
    for n,(p,a,b) in B.items():
        a,b=np.array(a,float),np.array(b,float); v=b-a; t=np.clip(((V-a)@v)/(v@v+1e-9),0,1); d=np.linalg.norm(V-(a+t[:,None]*v),axis=1)
        if yan and abs(a[0])>.02*yan: d=d+np.where(V[:,0]*a[0]<0,1.,0)      # sağ/sol karışmasın
        D.append(d/sig.get(n,1.))
    D=np.array(D).T; D-=D.min(1,keepdims=True)*.85; s=sig['_']; w=np.exp(-(D/s)**2); i=np.argsort(-w,1)[:,:4]; ww=np.take_along_axis(w,i,1); return i,ww/ww.sum(1,keepdims=True)
S=math.sin
# ---- dört ayaklı: ortak iskelet ve klipler
def iskelet(o):
    B={'kok':(None,o['kalca'],o['bel']),'on':('kok',o['bel'],o['omuz']),'boyun':('on',o['b0'],o['b1']),'boyun2':('boyun',o['b1'],o['b2']),'bas':('boyun2',o['b2'],o['bu'])}
    for s,t in((1,'L'),(-1,'R')):
        m=lambda p:(p[0]*s,p[1],p[2]); f=[m(p) for p in o['on_b']]; h=[m(p) for p in o['ar_b']]
        for i,k in enumerate('ABC'): B['F'+k+t]=(('on','FA'+t,'FB'+t)[i],f[i],f[i+1]); B['H'+k+t]=(('kok','HA'+t,'HB'+t)[i],h[i],h[i+1])
        B['kul'+t]=('bas',m(o['kul'][0]),m(o['kul'][1]))
    q=o['kuy']; B['ku1']=('kok',q[0],q[1]); B['ku2']=('ku1',q[1],q[2]); return B
def klipler(o):
    g=o.get('hiz',1.); eg=o['egil']; K={}
    def dur(t,T,bak=0,yem=0):
        u=2*PI*t; q={}; e=yem; nf=.03*S(u*9)*e
        q['on']=(.010*S(u*3),0,0); q['boyun']=(eg[0]*e+.03*S(u*2)*(1-e),bak*.45*S(u)+.10*e*S(u*2),0); q['boyun2']=(eg[1]*e+.02*S(u*2+1),bak*.35*S(u),0); q['bas']=(eg[2]*e+nf+.03*S(u*2+2)*(1-e),bak*.30*S(u),.05*S(u*2)*bak)
        for s,t_ in((1,'L'),(-1,'R')): fl=max(0,S(u*3+s*1.1))**14; q['kul'+t_]=(0,s*(.35*fl),s*(-.25*fl+.06*S(u*2)))
        q['ku1']=(.05,.0,.22*S(u*2)+.16*S(u*5)); q['ku2']=(.0,0,.30*S(u*2-.7)+.2*S(u*5-.7))
        if yem: q['kok']=(eg[3] if len(eg)>3 else 0,0,0)
        return q
    def yuru(t,A,kn,bob,fz,egb=0.,kos=0):
        u=2*PI*t; q={'kok':(bob*.6*S(2*u+.6)*(1.6 if kos else .5),0,.02*S(u),0,bob*.12*S(2*u)*o['boy'],0),'on':(bob*.4*S(2*u+1.5),0,0),'boyun':(egb+.05*S(2*u),0,0),'boyun2':(-.03*S(2*u+.8)+egb*.3,0,0),'bas':(-egb*.8+.04*S(2*u+1.5),0,0),'ku1':(-.35 if kos else .06,0,.14*S(u)),'ku2':(-.2 if kos else 0,0,.2*S(u-.8)),'kulL':(0,.1*S(2*u),0),'kulR':(0,-.1*S(2*u),0)}
        for n,f in fz.items():
            w=u+2*PI*f; sw=S(w); lift=max(0,math.cos(w))   # öne giderken diz bükülür
            if n[0]=='F': q['FA'+n[1]]=(-A*sw,0,0); q['FB'+n[1]]=(kn*lift,0,0); q['FC'+n[1]]=(kn*.8*lift-.10*sw,0,0)
            else: q['HA'+n[1]]=(-A*.9*sw+.04,0,0); q['HB'+n[1]]=(kn*.55*lift,0,0); q['HC'+n[1]]=(-kn*.35*lift+.12*sw,0,0)
        return q
    K['dur']=(60,12,[dur(i/60,60) for i in range(60)]); K['bak']=(60,12,[dur(i/60,60,1) for i in range(60)]); K['ye']=(60,12,[dur(i/60,60,0,1) for i in range(60)])
    K['yuru']=(24,24*g,[yuru(i/24,o['adim'],.75,.05,{'HL':0,'FL':.25,'HR':.5,'FR':.75}) for i in range(24)]); K['kos']=(14,24*g,[yuru(i/14,o['kosu'],1.25,.16,o.get('fz',{'HL':0,'FR':.05,'HR':.5,'FL':.55}),.12,1) for i in range(14)])
    return K
def mix(a,b,t): return a*(1-t[:,None])+np.array(b)*t[:,None]
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def kurk(X,n,R,f=(260,60),g=.25):   # tüy yönünde uzamış gürültü (yaklaşık: aşağı/geri)
    a=nz(X*np.array([1.,.35,.35]),f[0]); b=nz(X*np.array([1.,.5,.5])+3,f[1]); return 1+g*(a-.5)*1.5+g*(b-.5)
def goz(c,X,p,r,ak=None):
    for s in(1,-1):
        d=np.linalg.norm(X-np.array([p[0]*s,p[1],p[2]]),axis=1); m=1-ss(r*.9,r*1.15,d); c=mix(c,(.012,.010,.008),m); k=np.linalg.norm(X-np.array([p[0]*s+.15*r*s,p[1]+r*.45,p[2]+r*.25]),axis=1); c=mix(c,(.75,.78,.8),(1-ss(r*.18,r*.4,k))*m)
        if ak: h=(1-ss(r*1.2,r*1.9,d))*(1-m); c=mix(c,ak,h*.8)
    return c
def inek():
    f=[(.165,1.02,.50,.115,.17),(.17,.74,.45,.080,.105),(.155,.43,.49,.052,.060),(.150,.30,.49,.034,.040),(.150,.145,.495,.036,.042),(.150,.10,.51,.043,.048),(.150,.035,.545,.052,.062)]
    h=[(.15,1.06,-.74,.13,.24),(.185,.80,-.56,.10,.17),(.170,.62,-.72,.062,.085),(.155,.49,-.86,.045,.062),(.150,.34,-.83,.034,.043),(.150,.145,-.79,.036,.043),(.150,.10,-.78,.043,.048),(.150,.035,-.75,.052,.062)]
    P=[Parca([(0,1.17,-1.05,.10,.13),(0,1.12,-.95,.19,.26),(0,1.08,-.76,.265,.315),(0,1.03,-.5,.29,.345),(0,.985,-.2,.335,.385),(0,.965,.1,.33,.395),(0,.99,.35,.285,.37),(0,1.02,.55,.235,.34),(0,1.06,.76,.165,.27),(0,1.08,.88,.10,.17)],.05),
       Parca([(0,1.10,.60,.15,.30),(0,1.18,.82,.115,.23),(0,1.30,1.03,.092,.165),(0,1.38,1.14,.085,.13)],.08),
       Parca([(0,1.415,1.12,.105,.115),(0,1.385,1.22,.115,.125),(0,1.32,1.33,.088,.108),(0,1.25,1.44,.068,.090),(0,1.20,1.53,.074,.085),(0,1.18,1.565,.062,.070)],.045,1),
       Parca([(0,.93,.70,.03,.10),(0,.98,.86,.025,.13),(0,1.08,1.0,.018,.10)],.08), Parca([(0,.66,-.52,.13,.09),(0,.65,-.40,.12,.08)],.05,3),
       Parca([(0,1.33,-1.03,.035,.035),(0,1.18,-1.14,.026,.026),(0,.85,-1.15,.018,.018),(0,.62,-1.13,.02,.02),(0,.50,-1.12,.045,.045),(0,.38,-1.12,.02,.02)],.03,4)]
    for s in(1,-1):
        m=lambda L:[(s*a,*r) for a,*r in L]; P+=[Parca(m(f),.07,2,4),Parca(m(h),.09,2,4),Parca(m([(.10,1.445,1.10,.03,.02),(.19,1.44,1.09,.018,.062),(.27,1.41,1.075,.014,.055),(.32,1.385,1.065,.008,.02)]),.02,5),Parca(m([(.075,1.50,1.115,.030,.030),(.15,1.545,1.12,.026,.026),(.205,1.60,1.15,.018,.018),(.205,1.665,1.18,.007,.007)]),.012,6),Parca(m([(.13,1.33,-.62,.05,.035),(.15,1.31,-.60,.045,.03)]),.06),Parca(m([(.095,1.395,1.235,.026,.022),(.10,1.39,1.25,.022,.02)]),.02,1)]
    def renk(X,n,R):
        y=X[:,1]; c=np.tile([.36,.215,.125],(len(X),1)); c=mix(c,(.16,.095,.06),ss(.75,.35,y)*.75); c=mix(c,(.17,.10,.065),ss(.75,1.0,X[:,2])*.55); c=mix(c,(.50,.36,.24),ss(-.5,-.95,n[:,1])*.7*(y>.5)); c=mix(c,(.52,.40,.29),ss(1.33,1.29,y)*(1-ss(1.49,1.53,X[:,2]))*ss(1.36,1.45,X[:,2])*.8); c=mix(c,(.045,.032,.028),ss(1.505,1.54,X[:,2])); c*=(.82+.36*nz(X,9))[:,None]; c*=kurk(X,n,R,g=.28)[:,None]
        c=np.where((R==6)[:,None],(.62,.54,.40)*(1-.75*ss(1.60,1.67,y))[:,None],c); c=np.where((R==3)[:,None],(.52,.34,.28),c); c=mix(c,(.05,.035,.03),(R==4)*ss(.62,.52,y)); c=mix(c,(.05,.04,.035),(R==2)*ss(.085,.06,y)); c=mix(c,(.30,.17,.13),(R==5)*ss(.2,.7,n[:,2])*.6); return goz(c,X,(.117,1.40,1.245),.024,(.10,.06,.04))
    o=dict(kalca=(0,1.15,-.75),bel=(0,1.1,-.15),omuz=(0,1.1,.5),b0=(0,1.15,.62),b1=(0,1.25,.95),b2=(0,1.42,1.12),bu=(0,1.2,1.54),on_b=[(.165,1.0,.50),(.165,.72,.45),(.15,.42,.49),(.15,.04,.53)],ar_b=[(.16,1.08,-.72),(.19,.78,-.55),(.155,.49,-.86),(.15,.04,-.76)],kul=[(.10,1.445,1.10),(.31,1.39,1.07)],kuy=[(0,1.33,-1.03),(0,.95,-1.15),(0,.40,-1.12)],egil=(.92,.55,-.30,.03),adim=.34,kosu=.52,boy=1.35,hiz=.75)
    return P,.0135,3600,renk,o,.085,None,1.
def koyun():
    k=.52; f=[(.10,.47,.20,.07,.10),(.10,.36,.18,.050,.065),(.085,.23,.20,.028,.032),(.08,.10,.20,.019,.022),(.08,.055,.205,.023,.026),(.08,.018,.225,.028,.034)]
    h=[(.095,.48,-.30,.085,.12),(.11,.37,-.24,.06,.08),(.095,.26,-.36,.030,.040),(.085,.17,-.35,.020,.024),(.08,.055,-.325,.023,.026),(.08,.018,-.31,.028,.034)]
    P=[Parca([(0,.53,-.44,.10,.10),(0,.52,-.38,.155,.165),(0,.51,-.24,.185,.195),(0,.50,-.05,.195,.205),(0,.505,.12,.18,.195),(0,.53,.26,.145,.17),(0,.55,.34,.09,.12)],.04),Parca([(0,.56,.26,.10,.13),(0,.64,.37,.080,.105),(0,.72,.45,.068,.085)],.06),Parca([(0,.765,.445,.055,.060),(0,.745,.50,.056,.062),(0,.705,.565,.042,.050),(0,.665,.62,.031,.038),(0,.65,.64,.026,.028)],.02,1),Parca([(0,.80,.43,.05,.04),(0,.79,.46,.045,.035)],.03),Parca([(0,.60,-.44,.03,.03),(0,.50,-.48,.032,.03),(0,.38,-.48,.02,.02)],.03)]
    for s in(1,-1):
        m=lambda L:[(s*a,*r) for a,*r in L]; P+=[Parca(m(f),.045,2,4),Parca(m(h),.05,2,4),Parca(m([(.048,.775,.44,.012,.012),(.095,.765,.435,.008,.028),(.145,.73,.43,.006,.022),(.165,.71,.428,.004,.008)]),.01,5),Parca(m([(.045,.755,.505,.012,.010),(.049,.752,.512,.010,.009)]),.01,1)]
    def yun(X): d,R=birles(X,P); m=((R==0)&(X[:,1]>.30)).astype(float); return m*((nz(X,38)-.5)*.034+(nz(X+1,85)-.5)*.018+.010)
    def renk(X,n,R):
        c=np.tile([.60,.55,.46],(len(X),1)); w=nz(X,38)*.6+nz(X+1,85)*.4; c*=(.55+.75*w)[:,None]; c*=(.86+.28*nz(X,150))[:,None]; c=mix(c,(.30,.235,.16),ss(.42,.30,X[:,1])*.6); z=np.isin(R,(1,2,5)); b=np.tile([.060,.050,.045],(len(X),1))*kurk(X,n,R,(500,120),.35)[:,None]; y=X[:,1]; bz=np.where(R==2,ss(.40,.31,y+.05*nz(X,60)),z.astype(float)); c=mix(c,(0,0,0),bz)+b*bz[:,None]; return goz(c,X,(.052,.757,.510),.0125,(.13,.11,.09))
    o=dict(kalca=(0,.55,-.32),bel=(0,.55,-.05),omuz=(0,.55,.2),b0=(0,.56,.26),b1=(0,.65,.38),b2=(0,.765,.45),bu=(0,.66,.63),on_b=[(.10,.47,.20),(.10,.35,.18),(.085,.22,.20),(.08,.02,.22)],ar_b=[(.095,.5,-.30),(.11,.36,-.24),(.09,.255,-.36),(.08,.02,-.315)],kul=[(.05,.775,.44),(.16,.715,.43)],kuy=[(0,.58,-.45),(0,.49,-.48),(0,.38,-.48)],egil=(1.0,.50,-.35,.04),adim=.42,kosu=.62,boy=.68,hiz=1.05)
    return P,.0075,3000,renk,o,.045,yun,.5
def kopek():   # çoban köpeği
    f=[(.10,.56,.24,.055,.095),(.095,.44,.20,.040,.055),(.085,.27,.215,.026,.031),(.08,.10,.215,.020,.023),(.08,.05,.225,.025,.028),(.08,.018,.255,.030,.034)]
    h=[(.085,.56,-.30,.07,.12),(.10,.42,-.22,.05,.075),(.09,.30,-.34,.028,.040),(.08,.20,-.38,.021,.027),(.08,.06,-.345,.022,.026),(.08,.018,-.32,.029,.034)]
    P=[Parca([(0,.60,-.42,.06,.07),(0,.59,-.34,.105,.115),(0,.58,-.18,.105,.125),(0,.55,0,.125,.155),(0,.545,.14,.135,.175),(0,.56,.27,.115,.155),(0,.57,.35,.07,.10)],.03),Parca([(0,.60,.27,.095,.125),(0,.70,.37,.080,.10),(0,.77,.42,.075,.085)],.05),Parca([(0,.795,.42,.072,.072),(0,.79,.48,.070,.068),(0,.765,.54,.045,.050),(0,.75,.61,.036,.040),(0,.745,.655,.028,.028)],.025,1),Parca([(0,.655,-.42,.034,.034),(0,.68,-.52,.036,.036),(0,.76,-.60,.040,.040),(0,.85,-.59,.030,.030),(0,.88,-.55,.012,.012)],.03,4)]
    for s in(1,-1):
        m=lambda L:[(s*a,*r) for a,*r in L]; P+=[Parca(m(f),.04,2,4),Parca(m(h),.045,2,4),Parca(m([(.055,.85,.425,.016,.012),(.085,.82,.43,.009,.034),(.10,.765,.44,.006,.022),(.10,.74,.445,.004,.007)]),.010,5),Parca(m([(.034,.805,.53,.012,.010),(.036,.804,.535,.010,.009)]),.012,1)]
    def renk(X,n,R):
        c=np.tile([.56,.42,.27],(len(X),1)); c=mix(c,(.70,.60,.45),ss(.2,-.7,n[:,1])*.8); c*=(.85+.3*nz(X,14))[:,None]*kurk(X,n,R,(420,90),.40)[:,None]; c=mix(c,(.05,.042,.038),(R==1)*ss(.50,.56,X[:,2])*.92); c=mix(c,(.10,.075,.06),(R==5)*.85); c=mix(c,(.02,.018,.016),ss(.655,.672,X[:,2])); c=mix(c,(.09,.07,.06),(R==4)*ss(.80,.86,X[:,1])); return goz(c,X,(.040,.808,.535),.0105,(.06,.05,.04))
    o=dict(kalca=(0,.62,-.32),bel=(0,.6,-.05),omuz=(0,.6,.2),b0=(0,.62,.26),b1=(0,.70,.36),b2=(0,.79,.43),bu=(0,.75,.65),on_b=[(.10,.56,.23),(.095,.43,.20),(.085,.26,.215),(.08,.02,.24)],ar_b=[(.085,.57,-.29),(.10,.41,-.22),(.085,.24,-.37),(.08,.02,-.33)],kul=[(.055,.85,.425),(.10,.745,.445)],kuy=[(0,.655,-.42),(0,.70,-.55),(0,.88,-.56)],egil=(.80,.35,-.2,.05),adim=.45,kosu=.75,boy=.72,hiz=1.2,fz={'HL':0,'HR':.1,'FL':.5,'FR':.6})
    return P,.0075,3000,renk,o,.042,None,.5
def kurbaga():   # oturan kurbağa, ~9 cm
    P=[Parca([(0,.018,-.036,.010,.009),(0,.022,-.026,.018,.013),(0,.027,-.008,.0235,.0165),(0,.033,.010,.0225,.0165),(0,.037,.024,.0195,.0130),(0,.0365,.036,.0135,.0080),(0,.035,.0425,.0065,.0045)],.006)]
    for s in(1,-1):
        m=lambda L:[(s*a,*r) for a,*r in L]; P+=[Parca(m([(.0125,.0475,.021,.0062,.0062),(.0135,.0485,.0225,.0060,.0060)]),.003,1),Parca(m([(.014,.021,-.026,.0085,.0090),(.026,.020,-.012,.0080,.0095),(.034,.019,.004,.0060,.0068)]),.004,2),Parca(m([(.034,.019,.005,.0058,.0062),(.033,.012,-.012,.0052,.0060),(.030,.0065,-.027,.0036,.0040)]),.002,2),Parca(m([(.030,.0055,-.027,.0036,.0034),(.036,.0036,-.012,.0034,.0030),(.042,.0030,.002,.0052,.0026),(.046,.0028,.011,.0072,.0024)]),.002,3),
           Parca(m([(.018,.026,.014,.0060,.0065),(.025,.018,.016,.0045,.0050),(.0225,.008,.021,.0034,.0036),(.0215,.0034,.024,.0038,.0028),(.0220,.0028,.030,.0058,.0024)]),.003,3)]
    def renk(X,n,R):
        c=np.tile([.16,.17,.055],(len(X),1)); c=mix(c,(.27,.24,.10),nz(X,900)); s=nz(X*np.array([1,1,.8])+2,330); c=mix(c,(.045,.055,.022),ss(.56,.64,s)*(n[:,1]>-.2)); c=mix(c,(.30,.27,.15),ss(-.15,-.75,n[:,1])*.85); c=mix(c,(.40,.36,.16),(1-ss(.0,.0022,np.abs(np.abs(X[:,0])-.0125)))*(n[:,1]>.5)*(X[:,2]<.018)*.8); c=mix(c,(.05,.04,.02),(1-ss(.002,.004,np.linalg.norm(np.abs(X)*[1,1,1]-[.0185,.038,.0155],axis=1)))*.8); c*=(.85+.3*nz(X,2600))[:,None]; g=goz(c,X,(.0165,.0495,.0245),.0032); return g
    B={'kok':(None,(0,.02,-.03),(0,.03,.01)),'bas':('kok',(0,.033,.012),(0,.036,.04))}
    for s,t in((1,'L'),(-1,'R')): B.update({'HA'+t:('kok',(.014*s,.021,-.026),(.034*s,.019,.004)),'HB'+t:('HA'+t,(.034*s,.019,.005),(.030*s,.006,-.027)),'HC'+t:('HB'+t,(.030*s,.0055,-.027),(.046*s,.002,.013)),'FA'+t:('kok',(.018*s,.026,.014),(.0215*s,.002,.028))})
    def dur(i): u=2*PI*i/30; return {'kok':(.0,0,0,0,.0004*S(u*4),0),'bas':(-.02+.02*S(u*4),0,0)}
    def zip_(i,N=16):
        t=i/N; a=ss(0,.18,np.array(t))*(1-ss(.62,.95,np.array(t))); a=float(a); hop=0; q={'kok':(-.45*a,0,0,0,0,0),'bas':(.15*a,0,0)}
        for s,k in((1,'L'),(-1,'R')): q['HA'+k]=(-.35*a,s*1.55*a,0); q['HB'+k]=(0,-s*2.6*a,0); q['HC'+k]=(1.1*a,s*2.3*a,0); q['FA'+k]=(.9*a,0,s*.2*a)
        return q
    return P,.0009,1700,renk,B,.0050,None,.06,{'dur':(30,12,[dur(i) for i in range(30)]),'zip':(16,24,[zip_(i) for i in range(16)])}
def kus():   # karga; kanatlar ayrı levha, tünerken gövdeye katlanır
    P=[Parca([(0,.125,-.10,.018,.016),(0,.135,-.07,.036,.034),(0,.150,-.02,.050,.050),(0,.170,.035,.050,.052),(0,.195,.075,.036,.038),(0,.215,.10,.030,.030)],.015),Parca([(0,.228,.105,.028,.027),(0,.231,.12,.028,.026),(0,.227,.14,.019,.017)],.012,1),Parca([(0,.226,.14,.010,.011),(0,.222,.165,.0065,.0085),(0,.213,.19,.002,.0025)],.005,3),Parca([(0,.128,-.09,.022,.008),(0,.105,-.16,.026,.005),(0,.085,-.225,.030,.0035),(0,.080,-.24,.022,.003)],.012,2)]
    for s in(1,-1):
        m=lambda L:[(s*a,*r) for a,*r in L]; P+=[Parca(m([(.045,.175,.03,.010,.032),(.048,.150,-.04,.009,.034),(.034,.118,-.12,.006,.020),(.018,.098,-.18,.004,.008)]),.008,2),Parca(m([(.022,.115,.005,.013,.016),(.022,.075,.0,.006,.006),(.022,.05,-.005,.0035,.0035),(.022,.010,.004,.0035,.0035),(.022,.004,.03,.005,.0025)]),.008,3)]
    def renk(X,n,R):
        c=np.tile([.030,.032,.040],(len(X),1)); c*=(.6+.9*nz(X*[1,1,.45],320))[:,None]; c=mix(c,(.055,.065,.095),ss(.3,.9,n[:,1])*.5); c=np.where((R==3)[:,None],(.022,.020,.020),c); return goz(c,X,(.0255,.234,.126),.0048)
    B={'kok':(None,(0,.15,-.05),(0,.17,.05)),'bas':('kok',(0,.20,.09),(0,.225,.18)),'kuy':('kok',(0,.13,-.09),(0,.08,-.23)),'KL':('kok',(.045,.185,.035),(.21,.19,.02)),'UL':('KL',(.21,.19,.02),(.44,.19,-.06)),'KR':('kok',(-.045,.185,.035),(-.21,.19,.02)),'UR':('KR',(-.21,.19,.02),(-.44,.19,-.06)),'bL':('kok',(.022,.115,0),(.022,0,.01)),'bR':('kok',(-.022,.115,0),(-.022,0,.01))}
    def dur(i): u=2*PI*i/48; a=lambda x:math.copysign(min(1,abs(x)*3),x); return {'bas':(.12*max(0,S(u*3))**6,.55*a(S(u))*.8,0),'kuy':(.06*S(u*2),0,0),'KL':(0,0,0,-.03,-.04,-.04,.02),'KR':(0,0,0,.03,-.04,-.04,.02)}
    def gaga(i):
        t=i/36; p=max(0,S(2*PI*t*3))**.6 if t<.67 else 0; q=dur(0); q['kok']=(.75*ss(0,.12,np.array(t))*(1-ss(.68,.85,np.array(t)))*(.75+.25*p),0,0); a=float(q['kok'][0]); q['kok']=(a,0,0); q['bas']=(.35*p*(a>.1),.5*S(2*PI*t)*(a<.1),0); q['bL']=q['bR']=(-a,0,0); return q
    def uc(i,N,A,B_): u=2*PI*i/N; w=A*S(u)+B_; v=A*.8*S(u-.9)+B_*.3; return {'kok':(.10-.02*S(u),0,0,0,-.018*S(u)*A,0),'bas':(-.10,0,0),'kuy':(.35,0,0),'KL':(-.08*math.cos(u)*A,0,w),'UL':(0,0,v),'KR':(-.08*math.cos(u)*A,0,-w),'UR':(0,0,-v),'bL':(1.3,0,0,0,.015,0),'bR':(1.3,0,0,0,.015,0)}
    return P,.0034,1300,renk,B,.022,None,.18,{'dur':(48,12,[dur(i) for i in range(48)]),'ye':(36,12,[gaga(i) for i in range(36)]),'uc':(12,30,[uc(i,12,.62,.06) for i in range(12)]),'suz':(24,12,[uc(i,24,.05,.10) for i in range(24)])}
TUR={'inek':inek,'koyun':koyun,'kopek':kopek,'kurbaga':kurbaga,'kus':kus}
def uret(ad,L1=.24):
    r=TUR[ad](); P,h,hedef,renk,o,sig,disp,olc=r[:8]
    if isinstance(o,dict) and 'kalca' in o: B=iskelet(o); K=klipler(o)
    else: B=o; K=r[8]
    v,f=mesh(P,h,h*4,disp); 
    out=[]
    V,F=seyrelt(v,f,hedef); N=normaller(V,F); V0,F0,N0,uv,im=doku(P,V,F,N,renk,disp,1024 if olc>.3 else 512,olc)
    # uzak seviye: seyreltilmiş örgü, UV en yakın köşeden
    from scipy.spatial import cKDTree
    V1,F1=seyrelt(v,f,int(hedef*L1)); N1=normaller(V1,F1); t=cKDTree(np.hstack([V0,N0*.05*olc])); 
    # dikiş sorununu önlemek için uzak seviyede köşe rengi kullanılır
    _,ix=t.query(np.hstack([V1,N1*.05*olc])); c1=renk(V1,N1,birles(V1,P)[1])
    ek=None
    if ad=='kus':   # kanat levhaları: kol + el, parmak tüyler
        VV,FF=[],[]
        ks=[(.035,.062,-.075),(.11,.075,-.105),(.19,.078,-.115),(.26,.060,-.120),(.32,.038,-.135),(.37,.012,-.150),(.41,-.020,-.155),(.435,-.060,-.140)]
        for s in(1,-1):
            b=len(VV)
            for i,(x,z1,z0) in enumerate(ks): VV+=[(s*x,.190+.004*S(i),z1),(s*x,.188,z0*(1.12 if i%2 else 1))]
            for i in range(len(ks)-1): a=b+i*2; FF+=[(a,a+2,a+1),(a+1,a+2,a+3)]
        ek=(np.array(VV),np.array(FF))
    return dict(B=B,K=K,L=[(V0,F0,N0,uv,None),(V1,F1,N1,uv[ix],np.clip(c1,0,1))],im=im,sig=sig,ek=ek,yan=olc*.25 if olc<.3 else 1)
