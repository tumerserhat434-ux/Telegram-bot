# Ana menünün garaj salonu: çelik kolonlu nakliye garajı. Işık Cycles ile pişirilir (zemin/duvar: ışık haritası, eşyalar: köşe rengi)
# kullanım: python garaj.py <doku klasörü> <çıktı klasörü>   (koordinat: x sağ, y yukarı, z kameraya doğru)
import bpy,bmesh,sys,os,math,json,glob,numpy as np
from mathutils import Vector,Matrix
from PIL import Image,ImageFilter
from scipy.ndimage import gaussian_filter,zoom
A,O=sys.argv[-2:]; R=np.random.default_rng(3)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
G=lambda v:Vector((v[0],-v[2],v[1])); lin=lambda h:np.array([(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in(int(h[i:i+2],16)/255 for i in(0,2,4))])
X0,X1,Z0,Z1,H=-13,13,-7,13,7.6; BR=2.5
def mat(n,c=(.7,)*3,em=None):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=.8
    if em: b.inputs['Emission Color'].default_value=(*em[:3],1); b.inputs['Emission Strength'].default_value=em[3]
    return m
M={'zemin':mat('zemin',(.34,.335,.32)),'sac':mat('sac',(.40,.41,.41)),'tugla':mat('tugla',(.33,.13,.09)),'kepenk':mat('kepenk',(.42,.44,.46)),'tavan':mat('tavan',(.12,.125,.13)),'on':mat('on',(.35,.34,.33)),'celik':mat('celik',(.45,.2,.15)),'esya':mat('esya',(.3,.3,.3)),'lamba':mat('lamba',(1,1,1),(1,.93,.82,11)),'cam':mat('cam',(1,1,1),(.72,.86,1,5.2))}
def obj(n,vs,fs,m,uv0=None,uv1=None,col=None):
    me=bpy.data.meshes.new(n); me.from_pydata([G(v) for v in vs],[],fs); o=bpy.data.objects.new(n,me); sc.collection.objects.link(o); me.materials.append(M[m])
    if uv0 is not None:
        for k,U in(('UVMap',uv0),('isik',uv1)):
            if U is None: continue
            L=me.uv_layers.new(name=k)
            for p in me.polygons:
                for l in p.loop_indices: L.data[l].uv=U[me.loops[l].vertex_index]
    return o
# --- düz yüzeyler: her biri ışık haritasında kendi dikdörtgeninde. (ad, malzeme, köşe, u ekseni, v ekseni, u boy, v boy, doku metre, harita dikdörtgeni px)
LW,LH=2048,1600; DZ=[]
def duz(n,m,p,u,v,a,b,dk,r):
    p,u,v=map(np.array,(p,u,v)); vs=[p,p+u*a,p+u*a+v*b,p+v*b]; q=np.array(r,float); uv1=[(q[0]/LW,1-(q[1]+q[3])/LH),((q[0]+q[2])/LW,1-(q[1]+q[3])/LH),((q[0]+q[2])/LW,1-q[1]/LH),(q[0]/LW,1-q[1]/LH)]
    o=obj(n,[tuple(map(float,x)) for x in vs],[[0,1,2,3]],m,[(0,0),(a/dk,0),(a/dk,b/dk),(0,b/dk)],uv1); DZ.append((o,r,p,u,v,a,b)); return o
W=X1-X0; D=Z1-Z0
duz('zemin','zemin',(X0,0,Z1),(1,0,0),(0,0,-1),W,D,4.2,(0,0,1664,1280))
duz('arka_t','tugla',(X0,0,Z0),(1,0,0),(0,1,0),W,BR,1.9,(0,1290,1024,98)); duz('arka_s','sac',(X0,BR,Z0),(1,0,0),(0,1,0),W,H-BR,2.4,(0,1396,1024,200))
duz('sol_t','tugla',(X0,0,Z1),(0,0,-1),(0,1,0),D,BR,1.9,(1034,1290,788,98)); duz('sol_s','sac',(X0,BR,Z1),(0,0,-1),(0,1,0),D,H-BR,2.4,(1034,1396,788,200))
duz('sag_t','tugla',(X1,0,Z0),(0,0,1),(0,1,0),D,BR,1.9,(1674,0,98,788)[:0] or (1672,0,372,46)); duz('sag_s','sac',(X1,BR,Z0),(0,0,1),(0,1,0),D,H-BR,2.4,(1672,54,372,94))
KP=[(4.9,4.4,5.0)]; 
for i,(x,w,h) in enumerate(KP): duz('kepenk%d'%i,'kepenk',(x-w/2,0,Z0+.06),(1,0,0),(0,1,0),w,h,2.0,(1672,160,300,340))
duz('tavan','tavan',(X0,H,Z0),(1,0,0),(0,0,1),W,D,3,(1672,520,300,230)); 
on=obj('on',[(X1,0,Z1),(X0,0,Z1),(X0,H,Z1),(X1,H,Z1)],[[0,1,2,3]],'on')
# --- çelik ve boyalı parçalar: köşe rengi = kendi rengi x ışık
CV=[];CF=[];CC=[]
def kutu(c,d,renk,F=None,parca=.85):
    n=[max(1,min(26,int(math.ceil(q/parca)))) for q in d]; c=np.array(c,float); d=np.array(d,float); F=F or Matrix.Identity(4); C=lin(renk)
    for ax in range(3):
        a,b=[(1,2),(2,0),(0,1)][ax]
        for s in(-1,1):
            o=len(CV)
            for i in range(n[a]+1):
                for j in range(n[b]+1): v=np.zeros(3); v[ax]=s*d[ax]/2; v[a]=(i/n[a]-.5)*d[a]; v[b]=(j/n[b]-.5)*d[b]; CV.append(tuple(F@Vector(c+v))); CC.append(C)
            for i in range(n[a]):
                for j in range(n[b]): q=[o+i*(n[b]+1)+j,o+(i+1)*(n[b]+1)+j,o+(i+1)*(n[b]+1)+j+1,o+i*(n[b]+1)+j+1]; CF.append(q if s>0 else q[::-1])
def cubuk(a,b,w,h,renk):      # a'dan b'ye kutu kiriş
    a,b=Vector(a),Vector(b); d=b-a; z=d.normalized(); x=(Vector((0,1,0)) if abs(z.y)<.95 else Vector((1,0,0))).cross(z).normalized(); y=z.cross(x); F=Matrix((x,y,z)).transposed().to_4x4(); F.translation=(a+b)/2; kutu((0,0,0),(w,h,d.length),renk,F)
def boru(P,r,renk,n=8):
    P=[Vector(p) for p in P]; Q=[P[0]]
    for a,b in zip(P,P[1:]): k=max(1,int((b-a).length/.6)); Q+=[a.lerp(b,(i+1)/k) for i in range(k)]
    o=len(CV); C=lin(renk); up=None
    for i,p in enumerate(Q):
        t=(Q[min(i+1,len(Q)-1)]-Q[max(0,i-1)]).normalized(); s=t.cross(Vector((0,1,0)) if abs(t.y)<.9 else Vector((1,0,0))).normalized(); u=s.cross(t)
        for j in range(n): q=j/n*math.tau; CV.append(tuple(p+s*math.cos(q)*r+u*math.sin(q)*r)); CC.append(C)
    for i in range(len(Q)-1):
        for j in range(n): CF.append([o+i*n+j,o+i*n+(j+1)%n,o+(i+1)*n+(j+1)%n,o+(i+1)*n+j][::-1])
KR,GR,SA,KO='8e2417','6d7173','d29a12','24272a'
def Ikiris(a,b,h,w,renk,yan=(1,0,0)):  # I kesit: iki başlık + gövde
    a,b=Vector(a),Vector(b); z=(b-a).normalized(); x=Vector(yan); y=z.cross(x)
    F=Matrix((x,y,z)).transposed().to_4x4(); F.translation=(a+b)/2; L=(b-a).length
    kutu((0,h/2,0),(w,.022,L),renk,F); kutu((0,-h/2,0),(w,.022,L),renk,F); kutu((0,0,0),(.016,h-.022,L),renk,F)
KX=[-12.7,-7.6,-2.5,2.4,7.4,12.7]
for x in KX:
    Ikiris((x,0,Z0+.2),(x,H,Z0+.2),.3,.3,KR); kutu((x,.012,Z0+.2),(.5,.024,.5),KR); kutu((x,.55,Z0+.2),(.33,.05,.34),SA)
    for z in range(-7,13,1): pass
    Ikiris((x,H-.35,Z0),(x,H-.35,Z1),.5,.22,KR)
for a,b in((0,1),(1,2),(4,5)):
    for s in(0,1): cubuk((KX[a]+.15,.35 if s else 5.0,Z0+.2),(KX[b]-.15,5.0 if s else .35,Z0+.2),.09,.09,KR)
    kutu(((KX[a]+KX[b])/2,2.68,Z0+.27),(.34,.34,.03),KR)
for z in(-2,3,8):
    for x in(X0+.2,X1-.2): Ikiris((x,0,z),(x,H,z),.3,.3,KR,(0,0,1))
Ikiris((X0,5.05,Z0+.2),(X1,5.05,Z0+.2),.26,.2,KR,(0,0,1)); Ikiris((X0,H-1.5,Z0+.55),(X1,H-1.5,Z0+.55),.3,.24,SA,(0,0,1))
kutu((0,BR+.03,Z0+.07),(W,.09,.16),'8a8a86'); kutu((X0+.07,BR+.03,3),(.16,.09,D),'8a8a86'); kutu((X1-.07,BR+.03,3),(.16,.09,D),'8a8a86'); kutu((0,.09,Z0+.04),(W,.18,.06),KO)
for x,w,h in KP:   # kepenk çerçevesi, kutusu, sarı-siyah kenar
    for s in(-1,1):
        kutu((x+s*(w/2+.09),h/2,Z0+.1),(.18,h,.2),GR)
        for i in range(8): kutu((x+s*(w/2+.09),.13+i*.26,Z0+.215),(.18,.26,.03),SA if i%2 else KO)
    kutu((x,h+.28,Z0+.28),(w+.5,.56,.5),GR); kutu((x,.09,Z0+.1),(w,.18,.06),KO)
# pencere kuşağı çerçeveleri
PN=[]
for a,b in zip(KX,KX[1:]):
    if a<2.4<b or a==2.4: pass
    x0,x1=a+.35,b-.35; y0,y1=5.35,6.6; PN.append((x0,x1,y0,y1)); n=4
    for i in range(n+1): kutu((x0+(x1-x0)*i/n,(y0+y1)/2,Z0+.07),(.06,y1-y0,.1),KO)
    for y in(y0,(y0+y1)/2,y1): kutu(((x0+x1)/2,y,Z0+.07),(x1-x0,.06,.1),KO)
# borular, elektrik panosu, kablo kanalı, havalandırma
for i,c in enumerate(('b8bcbe','b8bcbe','b5301d')): boru([(X0+.3,3.05+i*.17,Z0+.34),(2.2,3.05+i*.17,Z0+.34),(2.2,3.05+i*.17+1.2,Z0+.34)],.05+.012*(i<1),c)
boru([(-9.6,0,Z0+.33),(-9.6,3.05,Z0+.33)],.045,'b8bcbe'); boru([(-9.2,.0,Z0+.33),(-9.2,3.39,Z0+.33)],.05,'b5301d')
kutu((-1.45,1.62,Z0+.16),(.72,1.02,.24),'8f9698'); kutu((-1.45,1.62,Z0+.285),(.66,.96,.012),'a3aaac'); kutu((-1.2,1.62,Z0+.3),(.03,.14,.03),KO); kutu((-1.45,1.92,Z0+.295),(.16,.14,.01),SA); boru([(-1.45,2.12,Z0+.16),(-1.45,5.0,Z0+.16)],.03,'6d7173')
kutu((-.72,1.5,Z0+.13),(.36,.5,.2),'a3aaac')
boru([(X0,6.0,1.2),(X0+4,6.0,1.2)],.01,GR)
for x in(-6.4,6.4): boru([(x,H-.85,Z0),(x,H-.85,Z1)],.24,'9aa0a2',14)
# çalışma tezgâhı (sağ arka)
kutu((10.6,.93,Z0+.62),(3.4,.07,.85),'6b4a2c'); kutu((10.6,.2,Z0+.62),(3.2,.03,.75),'3b5a72')
for x in(9.05,12.15):
    for z in(Z0+.28,Z0+.98): kutu((x,.45,z),(.07,.9,.07),'3b5a72')
kutu((10.6,.68,Z0+1.0),(3.1,.22,.03),'3b5a72')
kutu((10.6,1.75,Z0+.1),(3.0,1.0,.03),'4a4f53')
for i in range(13): x=9.3+i*.21; h=.16+.03*((i*5)%7); kutu((x,1.95-h/2,Z0+.13),(.035,h,.02),['c0c4c6','8d9295','b5301d','2b4d8c'][i%4]); kutu((x,1.95-h,Z0+.13),(.06,.05,.022),'9da2a5')
for i in range(9): h=.12+.02*((i*3)%5); kutu((9.4+i*.29,1.55-h/2,Z0+.13),(.03,h,.02),['c0c4c6','d29a12','8d9295'][i%3])
# lambalar (gövde) + lastik takozları
LZ=[(x,z) for z in(-3.6,1.2,6.2) for x in(-8.6,-2.9,2.9,8.6)]
for x,z in LZ:
    kutu((x,H-1.12,z),(1.72,.09,.42),'d5d8d9')
    for s in(-1,1): boru([(x+s*.6,H-1.08,z),(x+s*.6,H-.1,z)],.012,KO,5)
def dort(L,p,u,v): o=len(L[0]); p,u,v=map(np.array,(p,u,v)); L[0].extend([tuple(map(float,q)) for q in(p,p+u,p+u+v,p+v)]); L[1].append([o,o+1,o+2,o+3])
lam=([],[]); 
for x,z in LZ: dort(lam,(x-.8,H-1.17,z+.17),(0,0,-.34),(1.6,0,0))
lamba=obj('lamba',*lam,'lamba'); cm=([],[])
for x0,x1,y0,y1 in PN: dort(cm,(x0,y0,Z0+.05),(x1-x0,0,0),(0,y1-y0,0))
cam=obj('cam',*cm,'cam')
# --- taranmış eşyalar (Poly Haven, CC0): ortak doku yaprağına yerleşir
ES=[('metal_tool_chest',1352),('old_military_compressor',1768),('portable_welding_cart',1768),('worn_metal_rack',468),('metal_toolbox',728),('bench_vice_01',832),('ladder_sectioned_01',936),('metal_jerrycan',468),('plastic_crate_02',832),('Barrel_02',420),('old_tyre',572),('portable_generator',1768),('drill_press_01',1352),('korean_fire_extinguisher_01',676),('overhead_crane',2184),('barrel_03',420)]
at=Image.new('RGB',(2048,2048)); ar=Image.new('RGB',(1024,1024)); SR={}
for i,(n,hedef) in enumerate(ES):
    b4=set(sc.objects); bpy.ops.import_scene.gltf(filepath=glob.glob(f'{A}/{n}/1k/*.gltf')[0]); y=[o for o in sc.objects if o not in b4 and o.type=='MESH' and 'lod' not in o.name.lower()]
    for o in[o for o in sc.objects if o not in b4 and o not in y]: 
        if o.type=='MESH': bpy.data.objects.remove(o)
    for o in y: mw=o.matrix_world.copy(); o.parent=None; o.data=o.data.copy(); o.data.transform(mw); o.matrix_world=Matrix.Identity(4)
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in y]; bpy.context.view_layer.objects.active=y[0]
    if len(y)>1: bpy.ops.object.join()
    o=bpy.context.view_layer.objects.active; t=sum(len(p.vertices)-2 for p in o.data.polygons)
    if t>hedef: q=o.modifiers.new('d','DECIMATE'); q.ratio=hedef/t; bpy.ops.object.modifier_apply(modifier='d')
    P=np.array([v.co for v in o.data.vertices]); a,b=P.min(0),P.max(0); c=Vector(((a[0]+b[0])/2,(a[1]+b[1])/2,a[2])); o.data.transform(Matrix.Translation(-c)); cx,cy=i%4,i//4
    U=o.data.uv_layers.active; U.name='UVMap'
    for d in U.data: u,v=d.uv; u=u-math.floor(u) if u<0 or u>1 else u; v=v-math.floor(v) if v<0 or v>1 else v; d.uv=((cx+.004+u*.992)/4,1-(cy+.004+(1-v)*.992)/4)
    for l in list(o.data.uv_layers)[1:]: o.data.uv_layers.remove(l)
    o.data.materials.clear(); o.data.materials.append(M['esya'])
    for p in o.data.polygons: p.material_index=0
    f=lambda k,s:Image.open([x for x in glob.glob(f'{A}/{n}/1k/textures/*{k}*') if 'graffiti' not in x][0]).convert('RGB').resize((s,s),Image.LANCZOS)
    at.paste(f('diff',512),(cx*512,cy*512)); ar.paste(f('arm',256) if glob.glob(f'{A}/{n}/1k/textures/*arm*') else Image.new('RGB',(256,256),(255,170,0)),(cx*256,cy*256)); SR[n]=(o,b-a,t); print(n,np.round(b-a,2),t); o.hide_render=True
