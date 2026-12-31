# tek parça eşya: ham glb -> sade ağ + pişmiş kaplama (js): python esya.py <pbr.glb> <boy m> <üçgen> <kaplama px> <ad> <çıktı.js> [çevir derece] [npz: ağ buraya, js'e yalnız kaplama]
import sys,os,io,base64;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from ortak import *
from ham import oku
from PIL import Image
import xatlas,cv2
GL,BOY,AZ,R_,AD,CK=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5],sys.argv[6];D=dict(oku(GL));P=D['P'];F=D['F']
P=P-(P.min(0)+P.max(0))/2;P*=BOY/np.ptp(P[:,1])
if len(sys.argv)>7:a=np.radians(float(sys.argv[7]));P=P@np.array([[np.cos(a),0,-np.sin(a)],[0,1,0],[np.sin(a),0,np.cos(a)]])
_,i,KF=np.unique((P*2e5).round().astype(np.int64),axis=0,return_index=True,return_inverse=True);KF=KF.ravel()[F];Q=P[i];KF=KF[(KF[:,0]!=KF[:,1])&(KF[:,1]!=KF[:,2])&(KF[:,0]!=KF[:,2])]
bos();o=ag('az',Q,KF);bpy.context.view_layer.objects.active=o;o.select_set(True);d=o.modifiers.new('d','DECIMATE');d.ratio=AZ/len(KF);bpy.ops.object.modifier_apply(modifier='d');me=o.data;X=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',X);X=G(X.reshape(-1,3)).astype(float);me.calc_loop_triangles();FA=np.array([t.vertices for t in me.loop_triangles])
c=xatlas.ChartOptions();c.max_iterations=3;c.max_cost=6;t=np.sqrt(R_**2*.8/(np.linalg.norm(np.cross(X[FA[:,1]]-X[FA[:,0]],X[FA[:,2]]-X[FA[:,0]]),axis=1)/2).sum())
while 1:
    p=xatlas.PackOptions();p.resolution=R_;p.padding=3;p.texels_per_unit=t;a=xatlas.Atlas();a.add_mesh(X.astype('f4'),FA.astype('u4'));a.generate(c,p)
    if a.atlas_count==1:break
    t*=.97
VM,FF,UU=a[0];FF=FF.astype(int);UU=UU.astype(float);UU/=[1,1] if UU.max()<=1.001 else [a.width,a.height];print('sade',len(FA),'köşe',len(VM),'texel/m',round(t))
bos();s,_=sahne(64,64,4,0);h=ag('h',P,F,D['U'][F]);l=ag('l',X,VM[FF],UU[FF]);im=bpy.data.images.new('b',R_,R_,alpha=True,float_buffer=True,is_data=True);im.generated_color=(0,0,0,0)
ml=bpy.data.materials.new('l');ml.use_nodes=True;x=ml.node_tree.nodes.new('ShaderNodeTexImage');x.image=im;ml.node_tree.nodes.active=x;l.data.materials.append(ml);b=s.render.bake;b.margin=8;b.margin_type='EXTEND';s.cycles.use_denoising=False;l.select_set(True);h.select_set(True);bpy.context.view_layer.objects.active=l;b.use_selected_to_active=True;b.cage_extrusion=.006;b.max_ray_distance=.014;Z={}
C=resim('c',D['c'],0);M=resim('m',D['mr'],0);NN=resim('n',D['n'],0);C2=resim('c2',D['c'])
for tur in('renk','mr','yon','golge'):
    h.data.materials.clear()
    if tur in('renk','mr'):h.data.materials.append(malz('h',C if tur=='renk' else M,duz=1));s.cycles.samples=4;bpy.ops.object.bake(type='EMIT')
    elif tur=='yon':h.data.materials.append(malz('h',C2,None,NN));b.normal_space='TANGENT';bpy.ops.object.bake(type='NORMAL')
    else:h.select_set(False);b.use_selected_to_active=False;h.hide_render=True;s.world.light_settings.distance=.2;s.cycles.samples=24;bpy.ops.object.bake(type='AO')
    q=np.empty(R_*R_*4,'f4');im.pixels.foreach_get(q);Z[tur]=np.clip(q.reshape(R_,R_,4)[::-1,:,:3],0,1).astype(float)
def webp(x,q):
    b=io.BytesIO();Image.fromarray(np.clip(x*255+.5,0,255).astype('u1')).save(b,'WEBP',quality=q,method=6);print(len(b.getvalue())//1024,'KB');return 'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
ao=Z['golge'][...,:1];orm=np.concatenate([ao,np.clip(Z['mr'][...,1:2]*.8+.2,.35,1),Z['mr'][...,2:3]*.6],-1)
bos();e=ag('canta',X,VM[FF],UU[FF]);e.data.polygons.foreach_set('use_smooth',np.ones(len(FF),bool));g=CK+'.glb';bpy.ops.export_scene.gltf(filepath=g,export_format='GLB',export_animations=False,export_yup=True,export_image_format='NONE',export_materials='NONE');y=open(g,'rb').read();os.remove(g)
np.savez(CK+'.npz' if len(sys.argv)<9 else sys.argv[8],X=X,FF=FF,VM=VM,UU=UU)
open(CK,'w').write('window.%s={g:"%s",\nc:"%s",\no:"%s",\nn:"%s"};\n'%(AD,base64.b64encode(y).decode() if len(sys.argv)<9 else '',webp(Z['renk']*(.72+.28*ao),90),webp(cv2.resize(orm.astype('f4'),(R_//2,R_//2),interpolation=cv2.INTER_AREA),86),webp(Z['yon'],86)));print(os.path.getsize(CK)//1024,'KB')
