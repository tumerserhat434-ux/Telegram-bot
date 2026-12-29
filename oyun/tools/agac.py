# Poly Haven ağaçlarından (CC0, milyonlarca üçgen) "kart bulutu" pişirir: 4 dikey kesit + 7 yatay dilim, tek 1024² atlas
# kullanım: python agac.py <asset kökü> <asset> <düğüm> <ad> <çıktı klasörü>
import bpy,sys,json,math,os
from mathutils import Vector
A,n,node,name,O=sys.argv[-5:]; D=os.path.abspath(f'{A}/{n}/1k'); g=json.load(open(f'{D}/{n}_1k.gltf'))
x=[x for x in g['nodes'] if x['name']==node][0]; x.pop('translation',None); g['nodes']=[x]; g['meshes']=[g['meshes'][x['mesh']]]; x['mesh']=0; g['scenes']=[{'nodes':[0]}]; g['scene']=0
p=f'{D}/_{node}.gltf'; json.dump(g,open(p,'w')); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=p)
s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=10; s.cycles.max_bounces=2; s.cycles.transparent_max_bounces=24; s.cycles.use_denoising=False; s.render.film_transparent=True; s.render.use_persistent_data=True; s.view_settings.view_transform='Standard'
s.world=bpy.data.worlds.new('w'); s.world.use_nodes=True; s.world.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); s.world.node_tree.nodes['Background'].inputs[1].default_value=1
for m in bpy.data.materials:      # yalnız albedo × gökyüzü görünürlüğü
    t=m.node_tree.nodes; b=next((q for q in t if q.type=='BSDF_PRINCIPLED'),None)
    if not b: continue
    ln=b.inputs['Base Color'].links; src=ln[0].from_socket if ln else None; d=t.new('ShaderNodeBsdfDiffuse'); e=t.new('ShaderNodeEmission'); e.inputs[1].default_value=.35; a=t.new('ShaderNodeAddShader'); o=next(q for q in t if q.type=='OUTPUT_MATERIAL')
    for q in(d,e):
        if src: m.node_tree.links.new(src,q.inputs[0])
    # yaprak dokularında siyah zemin = saydam
    out=a
    if src and name=='cali' and ('leaves' in m.name or 'twigs' in m.name):
        L=m.node_tree.links; sp=t.new('ShaderNodeSeparateColor'); L.new(src,sp.inputs[0]); mt=t.new('ShaderNodeMath'); mt.operation='GREATER_THAN'; mt.inputs[1].default_value=.012; L.new(sp.outputs[1],mt.inputs[0]); tr=t.new('ShaderNodeBsdfTransparent'); mx=t.new('ShaderNodeMixShader'); L.new(mt.outputs[0],mx.inputs[0]); L.new(tr.outputs[0],mx.inputs[1]); L.new(a.outputs[0],mx.inputs[2]); out=mx
    m.node_tree.links.new(d.outputs[0],a.inputs[0]); m.node_tree.links.new(e.outputs[0],a.inputs[1]); m.node_tree.links.new(out.outputs[0],o.inputs[0])
bpy.context.view_layer.update(); import numpy as np
V=[]
for o in bpy.data.objects:
    if o.type=='MESH': v=np.empty(len(o.data.vertices)*3,'f4'); o.data.vertices.foreach_get('co',v); v=v.reshape(-1,3); M=np.array(o.matrix_world); V.append(v@M[:3,:3].T+M[:3,3])
V=np.concatenate(V); h=float(V[:,2].max()); r=np.hypot(V[:,0],V[:,1]); R=float(np.percentile(r,99.7)); z0=float(np.percentile(V[r>R*.3,2],1)); print('BOY',h,'R',R,'taç altı',z0)
c=bpy.data.cameras.new('c'); c.type='ORTHO'; co=bpy.data.objects.new('c',c); s.collection.objects.link(co); s.camera=co
def shot(f,w,hh,loc,rot,sc,a,b):
    s.render.resolution_x,s.render.resolution_y=w,hh; s.render.pixel_aspect_x=1; s.render.pixel_aspect_y=1; co.location=loc; co.rotation_euler=rot; c.ortho_scale=sc; c.clip_start=a; c.clip_end=b; s.render.filepath=f; bpy.ops.render.render(write_still=True)
os.makedirs(O,exist_ok=True); P=lambda k:os.path.abspath(f'{O}/{name}_{k}.png')
# dikey: kare olmayan piksel yerine yüksek çözünürlük + sonradan ölçekleme
H=h*1.01; w=2*R; px=768; pw=max(64,int(px*w/H))
for i in range(4):
    t=i*math.pi/4; d=50; shot(P(f'v{i}'),pw,px,(math.sin(t)*d,-math.cos(t)*d,H/2),(math.pi/2,0,t),max(H,H*pw/px),d-R*.36,d+R*.36)
B=[z0+(h-z0)*(k/7) for k in range(8)]
for i in range(7): shot(P(f'h{i}'),256,256,(0,0,60),(0,0,0),w,60-B[i+1],60-B[i]+ (h-z0)*.02)
shot(P('uzak'),int(512*w/H) if w/H>.5 else 256,512,(0,-50,H/2),(math.pi/2,0,0),max(H,H*256/512) if w/H<=.5 else H*max(1,w/H),1,100)
json.dump({'h':H,'R':R,'z':B},open(f'{O}/{name}.json','w')); print('OK',name)
