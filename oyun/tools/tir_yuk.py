# Yoldan geçen tırların yükleri (dorse tablası y=0, z -5.35..5.30): tenteli kasa, konteyner, süt tankeri, tomruk, beton boru, sarılı saman balyası -> ty.glb, ty_{a,n,r}.png, ty_l.exr
# kullanım: python tir_yuk.py <doku kökü> <çıktı> <yazı.ttf> [çözünürlük] [örnek]     (<=64: yalnız önizleme)
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pisir import *
import malz; from malz import mat
import random
A,O,FT=sys.argv[1:4]; RES=int(sys.argv[4]) if len(sys.argv)>4 else 2048; SPP=int(sys.argv[5]) if len(sys.argv)>5 else 40; malz.kok(A); PI=math.pi; os.makedirs(O,exist_ok=True); R=random.Random(3)
mat('branda','e6e4dc',.6,0,pas=0,kir_=.75); mat('kont','e2e2de',.5,0,pas=.55,kir_=.8); mat('demir','8d9194',.45,.4,pas=.35,kir_=.7); mat('siyah','17181a',.6,0,pas=0,kir_=.6); mat('beyaz','e8e6df',.5,0,pas=0,kir_=.55); mat('lacivert','1b2f52',.5,0,pas=0,kir_=.5); mat('kirmizi','a8281d',.45,0,pas=0,kir_=.5)
mat('paslanmaz','c7cbcd',.24,.9,pas=.03,kir_=.55); mat('kabuk','ffffff',.9,0,'pine_bark',1.3,1.2,pas=0,kir_=.3); mat('kesit','c79a62',.8,0,pas=0,kir_=.25); mat('halka','8c6236',.85,0,pas=0,kir_=.2); mat('beton','ffffff',.85,0,'concrete_floor_worn_001',2.2,.7,pas=0,kir_=.6); mat('saman','b8985a',.95,0,pas=0,kir_=.15); mat('ip','3a6fae',.6,0,pas=0,kir_=.2); mat('serit','c9281c',.4,0,pas=0,kir_=.5); mat('ahsap','ffffff',.7,0,'brown_planks_03',1.2,.8,pas=0,kir_=.4)
UST=Matrix.Rotation(-PI/2,4,'X'); YAN=Matrix.Rotation(PI/2,4,'Y'); T=lambda *p:Matrix.Translation(Vector(p)); SOL=Matrix.Rotation(PI/2,4,'Y'); SAG=Matrix.Rotation(-PI/2,4,'Y'); ARK=Matrix.Rotation(PI,4,'Y')
def yazi(t,F,h,m,g,dr=.004,w=1.):
    c=bpy.data.curves.new('y','FONT'); c.body=t; c.font=bpy.data.fonts.load(FT,check_existing=True); c.size=h; c.resolution_u=2; c.extrude=dr/2; c.align_x='CENTER'; c.align_y='CENTER'; o=bpy.data.objects.new('y',c); sc.collection.objects.link(o); e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me=e.to_mesh()
    vs=[F@Vector(v.co) for v in me.vertices]; fs=[list(p.vertices) for p in me.polygons]; bpy.data.objects.remove(o); return mk(vs,fs,m,smooth=False,g=g,w=w)
Z0,Z1=-5.36,5.30; X=1.245; L=Z1-Z0; ZM=(Z0+Z1)/2
# ======== TENTE: tb = branda (oyunda boyanır), tn = iskelet, arka kapı, tokalar; yz1..3 = yazılar ========
H=2.62; NX=54; g='tb'
def yan(s):      # hafif dalgalı perde
    vs=[];fs=[]; NY=8
    for j in range(NY+1):
        for i in range(NX+1):
            z=lerp(Z0+.04,Z1-.03,i/NX); y=lerp(.02,H-.05,j/NY); k=math.sin(j/NY*PI)**.7; x=X-.006+(.012*math.sin(z*2.1+j*.3)+.008*math.sin(z*5.7+s+j*.7)-.012*abs(math.sin((z-Z0)/L*9*PI))**.3*0)*k; vs.append((s*x,y,z))
    for j in range(NY):
        for i in range(NX): a=j*(NX+1)+i; fs.append([a,a+1,a+NX+2,a+NX+1])
    o=mk(vs,fs,'branda',g=g,w=.62,ang=60); return o