K=[]
def koy(n,x,y,z,a=0,s=1,yat=None):
    o=SR[n][0]; q=bpy.data.objects.new(n,o.data.copy()); sc.collection.objects.link(q); F=Matrix.Translation(G((x,y,z)))@Matrix.Rotation(a,4,'Z')@(yat or Matrix.Identity(4))@Matrix.Scale(s,4); q.data.transform(F); K.append(q)
T9=math.pi/2
kutu((8.0,.42,Z0+.65),(.72,.72,.5),'8e2417')
for i in range(4): kutu((8.0,.17+i*.17,Z0+.905),(.64,.012,.012),'c0c4c6')
koy('metal_tool_chest',8.0,.78,Z0+.65,0,1); koy('old_military_compressor',-10.9,0,Z0+1.0,.5,1); koy('portable_welding_cart',-8.5,0,Z0+.85,.25,1)
koy('worn_metal_rack',X0+.55,0,-3.9,T9,1); koy('worn_metal_rack',X0+.55,0,-5.1,T9,1)
h=SR['worn_metal_rack'][1][2]; print('raf',h)
me=SR['worn_metal_rack'][0].data; q={}
for p in me.polygons:
    if p.normal.z>.9: k=round(p.center.z*20)/20; q[k]=q.get(k,0)+p.area
