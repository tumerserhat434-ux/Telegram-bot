# Tır jantları: her tıra ayrı, tamamı gerçek geometri (el delikleri, bijonlar, poyra, çift tekerde derin çanak); ortam gölgesi köşelere işlenir -> assets/jant.js
# kullanım: python jant.py <assets/jant.js> [önizleme.png]   (bpy ile gelen mathutils gerekir)
import sys,json,base64,numpy as np,bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector
OUT=sys.argv[1]; T2=np.pi*2
def lin(h): c=np.array([int(h[i:i+2],16) for i in(0,2,4)])/255; return np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4)
# malzeme: renk, pürüz, metal, bayrak (0: aşınan boya, 4: temiz metal)
class Ag:
    def __init__(s): s.p=[];s.n=[];s.i=[];s.m=[];s.k=0
    def ek(s,p,n,i,m): p=np.asarray(p,float).reshape(-1,3); n=np.asarray(n,float).reshape(-1,3); s.p.append(p); s.n.append(n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)); s.i.append(np.asarray(i,int).reshape(-1,3)+s.k); s.m+=[m]*len(p); s.k+=len(p)
    def izgara(s,P,N,m,kapa=False):              # (a,b,3) ızgara; b kapalıysa çevrim
        a,b=P.shape[:2]; I=[]
        for i in range(a-1):
            for j in range(b if kapa else b-1):
                k=(j+1)%b; v=[i*b+j,(i+1)*b+j,(i+1)*b+k,i*b+k]; I+=[[v[0],v[1],v[2]],[v[0],v[2],v[3]]]
        I=np.array(I); q=P.reshape(-1,3); f=np.cross(q[I[:,1]]-q[I[:,0]],q[I[:,2]]-q[I[:,0]]); nn=N.reshape(-1,3)[I].sum(1); I=np.where(((f*nn).sum(1)<0)[:,None],I[:,::-1],I); s.ek(P,N,I,m)
def yer(x,r,t,o=(0,0)): return np.stack([np.broadcast_to(x,np.shape(t)) if np.ndim(x)==0 else x,r*np.cos(t)+o[0],r*np.sin(t)+o[1]],-1)
# kesit döndürme: noktalar (x,r); açı 28 dereceden keskinse kenar ayrılır
def torna(A,pr,m,seg=64,o=(0,0),faz=0.,pah=.0016):
    pr=[np.array(p,float) for p in pr]; q=[pr[0]]
    for i in range(1,len(pr)-1):                 # köşelere küçük pah: metal kenar parlar
        a,b,c=pr[i-1],pr[i],pr[i+1]; u=a-b; v=c-b; lu,lv=np.linalg.norm(u),np.linalg.norm(v)
        if (u@v)/(lu*lv)>-.94: h=min(pah,lu*.35,lv*.35); q+=[b+u/lu*h,b+v/lv*h]
        else: q.append(b)
    q.append(pr[-1]); q=np.array(q); d=np.diff(q,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True); fn=np.stack([d[:,1],-d[:,0]],1)   # sola dönük: +x yüzü için r artarken
    nn=np.vstack([fn[:1],fn[:-1]+fn[1:],fn[-1:]]); t=np.arange(seg)/seg*T2+faz
    P=np.stack([yer(x,r,t,o) for x,r in q]); N=np.stack([np.stack([np.full(seg,a),b*np.cos(t),b*np.sin(t)],-1) for a,b in nn]); 
    A.izgara(P,N,m,True)
def tornaR(A,pr,m,**k):                          # kesit x artarak verilirse dışa (r+) baksın
    torna(A,pr[::-1],m,**k)
