# Lastikçi dükkânı, lastik sökme makinesi, kompresör ve yol tamir takımı (kriko, bijon anahtarı, takoz, somun, kampana) -> lt.glb, lt_{a,n,r}.png, lt_l.exr
# kullanım: python lastikci.py <doku kökü> <çıktı> <yazı.ttf> [çözünürlük] [örnek]     (<=64: yalnız önizleme)
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pisir import *
import malz; from malz import mat
import random
A,O,FT=sys.argv[1:4]; RES=int(sys.argv[4]) if len(sys.argv)>4 else 2048; SPP=int(sys.argv[5]) if len(sys.argv)>5 else 40; malz.kok(A); PI=math.pi; os.makedirs(O,exist_ok=True); rnd=random.Random(7)
mat('kirmizi','b0241a',.36,0,pas=.35,kir_=.6); mat('celik','868c90',.34,.8,pas=.3,kir_=.5); mat('krom','c9cdd0',.18,.95,pas=.08,kir_=.25); mat('siyah','161719',.55,0,pas=0,kir_=.5); mat('kaucuk','17181a',.86,0,pas=0,kir_=.75); mat('sari','d9a516',.45,0,pas=.35,kir_=.7)
mat('mavi','1f4f7d',.45,0,pas=.45,kir_=.7); mat('beyaz','d9d6cc',.5,0,pas=.15,kir_=.6); mat('oluk','ffffff',.5,.2,'corrugated_iron',2.2,.8,pas=.2,kir_=.6); mat('cati','ffffff',.5,.2,'corrugated_iron',2.2,.8,pas=.5,kir_=.8,ton=.55); mat('beton','ffffff',.9,0,'concrete_floor_worn_001',2.5,.7,pas=0,kir_=.5)
mat('ahsap','ffffff',.7,0,'brown_planks_03',1.2,.8,pas=0,kir_=.4); mat('dokum','3b3f42',.6,.3,pas=.45,kir_=.7); mat('galv','a9afb2',.42,.55,pas=.15,kir_=.6); mat('su','1c2a2c',.12,0,pas=0,kir_=0); mat('turuncu','d5531a',.45,0,pas=.2,kir_=.5)
UST=Matrix.Rotation(-PI/2,4,'X'); YAN=Matrix.Rotation(PI/2,4,'Y'); T=lambda *p:Matrix.Translation(Vector(p))
def yazi(t,F,h,m,g,dr=.004,w=1.3):
    c=bpy.data.curves.new('y','FONT'); c.body=t; c.font=bpy.data.fonts.load(FT,check_existing=True); c.size=h; c.extrude=dr/2; c.align_x='CENTER'; c.align_y='CENTER'; o=bpy.data.objects.new('y',c); sc.collection.objects.link(o); e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me=e.to_mesh()
    vs=[F@Vector(v.co) for v in me.vertices]; fs=[list(p.vertices) for p in me.polygons]; bpy.data.objects.remove(o); return mk(vs,fs,m,smooth=False,g=g,w=w)
