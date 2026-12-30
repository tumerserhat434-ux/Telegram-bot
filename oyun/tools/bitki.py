# Yol kenarı bitki kartları: Poly Haven (CC0) ot, çiçek, ısırgan, eğrelti ve çalılardan 8 görünüş -> <çıktı>/bitki{0..7}.png (512x512, alttan hizalı kare)
# kullanım: python bitki.py <doku kökü> <çıktı> [ilk] [son]; sonra: python bitki.py paket <çıktı> <assets/bitki.js>
import sys,os
if sys.argv[1]=='paket':
    from PIL import Image; import base64,io,cv2,numpy as np
    A=Image.new('RGBA',(2048,1024))
    for k in range(8): A.paste(Image.open(f'{sys.argv[2]}/bitki{k}.png').convert('RGBA'),((k%4)*512,(k//4)*512))
    a=np.asarray(A).astype('f4'); al=a[...,3:]/255; c=a[...,:3]*al; w=al.copy()         # saydam kenara rengi yay: koyu saçak olmasın
    C=c.copy(); Wt=w.copy()
    for r in(2,5,12,30):
        q=lambda x:cv2.blur(x,(2*r+1,2*r+1)).reshape(x.shape); C=C+q(c)*.02; Wt=Wt+q(w)*.02
    rgb=np.where(al>.98,a[...,:3],C/np.maximum(Wt,1e-5)); o=np.concatenate([np.clip(rgb,0,255),a[...,3:]],-1).astype('u1'); b=io.BytesIO(); Image.fromarray(o).save(b,'WEBP',quality=82,method=6,exact=True); s=base64.b64encode(b.getvalue()).decode(); open(sys.argv[3],'w').write('window.BITKI="data:image/webp;base64,'+s+'";\n'); print(len(s)//1024,'KB'); sys.exit()
import bpy,math,random
A,O=sys.argv[1:3]; k0=int(sys.argv[3]) if len(sys.argv)>3 else 0; k1=int(sys.argv[4]) if len(sys.argv)>4 else 8; os.makedirs(O,exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; src={}
# [tür, adet, ölçek, en, derinlik, yerden]  (en: karenin yarısına oranı; kare 1 birim)
G1,G2='grass_medium_01','grass_medium_02'
K=[
 [(G2,20,1.15,.84,.1),('dandelion_01',5,1.9,.7,.12),('flower_empodium',9,1.7,.8,.1)],
 [(G2,16,1.0,.84,.1),('flower_ursinia',9,1.7,.8,.12),('celandine_01',8,1.6,.8,.12)],
 [(G2,14,1.1,.84,.1),('flower_heliophila',5,1.05,.7,.1),('periwinkle_plant',6,1.1,.75,.1)],
 [(G1,46,3.4,.74,.16),(G2,14,1.9,.8,.1)],
 [('nettle_plant',34,3.5,.72,.2),(G2,9,.9,.8,.1)],
 [('fern_02',7,1.05,.45,.15),(G2,6,.6,.8,.1)],
 [('shrub_02',9,.40,.42,.16),(G2,12,.42,.84,.1),('shrub_03',5,.75,.7,.1)],
 [('shrub_03',30,1.75,.72,.2),(G2,9,.5,.84,.1)]]
AL=dict(shrub_02=('_a','_c'),nettle_plant=('tall',),flower_heliophila=('medium','small'),fern_02=('_b','_c','_a'),dandelion_01=('_a','_c'),flower_empodium=('_a','_b','_c','_d'))
for n in sorted({t[0] for q in K[k0:k1] for t in q}):
    b=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{A}/{n}/1k/{n}_1k.gltf'); L=[o for o in bpy.data.objects if o not in b and o.type=='MESH']
    if n.startswith('grass'): L=[o for o in L if 'tall' not in o.name and 'tiny' not in o.name]
    elif n in AL: L=[o for o in L if any(w in o.name for w in AL[n])]
    src[n]=L
for m in bpy.data.materials:
    if not m.node_tree: continue
    t=m.node_tree.nodes; L=m.node_tree.links; b=next((q for q in t if q.type=='BSDF_PRINCIPLED'),None)
    if not b or not b.inputs['Base Color'].links: continue
    c=b.inputs['Base Color'].links[0].from_socket; o=next(q for q in t if q.type=='OUTPUT_MATERIAL'); d=t.new('ShaderNodeBsdfDiffuse'); e=t.new('ShaderNodeEmission'); e.inputs[1].default_value=.4; a=t.new('ShaderNodeAddShader'); L.new(c,d.inputs[0]); L.new(c,e.inputs[0]); L.new(d.outputs[0],a.inputs[0]); L.new(e.outputs[0],a.inputs[1])
    sp=t.new('ShaderNodeSeparateColor'); L.new(c,sp.inputs[0]); mt=t.new('ShaderNodeMath'); mt.operation='GREATER_THAN'; mt.inputs[1].default_value=.008; L.new(sp.outputs[1],mt.inputs[0]); tr=t.new('ShaderNodeBsdfTransparent'); mx=t.new('ShaderNodeMixShader'); L.new(mt.outputs[0],mx.inputs[0]); L.new(tr.outputs[0],mx.inputs[1]); L.new(a.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],o.inputs[0])
s.render.engine='CYCLES'; s.cycles.samples=20; s.cycles.transparent_max_bounces=32; s.render.film_transparent=True; s.view_settings.view_transform='Standard'; s.world=bpy.data.worlds.new('w'); s.world.use_nodes=True; w=s.world.node_tree.nodes['Background']; w.inputs[0].default_value=(1,1,1,1)
for o in list(bpy.data.objects): o.hide_render=True
c=bpy.data.cameras.new('c'); c.type='ORTHO'; co=bpy.data.objects.new('c',c); s.collection.objects.link(co); s.camera=co; co.rotation_euler=(math.pi/2,0,0); c.ortho_scale=1; co.location=(0,-5,.49); s.render.resolution_x=s.render.resolution_y=512
for k in range(k0,k1):
    R=random.Random(5+k); T=[]
    for n,ad,sc,en,de in K[k]:
        for i in range(ad):
            g=src[n][i%len(src[n])] if len(src[n])<4 else R.choice(src[n]); o=g.copy(); o.hide_render=False; s.collection.objects.link(o); x=((i+.5)/ad*2-1) if n[0]=='g' else R.uniform(-1,1); o.location=(x*en*.5,R.uniform(-de,de),0); o.rotation_mode='XYZ'; o.rotation_euler=(R.uniform(-.08,.08),R.uniform(-.1,.1)+x*.12,R.uniform(0,6.28)); q=sc*R.uniform(.72,1.1)*(1-.28*abs(x)); o.scale=(q,q,q); T.append(o)
    s.render.filepath=os.path.abspath(f'{O}/bitki{k}.png'); bpy.ops.render.render(write_still=True)
    for o in T: bpy.data.objects.remove(o)