# altıgen somun + pul + saplama; kap: krom sivri kılıf
def bijon(A,x,R,t,st,q):
    o=(R*np.cos(t),R*np.sin(t)); a,b,h=st['som']; tip=st.get('kap')
    torna(A,[(x,.0235),(x+.004,.0235)][::-1] if 0 else [(x+.004,.006),(x+.004,.0225),(x,.0235)],st['pul'],seg=12 if q else 8,o=o,pah=.0008)
    if tip=='sivri': torna(A,[(x+.066,.0006),(x+.062,.0042),(x+.040,.0105),(x+.034,.0165),(x+.004,.0185)],a,seg=12 if q else 8,o=o,pah=.0012); return
    # altıgen: yüzler düz
    f=np.arange(7)/6*T2+t
    for i in range(6):
        c0,c1=f[i],f[i+1]; e=(c0+c1)/2; r=b; P=np.array([yer(x+.004,r,np.array([c0,c1]),o),yer(x+h-.003,r,np.array([c0,c1]),o),yer(x+h,r*.86,np.array([c0,c1]),o)]); N0=np.array([0,np.cos(e),np.sin(e)]); N=np.stack([np.tile(N0,(2,1)),np.tile(N0+[.35,0,0],(2,1)),np.tile(N0*.6+[1,0,0],(2,1))]); A.izgara(P,N,a)
    torna(A,[(x+h,.004),(x+h,b*.9)],a,seg=6,o=o,faz=t)
    if tip!='kapali': torna(A,[(x+h+.010,.0005),(x+h+.010,.0082),(x+h-.001,.0095)],st['sap'],seg=8,o=o,pah=.001)
    else: torna(A,[(x+h+.012,.0005),(x+h+.009,.009),(x+h-.001,b*.84)],a,seg=10 if q else 6,o=o)
# delikli disk: x=f(r) yüzeyinde N dilim; her dilimde elips delik, etrafı düzgün halkalarla örülü
def disk(A,f,r0,r1,N,del_,m,m2,q,kal=.016,pahli=.0045):
    rc,a,b=del_; K=9 if q else 5; da=T2/N; dr=1e-4
    def yz(r,t):
        x=f(r); n=np.stack([np.ones_like(r),-(f(r+dr)-f(r-dr))/(2*dr)*np.cos(t),-(f(r+dr)-f(r-dr))/(2*dr)*np.sin(t)],-1); return np.stack([x,r*np.cos(t),r*np.sin(t)],-1),n
    # dilim kenarı: dikdörtgen (u: açı -.5..5, v: 0..1) çevresi, köşeler dahil
    e=np.linspace(-1,1,K)[:-1]; kn=np.concatenate([np.stack([e,-np.ones_like(e)],1),np.stack([np.ones_like(e),e],1),np.stack([-e,np.ones_like(e)],1),np.stack([-np.ones_like(e),-e],1)]); M=len(kn)
    for s in range(N):
        t0=(s+.5)*da; R=(r0+r1)/2+kn[:,1]*(r1-r0)/2; TH=kn[:,0]*da/2
        an=np.arctan2((R-rc)/b,TH*rc/a); ha=rc+b*np.sin(an); hb=a*np.cos(an)/rc
        halka=[]; nr=[]
        for k in ([0,.3,.6,.84,1.] if q else [0,.55,1.]):
            r=R+(ha*1.0+pahli*np.sin(an)-R)*k; t=TH+(hb+pahli*np.cos(an)/rc-TH)*k; p,n=yz(r,t+t0); halka.append(p); nr.append(n)
        A.izgara(np.stack(halka),np.stack(nr),m,True)
        p0,n0=yz(ha+pahli*np.sin(an),hb+pahli*np.cos(an)/rc+t0); p1,n1=yz(ha,hb+t0); ic=np.stack([np.zeros(M),-(np.sin(an)*np.cos(hb+t0)-np.cos(an)*np.sin(hb+t0)),-(np.sin(an)*np.sin(hb+t0)+np.cos(an)*np.cos(hb+t0))],-1); p2=p1-np.array([pahli*.8,0,0]); p3=p1-np.array([kal,0,0])
        A.izgara(np.stack([p0,(p0*.3+p2*.7)+np.array([pahli*.18,0,0]),p2]),np.stack([n0,n0+ic,ic]),m2,True); A.izgara(np.stack([p2,p3]),np.stack([ic,ic]),m2,True)
def egri(P):                                     # yumuşak x=f(r) (Hermite)
    P=np.array(P); r,x=P[:,0],P[:,1]; m=np.gradient(x,r)
    def f(q):
        q=np.asarray(q,float); i=np.clip(np.searchsorted(r,q)-1,0,len(r)-2); h=r[i+1]-r[i]; t=np.clip((q-r[i])/h,0,1); return (2*t**3-3*t**2+1)*x[i]+(t**3-2*t**2+t)*h*m[i]+(-2*t**3+3*t**2)*x[i+1]+(t**3-t**2)*h*m[i+1]
    return f
