# Fotoğraftan modelleme: şekil ölçülen kesitlerden kurulur, yüzeyi fotoğrafın kendisi kaplar (izdüşüm)
import sys,os,json,numpy as np,cv2
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kamera import proj,rot,C0
import mapbox_earcut as ear
from shapely.geometry import Polygon
from shapely.ops import unary_union
A=2048
def nrm(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
class Tir:
    def __init__(s,k,img,cam,crop,zk=0.,yk=1.,boya=(0,0,100,100),koyu=(0,0,50,50)):
        s.k=k;s.cam=np.array(cam);s.im=cv2.imread(img);s.crop=crop;s.zk=zk;s.kes=[];s.T=[];s.cam_poly=[];s.mrough=[];s.far=[];s.maskeler=[];s.sil=[];s.zs=1.;s.kmetal=0;s.cift=None
        f,a,b,c,tx,ty,tz=s.cam;R=rot(a,b,c);s.eye=(-np.array([tx,ty,tz])*[1,1,-1])@R
        s.sw={'boya':boya,'koyu':koyu};s.sc=A/(crop[2]-crop[0]);s.H=int(round((crop[3]-crop[1])*s.sc));s.th=(A-s.H-8)
        s.ts=min(s.th,2048//4)-8   # karo boyu
    def ray(s,p):
        f,a,b,c,tx,ty,tz=s.cam;R=rot(a,b,c);S=np.array([1,1,-1.]);t=np.array([tx,ty,tz]);return s.eye,(np.array([(p[0]-C0[0])/f,-(p[1]-C0[1])/f,1.])*S)@R
    def L(s,p,ax,val): o,v=s.ray(p);i='xyz'.index(ax);return o+v*(val-o[i])/v[i]
    def uvp(s,X): p=proj(s.cam,X);return np.stack([(p[:,0]-s.crop[0])*s.sc/A,(p[:,1]-s.crop[1])*s.sc/A],1),p
    def uvs(s,X,n,sw):     # karo: baskın eksene göre düzlemsel
        i=['boya','koyu','on','arka'].index(sw);t=s.ts;a=np.abs(n);w=2.7
        if a[1]>=a[0] and a[1]>=a[2]:q=np.stack([X[:,0]/w+.5,(X[:,2]-X[:,2].mean())/w/1.6+.5],1)
        elif a[0]>=a[2]:q=np.stack([(X[:,2]-X[:,2].mean())/w/1.6+.5,1-X[:,1]/w/1.3],1)
        else:q=np.stack([X[:,0]/w+.5,1-X[:,1]/w/1.3],1)
        if s.cift and i==0 and a[1]>=max(a[0],a[2]):q[:,1]=np.clip(q[:,1],0,1)*.5 if X[:,1].mean()>s.cift[1] else .6+np.clip(q[:,1],0,1)*.38
        q=np.clip(q,.01,.99);return np.stack([(i*A/4+4+q[:,0]*t)/A,(s.H+4+q[:,1]*t)/A],1)
    def tri(s,V,F,sw='boya',mir=True,foto=True,esik=.1,grp='govde',kes=True,ozon=True,mat=0,maxe=.22):
        """V,F: x>=0 yarısı (ya da tamamı); mir: x<0 aynası da eklenir"""
        V=np.array(V,float);F=np.array(F,int);P=V[F]
        # uzun kenarları böl (izdüşüm UV'si düzgün kalsın)
        for _ in range(8):
            e=np.linalg.norm(P-np.roll(P,-1,1),axis=2);m=e.max(1)>maxe*1.0
            if not m.any():break
            Q=P[m];j=e[m].argmax(1);r=np.arange(len(Q));a,b,c=Q[r,j],Q[r,(j+1)%3],Q[r,(j+2)%3];h=(a+b)/2
            P=np.concatenate([P[~m],np.stack([a,h,c],1),np.stack([h,b,c],1)])
        if kes and s.kes:P=s.clip(P)
        n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);ok=np.linalg.norm(n,axis=1)>1e-9;s.T.append(dict(P=P[ok],sw=sw,mir=mir,foto=foto,esik=esik,grp=grp,mat=mat,ozon=ozon))
    def clip(s,P):
        out=[];pp=proj(s.cam,P.reshape(-1,3)).reshape(-1,3,2);Z=unary_union([Polygon(k).buffer(0) for k in s.kes]);
        n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);vis=np.einsum('ij,ij->i',n,s.eye-P.mean(1))>0
        for t,q,v in zip(P,pp,vis):
            T=Polygon(q)
            if not v or not T.is_valid or T.area<1e-3 or not T.intersects(Z):out.append(t);continue
            D=T.difference(Z)
            for g in getattr(D,'geoms',[D]):
                if g.is_empty or g.geom_type!='Polygon' or g.area<1:continue
                rs=[np.array(g.exterior.coords)[:-1]]+[np.array(h.coords)[:-1] for h in g.interiors];v2=np.concatenate(rs);I=ear.triangulate_float64(v2,np.cumsum([len(r) for r in rs]).astype(np.uint32)).reshape(-1,3)
                M=np.array([[q[0,0],q[1,0],q[2,0]],[q[0,1],q[1,1],q[2,1]],[1,1,1]]);bc=np.linalg.solve(M,np.vstack([v2.T,np.ones(len(v2))])).T;X=bc@t
                for i in I:
                    w=X[i]
                    if np.dot(np.cross(w[1]-w[0],w[2]-w[0]),np.cross(t[1]-t[0],t[2]-t[0]))<0:w=w[::-1]
                    out.append(w)
        return np.array(out)
    def grid(s,G,**k):
        G=np.array(G,float);m,n=G.shape[:2];F=[]
        for i in range(m-1):
            for j in range(n-1):a=i*n+j;F+=[[a,a+1,a+n+1],[a,a+n+1,a+n]]
        s.tri(G.reshape(-1,3),F,**k)
    # yuvarlatılmış kutu kesitlerinden kabin/kaput: satır=(y, z_orta, x_köşe, z_köşe, x_yan, z_yan, z_arka[, x_arka])
    def loft(s,rows,cap=None,taban=False,nf=6,nc=5,ns=8,arka=True,bow=2.2,**k):
        G=[]
        for r in rows:
            y,zc,xk,zk,xs,zs,zb=r[:7];xb=r[7] if len(r)>7 else xs-.02;R=[]
            for i in range(nf):t=i/nf;R.append((xk*t,y,zc-(zc-zk)*t**bow))
            for i in range(nc):   # köşe: çeyrek üs-elips, ön yüze ve yana teğet
                t=i/nc*np.pi/2;R.append((xk+(xs-xk)*np.sin(t),y,zs+(zk-zs)*np.cos(t)))
            for i in range(ns+1):t=i/ns;R.append((xs+(xb-xs)*t,y,zs+(zb+.05-zs)*t))
            if arka:R+=[(xb-.015,y,zb+.015),(xb-.05,y,zb)]
            G.append(R)
        G=np.array(G)
        s.grid(G,**k)
        K=G
        if cap is not None:            # tavan: son kesit merkeze doğru daralır; cap=[(ölçek, dy)...]
            T=G[-1];c=np.array([0,0,(T[:,2].max()+T[:,2].min())/2]);C=[T]
            for q,dy in cap:C.append((T-c)*[q,1,q]+c+[0,dy,0])
            K=np.concatenate([G,np.array(C)[1:]]);s.grid(C,**k)
        if arka:
            B=K[:,-1:];s.grid(np.concatenate([B,B*[.5,1,1],B*[0,1,1]],1),**{**k,'foto':False})
    # boyuna kesitler (kaput): sec=(z,[(x,y)... ortadan aşağı]); on: ön yüzü kapat
    def boyuna(s,secs,on=True,**k):
        G=np.array([[(x,y,z) for x,y in p] for z,p in secs]);s.grid(G,**k)
        if on:
            T=G[0];M=T*[0,1,1];s.grid(np.stack([M,T*[.5,1,1],T]),**k)
    # ön çamurluk: (z,y) yayı boyunca enine kesit
    def camurluk(s,yay,x0,x1,m=(1.9,.52),h=.08,**k):
        k.setdefault('ozon',False)
        G=[]
        for z,y in yay:
            d=nrm(np.array([z-m[0],y-m[1]]));w=x1-x0
            G.append([(x0+w*a,y+d[1]*b,z+d[0]*b) for a,b in((0,h),(.5,h*.9),(.82,h*.4),(.96,-.01),(1,-.06),(.97,-.1))])
        s.grid(np.array(G),**k)
    def tup(s,cx,cy,r,z0,z1,n=20,**k):         # z boyunca depo
        G=[];b=.05
        for z,q in((z1,.0),(z1,r-b),(z1-b,r),(z0+b,r),(z0,r-b),(z0,0)):G.append([(cx+np.cos(t)*q,cy+np.sin(t)*q,z) for t in np.linspace(0,2*np.pi,n+1)])
        s.grid(np.array(G)[:,::-1],kes=False,**k)
    # görüntüde çizilen çokgen, verilen düzleme oturtulur; t: içe doğru kalınlık
    def plaka(s,poly,ax,val,t=.03,arka=False,**k):
        X=np.array([s.L(p,ax,val if np.isscalar(val) else val[i]) for i,p in enumerate(poly)]);q=np.array(poly,float);I=ear.triangulate_float64(q,np.array([len(q)],np.uint32)).reshape(-1,3);F=[]
        for i in I:
            n=np.cross(X[i[1]]-X[i[0]],X[i[2]]-X[i[0]]);F.append(i if n@(s.eye-X[i].mean(0))>0 else i[::-1])
        s.tri(X,F,kes=False,**k);d=np.zeros(3);d['xyz'.index(ax)]=-t;m=len(X);Y=np.concatenate([X,X+d]);c=X.mean(0);E=[]
        ar=np.sign(np.sum(q[:,0]*np.roll(q[:,1],-1)-np.roll(q[:,0],-1)*q[:,1]))
        for i in range(m):
            j=(i+1)%m;f=[[i,j,j+m],[i,j+m,i+m]];E+=f if ar<0 else [g[::-1] for g in f]
        kk={**k,'foto':False};s.tri(Y,E,kes=False,**kk)
        if arka:s.tri(X+d,[f[::-1] for f in F],kes=False,**kk)
    def kutu(s,a,b,r=.03,yuz='oust',**k):       # köşesi kırık kutu a..b
        a,b=np.array(a,float),np.array(b,float);x0,y0,z0=a;x1,y1,z1=b
        S=[(x0,z1),(x1-r,z1),(x1,z1-r),(x1,z0+r),(x1-r,z0),(x0,z0)];G=[]
        for y,q in((y0,r),(y0+r,0),(y1-r,0),(y1,r)):G.append([(x-(q if x>x0 else 0),y,z+(q if z<z0+r*1.5 else -q if z>z1-r*1.5 else 0)) for x,z in S])
        s.grid(G,kes=False,**k);t=G[-1];s.tri(t,[[0,i+1,i] for i in range(1,5)],kes=False,**k);t=G[0];s.tri(t,[[0,i,i+1] for i in range(1,5)],kes=False,**k)
    def boru(s,pts,r,n=8,**k):                 # polyline boru
        pts=np.array(pts,float);G=[];up=np.array([0.13,.97,.2])
        for i,p in enumerate(pts):
            d=nrm(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]);u=nrm(np.cross(d,up)) if abs(d@nrm(up))<.95 else nrm(np.cross(d,[1,0,0]));w=np.cross(d,u);rr=r[i] if not np.isscalar(r) else r
            G.append([p+(u*np.cos(t)+w*np.sin(t))*rr for t in np.linspace(0,-2*np.pi,n+1)])
        a=np.array(G);m_=len(a)//2-1 if len(a)>2 else 0;e=a[m_+1,0]-a[m_,0];nn=np.cross(a[m_,1]-a[m_,0],a[m_+1,1]-a[m_,0])
        if nn@(a[m_,0]-pts[m_])<0:G=[g[::-1] for g in G]
        G=[[g*0+p for g,p in [(np.array(q),pts[0]) for q in G[0]]]]+G+[[pts[-1]]*(n+1)];s.grid(G,kes=False,maxe=k.pop('maxe',.5),**k)
    def bitir(s,ad,out,teker,q=82,lam=(),yumusak=42,camlar=(),krom=(),boyaPoly=(),mat_=(),kaput=()):
        # --- geometri: ayna, UV, yumuşak normal
        VV,UU,grp=[],[],[]
        for t in s.T:
            P=t['P'];n=nrm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]));c=P.mean(1);v=nrm(s.eye-c);d=np.einsum('ij,ij->i',n,v)
            def uv(P,n,d):
                u=np.zeros(P.shape[:2]+(2,));vis=t['foto']&(d>t['esik']);
                if vis.any():u[vis]=s.uvp(P[vis].reshape(-1,3))[0].reshape(-1,3,2)
                for i in np.where(~vis)[0]:u[i]=s.uvs(P[i],n[i],t['sw'])
                return u
            U=uv(P,n,d);VV.append(P);UU.append(U);grp+=[t['grp']]*len(P)
            if t['mir']:
                Q=P[:,::-1]*[-1,1,1];U2=U[:,::-1].copy()
                if t['foto']:                       # ön yüz iki yanda da gerçekten görünüyor: kendi pikselini kullan
                    n2=n*[-1,1,1];d2=np.einsum('ij,ij->i',n2,nrm(s.eye-Q.mean(1)));fr=(n[:,2]>.8)&(d2>.3)&(t['grp']!='yan')&t['ozon']
                    if fr.any():U2[fr]=s.uvp(Q[fr].reshape(-1,3))[0].reshape(-1,3,2)
                VV.append(Q);UU.append(U2);grp+=[t['grp']]*len(Q)
        P=np.concatenate(VV);U=np.concatenate(UU);grp=np.array(grp);P=s.son(P)
        N=smooth(P,yumusak);s.tris=len(P);s.im_atlas(teker,out,ad,q,camlar,krom,mat_)
        gl={}
        for g in np.unique(grp):
            m=grp==g;gl[g]=weld(P[m],N[m],U[m])
        return gl
    def son(s,P): return np.asarray(P,float)*[1,1,s.zs]+[0,0,s.zk+1.9*(1-s.zs)]
    # --- doku atlası
    def im_atlas(s,teker,out,ad,q,camlar,krom,mat_):
        x0,y0,x1,y1=s.crop
        if s.sil:              # cama düşen ayna gibi lekeleri doldur
            g=np.zeros(s.im.shape[:2],np.uint8)
            for r in s.sil:cv2.fillPoly(g,[np.array(r,np.int32)],255)
            a=cv2.resize(s.im,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA);a=cv2.inpaint(a,(cv2.resize(g,(a.shape[1],a.shape[0]))>0).astype(np.uint8),6,cv2.INPAINT_TELEA);a=cv2.resize(a,(s.im.shape[1],s.im.shape[0]),interpolation=cv2.INTER_CUBIC);w=cv2.GaussianBlur(g,(0,0),2)[...,None]/255.;s.im=(s.im*(1-w)+a*w).astype(np.uint8)
        im=s.im.copy();m=np.full(im.shape[:2],cv2.GC_PR_BGD,np.uint8)
        # arka plan: düz gri zeminden ayır, dışarıya en yakın gövde rengini yay
        sm=cv2.resize(im,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA);mm=np.full(sm.shape[:2],cv2.GC_PR_BGD,np.uint8);X=[];
        for t in s.T:
            if t['foto']:
                n=np.cross(t['P'][:,1]-t['P'][:,0],t['P'][:,2]-t['P'][:,0]);vis=np.einsum('ij,ij->i',n,s.eye-t['P'].mean(1))>0;X.append(proj(s.cam,t['P'][vis].reshape(-1,3)).reshape(-1,3,2))
                if t['mir'] and t['grp']!='yan' and t['ozon']:
                    Q=t['P'][:,::-1]*[-1,1,1];n=nrm(np.cross(Q[:,1]-Q[:,0],Q[:,2]-Q[:,0]));d=np.einsum('ij,ij->i',n,nrm(s.eye-Q.mean(1)));w=(n[:,2]>.8)&(d>.3);X.append(proj(s.cam,Q[w].reshape(-1,3)).reshape(-1,3,2))
        cov=np.zeros(sm.shape[:2],np.uint8);X=np.concatenate(X)*.25
        for t in X:cv2.fillConvexPoly(cov,np.round(t).astype(np.int32),1)
        mm[cov>0]=cv2.GC_PR_FGD;mm[cv2.erode(cov,np.ones((13,13)))>0]=cv2.GC_FGD;mm[cv2.dilate(cov,np.ones((25,25)))==0]=cv2.GC_BGD
        cv2.grabCut(sm,mm,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK);fg=((mm==1)|(mm==3)).astype(np.uint8);fg=cv2.erode(fg,np.ones((3,3)));fg=cv2.resize(fg,(im.shape[1],im.shape[0]),interpolation=cv2.INTER_NEAREST)
        for r in s.maskeler:cv2.fillPoly(fg,[np.array(r,np.int32)],0)
        _,lab=cv2.distanceTransformWithLabels(1-fg,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);yy,xx=np.where(fg>0);lut=np.zeros((lab.max()+1,3),np.uint8);lut[lab[yy,xx]]=im[yy,xx];fill=lut[lab];fill=cv2.GaussianBlur(fill,(0,0),5);im=np.where(fg[...,None]>0,im,fill)
        s.ref=float((((s.im[s.sw['boya'][1]:s.sw['boya'][3],s.sw['boya'][0]:s.sw['boya'][2]].reshape(-1,3).mean(0)/255)**2.2)*[.0722,.7152,.2126]).sum());s.fgm=fg;cr=im[y0:y1,x0:x1];cr=cv2.resize(cr,(A,s.H),interpolation=cv2.INTER_CUBIC);at=np.zeros((A,A,3),np.uint8);at[:s.H]=cr
        orm=np.zeros((A,A,3),np.uint8);orm[...,2]=105   # R pürüz, G metal, B boya maskesi (BGR sırası!)
        def poly(ps,ch,val):
            for p in ps:cv2.fillPoly(ch,[np.round((np.array(p,float)-[x0,y0])*s.sc).astype(np.int32)],val)
        # boya maskesi: örnek boya rengine yakınlık (ton+doygunluk)
        a=[int(v) for v in s.sw['boya']];ref=cv2.cvtColor(np.uint8([[s.im[a[1]:a[3],a[0]:a[2]].reshape(-1,3).mean(0)]]),cv2.COLOR_BGR2LAB)[0,0].astype(float)
        lb=cv2.cvtColor(cv2.GaussianBlur(at[:s.H],(0,0),1.2),cv2.COLOR_BGR2LAB).astype(float);dab=np.hypot(lb[...,1]-ref[1],lb[...,2]-ref[2]);sat=np.hypot(ref[1]-128,ref[2]-128)
        dn=(lb[...,1]-128)*(ref[1]-128)+(lb[...,2]-128)*(ref[2]-128);cosv=dn/(np.hypot(lb[...,1]-128,lb[...,2]-128)*sat+1e-3);cs=np.hypot(lb[...,1]-128,lb[...,2]-128)
        pm=np.clip((cosv-.93)/.05,0,1)*np.clip((cs/sat-.3)/.2,0,1) if sat>14 else np.clip((16-dab)/6,0,1)
        orm[:s.H,:,0]=(pm*255).astype(np.uint8);orm[:s.H,:,2]=(150-pm*62).astype(np.uint8)
        g=np.zeros((A,A),np.uint8);poly(krom,g,255);orm[...,1]=np.maximum(orm[...,1],g);orm[...,2]=np.where(g>0,60,orm[...,2]);g[:]=0;poly(camlar,g,255);orm[...,2]=np.where(g>0,14,orm[...,2]);orm[...,0]=np.where(g>0,0,orm[...,0])
        dk=at.astype(float);dk=np.minimum(dk*.62,80+dk*.12);at=np.where(g[...,None]>0,dk,at).astype(np.uint8)
        for pl,r_,m_ in mat_:g[:]=0;poly([pl],g,255);orm[...,2]=np.where(g>0,r_,orm[...,2]);orm[...,1]=np.where(g>0,m_,orm[...,1])
        # karolar
        t=s.ts
        for i,n in enumerate(('boya','koyu')):
            a=[int(v) for v in s.sw[n]];p=s.im[a[1]:a[3],a[0]:a[2]];r=max(1,int(np.ceil((t+8)/p.shape[1]/1.6)));p=cv2.resize(p,None,fx=1.6,fy=1.6,interpolation=cv2.INTER_CUBIC);lo=cv2.GaussianBlur(p,(0,0),p.shape[1]/5);p=np.clip((p.astype(float)-lo)*.6+lo.reshape(-1,3).mean(0)*.8+lo*.2,0,255).astype(np.uint8)
            q_=np.concatenate([np.concatenate([p,p[:,::-1]],1),np.concatenate([p,p[:,::-1]],1)[::-1]],0);q_=np.tile(q_,(int(np.ceil((t+8)/q_.shape[0]))+1,int(np.ceil((t+8)/q_.shape[1]))+1,1))[:t+8,:t+8];X_=int(i*A/4)
            if n=='boya' and s.cift:
                r2,y0_=s.cift;c2=s.im[r2[1]:r2[3],r2[0]:r2[2]].reshape(-1,3).mean(0);v=int((1-y0_/2.7/1.3)*t+4);q_[:v]=np.clip(q_[:v].astype(float)*(c2/np.maximum(q_[:v].reshape(-1,3).mean(0),1)),0,255)
            at[s.H:s.H+t+8,X_:X_+t+8]=q_;orm[s.H:s.H+t+8,X_:X_+t+8]=(255 if n=='boya' else 0,0 if n=='boya' else s.kmetal,95 if n=='boya' else (60 if s.kmetal else 165))
        for i,w in enumerate(teker):
            t2=t;yy,xx=np.mgrid[0:t2+8,0:t2+8];Y=-((yy-4)/t2*2-1);Z=((xx-4)/t2*2-1);rr=np.hypot(Y,Z);prf=np.array(w['prof']);xo=np.interp(np.clip(rr,0,1),prf[:,0],prf[:,1])
            R=w['r'];X=np.stack([xo+w['x'],Y*R+w['y'],-Z*R+w['z']],-1).reshape(-1,3)
            p=proj(s.cam,X).astype(np.float32).reshape(t2+8,t2+8,2);d=cv2.remap(s.im,p[...,0],p[...,1],cv2.INTER_CUBIC).astype(float)
            # sabit ışık yönünü düzleştir (teker dönünce gölge dönmesin)
            th=np.arctan2(Y,Z);lum=d.mean(2);ri=np.clip((rr*24).astype(int),0,24)
            for b in range(25):
                q0=(ri==b)&(rr<=1.02)
                if q0.sum()<30:continue
                l=lum[q0];B=np.stack([np.ones(l.shape),np.cos(th[q0]),np.sin(th[q0])],1);c=np.linalg.lstsq(B,l,rcond=None)[0];d[q0]*=np.clip(c[0]/np.maximum(B@c,8),.5,1.8)[:,None]
            if i==0:d0=d
            else:d=np.where((rr<.57)[...,None],d0,d)      # arka jant: ön jantın temiz fotoğrafı
            d[rr>.97]=d[(rr>.88)&(rr<.94)].mean(0);X_=int((i+2)*A/4);at[s.H:s.H+t2+8,X_:X_+t2+8]=np.clip(d,0,255);orm[s.H:s.H+t2+8,X_:X_+t2+8]=(0,0,170);jm=(rr<w.get('jant',.56))[...,None];orm[s.H:s.H+t2+8,X_:X_+t2+8]=np.where(jm,np.array([0,w.get('metal',60),w.get('puruz',120)]),orm[s.H:s.H+t2+8,X_:X_+t2+8])
        cv2.imwrite(f'{out}/{ad}.png',at);cv2.imwrite(f'{out}/{ad}_orm.png',orm)
        from PIL import Image
        Image.fromarray(at[...,::-1]).save(f'{out}/{ad}.webp',quality=q,method=6);Image.fromarray(cv2.resize(orm,(1024,1024),interpolation=cv2.INTER_AREA)[...,::-1]).save(f'{out}/{ad}_orm.webp',quality=70,method=6)
    def teker_ag(s,i,w,nseg=36):                # jant+yanak yüzü (x dışa)
        prf=np.array(w['prof']);G=[];U=[];t=s.ts
        for r,x in prf:
            a=np.linspace(0,2*np.pi,nseg+1);G.append(np.stack([np.full_like(a,x),np.cos(a)*r*w['r'],np.sin(a)*r*w['r']],1));U.append(np.stack([(int((i+2)*A/4)+4+(1-np.sin(a)*r)/2*t)/A,(s.H+4+(1-np.cos(a)*r)/2*t)/A],1))
        G=np.array(G);U=np.array(U);P=[];Q=[]
        for a in range(len(G)-1):
            for b in range(nseg):
                for f in(((a,b),(a+1,b),(a+1,b+1)),((a,b),(a+1,b+1),(a,b+1))):P.append([G[j] for j in f]);Q.append([U[j] for j in f])
        P=np.array(P);Q=np.array(Q);n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);k=np.linalg.norm(n,axis=1)>1e-9;P,Q,n=P[k],Q[k],n[k]
        if n[:,0].sum()<0:P,Q=P[:,::-1],Q[:,::-1]
        return weld(P,smooth(P,50),Q)
