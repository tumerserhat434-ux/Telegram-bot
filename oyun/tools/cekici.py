# Emektar çekici: preslenmiş sac kabin, açılan kapı, saydam camlar, tam şasi -> emektar.glb, emektar_{a,n,r}.png, emektar_l.exr
# kullanım: python cekici.py <doku kökü> <çıktı> <yazı.ttf> [çözünürlük] [örnek]      (çözünürlük <=64: yalnız önizleme görüntüsü)
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pisir import *
import malz; from malz import mat
from mathutils.geometry import delaunay_2d_cdt
from shapely.geometry import Polygon,Point,LineString
from shapely.prepared import prep
A,O,FT=sys.argv[1:4]; RES=int(sys.argv[4]) if len(sys.argv)>4 else 2048; SPP=int(sys.argv[5]) if len(sys.argv)>5 else 64; malz.kok(A); PI=math.pi; os.makedirs(O,exist_ok=True)
mat('boya','a8281f',.27,.0,pas=.16,boya=1,kir_=.35); mat('krem','e4dcc2',.28,0,pas=.12,kir_=.35); mat('krom','c9ced1',.12,1.,pas=.05,kir_=.3); mat('siyah','141517',.5,0,pas=0,kir_=.6); mat('plast','1c1e20',.62,0,pas=0,kir_=.4); mat('lastik','121212',.85,0,pas=0,kir_=.5)
mat('sasi','25282c',.5,.1,pas=.18,kir_=.6); mat('celik','8d9296',.42,.85,pas=.18,kir_=.6); mat('galv','b4b8ba',.4,.5,pas=.12); mat('alu','b9bfc2',.26,.9,pas=0,kir_=.5); mat('baklava','9a9da0',.38,.8,'metal_plate',.9,.8,pas=0,ton=1.8,kir_=.4); mat('lens','c4ced4',.07,.55,pas=0,kir_=.12); mat('ayna','aeb8be',.05,1.,pas=0,kir_=.1)
mat('beyaz','dedcd4',.35,0,pas=0,kir_=.4); mat('kirmizi','a81f18',.35,0,pas=0); mat('kehri','d9780c',.2,0,pas=0,kir_=.2); mat('hort_k','a3241c',.4,0,pas=0); mat('hort_s','cf9a1c',.4,0,pas=0); mat('petek','0b0c0d',.75,0,pas=0,kir_=.4); mat('tava','2e3134',.55,.3,pas=.15,kir_=.6); mat('lam','ffffff',.2)
clamp=lambda x,a=0,b=1:min(b,max(a,x)); ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(clamp((x-a)/(b-a)))
# ---- kabin yüzeyi: u önden ortadan başlar, köşeyi döner, yandan arkaya gider; y yükseklik
F0,W0,R0,ZB=4.02,1.25,.26,1.62; KO=W0-R0; KA=R0*PI/2; ZY=F0-.05-R0
uz=lambda z:KO+KA+ZY-z                                        # yan yüzde z -> u
UM=uz(ZB)
def egim(y): t=y-1.90; return .20*(math.sqrt(t*t+.0016)+t)+.035*max(0,1.7-y)
def gen(y): return W0-.095*max(0,(y-1.90))**1.25-.03*max(0,1.25-y)
def P0(u,y):
    if u<KO: x,z=u,F0-.05*(u/KO)**2
    elif u<KO+KA: a=(u-KO)/R0; x,z=KO+R0*math.sin(a),F0-.05-R0+R0*math.cos(a)
    else: x,z=W0,ZY-(u-KO-KA)
    bel=.007*math.exp(-((y-1.845)/.016)**2)                    # kuşak çizgisi
    return Vector((x*(gen(y)+bel)/W0,y,z-egim(y)*clamp((z-2.95)/(3.9-2.95))+(bel if u<KO+KA else 0)))
def S(u,y,d=0.):
    e=.004; u=max(0,u); a=P0(u+e,y)-P0(max(0,u-e),y); b=P0(u,y+e)-P0(u,y-e); n=b.cross(a); n=(n if n.length>1e-12 else Vector((0,0,1))).normalized()
    if u<1e-6: n.x=0; n.normalize()
    p=P0(u,y); n=-n if n.x*p.x+n.z*(p.z-2.7)<0 else n
    return P0(u,y)-n*d,n
UL=sorted({round(x,4) for x in [i*.11 for i in range(10)]+[KO+KA*i/9 for i in range(10)]+[uz(z) for z in(3.66,3.5,3.35,3.2,3.05,2.9,2.7,2.5,2.3,2.1,1.9,1.7,1.62)]}); YL=[.9+.1*i for i in range(21)]
def yuvar(P,r,n=5):        # köşeleri yuvarla; r: sayı ya da köşe başına liste
    out=[]; N=len(P); r=r if isinstance(r,(list,tuple)) else [r]*N
    for i in range(N):
        a,b,c=[Vector(P[j%N]) for j in(i-1,i,i+1)]; q=r[i]
        if q<=0: out.append(tuple(b)); continue
        u=(a-b).normalized(); v=(c-b).normalized(); an=u.angle(v); k=min(q/math.tan(an/2),(a-b).length*.49,(c-b).length*.49); q=k*math.tan(an/2); m=b+(u+v).normalized()*(q/math.sin(an/2)); s=b+u*k-m; e=b+v*k-m; t=s.angle_signed(e)
        for j in range(n+1): w=-t*j/n; out.append((m.x+s.x*math.cos(w)-s.y*math.sin(w),m.y+s.x*math.sin(w)+s.y*math.cos(w)))
    return out
def sik(P,L=.09):        # uzun kenarları böl
    out=[]
    for a,b in zip(P,P[1:]+P[:1]): n=max(1,math.ceil(math.dist(a,b)/L)); out+=[(lerp(a[0],b[0],i/n),lerp(a[1],b[1],i/n)) for i in range(n)]
    return out
def otele(P,d):        # içeri kaydır (P saat yönü tersine ise içeri)
    n=len(P); out=[]
    for i in range(n):
        a,b,c=[Vector(P[j%n]) for j in(i-1,i,i+1)]; p=(b-a).normalized(); q=(c-b).normalized(); n1=Vector((-p.y,p.x)); n2=Vector((-q.y,q.x)); v=(n1+n2)/max(.35,1+n1.dot(n2))*d; out.append((b.x+v.x if abs(b.x)>1e-6 else 0.,b.y+v.y))
    return out
