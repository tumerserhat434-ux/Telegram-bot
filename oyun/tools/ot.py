# Poly Haven çimlerinden (CC0) ot kartları: 4 yan görünüş, 512x320
import bpy,sys,os,math,random
A,O=sys.argv[-2:]; bpy.ops.wm.read_factory_settings(use_empty=True); R=random.Random(5); s=bpy.context.scene; src={}
for n in('grass_medium_02','grass_medium_01'):
    b=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{A}/{n}/1k/{n}_1k.gltf')
    src[n]=[o for o in bpy.data.objects if o not in b and o.type=='MESH' and 'tall' not in o.name and 'tiny' not in o.name]
for m in bpy.data.materials:
    t=m.node_tree.nodes; L=m.node_tree.links; b=next((q for q in t if q.type=='BSDF_PRINCIPLED'),None)
    if not b: continue
    c=b.inputs['Base Color'].links[0].from_socket; o=next(q for q in t if q.type=='OUTPUT_MATERIAL'); d=t.new('ShaderNodeBsdfDiffuse'); e=t.new('ShaderNodeEmission'); e.inputs[1].default_value=.4; a=t.new('ShaderNodeAddShader'); L.new(c,d.inputs[0]); L.new(c,e.inputs[0]); L.new(d.outputs[0],a.inputs[0]); L.new(e.outputs[0],a.inputs[1])
    sp=t.new('ShaderNodeSeparateColor'); L.new(c,sp.inputs[0]); mt=t.new('ShaderNodeMath'); mt.operation='GREATER_THAN'; mt.inputs[1].default_value=.008; L.new(sp.outputs[1],mt.inputs[0]); tr=t.new('ShaderNodeBsdfTransparent'); mx=t.new('ShaderNodeMixShader'); L.new(mt.outputs[0],mx.inputs[0]); L.new(tr.outputs[0],mx.inputs[1]); L.new(a.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],o.inputs[0])
s.render.engine='CYCLES'; s.cycles.samples=24; s.cycles.transparent_max_bounces=32; s.render.film_transparent=True; s.view_settings.view_transform='Standard'; s.world=bpy.data.worlds.new('w'); s.world.use_nodes=True; w=s.world.node_tree.nodes['Background']; w.inputs[0].default_value=(1,1,1,1)
al=[o for v in src.values() for o in v]
for o in al: o.hide_render=True
c=bpy.data.cameras.new('c'); c.type='ORTHO'; co=bpy.data.objects.new('c',c); s.collection.objects.link(co); s.camera=co; co.rotation_euler=(math.pi/2,0,0); W,H=.96,.6; c.ortho_scale=W; co.location=(0,-5,H/2-.01); s.render.resolution_x,s.render.resolution_y=512,320
for k,(mix,n,sc) in enumerate((((.85,.15),16,1.35),((.6,.4),18,1.15),((.25,.75),20,1.35),((1,0),11,1.5))):
    T=[]
    for i in range(n):
        g=src['grass_medium_02'] if R.random()<mix[0] else src['grass_medium_01']; o=R.choice(g).copy(); o.hide_render=False; s.collection.objects.link(o); x=(i+.5)/n*2-1; o.location=(x*W*.34+R.uniform(-.03,.03),R.uniform(-.08,.08),0); o.rotation_mode='XYZ'; o.rotation_euler=(o.rotation_euler[0] if 0 else R.uniform(-.08,.08),R.uniform(-.1,.1),R.uniform(0,6.28)); q=sc*R.uniform(.7,1.1)*(1-.3*abs(x)); o.scale=(q,q,q); T.append(o)
    s.render.filepath=os.path.abspath(f'{O}/ot{k}.png'); bpy.ops.render.render(write_still=True)
    for o in T: bpy.data.objects.remove(o)
