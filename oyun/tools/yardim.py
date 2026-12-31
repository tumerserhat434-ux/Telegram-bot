# Yol yardım aracı: 4x4 şasi + dolaplı servis kasası + arkada kurtarma bomu + dolaptaki malzemeler (kabin: assets/tir/sarp)
# kullanım: python yardim.py <doku kökü> <çıktı> [çözünürlük] [örnek]      (çözünürlük <=64: yalnız önizleme)
# köken: aracın kökü (yer y=0, z ön). parçalar: kasa, pj0..pj3 (panjur, köken üst kenarı), bom (köken menteşe), kanca (köken halka), e_* (elde taşınan malzemeler), lambalar l_*
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from parca import *
import malz; from malz import mat,eski
A,O=sys.argv[1:3]; RES=int(sys.argv[3]) if len(sys.argv)>3 else 2048; SPP=int(sys.argv[4]) if len(sys.argv)>4 else 64; malz.kok(A); os.makedirs(O,exist_ok=True)
eski('beyaz','bdb8a8',.58,dok=1.1,akin=1.,cam=1.); eski('turuncu','b4511a',.58,dok=1.1,cam=1.); eski('koyu','3a3f40',.60,sol=.8,astar='5a4a40'); eski('sasi','2a2c2c',.66,dok=1.1,sol=.4); eski('siyah','1f2020',.58,dok=.6,akin=.4,sol=.5); eski('sari','b08a22',.6,dok=1.2); eski('kirmizi','8a261b',.58,dok=1.1); eski('yesil','4b5a37',.62,dok=1.); eski('mavi','2c4a66',.6,dok=1.)
eski('alu','8f9391',.48,dok=.3,akin=.5,cam=.9,metal=.65,astar='7d7a70',ezik=.8); eski('baklava','666a69',.5,dok=.5,akin=.3,cam=1.,metal=.5,tex='metal_plate',ts=.9,ton=1.0,ezik=.5); eski('ic','6d7068',.7,dok=.6,akin=.4,cam=.35,sol=.2)
mat('celik','7c8184',.40,.8,pas=.6,kir_=.8); mat('galv','80858a',.38,.8,pas=.6,kir_=.8); mat('krom','b9bcbd',.2,.95,pas=.25,kir_=.5); mat('ip','4d4a45',.6,.6,pas=.8,kir_=1.); mat('halat','8a7a55',.95,0,pas=0,kir_=1.); mat('plast','1c1d1e',.7,0,pas=0,kir_=.9); mat('hortum','161616',.78,0,pas=0,kir_=.9); mat('yazik','1b1b1a',.6,0,pas=.3,kir_=.8); mat('yazi','d0cab8',.6,0,pas=.4,kir_=.7); mat('lastik','171614',.88,0,pas=0,kir_=1.3); mat('lam','e8e4d8',.2,0,pas=0,kir_=.1); mat('kirm_k','8a1f17',.7,0,pas=0,kir_=.7); mat('tahta','8a6a45',.9,0,pas=0,kir_=1.,tex='old_planks_02',ts=1.2,ton=1.4); mat('kopuk','c8622a',.8,0,pas=0,kir_=.8)
SG=lambda s:SAG if s>0 else RY(-PI/2)
def vida(L,F,r=.011,m='celik'): [civ(p,F,r,m,.009) for p in L]
def reflektor(F,w,h,n,a='kirmizi',b='yazi'):    # eğik şeritli ikaz bandı
    d=w/n
    for i in range(n): q=-w/2+i*d; prizma([(q,-h/2),(q+d*.98,-h/2),(q+d*.98,h/2),(q,h/2)],0,.003,0,a if i%2 else b,F=F,yon='z')
