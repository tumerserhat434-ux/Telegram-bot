# 2. adım: camları kes (yerine düzgün cam + lastik fitil), iyi yanı seç, sadeleştir, aç (UV), yazı ve lambaları ekle -> <çıktı>/iki.npz
# python iki.py <ayar.json> <ad> <çıktı klasörü>
import sys,os,json;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy.spatial import Delaunay
from ortak import *
from ham import yuva,gorunur
from shapely.geometry import Polygon,Point
from shapely import contains_xy
class Path:
    def __init__(s,C):s.p=Polygon(C).buffer(0)
    def contains_points(s,q):return contains_xy(s.p,q[:,0],q[:,1])
A=json.load(open(sys.argv[1]))[sys.argv[2]];O=sys.argv[3];D=np.load(O+'/bir.npz');P,N,F,U=D['P'].copy(),D['N'].copy(),D['F'],D['U'];nr=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
if A['yan']<0:P[:,0]*=-1;N[:,0]*=-1;F=F[:,::-1]
T=np.concatenate([P,N,U],1)[F]            # üçgen çorbası: [n,3,8]
def yuvarla(L,r,n=6):
    L=np.array(L,float);R=[]
    for i in range(len(L)):
        a,b,c=L[i-1],L[i],L[(i+1)%len(L)];u,v=a-b,c-b;lu,lv=np.linalg.norm(u),np.linalg.norm(v);q=min(r,lu*.45,lv*.45);p0,p1=b+u/lu*q,b+v/lv*q
        for t in np.linspace(0,1,n):R.append((1-t)**2*p0+2*t*(1-t)*b+t*t*p1)
    return np.array(R)
def bol(T,ax,p,q):      # her üçgeni p->q doğrusuna göre ayır: (sol, sağ)
    e=q-p;d=e[0]*(T[...,ax[1]]-p[1])-e[1]*(T[...,ax[0]]-p[0]);S=(d>=-1e-9).all(1);R=(d<=1e-9).all(1)&~S;m=~S&~R;sl,sg=[T[S]],[T[R]]
    for t,k in zip(T[m],d[m]):
        a,b=[],[]
        for i in range(3):
            j=(i+1)%3
            if k[i]>=0:a.append(t[i])
            if k[i]<=0:b.append(t[i])
            if k[i]*k[j]<0:
                w=t[i]+(t[j]-t[i])*k[i]/(k[i]-k[j]);a.append(w);b.append(w)
        for L,H in((a,sl),(b,sg)):
            if len(L)>2:H.append(np.array([[L[0],L[i],L[i+1]] for i in range(1,len(L)-1)]))
    return np.concatenate(sl),np.concatenate(sg)
for z1,y0_,k_ in A.get('bas',[]):
    m=(T[...,2]<z1)&(T[...,1]>y0_);T[...,1]=np.where(m,y0_+(T[...,1]-y0_)*k_,T[...,1])
OUT={}
# istenmeyen parça (kutunun içinde kalan üçgenler): [x0,x1,y0,y1,z0,z1]
for b in A.get('sil3',[]):T=T[~np.all([(T[...,i]>=b[2*i])&(T[...,i]<=b[2*i+1]) for i in range(3)],0).all(1)]
# yalnız bir yanda duran parça (şnorkel gibi): kutudaki, öbür yanda karşılığı olmayan üçgenler aynalanmadan saklanır
TEK=T[:0]
if A.get('tek'):
    from scipy.spatial import cKDTree
    c=T[...,:3].mean(1);v=T[T[...,0].min(1)>0][...,:3].reshape(-1,3)*[-1,1,1];m=np.zeros(len(T),bool)
    for b in A['tek']:m|=np.all([(c[:,i]>=b[2*i])&(c[:,i]<=b[2*i+1]) for i in range(3)],0)
    i=np.where(m)[0];TEK=T[i[cKDTree(v).query(c[i])[0]>.02]];print('tek yanlı',len(TEK))
