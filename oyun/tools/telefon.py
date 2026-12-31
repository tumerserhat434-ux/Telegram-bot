# Cep telefonunun önden görüntüsü: Blender'da modellenip Cycles ile çizilir. Ekranın yeri saydam kalır, oyun içeriği altından görünür.
# kullanım: python telefon.py <çıktı.png>
import bpy,sys,math
from mathutils import Vector
out=sys.argv[1]
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
W,H,D,R=.0756,.1622,.0086,.0118
def prof(w,h,r,n=22):
    P=[]
    for cx,cy,a0 in((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
        for i in range(n+1):
            a=math.radians(a0+90*i/n);P.append((cx+r*math.cos(a),cy+r*math.sin(a)))
    return P
def govde(ad,w,h,r,z0,z1,bev,mat,delik=None):
    cu=bpy.data.curves.new(ad,'CURVE');cu.dimensions='2D';cu.fill_mode='BOTH';cu.extrude=(z1-z0)/2-bev;cu.bevel_depth=bev;cu.bevel_resolution=8;cu.offset=-bev
    for P in[prof(w,h,r)]+([prof(*delik)] if delik else[]):
        sp=cu.splines.new('POLY');sp.points.add(len(P)-1);sp.use_cyclic_u=True
        for p,(x,y)in zip(sp.points,P):p.co=(x,y,0,1)
    o=bpy.data.objects.new(ad,cu);s.collection.objects.link(o);o.location.z=(z0+z1)/2;o.data.materials.append(mat);return o
def mat(ad,renk,rough,metal=0,cizik=0,camur=0,kat=0):
    m=bpy.data.materials.new(ad);m.use_nodes=True;t=m.node_tree;N=t.nodes;L=t.links;b=N['Principled BSDF'];b.inputs['Base Color'].default_value=(*renk,1);b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=rough;b.inputs['Coat Weight'].default_value=kat
    g=N.new('ShaderNodeNewGeometry')
    if cizik:
        mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(900,120,300);mp.inputs['Rotation'].default_value=(.3,.2,.6);L.new(g.outputs['Position'],mp.inputs[0])
        n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=2.2;n.inputs['Detail'].default_value=9;L.new(mp.outputs[0],n.inputs['Vector'])
        r=N.new('ShaderNodeMapRange');r.inputs[1].default_value=.42;r.inputs[2].default_value=.72;r.inputs[3].default_value=rough-.1;r.inputs[4].default_value=rough+cizik;L.new(n.outputs[0],r.inputs[0]);L.new(r.outputs[0],b.inputs['Roughness'])
        bu=N.new('ShaderNodeBump');bu.inputs['Strength'].default_value=.35;bu.inputs['Distance'].default_value=.0002;L.new(n.outputs[0],bu.inputs['Height']);L.new(bu.outputs[0],b.inputs['Normal'])
    if camur:
        n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=420;n.inputs['Detail'].default_value=8;L.new(g.outputs['Position'],n.inputs['Vector'])
        sx=N.new('ShaderNodeSeparateXYZ');L.new(g.outputs['Position'],sx.inputs[0]);k=N.new('ShaderNodeMapRange');k.inputs[1].default_value=-H*.30;k.inputs[2].default_value=-H*.52;k.inputs[3].default_value=0;k.inputs[4].default_value=1;L.new(sx.outputs[1],k.inputs[0])
        a=N.new('ShaderNodeMath');a.operation='ADD';L.new(n.outputs[0],a.inputs[0]);L.new(k.outputs[0],a.inputs[1]);q=N.new('ShaderNodeMapRange');q.inputs[1].default_value=1.20;q.inputs[2].default_value=1.52;q.inputs[4].default_value=camur;L.new(a.outputs[0],q.inputs[0])
        mx=N.new('ShaderNodeMix');mx.data_type='RGBA';mx.inputs[6].default_value=(*renk,1);mx.inputs[7].default_value=(.115,.082,.052,1);L.new(q.outputs[0],mx.inputs[0]);L.new(mx.outputs[2],b.inputs['Base Color'])
        me=N.new('ShaderNodeMath');me.operation='MULTIPLY_ADD';me.inputs[1].default_value=-metal;me.inputs[2].default_value=metal;L.new(q.outputs[0],me.inputs[0]);L.new(me.outputs[0],b.inputs['Metallic'])
    return m
cer=mat('cerceve',(.20,.205,.215),.30,1,.30,.95);kena=mat('kenar',(.004,.004,.005),.16,0,.03,.35);kilif=mat('kilif',(.022,.024,.026),.62,0,.18,.8)
E=(W-.0068,H-.0072,.0084)
govde('kilif',W+.0044,H+.0044,R+.0020,-D-.001,.0012,.0014,kilif,(W-.0002,H-.0002,R))
govde('cerceve',W,H,R,-D,0,.0011,cer,E);govde('cam',W-.0026,H-.0026,R-.0012,-.0008,.00045,.00035,kena,E)
# yan tuşlar, ahize ızgarası, ön kamera
for y,l in((.034,.0105),(.012,.016)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(W/2+.0020,y,-D/2+.001));o=bpy.context.object;o.scale=(.0034,l,.0030);m=o.modifiers.new('b','BEVEL');m.width=.0009;m.segments=4;o.data.materials.append(kilif)
def silindir(r,z,m,x,y,d=.0006):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=d,location=(x,y,z),vertices=64);o=bpy.context.object;o.data.materials.append(m);return o
siy=mat('siyah',(.002,.002,.002),.25);mer=mat('mercek',(.010,.014,.035),.04);hal=mat('halka',(.012,.012,.014),.4,1)
ky=H/2-.0092
silindir(.00215,.0004,siy,0,ky);silindir(.0012,.0008,hal,0,ky);silindir(.0010,.0012,mer,0,ky)
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,H/2-.0021,.0005));o=bpy.context.object;o.scale=(.0100,.0006,.0004);o.data.materials.append(siy)
# ışık: kapalı gökyüzü + iki yumuşak panel
w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.50,.56,.62,1);w.node_tree.nodes['Background'].inputs[1].default_value=.35
for loc,sz,e in(((-.16,.16,.20),.16,1.6),((.20,-.02,.10),.10,.7),((-.30,-.10,.16),.12,.5)):
    l=bpy.data.lights.new('l','AREA');l.size=sz;l.energy=e;o=bpy.data.objects.new('l',l);o.location=loc;o.rotation_euler=(Vector((0,0,0))-Vector(loc)).to_track_quat('-Z','Y').to_euler();s.collection.objects.link(o)
c=bpy.data.cameras.new('c');c.type='ORTHO';c.ortho_scale=.1700;o=bpy.data.objects.new('c',c);o.location=(.0006,0,.4);s.collection.objects.link(o);s.camera=o
s.render.engine='CYCLES';s.cycles.samples=160;s.cycles.use_denoising=True;s.render.film_transparent=True;s.view_settings.view_transform='AgX';s.view_settings.exposure=.2
s.render.resolution_x=480;s.render.resolution_y=960;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.filepath=out;bpy.ops.render.render(write_still=True)
