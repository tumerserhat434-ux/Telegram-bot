# Forklift: gövde, direk, iç ray, çatal taşıyıcı, direksiyon -> forklift.glb, forklift_{a,n,r}.png, forklift_l.exr
# kullanım: python forklift.py <doku kökü> <çıktı> <yazı.ttf> [çözünürlük] [örnek]      (çözünürlük <=64: yalnız önizleme görüntüsü)
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pisir import *
import malz; from malz import mat
A,O,FT=sys.argv[1:4]; RES=int(sys.argv[4]) if len(sys.argv)>4 else 2048; SPP=int(sys.argv[5]) if len(sys.argv)>5 else 64; malz.kok(A); PI=math.pi; os.makedirs(O,exist_ok=True)
mat('boya','c8741a',.30,.0,pas=.22,boya=1,kir_=.5); mat('sasi','1f2225',.5,.1,pas=.12,kir_=.6); mat('siyah','121315',.42,0,pas=.05,kir_=.45); mat('plast','1d1f21',.62,0,pas=0,kir_=.4); mat('kaucuk','161718',.85,0,pas=0,kir_=.7)
mat('celik','8d9296',.36,.85,pas=.20,kir_=.5); mat('krom','c9ced1',.12,1.,pas=0,kir_=.2); mat('catal','5d6165',.38,.75,pas=.35,kir_=.5); mat('galv','b4b8ba',.4,.5,pas=.12); mat('tup','c3c8ca',.30,.7,pas=.05,kir_=.35)
mat('baklava','6a6d70',.42,.7,'metal_plate',.9,.8,pas=.1,ton=1.2,kir_=.7); mat('koltuk','222426',.62,0,pas=0,kir_=.35); mat('dikis','c9641a',.6,0,pas=0,kir_=.3); mat('yazi','ece8dc',.4,0,pas=0,kir_=.3); mat('yazik','17181a',.45,0,pas=0,kir_=.3)
mat('sari','e8b41c',.4,0,pas=0,kir_=.3); mat('kirmizi','a81f18',.35,0,pas=0); mat('petek','0a0b0c',.8,0,pas=0,kir_=.3); mat('ekran','0e1518',.12,0,pas=0,kir_=.1); mat('ayna','aab4ba',.06,1.,pas=0,kir_=.1); mat('lam','888888',.3,0,pas=0)
YZ=Matrix(((0,0,1,0),(0,1,0,0),(1,0,0,0),(0,0,0,1)))      # (z,y) kesit -> x boyunca
XZ=Matrix(((1,0,0,0),(0,0,1,0),(0,1,0,0),(0,0,0,1)))      # (x,z) kesit -> y boyunca
def prizma(P,x0,x1,r,m,F=None,seg=2,yon='x',**k):         # pahlı ekstrüzyon
    f=(lambda a,b,c:Vector((c,b,a))) if yon=='x' else (lambda a,b,c:Vector((a,c,b))) if yon=='y' else (lambda a,b,c:Vector((a,b,c)))
    b=bmesh.new(); A_=[b.verts.new(f(p[0],p[1],x0)) for p in P]; B_=[b.verts.new(f(p[0],p[1],x1)) for p in P]; n=len(P)
    b.faces.new(A_); b.faces.new(B_[::-1]); [b.faces.new([A_[i],B_[i],B_[(i+1)%n],A_[(i+1)%n]]) for i in range(n)]
    if r>0:
        ed=[e for e in b.edges if len(e.link_faces)==2 and e.calc_face_angle(0)>.35]; bmesh.ops.bevel(b,geom=ed,offset=r,segments=seg,affect='EDGES',profile=.5,clamp_overlap=True)
    b.verts.index_update(); v=[(F or I4)@q.co for q in b.verts]; fs=[[q.index for q in g.verts] for g in b.faces]; b.free(); return mk(v,fs,m,**k)
def yay(z,y,r,a,b,n=8): return [(z+math.cos(math.radians(a+(b-a)*i/n))*r,y+math.sin(math.radians(a+(b-a)*i/n))*r) for i in range(n+1)]
def kose(P,r,n=6):        # köşeleri yuvarlatılmış 3B yol
    P=[Vector(p) for p in P]; o=[P[0]]
    for a,b,c in zip(P,P[1:],P[2:]):
        q=min(r,(a-b).length*.45,(c-b).length*.45); s=b+(a-b).normalized()*q; e=b+(c-b).normalized()*q
        for i in range(n+1): t=i/n; o.append(s*(1-t)**2+b*2*t*(1-t)+e*t*t)
    return o+[P[-1]]
