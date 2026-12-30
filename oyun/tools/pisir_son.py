# Ortak son adım: grupları birleştir, UV paketle, a/n/l/r dokularını pişir, glb yaz (lastikci.py ve tir_yuk.py kullanır)
from pisir import *
def pisir(OB,AD,O,ad,RES,SPP):
    uvle(OB); GR=[[o for o in OB if o['g']==k] for k in AD]; BK=[birles(L,k) for L,k in zip(GR,AD)]; paketle(BK,.0014)
    def img(n,nc,fl=False):
        I=bpy.data.images.new(n,RES,RES,float_buffer=fl)
        if not fl: I.colorspace_settings.name='Non-Color' if nc else 'sRGB'
        for M in MT.values(): t=M.node_tree.nodes; q=t.get('bk') or t.new('ShaderNodeTexImage'); q.name='bk'; q.image=I; [setattr(x,'select',False) for x in t]; q.select=True; t.active=q
        return I
    def kay(I,n,f='PNG'): I.filepath_raw=O+'/'+n; I.file_format=f; I.save(); print(n,flush=True)
    for M in MT.values(): M.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=0
    sc.render.bake.margin=4; sc.render.bake.use_clear=False; sel(BK)
    I=img('n',True); sc.cycles.samples=6; bpy.ops.object.bake(type='NORMAL'); kay(I,ad+'_n.png')
    I=img('a',False); sc.cycles.samples=8; bpy.ops.object.bake(type='DIFFUSE',pass_filter={'COLOR'}); kay(I,ad+'_a.png')
    I=img('l',True,True); sc.cycles.samples=SPP; bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'}); kay(I,ad+'_l.exr','OPEN_EXR')
    for n,M in MT.items(): t=M.node_tree; t.links.new(t.nodes['rm'].outputs[0],t.nodes['Material Output'].inputs[0])
    I=img('r',True); sc.cycles.samples=6; bpy.ops.object.bake(type='EMIT'); kay(I,ad+'_r.png')
    M=bpy.data.materials.new('ck')
    for o in BK: o.matrix_world=I4; o.data.materials.clear(); o.data.materials.append(M); [setattr(p,'material_index',0) for p in o.data.polygons]
    sel(BK); bpy.ops.export_scene.gltf(filepath=f'{O}/{ad}.glb',export_format='GLB',use_selection=True,export_yup=True,export_animations=False,export_tangents=False); print('BITTI',flush=True)