# yarım: x=0'dan kes
a,b=bol(T,(0,1),np.array([0,0.]),np.array([0,-1.]));T=a if a[...,0].mean()>0 else b
# bozuk, üst üste binmiş sacın önüne temiz, kaburgalı levha: [x1,y0,y1,z,[u0,v0,u1,v1] temiz boya örneği,[kaburga x...]]
for x1,y0_,y1_,z0,uv,kb_ in A.get('levha',[]):
    X_,Y_=np.meshgrid(np.linspace(0,x1,75),np.linspace(y0_,y1_,45),indexing='ij');s_=lambda q:np.clip(q,0,1)**2*(3-2*np.clip(q,0,1));H=sum(s_((.045-np.abs(X_-k))/.016) for k in kb_)*s_((Y_-y0_-.05)/.03)*s_((y1_-.05-Y_)/.03);Z_=z0-.014*H+.05*(1-s_((x1-X_)/.02))+.05*(1-s_((y1_-Y_)/.02));gx,gy=np.gradient(Z_,X_[:,0],Y_[0]);q=np.stack([X_,Y_,Z_,*np.moveaxis(nr(np.stack([gx,gy,-np.ones_like(gx)],-1)),-1,0),uv[0]+(uv[2]-uv[0])*X_/x1,uv[1]+(uv[3]-uv[1])*(Y_-y0_)/(y1_-y0_)],-1);a,b,c,d=q[:-1,:-1],q[1:,:-1],q[1:,1:],q[:-1,1:]
    T=T[~((T[...,0].max(1)<x1)&(T[...,1].min(1)>y0_)&(T[...,1].max(1)<y1_+.03)&(T[...,2].min(1)>z0-.01)&(T[...,2].max(1)<z0+.06))];T=np.concatenate([T,np.stack([a,c,b],-2).reshape(-1,3,8),np.stack([a,d,c],-2).reshape(-1,3,8)])
def terim(a,b,sim):return np.stack([np.ones_like(a),b,a*a,b*b,a*a*b],1) if sim else np.stack([np.ones_like(a),a,b,a*a,a*b,b*b],1)
def cam(ad,eks,L,r,sim=0,alt=.35,kol=None,ic=-.006):
    """eks: 'x' yan, 'z' ön, '-z' arka. L düzlem çokgeni (x: [z,y], z: [x,y])"""
    global T
    ax={'x':(2,1),'z':(0,1),'-z':(0,1)}[eks];di={'x':0,'z':2,'-z':2}[eks];s=-1 if eks=='-z' else 1;C=yuvarla(L,r)
    acik=0
    if sim:      # yarım: orta çizgide açık kalır
        k=np.argmin(np.where((C[:,0]>0)&(np.roll(C[:,0],1)<=0),0,1));C=np.roll(C,-k,0);C=C[C[:,0]>0];C=np.concatenate([[[0,C[0,1]]],C,[[0,C[-1,1]]]]);acik=1
    if (np.roll(C,-1,0)[:,0]*C[:,1]-C[:,0]*np.roll(C,-1,0)[:,1]).sum()>0:C=C[::-1]     # sol = içeri
    # alana göre eşit nokta serp (cam az ama büyük üçgenlidir)
    c=C.mean(0);t=T[(T[...,ax].min(1)<C.max(0)).all(1)&(T[...,ax].max(1)>C.min(0)).all(1)];w=np.linalg.norm(np.cross(t[:,1,:3]-t[:,0,:3],t[:,2,:3]-t[:,0,:3]),axis=1);rg=np.random.default_rng(1);i=rg.choice(len(t),40000,p=w/w.sum());u=rg.random((40000,2));u=np.where(u.sum(1,keepdims=True)>1,1-u,u);V=t[i,0]+(t[i,1]-t[i,0])*u[:,:1]+(t[i,2]-t[i,0])*u[:,1:];m=Path((C-c)*.93+c).contains_points(V[:,ax])&(V[:,3+di]*s>.3);X=V[m];d=X[:,di]*s;en=0;xa,xb=X[:,ax[0]],X[:,ax[1]];Mt=terim(xa,xb,sim)[:,:(5 if sim else 3)]     # ransac: en çok noktanın oturduğu yüzey
    for _ in range(500):
        i=rg.integers(0,len(X),Mt.shape[1]);
        try:k=np.linalg.solve(Mt[i],d[i])
        except np.linalg.LinAlgError:continue
        e=np.abs(Mt@k-d)<(.02 if sim else .012);c0=e.sum()
        if c0>en:en,ok=c0,e
    for e in(.02,.014,.010,.008,.008):
        M=terim(X[ok][:,ax[0]],X[ok][:,ax[1]],sim);k=np.linalg.lstsq(M,d[ok],rcond=None)[0];f=terim(X[:,ax[0]],X[:,ax[1]],sim)@k;ok=np.abs(d-f)<e
    der=lambda q:terim(q[:,0],q[:,1],sim)@k;print(ad,'yüzey artığı mm %.1f'%(1e3*np.sqrt(np.mean((d-f)[ok]**2))),'uyan',ok.mean().round(2))
    # yalnız cama ait derinlikteki üçgenler kesilir (silecek, ayna önde kalır)
    td=T[...,di]*s-der(T.reshape(-1,8)[:,ax]).reshape(-1,3);b0,b1=C.min(0),C.max(0);q=T[...,ax];bk=np.linalg.norm(T[...,:3]-np.roll(T[...,:3],1,1),axis=2).max(1);sec=((td<.009).all(1)|(bk>.12)&(td<.05).all(1)&(np.abs(td.mean(1))<.02))&(td>-alt).all(1)&(q.max(1)>b0).all(1)&(q.min(1)<b1).all(1);ka=[T[~sec]];cur=T[sec]
    for i in range(len(C)):
        if not len(cur):break
        cur,ds=bol(cur,ax,C[i],C[(i+1)%len(C)]);ka.append(ds)
    T=np.concatenate(ka);print('  kesilen',len(cur),'cam derinliği',(der(C)*s).min().round(2),(der(C)*s).max().round(2))
    # cam yüzeyi
    g=.05;G=np.stack(np.meshgrid(np.arange(b0[0],b1[0],g),np.arange(b0[1],b1[1],g)),-1).reshape(-1,2);G=G[Path((C-c)*.96+c).contains_points(G)];Q=np.concatenate([C,G]);t=Delaunay(Q).simplices;t=t[Path(C).contains_points(Q[t].mean(1))]
    def u3(q,o):
        R=np.zeros((len(q),3));R[:,ax[0]],R[:,ax[1]]=q[:,0],q[:,1];R[:,di]=(der(q)+o)*s;return R
    def nor(q):
        e=1e-3;R=np.zeros((len(q),3));R[:,ax[0]]=-(der(q+[e,0])-der(q-[e,0]))/2/e;R[:,ax[1]]=-(der(q+[0,e])-der(q-[0,e]))/2/e;R[:,di]=s;return nr(R)
    X=u3(Q,ic);n=nor(Q);w=np.cross(X[t[:,1]]-X[t[:,0]],X[t[:,2]]-X[t[:,0]]);t[(w[:,di]*s<0)]=t[(w[:,di]*s<0)][:,::-1]
    OUT.setdefault('cam_'+kol,[]).append(np.concatenate([X,n,Q*0],1)[t])
    # lastik fitil: kenar boyunca yarım yuvarlak şerit
    pr=[(.004,-.012),(.0045,.002),(-.004,.0075),(-.013,.006),(-.017,-.001),(-.018,-.012)]   # (dışa, yükseklik)
    kn=np.roll(C,-1,0)-np.roll(C,1,0);
    if acik:kn[0]=C[1]-C[0];kn[-1]=C[-1]-C[-2]
    dis=nr(np.stack([-kn[:,1],kn[:,0]],1))
    if ((C-c)*dis).sum()<0:dis=-dis
    R=[];
    for o,h in pr:
        q=C+dis*o;R.append(u3(q,h))
    R=np.stack(R,1);M=len(C);fN=np.zeros_like(R);tr=[]
    for i in range(M):
        j=(i+1)%M
        if acik and j==0:continue
        for a in range(len(pr)-1):
            for x in((( i,a),(j,a),(j,a+1)),((i,a),(j,a+1),(i,a+1))):
                w=np.cross(R[x[1]]-R[x[0]],R[x[2]]-R[x[0]]);tr.append(x)
                for y in x:fN[y]+=w
    fN=nr(fN);sg=np.sign((fN[:,2]*nor(C)).sum());fN*=sg
    OUT.setdefault('fit_'+kol,[]).append(np.array([[np.r_[R[y],fN[y],0,0] for y in (x if sg>0 else x[::-1])] for x in tr]))
    return u3
