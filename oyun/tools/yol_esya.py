# Yol eşyaları: el arabası, dur/geç levhası, çizgili bariyer, koni, kürek, kazma + Poly Haven örtülü araba (CC0) -> yol.glb, yol_{a,n,r}.png, yol_l.exr
# kullanım: python yol_esya.py <doku kökü> <çıktı> <yazı.ttf> [çözünürlük] [örnek]     (<=64: yalnız önizleme)
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pisir import *
import malz; from malz import mat
A,O,FT=sys.argv[1:4]; RES=int(sys.argv[4]) if len(sys.argv)>4 else 1024; SPP=int(sys.argv[5]) if len(sys.argv)>5 else 48; malz.kok(A); PI=math.pi; os.makedirs(O,exist_ok=True)
mat('sac','2f6b3c',.42,.0,pas=.55,kir_=.8); mat('boru','8f979b',.38,.6,pas=.35,kir_=.6); mat('kaucuk','18191a',.85,0,pas=0,kir_=.9); mat('jant','b8432a',.4,0,pas=.4,kir_=.7); mat('tutac','1c1d1f',.7,0,pas=0,kir_=.3)
mat('kirmizi','b3261b',.4,0,pas=0,kir_=.45); mat('yesil','1f7a3a',.4,0,pas=0,kir_=.4); mat('beyaz','dedcd4',.42,0,pas=0,kir_=.55); mat('turuncu','d5531a',.5,0,pas=0,kir_=.55); mat('ahsap','9a7446',.65,0,pas=0,kir_=.5); mat('celik','7d8387',.35,.8,pas=.3,kir_=.6); mat('siyah','151618',.5,0,pas=0,kir_=.5)
mat('toprak','6a4a30',.95,0,'brown_mud_dry',.7,1.4,pas=0,kir_=.2)
UST=Matrix.Rotation(-PI/2,4,'X')
def kose(P,r,n=6):
    P=[Vector(p) for p in P]; o=[P[0]]
    for a,b,c in zip(P,P[1:],P[2:]):
        q=min(r,(a-b).length*.45,(c-b).length*.45); s=b+(a-b).normalized()*q; e=b+(c-b).normalized()*q
        for i in range(n+1): t=i/n; o.append(s*(1-t)**2+b*2*t*(1-t)+e*t*t)
    return o+[P[-1]]
def yazi(t,F,h,m,g,dr=.0016):
    c=bpy.data.curves.new('y','FONT'); c.body=t; c.font=bpy.data.fonts.load(FT,check_existing=True); c.size=h; c.extrude=dr/2; c.align_x='CENTER'; c.align_y='CENTER'; o=bpy.data.objects.new('y',c); sc.collection.objects.link(o); e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me=e.to_mesh()
    vs=[F@Vector(v.co) for v in me.vertices]; fs=[list(p.vertices) for p in me.polygons]; bpy.data.objects.remove(o); return mk(vs,fs,m,smooth=False,g=g,w=1.4)
# ======== EL ARABASI (itme yönü +z; teker mili z=.52, tutamaklar z=-.98) ========
def halka(hw,z0,z1,y,r,n=5):     # yuvarlatılmış dikdörtgen halka
    o=[]
    for cx,cz,a in((hw-r,z1-r,0),(-hw+r,z1-r,90),(-hw+r,z0+r,180),(hw-r,z0+r,270)):
        for i in range(n+1): t=math.radians(a+90*i/n); o.append((cx+math.cos(t)*r,y,cz+math.sin(t)*r))
    return o