def cap6(r,k=6,f=0): return [(math.cos(i/k*math.tau+f)*r,math.sin(i/k*math.tau+f)*r) for i in range(k)]
# ======== KRİKO: gövde kr, piston kp (tepe y=0), kol kk (mafsal 0, kol +z) ========
rbox((0,.012,0),(.20,.024,.17),.006,'kirmizi',g='kr'); rbox((0,.030,0),(.15,.03,.13),.008,'kirmizi',g='kr'); lathe([(.056,.03),(.060,.045),(.060,.052),(.052,.058),(.052,.205),(.058,.212),(.058,.232),(.050,.240),(.034,.242),(.032,.236),(.0,.236)],'kirmizi',UST,28,g='kr')
rbox((0,.055,.075),(.055,.085,.055),.010,'kirmizi',g='kr'); lathe([(.016,0),(.016,.055),(.011,.058),(.011,.085),(0,.085)],'celik',T(0,.095,.082)@UST,14,g='kr'); lathe([(.0,.012),(.010,.012),(.012,.0)],'celik',T(.062,.05,.03)@YAN,8,g='kr'); lathe([(.0,.016),(.013,.014),(.013,0)],'siyah',T(-.058,.055,.035)@Matrix.Rotation(-PI/2,4,'Y'),10,g='kr')
yazi('20 TON',T(0,.13,.0535),.034,'beyaz','kr',.002); [rbox((s*.022,.175,.082),(.007,.05,.03),.002,'celik',g='kr') for s in(1,-1)]
lathe([(.0,.0),(.026,.0),(.028,-.004),(.028,-.016),(.021,-.020),(.021,-.24),(.0,-.24)],'krom',UST,22,g='kp'); [lathe([(.029-.004*i,-.0),(.0225-.004*i,.0025),(.0225-.004*i,.0)],'celik',UST,22,g='kp') for i in range(3)]
rbox((0,0,.018),(.026,.03,.07),.004,'celik',g='kk'); lathe([(.0,-.03),(.007,-.03),(.007,.03),(.0,.03)],'celik',YAN,8,g='kk'); tube([(0,0,.03),(0,.004,.30),(0,.012,.66)],.0125,'celik',12,g='kk'); tube([(0,.0095,.52),(0,.0125,.675)],.0165,'siyah',12,g='kk')
# ======== BİJON ANAHTARI: lokma ucu 0'da (somuna -x), kol +y ========
lathe([(.0,.010),(.021,.010),(.021,-.004),(.0315,-.004),(.033,.0),(.033,.045),(.027,.056),(.015,.062)],'krom',YAN,18,g='bj'); tube(cr([(.055,0,0),(.13,0,0),(.205,.004,0),(.232,.03,0),(.235,.09,0),(.235,.25,0)],18),.0135,'celik',12,g='bj'); tube([(.235,.20,0),(.235,.70,0)],.0195,'galv',14,g='bj'); [lathe([(.0195,0),(.0215,.003),(.0215,.012),(.0195,.015)],'galv',T(.235,y,0)@UST,14,g='bj') for y in(.20,.685)]
tube([(.235,.55,0),(.235,.695,0)],.0225,'siyah',14,g='bj')
# ======== TAKOZ ========
ekstru([(-.14,0),(.14,0),(.14,.03),(.10,.13),(.07,.17),(.03,.175),(-.12,.045),(-.14,.02)],-.08,.08,'sari',Matrix.Rotation(PI/2,4,'Y'),g='tz',ang=30); [rbox((s*.081,.055,-.03),(.004,.05,.15),.001,'siyah',rot=(.5,0,0),g='tz',seg=1) for s in(1,-1)]; tube([(-.05,.165,-.055),(-.04,.215,-.06),(.04,.215,-.06),(.05,.165,-.055)],.007,'celik',8,g='tz')
# ======== SOMUN (eksen +x, taban 0) + SÖKÜLÜ SOMUN YIĞINI için aynısı ========
ekstru(cap6(.0175*1.16),0,.024,'krom',YAN,g='so',smooth=False); lathe([(.0235,0),(.0235,.004),(.0185,.006)],'celik',YAN,18,g='so'); lathe([(.0203,.0215),(.0165,.0265),(.0098,.0268),(.0092,.012),(.0,.012)],'krom',YAN,18,g='so')
# ======== KAMPANA + POYRA + 10 SAPLAMA (flanş yüzü x=0) ========
lathe([(.0,-.16),(.215,-.16),(.222,-.150),(.222,-.060),(.216,-.052),(.216,-.030),(.205,-.018),(.195,-.012),(.192,0),(.146,0),(.140,-.004),(.0,-.004)],'dokum',YAN,48,g='gb',ang=30); [lathe([(.0,.046),(.0062,.045),(.0085,.040),(.0085,-.004)],'celik',YAN@T(math.sin((i+.5)/10*math.tau)*-.1675,0,0)@T(0,math.cos((i+.5)/10*math.tau)*.1675,0),10,g='gb') for i in range(10)]
[lathe([(.0,.004),(.010,.003),(.011,0)],'siyah',YAN@T(math.cos(a)*.18,math.sin(a)*.18,0),8,g='gb') for a in(PI/2*0,PI)]
# ======== JANT ARKASI (gevşek teker için iç çember) ========
lathe([(.285,-.150),(.296,-.158),(.310,-.156),(.314,-.148)],'galv',YAN,48,g='ja'); lathe([(.262,.110),(.262,-.02),(.268,-.10),(.278,-.128),(.285,-.150)][::-1],'galv',YAN,48,g='ja'); lathe([(.150,.096),(.20,.094),(.235,.070),(.262,.046)][::-1],'galv',YAN,48,g='ja')
# ======== LASTİK YARDIMCISI ========
def lastik(F,g,w=.5,seg=30,r=1.,dis=True):
    pr=[(.292,-.115),(.32,-.140),(.40,-.152),(.47,-.142),(.505,-.120),(.517,-.05),(.517,.05),(.505,.120),(.47,.142),(.40,.152),(.32,.140),(.292,.115)]; lathe([(a*r,b*r) for a,b in pr],'kaucuk',F,seg,g=g,w=w); lathe([(.292*r,.115*r),(.288*r,0),(.292*r,-.115*r)],'kaucuk',F,seg,g=g,w=w*.5)
    if dis:
        for i in range(24):
            a=i/24*math.tau
            for s in(-1,1): rbox((.519*r,0,s*.065*r),(.014*r,.078*r,.088*r),0,'kaucuk',F=F@Matrix.Rotation(a+s*.06,4,'Z')@Matrix.Rotation(s*.35,4,'X'),seg=1,g=g,w=w*.6)