for c in A['cam']:cam(**c)
# ayna düzlemine oturt
T[...,0]=np.maximum(T[...,0],0);m=np.abs(T[...,0])<2e-4;T[...,0][m]=0
w=np.linalg.norm(np.cross(T[:,1,:3]-T[:,0,:3],T[:,2,:3]-T[:,0,:3]),axis=1);T=T[w>1e-10];T=T[~(T[...,0]<1e-5).all(1)];q=A['teker'][0];T=np.concatenate([T,TEK,yuva(T,q[0]*A['olcek'][2]+A['olcek'][3],q[1]*A['olcek'][1],q[1]*A['olcek'][2],A.get('duvar',.42),D['c'])]);print('yarım gövde',len(T))
def kay(T):
    V=T.reshape(-1,8);k,i,v=np.unique(np.round(V[:,:3]/2e-5).astype(np.int64),axis=0,return_index=True,return_inverse=True);F=v.reshape(-1,3);F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])];return V[i,:3],F
V=T.reshape(-1,8);np.savez(O+'/yuksek.npz',T=T.astype('f4'))
Pk,Fk=kay(T);bos();o=ag('az',Pk,Fk);bpy.context.view_layer.objects.active=o;o.select_set(True);vg=o.vertex_groups.new(name='k')
vg.add(np.where((np.abs(Pk[:,0])<1e-4))[0].tolist(),1.,'REPLACE')
d=o.modifiers.new('d','DECIMATE');d.ratio=A.get('ucgen',34000)/len(Fk);d.vertex_group='k';d.vertex_group_factor=.6;d.invert_vertex_group=True;bpy.ops.object.modifier_apply(modifier='d')
me=o.data;co=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',co);co=co.reshape(-1,3);co[np.abs(co[:,0])<.004,0]=0;me.vertices.foreach_set('co',co.ravel());me.update();print('sade',len(me.polygons))
me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool));me.set_sharp_from_angle(angle=.7)
# uzun ince üçgenler düz sacda gölge çizgisi yapmasın: köşe normali büyük yüzlere göre ağırlıklı
d=o.modifiers.new('n','WEIGHTED_NORMAL');d.keep_sharp=True;d.weight=100;d.mode='FACE_AREA';bpy.ops.object.modifier_apply(modifier='n');me=o.data
fi=np.empty(len(me.polygons)*3,'i4');me.loops.foreach_get('vertex_index',fi);fi=fi.reshape(-1,3);X=G(co);ln=np.empty(len(me.loops)*3,'f4');me.corner_normals.foreach_get('vector',ln);ln=G(ln.reshape(-1,3)).reshape(-1,3,3)
# görünmeyen yüzler atılır, az görünenlere küçük pay düşer
w=X[fi].mean(1);g=gorunur(X.astype(float),fi);tut=g>A.get('gizli',.004);ar=np.linalg.norm(np.cross(X[fi[:,1]]-X[fi[:,0]],X[fi[:,2]]-X[fi[:,0]]),axis=1)/2;print('gizli atılan',(~tut).sum(),'alan m2',ar[~tut].sum().round(2));kb=A['kabin'];ks=(w[:,2]>kb[0])&(w[:,1]>kb[1]);pay=np.where(ks,1.,np.where((np.abs(w[:,0])<.75)&(w[:,2]<2.9)&(w[:,2]>-3),.42,.62));pay[ks&(g<.2)]=.6;pay[ks&(w[:,2]<kb[2])]=.7
import xatlas
at=xatlas.Atlas();gr=[];KM=[]
for p in np.unique(pay[tut]):
    m=tut&(pay==p);vv,ii=np.unique(fi[m],return_inverse=True);KM.append(((X[vv]*p).astype('f4'),ii.reshape(-1,3).astype('u4')));at.add_mesh(*KM[-1]);gr.append((m,vv))