yan(1); yan(-1)
vs=[];fs=[]; NZ=30
for j in range(NZ+1):
    z=lerp(Z0+.02,Z1,j/NZ); d=.03*abs(math.sin(j/NZ*10*PI))
    for x,y in((-X,H-.07),(-X+.02,H-.005),(-.6,H+.015-d),(0,H+.02-d),(.6,H+.015-d),(X-.02,H-.005),(X,H-.07)): vs.append((x,y,z))
for j in range(NZ):
    for i in range(6): a=j*7+i; fs.append([a,a+1,a+8,a+7])
mk(vs,fs,'branda',g=g,w=.35,ang=50); rbox((0,H/2,Z1-.02),(2*X-.02,H-.05,.05),.015,'branda',g=g,w=.5)
g='tn'
for s in(1,-1):
    rbox((s*(X+.002),H-.045,ZM),(.05,.10,L),.012,'demir',g=g,w=.6); rbox((s*(X-.006),.0,ZM),(.045,.09,L),.01,'demir',g=g,w=.6)
    for i in range(18):
        z=lerp(Z0+.35,Z1-.35,i/17); rbox((s*(X+.016),.33,z),(.007,.62,.045),0,'siyah',g=g,seg=1,w=.8); rbox((s*(X+.022),.16,z),(.018,.085,.06),.004,'demir',g=g,seg=1); rbox((s*(X+.004),.0,z),(.05,.05,.03),.004,'demir',g=g,seg=1)
    for z in(Z0+.03,Z1-.03): rbox((s*(X-.01),H/2,z),(.06,H,.07),.012,'demir',g=g,w=.6)
    for i in range(6): rbox((s*(X+.014),.055,lerp(Z0+.5,Z1-.6,i/5)),(.004,.05,.42),0,'serit' if i%2 else 'beyaz',g=g,seg=1)
rbox((0,H/2,Z0+.03),(2*X-.08,H-.10,.045),.01,'beyaz',g=g,w=.8); rbox((0,H/2,Z0),(.016,H-.12,.012),0,'siyah',g=g,seg=1); rbox((0,H-.06,Z0),(2*X-.02,.12,.09),.012,'demir',g=g); rbox((0,.03,Z0),(2*X-.02,.10,.09),.012,'demir',g=g)
for s in(1,-1):
    for x in(.22,.92): tube([(s*x,.02,Z0-.03),(s*x,H-.04,Z0-.03)],.016,'demir',8,g=g); [rbox((s*x,y,Z0-.02),(.09,.05,.05),.006,'demir',g=g) for y in(.12,.75,1.6,H-.16)]; rbox((s*(x+.09),1.02,Z0-.04),(.26,.035,.018),.005,'demir',g=g)
    for y in(.35,.95,1.6,2.25): rbox((s*(X-.045),y,Z0-.004),(.10,.09,.03),.008,'demir',g=g)
    rbox((s*.62,.34,Z0+.004),(.85,.055,.006),0,'serit',g=g,seg=1)
for q,(t,h,m) in dict(y1=('YAYLA SÜT',.78,'lacivert'),y2=('ÇINARLI NAKLİYAT',.60,'beyaz'),y3=('AKPINAR GIDA',.70,'kirmizi')).items():
    for F in(T(X+.022,1.45,ZM)@SOL,T(-X-.022,1.45,ZM)@SAG): yazi(t,F,h,m,q,.003,.5); yazi({'y1':'Dağdan sofraya taze','y2':'Her yola, her havaya','y3':'Bakliyat  •  un  •  şeker'}[q],F@T(0,-.62,0),.20,m,q,.003,.6)
    yazi(t,T(0,1.95,Z0+.002)@ARK,.20,m if m!='beyaz' else 'lacivert',q,.003,.8)
# ======== KONTEYNER (40'): kx, oyunda boyanır ========
g='kx'; H=2.58; z0,z1=-5.30,5.24; D=z1-z0
def dalga(F,b,h,n,w=.7):
    P=[]
    for i in range(n): a=-b/2+i*b/n; c=b/n; P+=[(a,0),(a+c*.28,0),(a+c*.5,-.036),(a+c*.78,-.036)]
    P.append((b/2,0)); m=len(P); vs=[F@Vector((x,y,z)) for y in(0,h) for x,z in P]; return mk(vs,[[i,i+1,m+i+1,m+i] for i in range(m-1)],'kont',g=g,w=w,ang=25)