def jantli(F,g,w=.6): lathe([(.292,.118),(.30,.130),(.306,.124),(.282,.09),(.272,-.01),(.2,-.03),(.17,-.045),(.145,-.04),(.14,.0),(.0,.0)],'galv',F,28,g=g,w=w)
# ======== DÜKKÂN (ön +z): 6.6 x 4.2 sac baraka, önde sundurma ========
g='dk'; W=3.3; D0,D1=-2.5,1.1; H0,H1=2.75,3.25
rbox((0,.04,.15),(7.2,.10,6.1),.02,'beton',g=g,w=.7)
def oluk(x0,x1,z,y0,y1,F,m='oluk',n=None,**k):       # oluklu levha (xy düzlemi)
    L=x1-x0; n=n or int(L/.19); P=[]
    for i in range(n): a=x0+i*L/n; b=L/n; P+=[(a,0),(a+b*.32,0),(a+b*.5,.022),(a+b*.82,.022)]
    P.append((x1,0)); K=[(a,z+d) for a,d in P]+[(a,z+d-.006) for a,d in P[::-1]]
    return ekstru([(a,-zz) for a,zz in K],y0,y1,m,F=F@Matrix(((1,0,0,0),(0,0,1,0),(0,-1,0,0),(0,0,0,1))),ang=20,g=g,**k)
oluk(-W,W,D0,.09,H0+.02,I4); 
for s in(1,-1): oluk(-D1,-D0,-W if s<0 else W,.09,H0+.25,Matrix.Rotation(PI/2,4,'Y') if 0 else Matrix(((0,0,1,0),(0,1,0,0),(-1,0,0,0),(0,0,0,1))),m='oluk') 
for x in(-W+.04,-1.15,W-.04):
    rbox((x,1.5,D1),(.10,2.9,.10),.008,'mavi',g=g); rbox((x,.11,D1),(.2,.02,.2),.003,'mavi',g=g)
for x in(-W+.04,W-.04):
    rbox((x,1.32,3.0),(.08,2.6,.08),.006,'mavi',g=g); rbox((x,2.62,2.05),(.06,.09,2.0),.006,'mavi',g=g); rbox((x,1.45,D0+.06),(.08,2.7,.08),.006,'galv',g=g); tube([(x,2.05,3.0),(x,2.58,2.5)],.022,'mavi',8,g=g)