co_=xatlas.ChartOptions();co_.max_iterations=2;co_.normal_deviation_weight=.8;co_.max_cost=5;co_.normal_seam_weight=1.;co_.roundness_weight=.01;co_.straightness_weight=3.;po=xatlas.PackOptions();po.resolution=0;po.padding=2;po.bruteForce=False;po.rotate_charts=True;
# tek kare sayfaya sığan en yüksek çözünürlük
def bas(t):
    p=xatlas.PackOptions();p.resolution=2048;p.padding=2;p.rotate_charts=True;p.texels_per_unit=t;b=xatlas.Atlas()
    for m,v in KM:b.add_mesh(m,v)
    b.generate(co_,p);return b
t=np.sqrt(2048**2*.80/sum((np.linalg.norm(np.cross(m[v[:,1]]-m[v[:,0]],m[v[:,2]]-m[v[:,0]]),axis=1)/2).sum() for m,v in KM))
while 1:
    at=bas(t)
    if at.atlas_count==1:break
    t*=.96
print('texel/m %.0f'%t,'atlas',at.width,at.height,'doluluk %.2f'%at.utilization,'parça',at.chart_count)
L=[]
for i,(m,vv) in enumerate(gr):
    vm,ii,uv=at[i];uv=uv/np.array([1,1]) if uv.max()<=1.001 else uv/np.array([at.width,at.height]);L.append(np.concatenate([X[fi[m]],ln[m],uv[ii.astype(int)]],2))
L=np.concatenate(L);L[...,7]*=.965
a3=np.linalg.norm(np.cross(L[:,1,:3]-L[:,0,:3],L[:,2,:3]-L[:,0,:3]),axis=1).sum()/2;e1,e2=L[:,1,6:]-L[:,0,6:],L[:,2,6:]-L[:,0,6:];au=np.abs(e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0]).sum()/2;print('alan m2 %.1f uv dolu %.2f  piksel/m %.0f'%(a3,au,2048*np.sqrt(au/a3)))
np.savez(O+'/iki.npz',govde=L.astype('f4'),**{k:np.concatenate(v).astype('f4') for k,v in OUT.items()});print({k:sum(len(q) for q in v) for k,v in OUT.items()})
# göz: camsız gövde