RY=sorted(k for k in q if q[k]>.2); print('raf katları',RY)
for n,k,z,a in(('metal_toolbox',0,-3.75,.1),('metal_jerrycan',0,-4.15,T9),('plastic_crate_02',1,-3.72,T9),('metal_jerrycan',1,-4.15,T9+.2),('plastic_crate_02',2,-4.0,T9),('Barrel_02',0,-5.3,0),('metal_toolbox',1,-5.1,0),('plastic_crate_02',0,-4.85,T9),('plastic_crate_02',2,-5.3,T9),('metal_jerrycan',2,-4.85,T9+.1)): 
    if k<len(RY): koy(n,X0+.55,RY[k]+.01,z,a,.62 if n=='Barrel_02' else 1)
koy('bench_vice_01',9.5,.965,Z0+.8,.4,1.25); koy('metal_toolbox',11.7,.965,Z0+.6,-.15,1); koy('drill_press_01',10.65,.965,Z0+.5,0,1); koy('metal_jerrycan',11.0,.215,Z0+.65,.2,1); koy('metal_jerrycan',11.45,.215,Z0+.62,-.1,1); koy('plastic_crate_02',9.9,.215,Z0+.65,.05,1)
koy('ladder_sectioned_01',-5.4,0,Z0+.75,0,1,Matrix.Rotation(-.1,4,'X')); koy('portable_generator',11.6,0,-2.6,-1.0,1)
tw=SR['old_tyre'][1]; kal=min(tw); yat=Matrix.Translation((0,0,kal/2))@Matrix.Rotation(0 if tw[2]==kal else T9,4,'X' if tw[1]==kal else 'Y')@Matrix.Translation((0,0,-tw[2]/2)); ts=1.02/max(tw)
for i in range(5): koy('old_tyre',-6.2+.03*math.sin(i*4),i*kal*ts*.96,Z0+1.15+.03*math.cos(i*3),i*1.3,ts,yat)
for i in range(3): koy('old_tyre',12.0+.02*math.sin(i*4),i*kal*ts*.96,.4+.03*math.cos(i*3),i*1.7,ts,yat)
for i,(x,z,n) in enumerate(((-11.9,-1.0,'Barrel_02'),(-11.95,-.25,'barrel_03'),(-11.3,-.55,'barrel_03'),(12.1,-4.6,'Barrel_02'))): koy(n,x,0,z,i*1.9,1)
koy('korean_fire_extinguisher_01',2.05,0,Z0+.75,0,1.0); cr=SR['overhead_crane'][1]; koy('overhead_crane',9.2,H-1.5-cr[2]*.46,-3.4,0,.46)
celik=obj('celik',CV,CF,'celik'); CCS=np.array(CC)
for o,_,_ in SR.values(): bpy.data.objects.remove(o)
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in K]; bpy.context.view_layer.objects.active=K[0]; bpy.ops.object.join(); esya=bpy.context.view_layer.objects.active; esya.name='esya'; print('esya üçgen',sum(len(p.vertices)-2 for p in esya.data.polygons),'çelik',len(CF)*2)
# --- ışık ve tırın gölgesi için yaklaşık gövde (dışa aktarılmaz)
TA=-1.17   # tırın duruş açısı (oyunla aynı)
F=Matrix.Rotation(TA,4,'Y'); c0,CV,CF,CC=(CV,CF,CC),[],[],[]
def vk(c,d): kutu(c,d,'808080',F,9)
vk((0,2.0,1.95),(2.4,2.5,2.1)); vk((0,.85,1.95),(2.3,.6,2.2)); vk((0,.95,-1.2),(1.1,.35,4.6))
for s in(-1,1):
    for z in(1.9,-1.5,-2.8): vk((s*1.02,.5,z),(.4,.98,.98))
    vk((s*.95,.8,.2),(.5,.6,1.4))
