# Blender yardımcıları: diziden ağ, malzeme, dik izdüşüm resmi
import bpy,numpy as np,math
from mathutils import Vector,Matrix
def bos(): bpy.ops.wm.read_factory_settings(use_empty=True)
def B(P): return np.stack([P[:,0],-P[:,2],P[:,1]],1)      # oyun -> Blender
def G(P): return np.stack([P[:,0],P[:,2],-P[:,1]],1)      # Blender -> oyun
def ag(ad,P,F,U=None,N=None):
    me=bpy.data.meshes.new(ad);me.vertices.add(len(P));me.vertices.foreach_set('co',B(P).astype('f4').ravel());me.loops.add(len(F)*3);me.loops.foreach_set('vertex_index',F.astype('i4').ravel());me.polygons.add(len(F));me.polygons.foreach_set('loop_start',np.arange(0,len(F)*3,3,dtype='i4'))
    if U is not None:
        u=me.uv_layers.new(name='uv');u.uv.foreach_set('vector',U.astype('f4').reshape(-1))
    me.polygons.foreach_set('use_smooth',np.ones(len(F),bool));me.update();me.validate()
    if N is not None:me.normals_split_custom_set(B(N).tolist())
    o=bpy.data.objects.new(ad,me);bpy.context.scene.collection.objects.link(o);return o
def resim(ad,a,renk=1):      # a: uint8 HxWx3, üst satır önce
    h,w=a.shape[:2];i=bpy.data.images.new(ad,w,h,alpha=False,is_data=not renk);q=np.ones((h,w,4),'f4');q[...,:3]=a[::-1].astype('f4')/255;i.pixels.foreach_set(q.ravel());i.update();i.pack();return i
def malz(ad,c,mr=None,n=None,duz=0):
    m=bpy.data.materials.new(ad);m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF'];L=t.links.new
    def T(i):
        x=t.nodes.new('ShaderNodeTexImage');x.image=i;return x
    k=T(c)
    if duz:
        e=t.nodes.new('ShaderNodeEmission');L(k.outputs[0],e.inputs[0]);L(e.outputs[0],t.nodes['Material Output'].inputs[0]);return m
    L(k.outputs[0],b.inputs['Base Color'])
    if mr:
        s=t.nodes.new('ShaderNodeSeparateColor');L(T(mr).outputs[0],s.inputs[0]);L(s.outputs[1],b.inputs['Roughness']);L(s.outputs[2],b.inputs['Metallic'])
    if n:
        q=t.nodes.new('ShaderNodeNormalMap');L(T(n).outputs[0],q.inputs[1]);L(q.outputs[0],b.inputs['Normal'])
    return m
def sahne(w=1200,h=800,ornek=16,isik=1):
    s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=ornek;s.cycles.use_denoising=ornek>4;s.render.resolution_x,s.render.resolution_y=w,h;s.view_settings.view_transform='Standard'
    q=bpy.data.worlds.new('w');s.world=q;q.use_nodes=True;q.node_tree.nodes['Background'].inputs[0].default_value=(.75,.8,.85,1);q.node_tree.nodes['Background'].inputs[1].default_value=.9
    if isik:
        l=bpy.data.lights.new('s','SUN');l.energy=2.5;l.angle=.3;o=bpy.data.objects.new('s',l);o.rotation_euler=(.7,.3,.6);s.collection.objects.link(o)
    c=bpy.data.cameras.new('c');o=bpy.data.objects.new('c',c);s.collection.objects.link(o);s.camera=o;return s,o
# dik bakış: yon 'x','-x','z','-z','y' (oyun eksenleri), merkez (oyun), genişlik m
def dik(s,o,yon,mer,gen,yol,izgara=.25):
    d={'x':(1,0,0),'-x':(-1,0,0),'z':(0,0,1),'-z':(0,0,-1),'y':(0,1,0)}[yon];f=lambda v:Vector((v[0],-v[2],v[1]));o.data.type='ORTHO';o.data.ortho_scale=gen;o.location=f(mer)+f(d)*20;o.rotation_euler=(-f(d)).to_track_quat('-Z','Y').to_euler();s.render.filepath=yol;bpy.ops.render.render(write_still=True)
    if izgara:
        from PIL import Image,ImageDraw
        im=Image.open(yol).convert('RGB');W,H=im.size;k=W/gen;dr=ImageDraw.Draw(im);a,b={'x':((2,-1),(1,1)),'-x':((2,1),(1,1)),'z':((0,1),(1,1)),'-z':((0,-1),(1,1)),'y':((0,1),(2,-1))}[yon]
        n=int(np.ceil(gen/izgara))+2
        for i in range(-n,n):
            v=(round(mer[a[0]]/izgara)+i)*izgara;x=W/2+(v-mer[a[0]])*a[1]*k;dr.line([(x,0),(x,H)],fill=(255,255,0) if abs(v-round(v))<1e-6 else (90,200,90));dr.text((x+2,2),f'{v:g}',fill=(255,255,255),stroke_width=1,stroke_fill=(0,0,0))
            v=(round(mer[b[0]]/izgara)+i)*izgara;y=H/2-(v-mer[b[0]])*b[1]*k;dr.line([(0,y),(W,y)],fill=(255,255,0) if abs(v-round(v))<1e-6 else (90,200,90));dr.text((2,y+1),f'{v:g}',fill=(255,255,255),stroke_width=1,stroke_fill=(0,0,0))
        im.save(yol)
