# Fotoğraf kaplamalı tırları onarır: python onar.py <ilk paketlerin klasörü> <çıktı klasörü> [ad...]
#  1) sağ yan, fotoğrafta temiz görünen sol yanın aynasıdır (sağ önde kayan şeritler gider)
#  2) aynanın kapattığı yerdeki bulanık dolgu, çevresindeki boyadan pürüzsüz doldurulur
#  3) ön cam ve kapı camı gerçek parça olur: düzgün cam yüzeyi, lastik fitil, çıta, silecek
#  4) erimiş yan aynalar gövdeden çıkar (yenileri oyunda js/sasi.js çizer)
import sys,os,re,io,json,struct,base64
import numpy as np,cv2
from scipy.spatial import Delaunay
from scipy import sparse
from scipy.sparse.linalg import spsolve
from scipy.sparse.csgraph import connected_components
from shapely.geometry import Polygon,Point
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from foto import smooth,weld,glb,nrm
from PIL import Image
# px: atlas pikseli (2048). on: ön camın sol yarısı, ortadan dışa sırayla üst sonra dıştan ortaya alt; kapi: kapı camı; r: köşe yarıçapı; orta: 1 direkli tek cam, 2 iki ayrı cam, 0 düz
# P: açılan kapının sınırı [z,y] (js/kapi.js ile aynı; cam ve fitil içinde kalır)
# sil: [silecek kökü, süpürge ucu, ucu]; cita: kelebek camı çıtası; dol: leke çokgenleri; at: çıkarılacak kutular [x0,x1,y0,y1,z0,z1]
T={
'ayi':dict(tas=9,P=[(2.23,1.535),(3.20,1.535),(3.41,1.73),(3.42,2.2),(3.36,2.36),(3.17,2.955),(2.425,2.955)],on=[(1016,150),(1160,155),(1306,166),(1262,452),(1120,442),(956,424)],r=.07,orta=2,sil=[(1015,450),(1075,410),(1238,424)],kapi=[(1398,200),(1621,176),(1624,430),(1352,446)],kr=.06,cita=[(1436,196),(1438,441)],
  dol=[[(1384,157),(1500,157),(1650,157),(1650,245),(1384,215)],[(1345,440),(1585,420),(1640,425),(1640,456),(1588,478),(1515,520),(1420,520),(1420,470),(1345,474)],[(1384,486),(1460,486),(1460,572),(1384,572)]],at=[[.98,1.5,1.85,2.95,3.1,3.6]]),
'bozkir':dict(P=[(1.925,.935),(2.79,.935),(2.80,1.72),(2.62,2.31),(2.54,2.345),(1.99,2.345),(1.912,2.26)],on=[(930,112),(1100,122),(1262,146),(1240,360),(1195,416),(1020,392),(858,368)],r=.09,orta=1,sil=[(1037,410),(905,285),(1012,352)],kapi=[(1352,168),(1538,150),(1548,386),(1306,404)],kr=.07,cita=[(1372,170),(1390,372)],
  dol=[[(1296,396),(1345,404),(1430,392),(1545,380),(1545,420),(1430,470),(1340,510),(1296,510)]],at=[[.95,1.5,1.5,2.4,2.6,3.2]]),
'kral':dict(P=[(2.735,1.32),(2.80,1.19),(3.44,1.19),(3.44,1.92),(3.31,2.41),(3.22,2.475),(2.86,2.475),(2.76,2.38),(2.735,2.2)],on=[(986,478),(1130,480),(1262,482),(1224,688),(1090,680),(944,670)],r=.05,orta=1,sil=[(1143,702),(978,652),(1112,668)],kapi=[(1306,500),(1470,496),(1474,664),(1280,690)],kr=.05,cita=None,
  dol=[[(1346,472),(1428,484),(1428,506),(1300,512),(1300,486)],[(1268,690),(1345,672),(1400,690),(1474,650),(1478,760),(1390,770),(1380,718),(1268,726)]],at=[[.88,1.5,1.7,2.6,3.2,3.95],[.90,1.26,1.1,1.96,3.7,4.12]]),
'kuzey':dict(P=[(2.77,1.405),(3.42,1.185),(3.83,1.185),(3.79,1.7),(3.76,2.885),(2.80,2.885),(2.775,2.75)],on=[(640,408),(800,412),(944,418),(934,700),(915,738),(780,732),(640,720)],r=.05,orta=0,sil=[(760,748),(520,690),(735,712)],kapi=[(1020,390),(1252,388),(1254,644),(1012,718)],kr=.05,cita=None,
  dol=[[(1012,700),(1180,640),(1192,712),(1110,790),(1012,800)],[(989,480),(1016,480),(1016,570),(989,570)],[(988,636),(1016,636),(1016,712),(988,712)]],at=[[1.0,1.5,1.8,2.9,3.3,4.2]])}