yonlu=lambda P,ters=False:P if (Polygon(P).exterior.is_ccw!=ters) else P[::-1]
def panel(dis,m,delik=(),yuz=S,kal=.02,rr=.005,ic=0.,cz=(),mi=None,ul=None,yl=None,arka=False,**k):
    R=[sik(yonlu(dis))]+[sik(yonlu(h,True)) for h in delik]; R0_=[otele(r,rr) for r in R]; pol=Polygon(R0_[0],R0_[1:]); pol=pol if pol.is_valid else pol.buffer(0); ig=prep(pol.buffer(-.014)); V=[];E=[]
    for r in R0_: o=len(V); V+=[Vector(p) for p in r]; E+=[(o+i,o+(i+1)%len(r)) for i in range(len(r))]
    for y in cz:
        g=pol.intersection(LineString([(pol.bounds[0]-1,y),(pol.bounds[2]+1,y)]))
        for q in getattr(g,'geoms',[g]):
            if q.length<1e-4: continue
            a,b=q.coords[0][0],q.coords[-1][0]; L=[a]+[u for u in(ul or UL) if a+.02<u<b-.02]+[b]; o=len(V); V+=[Vector((u,y)) for u in L]; E+=[(o+i,o+i+1) for i in range(len(L)-1)]
    for u in(ul or UL):
        for y in(yl or YL):
            if ig.contains(Point(u,y)) and all(abs(y-q)>.015 for q in cz): V.append(Vector((u,y)))
    v,_,f,*_=delaunay_2d_cdt(V,E,[],0,1e-6); pp=prep(pol.buffer(1e-5)); F=[]
    for t in f:
        c=sum((v[i] for i in t),Vector((0,0)))/3
        if pp.contains(Point(c)): F.append(tuple(t))
    vs=[yuz(p.x,p.y,ic)[0] for p in v]; nf=len(F); I=[mi(sum(v[i].y for i in t)/3) if mi else 0 for t in F]
    al2=lambda t:(v[t[1]].x-v[t[0]].x)*(v[t[2]].y-v[t[0]].y)-(v[t[2]].x-v[t[0]].x)*(v[t[1]].y-v[t[0]].y)
    F=[t if al2(t)>0 else t[::-1] for t in F]        # düzlemde hepsi aynı yönde; dışa bakış alan ağırlıklı oylanır
    if sum((vs[t[1]]-vs[t[0]]).cross(vs[t[2]]-vs[t[0]]).dot(yuz(v[t[0]].x,v[t[0]].y)[1]) for t in F)<0: F=[t[::-1] for t in F]
    for r in R:
        n=len(r); o=len(vs)
        for d,h in((rr,ic),(rr*.3,ic+rr*.3),(0,ic+rr),(0,ic+kal)): vs+=[yuz(p[0],p[1],h)[0] for p in otele(r,d)]
        for i in range(n):
            j=(i+1)%n
            if r[i][0]<1e-6 and r[j][0]<1e-6: continue
            for q in range(3): F.append((o+q*n+i,o+(q+1)*n+i,o+(q+1)*n+j,o+q*n+j)); I.append(mi((r[i][1]+r[j][1])/2) if mi else 0)
    me=bpy.data.meshes.new('p'); me.from_pydata([G(q) for q in vs],[],F); o=bpy.data.objects.new('p',me); sc.collection.objects.link(o)
    for q in(m if isinstance(m,(list,tuple)) else [m]): me.materials.append(MT[q])
    me.polygons.foreach_set('material_index',I); bm=bmesh.new(); bm.from_mesh(me); ya=bm.faces.layers.int.new('ana'); bm.faces.ensure_lookup_table()
    for f in bm.faces: f[ya]=int(f.index<nf)
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=2e-5)
    # yön: yüzün üçgenleri yukarıda dışa çevrildi, kıvrımlar onlara uysun
    bm.verts.index_update(); bm.faces.index_update(); bm.faces.ensure_lookup_table(); s={f.index for f in bm.faces if f[ya]}; bm.faces.layers.int.remove(ya); bm.faces.ensure_lookup_table(); L=[bm.faces[i] for i in s]
    while L:
        q=L.pop()
        for lo in q.loops:
            for l2 in list(lo.edge.link_loops):
                if l2.face.index in s: continue
                if l2.vert.index==lo.vert.index: l2.face.normal_flip()
                s.add(l2.face.index); L.append(l2.face)
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth=True
    me.set_sharp_from_angle(angle=math.radians(38)); kk={'w':1,'g':'ana','asim':False,**k}; o['w']=kk['w']; o['g']=kk['g']; o['asim']=int(kk['asim']); OB.append(o); return o
def supur(yol,pr,m,kap=True,ka=False,**k):        # yol: [(P,dışa,yukarı)], pr: [(dışa,yukarı)] kapalı kesit
    n=len(pr); vs=[p+a*x+b*y for p,a,b in yol for x,y in pr]; fs=[[i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j] for i in range(len(yol)-1) for j in range(n)]
    if kap: fs+=[list(range(n))[::-1],[(len(yol)-1)*n+j for j in range(n)]]
    return mk(vs,fs,m,**k)
Y1=Vector((0,1,0))
def cevre(u0,u1,y,off=0.,n=None):        # kabin çevresinde yatay yol
    L=[u0]+[u for u in UL if u0+.01<u<u1-.01]+[u1]; out=[]
    for u in L: p,q=S(u,y,-off); q=Vector((q.x,0,q.z)).normalized(); out.append((p,q,Y1))
    return out
cizgi=lambda P,ic=0.,yuz=S:[yuz(u,y,ic)[0] for u,y in P]
def fitil(P,r=.009,ic=.004,m='lastik',yuz=S,**k):        # cam çevresi lastik fitil; ortada kesik ise açık boru
    P=sik(yonlu(P),.05); acik=[i for i in range(len(P)) if P[i][0]<1e-6]
    if acik:
        n=len(P); i0=next(i for i in range(n) if P[i][0]<1e-6 and P[(i+1)%n][0]>1e-6); L=[P[(i0+j)%n] for j in range(n)]; e=next(i for i in range(1,n) if L[i][0]<1e-6); return tube(cizgi(L[:e+1],ic,yuz),r,m,7,**k)
    return tube(cizgi(P,ic,yuz),r,m,7,True,**k)
def civata(p,n=(1,0,0),m='galv',r=.011,h=.008,**k): z=Vector(n).normalized(); q=z.to_track_quat('Z','Y').to_matrix().to_4x4(); lathe([(0,h),(r*.9,h),(r,0)],m,Matrix.Translation(Vector(p))@q,6,**{'w':.8,**k})
YF=bpy.data.fonts.load(FT)
def yaz(t,boy,m,F,kal=.012,ara=1.,**k):
    c=bpy.data.curves.new('t','FONT'); c.body=t; c.font=YF; c.size=boy; c.extrude=kal/2; c.bevel_depth=.0012; c.resolution_u=3; c.space_character=ara; c.align_x='CENTER'; c.align_y='CENTER'; o=bpy.data.objects.new('t',c); sc.collection.objects.link(o); bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); vs=[F@v.co for v in me.vertices]; fs=[list(p.vertices) for p in me.polygons]; bpy.data.objects.remove(o); return mk(vs,fs,m,smooth=False,**k)