H=[halka(.20,-.22,.20,.355,.07),halka(.215,-.235,.225,.362,.08),halka(.325,-.44,.44,.63,.10),halka(.338,-.452,.455,.637,.105),halka(.336,-.450,.453,.626,.105)]; n=len(H[0]); vs=[p for h in H for p in h]; fs=[[k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i] for k in range(len(H)-1) for i in range(n)]+[list(range(n))]
o=mk(vs,fs,'sac',g='ea',ang=50); 
IC=[halka(.196,-.216,.196,.359,.07),halka(.211,-.231,.221,.367,.08),halka(.321,-.436,.436,.634,.10)]; vs=[p for h in IC for p in h]; mk(vs,[[k*n+(i+1)%n,k*n+i,(k+1)*n+i,(k+1)*n+(i+1)%n] for k in range(2) for i in range(n)]+[list(range(n))[::-1]],'sac',g='ea',ang=50)
tube(halka(.332,-.447,.450,.636,.105),.0085,'sac',8,closed=True,g='ea')
for s in(1,-1):
    P=kose([(s*.055,.20,.60),(s*.075,.255,.44),(s*.19,.335,.16),(s*.235,.345,-.20),(s*.30,.60,-.60),(s*.30,.655,-.98)],.16,7); tube(P,.0165,'boru',10,g='ea'); tube([(s*.30,.639,-.86),(s*.30,.657,-1.00)],.0225,'tutac',12,g='ea'); lathe([(0,.010),(.017,.008),(.0235,0)],'tutac',Matrix.Translation(Vector((s*.30,.657,-1.00)))@Matrix.Rotation(PI,4,'X'),12,g='ea')
    tube(kose([(s*.236,.345,-.10),(s*.225,.02,-.26),(s*.225,.014,-.36),(s*.262,.41,-.36)],.05,6),.0135,'boru',8,g='ea'); rbox((s*.225,.008,-.31),(.045,.014,.13),.004,'boru',g='ea')
    rbox((s*.066,.20,.52),(.010,.055,.07),.003,'boru',g='ea'); lathe([(0,.012),(.013,.011),(.015,0)],'celik',Matrix.Translation(Vector((s*.071,.20,.52)))@Matrix.Rotation(s*PI/2,4,'Y'),6,g='ea',smooth=False)
    tube([(s*.10,.27,.40),(s*.13,.60,.452)],.009,'boru',8,g='ea')
tube([(-.227,.12,-.30),(.227,.12,-.30)],.010,'boru',8,g='ea'); tube([(-.13,.60,.455),(.13,.60,.455)],.009,'boru',8,g='ea')
# teker (yerel merkez 0; eksen x)
F=Matrix.Rotation(PI/2,4,'Y'); lathe([(.108,-.034),(.140,-.046),(.175,-.043),(.195,-.022),(.199,0),(.195,.022),(.175,.043),(.140,.046),(.108,.034)],'kaucuk',F,36,g='et')
for i in range(26):
    t=i/26*math.tau; rbox((0,0,0),(.052,.010,.016),.002,'kaucuk',seg=1,g='et',F=Matrix.Rotation(t,4,'X')@Matrix.Translation(Vector((0,.198,0))))
lathe([(.112,-.038),(.116,-.030),(.104,-.022),(.060,-.010),(.026,-.012),(.026,-.045),(0,-.045)],'jant',F,30,g='et'); lathe([(.112,.038),(.116,.030),(.104,.022),(.060,.010),(.026,.012),(.026,.045),(0,.045)],'jant',F,30,g='et')
# toprak yükü
import random; R=random.Random(4); NX=18; vs=[];fs=[]
for j in range(NX+1):
    for i in range(NX+1):
        u=i/NX*2-1; v=j/NX*2-1; x=u*.305; z=v*.415; e=max(0,1-max(abs(u),abs(v))**3); vs.append((x*(1-.06*v*v),.585+e*(.10+.085*math.exp(-3*(u*u+v*v)))+(R.random()-.5)*.022*e,z))
for j in range(NX):
    for i in range(NX): a=j*(NX+1)+i; fs.append([a,a+1,a+NX+2,a+NX+1])