def oku(b):
    n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);bn=b[20+n+8:];CT={5120:np.int8,5121:np.uint8,5123:np.uint16,5125:np.uint32,5126:np.float32};NC={'SCALAR':1,'VEC2':2,'VEC3':3}
    def acc(i):
        a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];t=np.dtype(CT[a['componentType']]);c=NC[a['type']];st=v.get('byteStride') or t.itemsize*c;o=v.get('byteOffset',0)+a.get('byteOffset',0)
        r=np.array([np.frombuffer(bn,t,c,o+k*st) for k in range(a['count'])]).astype(float)
        return r/{5120:127.,5123:65535.}[a['componentType']] if a.get('normalized') else r
    return {nd['name']:(acc(p['attributes']['POSITION']),acc(p['attributes']['NORMAL']),acc(p['attributes']['TEXCOORD_0']),acc(p['indices']).astype(int).reshape(-1,3)) for nd in j['nodes'] for p in j['meshes'][nd['mesh']]['primitives']}
# x=0'dan kes, x>0 yarısı kalsın; sonra aynala
def yarim(V,N,U,F):
    D=np.concatenate([V,N,U],1)[F];out=[]
    for t in D:
        x=t[:,0]
        if (x>=-1e-5).all():
            if x.max()>1e-4:out.append(t)
            continue
        if (x<=1e-5).all():continue
        L=[]
        for i in range(3):
            a,b=t[i],t[(i+1)%3]
            if a[0]>=0:L.append(a)
            if (a[0]>0)!=(b[0]>0) and abs(a[0]-b[0])>1e-9:L.append(a+(b-a)*(a[0]/(a[0]-b[0])))
        for i in range(1,len(L)-1):out.append(np.array([L[0],L[i],L[i+1]]))
    return np.array(out)
def ayna(D):
    D=D.copy();o=np.abs(D[...,0])<1e-3;D[...,0][o]=0;D[...,3][o]=0;D[...,3:6]=nrm(D[...,3:6]);M=D[:,::-1].copy();M[...,0]*=-1;M[...,3]*=-1;return np.concatenate([D,M])
def paket(D): return weld(D[...,:3],D[...,3:6],D[...,6:8])
def parcalar(P):            # üçgen başına bağlı parça numarası
    k=np.round(P.reshape(-1,3)/2e-3).astype(int);_,i=np.unique(k,axis=0,return_inverse=True);i=i.reshape(-1,3);n=i.max()+1;return connected_components(sparse.csr_matrix((np.ones(len(i)*2),(np.r_[i[:,0],i[:,1]],np.r_[i[:,1],i[:,2]])),(n,n)),False)[1][i[:,0]]