# ======== KABİN ========
KR=(1.60,1.80); bant=lambda y:1 if KR[0]<y<KR[1] else 0; BK_=['boya','krem']
zd0,zd1=3.665,2.235        # kapının ön ve arka kenarı
kapD=yuvar([(uz(zd0),1.205),(uz(zd1),1.205),(uz(zd1),2.865),(uz(zd0),2.865)],[.05,.06,.09,.09]); gap=.0055
kapH=yuvar([(uz(zd0)-gap,1.205-gap),(uz(zd1)+gap,1.205-gap),(uz(zd1)+gap,2.865+gap),(uz(zd0)-gap,2.865+gap)],[.055,.065,.095,.095])
onC=yuvar([(0,1.975),(1.155,1.975),(1.125,2.815),(0,2.815)],[0,.11,.13,0],7)        # ön cam (yarım)
# ana gövde: ön cam üstü, direkler, kapı çevresi, arka yan
on_=[p for p in onC if p[0]>1e-6]
dis=[(0,1.868),(uz(3.71),1.868),(uz(3.71),1.166),(uz(2.03),1.166),(uz(1.98),1.0),(UM,1.0),(UM,2.935),(0,2.935),(0,2.815)]+on_[::-1]+[(0,1.975)]
panel(dis,BK_,[kapH],kal=.03,cz=KR+(1.845,),mi=bant,w=1.25)
fitil(onC,.013,.002)
# köşe paneli: sinyal ve hava yarıkları
panel(yuvar([(1.035,.845),(1.300,.845),(1.350,1.160),(uz(3.71),1.160),(uz(3.71),1.862),(1.035,1.862)],[.02,.03,.02,.02,.012,.012]),BK_,cz=KR,mi=bant,w=1.2)
for i in range(5): supur(cevre(1.10,1.36,1.32+i*.042,.0),[(-.012,-.010),(.010,-.012),(.013,-.006),(-.004,.012),(-.012,.012)],'siyah',w=.9)
panel(yuvar([(1.085,1.285),(1.375,1.285),(1.375,1.515),(1.085,1.515)],.02),'siyah',ic=-.0015,kal=.004,rr=.002)
# ön yüz: panjur çevresi
GR_=[(0,.93),(.955,.93),(.965,1.535),(0,1.535)]; gR=yuvar(GR_,[0,.05,.05,0],6); g_=[p for p in gR if p[0]>1e-6]
panel([(0,.845),(1.025,.845),(1.025,1.862),(0,1.862),(0,1.535)]+g_[::-1]+[(0,.93)],BK_,cz=KR,mi=bant,w=1.2,kal=.045)
fitil(gR,.0085,-.002,'krom',w=1.2)
panel(gR,'petek',ic=.04,kal=.01,w=.8)
for i in range(7): supur(cevre(0,.945,.985+i*.083,-.012),[(-.020,-.012),(.012,-.018),(.017,-.012),(.017,.008),(.010,.014),(-.020,.020)],'siyah',w=1.1,ang=50); supur(cevre(0,.94,.985+i*.083,.0055),[(0,-.0045),(.0025,-.0045),(.0025,.0045),(0,.0045)],'krom',w=.8)
for x in(.32,.64): supur([(S(x,y,.028)[0],Vector((0,0,1)),Vector((1,0,0))) for y in(.94,1.53)],[(-.01,-.008),(.012,-.008),(.012,.008),(-.01,.008)],'siyah',w=.6)
yaz('EMEKTAR',.105,'krom',Matrix.Translation(S(0,1.700,-.008)[0]),.014,1.25,asim=True,w=2.2)
# marka arması (kanat ve dişli)
Fa=Matrix.Translation(S(0,1.25,-.030)[0]); lathe([(.0,.012),(.052,.012),(.058,.006),(.058,-.03),(0,-.03)],'krom',Fa,28,asim=True,w=1.6); lathe([(.0,.016),(.040,.016),(.042,.012)],'kirmizi',Fa,24,asim=True,w=1.6)
for s in(-1,1):
    for j in range(3): levha([[(s*.05,.022-j*.024),(s*(.20-j*.035),.040-j*.020),(s*(.185-j*.035),.024-j*.020),(s*.05,.004-j*.024)][::s]],.012,'krom',Fa,asim=True,w=1.4)
# çatı
def halka(d,y0):
    f,x,b=F0-.05-egim(2.935)-d,gen(2.935)-d,ZB+d; r=max(.10,R0-d*.55); q=.045; L=[]
    for i in range(9): t=i/9; L.append(((x-r)*t,f+.05*(1-t*t)*(1 if d<.2 else .8)))
    for i in range(9): a=i/8*PI/2; L.append((x-r+r*math.sin(a),f-r+r*math.cos(a)))
    for i in range(1,8): L.append((x,lerp(f-r,b+q,i/8)))
    for i in range(6): a=i/5*PI/2; L.append((x-q+q*math.cos(a),b+q-q*math.sin(a)))
    for i in range(1,7): L.append(((x-q)*(1-i/6),b))
    return [Vector((a,y0,z)) for a,z in L]