mk(vs,fs,'toprak',g='yk',ang=80)
# ======== DUR / GEÇ LEVHASI (sap elde: tutuş y=0) ========
tube([(0,-.55,0),(0,.95,0)],.014,'ahsap',10,g='dl'); oc=[(math.cos(math.radians(22.5+45*i))*.255,math.sin(math.radians(22.5+45*i))*.255) for i in range(8)]; oi=[(a*.90,b*.90) for a,b in oc]
Y=Matrix.Translation(Vector((0,1.16,0))); T=Matrix.Rotation(PI,4,'Y')
ekstru(oc,.004,.0075,'beyaz',Y,g='dl',smooth=False); ekstru(oi,.0070,.0095,'kirmizi',Y,g='dl',smooth=False); yazi('DUR',Y@Matrix.Translation(Vector((0,0,.0105))),.185,'beyaz','dl')
ekstru(oc,.004,.0075,'beyaz',Y@T,g='dl',smooth=False); ekstru(oi,.0070,.0095,'yesil',Y@T,g='dl',smooth=False); yazi('GEÇ',Y@T@Matrix.Translation(Vector((0,0,.0105))),.180,'beyaz','dl'); rbox((0,1.0,0),(.03,.24,.012),.002,'celik',g='dl')
# ======== ÇİZGİLİ BARİYER (boy x) ========
for y in(.92,.56):
    N=9; L=2.0; st=.16
    for i in range(N+3):
        a=-L/2+(i-1)*L/(N); b=a+L/N; q=[(a,-.1),(b,-.1),(b+st,.1),(a+st,.1)]; q=[(max(-L/2,min(L/2,u)),v) for u,v in q]
        # kenarda kırp: eğik şeridi dikdörtgene sığdır
        def kirp(P,x,yon):
            o=[]
            for (x0,y0),(x1,y1) in zip(P,P[1:]+P[:1]):
                i0=(x0-x)*yon<=0; i1=(x1-x)*yon<=0
                if i0: o.append((x0,y0))
                if i0!=i1: t=(x-x0)/(x1-x0); o.append((x,y0+(y1-y0)*t))
            return o
        q=kirp(kirp([(a-st,-.1),(b-st,-.1),(b,.1),(a,.1)],L/2,1),-L/2,-1)
        ok=[]; [ok.append(p) for p in q if not ok or math.dist(p,ok[-1])>1e-4]
        if len(ok)>2 and abs(sum(ok[k][0]*ok[(k+1)%len(ok)][1]-ok[(k+1)%len(ok)][0]*ok[k][1] for k in range(len(ok))))>2e-4: ekstru(ok,-.013,.013,'kirmizi' if i%2 else 'beyaz',Matrix.Translation(Vector((0,y,0))),g='br',smooth=False)
for s in(1,-1):
    x=s*.78; tube([(x,1.06,.0),(x,.03,.30)],.019,'boru',8,g='br'); tube([(x,1.06,.0),(x,.03,-.30)],.019,'boru',8,g='br'); rbox((x,.02,0),(.07,.035,.72),.008,'siyah',g='br'); rbox((x,.92,0),(.05,.20,.034),.004,'boru',g='br'); rbox((x,.56,0),(.05,.20,.034),.004,'boru',g='br')
    rbox((x,.075,s*.02),(.30,.09,.26),.035,'toprak',g='br')      # kum torbası ağırlığı
    lathe([(0,.075),(.030,.070),(.046,.05),(.050,.012),(.050,0)],'turuncu',Matrix.Translation(Vector((x,1.075,0)))@UST,16,g='br')
# ======== KONİ ========
def kon(r0,y0,r1,y1,m): lathe([(r0,y0),(r1,y1)],m,UST,24,g='kn')
rbox((0,.018,0),(.40,.036,.40),.012,'siyah',g='kn'); kon(.150,.034,.126,.20,'turuncu'); kon(.1275,.20,.1055,.34,'beyaz'); kon(.104,.34,.0855,.46,'turuncu'); kon(.087,.46,.069,.58,'beyaz'); kon(.0675,.58,.034,.76,'turuncu'); lathe([(.034,.76),(.026,.775),(.018,.76)],'turuncu',UST,24,g='kn')
# ======== KÜREK (tutuş y=0, ağız aşağıda -z'ye) ========
tube(cr([(0,.62,0),(0,.0,0),(0,-.46,.0)],8),.0165,'ahsap',10,g='ku'); tube([(-.055,.66,0),(.055,.66,0)],.014,'tutac',10,g='ku'); tube([(-.05,.66,0),(-.02,.60,0)],.010,'tutac',8,g='ku'); tube([(.05,.66,0),(.02,.60,0)],.010,'tutac',8,g='ku'); lathe([(.021,0),(.024,.17),(.018,.22)],'celik',Matrix.Translation(Vector((0,-.62,0)))@UST,12,g='ku')
vs=[];fs=[]; NU=8;NV=9
for j in range(NV+1):
    v=j/NV
    for i in range(NU+1): u=i/NU*2-1; w=.118*(1-.0*v)*(1 if v<.6 else math.sqrt(max(0,1-((v-.6)/.42)**2))); vs.append((u*w,-.58-v*.31,.030*(1-u*u)*(1-v*.6)-.012+.03*v*v))
for j in range(NV):
    for i in range(NU): a=j*(NU+1)+i; fs.append([a,a+1,a+NU+2,a+NU+1])