rbox((0,2.62,3.0),(6.6,.10,.07),.008,'mavi',g=g); rbox((0,2.98,D1),(6.6,.14,.08),.008,'mavi',g=g)
# çatı: öne eğik iki parça
def cati(z0,y0,z1,y1):
    n=34; L=7.1; P=[]; b=L/n
    for i in range(n): a=-L/2+i*b; P+=[(a,0),(a+b*.3,0),(a+b*.5,.028),(a+b*.8,.028)]
    P.append((L/2,0)); vs=[]; [vs.append((a,y+d+e,z)) for z,y in((z0,y0),(z1,y1)) for e in(0,-.008) for a,d in P]; m=len(P); fs=[]
    for k,f in((0,0),(1,1)):
        for i in range(m-1): q=[k*m+i,k*m+i+1,(k+2)*m+i+1,(k+2)*m+i]; fs.append(q if f else q[::-1])
    fs+= [[2*m+i+1,2*m+i,3*m+i,3*m+i+1] for i in range(m-1)]+[[i,i+1,m+i+1,m+i] for i in range(m-1)]; mk(vs,fs,'cati',g=g,ang=20)
cati(D0-.25,2.92,D1+.12,3.16); cati(D1+.06,2.98,3.35,2.64)
[rbox((0,2.86+.0667*(z-D0),z),(6.5,.07,.05),.004,'galv',g=g) for z in(-1.9,-.6,.6)]
# tabela
rbox((0,3.50,D1+.12),(5.4,.86,.09),.02,'sari',g=g,w=1.3); rbox((0,3.50,D1+.17),(5.24,.72,.02),.006,'siyah',g=g,w=1.3); yazi('LASTİKÇİ',T(0,3.58,D1+.186),.46,'sari','ly',.014); yazi('TAMİR  •  YENİ LASTİK  •  7 / 24',T(0,3.245,D1+.186),.135,'beyaz','ly',.010); [tube([(s*2.2,3.0,D1),(s*2.2,3.9,D1+.02)],.03,'mavi',8,g=g) for s in(1,-1)]
for s in(1,-1): lastik(T(s*2.28,3.52,D1+.2)@Matrix.Rotation(0,4,'Y'),g,.35,24,.55,False)
# sol: kepenk + fiyat levhası; sağ açık çalışma yeri
rbox((-2.22,1.5,D1-.02),(2.06,2.8,.05),.004,'galv',g=g,w=.8); [rbox((-2.22,.22+i*.145,D1+.012),(2.02,.125,.022),.008,'galv',g=g,w=.8,seg=1) for i in range(19)]; rbox((-2.22,.13,D1+.03),(2.06,.09,.05),.006,'siyah',g=g)
rbox((-2.22,1.78,D1+.05),(1.0,.72,.03),.006,'beyaz',g=g,w=1.6); [yazi(t,T(-2.22,y,D1+.068),h,m,g,.003,1.6) for t,y,h,m in(('YAMA  350 TL',2.0,.125,'siyah'),('YENİ LASTİK  1.500 TL',1.80,.082,'kirmizi'),('HAVA BEDAVA',1.60,.105,'mavi'))]
# içerisi: lastik rafı, tezgâh, hortum makarası
for y in(.45,1.45):
    for z in(-2.32,-1.72): tube([(-.75,y,z),(1.95,y,z)],.022,'mavi',8,g=g)
    for i in range(6): lastik(T(-.5+i*.44,y+.50,-2.02)@YAN,g,.4,26,.96,i%2==0 or y>1)
for x in(-.75,1.95):
    for z in(-2.32,-1.72): rbox((x,1.2,z),(.05,2.3,.05),.004,'mavi',g=g)