def jant(st,cift,q):
    A=Ag(); S=72 if q else 40; g,kn,ka=st['govde'],st['kenar'],st['koyu']
    if not cift:
        L=.150; f=egri([(.150,.112),(.190,.112),(.205,.108),(.235,.086),(.262,.060)]); fl=.112; dip=.062
    else:
        L=.262; f=egri([(.150,.138),(.190,.138),(.205,.141),(.235,.149),(.262,.154)]); fl=.138; dip=.154
    # dış çember: kıvrık ağız, oturma yeri, tambura inen boyun
    torna(A,[(dip,.262),(dip+.002,.2725),(L-.040,.2785),(L-.018,.283),(L-.008,.291),(L,.300),(L+.003,.306),(L-.001,.3125),(L-.012,.3155),(L-.030,.3140)][::1],kn,seg=S)
    if st.get('cember'):                          # vidalı kilit çemberi
        torna(A,[(L+.004,.281),(L+.013,.284),(L+.013,.309),(L+.002,.315)],st['cember'],seg=S); n=st['cv']
        for i in range(n): t=(i+.5)/n*T2; torna(A,[(L+.021,.0005),(L+.020,.0052),(L+.013,.0062)],st['sap'],seg=6,o=(.2965*np.cos(t),.2965*np.sin(t)),faz=t)
    disk(A,f,.190,.262,st['N'],st['delik'],g,st.get('dkenar',g),q)
    torna(A,[(fl,.146),(fl,.190)],g,seg=S); 
    # bijon halkası çukuru + bijonlar
    for i in range(10): bijon(A,fl,.1675,(i+.5)/10*T2,st,q)
    # poyra: önde kısa kapaklı, arkada uzun (aks başı + cıvatalar)
    h=st['poyra']; H=(.052 if not cift else .082)*st.get('pk',1); x0=fl; s2=48 if q else 28
    if h=='krom':
        torna(A,[(x0+H+.030,.0008),(x0+H+.028,.022),(x0+H+.020,.040),(x0+H+.004,.052),(x0+H,.062),(x0+H-.006,.098),(x0+H-.020,.118),(x0+.012,.130),(x0,.146)],st['pm'],seg=s2)
    elif h=='rediktor':
        torna(A,[(x0+H+.018,.0008),(x0+H+.018,.036),(x0+H+.006,.043),(x0+H+.006,.080),(x0+H,.092),(x0+H,.122),(x0+H-.010,.131),(x0+.020,.131),(x0+.014,.143),(x0,.146)],st['pm'],seg=s2)
        for i in range(12): t=i/12*T2; torna(A,[(x0+H+.010,.0005),(x0+H+.009,.0074),(x0+H,.0084)],st['sap'],seg=6,o=(.108*np.cos(t),.108*np.sin(t)),faz=t)
        for i in range(5): t=i/5*T2; torna(A,[(x0+H+.014,.0005),(x0+H+.013,.0058),(x0+H+.006,.0066)],st['sap'],seg=6,o=(.062*np.cos(t),.062*np.sin(t)),faz=t)
    else:
        torna(A,[(x0+H+.012,.0008),(x0+H+.011,.050),(x0+H+.005,.056),(x0+H,.060),(x0+H,.092),(x0+H-.007,.099),(x0+.016,.1015),(x0+.012,.126),(x0+.008,.140),(x0,.146)],st['pm'],seg=s2)
        for i in range(8): t=(i+.5)/8*T2; torna(A,[(x0+H+.010,.0005),(x0+H+.009,.0068),(x0+H,.0078)],st['sap'],seg=6,o=(.076*np.cos(t),.076*np.sin(t)),faz=t)
        torna(A,[(x0+H+.018,.0005),(x0+H+.017,.013),(x0+H+.011,.015)],st['kapak'],seg=12)
    # sibop
    t=.5*T2/st['N']+T2*.02; o=(.268*np.cos(t),.268*np.sin(t)); torna(A,[(dip+.050,.0005),(dip+.050,.0042),(dip+.046,.0046),(dip-.004,.0046)],st['sap'],seg=8,o=o)
    # arkada kampana (deliklerden görünen karanlık)
    torna(A,[(dip-(.052 if not cift else .030),.001),(dip-(.052 if not cift else .030),.258),(dip,.262)],ka,seg=32); return A