o=mk(vs,fs,'celik',g='ku',ang=60); mod=o.modifiers.new('s','SOLIDIFY'); mod.thickness=.004; sel([o]); bpy.ops.object.modifier_apply(modifier='s')
# ======== birleştir, pişir ========
AD=['ea','et','yk','dl','br','kn','ku']; YER=dict(ea=(0,0,0),et=(0,.2,.52),yk=(0,0,0),dl=(2,.6,0),br=(4.2,0,0),kn=(6.2,0,0),ku=(8,1.0,0)); tri=lambda L:sum(len(p.vertices)-2 for o in L for p in o.data.polygons); print('ucgen',{k:tri([o for o in OB if o['g']==k]) for k in AD})
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.use_denoising=False; sc.cycles.diffuse_bounces=3; w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background'].inputs; bg[0].default_value=(1,1,1,1); bg[1].default_value=1
for o in OB: o.matrix_world=Matrix.Translation(G(YER[o['g']]))
bpy.context.view_layer.update(); bpy.ops.mesh.primitive_plane_add(size=60,location=(0,0,0)); zem=bpy.context.object; zm=bpy.data.materials.new('zem'); zm.use_nodes=True; zm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.16,.14,.12,1); zem.data.materials.append(zm)
if RES<=64:
    bg[0].default_value=(.75,.8,.88,1); bg[1].default_value=.8; l=bpy.data.lights.new('s','SUN'); l.energy=3.2; l.angle=.05; lo=bpy.data.objects.new('s',l); lo.rotation_euler=(.8,.25,.7); sc.collection.objects.link(lo); sc.cycles.samples=24; sc.view_settings.view_transform='AgX'; sc.render.resolution_x,sc.render.resolution_y=640,480
    for i,(p,h,L) in enumerate([((1.5,1.5,1.7),(0,.35,-.1),40),((-1.6,1.3,-1.9),(0,.35,-.1),40),((5.6,1.7,4.6),(4.6,.6,0),32),((8.6,1.4,1.7),(8,.9,0),36)]):
        cc=bpy.data.cameras.new('c'); cc.lens=L; o=bpy.data.objects.new('c',cc); sc.collection.objects.link(o); o.location=G(p); o.rotation_euler=(G(h)-G(p)).to_track_quat('-Z','Y').to_euler(); sc.camera=o; sc.render.filepath=f'{O}/on{i}.png'; bpy.ops.render.render(write_still=True)
    sys.exit()
uvle(OB); GR=[[o for o in OB if o['g']==k] for k in AD]; BK=[birles(L,k) for L,k in zip(GR,AD)]; paketle(BK,.002)
def img(n,nc,s=RES,fl=False):
    I=bpy.data.images.new(n,s,s,float_buffer=fl)
    if not fl: I.colorspace_settings.name='Non-Color' if nc else 'sRGB'
    for M in MT.values(): t=M.node_tree.nodes; q=t.get('bk') or t.new('ShaderNodeTexImage'); q.name='bk'; q.image=I; [setattr(x,'select',False) for x in t]; q.select=True; t.active=q
    return I
def kay(I,n,f='PNG'): I.filepath_raw=O+'/'+n; I.file_format=f; I.save()
for M in MT.values(): M.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=0
sc.render.bake.margin=4; sc.render.bake.use_clear=False; sel(BK)
I=img('n',True); sc.cycles.samples=8; bpy.ops.object.bake(type='NORMAL'); kay(I,'yol_n.png')
I=img('a',False); sc.cycles.samples=12; bpy.ops.object.bake(type='DIFFUSE',pass_filter={'COLOR'}); kay(I,'yol_a.png')
I=img('l',True,RES,True); sc.cycles.samples=SPP; bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'}); kay(I,'yol_l.exr','OPEN_EXR')
sv={}
for n,M in MT.items(): t=M.node_tree; ot=t.nodes['Material Output']; t.links.new(t.nodes['rm'].outputs[0],ot.inputs[0])
I=img('r',True); sc.cycles.samples=8; bpy.ops.object.bake(type='EMIT'); kay(I,'yol_r.png')
M=bpy.data.materials.new('ck')
for o in BK: o.matrix_world=I4; o.data.materials.clear(); o.data.materials.append(M); [setattr(p,'material_index',0) for p in o.data.polygons]
sel(BK); bpy.ops.export_scene.gltf(filepath=O+'/yol.glb',export_format='GLB',use_selection=True,export_yup=True,export_animations=False,export_tangents=False); print('BITTI')
