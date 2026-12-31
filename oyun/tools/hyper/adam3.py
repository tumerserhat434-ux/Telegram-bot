# pişmiş adam -> iskeletli glb + kaplamalar (js): python adam3.py <klasör> <insan.glb> <assets/sofor.js> [canta npz klasörü]
import sys,os,io,base64;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from ortak import *
from PIL import Image
O,IN,CK=sys.argv[1:4];D=np.load(O+'/pis.npz');A=np.load(O+'/adam.npz');B_=list(A['B']);X=D['X'];FF=D['FF'];VM=D['VM'];w=D['w'];c=D['renk'].astype(float)/255
import cv2
def webp(x,q):
    b=io.BytesIO();Image.fromarray(np.clip(x*255+.5,0,255).astype('u1')).save(b,'WEBP',quality=q,method=6);print(len(b.getvalue())//1024,'KB');return 'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
ao=D['golge'].astype(float)[...,:1]/255;c=c*(.72+.28*ao);mr=D['mr'].astype(float)/255;orm=np.concatenate([ao,np.clip(mr[...,1:2]*.8+.2,.45,1),mr[...,2:3]*.6],-1);yo=D['yon'].astype(float)/255
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=IN);r=bpy.data.objects['isci1'];r.animation_data_clear()
for q in list(bpy.data.objects):
    if q is not r:bpy.data.objects.remove(q)
for b in r.pose.bones:b.matrix_basis.identity()
# ten: ayrı malzeme adı (oyunda yumuşak ışık geçirgenliği)
U=D['UU'];px=(U[FF].mean(1)*2047).astype(int);hsv=cv2.cvtColor(c.astype('f4'),cv2.COLOR_RGB2HSV);h=hsv[2047-px[:,1],px[:,0]] if 0 else hsv[2047-px[:,1],px[:,0]];y=X[VM[FF]].mean(1);ten=(w[VM[FF]].mean(1)[:,B_.index('Bip01 Head')]>.3)&(h[:,0]<40)&(h[:,1]>.2)&(h[:,2]>.38);print('ten yüz',ten.sum())
me=bpy.data.meshes.new('sofor_ag');me.from_pydata(B(X).tolist(),[],VM[FF].tolist());uv=me.uv_layers.new(name='uv');uv.uv.foreach_set('vector',U[FF].astype('f4').ravel())
for n in('body_sofor','head_sofor'):me.materials.append(bpy.data.materials.new(n))
me.polygons.foreach_set('material_index',ten.astype('i4'));me.polygons.foreach_set('use_smooth',np.ones(len(FF),bool));me.update();o=bpy.data.objects.new('sofor_ag',me);bpy.context.scene.collection.objects.link(o)
for i,n in enumerate(B_):
    if w[:,i].max()<=0:continue
    g=o.vertex_groups.new(name=n)
    for v in np.where(w[:,i]>0)[0]:g.add([int(v)],float(w[v,i]),'REPLACE')
r.name='sofor';o.parent=r;o.matrix_parent_inverse=r.matrix_world.inverted();m=o.modifiers.new('a','ARMATURE');m.object=r;bpy.context.view_layer.update()
bpy.ops.export_scene.gltf(filepath=O+'/sofor.glb',export_format='GLB',export_animations=False,export_yup=True,export_skins=True,export_image_format='NONE',export_vertex_color='NONE',export_tangents=False,export_morph=False,export_def_bones=False)
g=open(O+'/sofor.glb','rb').read();print('glb',len(g)//1024,'KB')
open(CK,'w').write('window.SOFOR={g:"%s",\nc:"%s",\no:"%s",\nn:"%s"};\n'%(base64.b64encode(g).decode(),webp(c,90),webp(cv2.resize(orm.astype('f4'),(1024,1024),interpolation=cv2.INTER_AREA),86),webp(yo,86)));print(os.path.getsize(CK)//1024,'KB toplam')