class Yuzey:
    def __init__(s,D,ek):   # ek: derinlik ekseni (2 ön, 0 yan); düzlem eksenleri
        s.ek=ek;s.ax=[0,1] if ek==2 else [2,1];n=np.cross(D[:,1,:3]-D[:,0,:3],D[:,2,:3]-D[:,0,:3]);n=nrm(n);m=n[:,ek]>.12;s.D=D[m];P=s.D[...,:3];s.q=P[...,s.ax];s.d=P[...,ek]
    def bary(s,q,p):
        a,b,c=q[:,0],q[:,1],q[:,2];v0,v1,v2=b-a,c-a,p-a;d=v0[:,0]*v1[:,1]-v1[:,0]*v0[:,1];d=np.where(np.abs(d)<1e-12,1e-12,d);u=(v2[:,0]*v1[:,1]-v1[:,0]*v2[:,1])/d;v=(v0[:,0]*v2[:,1]-v2[:,0]*v0[:,1])/d;return np.stack([1-u-v,u,v],1)
    def px(s,p):            # atlas pikseli -> 3B nokta (öndeki yüzey)
        p=np.array(p)/2048.;b=s.bary(s.D[...,6:8],p);m=np.where((b>-1e-3).all(1))[0]
        if not len(m):return None
        X=np.einsum('ij,ijk->ik',b[m],s.D[m,:,:3]);return X[(X[:,0]+X[:,2]).argmax()]
    def ada(s,p):           # yalnız bu pikseldeki sacın bağlı olduğu parça (hava borusu, tutamak karışmasın)
        l=parcalar(s.D[...,:3]);b=s.bary(s.D[...,6:8],np.array(p)/2048.);m=np.where((b>-1e-3).all(1))[0];X=np.einsum('ij,ijk->ik',b[m],s.D[m,:,:3]);t=m[(X[:,0]+X[:,2]).argmax()];c=l==l[t];s.D,s.q,s.d=s.D[c],s.q[c],s.d[c];return s
    def z(s,a,b):
        w=s.bary(s.q,np.array([a,b]));m=(w>-1e-4).all(1);return (w[m]*s.d[m]).sum(1).max() if m.any() else np.nan
def yuvar(P,r,kapali=True,n=7):  # köşeleri yuvarlat; uçlar (kapalı değilse) olduğu gibi
    P=np.array(P,float);m=len(P);O=[]
    for i in range(m):
        p,a,b=P[i],P[i-1],P[(i+1)%m]
        if not kapali and i in(0,m-1):O.append(p);continue
        u,v=nrm(a-p),nrm(b-p);c=np.clip(u@v,-1,1);t=np.arccos(c)
        if t>2.75:O.append(p);continue
        d=min(r/np.tan(t/2),.45*min(np.linalg.norm(a-p),np.linalg.norm(b-p)));A,B=p+u*d,p+v*d
        for k in np.linspace(0,1,n):O.append(A*(1-k)**2+2*p*k*(1-k)*1.0+B*k*k)
    return np.array(O)
def sik(P,adim,kapali):
    O=[];m=len(P)
    for i in range(m if kapali else m-1):
        a,b=P[i],P[(i+1)%m];n=max(1,int(np.ceil(np.linalg.norm(b-a)/adim)))
        for k in range(n):O.append(a+(b-a)*k/n)
    if not kapali:O.append(P[-1])
    return np.array(O)