def yazi(t,F,h,m,g,dr=.0016):
    c=bpy.data.curves.new('y','FONT'); c.body=t; c.font=bpy.data.fonts.load(FT,check_existing=True); c.size=h; c.extrude=dr/2; c.align_x='CENTER'; c.align_y='CENTER'; o=bpy.data.objects.new('y',c); sc.collection.objects.link(o); e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me=e.to_mesh()
    vs=[F@Vector(v.co) for v in me.vertices]; fs=[list(p.vertices) for p in me.polygons]; bpy.data.objects.remove(o); return mk(vs,fs,m,smooth=False,g=g,asim=True,w=1.4)
civ=lambda c,F_,g='g',r=.011,a=False,m='galv':lathe([(0,.007),(r*.55,.007),(r*.6,.009),(r,.009),(r,0)],m,Matrix.Translation(Vector(c))@F_,6,smooth=False,g=g,asim=a)
SAG=Matrix.Rotation(PI/2,4,'Y'); ARK=Matrix.Rotation(PI,4,'Y'); UST=Matrix.Rotation(-PI/2,4,'X')
# ======== GÖVDE (x>0 yarısı ayna) ========
g='g'
# şasi yan kirişi, basamak, ön çamurluk
prizma([(.42,.19),(.42,.47),(-.34,.47),(-.34,.19)],.36,.42,.006,'sasi',g=g)
rbox((.49,.205,.02),(.17,.035,.60),.006,'baklava',g=g); rbox((.565,.215,.02),(.016,.06,.62),.005,'boya',g=g)
for z in(-.28,.32): rbox((.50,.33,z),(.13,.26,.035),.008,'boya',g=g)
rbox((.50,.462,.02),(.135,.03,.64),.008,'boya',g=g); rbox((.505,.480,.02),(.10,.010,.56),.003,'baklava',g=g)
D=yay(.75,.36,.435,14,166,12); I_=yay(.75,.36,.413,166,14,12); prizma(D+I_,.355,.645,.004,'boya',g=g,ang=30); E_=yay(.75,.36,.447,14,166,12); prizma(E_+I_,.638,.655,.004,'boya',g=g,ang=30)
prizma([(.36,.44),(.36,.70),(.45,.77),(1.02,.77),(1.10,.60),(1.10,.30),(.95,.26),(.42,.26)],.342,.358,.004,'boya',g=g)
# arka yan gövde: teker yuvası kesik
P=[(-.30,.47),(-.30,.795),(-.34,.835),(-1.02,.855),(-1.02,.60)]+yay(-.85,.28,.355,118,14,10)[0:0]+yay(-.85,.28,.355,112,8,9)+[(-.42,.24),(-.42,.20),(-.34,.20),(-.34,.47)]
prizma(P,.345,.565,.014,'boya',g=g,seg=3)
E_=yay(-.85,.28,.372,112,10,9); I_=yay(-.85,.28,.345,10,112,9); prizma(E_+I_,.560,.578,.004,'siyah',g=g,ang=30)
prizma([(-.40,.56),(-.40,.77),(-.62,.775),(-.55,.70),(-.50,.62),(-.48,.56)],.563,.569,.002,'plast',g=g)
for i in range(6): rbox((.571,.60+i*.028,-.445+(-.010*i if i>1 else 0)),(.008,.012,.07+.012*i),.003,'siyah',g=g)
rbox((.571,.808,-.36),(.010,.016,.07),.003,'siyah',g=g)
# koruma kafesi
YL=kose([(.475,.62,.70),(.470,1.05,.60),(.462,2.02,.36),(.452,2.115,.24),(.452,2.125,-.66),(.462,2.03,-.80),(.500,1.02,-1.03),(.505,.88,-1.05)],.10); tube(YL,.027,'siyah',12,g=g,w=.9)
rbox((.478,.635,.705),(.085,.03,.10),.006,'siyah',g=g); rbox((.505,.875,-1.045),(.09,.03,.11),.006,'siyah',g=g)
for x in(.45,.51): civ((x,.650,.735),UST,g); civ((x+.02,.890,-1.075),UST,g)
prizma([(.36,1.92),(.24,2.10),(.30,2.10),(.40,1.94)],.445,.472,.004,'siyah',g=g)
# ön far ve arka lamba grubu
rbox((.40,1.965,.405),(.125,.125,.07),.018,'plast',g=g,seg=3); rbox((.462,1.965,.385),(.03,.03,.05),.004,'siyah',g=g); lathe([(.050,.028),(.056,.036),(.060,.036),(.060,0)],'krom',Matrix.Translation(Vector((.40,1.965,.415))),24,g=g)
EG=math.atan2(-.23,1.01); AF=Matrix.Translation(Vector((.483,1.42,-.985)))@Matrix.Rotation(-math.atan2(.23,1.01),4,'X'); rbox((0,0,0),(.082,.27,.05),.014,'plast',F=AF,g=g,seg=3)
# yan reflektör ve uyarı çizgisi
rbox((.569,.70,-.86),(.006,.028,.09),.002,'sari',g=g)
# ======== GÖVDE (tek parça) ========
def a(fn,*q,**k): return fn(*q,g='g',asim=True,**k)
a(prizma,[(1.02,.24),(1.02,.60),(.95,.66),(.40,.66),(.34,.47),(-.36,.47),(-.36,.22),(.34,.22)],-.342,.342,.012,'sasi',w=.7)
a(rbox,(0,.36,-.78),(.60,.22,.80),.02,'sasi',w=.6); a(lathe,[(0,-.40),(.055,-.40),(.055,.40),(0,.40)],'sasi',Matrix.Translation(Vector((0,.28,-.85)))@SAG,14,w=.6); a(lathe,[(0,-.46),(.075,-.46),(.085,-.30),(.085,.30),(.075,.46),(0,.46)],'sasi',Matrix.Translation(Vector((0,.36,.75)))@SAG,18,w=.6)
# taban sacı, lastik paspas, pedallar
a(rbox,(0,.475,.04),(.72,.018,.76),.004,'sasi'); a(rbox,(0,.488,.06),(.68,.012,.66),.004,'kaucuk'); [a(rbox,(x*.055,.496,.06),(.014,.006,.62),.002,'kaucuk',w=.6) for x in range(-5,6)]
for x,w_ in((-.20,.075),(.03,.10),(.20,.075)):
    a(tube,[(x,.70,.42),(x,.62,.385),(x,.575,.345)],.010,'celik',6); a(rbox,(x,.572,.335),(w_,.085,.014),.005,'kaucuk',rot=(-.9,0,0)); [a(rbox,(x,.560+i*.020,.334-.016*i+.0),(w_*.85,.006,.006),.002,'plast',rot=(-.9,0,0),w=.6) for i in(0,1)]
