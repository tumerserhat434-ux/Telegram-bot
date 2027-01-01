# kabin2.py içine girer: Hyper3D parçaları (tools/hyper/kabin_parca.py çıktısı) kabinde yerine konur; kabuğa gölge verir, kendi ışığı ayrı haritaya pişer
import json,numpy as np
PK=sys.argv[5]; PD=np.load(PK+'/p.npz'); YR=json.load(open(PK+'/yer.json')) if os.path.exists(PK+'/yer.json') else {}; PO=[]
if len(YR.get('vites',[]))==2:      # vites tabanı: kabuktaki konsolun ya da tünelin üstü
    bpy.context.view_layer.update(); h=[]
    for dx,dz in((0,0),(.05,.05),(-.05,.05),(.05,-.05),(-.05,-.05)):
        r=sc.ray_cast(bpy.context.view_layer.depsgraph,G((YR['vites'][0]+dx,1.95,YR['vites'][1]+dz)),(0,0,-1)); h.append(r[1][2] if r[0] else 1.0)
    YR['vites']=[YR['vites'][0],round(sorted(h)[2]-.004,3),YR['vites'][1]]; json.dump(YR,open(PK+'/yer.json','w'),ensure_ascii=False,separators=(',',':')); print('vites tabanı',YR['vites'],h)
def yerlestir(a,X):
    if a=='direksiyon': c,s=math.cos(-.7),math.sin(-.7); X=np.stack([X[:,0],X[:,1]*c-X[:,2]*s,X[:,1]*s+X[:,2]*c],1)+[.58,2.005,1.872]
    if a=='vites': X=X+YR.get('vites',[.2,1.62,1.86])
    return X
_im=bpy.data.images.load(os.path.abspath(PK)+'/p_c.png'); PM=bpy.data.materials.new('parca'); PM.use_nodes=True; _t=PM.node_tree; _q=_t.nodes.new('ShaderNodeTexImage'); _q.image=_im; _t.links.new(_q.outputs[0],_t.nodes['Principled BSDF'].inputs['Base Color']); _t.nodes['Principled BSDF'].inputs['Roughness'].default_value=.7
for a in [str(q) for q in PD['ad']]:
    X=yerlestir(a,PD['X_'+a])[PD['VM_'+a]]; F=PD['FF_'+a]; U=PD['UU_'+a]; me=bpy.data.meshes.new('p_'+a); me.from_pydata([G(v) for v in X],[],F.tolist()); u=me.uv_layers.new(name='uv'); u.uv.foreach_set('vector',U[F].astype('f4').ravel()); me.polygons.foreach_set('use_smooth',[True]*len(F)); me.materials.append(PM); me.update(); o=bpy.data.objects.new('p_'+a,me); sc.collection.objects.link(o); PO.append(o)
bpy.ops.wm.save_as_mainfile(filepath=O+'/kabin.blend')
def parca_isik():
    I=bpy.data.images.new('p_l',1024,1024,float_buffer=True); q=_t.nodes.new('ShaderNodeTexImage'); q.image=I; _t.nodes.active=q; sel(PO); sc.cycles.samples=SPP; bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'}); I.filepath_raw=O+'/p_l.exr'; I.file_format='OPEN_EXR'; I.save(); print('parça ışığı')