class Cam:
    def __init__(s,Y,P,cift,ad):       # yüzeye düzgün polinom oturt
        s.Y=Y;s.P=P;s.cift=cift;g=Polygon(P);x0,y0,x1,y1=g.bounds;Q=[(a,b) for a in np.linspace(x0,x1,16) for b in np.linspace(y0,y1,12) if g.buffer(-.02).contains(Point(a,b))];Z=np.array([Y.z(*q) for q in Q]);k=np.isfinite(Z);Q=np.array(Q)[k];Z=Z[k];s.m0=Q.mean(0) if not cift else np.array([0,Q[:,1].mean()]);s.c=np.linalg.lstsq(s.B(Q),Z,rcond=None)[0];f=Z-s.f(Q);s.kay=np.quantile(f,.985)+.006;print(ad,'yüzey sapması mm',*(round(float(v),1) for v in(f.min()*1e3,f.max()*1e3)),'boy',round(float(x1-x0),2),round(float(y1-y0),2))
    def B(s,q):
        a,b=(np.asarray(q)-s.m0).T;return np.stack([a*0+1,b,b*b,a*a,a**4,a*a*b] if s.cift else [a*0+1,a,b,a*b,b*b,a*a],1)
    def f(s,q): return s.B(np.atleast_2d(q))@s.c
    def yer(s,q,d=0.):                # düzlem noktası -> 3B, d: camın önüne
        q=np.atleast_2d(q);X=np.zeros((len(q),3));X[:,s.Y.ax]=q;X[:,s.Y.ek]=s.f(q)+s.kay+d;return X
    def nor(s,q):
        q=np.atleast_2d(q);e=1e-3;N=np.zeros((len(q),3));N[:,s.Y.ek]=1
        for i,a in enumerate(s.Y.ax):d=np.zeros(2);d[i]=e;N[:,a]=-(s.f(q+d)-s.f(q-d))/2/e
        return nrm(N)
    def cam(s):
        g=Polygon(s.P);x0,y0,x1,y1=g.bounds;ic=g.buffer(-.02);Q=np.array([p for p in s.P]+[(a,b) for a in np.linspace(x0,x1,14) for b in np.linspace(y0,y1,10) if ic.contains(Point(a,b))]);F=Delaunay(Q).simplices;F=np.array([t for t in F if g.contains(Point(Q[t].mean(0)))]);X,N=s.yer(Q),s.nor(Q);D=np.concatenate([X,N,X[:,:2]*0],1)[F];n=np.cross(X[F[:,1]]-X[F[:,0]],X[F[:,2]]-X[F[:,0]])[:,s.Y.ek];D[n<0]=D[n<0][:,::-1];return D
    # lastik fitil: cam kenarını örter, dış dudağı saca oturur
    def fitil(s,kapali,w=.030):
        P=sik(s.P,.035,kapali);m=len(P);T=np.array([P[(i+1)%m]-P[i-1] for i in range(m)]) if kapali else np.gradient(P,axis=0);T=nrm(T);ar=Polygon(s.P);sg=1 if ar.exterior.is_ccw else -1;O=np.stack([T[:,1],-T[:,0]],1)*sg
        if not kapali:O[0]=O[0]*[0,1];O[-1]=O[-1]*[0,1];O=nrm(O)
        dz=np.array([s.Y.z(*(p+o*w)) for p,o in zip(P,O)])-s.f(P+O*w)-s.kay;dz=np.where(np.isfinite(dz),dz,-.01);dz=np.clip(dz,-.05,.022)
        k=np.array([1,2,3,2,1.])/9;q=np.concatenate([dz[-2:],dz,dz[:2]]) if kapali else np.pad(dz,2,mode='edge');dz=np.convolve(q,k,'valid')
        K=[(-.014,-.004,0),(-.013,.004,0),(-.007,.010,0),(.004,.013,.2),(.018,.011,.7),(w-.004,.006,1),(w,-.004,1),(w,-.03,1)];G=[]
        for a,d,t in K:X=s.yer(P+O*a);X[:,s.Y.ek]+=d+dz*t;G.append(X)
        return izgara(np.array(G),kapali,s.Y.ek)
    def cubuk(s,a,b,w,h,d=0.):         # iki düzlem noktası arasında kırık kenarlı çıta
        a,b=np.array(a,float),np.array(b,float);n=8;Q=np.array([a+(b-a)*t for t in np.linspace(0,1,n)]);t=nrm(b-a);o=np.array([t[1],-t[0]]);G=[]
        for u,v in((-1,-.6),(-1,.6),(-.6,1),(.6,1),(1,.6),(1,-.6)):X=s.yer(Q+o*u*w/2,d+v*h);G.append(X)
        D=izgara(np.array(G),False,s.Y.ek);return D
def izgara(G,kapali,ek):
    m,n=G.shape[:2];P=[]
    for i in range(m-1):
        for j in range(n if kapali else n-1):k=(j+1)%n;P+=[[G[i,j],G[i,k],G[i+1,k]],[G[i,j],G[i+1,k],G[i+1,j]]]
    P=np.array(P);nn=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);ok=np.linalg.norm(nn,axis=1)>1e-12;P,nn=P[ok],nn[ok]
    if nn[:,ek].sum()<0:P=P[:,::-1]
    return np.concatenate([P,smooth(P,48),P[...,:2]*0],2)
