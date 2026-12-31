# 3. adım: ayrıntılı modelden sade modele pişir: python uc.py <ad çıktı klasörü> <renk|mr|yon|golge|yer>   -> p_<tür>.npy (üst satır önce)
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from ortak import *
O,tur=sys.argv[1:3];D=np.load(O+'/bir.npz');T=np.load(O+'/yuksek.npz')['T'].astype(float);L=np.load(O+'/iki.npz')['govde'].astype(float);bos();s,_=sahne(64,64,4,0)
def corba(ad,T):
    V=T.reshape(-1,T.shape[-1]);k,i,v=np.unique(np.round(V[:,:3]/2e-5).astype(np.int64),axis=0,return_index=True,return_inverse=True);F=v.reshape(-1,3);m=(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2]);F=F[m];X=T[m].reshape(-1,T.shape[-1]);o=ag(ad,V[i,:3],F,X[:,6:8])
    if len(o.data.loops)==len(X):o.data.normals_split_custom_set(B(X[:,3:6]).tolist())
    else:print(ad,'normal atlandı')
    return o
h=corba('yuksek',T) if tur!='yer' else None;l=corba('az',L);m=bpy.data.materials.new('h');W,Hh=2048,2048
im=bpy.data.images.new('b',W,Hh,alpha=True,float_buffer=True,is_data=True);im.generated_color=(0,0,0,0)
ml=bpy.data.materials.new('l');ml.use_nodes=True;x=ml.node_tree.nodes.new('ShaderNodeTexImage');x.image=im;ml.node_tree.nodes.active=x;l.data.materials.append(ml);b=s.render.bake;b.margin=0 if tur=='yer' else 6;b.margin_type='EXTEND';s.cycles.samples=4;s.cycles.use_denoising=False
bpy.context.view_layer.objects.active=l;l.select_set(True)
if tur=='yer':
    t=ml.node_tree;g=t.nodes.new('ShaderNodeNewGeometry');e=t.nodes.new('ShaderNodeEmission');t.links.new(g.outputs['Position'],e.inputs[0]);t.links.new(e.outputs[0],t.nodes['Material Output'].inputs[0]);s.cycles.samples=1;bpy.ops.object.bake(type='EMIT')
else:
    b.use_selected_to_active=True;b.cage_extrusion=.012;b.max_ray_distance=.035;h.select_set(True)
    if tur in('renk','mr'):h.data.materials.append(malz('h',resim('d',D['c' if tur=='renk' else 'mr'],0),duz=1));bpy.ops.object.bake(type='EMIT')
    elif tur=='yon':h.data.materials.append(malz('h',resim('c',D['c']),None,resim('n',D['n'],0)));b.normal_space='TANGENT';bpy.ops.object.bake(type='NORMAL')
    else:
        A=T.copy();A[...,0]*=-1;A[...,3]*=-1;corba('es',A[:,::-1]);s.world.light_settings.distance=1.6;s.cycles.samples=20;b.margin=6;bpy.ops.object.bake(type='AO')
a=np.empty(W*Hh*4,'f4');im.pixels.foreach_get(a);np.save(f'{O}/p_{tur}.npy',a.reshape(Hh,W,4)[::-1].astype('f4'));print(tur,'tamam',a.reshape(-1,4).mean(0))