RN=[halka(0,2.935)]+[halka(.15*(1-math.cos(a)),2.935+.135*math.sin(a)) for a in[i/7*PI/2 for i in range(1,8)]]; t0=RN[-1]
for t in(.22,.45,.7,1.): RN.append([Vector((p.x*(1-t),p.y+.045*(1-(1-t)**2),2.72+(p.z-2.72)*(1-t))) for p in t0])
n=len(t0); mk([p for r in RN for p in r],[[i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j] for i in range(len(RN)-1) for j in range(n-1)],'boya',w=1.05,ang=60)
supur([(p,Vector((q.x,0,q.z)).normalized(),Y1) for p,q in [S(uz(z),2.932,0) for z in(3.55,3.3,3.0,2.7,2.4,2.1,1.8,1.64)]],[(-.004,-.012),(.016,-.010),(.022,.004),(.016,.006),(.012,-.002),(-.004,.004)],'boya',w=.8)        # yağmur oluğu
for x in(.38,.76): supur([(Vector((x,3.098-.0+.030*(1-(x/1.1)**2),z)),Vector((1,0,0)),Y1) for z in(1.95,3.15)],[(-.035,-.012),(-.022,.012),(.022,.012),(.035,-.012)],'boya',w=.8)        # çatı nervürü
rbox((0,3.128,2.40),(.62,.045,.52),.02,'boya',seg=3,asim=True); rbox((0,3.112,2.40),(.66,.03,.56),.008,'lastik',asim=True,w=.6)
# arka duvar
arka_=lambda u,y,d=0.:(Vector((u,y,ZB+d)),Vector((0,0,-1))); aw=yuvar([(0,2.05),(.50,2.05),(.50,2.62),(0,2.62)],[0,.07,.07,0]); X=lambda y:gen(y)
panel([(0,1.0),(X(1.)-.0,1.0)]+[(X(y),y) for y in(1.3,1.6,1.9,2.2,2.5,2.8,2.935)]+[(0,2.935),(0,2.62)]+[p for p in aw if p[0]>1e-6][::-1]+[(0,2.05)],'boya',yuz=arka_,kal=.02,ul=[.2,.4,.6,.8,1.,1.15],w=.7); fitil(aw,.011,.002,yuz=arka_,w=.6)
for x in(.68,.86,1.04): supur([(Vector((x,y,ZB)),Vector((0,0,-1)),Vector((1,0,0))) for y in(1.12,2.80)],[(-.006,-.04),(.012,-.026),(.012,.026),(-.006,.04)],'boya',w=.5)
rbox((.45,1.02,2.7),(1.55,.05,2.1),.01,'sasi',w=.4)        # kabin tabanı
tube([S(UM-.004,y,.006)[0] for y in[1.0+i*.1 for i in range(20)]],.013,'boya',8,w=.8)
# arka yan: çökertme panel, hava ızgarası, tutamak
panel(yuvar([(uz(2.10),1.93),(uz(1.72),1.93),(uz(1.72),2.78),(uz(2.10),2.78)],.05),'boya',ic=-.007,kal=.009,rr=.006,w=.9)
for i in range(6): rbox(S(uz(1.91),2.30+i*.045,-.010)[0],(.012,.020,.26),.004,'siyah',w=1.1)
tube(cr([S(uz(2.165),1.32,.0)[0],S(uz(2.165),1.34,-.05)[0],S(uz(2.165),1.42,-.06)[0],S(uz(2.165),1.98,-.06)[0],S(uz(2.165),2.52,-.06)[0],S(uz(2.165),2.60,-.05)[0],S(uz(2.165),2.62,0)[0]],26),.0125,'krom',10,w=1.1)
# güneşlik
vy=cevre(0,1.30,2.80,.0); supur(vy,[(.0,.125),(.045,.128),(.175,.012),(.205,-.050),(.196,-.054),(.165,-.0),(.040,.112),(.0,.110)],'boya',w=1.,ang=50); supur(vy,[(.196,-.056),(.206,-.052),(.208,-.044),(.202,-.042)],'krom',w=.8)
for u in(.02,.42,.82,1.18): p,q=S(u,2.85,0); q=Vector((q.x,0,q.z)).normalized(); tube([p+q*.0+Y1*-.02,p+q*.13+Y1*-.01],.008,'siyah',6,w=.6)
# silecekler
for x0,x1,as_ in((.86,.22,True),(.10,-.54,True),(-.62,-1.02,True)):
    q=lambda x,y,d:(lambda p:Vector((math.copysign(p.x,x) if x else 0,p.y,p.z)))(S(abs(x),y,d)[0]); a=q(x0,1.945,-.03); b=q((x0+x1)/2,2.10,-.045); lathe([(0,.022),(.014,.02),(.017,0)],'siyah',Matrix.Translation(q(x0,1.94,-.005)),12,asim=True); tube([a,b],.0065,'siyah',6,asim=True); m_=(x0+x1)/2; w_=.27 if x0>-.5 else .22
    tube([q(m_+w_*(1-i/5)-w_,2.045+i*.022,-.022) if 0 else q(m_+w_-2*w_*i/8,2.055+.075*i/8,-.018) for i in range(9)],.007,'lastik',5,asim=True); tube([q(m_+w_*.6-1.2*w_*i/5,2.075+.045*i/5,-.034) for i in range(6)],.0045,'siyah',5,asim=True)