# --- beş takım
celik=lambda h,r=.55:(lin(h),r,.2,0); met=lambda h,r=.3:(lin(h),r,.8,4); krom=(lin('f2f4f5'),.08,.92,4); koyu=(lin('15130f'),.95,0.,4)
S={'emektar':dict(govde=celik('ddd6c2',.55),kenar=celik('d2cab4',.55),koyu=koyu,N=8,delik=(.229,.030,.0165),som=(met('77716a',.42),.0170,.024),pul=met('6a645c',.5),sap=met('8b857b',.4),poyra='kapak',pm=celik('b23a28',.5),kapak=met('99938a',.35)),
 'bozkir':dict(govde=celik('d3d7da',.4),kenar=celik('dde1e3',.36),koyu=koyu,N=10,delik=(.229,.0225,.0190),som=(met('8f9396',.32),.0170,.026),pul=met('7e8285',.4),sap=met('9da1a4',.3),poyra='kapak',pm=celik('565c62',.42),kapak=met('b5b9bb',.28)),
 'ayi':dict(govde=celik('5c6064',.5),kenar=celik('666a6e',.48),koyu=koyu,N=8,delik=(.229,.0270,.0180),som=(met('9a9da0',.3),.0172,.028),pul=met('7e8285',.4),sap=met('b0b3b6',.25),poyra='rediktor',pm=celik('85898c',.42),pk=1.15,cember=celik('e08a1c',.45),cv=24),
 'kuzey':dict(govde=met('e4e7e9',.24),kenar=met('eef0f1',.16),dkenar=met('dfe3e5',.1),koyu=koyu,N=10,delik=(.229,.0205,.0205),som=(met('c9cdd0',.16),.0168,.030),pul=met('b6babd',.25),sap=met('c9cdd0',.2),kap='kapali',poyra='kapak',pm=met('d6dadc',.24),kapak=met('1b3c63',.3)),
 'dafar':dict(govde=celik('6f665b',.72),kenar=celik('5f564c',.74),koyu=koyu,N=8,delik=(.229,.0270,.0180),som=(met('8a847b',.45),.0172,.028),pul=met('6f6a62',.55),sap=met('9a948a',.4),poyra='rediktor',pm=celik('6a6259',.6),pk=1.15),
 'karakurt':dict(govde=celik('5a5f48',.74),kenar=celik('4f5440',.76),koyu=koyu,N=8,delik=(.229,.0270,.0180),som=(met('7f7b70',.5),.0172,.028),pul=met('69665c',.58),sap=met('8d897c',.45),poyra='rediktor',pm=celik('565b45',.66),pk=1.2),
 'volgrad':dict(govde=celik('3d4043',.6),kenar=celik('45484b',.58),koyu=koyu,N=10,delik=(.229,.0225,.0190),som=(met('8c8e90',.38),.0170,.026),pul=met('6e7072',.45),sap=met('9a9c9e',.35),poyra='rediktor',pm=celik('4a4d50',.5),pk=1.0),
 'zilar':dict(govde=celik('8a5a34',.74),kenar=celik('6b5137',.78),koyu=koyu,N=8,delik=(.229,.0285,.0170),som=(met('7d776c',.5),.0172,.026),pul=met('665f55',.58),sap=met('8a8478',.45),poyra='rediktor',pm=celik('6a6256',.66),pk=1.05),
 'maner':dict(govde=celik('5b5c5c',.7),kenar=celik('515252',.72),koyu=koyu,N=10,delik=(.229,.0225,.0190),som=(met('85857f',.45),.0170,.027),pul=met('6b6b66',.52),sap=met('95958f',.4),poyra='rediktor',pm=celik('626361',.6),pk=1.15),
 'tatrak':dict(govde=celik('5a2a29',.7),kenar=celik('4b2826',.74),koyu=koyu,N=8,delik=(.229,.0270,.0180),som=(met('857f78',.46),.0172,.028),pul=met('6a645e',.55),sap=met('938d86',.42),poyra='rediktor',pm=celik('585350',.62),pk=1.15),
 'kral':dict(govde=krom,kenar=krom,dkenar=krom,koyu=koyu,N=10,delik=(.229,.0255,.0175),som=(krom,.0170,.030),pul=krom,sap=krom,kap='sivri',poyra='krom',pm=krom)}