for s,F in((1,SOL),(-1,SAG)): dalga(T(s*1.205,.13,(z0+z1)/2)@F,D-.24,H-.24,38,.55)
dalga(T(0,.13,z1-.02),2.2,H-.24,8); rbox((0,H-.03,(z0+z1)/2),(2.36,.03,D-.1),.004,'kont',g=g,w=.35)
for s in(1,-1):
    rbox((s*1.19,.07,(z0+z1)/2),(.06,.14,D-.2),.006,'kont',g=g); rbox((s*1.19,H-.06,(z0+z1)/2),(.07,.10,D-.2),.006,'kont',g=g)
    for z in(z0+.07,z1-.07): rbox((s*1.165,H/2,z),(.13,H-.05,.14),.01,'kont',g=g); [rbox((s*1.155,y,z),(.18,.12,.17),.012,'demir',g=g) for y in(.06,H-.06)]
for y in(.07,H-.06): [rbox((0,y,z),(2.2,.13,.10),.008,'kont',g=g) for z in(z0+.06,z1-.06)]
for s in(1,-1):
    rbox((s*.545,H/2,z0+.03),(1.07,H-.28,.04),.004,'kont',g=g); [rbox((s*.545,y,z0+.004),(.95,.46,.022),.012,'kont',g=g) for y in(.45,1.02,1.59,2.14)]
    for x in(.20,.80): tube([(s*x,.08,z0-.035),(s*x,H-.07,z0-.035)],.017,'demir',8,g=g); rbox((s*(x+.08),1.05,z0-.045),(.26,.035,.016),.005,'demir',g=g); [rbox((s*x,y,z0-.02),(.10,.05,.05),.006,'demir',g=g) for y in(.14,.8,1.7,H-.14)]
yz='kz'
for F in(T(1.212,1.95,2.6)@SOL,T(-1.212,1.95,-2.6)@SAG): yazi('NEHİR LİMANI',F,.42,'beyaz',yz,.003,.6)
for F in(T(1.212,2.2,-4.2)@SOL,T(-1.212,2.2,4.2)@SAG): yazi('NLU 482 615 3',F,.13,'beyaz',yz,.003,.8)
yazi('NLU 482 615 3',T(.5,2.14,z0-.012)@ARK,.10,'beyaz',yz,.003,.9)
# ======== SÜT TANKERİ: tk ========
g='tk'; W2,HH=1.20,.92; CY=1.10; N=40
def oval(k,z,dy=0): return [(math.cos(i/N*math.tau)*W2*k,CY+dy+math.sin(i/N*math.tau)*HH*k,z) for i in range(N)]
PZ=[(.001,-5.30),(.45,-5.27),(.78,-5.19),(.94,-5.08),(1.,-4.95),(1.,-2.2),(1.,.2),(1.,2.6),(1.,4.86),(.94,4.99),(.78,5.10),(.45,5.18),(.001,5.21)]; vs=[p for k,z in PZ for p in oval(k,z)]; mk(vs,[[j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i] for j in range(len(PZ)-1) for i in range(N)],'paslanmaz',g=g,w=.6,ang=40)
for z in(-4.93,-3.3,-1.65,0.,1.65,3.3,4.84):
    vs=[p for k,d in((1.0,-.035),(1.012,-.028),(1.012,.028),(1.0,.035)) for p in oval(k,z+d)]; mk(vs,[[j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i] for j in range(3) for i in range(N)],'paslanmaz',g=g)