ZR=-1.75; ZF=2.745; Z0,Z1=-3.05,1.36     # dingiller, kasa arkası/önü
D['g']='kasa'
# ---- şasi
for s in(-1,1): prizma([(-3.25,.80),(3.75,.80),(3.75,1.04),(-3.25,1.04)],s*.40-.045,s*.40+.045,.010,'sasi'); [vida([(s*.448,.92,-2.9+i*.55)],SG(s),.012) for i in range(12)]
for z in(-3.2,-2.4,-1.1,-.2,.8,1.9,3.4): kut((0,.93,z),(.74,.18,.10),.012,'sasi')
for z,on in((ZR,0),(ZF,1)):
    boru([(-.98,.52,z),(.98,.52,z)],.065,'sasi',12); tor([(0,-.15),(.11,-.14),(.18,-.06),(.18,.06),(.11,.14),(0,.15)],'sasi',T(.12 if on else 0,.52,z),20); boru([(0.12 if on else 0,.56,z-.15*(1 if on else -1)),(0,.74,.6)],.04,'siyah',10)
    for s in(-1,1):
        [prizma([(z-.62+i*.07,.665+i*.022),(z+.62-i*.07,.665+i*.022),(z+.62-i*.07,.683+i*.022),(z-.62+i*.07,.683+i*.022)],s*.46-.035,s*.46+.035,.003,'koyu') for i in range(6)]
        kut((s*.46,.60,z),(.10,.10,.14),.01,'koyu'); [boru([(s*.46+q,.54,z+w),(s*.46+q,.82,z+w)],.009,'celik',6) for q in(-.05,.05) for w in(-.05,.05)]; boru([(s*.36,1.0,z+.30),(s*.42,.56,z+.10)],.030,'siyah',10)
kut((0,.76,.60),(.42,.30,.42),.04,'koyu')          # aktarma kutusu
# yakıt deposu, akü kutusu, hava tüpleri
tor([(0,-.50),(.23,-.50),(.27,-.47),(.27,.47),(.23,.50),(0,.50)],'alu',T(-.86,.72,.62),30); [tor([(.272,-.022),(.281,-.022),(.281,.022),(.272,.022)],'siyah',T(-.86,.72,.62+q),30) for q in(-.3,.3)]; tor([(0,.05),(.055,.045),(.062,0)],'siyah',T(-.90,.985,.90)@UST,16)
prizma(yuv([(.34,.50),(1.10,.50),(1.10,.96),(.34,.96)],.03),.62,1.12,.014,'koyu'); kut((1.126,.73,.72),(.012,.34,.60),.004,'siyah'); kut((1.136,.88,.72),(.012,.03,.12),.003,'celik'); prizma([(.72,.62),(.80,.62),(.76,.72),(.80,.72),(.72,.84),(.74,.74),(.70,.74)],1.133,1.137,0,'sari')
for y in(.62,.80): tor([(0,-.30),(.075,-.30),(.09,-.27),(.09,.27),(.075,.30),(0,.30)],'koyu',T(-.80,y,-.42),16)
# çamurluklar ve paçalıklar
for s in(-1,1):
    P=[(ZR+math.cos(a)*.70,.52+math.sin(a)*.66) for a in [math.radians(12+156*i/14) for i in range(15)]]; Q=[(ZR+math.cos(a)*.725,.52+math.sin(a)*.685) for a in [math.radians(12+156*i/14) for i in range(15)]][::-1]
    prizma(P+Q,s*.93-.30,s*.93+.30,.004,'siyah',seg=1); kut((s*.93,.50,ZR-.74),(.56,.52,.012),.004,'hortum'); kut((s*.93,.40,ZR-.748),(.30,.10,.006),.002,'yazi')