# basamak modülü
for z in(3.722,3.408): rbox((1.085,.80,z),(.29,.76,.022),.006,'plast',w=.8)
rbox((.945,.80,3.565),(.02,.76,.31),.004,'plast',w=.6)
for y in(.455,.790,1.135): rbox((1.10,y,3.565),(.27,.026,.30),.006,'plast',w=.8); rbox((1.105,y+.015,3.565),(.25,.010,.27),.003,'baklava',w=1.3); rbox((1.236,y+.004,3.565),(.012,.034,.30),.004,'alu',w=1.1)
# çamurluk: geniş siyah davlumbaz
AY,AZ=.52,2.745; ar=[]
for i in range(33): a=math.radians(-6+i*(190/32)); r=.640 if a<PI*.95 else .640; d=Vector((0,math.sin(a),math.cos(a))); ar.append((Vector((0,AY,AZ))+d*r,d,Vector((1,0,0))))
supur(ar,[(.0,.72),(.018,.72),(.018,1.215),(.030,1.235),(.026,1.262),(.006,1.268),(-.022,1.262),(-.022,1.252),(.0,1.250),(.004,1.22)],'plast',w=1.05,ang=40)
panel(yuvar([(uz(2.02),1.03),(uz(1.995),.62),(uz(1.80),.62),(uz(1.80),1.0)],.01),'plast',kal=.01,ic=.02,w=.7) if 0 else None
rbox((.98,.44,2.065),(.46,.44,.012),.004,'lastik',rot=(-.06,0,0),w=.9); rbox((.98,.50,2.055),(.16,.05,.004),.001,'beyaz',rot=(-.06,0,0),w=1.2)
# tampon
bu=1.42
supur(cevre(0,bu,1.0,.065),[(-.10,-.310),(.030,-.310),(.044,-.298),(.044,-.192),(.030,-.178),(-.10,-.178)],'krem',w=1.25,ang=30)
supur(cevre(0,bu,1.0,.065),[(-.10,-.610),(.010,-.610),(.044,-.575),(.044,-.512),(.030,-.500),(-.10,-.500)],'krem',w=1.25,ang=30)
supur(cevre(0,bu,1.0,.0),[(-.03,-.52),(-.004,-.52),(-.004,-.29),(-.03,-.29)],'petek',w=.8)
supur(cevre(0,.50,1.0,.060),[(-.05,-.505),(.030,-.505),(.030,-.305),(-.05,-.305)],'krem',w=1.2,ang=30); supur(cevre(1.10,bu,1.0,.060),[(-.05,-.505),(.030,-.505),(.030,-.305),(-.05,-.305)],'krem',w=1.2,ang=30)
supur(cevre(0,bu-.02,1.0,.065),[(-.06,-.178),(.026,-.178),(.026,-.170),(-.06,-.170)],'baklava',w=1.)        # tampon üstü basamak
for u in(.12,.40,1.16,1.34): p,q=S(u,1.0,-.110); [civata((p.x,yy,p.z),q,'krom',.013,.008) for yy in(.755,.445)]
rbox((0,.595,4.118),(.54,.125,.010),.004,'beyaz',asim=True,w=1.5); rbox((0,.595,4.112),(.57,.150,.010),.006,'krom',asim=True); yaz('34 EMK 34',.092,'siyah',Matrix.Translation((.02,.595,4.1245)),.003,1.05,asim=True,w=1.6)
for x in(.40,): lathe([(0,.075),(.022,.075),(.027,.06),(.027,.03),(.044,.022),(.05,0)],'kirmizi',Matrix.Translation((x,.595,4.085)),18)
# far: krom çerçeve, reflektör çanağı, yivli cam
FX=.79; Ff=Matrix.Translation((FX,.597,4.030))@Matrix.Rotation(.055,4,'Y'); cr_=yuvar([(-.265,-.092),(.265,-.092),(.265,.092),(-.265,.092)],.03,5); ci=yuvar([(-.247,-.075),(.247,-.075),(.247,.075),(-.247,.075)],.022,5)
levha([cr_,ci[::-1]],.05,'krom',Ff@Matrix.Translation((0,0,.035)),w=1.5)
for cx in(-.118,.128):
    vs=[];fs=[]; N,M=16,12
    for i in range(N+1):
        for j in range(M+1): a,b=-1+2*i/N,-1+2*j/M; vs.append(Ff@Vector((cx+a*.114,b*.073,.050-.055*max(0,1-(a*a+b*b)*.75)+.0025*math.cos(a*36))))
    mk(vs,[[i*(M+1)+j,(i+1)*(M+1)+j,(i+1)*(M+1)+j+1,i*(M+1)+j+1] for i in range(N) for j in range(M)],'lens',w=2.2,ang=70); lathe([(0,.030),(.020,.028),(.026,.018),(.028,0)],'krom',Ff@Matrix.Translation((cx,0,.0)),18,w=1.8)
rbox((0,0,-.045),(.52,.17,.02),.002,'petek',F=Ff,w=.5)
for x in(.62,): lathe([(.0,.022),(.040,.026),(.052,.020),(.056,.0),(.056,-.05),(0,-.05)],'krom',fr((x,.448,4.090)),24,w=1.4); lathe([(0,.030),(.036,.029),(.046,.022)],'lens',fr((x,.448,4.090)),24,w=1.6)
# aynalar
for y in(2.70,2.06): tube(cr([S(1.30,y,0)[0],Vector((1.34,y+.01,3.86)),Vector((1.475,y+.01,3.83))],10),.0125,'siyah',8)
tube([(1.475,2.76,3.83),(1.475,1.98,3.83)],.0125,'siyah',8)
Fm=fr((1.485,2.46,3.835),(0,-.16,0)); rbox((0,0,.012),(.235,.46,.085),.035,'siyah',F=Fm,seg=4,w=1.2); rbox((0,0,-.034),(.200,.42,.006),.002,'ayna',F=Fm,w=1.4); Fm=fr((1.485,2.09,3.835),(.08,-.20,0)); rbox((0,0,.012),(.22,.19,.08),.033,'siyah',F=Fm,seg=4,w=1.2); rbox((0,0,-.032),(.185,.155,.006),.002,'ayna',F=Fm,w=1.4)
# tepe: borular, anten, işaret lambası yuvaları
for x,L_ in((-.62,.62),(-.48,.50)):
    p=Vector((x,3.225,3.02)); lathe([(.0,-.10),(.030,-.10),(.034,-.07),(.012,-.045),(.012,.05),(.016,L_*.45),(.026,L_*.72),(.048,L_*.93),(.066,L_),(.062,L_),(.044,L_*.93),(.02,L_*.7),(0,L_*.6)],'krom',Matrix.Translation(p),24,asim=True,w=1.2); [rbox((x,3.165,3.02+d),(.03,.10,.02),.004,'siyah',asim=True) for d in(.02,L_*.55)]
tube([(.72,3.10,3.30),(.72,3.16,3.29),(.72,3.95,3.08)],.0045,'siyah',5,asim=True); lathe([(0,.03),(.016,.026),(.022,0)],'lastik',fr((.72,3.09,3.30),(-PI/2,0,0)),12,asim=True)
ML=[(0,3.105,3.52),(.36,3.100,3.50),(.86,3.065,3.42)]
for x,y,z in ML: rbox((x,y,z),(.13,.035,.075),.012,'siyah',asim=x==0)
# ======== KAPI ========
kc=yuvar([(uz(3.535),1.965),(uz(2.375),1.965),(uz(2.375),2.765),(uz(3.535),2.765)],[.05,.05,.09,.10],6)
panel(kapD,BK_,[kc],kal=.030,cz=KR+(1.845,),mi=bant,g='kapi',w=1.25)
fitil(kc,.012,.002,g='kapi',w=1.); tube(cizgi([(uz(2.72),1.985),(uz(2.72),2.755)],.004),.0085,'lastik',6,g='kapi') if 0 else None
hz=uz(2.43); panel(yuvar([(hz-.115,1.665),(hz+.075,1.665),(hz+.075,1.765),(hz-.115,1.765)],.02),'siyah',ic=-.001,kal=.006,rr=.003,g='kapi',w=1.2)
p=S(hz-.02,1.725,-.026)[0]; rbox(p,(.018,.030,.165),.008,'krom',seg=3,g='kapi',w=1.5); [rbox(S(hz-.02+d,1.725,-.010)[0],(.03,.022,.022),.005,'krom',g='kapi') for d in(-.07,.07)]; lathe([(0,.006),(.011,.005),(.013,0)],'krom',Matrix.Translation(S(hz+.045,1.695,-.004)[0])@Matrix.Rotation(PI/2,4,'Y'),14,g='kapi',w=1.5)
for y in(1.36,1.80): lathe([(0,-.055),(.013,-.055),(.013,.055),(0,.055)],'siyah',fr(tuple(S(uz(zd0)-.004,y,-.006)[0]),(PI/2,0,0)),10,w=.8)
supur([(S(u,1.30,0)[0],S(u,1.30,0)[1],Y1) for u in[uz(3.62)+i*(uz(2.28)-uz(3.62))/8 for i in range(9)]],[(-.002,-.022),(.012,-.018),(.014,.0),(.012,.018),(-.002,.022)],'siyah',g='kapi',w=1.)        # yan koruma çıtası
# ======== CAMLAR (ayrı ağ, saydam) ========
MT['cam']=MT['lens']
panel([(p[0],p[1]) for p in onC],'cam',ic=.010,kal=.002,rr=.001,g='cam_on'); panel(kc,'cam',ic=.010,kal=.002,rr=.001,g='cam_kapi'); panel(aw,'cam',yuz=arka_,ic=.008,kal=.002,rr=.001,g='cam_on',ul=[.25])
# ======== ŞASİ ========
n0=len(OB)
for y0,y1 in((.80,1.05),):
    L=[(.375,y0),(.465,y0),(.465,y0+.012),(.387,y0+.012),(.387,y1-.012),(.465,y1-.012),(.465,y1),(.375,y1)]; ekstru(L,-3.12,3.92,'sasi',w=.8,ang=25)