vekil=obj('vekil',CV,CF,'on'); CV,CF,CC=c0
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.6,.7,1); w.node_tree.nodes['Background'].inputs[1].default_value=.15
def alan(p,hd,sx,sy,g,c):
    L=bpy.data.lights.new('a','AREA'); L.shape='RECTANGLE'; L.size=sx; L.size_y=sy; L.energy=g; L.color=c; o=bpy.data.objects.new('a',L); sc.collection.objects.link(o); o.location=G(p); o.rotation_euler=(G(hd)-G(p)).to_track_quat('-Z','Y').to_euler()
for x,z in LZ: alan((x,H-1.2,z),(x,0,z),1.6,.34,150,(1,.92,.8))
alan((-4,6.8,9),(0,1,0),5,3,420,(1,.95,.88)); alan((3,6.2,3.5),(4,1.2,Z0),9,1.2,380,(1,.95,.88)); alan((-7,6.2,3.5),(-8,1.2,Z0),6,1.2,260,(1,.95,.88)); alan((X0+.4,4.5,6),(0,1,0),4,4,260,(.75,.87,1))
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.max_bounces=5; sc.cycles.diffuse_bounces=4; sc.cycles.samples=int(os.environ.get('SPP','160')); b=sc.render.bake; b.use_pass_direct=b.use_pass_indirect=True; b.use_pass_color=False; b.margin=4
# köşe ışığı
for o in(celik,esya):
    me=o.data; at_=me.color_attributes.new('isik_k','FLOAT_COLOR','POINT'); me.color_attributes.active_color=at_
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
    if o is esya:
        for p in me.polygons: p.use_smooth=True
        me.set_sharp_from_angle(angle=math.radians(60))
    sc.render.bake.target='VERTEX_COLORS'; bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},target='VERTEX_COLORS')