# motor kaputu
a(prizma,[(-.10,.482),(-.10,.76),(-.135,.80),(-.98,.825),(-.98,.60),(-.36,.47)],-.352,.352,.016,'plast',seg=3); a(rbox,(0,.70,-.093),(.42,.12,.012),.004,'siyah'); [a(rbox,(0,.665+i*.024,-.086),(.38,.008,.010),.003,'plast',w=.7) for i in range(4)]; a(rbox,(.28,.72,-.090),(.05,.03,.02),.006,'celik')
# ön konsol
a(prizma,[(.40,.47),(.385,.92),(.345,1.00),(.375,1.045),(.52,1.055),(.64,.985),(.735,.80),(.745,.60),(.745,.47)],-.448,.448,.018,'boya',seg=3)
a(prizma,[(.385,.50),(.370,.925),(.335,1.005),(.365,1.058),(.50,1.066),(.50,1.05),(.40,1.0),(.42,.50)],-.44,.44,.006,'plast')
a(rbox,(0,1.074,.42),(.30,.05,.13),.014,'plast',rot=(-.55,0,0),seg=3); a(rbox,(0,1.094,.405),(.20,.006,.085),.002,'ekran',rot=(-.55,0,0)); [a(rbox,(.125,1.092,.385+i*.03),(.018,.008,.014),.002,m,rot=(-.55,0,0)) for i,m in enumerate(('kirmizi','sari','yazi'))]
a(rbox,(-.24,1.068,.42),(.06,.02,.05),.006,'siyah'); a(lathe,[(0,.030),(.014,.030),(.016,.026),(.016,0)],'kirmizi',Matrix.Translation(Vector((-.24,1.075,.42)))@UST,14); a(lathe,[(0,.016),(.011,.016),(.013,.012),(.013,0)],'krom',Matrix.Translation(Vector((.23,1.062,.41)))@UST,14)