def golge(A,cift,n=96):                          # köşe başına ortam gölgesi; lastik yanağı da engel
    P=np.vstack(A.p); N=np.vstack(A.n); I=np.vstack(A.i); L=.262 if cift else .150; t=np.arange(33)/32*T2; W=[(L-.012,.315),(L+.012,.345),(L+.016,.42)]; o=len(P); TP=np.vstack([yer(x,r,t) for x,r in W]); TI=[[o+k*33+j,o+k*33+j+1,o+(k+1)*33+j] for k in range(2) for j in range(32)]+[[o+k*33+j+1,o+(k+1)*33+j+1,o+(k+1)*33+j] for k in range(2) for j in range(32)]
    B=BVHTree.FromPolygons([tuple(v) for v in np.vstack([P,TP])],[tuple(map(int,v)) for v in np.vstack([I,TI])]); g=(np.arange(n)+.5)/n; ph=np.arange(n)*2.39996; z=np.sqrt(1-g); s=np.sqrt(g); D=np.stack([s*np.cos(ph),s*np.sin(ph),z],1); ao=np.zeros(len(P)); C={}
    for i,(p,nn) in enumerate(zip(P,N)):
        k=(tuple(p.round(4)),tuple(nn.round(2)))
        if k in C: ao[i]=C[k]; continue
        u=np.cross(nn,[0,1,0] if abs(nn[1])<.8 else [1,0,0]); u/=np.linalg.norm(u); v=np.cross(nn,u); d=D[:,:1]*u+D[:,1:2]*v+D[:,2:]*nn; q=Vector(p+nn*.0012); a=0.
        for e in d: h=B.ray_cast(q,Vector(e),.30)[3]; a+=1. if h is None else min(1.,h/.30)**1.5*.6
        C[k]=ao[i]=a/n
    return np.clip(ao,0,1)
b64=lambda a:base64.b64encode(a.tobytes()).decode()
def paket(A,ao):
    P=np.vstack(A.p).astype('f4'); N=np.vstack(A.n); I=np.vstack(A.i); c=np.array([m[0] for m in A.m]); rm=np.array([[m[1],m[2]] for m in A.m]); fl=np.array([m[3] for m in A.m]); a_=np.clip(ao[:,None]*1.35,0,1); c=c*np.where(fl[:,None]*(c.max(1,keepdims=True)<.02)>0,1,np.where(rm[:,1:]>.7,.62+.38*a_,.50+.50*a_))
    return dict(p=b64((P/.52*32000).round().astype('<i2')),n=b64((N*127).round().astype('i1')),c=b64((np.sqrt(np.clip(c,0,1))*255).round().astype('u1')),m=b64(np.stack([rm[:,0]*255,rm[:,1]*255,fl],1).round().astype('u1')),i=b64(I.astype('<u2')))
if __name__=='__main__':
    J={}
    TEK=sys.argv[2:] if 'sys' in globals() else []      # adı verilen jantlar: yalnız onlar, tır paketine eklenecek satır olarak
    for k,st in S.items():
        if (k in TEK) if TEK else k in('dafar','karakurt','volgrad','zilar','maner','tatrak'):
            if not TEK:continue
        elif TEK:continue
        for c in(0,1):
            for q in(1,0): A=jant(st,c,q); ao=golge(A,c,96 if q else 48); J[k+str(c)+('' if q else 'L')]=paket(A,ao); print(k,c,q,'köşe',A.k,'üçgen',sum(map(len,A.i)),'gölge',ao.mean().round(2),flush=True)
    open(OUT,'w').write('Object.assign(window.JANT??={},'+json.dumps(J)+');\n' if TEK else 'window.JANT='+json.dumps(J)+';\n'); print(len(open(OUT).read())//1024,'KB')