for z in(-3.05,-2.35,-1.72,-1.05,-.30,.55,1.35,2.0): rbox((.19,.925,z),(.38,.16,.07),.012,'sasi',w=.6); [civata((.466,.925+a*.05,z+b*.02)) for a in(-1,1) for b in(-1,1)]
rbox((0,.98,3.92),(1.0,.16,.06),.012,'sasi',asim=True)
rbox((.25,1.063,.88),(.50,.018,1.28),.003,'baklava',w=1.1)        # yürüme sacı
for i in range(5): pass
# beşinci teker
FZ=-1.72; tab=[(math.cos(a)*.46,math.sin(a)*.46) for a in[math.radians(-90+14+i*(332/40)) for i in range(41)]]; tab=[(0,-.02)]+[(.05,-.05)]+[p for p in tab]+[(-.05,-.05)]
levha([yonlu(tab)],.030,'celik',Matrix.Translation((0,1.219,FZ))@Matrix.Rotation(-PI/2,4,'X')@Matrix.Rotation(0,4,'Z'),asim=True,w=1.,ang=30)
rbox((.30,1.13,FZ),(.10,.16,.30),.02,'sasi'); rbox((.42,1.065,FZ),(.20,.03,.60),.006,'sasi'); lathe([(.05,-.05),(.075,-.05),(.075,.05),(.05,.05)],'celik',fr((.30,1.15,FZ),(0,PI/2,0)),16); tube([(-.15,1.16,FZ+.1),(-.62,1.13,FZ+.16),(-.66,1.13,FZ+.16),(-.66,1.13,FZ+.08)],.011,'kirmizi',8,asim=True)
# arka çamurluklar, taşıyıcılar
for z in(-.96,-2.48):
    ya=[]
    for i in range(23): a=math.radians(10+i*(160/22)); d=Vector((0,math.sin(a),math.cos(a))); ya.append((Vector((0,.52,z))+d*.605,d,Vector((1,0,0))))
    supur(ya,[(.0,.63),(.010,.63),(.012,1.225),(.006,1.250),(-.026,1.252),(-.026,1.243),(.0,1.240),(.002,1.22)],'plast',w=.95,ang=40)
    for i in(3,11,19): p,d,_=ya[i]; tube([(.46,1.0,z+(p.z-z)*.55),(p+d*-.012)+Vector((.66,0,0)),(p+d*-.012)+Vector((1.2,0,0))],.013,'galv',6,w=.6)
rbox((.94,.42,-3.10),(.56,.46,.012),.004,'lastik',w=.9); rbox((.94,.50,-3.108),(.20,.06,.004),.001,'beyaz',w=1.1)
rbox((.55,.86,-3.10),(1.12,.13,.055),.01,'sasi'); rbox((.93,.87,-3.128),(.46,.15,.05),.014,'siyah',w=1.1); rbox((0,.86,-3.135),(.52,.12,.008),.003,'beyaz',asim=True); yaz('34 EMK 34',.085,'siyah',fr((0,.86,-3.1405),(0,PI,0)),.003,1.05,asim=True,w=1.4)
# dingiller, makaslar, şaft, difransiyel
for z in(2.745,-.96,-2.48):
    lathe([(0,0),(.062,0),(.062,.80),(0,.80)],'sasi',fr((0,.52,z),(0,PI/2,0)),16,w=.6); lathe([(.10,.60),(.20,.605),(.207,.64),(.207,.78),(.08,.80)],'celik',fr((0,.52,z),(0,PI/2,0)),24,w=.6)
    for i in range(5): L_=1.24-i*.2; rbox((.56,.72-i*.016,z),(.075,.014,L_),.003,'sasi',seg=1,w=.6)
    for c in(-.06,.06): tube([(.525,.74,z+c),(.525,.44,z+c),(.595,.44,z+c),(.595,.74,z+c)],.009,'celik',6,w=.6)
    tube([(.62,.56,z+.12),(.50,1.0,z+.22)],.026,'siyah',10,w=.7)
    if z<0: lathe([(0,-.24),(.09,-.22),(.17,-.10),(.19,0),(.17,.10),(.09,.22),(0,.24)],'sasi',fr((0,.52,z),(0,PI/2,0)),20,asim=True,w=.7); lathe([(0,.17),(.15,.16),(.17,.10)],'sasi',fr((0,.52,z),(0,PI,0)),20,asim=True)