# direksiyon kolonu
kd=Vector((0,-math.cos(.62),math.sin(.62))); T0=Vector((0,1.27,-.09)); a(tube,[T0+kd*.02,T0+kd*.62],.021,'siyah',14); a(tube,[T0+kd*.12,T0+kd*.60],.038,'plast',16); a(lathe,[(.040,.10),(.052,.06),(.060,.02),(.075,0)],'kaucuk',Matrix.Translation(T0+kd*.66)@(-kd).to_track_quat('Z','Y').to_matrix().to_4x4(),18); a(tube,cr([T0+kd*.13+Vector((.02,0,0)),T0+kd*.12+Vector((.10,.03,0)),T0+kd*.11+Vector((.17,.05,0))],6),.006,'siyah',6); a(lathe,[(0,.016),(.011,.012),(.013,0),(.011,-.012),(0,-.016)],'siyah',Matrix.Translation(T0+kd*.11+Vector((.17,.05,0))),10)
# hidrolik kumanda kutusu (sağda) + körükler
a(rbox,(-.335,.985,.17),(.25,.13,.21),.022,'plast',seg=3); a(rbox,(-.335,.86,.30),(.15,.26,.14),.02,'plast',seg=2); a(rbox,(-.335,1.052,.14),(.21,.008,.13),.003,'siyah')
for x in(-.27,-.33,-.39): a(lathe,[(.007,.060),(.012,.050),(.010,.044),(.016,.034),(.013,.028),(.021,.016),(.021,.0)],'kaucuk',Matrix.Translation(Vector((x,1.052,.12)))@UST,12)
# koltuk: süspansiyon, minder, yan destekler, sırtlık, kemer, kolçak
a(rbox,(0,.835,-.46),(.40,.05,.42),.012,'sasi'); [a(rbox,(0,.862+i*.018,-.46),(.36-.01*(i%2),.012,.38),.005,'kaucuk') for i in range(2)]
a(rbox,(0,.925,-.445),(.35,.095,.46),.042,'koltuk',seg=4); [a(rbox,(s*.205,.940,-.46),(.10,.125,.45),.046,'koltuk',seg=4) for s in(-1,1)]
SR=(-.16,0,0); a(rbox,(0,1.235,-.728),(.34,.56,.085),.040,'koltuk',rot=SR,seg=4); [a(rbox,(s*.195,1.20,-.705),(.09,.46,.12),.044,'koltuk',rot=SR,seg=4) for s in(-1,1)]; a(rbox,(0,1.22,-.785),(.42,.50,.035),.014,'plast',rot=SR)
for s in(-1,1): a(tube,[(s*.152,.977,-.24),(s*.152,.978,-.62)],.0028,'dikis',5); a(tube,[(s*.150,1.00,-.632),(s*.150,1.46,-.708)],.0028,'dikis',5)
for y in(1.10,1.22,1.34): a(tube,[(-.14,y,-.655-(y-1.0)*.162),(.14,y,-.655-(y-1.0)*.162)],.0026,'dikis',5)
for s in(-1,1): a(tube,kose([(s*.285,.86,-.66),(s*.292,1.10,-.66),(s*.292,1.13,-.40)],.05),.014,'siyah',8); a(rbox,(s*.292,1.135,-.47),(.055,.035,.20),.015,'koltuk',seg=3)
a(rbox,(.262,.90,-.60),(.03,.09,.05),.008,'kirmizi'); a(rbox,(-.262,.90,-.60),(.035,.10,.06),.010,'plast'); a(rbox,(-.262,.99,-.62),(.008,.12,.045),.002,'dikis',rot=(-.2,0,0))
# karşı ağırlık: döküm, planda yuvarlak köşeli
KP=[(-1.03,.62),(-1.03,.985),(-1.05,1.005),(-1.10,1.02),(-1.26,1.005),(-1.36,.965),(-1.42,.88),(-1.445,.76),(-1.455,.56),(-1.450,.38),(-1.42,.305),(-1.36,.275),(-1.24,.275),(-1.225,.30),(-1.215,.36),(-1.185,.46),(-1.12,.55)]
XS=[-.575,-.57,-.555,-.53,-.49,-.44,-.37,-.28,-.14,0,.14,.28,.37,.44,.49,.53,.555,.57,.575]; W=.575
def kz(x): u=abs(x)/W; return 1-(1-max(0,(u-.70)/.30)**2.6)**(1/2.6) if u<.9999 else 1.
vs=[];n=len(KP)
for x in XS:
    for z,y in KP: k=kz(x); h=max(0,min(1,(-z-1.05)/.35)); vs.append((x,y-(.05*k if y>.9 else 0),z+.17*k*h))
fs=[[i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j] for i in range(len(XS)-1) for j in range(n)]; T=[tuple(map(int,q)) for q in ear.triangulate_float64(np.array(KP,float),np.array([n],np.uint32)).reshape(-1,3)]; fs+=[list(q) for q in T]+[[i+(len(XS)-1)*n for i in q] for q in T]
a(mk,vs,fs,'boya',ang=42,w=1.1)
a(rbox,(0,.62,-1.449),(.50,.20,.020),.010,'siyah'); a(rbox,(0,.62,-1.455),(.46,.165,.016),.004,'petek'); [a(rbox,(0,.552+i*.034,-1.462),(.455,.009,.016),.003,'siyah',rot=(.5,0,0),w=.8) for i in range(5)]
yazi('2,5 TON',Matrix.Translation(Vector((0,.815,-1.4405)))@Matrix.Rotation(PI,4,'Y')@Matrix.Rotation(-.17,4,'X'),.078,'yazik','g')
a(rbox,(0,.40,-1.452),(.16,.13,.03),.012,'siyah'); a(lathe,[(0,-.09),(.013,-.09),(.013,.085),(.020,.085),(.020,.098),(0,.098)],'celik',Matrix.Translation(Vector((0,.40,-1.482)))@UST,12); [a(rbox,(0,.40+d,-1.478),(.11,.022,.055),.007,'siyah') for d in(-.045,.045)]
for x in range(-5,6):      # sarı-siyah uyarı bandı
    a(rbox,(x*.066,.505-.0,-1.4565),(.031,.030,.004),.001,'sari' if x%2 else 'yazik')
