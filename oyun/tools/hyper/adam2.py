# adam.npz -> sade ağ + pişmiş kaplama + iskelet: python adam2.py <klasör> <insan.glb> <assets/sofor.js> [üçgen]
import sys,os,io,base64;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from ortak import *
from PIL import Image
from scipy.spatial import cKDTree
import xatlas
O,IN,CK=sys.argv[1:4];AZ=int(sys.argv[4]) if len(sys.argv)>4 else 30000;D=np.load(O+'/adam.npz');Q=D['Q'];KF=D['KF'];W=D['W'].astype(float);B_=list(D['B']);R_=int(sys.argv[5]) if len(sys.argv)>5 else 2048
KF=KF[(KF[:,0]!=KF[:,1])&(KF[:,1]!=KF[:,2])&(KF[:,0]!=KF[:,2])];n=np.cross(Q[KF[:,1]]-Q[KF[:,0]],Q[KF[:,2]]-Q[KF[:,0]]);KF=KF[np.linalg.norm(n,axis=1)>1e-13]
bos();o=ag('az',Q,KF);bpy.context.view_layer.objects.active=o;o.select_set(True)
ix=lambda t:[i for i,n in enumerate(B_) if any(q in n for q in t)];el=W[:,ix(('Hand','Finger'))].sum(1);bas=W[:,ix(('Head',))].sum(1);yuz=bas*(Q[:,2]>.0);v=o.vertex_groups.new(name='k')
for g,m in((1.,(el>.5)|(yuz>.5)),(.55,(bas>.5)&~(yuz>.5))):v.add(np.where(m)[0].tolist(),g,'REPLACE')
d=o.modifiers.new('d','DECIMATE');d.ratio=AZ/len(KF);d.vertex_group='k';d.vertex_group_factor=.8;d.invert_vertex_group=True;bpy.ops.object.modifier_apply(modifier='d');me=o.data;X=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',X);X=G(X.reshape(-1,3)).astype(float);me.calc_loop_triangles();F=np.array([t.vertices for t in me.loop_triangles]);N=G(np.array([v.normal for v in me.vertices]))
d,i=cKDTree(Q).query(X,k=3);g=1/(d+1e-4);g/=g.sum(1,keepdims=True);w=np.einsum('vk,vkb->vb',g,W[i]);w[w<.02]=0;s4=np.sort(w,1)[:,-4][:,None];w[w<s4]=0;w/=w.sum(1,keepdims=True);print('sade',len(F),len(X))
# açılım: yüz ve eller daha büyük pay
fb=w[F].mean(1);pay=np.where(fb[:,ix(('Head',))].sum(1)>.5,np.where(X[F].mean(1)[:,2]>-.01,2.3,1.3),np.where(fb[:,ix(('Hand','Finger'))].sum(1)>.5,1.7,1.));KM=[]
for p in np.unique(pay):vv,ii=np.unique(F[pay==p],return_inverse=True);KM.append(((X[vv]*p).astype('f4'),ii.reshape(-1,3).astype('u4'),vv))
c=xatlas.ChartOptions();c.max_iterations=3;c.max_cost=6;c.normal_deviation_weight=1.2;c.roundness_weight=.01;c.straightness_weight=3.;t=np.sqrt(R_**2*.8/sum((np.linalg.norm(np.cross(m[v[:,1]]-m[v[:,0]],m[v[:,2]]-m[v[:,0]]),axis=1)/2).sum() for m,v,_ in KM))
while 1:
    p=xatlas.PackOptions();p.resolution=R_;p.padding=3;p.rotate_charts=True;p.texels_per_unit=t;a=xatlas.Atlas()
    for m,v,_ in KM:a.add_mesh(m,v)
    a.generate(c,p)
    if a.atlas_count==1:break
    t*=.97
VM=[];FF=[];UU=[];k=0
for j,(m,v,vv) in enumerate(KM):mp,f,u=a[j];VM.append(vv[mp]);FF.append(f+k);UU.append(u);k+=len(mp)
VM=np.concatenate(VM);FF=np.concatenate(FF).astype(int);UU=np.concatenate(UU).astype(float);UU/=[1,1] if UU.max()<=1.001 else [a.width,a.height];print('texel/m',round(t),'köşe',len(VM),a.chart_count)
# pişir
bos();s,_=sahne(64,64,4,0);h=ag('h',Q[D['vb']],D['F'],D['U'][D['F']]);l=ag('l',X,FF*0+VM[FF],UU[FF]);im=bpy.data.images.new('b',R_,R_,alpha=True,float_buffer=True,is_data=True);im.generated_color=(0,0,0,0)
ml=bpy.data.materials.new('l');ml.use_nodes=True;x=ml.node_tree.nodes.new('ShaderNodeTexImage');x.image=im;ml.node_tree.nodes.active=x;l.data.materials.append(ml);b=s.render.bake;b.margin=8;b.margin_type='EXTEND';s.cycles.use_denoising=False;l.select_set(True);h.select_set(True);bpy.context.view_layer.objects.active=l;b.use_selected_to_active=True;b.cage_extrusion=.006;b.max_ray_distance=.014;Z={}
C=resim('c',D['c'],0);M=resim('m',D['mr'],0);NN=resim('n',D['n'],0);C2=resim('c2',D['c'])
for tur in('renk','mr','yon','golge'):
    h.data.materials.clear()
    if tur in('renk','mr'):h.data.materials.append(malz('h',C if tur=='renk' else M,duz=1));s.cycles.samples=4;bpy.ops.object.bake(type='EMIT')
    elif tur=='yon':h.data.materials.append(malz('h',C2,None,NN));b.normal_space='TANGENT';bpy.ops.object.bake(type='NORMAL')
    else:
        h.select_set(False);b.use_selected_to_active=False;h.hide_render=True;s.world.light_settings.distance=.35;s.cycles.samples=24;bpy.ops.object.bake(type='AO')
    q=np.empty(R_*R_*4,'f4');im.pixels.foreach_get(q);Z[tur]=q.reshape(R_,R_,4)[::-1].copy();print(tur,flush=True)
np.savez_compressed(O+'/pis.npz',**{k:(np.clip(v[...,:3],0,1)*255).astype('u1') for k,v in Z.items()},X=X,FF=FF,VM=VM,UU=UU,w=w,N=N)