def dolgu(im,M):                      # çevredeki boyadan pürüzsüz doldur + ince tane
    H,W=im.shape[:2];y,x=np.where(M);no=-np.ones((H,W),int);no[y,x]=np.arange(len(y));y0,y1,x0,x1=y.min()-2,y.max()+3,x.min()-2,x.max()+3;yum=cv2.GaussianBlur(np.where(M[...,None]>0,0,im).astype(np.float32),(0,0),2)/np.maximum(cv2.GaussianBlur((1-M).astype(np.float32),(0,0),2),1e-3)[...,None];n=len(y);R=[];C=[];B=np.zeros((n,im.shape[2]))
    for dy,dx in((0,1),(0,-1),(1,0),(-1,0)):
        a,b=np.clip(y+dy,0,H-1),np.clip(x+dx,0,W-1);k=no[a,b];ic=k>=0;R.append(np.arange(n)[ic]);C.append(k[ic]);B[~ic]+=yum[a[~ic],b[~ic]]
    A=sparse.csr_matrix((-np.ones(sum(map(len,R))),(np.concatenate(R),np.concatenate(C))),(n,n))+sparse.eye(n)*4;Z=np.stack([spsolve(A.tocsc(),B[:,c]) for c in range(im.shape[2])],1);rn=np.random.default_rng(3).normal(0,1.6,n)[:,None] if im.max()>40 else 0;im[y,x]=np.clip(Z+rn,0,255)