tube([(0,.66,1.2),(0,.56,-.75)],.045,'sasi',12,asim=True); tube([(0,.52,-1.15),(0,.52,-2.3)],.045,'sasi',12,asim=True)
rbox((0,.80,2.80),(.62,.55,1.35),.08,'tava',asim=True,seg=3,w=.6); rbox((0,.50,2.95),(.44,.18,.80),.05,'tava',asim=True,seg=3,w=.7); lathe([(0,-.45),(.12,-.45),(.16,-.2),(.24,.0),(.24,.1),(0,.1)],'tava',fr((0,.76,1.95)),24,asim=True,w=.7)
n1=len(OB)
# mazot deposu: üstü kapalı alüminyum gövde, kuşaklar, basamak, kapak boynu
TZ0,TZ1=-.17,1.02; tk=yuvar([(.57,.40),(1.185,.40),(1.185,.985),(.57,.985)],.11,8)
def kesit(d,z): return [(p[0],p[1],z) for p in otele(yonlu(tk),d)]
Z_=[(.10,TZ0),(.035,TZ0+.004),(.008,TZ0+.018),(0,TZ0+.045)]; Z_=Z_+[(0,(TZ0+TZ1)/2)]+[(d,TZ0+TZ1-z) for d,z in Z_[::-1]]; vs=[p for d,z in Z_ for p in kesit(d,z)]; n=len(tk)
mk(vs,[[i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j] for i in range(len(Z_)-1) for j in range(n)]+[list(range(n))[::-1],[(len(Z_)-1)*n+j for j in range(n)]],'alu',w=1.35,ang=40)
for z in(TZ0+.24,TZ1-.24):
    q=otele(yonlu(tk),-.004); supur([(Vector((a,b,z)),(Vector((a,b,0))-Vector((.878,.69,0))).normalized(),Vector((0,0,1))) for a,b in q+q[:1]],[(-.001,-.030),(.006,-.030),(.006,.030),(-.001,.030)],'celik',kap=False,w=1.,ang=30); supur([(Vector((a,b,z)),(Vector((a,b,0))-Vector((.878,.69,0))).normalized(),Vector((0,0,1))) for a,b in q+q[:1]],[(-.003,-.036),(.002,-.036),(.002,.036),(-.003,.036)],'lastik',kap=False,w=.8,ang=30); rbox((.52,.72,z),(.13,.52,.07),.01,'sasi')
rbox((1.03,.996,.02),(.24,.012,.26),.003,'baklava',w=1.2); rbox((1.03,.990,.02),(.25,.014,.27),.004,'siyah')        # üst basamak
lathe([(0,.012),(.020,.012),(.024,0)],'galv',fr((.74,.985,.60),(-PI/2,0,0)),14); tube(cr([(.74,1.0,.60),(.67,1.03,.57),(.50,1.0,.50)],8),.008,'siyah',6)        # şamandıra kablosu
# akü sandığı ve hava tüpleri
rbox((.88,.80,1.43),(.56,.34,.60),.03,'siyah',seg=3,w=1.1); rbox((.88,.975,1.43),(.58,.03,.62),.012,'plast',seg=2,w=1.); [rbox((1.165,.88,1.43+d),(.016,.09,.045),.005,'galv') for d in(-.2,.2)]; [rbox((1.163,.76,1.43+d),(.006,.02,.44),.002,'siyah') for d in(0,)]
for x in(.76,1.02): lathe([(0,-.30),(.05,-.295),(.092,-.27),(.10,-.23),(.10,.23),(.092,.27),(.05,.295),(0,.30)],'sasi',fr((x,.52,1.43)),22,w=1.); [lathe([(.101,-.015),(.105,-.013),(.105,.013),(.101,.015)],'galv',fr((x,.52,1.43+d)),22,w=.7) for d in(-.15,.15)]
n2=len(OB)
# hava alığı (sağ arka), egzoz (sol altta), hortumlar, tutamak
rbox((-1.02,2.10,1.50),(.26,1.55,.17),.035,'plast',seg=3,asim=True,w=.9); rbox((-1.02,3.00,1.49),(.32,.34,.24),.04,'plast',seg=3,asim=True,w=1.); [rbox((-1.02,2.89+i*.045,1.37),(.26,.016,.02),.004,'siyah',asim=True) for i in range(6)]; [rbox((-1.186,2.89+i*.045,1.49),(.02,.016,.18),.004,'siyah',asim=True) for i in range(6)]; tube(cr([(-1.02,1.34,1.50),(-1.0,1.16,1.55),(-.78,1.02,1.75),(-.6,.98,2.0)],12),.075,'lastik',14,asim=True)
n3=len(OB)
tube(cr([(.30,.66,2.3),(.46,.46,1.95),(.50,.42,1.6),(.52,.42,1.2)],12),.045,'tava',12,asim=True,w=.7); tube(cr([(.52,.42,1.2),(.52,.36,.9),(.62,.34,.4),(.95,.33,.12),(1.16,.33,.05)],16),.045,'celik',12,asim=True)
rbox((0,1.60,ZB-.03),(.56,.10,.05),.01,'siyah',asim=True)
for i,m in enumerate(('hort_k','hort_s','siyah')):
    x=-.18+i*.18; lathe([(0,.05),(.022,.05),(.026,.03),(.026,0)],m,fr((x,1.60,ZB-.055),(0,PI,0)),14,asim=True); P=[(x,1.60,ZB-.09),(x,1.52,ZB-.20),(x*.95,1.22,1.12),(x*.9,1.13,.85),(x*.8,1.12,.35),(x*.75,1.16,-.2),(x*.7,1.30,-.62),(x*.7,1.42,-.86)]; Q=cr(P,90); q=[]
    for j,p in enumerate(Q): a=j*1.25; r=.030 if 6<j<84 else 0; q.append(p+Vector((math.cos(a)*r,math.sin(a)*r,0)))
    tube(q,.0085,m,5,asim=True,w=.5)
for i,o in enumerate(OB): o['g']='sas' if n0<=i<n1 or i>=n3 else 'dep' if n1<=i<n2 else o['g']        # kab / şasi / depo ayrı ağ: damperli kamyon yalnız kabini ve depoyu alır
for o in OB: o['w']=o['w']*(.62 if o['g']=='sas' else .85 if o['g']=='dep' else 1.1)
# ======== LAMBALAR ========
def lamba(n,c,d,r=.012,F=None,**k): rbox(c,d,r,'lam',seg=3,g=n,F=F,**k)
p,q=S(1.22,1.40,0); q=Vector((q.x,0,q.z)).normalized(); lamba('l_sig',(0,0,.012),(.17,.10,.030),.012,F=Matrix.Translation(S(1.18,1.62,0)[0]+Vector((0,.0,0)))@Matrix.Rotation(math.atan2(S(1.18,1.62)[1].x,S(1.18,1.62)[1].z),4,'Y') if 0 else Matrix.Translation(Vector((1.294,.596,3.900)))@Matrix.Rotation(math.radians(58),4,'Y'))
lamba('l_sig',(1.262,1.40,2.13),(.016,.045,.085),.006); lamba('la_sig',(1.10,.87,-3.156),(.11,.11,.014),.006); lamba('la_fren',(.95,.87,-3.156),(.16,.11,.014),.006); lamba('la_geri',(.80,.87,-3.156),(.10,.11,.014),.006)
for x,y,z in ML: lamba('l_ust',(x,y+.020,z+.004),(.105,.032,.058),.012)
for z in(1.72,): lamba('l_yan',(1.255,1.10,z),(.012,.028,.085),.005)
# ======== birleştir, pişir ========
AN=[o for o in OB if o['g'] in('ana','kapi','sas','dep')]; CA=[o for o in OB if o['g'].startswith('cam')]; LM={}
for o in OB:
    if o['g'].startswith(('l_','la_')): LM.setdefault(o['g'],[]).append(o)
