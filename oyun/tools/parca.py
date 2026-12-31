# Modelleme yardımcıları + tek seferlik önizleme/pişirme (ekskavator.py, damper.py, kamyon_kabin.py kullanır)
from pisir import *
import os,sys
from shapely.geometry import Polygon
PI=math.pi; RX=lambda a:Matrix.Rotation(a,4,'X'); RY=lambda a:Matrix.Rotation(a,4,'Y'); T=lambda *p:Matrix.Translation(Vector(p))
SAG=RY(PI/2); ARK=RY(PI); UST=RX(-PI/2); D={'g':'ana'}        # D['g']: o an kurulan parça
def _k(k): return {'g':D['g'],'asim':True,**k}
def prizma(P,x0,x1,r,m,F=None,seg=2,yon='x',**k):         # pahlı ekstrüzyon; yon x: P=(z,y)
    f=(lambda a,b,c:Vector((c,b,a))) if yon=='x' else (lambda a,b,c:Vector((a,c,b))) if yon=='y' else (lambda a,b,c:Vector((a,b,c)))
    b=bmesh.new(); A_=[b.verts.new(f(p[0],p[1],x0)) for p in P]; B_=[b.verts.new(f(p[0],p[1],x1)) for p in P]; n=len(P)
    b.faces.new(A_); b.faces.new(B_[::-1]); [b.faces.new([A_[i],B_[i],B_[(i+1)%n],A_[(i+1)%n]]) for i in range(n)]
    if r>0: bmesh.ops.bevel(b,geom=[e for e in b.edges if len(e.link_faces)==2 and e.calc_face_angle(0)>.35],offset=r,segments=seg,affect='EDGES',profile=.5,clamp_overlap=True)
    b.verts.index_update(); v=[(F or I4)@q.co for q in b.verts]; fs=[[q.index for q in g.verts] for g in b.faces]; b.free(); return mk(v,fs,m,**_k(k))
kut=lambda c,d,r,m,**k:rbox(c,d,r,m,**_k(k)); tor=lambda p,m,F,seg=20,**k:lathe(p,m,F,seg,**_k(k)); boru=lambda P,r,m,seg=8,**k:tube(P,r,m,seg,**_k(k)); sac=lambda R,t,m,F,**k:levha(R,t,m,F,**_k(k))
YF_=Matrix(((0,0,1,0),(0,1,0,0),(1,0,0,0),(0,0,0,1)))      # yerel (a,b,c) -> z=a, y=b, x=c
def yan(R,x,t,m,**k): return sac([[(p[0],p[1]) for p in r] for r in R],t,m,T(x,0,0)@YF_,**k)      # (z,y) düzleminde delikli sac
def pim(x0,x1,y,z,r,m='celik',seg=20,b=.012,**k): return tor([(0,x0),(r-b,x0),(r,x0+b),(r,x1-b),(r-b,x1),(0,x1)],m,T(0,y,z)@SAG,seg,**k)
def yay(z,y,r,a,b,n=8): return [(z+math.cos(math.radians(a+(b-a)*i/n))*r,y+math.sin(math.radians(a+(b-a)*i/n))*r) for i in range(n+1)]
def kose(P,r,n=6):        # köşeleri yuvarlatılmış 3B yol
    P=[Vector(p) for p in P]; o=[P[0]]
    for a,b,c in zip(P,P[1:],P[2:]):
        q=min(r,(a-b).length*.45,(c-b).length*.45); s=b+(a-b).normalized()*q; e=b+(c-b).normalized()*q
        for i in range(n+1): t=i/n; o.append(s*(1-t)**2+b*2*t*(1-t)+e*t*t)
    return o+[P[-1]]
def yuv(P,r,res=5):       # kapalı 2B çokgenin köşelerini yuvarla
    q=Polygon(P); q=q.buffer(-r,resolution=res).buffer(2*r,resolution=res).buffer(-r,resolution=res); return list(q.exterior.coords)[:-1]
def ote(P,d,r=0,res=5):   # içeri kaydır (d>0), istenirse yuvarla
    q=Polygon(P).buffer(-d,join_style=2); q=q.buffer(-r,resolution=res).buffer(r,resolution=res) if r else q; return list(q.exterior.coords)[:-1]