KM=2.6   # kodlama tavanı (parlaklık)
def kod(o,alb=None):
    me=o.data; n=len(me.vertices); a=np.empty(n*4,'f4'); me.color_attributes['isik_k'].data.foreach_get('color',a); a=a.reshape(-1,4)[:,:3]
    if o is esya:  # komşularla hafif yumuşat (gürültü)
        E=np.empty(len(me.edges)*2,'i4'); me.edges.foreach_get('vertices',E); E=E.reshape(-1,2)
        for _ in range(2): s=a.copy(); c=np.ones((n,1)); np.add.at(s,E[:,0],a[E[:,1]]); np.add.at(s,E[:,1],a[E[:,0]]); np.add.at(c,E[:,0],1); np.add.at(c,E[:,1],1); a=s/c
    print(o.name,'ışık ort %.3f max %.2f'%(a.mean(),a.max())); a=a*alb*2.2 if alb is not None else a; a=np.sqrt(np.clip(a/KM,0,1)); L=me.color_attributes.new('Color','FLOAT_COLOR','POINT'); q=np.ones((n,4),'f4'); q[:,:3]=a; L.data.foreach_set('color',q.ravel()); me.color_attributes.remove(me.color_attributes['isik_k']); me.color_attributes.active_color=me.color_attributes['Color']; me.color_attributes.render_color_index=0