for z in(-4.2,-1.6,1.4,4.2): ekstru([(-1.15,0),(1.15,0),(1.05,.62),(.7,.36),(0,.17),(-.7,.36),(-1.05,.62)],z-.05,z+.05,'demir',g=g,ang=20)
rbox((0,2.05,0),(.52,.02,9.4),.004,'demir',g=g); [tube([(s*.29,2.10,-4.7),(s*.29,2.10,4.7)],.014,'demir',6,g=g) for s in(1,-1)]
for z in(-3.2,0.,3.2): lathe([(.0,.15),(.20,.14),(.25,.11),(.25,0)],'paslanmaz',T(0,2.0,z)@UST,22,g=g); lathe([(.0,.19),(.035,.18),(.035,.14)],'siyah',T(0,2.0,z)@UST,10,g=g)
for s in(1,-1): tube([(s*.22,.05,-5.40),(s*.22,1.9,-5.40),(s*.22,2.12,-5.15),(s*.22,2.12,-4.7)],.018,'demir',8,g=g)
[tube([(-.22,.25+i*.27,-5.40),(.22,.25+i*.27,-5.40)],.012,'demir',6,g=g) for i in range(7)]
rbox((.80,.36,-5.12),(.62,.48,.42),.02,'paslanmaz',g=g); rbox((-.80,.36,-5.12),(.62,.48,.42),.02,'paslanmaz',g=g); lathe([(.0,.02),(.06,.02),(.07,0),(.07,-.06)],'siyah',T(.80,.36,-5.33)@ARK,14,g=g)
for F in(T(W2+.006,1.10,0)@SOL,T(-W2-.006,1.10,0)@SAG): yazi('YAYLA SÜT',F,.56,'lacivert','tk',.006,.8)
# ======== TOMRUK: to ========
g='to'; 
def tomruk(x,y,r,z0,z1,q):
    n=16; m=7; vs=[]; E=[R.uniform(-.03,.03) for _ in range(4)]; fz=[R.uniform(-.045,.045) for _ in range(n)]
    for j in range(m+1):
        t=j/m; z=lerp(z0,z1,t); rr=r*(1.03-.10*t if q else .93+.10*t)
        for i in range(n): a=i/n*math.tau; k=rr*(1+fz[i]+R.uniform(-.018,.018)); vs.append((x+E[0]*math.sin(t*PI)+math.cos(a)*k,y+E[1]*math.sin(t*PI)+math.sin(a)*k,z))
    mk(vs,[[j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i] for j in range(m) for i in range(n)],'kabuk',g=g,w=.55,ang=80)
    for j,z,s in((0,z0,-1),(m,z1,1)):
        c=vs[j*n:(j+1)*n]; o=Vector((x,y,z)); P=[o]; F=[]; ks=[.18,.40,.62,.82,.93,1.]
        for k in ks: P+=[o+(Vector(p)-o)*k for p in c]
        mi=[]
        for i in range(n): F.append([0,1+i,1+(i+1)%n]); mi.append(1)
        for u in range(len(ks)-1):
            for i in range(n): F.append([1+u*n+i,1+(u+1)*n+i,1+(u+1)*n+(i+1)%n,1+u*n+(i+1)%n]); mi.append(1 if u%2 else 0)
        mk(P,F,['kesit','halka'],g=g,mi=mi,w=1.1)
r0=.27; rows=[(4,0),(3,1),(4,2),(3,3)]
for (a,b) in((-5.25,-.1),(.1,5.2)):
    y=.03
    for c,k in rows:
        for i in range(c): r=r0*R.uniform(.88,1.06); tomruk((i-(c-1)/2)*.565,y+r0,r,a+R.uniform(-.06,.12),b-R.uniform(-.06,.12),R.random()<.5)
        y+=.478
for z in(-4.6,-2.7,-.8,.8,2.7,4.6):
    for s in(1,-1): rbox((s*1.18,.98,z),(.07,1.98,.09),.008,'demir',g=g)
    rbox((0,.012,z),(2.4,.03,.10),.004,'demir',g=g); tube(cr([(1.16,1.9,z),(.7,2.06,z),(0,2.12,z),(-.7,2.06,z),(-1.16,1.9,z)],14),.012,'serit',6,g=g)
# ======== BETON BORU: bo ========
g='bo'
def boru(x,y,z,r,L_): lathe([(r,-L_/2),(r,L_/2-.16),(r*1.10,L_/2-.13),(r*1.10,L_/2),(r*.90,L_/2),(r*.84,L_/2-.12),(r*.82,-L_/2+.01),(r*.82,-L_/2),(r,-L_/2)],'beton',T(x,y,z),34,g=g,w=.6,ang=30)
for z in(-3.95,-1.3,1.35,4.0):
    for x in(-.60,.60): boru(x,.66,z,.545,2.5)
    if abs(z)<2: boru(0,1.66,z,.545,2.5)
for z in(-4.8,-3.1,-2.1,-.5,.5,2.1,3.1,4.8):
    rbox((0,.045,z),(2.4,.09,.12),.006,'ahsap',g=g); [rbox((s*1.13,.13,z),(.12,.12,.12),.02,'ahsap',rot=(0,0,s*.5),g=g) for s in(1,-1)]