# ---- kasa tabanı, dolap gövdeleri
kut((0,1.10,(Z0+Z1)/2),(2.42,.09,Z1-Z0),.012,'koyu'); kut((0,1.150,(Z0+Z1)/2),(1.18,.012,Z1-Z0-.04),.003,'baklava')
KY0,KY1=1.14,2.52; KX=1.21; KD=.60       # dolap alt/üst, dış yüz, derinlik
BL=[(1.30,-.02),(-.10,-1.42)]            # panjurlu gözler (z aralığı)
for s in(-1,1):
    x=lambda q:s*q
    prizma([(Z0+.02,KY1-.03),(Z1-.02,KY1-.03),(Z1-.02,KY1),(Z0+.02,KY1)],*sorted((x(KX-KD),x(KX))),.006,'beyaz'); kut((x(KX-KD+.012),(KY0+KY1)/2,(Z0+Z1)/2),(.024,KY1-KY0,Z1-Z0-.06),.004,'beyaz')
    for z in(Z1-.025,-.06,-1.46,Z0+.035): kut((x(KX-KD/2),(KY0+KY1)/2,z),(KD,KY1-KY0,.035 if z in(-.06,-1.46) else .03),.004,'beyaz')
    for a,b in BL:                         # göz çerçevesi + iç yüz + raflar
        zc=(a+b)/2; w=a-b
        for y,h in((KY0+.03,.06),(KY1-.09,.13)): kut((x(KX-.012),y,zc),(.030,h,w),.004,'beyaz')
        for z in(a-.025,b+.025): kut((x(KX-.006),(KY0+KY1)/2,z),(.030,KY1-KY0,.05),.004,'alu')
        kut((x(KX-KD+.05),1.80,zc),(.02,1.2,w-.06),.002,'ic'); kut((x(KX-KD/2-.02),KY0+.02,zc),(KD-.10,.02,w-.08),.002,'baklava')
        for y in(1.60,2.02): kut((x(KX-KD/2-.02),y,zc),(KD-.12,.022,w-.06),.004,'ic'); kut((x(KX-.045),y+.02,zc),(.016,.055,w-.06),.004,'alu')
    # arka sabit göz: kapaklı dolap
    z0,z1=-1.50,Z0+.05; zc=(z0+z1)/2; w=z0-z1; prizma(yuv([(z1+.02,1.46),(z0-.02,1.46),(z0-.02,KY1-.05),(z1+.02,KY1-.05)],.03),*sorted((x(KX-.03),x(KX+.004))),.006,'beyaz'); prizma(yuv([(z1+.05,1.52),(z0-.05,1.52),(z0-.05,KY1-.10),(z1+.05,KY1-.10)],.03),*sorted((x(KX),x(KX+.014))),.004,'turuncu')
    kut((x(KX+.02),1.95,z1+.12),(.02,.05,.16),.006,'krom'); [tor([(0,-.05),(.014,-.05),(.014,.05),(0,.05)],'celik',T(x(KX+.016),y,z0-.03)@UST,10) for y in(1.66,2.30)]; kut((x(KX-.02),1.30,zc),(.03,.30,w),.006,'beyaz')
    # yan ikaz bandı ve yazı
    F=T(x(KX+.006),1.30,zc)@SG(s); reflektor(F,w-.06,.13,14)
    kut((x(KX-.012),1.145,(Z0+Z1)/2),(.034,.03,Z1-Z0),.004,'siyah')
    F=T(x(KX+.020),2.13,zc)@SG(s); yazi('YOL',F@T(0,.10,0),.24,'yazi',.004); yazi('YARDIM',F@T(0,-.14,0),.24,'yazi',.004)
    # üst korkuluk + merdiven, projektör
    boru(kose([(x(1.14),KY1,Z1-.10),(x(1.14),KY1+.18,Z1-.10),(x(1.14),KY1+.18,Z0+.75),(x(1.14),KY1,Z0+.75)],.06),.017,'siyah',10); [boru([(x(1.14),KY1,z),(x(1.14),KY1+.18,z)],.013,'siyah',8) for z in(.30,-.70,-1.50)]
    for z in(.95,-1.95): kut((x(1.17),KY1+.07,z),(.08,.11,.20),.012,'plast'); kut((x(1.17),KY1+.0,z),(.03,.05,.05),.004,'koyu')
# arka yüz bantları
for s in(-1,1): reflektor(T(s*.91,1.85,Z0+.018)@ARK,.54,1.20,5); kut((s*.91,1.30,Z0+.015),(.56,.16,.012),.004,'siyah')
# kasa üstü: katlanmış köprü tahtaları, brandaya sarılı yük, uzun kazma kürek
for i in range(3): kut((-.90+i*.02,KY1+.035+i*.055,-.25),(.36,.045,2.1),.006,'tahta')
for z in(.45,-.95): prizma([(-.02,-.02),(.02,-.02),(.02,.20),(-.02,.20)],-1.12,-.68,.004,'siyah',F=T(0,KY1+.02,z)) if 0 else kut((-.89,KY1+.10,z),(.42,.20,.03),.008,'siyah')
for q,(x0,m) in enumerate(((.80,'tahta'),(.92,'tahta'))): boru([(x0,KY1+.05,.95),(x0,KY1+.05,-.55)],.018,m,8)
kut((.80,KY1+.055,-.75),(.24,.012,.34),.004,'celik'); boru(cr([(.62,KY1+.07,-.62),(.90,KY1+.05,-.56),(1.20,KY1+.07,-.64)],8),.016,'koyu',8)
# orta koridor: jeneratör, iki yedek teker (dik), halat makarası, trafik konileri
for z in(.95,.68):
    F=T(0,1.55,z)@I4; tor([(.21,-.10),(.34,-.115),(.385,-.09),(.395,-.03),(.395,.03),(.385,.09),(.34,.115),(.21,.10)],'lastik',F,30); tor([(.05,-.05),(.21,-.06),(.21,.06),(.05,.05)],'koyu',F,22); [kut((math.cos(t)*.395,1.55+math.sin(t)*.395,z),(.03,.03,.17),.004,'lastik') for t in [i/16*math.tau for i in range(16)]] if 0 else None