def kes2(P,z0,z1,y0,y1):  # çokgenin dikdörtgenle kesişimi
    q=Polygon(P).intersection(Polygon([(z0,y0),(z1,y0),(z1,y1),(z0,y1)])); return list(q.exterior.coords)[:-1]
def supur(yol,pr,m,kap=True,**k):        # yol: [(P,dışa,yukarı)], pr: kapalı kesit
    n=len(pr); vs=[p+a*x+b*y for p,a,b in yol for x,y in pr]; fs=[[i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j] for i in range(len(yol)-1) for j in range(n)]
    if kap: fs+=[list(range(n))[::-1],[(len(yol)-1)*n+j for j in range(n)]]
    return mk(vs,fs,m,**_k(k))
FT=['/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf']
def yazi(t,F,h,m,dr=.0016,ara=1.,**k):
    c=bpy.data.curves.new('y','FONT'); c.body=t; c.font=bpy.data.fonts.load(FT[0],check_existing=True); c.size=h; c.extrude=dr/2; c.space_character=ara; c.align_x='CENTER'; c.align_y='CENTER'; o=bpy.data.objects.new('y',c); sc.collection.objects.link(o); e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me=e.to_mesh()
    vs=[F@Vector(v.co) for v in me.vertices]; fs=[list(p.vertices) for p in me.polygons]; bpy.data.objects.remove(o); return mk(vs,fs,m,smooth=False,**_k({'w':1.4,**k}))
civ=lambda c,F,r=.011,m='galv',h=.009,**k:tor([(0,h-.002),(r*.55,h-.002),(r*.6,h),(r,h),(r,0)],m,Matrix.Translation(Vector(c))@F,6,smooth=False,**{'w':.8,**k})
def hortum(P,r,m='hortum',n=40,hal=0,**k):        # kangallı hortum: halka oluklu
    Q=cr(P,n); boru(Q,r,m,8,**k)
tri=lambda L:sum(len(p.vertices)-2 for o in L for p in o.data.polygons)
def kopya(o,M,n='k'):
    q=o.copy(); q.data=o.data.copy(); q.name=n; sc.collection.objects.link(q); q.data.transform(M)
    if M.determinant()<0: q.data.flip_normals()
    return q
GM=lambda M:Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))@M@Matrix(((1,0,0,0),(0,0,1,0),(0,-1,0,0),(0,0,0,1)))      # oyun uzayı dönüşümü -> blender
def dunya(isik=1.):
    sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.use_denoising=False; sc.cycles.diffuse_bounces=3; w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background'].inputs; bg[0].default_value=(1,1,1,1); bg[1].default_value=isik
    bpy.ops.mesh.primitive_plane_add(size=60,location=(0,0,0)); zem=bpy.context.object; zm=bpy.data.materials.new('zem'); zm.use_nodes=True; zm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.16,.14,.12,1); zem.data.materials.append(zm); return bg
def onizle(O,KM,YER,ornek=24,cam=(),W=960,H=700):       # KM: (konum,bakış,mercek); YER: parça -> [yerleşim matrisleri]
    bg=dunya(); L=list(OB)
    g=bpy.data.materials.new('camo'); g.use_nodes=True; b=g.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.01,.012,.014,1); b.inputs['Roughness'].default_value=.03
    for o in L:
        if o['g'] in cam: o.data.materials.clear(); o.data.materials.append(g)
        M=YER.get(o['g'])
        if M is None: continue
        for i,m in enumerate(M): q=kopya(o,I4); q.matrix_world=GM(m)
        o.hide_render=True
    bg[0].default_value=(.75,.8,.88,1); bg[1].default_value=.8; l=bpy.data.lights.new('s','SUN'); l.energy=3.2; l.angle=.05; lo=bpy.data.objects.new('s',l); lo.rotation_euler=(.8,.25,.7); sc.collection.objects.link(lo); sc.cycles.samples=ornek; sc.cycles.use_denoising=True
    try: sc.cycles.denoiser='OPENIMAGEDENOISE'
    except Exception: sc.cycles.use_denoising=False
    sc.view_settings.view_transform='AgX'; sc.render.resolution_x,sc.render.resolution_y=W,H
    for i in[int(q) for q in os.environ.get('KAM','0123')]:
        p,h,L_=KM[i]; cc=bpy.data.cameras.new('c'); cc.lens=L_; o=bpy.data.objects.new('c',cc); sc.collection.objects.link(o); o.location=G(p); o.rotation_euler=(G(h)-G(p)).to_track_quat('-Z','Y').to_euler(); sc.camera=o; sc.render.filepath=f'{O}/on{i}.png'; bpy.ops.render.render(write_still=True)
