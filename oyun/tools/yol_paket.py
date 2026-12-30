# yol_esya.py çıktısı + Poly Haven covered_car (CC0) -> assets/yol.js:  python yol_paket.py <klasör> <doku kökü> <assets/yol.js>   (yol.q.glb, araba.q.glb: gltf-transform quantize)
import sys,base64,io,os,cv2,numpy as np
from PIL import Image
O,A,out=sys.argv[1:4]
if out=='araba':      # arabayı sadeleştir, tek parça yap (burun +z)
    import bpy,math
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=A+'/covered_car/1k/covered_car_1k.gltf'); L=[o for o in bpy.data.objects if o.type=='MESH']
    for o in L:
        m=o.modifiers.new('d','DECIMATE'); m.ratio=.8 if 'wheel' not in o.name else .28; bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.modifier_apply(modifier='d')
    g=[o for o in L if 'wheel' not in o.name]; t=[o for o in L if 'wheel' in o.name]
    for q in t: q.matrix_world.translation=q.matrix_world.translation
    for q,n in((g,'ar'),(t,'at')):
        bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in q]; bpy.context.view_layer.objects.active=q[0]; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
        if len(q)>1: bpy.ops.object.join()
        o=bpy.context.view_layer.objects.active; o.name=n; o.data.name=n; o.data.materials.clear(); o.data.materials.append(bpy.data.materials.new(n)); print(n,sum(len(p.vertices)-2 for p in o.data.polygons),[round(v,2) for v in o.bound_box[0]],[round(v,2) for v in o.bound_box[6]])
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.gltf(filepath=O+'/araba.glb',export_format='GLB',use_selection=True,export_yup=True,export_animations=False); sys.exit()
os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'; import bpy
rd=lambda n:cv2.imread(n,cv2.IMREAD_UNCHANGED)[...,:3][...,::-1].astype('f4')
I=bpy.data.images.load(O+'/yol_l.exr'); l=np.empty(len(I.pixels),'f4'); I.pixels.foreach_get(l); l=l.reshape(I.size[1],I.size[0],-1)[::-1][...,:3].mean(-1); l=cv2.medianBlur(l.astype('f4'),3); l=cv2.GaussianBlur(l,(0,0),1.2)
a=rd(O+'/yol_a.png'); mb=a.max(-1)>0; ao=np.clip(l,0,1)**.5*.72+.30; c=(a/255)**2.2*np.where(mb,ao,1)[...,None]
def webp(x,q):
    b=io.BytesIO(); Image.fromarray(np.clip(x,0,255).astype('u1')).save(b,'WEBP',quality=q,method=6); print(len(b.getvalue())//1024,'KB'); return 'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
b6=lambda n:base64.b64encode(open(O+'/'+n,'rb').read()).decode(); T=A+'/covered_car/1k/textures/covered_car_'
D=dict(g=b6('yol.q.glb'),c=webp(c**(1/2.2)*255,86),n=webp(rd(O+'/yol_n.png'),78),ag=b6('araba.q.glb'),ac=webp(rd(T+'diff_1k.jpg'),80),an=webp(rd(T+'nor_gl_1k.jpg'),76))
open(out,'w').write('window.YOLE={'+',\n'.join(f'{k}:"{v}"' for k,v in D.items())+'};\n'); print(os.path.getsize(out)//1024,'KB toplam')