def smooth(P,ang):
    f=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);fn=nrm(f);k=np.round(P.reshape(-1,3)/2e-3).astype(np.int64);_,inv=np.unique(k,axis=0,return_inverse=True);inv=inv.reshape(-1,3);N=np.zeros(P.shape);c=np.cos(np.radians(ang));L=[[] for _ in range(inv.max()+1)]
    for i in range(len(P)):
        for j in range(3):L[inv[i,j]].append(i)
    for i in range(len(P)):
        for j in range(3):
            q=L[inv[i,j]];w=fn[q]@fn[i]>c;N[i,j]=f[np.array(q)[w]].sum(0)
    return nrm(N)
def weld(P,N,U):
    d=np.concatenate([P.reshape(-1,3),N.reshape(-1,3),U.reshape(-1,2)],1);k=np.round(d*np.array([1e3]*3+[60]*3+[4096]*2)).astype(np.int64);_,i,inv=np.unique(k,axis=0,return_index=True,return_inverse=True);d=d[i];F=inv.reshape(-1,3);ok=(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2]);return d[:,:3],d[:,3:6],d[:,6:8],F[ok]
def glb(parts,path):
    import struct
    bufs=[];views=[];acc=[];mesh=[];nodes=[];o=0
    def add(a,t,ct,tg,mm=False,norm=False):
        nonlocal o;b=a.tobytes();b+=b'\0'*(-len(b)%4);views.append(dict(buffer=0,byteOffset=o,byteLength=len(b),target=tg));q=dict(bufferView=len(views)-1,componentType=ct,count=len(a) if a.ndim>1 else a.size,type=t)
        if norm:q['normalized']=True
        if mm:q['min']=a.min(0).tolist();q['max']=a.max(0).tolist()
        acc.append(q);bufs.append(b);o+=len(b);return len(acc)-1
    for n,(V,N,U,F) in parts.items():
        N4=np.concatenate([np.round(N*127),np.zeros((len(N),1))],1).astype(np.int8);v=add(V.astype(np.float32),'VEC3',5126,34962,True);nn=add(N4,'VEC3',5120,34962,norm=True);views[-1]['byteStride']=4
        u=add(np.round(np.clip(U,0,1)*65535).astype(np.uint16),'VEC2',5123,34962,norm=True);i=add(F.astype(np.uint16 if len(V)<65535 else np.uint32).ravel(),'SCALAR',5123 if len(V)<65535 else 5125,34963)
        mesh.append(dict(name=n,primitives=[dict(attributes=dict(POSITION=v,NORMAL=nn,TEXCOORD_0=u),indices=i)]));nodes.append(dict(name=n,mesh=len(mesh)-1))
    j=json.dumps(dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=list(range(len(nodes))))],nodes=nodes,meshes=mesh,accessors=acc,bufferViews=views,buffers=[dict(byteLength=o)])).encode();j+=b' '*(-len(j)%4);b=b''.join(bufs)
    open(path,'wb').write(struct.pack('<4sII',b'glTF',2,20+len(j)+8+len(b))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(b),b'BIN\0')+b)
