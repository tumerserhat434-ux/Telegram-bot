# Hyper3D çıktısını oku, oyun ölçüsüne getir (ileri +z, yukarı y, +x sol). ortak işlevler
import struct,json,io,numpy as np
from PIL import Image
def oku(p):
    b=open(p,'rb').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);B=b[28+n:]
    def acc(i):
        a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];c={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];t={5123:'u2',5125:'u4',5126:'f4'}[a['componentType']];return np.frombuffer(B,t,a['count']*c,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,c)
    p=j['meshes'][0]['primitives'][0];A=p['attributes']
    def img(k):
        v=j['bufferViews'][j['images'][j['textures'][k['index']]['source']]['bufferView']];return np.array(Image.open(io.BytesIO(B[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']])).convert('RGB'))
    m=j['materials'][0];q=m['pbrMetallicRoughness'];return dict(P=acc(A['POSITION']).astype(float),N=acc(A['NORMAL']).astype(float),U=acc(A['TEXCOORD_0']).astype(float)*[1,-1]+[0,1],F=acc(p['indices']).reshape(-1,3).astype(int),c=img(q['baseColorTexture']),mr=img(q['metallicRoughnessTexture']),n=img(m['normalTexture']))
# tekerler: yere değen köşelerden dingil yerleri ve yarıçap (ham ölçüde)
def teker(P):
    y0=P[:,1].min();a=P[(P[:,1]<y0+.02)&(np.abs(P[:,0])>.12)];h,e=np.histogram(a[:,2],200,(-1,1));on=h>h.max()*.04;L=[];i=0
    while i<200:
        if on[i]:
            k=i
            while k<200 and on[k:k+4].any():k+=1
            L.append((e[i],e[k]));i=k
        i+=1
    return y0,L
# teker üçgenleri: lastik silindirinin içinde kalanlar. Çamurluğun iç yüzü (dingile bakan) ve lastiğe değmeyen sac kalır; altta kalan diş kırıntıları da gider
def teker_sec(P,F,A,y0):
    from scipy import sparse
    from scipy.sparse.csgraph import connected_components
    C=P[F];w=np.cross(C[:,1]-C[:,0],C[:,2]-C[:,0]);w/=np.maximum(np.linalg.norm(w,axis=1),1e-15)[:,None];c=C.mean(1);sil=np.zeros(len(F),bool);yak=sil.copy()
    for i,(z,r,*t) in enumerate(A['teker']):
        y,k=C[...,1]-(y0+r),C[...,2]-z;d=np.hypot(y,k);ax=np.abs(C[...,0]);al=(c[:,1]<y0+r*.6)&(d<r*1.02).all(1)&(ax>.185).all(1);xo=np.percentile(ax[al],99.5)+.003;m=(ax>(t[0] if t else .185)).all(1)&((ax<xo).any(1)|(c[:,1]<y0+r));ya=(w[:,1]*(c[:,1]-y0-r)+w[:,2]*(c[:,2]-z))/np.maximum(d.mean(1),1e-9);pay=np.where(c[:,1]>y0+r*A.get('etek',[1.3]*3)[i],A.get('pay',[.006]*3)[i],A.get('alt',[.05]*3)[i])
        sil|=m&(d<r*(1+pay[:,None])).all(1)&~((ya<-.35)&(d.mean(1)>r*.95)&(c[:,1]>y0+r*1.1));yak|=(d<r*1.13).all(1)
    _,ix=np.unique(np.round(P/1e-5).astype(np.int64),axis=0,return_inverse=True);H=ix.ravel()[F];q=~sil;l=connected_components(sparse.coo_matrix((np.ones(q.sum()*2),(np.r_[H[q,0],H[q,1]],np.r_[H[q,1],H[q,2]])),(ix.max()+1,)*2),False)[1][H[:,0]];n=np.bincount(l[q],minlength=l.max()+1);u=np.bincount(l[q&~yak],minlength=l.max()+1)
    return sil|(u[l]<n[l]*.1)&(n[l]<9000)
# teker yuvası (yarım gövde, x>0, oyun ölçüsü): dingilden dışa ışınlarla çamurluğun altı bulunur, hemen içine koyu astar ve iç duvar serilir -> [n,3,8]
def yuva(T,zc,yc,rz,xi,c,a0=-8,a1=188):
    from mathutils.bvhtree import BVHTree
    from scipy.ndimage import median_filter,gaussian_filter1d
    P=T[...,:3].reshape(-1,3);b=BVHTree.FromPolygons(P.tolist(),np.arange(len(P)).reshape(-1,3).tolist());AA=np.radians(np.arange(a0,a1+.1,4));XX=np.arange(.44,1.36,.04);H=np.full((len(AA),len(XX)),9.);FI=[]
    for i,a in enumerate(AA):
        d=np.array([0,np.sin(a),np.cos(a)]);e=1/np.hypot(np.sin(a)/yc,np.cos(a)/rz)
        for j,x in enumerate(XX):
            h=b.ray_cast(np.array([x,yc,zc])+d*e*.97,d,e*.75)
            if h[0] is not None:H[i,j]=h[3]+e*.97;FI.append(h[2])
    ds=XX>.74;E=1/np.hypot(np.sin(AA)/yc,np.cos(AA)/rz);var=(H[:,ds]<8).any(1);L=np.where(var,H[:,ds].min(1)-.014,np.nan);lip=np.array([XX[h<8].max() if (h<8).any() else 0 for h in H])-.02
    if not var.any():return T[:0]
    k=np.arange(len(AA));L=np.interp(k,k[var],L[var]);lip=np.interp(k,k[var],lip[var]);L=np.maximum(gaussian_filter1d(np.minimum(median_filter(L,5),L+.02),.8),E*1.015);lip=median_filter(lip,5);i0,i1=k[var][0],k[var][-1]
    u=T[FI,:,6:].mean(1);hh,ww=c.shape[:2];rk=c[np.clip((( 1-u[:,1]%1)*hh).astype(int),0,hh-1),np.clip((u[:,0]%1*ww).astype(int),0,ww-1)].astype(float);u=u[np.argmin(np.abs(rk-[30,31,33]).sum(1))];print('yuva',round(float(zc),2),'açı',np.degrees(AA[[i0,i1]]).round(),'yarıçap',L.min().round(2),L.max().round(2),'dudak',lip.min().round(2),lip.max().round(2),'renk',rk.mean(0).round())
    O=[];n=7;pt=lambda i,j:np.array([xi+(lip[i]-xi)*j/n,yc+np.sin(AA[i])*L[i],zc+np.cos(AA[i])*L[i]]);no=lambda i:np.array([0,-np.sin(AA[i]),-np.cos(AA[i])]);v=lambda p,q:np.r_[p,q,u]
    for i in range(i0,i1):
        for j in range(n):
            a,b_,c_,d=v(pt(i,j),no(i)),v(pt(i,j+1),no(i)),v(pt(i+1,j+1),no(i+1)),v(pt(i+1,j),no(i+1));O+=[[a,d,c_],[a,c_,b_]]
        # iç duvar: yaydan şasi kirişine kadar
        X=np.array([1.,0,0]);al=yc+.12;p0,p1=pt(i,0),pt(i+1,0)
        if min(p0[1],p1[1])>al:O+=[[v(p0,X),v([xi,al,p0[2]],X),v([xi,al,p1[2]],X)],[v(p0,X),v([xi,al,p1[2]],X),v(p1,X)]]
    O=np.array(O);w=np.cross(O[:,1,:3]-O[:,0,:3],O[:,2,:3]-O[:,0,:3]);t=(w*O[:,0,3:6]).sum(1)<0;O[t]=O[t][:,::-1];return O
# görünürlük: sade gövdenin her üçgenine yüzeyin 2 mm önünde küçük sondalar konur, ortam gölgesi pişirilir -> üçgen başına en açık değer
def gorunur(X,f):
    import bpy;from ortak import ag,bos,sahne
    bos();s,_=sahne(64,64,4,0);ag('g',X,f);ag('e',X*[-1,1,1],f[:,::-1]);t=X[f];n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);n/=np.maximum(np.linalg.norm(n,axis=1),1e-12)[:,None];B=np.array([[1,1,1],[4,1,1],[1,4,1],[1,1,4],[3,3,.5],[.5,3,3],[3,.5,3],[10,1,1],[1,10,1],[1,1,10]],float);B/=B.sum(1,keepdims=True)
    c=np.einsum('bk,nkj->nbj',B,t)+n[:,None]*.002;K=c.shape[1];e=(t[:,1]-t[:,0]);e/=np.maximum(np.linalg.norm(e,axis=1),1e-12)[:,None];g=np.cross(n,e);h=4e-4;V=np.stack([c-e[:,None]*h-g[:,None]*h,c+e[:,None]*h-g[:,None]*h,c+g[:,None]*h],2).reshape(-1,3);o=ag('s',V,np.arange(len(V)).reshape(-1,3));me=o.data;me.color_attributes.new('ao','FLOAT_COLOR','POINT');me.materials.append(bpy.data.materials.new('x'));bpy.ops.object.select_all(action='DESELECT');bpy.context.view_layer.objects.active=o;o.select_set(True);s.world.light_settings.distance=30;s.cycles.samples=32;s.cycles.use_denoising=False;s.render.bake.target='VERTEX_COLORS';bpy.ops.object.bake(type='AO');a=np.empty(len(me.vertices)*4,'f4');me.color_attributes['ao'].data.foreach_get('color',a);return a.reshape(-1,4)[:,0].reshape(len(f),K*3).max(1)