for q in(-1,1): yazi('ÇAMUR 25',Matrix.Translation(Vector((q*.5756,.74,-1.185)))@Matrix.Rotation(q*PI/2,4,'Y'),.066,'yazik','g')
# LPG tüpü ve kelepçeleri
TF=Matrix.Translation(Vector((0,1.170,-1.215)))@SAG; TP=[(0,-.355),(.055,-.352),(.108,-.330),(.140,-.290),(.150,-.24),(.150,.24),(.140,.290),(.108,.330),(.055,.352),(0,.355)]; a(lathe,TP,'tup',TF,30,w=1.1)
for d in(-.16,.16): a(lathe,[(.1505,-.018),(.156,-.016),(.156,.016),(.1505,.018)],'siyah',TF@Matrix.Translation(Vector((0,0,d))),30); a(rbox,(d,1.030,-1.215),(.045,.05,.24),.008,'siyah'); a(rbox,(d,1.318,-1.170),(.03,.022,.06),.006,'galv')
a(lathe,[(.105,.325),(.105,.385),(.096,.385),(.096,.325)],'tup',TF,24); a(lathe,[(0,.352),(.024,.352),(.024,.372),(.016,.374),(.016,.392),(.030,.394),(.030,.402),(0,.402)],'galv',TF,14); a(tube,cr([(.385,1.17,-1.215),(.43,1.15,-1.18),(.42,1.05,-1.10),(.36,.98,-1.05),(.30,.90,-.99)],16),.008,'siyah',7)
yazi('LPG',Matrix.Translation(Vector((0,1.170,-1.3658)))@Matrix.Rotation(PI,4,'Y'),.085,'kirmizi','g')
# egzoz: arka ızgaranın üstünden çıkar
a(tube,cr([(.30,.93,-1.30),(.30,1.03,-1.36),(.30,1.06,-1.43)],8),.026,'celik',12); a(lathe,[(.022,.0),(.027,.0),(.027,.02),(.022,.02)],'siyah',Matrix.Translation(Vector((.30,1.058,-1.445))),12)
# tavan çubukları, çaprazlar, tepe lambası, geri uyarı sesi, ayna, tutamak
a(tube,[(-.46,2.03,.363),(.46,2.03,.363)],.024,'siyah',10); a(tube,[(-.455,2.123,-.64),(.455,2.123,-.64)],.024,'siyah',10); a(tube,[(-.455,2.118,.215),(.455,2.118,.215)],.022,'siyah',10)
for i in range(6): a(rbox,(-.325+i*.13,2.124,-.21),(.026,.018,.86),.005,'siyah')
a(tube,[(-.49,1.12,-1.005),(.49,1.12,-1.005)],.018,'siyah',8)
a(rbox,(0,2.142,-.56),(.13,.02,.13),.006,'siyah'); a(lathe,[(.055,0),(.060,.010),(.060,.030),(.050,.034)],'siyah',Matrix.Translation(Vector((0,2.150,-.56)))@UST,20)
a(rbox,(-.24,2.06,-.72),(.10,.07,.06),.012,'plast'); a(rbox,(-.24,2.06,-.752),(.07,.045,.006),.002,'petek')
a(tube,kose([(.462,2.02,.36),(.54,2.0,.38),(.60,1.86,.36)],.04),.008,'siyah',7); a(lathe,[(0,-.012),(.055,-.010),(.066,0),(.068,.010),(.062,.012)],'plast',Matrix.Translation(Vector((.60,1.81,.36)))@ARK@Matrix.Rotation(-.18,4,'Y'),22); a(lathe,[(0,.0125),(.062,.0115)],'ayna',Matrix.Translation(Vector((.60,1.81,.36)))@ARK@Matrix.Rotation(-.18,4,'Y'),22)
a(tube,kose([(.468,1.25,.535),(.53,1.28,.50),(.522,1.66,.405),(.464,1.70,.42)],.05),.012,'sari',8)
# ======== DIŞ DİREK (yerel: 0,.3,1.1) ========
def C(x0,x1,z,t,ic): return [(x1,-z),(x1,z),(x0,z),(x0,z-t),(x1-t,z-t),(x1-t,-z+t),(x0,-z+t),(x0,-z)] if ic else [(x0,-z),(x0,z),(x1,z),(x1,z-t),(x0+t,z-t),(x0+t,-z+t),(x1,-z+t),(x1,-z)]
g='m'; prizma(C(.282,.356,.066,.014,1),-.17,1.86,.003,'siyah',yon='y',g=g,seg=1); rbox((.305,.02,-.02),(.10,.18,.20),.012,'siyah',g=g); lathe([(.05,-.05),(.075,-.05),(.075,.05),(.05,.05)],'siyah',Matrix.Translation(Vector((.32,.06,-.35)))@SAG,16,g=g); prizma([(-.06,-.06),(-.06,.12),(-.34,.14),(-.40,.06),(-.34,0)],.285,.325,.006,'siyah',g=g)
lathe([(0,0),(.034,0),(.034,1.46),(.038,1.46),(.038,1.51),(.022,1.515)],'siyah',Matrix.Translation(Vector((.312,-.06,-.106)))@UST,14,g=g); lathe([(.021,1.51),(.021,1.79),(0,1.79)],'krom',Matrix.Translation(Vector((.312,-.06,-.106)))@UST,12,g=g); rbox((.300,1.745,-.100),(.07,.035,.09),.006,'siyah',g=g)
rbox((.30,.53,-.09),(.075,.09,.05),.008,'siyah',g=g); tube(cr([(.312,.0,-.14),(.27,-.02,-.17),(.18,.1,-.13),(.17,.5,-.10),(.17,1.2,-.10),(.16,1.6,-.09)],20),.009,'kaucuk',7,g=g)
rbox((.357,1.15,0),(.003,.24,.05),.001,'sari',g=g)
def m(fn,*q,g='m',**k): return fn(*q,g=g,asim=True,**k)
m(rbox,(0,-.10,-.02),(.64,.13,.10),.012,'siyah'); m(rbox,(0,1.80,-.085),(.70,.10,.030),.008,'siyah'); m(rbox,(0,.86,-.085),(.70,.08,.026),.006,'siyah'); m(rbox,(0,.10,-.075),(.62,.06,.026),.006,'siyah')
yazi('DİKKAT',Matrix.Translation(Vector((0,1.80,-.1010)))@ARK,.05,'sari','m')
# ======== İÇ RAY ========
g='i'; prizma(C(.196,.266,.048,.012,0),-.15,1.84,.003,'sasi',yon='y',g=g,seg=1); lathe([(0,-.020),(.050,-.020),(.050,-.014),(.040,-.010),(.040,.010),(.050,.014),(.050,.020),(0,.020)],'celik',Matrix.Translation(Vector((.150,1.735,.012)))@SAG,20,g=g); lathe([(0,-.012),(.030,-.012),(.030,.012),(0,.012)],'galv',Matrix.Translation(Vector((.272,-.09,0)))@SAG,14,g=g)
m(rbox,(0,1.800,-.030),(.53,.07,.030),.008,'sasi',g='i'); m(rbox,(0,1.735,.012),(.40,.030,.030),.006,'sasi',g='i'); m(rbox,(0,-.12,-.030),(.52,.05,.030),.006,'sasi',g='i')
# ======== ÇATAL TAŞIYICI (yerel: 0,-.25,.09 direkte) ========
g='c'
rbox((.150,.26,-.065),(.026,.42,.10),.006,'siyah',g=g); [lathe([(0,-.022),(.034,-.022),(.036,-.018),(.036,.018),(.034,.022),(0,.022)],'celik',Matrix.Translation(Vector((.176,y,-.09)))@SAG,16,g=g) for y in(.12,.42)]
KA_=[(.030,.0),(1.135,.0),(1.150,.008),(1.135,.016),(.60,.040),(.125,.045),(.098,.052),(.084,.070),(.080,.10),(.080,.565),(.038,.565),(.038,.05),(.040,.02)]; prizma(KA_,.185,.295,.004,'catal',g=g,seg=2,w=1.1)
rbox((.24,.578,.040),(.112,.030,.085),.005,'catal',g=g); lathe([(0,.026),(.008,.026),(.010,.022),(.010,0)],'galv',Matrix.Translation(Vector((.24,.592,.045)))@UST,10,g=g); rbox((.24,.085,.020),(.112,.030,.040),.004,'catal',g=g)
for x in(.10,.23,.36): rbox((x,.82,.005),(.026,.52,.022),.004,'siyah',g=g)
rbox((.476,.80,.005),(.036,.62,.036),.006,'siyah',g=g)
def c(fn,*q,**k): return fn(*q,g='c',asim=True,**k)
c(prizma,[(-.012,.045),(-.012,.135),(.036,.125),(.036,.045)],-.495,.495,.004,'siyah'); c(prizma,[(-.012,.43),(-.012,.52),(.036,.52),(.036,.43)],-.495,.495,.004,'siyah'); [c(prizma,[(x,.522),(x,.532),(x,.532)],0,0,0,'siyah') for x in()]
c(rbox,(0,1.095,.005),(.99,.040,.036),.006,'siyah'); c(rbox,(0,.575,.005),(.98,.026,.026),.004,'siyah')
# ======== DİREKSİYON (yerel: göbek 0,0,0; eksen y) ========
def s(fn,*q,**k): return fn(*q,g='d',asim=True,**k)
R=.176; s(tube,[(math.cos(i/36*math.tau)*R,0,math.sin(i/36*math.tau)*R) for i in range(36)],.0145,'koltuk',10,closed=True)
for t in(90,210,330): u=math.radians(t); d=Vector((math.cos(u),0,math.sin(u))); s(tube,[d*.03+Vector((0,-.012,0)),d*.10+Vector((0,-.012,0)),d*R],.010,'siyah',8)
s(lathe,[(0,.014),(.034,.012),(.042,.004),(.044,-.018),(.026,-.03),(0,-.03)],'plast',UST,20); s(lathe,[(0,.052),(.016,.050),(.021,.042),(.020,.030),(.012,.022),(.010,.0)],'siyah',Matrix.Translation(Vector((-R*.94,.006,-.03)))@UST,16)
# ======== KUMANDA KOLU (yerel: taban 0,0,0) ========
g='k'; s0=dict(g='k',asim=True); lathe([(.0055,0),(.0050,.135),(.0060,.140)],'krom',UST,10,**s0); lathe([(0,.186),(.012,.184),(.0185,.176),(.021,.163),(.019,.150),(.010,.138),(0,.138)],'siyah',UST,16,**s0)
# ======== ZİNCİR (birim uzunluk, y 0..1) ========
for i in range(26): rbox((0,(i+.5)/26,0),(.026 if i%2 else .020,.044,.0075),.002,'celik',seg=1,g='z',asim=True,w=.8)
# ======== LAMBALAR ========
def lamba(n,c_,d,r=.012,F=None,**k): rbox(c_,d,r,'lam',seg=3,g=n,F=F,**k)
lathe([(0,.034),(.030,.031),(.050,.022),(.050,.016)],'lam',Matrix.Translation(Vector((.40,1.965,.415))),24,g='l_far')
lamba('l_fren',(0,.085,-.030),(.058,.075,.016),.006,F=AF); lamba('l_sig',(0,0,-.030),(.058,.075,.016),.006,F=AF); lamba('l_geri',(0,-.085,-.030),(.058,.075,.016),.006,F=AF); lamba('l_sig',(.40,1.868,.432),(.10,.030,.014),.005); rbox((.40,1.868,.418),(.115,.042,.03),.007,'plast',g='g')
lathe([(0,.098),(.022,.094),(.038,.080),(.045,.060),(.047,.030),(.047,.0)],'lam',Matrix.Translation(Vector((0,2.180,-.56)))@UST,20,g='lt_tepe',asim=True)
# ======== birleştir, pişir ========
AD=dict(g='fg',m='fm',i='fi',c='fc',d='fd',k='fk',z='fz'); AN=[o for o in OB if o['g'] in AD]; LM={}
for o in OB:
    if o['g'][0]=='l': LM.setdefault(o['g'],[]).append(o)