kut((0,1.55,1.13),(.10,.80,.03),.004,'koyu'); boru([(-.02,1.55,1.13),(-.02,1.55,.50)],.018,'celik',8)
g0=-.02
boru(kose([(-.30,1.17,g0+.28),(-.30,1.62,g0+.28),(.30,1.62,g0+.28),(.30,1.17,g0+.28)],.06),.017,'sari',10); boru(kose([(-.30,1.17,g0-.28),(-.30,1.62,g0-.28),(.30,1.62,g0-.28),(.30,1.17,g0-.28)],.06),.017,'sari',10); [boru([(x,1.62,g0-.28),(x,1.62,g0+.28)],.015,'sari',8) for x in(-.24,.24)]
kut((.02,1.36,g0),(.40,.30,.46),.03,'koyu'); kut((-.02,1.555,g0),(.44,.10,.40),.03,'kirmizi'); tor([(0,0),(.11,0),(.12,.02),(.12,.05),(0,.05)],'plast',T(.0,1.36,g0+.23),20); kut((.225,1.36,g0),(.02,.20,.30),.004,'plast')
for i in range(3):
    y=1.17+i*.075; tor([(.165,0),(.165,.018),(.12,.022),(.035,.46),(.022,.47),(.0,.47)],'kopuk',T(.20,y,-.62)@UST,20) if 1 else None