kod(celik,CCS); kod(esya)
# ışık haritası
im=bpy.data.images.new('isik',LW//2,LH//2,float_buffer=True,alpha=False); im.colorspace_settings.name='Non-Color'
for m in{o.data.materials[0].name for o,*_ in DZ}: nt=M[m].node_tree; t=nt.nodes.new('ShaderNodeTexImage'); t.image=im; nt.nodes.active=t
bpy.ops.object.select_all(action='DESELECT')
for o,*_ in DZ: o.data.uv_layers['isik'].active=True; o.data.uv_layers.active=o.data.uv_layers['isik']; o.select_set(True)
bpy.context.view_layer.objects.active=DZ[0][0]; bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},target='IMAGE_TEXTURES')
L=np.empty(LW*LH//4*4,'f4'); im.pixels.foreach_get(L); L=L.reshape(LH//2,LW//2,4)[::-1,:,:3]; Q=np.zeros((LH,LW,3))
for o,r,*_ in DZ: x,y,w_,h_=[int(v) for v in r]; p=L[y//2:(y+h_)//2,x//2:(x+w_)//2]; p=np.stack([gaussian_filter(p[...,c],1.1,mode='nearest') for c in range(3)],-1); q=np.stack([zoom(p[...,c],(h_/p.shape[0],w_/p.shape[1]),order=1,mode='nearest') for c in range(3)],-1); Q[y:y+h_,x:x+w_]=q
print('harita ort',L.mean(),'zemin',Q[:1280,:1664].mean(),Q.max()); np.save(O+'/isik.npy',Q.astype('f4'))
json.dump({'KM':KM,'LW':LW,'LH':LH},open(O+'/garaj.json','w')); at.save(O+'/esya_c.png'); ar.save(O+'/esya_a.png')
for o in(on,vekil): bpy.data.objects.remove(o)
for o in list(sc.objects):
    if o.type!='MESH': bpy.data.objects.remove(o)
for o,*_ in DZ: o.data.uv_layers.active=o.data.uv_layers['UVMap']; o.data.uv_layers['UVMap'].active_render=True
GRP={}
for o,*_ in DZ: GRP.setdefault(o.data.materials[0].name,[]).append(o)
def bir(n,m):
    L=GRP[m]; bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active=L[0]
    if len(L)>1: bpy.ops.object.join()
    bpy.context.view_layer.objects.active.name=n
for m in('zemin','sac','tugla','kepenk','tavan'): bir(m,m)
bpy.ops.wm.save_as_mainfile(filepath=O+'/garaj.blend')
bpy.ops.export_scene.gltf(filepath=O+'/garaj.glb',export_format='GLB',export_materials='NONE',export_apply=True,export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_yup=True); print('tamam',os.path.getsize(O+'/garaj.glb')//1024,'KB')