for z in(-4.4,-3.4,3.4,4.4): tube(cr([(1.2,.05,z),(1.16,.75,z),(.75,1.24,z),(0,1.25,z),(-.75,1.24,z),(-1.16,.75,z),(-1.2,.05,z)],22),.012,'serit',6,g=g)
for z in(-1.3,1.35): tube(cr([(1.2,.05,z),(1.17,.8,z),(.62,1.68,z),(.0,2.24,z),(-.62,1.68,z),(-1.17,.8,z),(-1.2,.05,z)],26),.012,'serit',6,g=g)
# ======== SAMAN BALYALARI: sm ========
g='sm'
for z in[-4.55+i*1.52 for i in range(7)]:
    for x,y in((-.61,.62),(.61,.62))+(((0,1.66),) if abs(z)<4 else ()):
        n=22; vs=[]; Pz=[(.05,-.60),(.5,-.61),(.92,-.60),(1.,-.55),(1.,-.2),(1.,.2),(1.,.55),(.92,.60),(.5,.61),(.05,.60)]
        for k,q in Pz:
            for i in range(n): a=i/n*math.tau; k2=k*.6*(1+R.uniform(-.018,.018)); vs.append((x+math.cos(a)*k2,y+math.sin(a)*k2*.99,z+q+R.uniform(-.015,.015)))
        mk(vs,[[j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i] for j in range(len(Pz)-1) for i in range(n)]+[list(range(n))[::-1],list(range(9*n,10*n))],'saman',g=g,w=.6,ang=70)
        for q in(-.32,0,.32): tube([(x+math.cos(a/16*math.tau)*.607,y+math.sin(a/16*math.tau)*.602,z+q) for a in range(16)],.005,'ip',5,closed=True,g=g)
for z in(-3.0,0,3.0): tube(cr([(1.22,.02,z),(1.21,.7,z),(.66,1.70,z),(.0,2.285,z),(-.66,1.70,z),(-1.21,.7,z),(-1.22,.02,z)],26),.013,'serit',6,g=g)
# ======== birleştir, pişir ========
AD=['tb','tn','y1','y2','y3','kx','kz','tk','to','bo','sm']; YR=dict(tb=0,tn=0,y1=0,y2=0,y3=0,kx=6,kz=6,tk=12,to=18,bo=24,sm=30); tri=lambda L:sum(len(p.vertices)-2 for o in L for p in o.data.polygons); print('ucgen',{k:tri([o for o in OB if o['g']==k]) for k in AD},flush=True)
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.use_denoising=False; sc.cycles.diffuse_bounces=2; w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background'].inputs; bg[0].default_value=(1,1,1,1); bg[1].default_value=1
for o in OB: o.matrix_world=Matrix.Translation(G((YR[o['g']],1.375,0)))
bpy.context.view_layer.update(); bpy.ops.mesh.primitive_plane_add(size=120,location=(0,0,0)); zem=bpy.context.object; zm=bpy.data.materials.new('zem'); zm.use_nodes=True; zm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.16,.14,.12,1); zem.data.materials.append(zm)
if RES<=64:
    for o in OB: 
        if o['g'] in('y2','y3'): o.hide_render=True
    bg[0].default_value=(.75,.8,.88,1); bg[1].default_value=.9; l=bpy.data.lights.new('s','SUN'); l.energy=3.2; l.angle=.05; lo=bpy.data.objects.new('s',l); lo.rotation_euler=(.8,.25,.7); sc.collection.objects.link(lo); sc.cycles.samples=16; sc.view_settings.view_transform='AgX'; sc.render.resolution_x,sc.render.resolution_y=640,400
    for i,(p,h,L) in enumerate([((6,3.4,-14),(3,2.4,-2),30),((36,4,-14),(26.5,2.2,-1),30),((22,4.5,-14),(14,2.2,-2),30),((-9,3,-9),(0,2.4,0),30)]):
        cc=bpy.data.cameras.new('c'); cc.lens=L; o=bpy.data.objects.new('c',cc); sc.collection.objects.link(o); o.location=G(p); o.rotation_euler=(G(h)-G(p)).to_track_quat('-Z','Y').to_euler(); sc.camera=o; sc.render.filepath=f'{O}/on{i}.png'; bpy.ops.render.render(write_still=True)
    sys.exit()
import pisir_son
# yazılar aynı yerde üst üste: pişirirken yazı takımlarını ayrı yere taşı, gövdeleri kapatmasınlar
for o in OB:
    if o['g'] in('y1','y2','y3','kz'): o.matrix_world=Matrix.Translation(G((-8-6*('y1','y2','y3','kz').index(o['g']),1.375,0)))
bpy.context.view_layer.update(); pisir_son.pisir(OB,AD,O,'ty',RES,SPP)