y_alt=lambda c:1600                  # teker karosunun üst satırı (atlas alt şeridi)
def onar(ad,D,O):
    c=T[ad];s=open(f'{D}/{ad}.js').read();al=lambda k:base64.b64decode(re.search(r'\b%s:"(?:data:image/webp;base64,)?([^"]+)"'%k,s)[1]);M=oku(al('g'));col=np.array(Image.open(io.BytesIO(al('c'))).convert('RGB')).astype(float);orm=np.array(Image.open(io.BytesIO(al('o'))).convert('RGB')).astype(float)
    Y={n:yarim(*M[n]) for n in M if not n.startswith('teker')};tum=np.concatenate(list(Y.values()));on,yan=Yuzey(tum,2),Yuzey(tum,0)
    # yan aynalar
    for n in Y:
        # yalnız tamamı kutuda kalan kopuk parçalar (gövde sacına dokunma)
        P=Y[n][...,:3];ic=np.zeros(P.shape[:2],bool);l=parcalar(P)
        for i in range(l.max()+1):
            m=l==i;a,b=P[m].reshape(-1,3).min(0),P[m].reshape(-1,3).max(0)
            if any(a[0]>x0 and b[0]<x1 and a[1]>y0 and b[1]<y1 and a[2]>z0 and b[2]<z1 for x0,x1,y0,y1,z0,z1 in c['at']):ic[m]=True
        print(ad,n,'üçgen',len(P),'ayna çıkan',ic.any(1).sum(),*(np.r_[P[ic].min(0),P[ic].max(0)].round(2) if ic.any() else ''));Y[n]=Y[n][~ic.any(1)]
    # leke + fotoğraftaki kapı camı tek seferde boyaya döner; gerçek cam üstüne gelir
    M_=np.zeros((2048,2048),np.uint8);h=np.array(Polygon(np.array(c['kapi'],float)).buffer(c.get('tas',14),join_style=2).exterior.coords)
    for p in c['dol']+[h]:cv2.fillPoly(M_,[np.array(p,np.int32)],1)
    if ad=='kuzey':q=np.zeros_like(M_);q[325:560,1435:1500]=col[325:560,1435:1500].min(2)>120;M_|=cv2.dilate(q,np.ones((7,7),np.uint8))
    # öndeki parçanın fotoğrafı arkasındaki saca da basılmış: sac, parçasız bir kopyadan kaplanır (kopya, kullanılmayan teker karosuna yazılır)
    if ad=='kral':
        x0,y0,x1,y1=1120,690,1420,1120;hx,hy=1040,y_alt(col);kc=(slice(y0,y1),slice(x0,x1));g=np.zeros_like(M_);cv2.fillPoly(g,[np.array([(1182,722),(1262,716),(1342,724),(1342,1072),(1182,1072),(1182,1002),(1156,1002),(1156,800),(1182,800)],np.int32)],1);say=0
        for a,k in((col,1),(orm,2)):
            q=a.copy();dolgu(q,cv2.resize(g,(2048//k,2048//k),interpolation=cv2.INTER_NEAREST) if k>1 else g);a[hy//k:hy//k+(y1-y0)//k,hx//k:hx//k+(x1-x0)//k]=q[y0//k:y1//k,x0//k:x1//k]
        for n in Y:
            U=Y[n][...,6:8]*2048;b=np.stack([U.min(1),U.max(1)],1);t=((b[:,0,0]>x0+2)&(b[:,1,0]<x1-2)&(b[:,0,1]>y0+2)&(b[:,1,1]<y1-2));Y[n][t,:,6:8]+=np.array([hx-x0,hy-y0])/2048;say+=t.sum()
        print(ad,'temiz kopyadan kaplanan üçgen',say)
    dolgu(col,M_);dolgu(orm,cv2.resize(M_,(1024,1024),interpolation=cv2.INTER_NEAREST))
    # ön cam
    L=lambda Y,q:np.array([next(X for X in (Y.px((p[0]+k*4,p[1])) for k in range(60)) if X is not None) for p in q]);   # orta çizginin öte yanına düşen piksel ortaya kayar
    X=L(on,c['on']);q=X[:,:2];print(ad,'ön cam',q.round(2).tolist())
    if c['orta']==2:q[0,0]=q[-1,0]=max(.035,min(q[0,0],q[-1,0]));P=yuvar(q,c['r']);kap=True
    else:q[0]=[0,q[0,1]];q[-1]=[0,q[-1,1]];P=yuvar(q,c['r'],False);kap=False
    C=Cam(on,P,True,ad+' ön');gl={};fit=[C.fitil(kap)];gl['cam_on']=C.cam()
    if c['orta']==1:w=.022;G=[]; e=1e-3;a,b=P[0,1],P[-1,1];B=C.cubuk((0,a+.01),(0,b-.01),w*2,.010,.004);k=yarim(B[...,:3].reshape(-1,3),B[...,3:6].reshape(-1,3),B[...,6:8].reshape(-1,2),np.arange(len(B)*3).reshape(-1,3));fit.append(k)
    k,a,b=L(on,c['sil'])[:,:2];o=(a+b)/2;fit+=[C.cubuk(a,b,.016,.012,.020),C.cubuk(a,b,.007,.010,.036),C.cubuk(k,o,.017,.007,.050),C.cubuk(k+[-.02,0],k+[.02,0],.045,.028,.020)];gl['fit_on']=np.concatenate(fit)
    # kapı camı
    yan.ada(np.mean(c['kapi'],0));q=L(yan,c['kapi'])[:,[2,1]];q=np.array(Polygon(q).intersection(Polygon(c['P']).buffer(-.040)).exterior.coords)[:-1];q=q[np.linalg.norm(q-np.roll(q,1,0),axis=1)>.02];print(ad,'kapı camı',q.round(2).tolist());K=Cam(yan,yuvar(q,c['kr']),False,ad+' kapı');fit=[K.fitil(True,.026)];gl['cam_kapi']=K.cam()
    if c['cita']:a,b=L(yan,c['cita'])[:,[2,1]];fit.append(K.cubuk(a,b,.026,.009,.003))
    gl['fit_kapi']=np.concatenate(fit)
    R={n:paket(ayna(Y[n])) for n in Y};R.update({n:M[n] for n in M if n.startswith('teker')});R.update({n:paket(gl[n]) for n in gl});print(ad,{n:len(v[3]) for n,v in R.items()})
    glb(R,f'{O}/{ad}.glb');b6=lambda b:base64.b64encode(b).decode()
    def wp(a,q):b=io.BytesIO();Image.fromarray(np.clip(a,0,255).round().astype(np.uint8)).save(b,'webp',quality=q,method=6);return b.getvalue()
    open(f'{O}/{ad}.js','w').write('(window.TIRV=window.TIRV||{}).%s={g:"%s",\nc:"data:image/webp;base64,%s",\no:"data:image/webp;base64,%s"};\n'%(ad,b6(open(f'{O}/{ad}.glb','rb').read()),b6(wp(col,86)),b6(wp(orm,74))));os.remove(f'{O}/{ad}.glb')
if __name__=='__main__':
    for a in sys.argv[3:] or T:onar(a,sys.argv[1],sys.argv[2])