tri=lambda L:sum(len(p.vertices)-2 for o in L for p in o.data.polygons); print('ucgen',tri(AN))
YER=dict(m=(0,.3,1.1),i=(0,.3,1.1),c=(0,.05,1.19),d=T0,k=(-.33,1.08,.12),z=(.15,.55,1.115))      # pişirirken gerçek yerinde dursun (kapanma ışığı için)
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.use_denoising=False; sc.cycles.diffuse_bounces=3; w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background'].inputs; bg[0].default_value=(1,1,1,1); bg[1].default_value=1
def kopya(o,M,n):
    q=o.copy(); q.data=o.data.copy(); q.name=n; sc.collection.objects.link(q); q.data.transform(M)
    if M.determinant()<0: q.data.flip_normals()
    return q
AYNA=Matrix.Scale(-1,4,(1,0,0))
for o in OB:
    if o['g'] in YER:
        M=Matrix.Translation(G(YER[o['g']]))
        if o['g']=='d': M=M@Matrix.Rotation(-.62,4,'X')
        if o['g']=='z': M=M@Matrix.Scale(1.4,4,(0,0,1))
        o['M']=1; o.matrix_world=M
bpy.context.view_layer.update()
bpy.ops.mesh.primitive_plane_add(size=60,location=(0,0,0)); zem=bpy.context.object; zm=bpy.data.materials.new('zem'); zm.use_nodes=True; zm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.16,.14,.12,1); zem.data.materials.append(zm)
def aynala(o,n): q=kopya(o,I4,n); q.matrix_world=AYNA@o.matrix_world; q.data.flip_normals() if 0 else None; return q
if RES<=64:
    for o in list(OB):
        if not o['asim'] : aynala(o,'k')
    for z,r,x,e in((.75,.36,.5,.25),(-.85,.28,.48,.19)):
        for q in(-1,1): lathe([(r*.55,-e/2),(r*.94,-e/2),(r,-e/2+.03),(r,e/2-.03),(r*.94,e/2),(r*.55,e/2)],'kaucuk',fr((q*x,r,z),(0,PI/2,0)),36); lathe([(r*.56,.10),(r*.5,.04),(r*.3,.02),(r*.2,.06),(0,.06)],'yazi',fr((q*x,r,z),(0,q*PI/2,0)),28)
    bg[0].default_value=(.75,.8,.88,1); bg[1].default_value=.8; l=bpy.data.lights.new('s','SUN'); l.energy=3.2; l.angle=.05; lo=bpy.data.objects.new('s',l); lo.rotation_euler=(.8,.25,.7); sc.collection.objects.link(lo); sc.cycles.samples=24; sc.cycles.use_denoising=True
    try: sc.cycles.denoiser='OPENIMAGEDENOISE'
    except Exception: sc.cycles.use_denoising=False
    sc.view_settings.view_transform='AgX'; sc.render.resolution_x,sc.render.resolution_y=900,700; KM=[((3.4,2.2,4.2),(0,1.0,.1),45),((-2.6,2.3,-4.2),(0,1.05,-.2),45),((3.8,1.5,-.4),(0,1.05,-.1),42),((0.15,2.0,-1.7),(-.05,1.0,.4),24),((.9,1.4,3.4),(0,.9,1.1),42)]
    for i in[int(q) for q in os.environ.get('KAM','01234')]:
        p,h,L=KM[i]; cc=bpy.data.cameras.new('c'); cc.lens=L; o=bpy.data.objects.new('c',cc); sc.collection.objects.link(o); o.location=G(p); o.rotation_euler=(G(h)-G(p)).to_track_quat('-Z','Y').to_euler(); sc.camera=o; sc.render.filepath=f'{O}/on{i}.png'; bpy.ops.render.render(write_still=True)
    sys.exit()
