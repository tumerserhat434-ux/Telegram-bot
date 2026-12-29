# Poly Haven taramaları (CC0) -> oyun için azaltılmış üçgenli GLB (kayalar iki LOD, yükler, saha eşyaları)
import bpy,sys,os,math,random,json
from mathutils import Matrix,Vector,Euler
A,OUT=sys.argv[-2:]; bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; R=random.Random(3)
def imp(n,only=None):
    b=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{A}/{n}/1k/{n}_1k.gltf'); r=[o for o in bpy.data.objects if o not in b]; M=[o for o in r if o.type=='MESH' and (not only or o.name.split('.')[0] in only)]
    for o in M:
        o.data=o.data.copy(); o.data.transform(o.matrix_world); o.parent=None; o.matrix_world=Matrix()
    for o in r:
        if o not in M: bpy.data.objects.remove(o)
    return M
def dec(o,n):
    bpy.context.view_layer.objects.active=o; t=sum(len(p.vertices)-2 for p in o.data.polygons)
    if t>n:
        import bmesh; b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-5); b.to_mesh(o.data); b.free()
        m=o.modifiers.new('d','DECIMATE'); m.ratio=n/t; dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me
    for p in o.data.polygons: p.use_smooth=True
    return o
def cen(o):   # tabanı 0'a, merkezi orijine
    V=[v.co for v in o.data.vertices]; lo=Vector([min(v[k] for v in V) for k in range(3)]); hi=Vector([max(v[k] for v in V) for k in range(3)]); o.data.transform(Matrix.Translation((-(lo.x+hi.x)/2,-(lo.y+hi.y)/2,-lo.z))); return hi-lo
def tex(o,sz):
    for m in o.data.materials:
        for q in m.node_tree.nodes:
            if q.type=='TEX_IMAGE' and q.image and q.image.size[0]>sz: q.image.scale(sz,sz*q.image.size[1]//q.image.size[0]); q.image.pack()
def join(L,name):
    for o in s.objects: o.select_set(False)
    for o in L: o.select_set(True)
    bpy.context.view_layer.objects.active=L[0]; bpy.ops.object.join(); L[0].name=name; return L[0]
def dup(o,m): q=o.copy(); q.data=o.data.copy(); q.data.transform(m); s.collection.objects.link(q); return q
keep=[]
rk=imp('rock_moss_set_01',['rock_moss_set_01_rock02','rock_moss_set_01_rock04','rock_moss_set_01_rock01'])
for i,o in enumerate(rk):
    d=cen(o); k=2/max(d.x,d.y); o.data.transform(Matrix.Scale(k,4)); print('kaya',d*k); l=o.copy(); l.data=o.data.copy(); s.collection.objects.link(l); dec(o,760); dec(l,110); o.name=f'kaya{i}'; l.name=f'kaya{i}_uzak'; keep+=[o,l]
tex(rk[0],1024)
T=lambda x,y,z,a=0,rx=0,ry=0:Matrix.Translation((x,y,z))@Euler((rx,ry,a)).to_matrix().to_4x4()
b=imp('cement_bag')[0]; d=cen(b); print('torba',d); b.data.transform(Matrix.Rotation(math.pi/2 if d.y>d.x else 0,4,'Z')); dec(b,110); tex(b,512); d=cen(b); sx,sy,sz=.57/d.x,.47/d.y,.15/d.z; b.data.transform(Matrix.Diagonal((sx,sy,sz,1)))
L=[dup(b,T((-.29 if i%2 else .29)+R.uniform(-.012,.012),(-.24 if i//2 else .24)+R.uniform(-.01,.01),.141+y*.142,R.uniform(-.05,.05)+(math.pi if R.random()<.5 else 0))) for y in range(6) for i in range(4)]; bpy.data.objects.remove(b); keep.append(join(L,'yuk_cimento'))
b=imp('cardboard_box_01')[0]; d=cen(b); print('kutu',d); b.data.transform(Matrix.Rotation(math.pi/2 if d.y<d.x else 0,4,'Z')); dec(b,120); tex(b,512); d=cen(b); b.data.transform(Matrix.Diagonal((.38/d.x,.47/d.y,.35/d.z,1)))
L=[dup(b,T(-.39+x*.39+R.uniform(-.008,.008),-.24+z*.48+R.uniform(-.008,.008),.141+y*.345,(math.pi if R.random()<.5 else 0)+R.uniform(-.02,.02))) for y in range(3) for x in range(3) for z in range(2)]; bpy.data.objects.remove(b); keep.append(join(L,'yuk_kutu'))
b=imp('barrel_03')[0]; d=cen(b); print('varil',d); dec(b,420); tex(b,512); k=.88/d.z; b.data.transform(Matrix.Scale(k,4)); L=[dup(b,T(x,z,.141,R.uniform(0,6))) for x in(-.3,.3) for z in(-.25,.25)]; b.data.transform(Matrix.Scale(.8,4,Vector((1,0,0)))) if 0 else None; bpy.data.objects.remove(b); keep.append(join(L,'yuk_varil'))
for n,nm,t,sz,kk in(('Barrel_01','varil1',380,512,1),('concrete_road_barrier','bariyer',420,512,1),('old_tyre','lastik',420,512,1.9),('tree_stump_01','kutuk',520,512,1)):
    o=imp(n)[0]; print(nm,cen(o)); o.data.transform(Matrix.Scale(kk,4)); dec(o,t); tex(o,sz); o.name=nm; keep.append(o)
for o in s.objects: o.select_set(o in keep)
for o in keep: print(o.name,sum(len(p.vertices)-2 for p in o.data.polygons),[round(v,2) for v in o.dimensions])
bpy.ops.export_scene.gltf(filepath=OUT,export_format='GLB',use_selection=True,export_yup=True,export_image_format='WEBP',export_image_quality=80,export_animations=False,export_vertex_color='NONE',export_tangents=False)
print('OK',os.path.getsize(OUT))