tri=lambda L:sum(len(p.vertices)-2 for o in L for p in o.data.polygons); print('ucgen',tri(AN),'cam',tri(CA))
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.use_denoising=False; sc.cycles.diffuse_bounces=3; w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=1
def kopya(o,M,n):
    q=o.copy(); q.data=o.data.copy(); q.name=n; sc.collection.objects.link(q); q.data.transform(M)
    if M.determinant()<0: q.data.flip_normals()
    return q
AYNA=Matrix.Scale(-1,4,(1,0,0))
bpy.ops.mesh.primitive_plane_add(size=60,location=(0,0,0)); zem=bpy.context.object; zm=bpy.data.materials.new('zem'); zm.use_nodes=True; zm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.16,.14,.12,1); zem.data.materials.append(zm)
if RES<=64:        # hızlı önizleme
    g=MT['cam'].copy(); b=g.node_tree.nodes['Principled BSDF']; g=bpy.data.materials.new('camo'); g.use_nodes=True; b=g.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.01,.012,.014,1); b.inputs['Roughness'].default_value=.03
    for o in CA: o.data.materials.clear(); o.data.materials.append(g)
    for o in AN+CA+[q for L in LM.values() for q in L]:
        if not o['asim']: kopya(o,AYNA,'k')
    for z,L in((2.745,((1.02,.32),)),(-.96,((1.055,.29),(.73,.29))),(-2.48,((1.055,.29),(.73,.29)))):
        for s in(-1,1):
            for x,e in L: lathe([(.30,-e/2),(.46,-e/2),(.52,-e/2+.05),(.52,e/2-.05),(.46,e/2),(.30,e/2)],'lastik',fr((s*x,.52,z),(0,PI/2,0)),40); lathe([(.30,-.12),(.29,.1),(.2,.02),(.1,.05),(0,.05)],'krem',fr((s*x,.52,z),(0,s*PI/2,0)),32)
    nt=w.node_tree; sk=nt.nodes.new('ShaderNodeTexGradient'); w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.8,.88,1); w.node_tree.nodes['Background'].inputs[1].default_value=.8; l=bpy.data.lights.new('s','SUN'); l.energy=3.2; l.angle=.05; lo=bpy.data.objects.new('s',l); lo.rotation_euler=(.7,.25,.5); sc.collection.objects.link(lo); sc.cycles.samples=SPP; sc.cycles.use_denoising=True
    try: sc.cycles.denoiser='OPENIMAGEDENOISE'
    except Exception: sc.cycles.use_denoising=False
    sc.view_settings.view_transform='AgX'; sc.render.resolution_x,sc.render.resolution_y=960,620; KM=[((6.2,2.3,9.6),(0,1.55,2.2),42),((7.6,2.0,2.2),(0,1.6,2.2),42),((1.6,1.7,8.6),(.3,1.45,3.6),50),((3.6,3.6,-.6),(.8,1.0,.8),34),((-5.5,3.4,-6.0),(0,1.4,0),38)]
    for i in[int(c) for c in os.environ.get('KAM','01234')]:
        p,h,L=KM[i]; c=bpy.data.cameras.new('c'); c.lens=L; o=bpy.data.objects.new('c',c); sc.collection.objects.link(o); o.location=G(p); o.rotation_euler=(G(h)-G(p)).to_track_quat('-Z','Y').to_euler(); sc.camera=o; sc.render.filepath=f'{O}/on{i}.png'; bpy.ops.render.render(write_still=True)
    sys.exit()
uvle(AN); GR=[([o for o in AN if o['g']==g and o['asim']==a],n) for g,a,n in(('ana',0,'ck_s'),('ana',1,'ck_a'),('kapi',0,'ck_k'),('sas',0,'ck_ss'),('sas',1,'ck_sa'),('dep',0,'ck_d'))]; BK=[birles(*q) for q in GR]; paketle(BK); KS=[kopya(o,AYNA,'k'+o.name) for o in BK if o.name not in('ck_a','ck_sa')]
def img(n,nc,s=RES,fl=False):
    I=bpy.data.images.new(n,s,s,float_buffer=fl)
    if not fl: I.colorspace_settings.name='Non-Color' if nc else 'sRGB'
    for M in MT.values(): t=M.node_tree.nodes; q=t.get('bk') or t.new('ShaderNodeTexImage'); q.name='bk'; q.image=I; [setattr(x,'select',False) for x in t]; q.select=True; t.active=q
    return I
def kay(I,n,f='PNG'): I.filepath_raw=O+'/'+n; I.file_format=f; I.save()
for o in CA: o.hide_render=True
for M in MT.values(): M.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=0
sc.render.bake.margin=5; sc.render.bake.use_clear=False; sel(BK)
I=img('n',True); sc.cycles.samples=8; bpy.ops.object.bake(type='NORMAL'); kay(I,'emektar_n.png')
I=img('a',False); sc.cycles.samples=12; bpy.ops.object.bake(type='DIFFUSE',pass_filter={'COLOR'}); kay(I,'emektar_a.png')
I=img('r',True); sv={}
for n,M in MT.items(): t=M.node_tree; ot=t.nodes['Material Output']; sv[n]=ot.inputs[0].links[0].from_socket; t.links.new(t.nodes['rm'].outputs[0],ot.inputs[0])
sc.cycles.samples=8; bpy.ops.object.bake(type='EMIT'); kay(I,'emektar_r.png')
for n,M in MT.items(): t=M.node_tree; t.links.new(sv[n],t.nodes['Material Output'].inputs[0])
I=img('l',True,RES//2,True); sc.cycles.samples=SPP; bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'}); kay(I,'emektar_l.exr','OPEN_EXR')
LL=[birles([kopya(o,Matrix.Scale(s,4,(1,0,0)),n+t+str(i)) for i,o in enumerate(L)],n+t) for n,L in LM.items() for s,t in((1,'L'),(-1,'R'))]; CG=[([o for o in CA if o['g']==g],g) for g in('cam_on','cam_kapi')]; CC=[birles(*q) for q in CG]; M=bpy.data.materials.new('ck')
for o in BK+LL+CC: o.hide_render=False; o.data.materials.clear(); o.data.materials.append(M); [setattr(p,'material_index',0) for p in o.data.polygons]
sel(BK+LL+CC); bpy.ops.export_scene.gltf(filepath=O+'/emektar.glb',export_format='GLB',use_selection=True,export_yup=True,export_animations=False,export_tangents=False); print('BITTI',{o.name:tri([o]) for o in BK+LL+CC})