def pisir_hepsi(O,ad,RES,SPP,YER,cam=(),ayna=(),ek=(),ORN=(6,8,6)):   # her parça kendi yerinde (kapanma ışığı) pişer; ayna: x'i aynalanacak parçalar; glb: parça adları = g
    bg=dunya(); N={}; [N.setdefault(o['g'],[]).append(o) for o in OB]; dk=[k for k in N if k not in cam and not k.startswith('l_')]; AN=[o for k in dk for o in N[k]]; print('ucgen',{k:tri(v) for k,v in N.items()},flush=True)
    uvle(AN); BK=[birles(N[k],k) for k in dk]; paketle(BK); EK=[]
    for o in BK:
        M=YER.get(o.name) or [I4]; o.matrix_world=GM(M[0]); EK+=[]
        for m in M[1:]: q=kopya(o,I4,'g'); q.matrix_world=GM(m); EK.append(q)
        if o.name in ayna: q=kopya(o,Matrix.Scale(-1,4,(1,0,0)),'g'); EK.append(q)
    for k in cam: [setattr(o,'hide_render',True) for o in N.get(k,[])]
    for k in N:
        if k.startswith('l_'): [setattr(o,'hide_render',True) for o in N[k]]
    def img(n,nc,s=RES,fl=False):
        I=bpy.data.images.new(n,s,s,float_buffer=fl)
        if not fl: I.colorspace_settings.name='Non-Color' if nc else 'sRGB'
        for M in MT.values(): t=M.node_tree.nodes; q=t.get('bk') or t.new('ShaderNodeTexImage'); q.name='bk'; q.image=I; [setattr(x,'select',False) for x in t]; q.select=True; t.active=q
        return I
    def kay(I,n,f='PNG'): I.filepath_raw=O+'/'+n; I.file_format=f; I.save(); print(n,flush=True)
    for M in MT.values(): M.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=0
    sc.render.bake.margin=5; sc.render.bake.use_clear=False; bpy.context.view_layer.update(); sel(BK)
    RN=min(RES,2048); I=img('n',True,RN); sc.cycles.samples=ORN[0]; bpy.ops.object.bake(type='NORMAL',normal_space='TANGENT'); kay(I,ad+'_n.png')
    I=img('a',False); sc.cycles.samples=ORN[1]; bpy.ops.object.bake(type='DIFFUSE',pass_filter={'COLOR'}); kay(I,ad+'_a.png')
    I=img('r',True,RN); sv={}
    for n,M in MT.items(): t=M.node_tree; ot=t.nodes['Material Output']; sv[n]=ot.inputs[0].links[0].from_socket; t.links.new(t.nodes['rm'].outputs[0],ot.inputs[0])
    sc.cycles.samples=ORN[2]; bpy.ops.object.bake(type='EMIT'); kay(I,ad+'_r.png')
    for n,M in MT.items(): t=M.node_tree; t.links.new(sv[n],t.nodes['Material Output'].inputs[0])
    I=img('l',True,min(RES//2,1024),True); sc.cycles.samples=SPP; bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'}); kay(I,ad+'_l.exr','OPEN_EXR')
    CK=[birles(N[k],k) for k in N if k in cam or k.startswith('l_')]; M=bpy.data.materials.new('ck')
    for o in BK+CK: o.hide_render=False; o.matrix_world=I4; o.data.materials.clear(); o.data.materials.append(M); [setattr(p,'material_index',0) for p in o.data.polygons]
    bpy.context.view_layer.update(); sel(BK+CK); bpy.ops.export_scene.gltf(filepath=f'{O}/{ad}.glb',export_format='GLB',use_selection=True,export_yup=True,export_animations=False,export_tangents=False); print('BITTI',flush=True)