rbox((2.55,.92,-.7),(.95,.06,2.3),.008,'ahsap',g=g,w=1.1); [rbox((2.55+a*.4,.49,-.7+b*1.05),(.07,.82,.07),.004,'galv',g=g) for a in(1,-1) for b in(1,-1)]; rbox((2.55,.35,-.7),(.85,.03,2.1),.004,'galv',g=g); rbox((2.7,1.07,-1.35),(.42,.24,.24),.012,'kirmizi',g=g,w=1.3); rbox((2.7,1.205,-1.35),(.12,.02,.03),.006,'siyah',g=g)
lathe([(.05,0),(.05,.16),(.0,.16)],'celik',T(2.45,.95,-.25)@UST,16,g=g); [tube([(2.35+.0*i,.96,-.5-.07*i),(2.62,.96,-.5-.07*i)],.009,'krom',6,g=g) for i in range(5)]; lathe([(.0,.0),(.085,0),(.085,.22),(.0,.22)],'turuncu',T(2.75,.95,.18)@UST,18,g=g)
R_=T(3.2,1.95,-.2)@Matrix.Rotation(-PI/2,4,'Y'); lathe([(.0,0),(.20,0),(.21,.01),(.21,.02),(.09,.025),(.09,.115),(.21,.12),(.21,.14),(.0,.14)],'kirmizi',R_,26,g=g); [tube([(3.2-.045-.022*k,1.95+math.cos(a/20*math.tau)*(.115+.004*k),-.2+math.sin(a/20*math.tau)*(.115+.004*k)) for a in range(20)],.011,'siyah',6,closed=True,g=g) for k in range(3)]; tube(cr([(3.12,1.83,-.2),(3.10,1.3,-.1),(3.02,.6,.4),(2.8,.12,1.4),(2.2,.11,1.9),(1.7,.11,1.6)],26),.011,'siyah',6,g=g)
# dışarısı: lastik yığınları, su teknesi, dizi lastikler
for x,z,n in((-2.75,1.75,5),(-2.70,2.85,3),(3.0,2.55,2)):
    for i in range(n): lastik(T(x+rnd.uniform(-.04,.04),.09+.155+i*.30,z+rnd.uniform(-.04,.04))@UST@Matrix.Rotation(rnd.uniform(0,6),4,'Z'),g,.5,28,1.0,True)