tor([(.073,.0),(.092,.0),(.075,.10),(.058,.10)],'yazi',T(.20,1.17+.15+.20,-.62)@UST,20); kut((.20,1.165,-.62),(.36,.022,.36),.006,'plast')
P=[(-.24+math.cos(a)*(.17+.028*(k//40)),1.19+.03*((k%40)/40),-.62+math.sin(a)*(.17+.028*(k//40))) for k,a in [(k,k/20*math.tau) for k in range(0,160)]] if 0 else None
for r in range(4): boru([(-.24+math.cos(t)*.16,1.185+r*.034,-.62+math.sin(t)*.16) for t in [k/22*math.tau for k in range(23)]],.017,'halat',7)
for r in range(3): boru([(-.24+math.cos(t)*.125,1.19+r*.034,-.62+math.sin(t)*.125) for t in [k/22*math.tau for k in range(23)]],.017,'halat',7)
# dolap içleri: iki yanda raflara dizilmiş takım (elde taşınanlar ayrıca üretilir)
def bidon(c,m='kirmizi',a=0,s=1.):          # yakıt bidonu; köken taban ortası
    F=T(*c)@RY(a)@Matrix.Scale(s,4); prizma(yuv([(-.165,0),(.165,0),(.165,.36),(.09,.45),(-.12,.45),(-.165,.40)],.03),-.08,.08,.020,m,F=F@RY(PI/2)@RY(-PI/2) if 0 else F@SAG,yon='z',seg=2)
    for q in(-1,1): sac([[(-.11,.05),(.11,.05),(.11,.34),(-.11,.34)],[(-.09,.07),(-.09,.32),(.09,.32),(.09,.07)]],.006,m,F@T(q*.083,0,0)@SAG)
    [boru(kose([(q,.44,-.09),(q,.50,-.06),(q,.50,.07),(q,.44,.09)],.03),.010,m,7) if 0 else boru([F@Vector(p) for p in kose([(q,.435,.07),(q,.495,.05),(q,.495,-.07),(q,.44,-.09)],.03)],.010,m,7) for q in(-.05,0,.05)]; tor([(0,0),(.036,0),(.036,.05),(.028,.06),(0,.06)],'siyah',F@T(0,.40,.135)@RX(-PI/2+.7),14)
def takim(c,m='kirmizi',a=0): F=T(*c)@RY(a); kut((0,.10,0),(.22,.19,.44),.012,m,F=F); kut((0,.205,0),(.225,.03,.445),.008,'siyah',F=F); boru([F@Vector(p) for p in kose([(0,.21,-.10),(0,.27,-.09),(0,.27,.09),(0,.21,.10)],.03)],.010,'celik',7); [kut((.112,.15,q),(.012,.05,.04),.003,'celik',F=F) for q in(-.14,.14)]
def yangin(c,a=0): F=T(*c)@RY(a); tor([(0,.0),(.075,0),(.08,.01),(.08,.34),(.06,.41),(.03,.44),(.028,.48),(0,.48)],'kirmizi',F@UST,18); kut((0,.50,.03),(.03,.03,.14),.005,'siyah',F=F); boru([F@Vector(p) for p in cr([(0,.46,.03),(.05,.44,.08),(.10,.32,.05),(.095,.14,.02)],10)],.011,'hortum',7); kut((0,.20,.079),(.09,.12,.004),.001,'yazi',F=F)
for s in(-1,1):
    X=lambda q:s*(KX-KD/2+q)
    # ön göz
    bidon((X(.02),KY0+.03,1.08),'kirmizi',PI/2); bidon((X(.02),KY0+.03,.86),'yesil',PI/2) if s>0 else yangin((X(.05),KY0+.03,.80)); takim((X(.02),KY0+.03,.38),'mavi' if s>0 else 'kirmizi')
    for q in range(5): kut((X(-.10+q*.055),1.72,1.02),(.045,.20,.26),.006,'siyah' if q%2 else 'sari') if s<0 else None
    if s>0:
        for r in range(4): boru([(X(.0)+math.cos(t)*.15,1.635+r*.034,.95+math.sin(t)*.19) for t in [k/22*math.tau for k in range(23)]],.017,'halat',7)
        [boru(cr([(X(.10)+.02*j,1.63,.62-.02*j),(X(.13),1.66+.02*j,.40),(X(.05),1.68,.20+.03*j),(X(-.06),1.66,.38),(X(.0),1.70,.58)],22),.013,'kirm_k' if j else 'plast',7) for j in(0,1)]
    else: takim((X(.02),1.62,.40),'sari'); boru([(X(.10),1.64,.66),(X(.10),1.98,.66)],.02,'celik',8)
    for q in range(3): kut((X(.0),2.10+.0*q,1.05-q*.34),(.34,.16,.26),.012,['ic','mavi','yesil'][q]); kut((X(.175),2.14,1.05-q*.34),(.006,.06,.14),.002,'yazi')
    # arka göz: kriko, zincir, takozlar, lamba, kablo
    for q in range(2): prizma([(-.14,0),(.14,0),(.14,.04),(-.06,.17),(-.14,.17)],X(-.14+q*.18),X(-.02+q*.18),.008,'sari',F=T(0,KY0+.03,-.32-q*.05))
    kut((X(.0),KY0+.12,-1.06),(.30,.10,.50),.012,'kirmizi'); boru([(X(0),KY0+.17,-.86),(X(.02),KY0+.36,-.62)],.022,'kirmizi',10); tor([(0,0),(.06,0),(.06,.05),(0,.05)],'koyu',T(X(0),KY0+.17,-1.18)@UST,16); [tor([(0,-.02),(.05,-.02),(.05,.02),(0,.02)],'plast',T(X(q),KY0+.06,z)@SAG,14) for q in(-.15,.15) for z in(-.86,-1.27)]
    for i in range(9): tor([(.026,-.007),(.040,-.007),(.040,.007),(.026,.007)],'celik',T(X(-.08+.03*(i%4)),1.64+.018*(i//4),-.34-.035*i)@RX(.5+i*.9),10)
    takim((X(.02),1.62,-1.05),'koyu'); kut((X(0),2.13,-.40),(.30,.20,.36),.02,'turuncu'); kut((X(.0),2.11,-.98),(.32,.17,.44),.012,'ic'); kut((X(.165),2.12,-.98),(.006,.07,.22),.002,'yazi')
# ---- arka tampon, çeki demiri, kumanda kutusu, basamak
kut((0,.74,-3.30),(2.36,.20,.14),.02,'siyah'); reflektor(T(-.80,.74,-3.372)@ARK,.70,.14,6); reflektor(T(.80,.74,-3.372)@ARK,.70,.14,6)
kut((0,.74,-3.40),(.20,.22,.12),.02,'koyu'); tor([(.030,-.02),(.062,-.02),(.062,.02),(.030,.02)],'celik',T(0,.74,-3.50)@UST,18); [boru([(s*.42,.80,-3.30),(s*.42,1.05,-3.10)],.03,'sasi',8) for s in(-1,1)]
for s in(-1,1): Q=[(s*.40+math.sin(t)*.055,.66-math.cos(t)*.055,-3.41) for t in [(-1+i/8)*PI/2*1.2 for i in range(17)]]; boru(cr([(s*.40-.055,.72,-3.41)]+Q+[(s*.40+.055,.72,-3.41)],24),.016,'kirmizi',8); kut((s*.40,.72,-3.38),(.05,.08,.10),.008,'koyu')
kut((1.02,1.26,Z0-.05),(.22,.28,.12),.012,'koyu'); [boru([(.95+i*.05,1.36,Z0-.08),(.95+i*.05,1.46,Z0-.10)],.007,'celik',6) for i in range(4)]; [tor([(0,0),(.014,.0),(.016,.012),(.010,.022),(0,.024)],'kirmizi' if i%2 else 'siyah',T(.95+i*.05,1.46,Z0-.10)@UST,10) for i in range(4)]
kut((0,.52,-3.36),(.90,.03,.18),.006,'baklava'); [boru([(s*.38,.52,-3.34),(s*.38,.68,-3.30)],.014,'siyah',8) for s in(-1,1)]
# bom taşıyıcısı (A ayak) + çift tamburlu vinç
for s in(-1,1): prizma([(-3.02,1.15),(-2.10,1.15),(-2.42,2.10),(-2.62,2.10)],s*.34-.02,s*.34+.02,.006,'turuncu'); prizma(yuv([(-2.90,1.21),(-2.28,1.21),(-2.48,1.75),(-2.64,1.75)],.03),s*.362-.004,s*.362+.004,.002,'koyu')
kut((0,1.19,-2.55),(.74,.05,.96),.008,'koyu'); pim(-.40,.40,2.02,-2.52,.045); [vida([(s*.36,2.02+math.sin(t)*.07,-2.52+math.cos(t)*.07) for t in [i/4*math.tau for i in range(4)]],SG(s),.010) for s in(-1,1)]
F=T(0,1.40,-1.95)@SAG
for s in(-1,1): tor([(.04,s*.24-.008),(.155,s*.24-.008),(.158,s*.24),(.155,s*.24+.008),(.04,s*.24+.008)],'koyu',F,28)
P=[];n=18
for i in range(n*16+1): a=i/16*math.tau; P.append((-.215+.43*i/(n*16),1.40+math.cos(a)*.10,-1.95+math.sin(a)*.10))
boru(P,.0125,'ip',5); tor([(0,-.24),(.075,-.24),(.075,.24),(0,.24)],'celik',F,18); kut((.32,1.38,-1.95),(.14,.24,.26),.02,'turuncu'); tor([(0,0),(.08,0),(.09,.02),(.09,.16),(0,.16)],'koyu',T(.39,1.40,-1.95)@SAG,20); [prizma([(-2.12,1.17),(-1.78,1.17),(-1.88,1.42),(-2.02,1.42)],s*.262-.008,s*.262+.008,.003,'koyu') for s in(-1,1)]
# ---- bom: köken menteşe (0,2.02,-2.52), geriye ve yukarı uzanır; yerelde -z yönü
D['g']='bom'
prizma([(-.12,-.10),(.12,-.10),(.12,.12),(-.12,.12)],.10,-1.28,.012,'turuncu',yon='z'); prizma([(-.088,-.072),(.088,-.072),(.088,.092),(-.088,.092)],-1.24,-1.72,.008,'beyaz',yon='z')
for s in(-1,1): kut((s*.13,.01,-.05),(.03,.30,.34),.01,'koyu'); prizma(yuv([(-1.92,-.10),(-1.62,-.10),(-1.62,.11),(-1.80,.13),(-1.92,.05)],.03),s*.092-.010,s*.092+.010,.004,'turuncu'); kut((s*.122,.01,-.75),(.006,.10,.50),.001,'yazik')
[tor([(.02,-.05),(.085,-.05),(.095,-.045),(.075,0),(.095,.045),(.085,.05),(.02,.05)],'koyu',T(0,.02,-1.83)@SAG,24)]; pim(-.12,.12,.02,-1.83,.022); boru([(0,.125,.05),(0,.135,-.9),(0,.118,-1.80)],.0125,'ip',7); kut((0,.14,-.62),(.10,.04,.05),.006,'koyu'); yazi('8 TON',T(.1245,.0,-.45)@SAG,.085,'yazik',.002); yazi('8 TON',T(-.1245,.0,-.45)@SG(-1),.085,'yazik',.002)
D['g']='sil'                                         # bom silindiri (köken alt menteşe, +y boyunca .95)
tor([(0,0),(.050,0),(.055,.015),(.055,.55),(.06,.56),(.06,.60),(0,.60)],'koyu',UST,18); tor([(0,.58),(.030,.58),(.030,.95),(0,.95)],'krom',UST,14)
D['g']='kanca'
tor([(.0,-.02),(.05,-.02),(.06,0),(.05,.02),(0,.02)],'koyu',T(0,-.09,0)@SAG,16); [kut((s*.030,-.11,0),(.014,.20,.09),.006,'turuncu') for s in(-1,1)]; boru(cr([(0,-.19,0),(0,-.25,0),(0,-.29,-.035),(0,-.35,-.055),(0,-.395,-.02),(0,-.39,.04),(0,-.345,.065)],22),.020,'kirmizi',10); boru([(0,-.335,.062),(0,-.265,.008)],.006,'celik',6)
# ---- panjurlar: köken üst kenar ortası, dışarısı +x (sağ yan aynadan)
D['g']='pj'
for i in range(20): kut((0,-.045-i*.062,0),(.020,.055,1.26),.006,'alu',w=.8)
kut((.006,-1.27,0),(.034,.055,1.26),.008,'koyu'); kut((.028,-1.24,0),(.020,.03,.30),.008,'siyah')
# ---- elde taşınan malzemeler
D['g']='e_bidon'; bidon((0,0,0))
D['g']='e_aku'                                       # takviye cihazı: turuncu kasa, ekran, kalın kablolar ve maşalar
kut((0,.17,0),(.20,.28,.34),.03,'turuncu'); kut((0,.03,0),(.21,.05,.35),.012,'plast'); kut((0,.30,0),(.19,.04,.32),.012,'plast'); boru(kose([(0,.31,-.12),(0,.41,-.10),(0,.41,.10),(0,.31,.12)],.04),.016,'plast',9); kut((.102,.20,.04),(.008,.10,.16),.002,'yazik'); [tor([(0,0),(.018,0),(.020,.015),(0,.02)],'siyah',T(.100,.10,q)@SAG,12) for q in(-.08,.0,.08)]
for j,m in((0,'kirm_k'),(1,'plast')): boru(cr([(-.09,.14,.10-.20*j),(-.16,.10,.13-.24*j),(-.20,.20,.08-.12*j),(-.17,.29,.03-.05*j),(-.13,.33,.06-.12*j)],18),.012,m,8); prizma([(-.02,0),(.02,0),(.026,.07),(.010,.14),(-.010,.14),(-.026,.07)],-.012,.012,.004,m,F=T(-.13,.30,.06-.12*j)@RX(.5-j))
D['g']='e_kriko'                                     # arabalı kriko
for s in(-1,1): prizma(yuv([(-.33,.03),(.33,.03),(.33,.09),(.16,.13),(-.33,.10)],.015),s*.12-.006,s*.12+.006,.002,'kirmizi')
[tor([(0,-.018),(.045,-.018),(.045,.018),(0,.018)],'plast',T(s*.145,.045,z)@SAG,14) for s in(-1,1) for z in(-.26,.26)]; pim(-.15,.15,.045,.26,.014); pim(-.15,.15,.045,-.26,.014); prizma([(-.24,.08),(.26,.10),(.26,.14),(-.24,.14)],-.05,.05,.008,'koyu'); tor([(0,0),(.055,0),(.060,.02),(.050,.04),(0,.035)],'plast',T(0,.14,.25)@UST,18); tor([(0,0),(.05,0),(.05,.12),(0,.12)],'kirmizi',T(0,.08,-.20)@UST,16); boru([(0,.16,-.22),(0,.40,-.62)],.016,'celik',9); kut((0,.42,-.65),(.16,.026,.026),.008,'plast',rot=(0,0,0))
D['g']='e_kablo'                                     # çeki halatı kancasıyla
for r in range(4): boru([(math.cos(t)*.16,.02+r*.034,math.sin(t)*.16) for t in [k/22*math.tau for k in range(23)]],.017,'halat',7)
tor([(.024,-.012),(.044,-.012),(.044,.012),(.024,.012)],'celik',T(.17,.12,.05)@UST,14)
D['g']='e_kurek'; boru([(0,0,-.55),(0,0,.45)],.017,'tahta',8); prizma(yuv([(-.12,.42),(.12,.42),(.12,.66),(.0,.78),(-.12,.66)],.03),-.004,.004,.001,'celik',F=I4,yon='y'); boru(kose([(-.06,0,-.68),(.06,0,-.68),(.0,0,-.55),(-.06,0,-.68)],.02),.013,'plast',7)
D['g']='e_teker'                                     # binek araç yedek tekeri
tor([(.20,-.085),(.29,-.10),(.315,-.085),(.322,-.03),(.322,.03),(.315,.085),(.29,.10),(.20,.085)],'lastik',SAG,32); tor([(0,.03),(.06,.03),(.07,.055),(.17,.045),(.205,.07),(.205,-.07),(.18,-.05),(0,-.03)],'alu',SAG,28); [tor([(0,0),(.010,0),(.010,.02),(0,.022)],'celik',T(.05,math.sin(t)*.05,math.cos(t)*.05)@SAG,6) for t in [i/5*math.tau for i in range(5)]]
# ---- lambalar
D['g']='l_stop'; [kut((s*.98,.98 if 0 else .90,-3.374),(.24,.09,.012),.006,'lam') for s in(-1,1)]
D['g']='l_tepe'; [tor([(0,.115),(.030,.113),(.055,.100),(.064,.075),(.066,0)],'lam',T(s*.86,KY1+.01,Z0+.20)@UST,18) for s in(-1,1)]; 
D['g']='l_yan'; [kut((s*1.214,KY1+.07,z),(.010,.085,.17),.004,'lam') for s in(-1,1) for z in(.95,-1.95)]
def poz(a=.55):
    B=T(0,2.02,-2.52)@RX(-a)@I4; uc=B@Vector((0,-.075,-1.83)); al=Vector((0,1.32,-2.95)); us=B@Vector((0,-.10,-.62)); d=(us-al).normalized(); x=Vector((1,0,0)); z=x.cross(d); S=Matrix(((1,d.x,z.x,al.x),(0,d.y,z.y,al.y),(0,d.z,z.z,al.z),(0,0,0,1)))
    P=[T(KX-.035,KY1-.13,(a_+b)/2) for a_,b in BL]; P+= [T(-KX+.035,KY1-.13,(a_+b)/2)@ARK for a_,b in BL]
    return dict(kasa=[I4],bom=[B],sil=[S],kanca=[T(uc.x,uc.y-.25,uc.z)],pj=P,l_stop=[I4],l_tepe=[I4],l_yan=[I4],e_bidon=[T(2.6,1.3,1)],e_aku=[T(2.6,1.3,.3)],e_kriko=[T(2.6,1.3,-.5)],e_kablo=[T(2.6,1.3,-1.3)],e_kurek=[T(3.4,1.4,0)],e_teker=[T(2.6,1.62,-2.2)])
if __name__=='__main__':
    if RES<=64: Y=poz(); Y['pj']=Y['pj'][2:]; onizle(O,[((6.2,3.2,4.6),(0,1.5,-.8),42),((4.6,2.1,.2),(1.1,1.75,-.1),42),((3.8,3.0,-6.4),(0,1.4,-2.2),40),((-6.0,2.6,-4.2),(0,1.4,-.8),42),((4.2,1.2,.6),(2.6,.25,-.4),36),((1.6,4.2,-3.4),(0,1.4,-.6),30)],Y,SPP,W=1000,H=720)
    else: pisir_hepsi(O,'yardim',RES,SPP,poz(),ORN=(3,3,2))