uvle(AN); GR=[]
for k,n in AD.items():
    for a_ in(0,1):
        L=[o for o in AN if o['g']==k and o['asim']==a_]
        if L: GR.append((L,n+('_a' if a_ else '_s')))
BK=[birles(*q) for q in GR]; paketle(BK); KS=[aynala(o,'k'+o.name) for o in BK if o.name.endswith('_s')]
def img(n,nc,s=RES,fl=False):
    I=bpy.data.images.new(n,s,s,float_buffer=fl)
    if not fl: I.colorspace_settings.name='Non-Color' if nc else 'sRGB'
    for M in MT.values(): t=M.node_tree.nodes; q=t.get('bk') or t.new('ShaderNodeTexImage'); q.name='bk'; q.image=I; [setattr(x,'select',False) for x in t]; q.select=True; t.active=q
    return I
def kay(I,n,f='PNG'): I.filepath_raw=O+'/'+n; I.file_format=f; I.save()
for M in MT.values(): M.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=0
sc.render.bake.margin=5; sc.render.bake.use_clear=False; sel(BK)
I=img('n',True); sc.cycles.samples=8; bpy.ops.object.bake(type='NORMAL'); kay(I,'forklift_n.png')
I=img('a',False); sc.cycles.samples=12; bpy.ops.object.bake(type='DIFFUSE',pass_filter={'COLOR'}); kay(I,'forklift_a.png')
I=img('r',True); sv={}
for n,M in MT.items(): t=M.node_tree; ot=t.nodes['Material Output']; sv[n]=ot.inputs[0].links[0].from_socket; t.links.new(t.nodes['rm'].outputs[0],ot.inputs[0])
sc.cycles.samples=8; bpy.ops.object.bake(type='EMIT'); kay(I,'forklift_r.png')
for n,M in MT.items(): t=M.node_tree; t.links.new(sv[n],t.nodes['Material Output'].inputs[0])
I=img('l',True,RES//2,True); sc.cycles.samples=SPP; bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'}); kay(I,'forklift_l.exr','OPEN_EXR')
LL=[birles([kopya(o,Matrix.Scale(q,4,(1,0,0)),n+t+str(i)) for i,o in enumerate(L)],n+t) for n,L in LM.items() for q,t in(((1,'L'),(-1,'R')) if n[1]=='_' else ((1,'L'),))]; M=bpy.data.materials.new('ck')
for o in BK+LL: o.matrix_world=I4; o.data.materials.clear(); o.data.materials.append(M); [setattr(p,'material_index',0) for p in o.data.polygons]
bpy.context.view_layer.update(); sel(BK+LL); bpy.ops.export_scene.gltf(filepath=O+'/forklift.glb',export_format='GLB',use_selection=True,export_yup=True,export_animations=False,export_tangents=False); print('BITTI',{o.name:tri([o]) for o in BK+LL})