lastik(T(-1.72,.58,1.45)@Matrix.Rotation(-.22,4,'X')@Matrix.Rotation(0,4,'Y'),g,.6,30); jantli(T(-1.72,.58,1.45)@Matrix.Rotation(-.22,4,'X'),g)
rbox((-1.55,.30,2.55),(.95,.42,.62),.05,'mavi',g=g,seg=3); rbox((-1.55,.505,2.55),(.86,.02,.53),.03,'su',g=g)
# ======== LASTİK SÖKME MAKİNESİ (mk) + DÖNER TABLA (md, eksen y, üst y=0) ========
g='mk'; rbox((0,.40,0),(.62,.66,.86),.05,'kirmizi',g=g,seg=3); rbox((0,.05,.0),(.72,.09,.96),.012,'siyah',g=g); lathe([(.30,.70),(.30,.76),(.27,.785),(.0,.785)],'dokum',UST,32,g=g); rbox((-.02,.25,.44),(.5,.10,.05),.01,'siyah',g=g); [rbox((-.18+i*.18,.13,.52),(.11,.028,.17),.006,'celik',rot=(-.12,0,0),g=g) for i in range(3)]
rbox((0,1.05,-.50),(.16,1.7,.14),.012,'kirmizi',g=g); rbox((0,1.93,-.20),(.13,.13,.78),.012,'kirmizi',g=g); rbox((0,1.80,.10),(.09,.62,.09),.008,'celik',g=g); rbox((0,1.40,.13),(.07,.20,.11),.02,'krom',g=g); rbox((0,1.26,.16),(.05,.10,.17),.02,'krom',rot=(.3,0,0),g=g); lathe([(.0,.03),(.05,.028),(.055,0)],'siyah',T(0,1.99,.18)@UST,14,g=g); rbox((.33,.55,.0),(.05,.26,.5),.02,'siyah',g=g); yazi('SÖKME',T(.312,.30,0)@Matrix.Rotation(PI/2,4,'Y'),.12,'beyaz',g,.003)
lathe([(.0,.075),(.06,.07),(.11,.055),(.11,.02),(.29,.012),(.31,0),(.31,-.03),(.0,-.03)],'celik',UST,36,g='md'); [rbox((.205,.035,0),(.17,.045,.075),.006,'krom',F=Matrix.Rotation(i*PI/2,4,'Y'),g='md') for i in range(4)]
# ======== KOMPRESÖR (kc) ========
g='kc'; lathe([(.0,-.62),(.10,-.615),(.18,-.58),(.21,-.52),(.21,.52),(.18,.58),(.10,.615),(.0,.62)],'mavi',T(0,.42,0)@Matrix.Rotation(0,4,'X'),30,g=g); [rbox((s*.14,.11,z),(.05,.22,.08),.006,'siyah',g=g) for s in(1,-1) for z in(-.4,.4)]; rbox((0,.655,0),(.30,.02,.86),.004,'siyah',g=g)
rbox((0,.80,.22),(.20,.24,.22),.02,'dokum',g=g); [rbox((0,.86+i*.022,.22),(.25,.007,.27),.001,'dokum',g=g,seg=1) for i in range(6)]; lathe([(.0,-.16),(.10,-.155),(.115,-.14),(.115,.14),(.10,.155),(.0,.16)],'mavi',T(0,.79,-.22),24,g=g); lathe([(.0,.0),(.17,.0),(.17,.03),(.0,.03)],'siyah',T(.15,.86,.22)@YAN,26,g=g); lathe([(.0,.0),(.07,.0),(.07,.03),(.0,.03)],'siyah',T(.15,.79,-.22)@YAN,18,g=g); tube([(.165,1.028,.21),(.165,.861,-.23)],.008,'kaucuk',6,g=g); tube([(.165,.695,.20),(.165,.72,-.23)],.008,'kaucuk',6,g=g)
lathe([(.0,.02),(.042,.02),(.045,0)],'beyaz',T(-.12,.70,.45)@Matrix.Rotation(.3,4,'X'),16,g=g); tube(cr([(-.05,.95,.22),(-.16,.9,.1),(-.16,.72,.0),(-.1,.63,.0)],12),.011,'krom',8,g=g)
# ======== birleştir, pişir ========
AD=['dk','ly','mk','md','kc','kr','kp','kk','bj','tz','so','gb','ja']; YER=dict(dk=(0,0,0),ly=(0,0,0),mk=(1.0,.09,1.9),md=(1.0,.09+.80,1.9),kc=(2.9,.09,1.55),kr=(8,0,0),kp=(9,.3,0),kk=(10,.2,0),bj=(11,.1,0),tz=(12,0,0),so=(13,.3,0),gb=(14,.5,0),ja=(16,.5,0)); tri=lambda L:sum(len(p.vertices)-2 for o in L for p in o.data.polygons); print('ucgen',{k:tri([o for o in OB if o['g']==k]) for k in AD},flush=True)
for o in OB:
    if o['g'] in('kr','kp','kk','bj','so','gb','tz'): o['w']*=2.6 if o['g']!='so' else 3.4
    if o['g'] in('mk','kc','md','ja'): o['w']*=1.35
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.use_denoising=False; sc.cycles.diffuse_bounces=3; w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background'].inputs; bg[0].default_value=(1,1,1,1); bg[1].default_value=1
for o in OB: o.matrix_world=Matrix.Translation(G(YER[o['g']]))
bpy.context.view_layer.update(); bpy.ops.mesh.primitive_plane_add(size=80,location=(0,0,0)); zem=bpy.context.object; zm=bpy.data.materials.new('zem'); zm.use_nodes=True; zm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.16,.14,.12,1); zem.data.materials.append(zm)
if RES<=64:
    bg[0].default_value=(.75,.8,.88,1); bg[1].default_value=.9; l=bpy.data.lights.new('s','SUN'); l.energy=3.2; l.angle=.05; lo=bpy.data.objects.new('s',l); lo.rotation_euler=(.8,.25,.7); sc.collection.objects.link(lo); sc.cycles.samples=20; sc.view_settings.view_transform='AgX'; sc.render.resolution_x,sc.render.resolution_y=640,440
    for i,(p,h,L) in enumerate([((4.5,2.4,9.5),(0,1.7,0),32),((1.2,1.7,5.4),(.9,1.1,0),24),((9.2,.8,1.5),(9.2,.2,0),30),((12.6,.8,1.6),(12.3,.25,0),36),((16.5,.9,1.6),(15,.5,0),32)]):
        cc=bpy.data.cameras.new('c'); cc.lens=L; o=bpy.data.objects.new('c',cc); sc.collection.objects.link(o); o.location=G(p); o.rotation_euler=(G(h)-G(p)).to_track_quat('-Z','Y').to_euler(); sc.camera=o; sc.render.filepath=f'{O}/on{i}.png'; bpy.ops.render.render(write_still=True)
    sys.exit()
import pisir_son; pisir_son.pisir(OB,AD,O,'lt',RES,SPP)
