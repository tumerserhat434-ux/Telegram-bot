# 1. adım: ham modeli oyun ölçüsüne getir, tekerleri çıkar, içeride kalan (dışarıdan görünmeyen) yüzleri at -> <çıktı>/bir.npz ve ızgaralı resimler
# python bir.py <ayar.json> <ad> <ham.glb> <çıktı klasörü>
import sys,os,json;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from ham import *
from ortak import *
A=json.load(open(sys.argv[1]))[sys.argv[2]];D=oku(sys.argv[3]);O=sys.argv[4];os.makedirs(O,exist_ok=True)
P,N,F,U=D['P'],D['N'],D['F'],D['U'];sx,sy,sz,dz=A['olcek'];y0=P[:,1].min();P=P-[A.get('ox',0),0,0];print('üçgen',len(F))
# teker silindirleri (ham ölçüde): [z, r]
C=P[F];
sil=np.zeros(len(F),bool)
for z,r,*t in A['teker']:          # [z, r, (iç sınır x), (pay)]
    d=np.hypot(C[...,1]-(y0+r),C[...,2]-z);sil|=((d<r*1.03+(t[1] if len(t)>1 else .002))&(np.abs(C[...,0])>(t[0] if t else .185))).all(1)
F=F[~sil];Q=np.stack([P[:,0]*sx,(P[:,1]-y0)*sy,P[:,2]*sz+dz],1);n=N/np.array([sx,sy,sz]);n/=np.linalg.norm(n,axis=1)[:,None]
bos();o=ag('ham',Q,F,U[F]);s,k=sahne(1400,900,8)
# görünürlük: köşe başına ortam gölgesi; 0 ise içeride
me=o.data;me.color_attributes.new('ao','FLOAT_COLOR','POINT');s.cycles.samples=24;m0=bpy.data.materials.new('x');me.materials.append(m0);bpy.context.view_layer.objects.active=o;o.select_set(True);s.world.light_settings.distance=30
s.render.bake.target='VERTEX_COLORS';bpy.ops.object.bake(type='AO');a=np.empty(len(me.vertices)*4,'f4');me.color_attributes['ao'].data.foreach_get('color',a);a=a.reshape(-1,4)[:,0];ic=(a[F]<.004).all(1);
# havada duran küçük kopuk parçalar
from scipy import sparse
from scipy.sparse.csgraph import connected_components
_,ix=np.unique(np.round(P/1e-5).astype(np.int64),axis=0,return_inverse=True);ix=ix.ravel();H=ix[F];l=connected_components(sparse.coo_matrix((np.ones(len(H)*2),(np.r_[H[:,0],H[:,1]],np.r_[H[:,1],H[:,2]])),(ix.max()+1,)*2),False)[1][H[:,0]];ic|=np.bincount(l)[l]<A.get('kopuk',1500);print('teker',sil.sum(),'içeride',ic.sum(),'kalan',(~ic).sum());F=F[~ic]
bpy.data.objects.remove(o);np.savez(O+'/bir.npz',P=Q,N=n,F=F,U=U,ao=a,c=D['c'],mr=D['mr'],n=D['n'])
o=ag('g',Q,F,U[F]);o.data.materials.append(malz('m',resim('c',D['c']),resim('mr',D['mr'],0),resim('n',D['n'],0)));s.cycles.samples=12
for ad,y,mer,g in A['bak']:dik(s,k,y,mer,g,f'{O}/{ad}.png')
