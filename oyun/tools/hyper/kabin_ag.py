# kabin_parca çıktısındaki sade ağları tek glb yapar (her parça kendi yerel ekseninde): python kabin_ag.py <klasör> <çıktı.glb>
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from ortak import *
D=np.load(sys.argv[1]+'/p.npz');bos()
for a in D['ad']:
    a=str(a);VM,F=D['VM_'+a],D['FF_'+a];X=D['X_'+a];
    # normal: aynı yerdeki köşeler birlikte, ama 50 dereceden keskin kenar ayrı kalsın
    P=X[VM];fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]);ar=np.linalg.norm(fn,axis=1,keepdims=True);un=fn/np.maximum(ar,1e-12);K=[[] for _ in X];[K[VM[v]].append(i) for i,f in enumerate(F) for v in f];N=np.zeros((len(F)*3,3))
    for i,f in enumerate(F):
        for j in range(3): q=np.array(K[VM[f[j]]]);w=(un[q]@un[i])>.64;N[i*3+j]=(fn[q[w]]).sum(0)
    N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12);o=ag(a,P,F,D['UU_'+a][F]);o.data.normals_split_custom_set(B(N).tolist())
bpy.ops.export_scene.gltf(filepath=sys.argv[2],export_format='GLB',export_animations=False,export_yup=True,export_image_format='NONE',export_materials='NONE');print('ag',os.path.getsize(sys.argv[2])//1024,'KB')
