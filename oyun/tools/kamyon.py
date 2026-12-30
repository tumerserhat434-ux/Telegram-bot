# Damperli kamyonlar: yeni kabinler (karaca, sarp, elmas) ve altı kamyonun şasisi + damperi
# kullanım: python kamyon.py <doku kökü> <çıktı> <yazı.ttf> <kamyon> [res] [spp] [kabin|govde]     (res <=64: yalnız önizleme görüntüsü)
# Kabin yüzeyi (S, panel, fitil, cevre...) cekici.py ile ortaktır; kapı ölçüsü aynı kaldığı için iç mekânlar da uyar.
import sys,os,random
YER=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,YER)
A_,O_,FT_,AD=sys.argv[1:5]; RES_=int(sys.argv[5]) if len(sys.argv)>5 else 64; SPP_=int(sys.argv[6]) if len(sys.argv)>6 else 24; BOL=sys.argv[7] if len(sys.argv)>7 else ''
YENI=AD in('karaca','sarp','elmas')
src=open(YER+'/cekici.py').read().split('# ======== KABİN ========')[0]; sys.argv=[sys.argv[0],A_,O_,FT_,str(RES_),str(SPP_)]
if YENI: src=src.replace('F0,W0,R0,ZB=4.02,1.25,.26,1.62','F0,W0,R0,ZB=4.02,1.25,.295,1.62').replace("def egim(y): t=y-1.90; return .20*(math.sqrt(t*t+.0016)+t)+.035*max(0,1.7-y)","def egim(y): t=y-1.84; return .185*(math.sqrt(t*t+.01)+t)+.02*max(0,1.7-y)")
exec(compile(src,'cekici_yuzey','exec'))
import parca; from parca import prizma,kut,tor,boru,yan,pim,yay,kose,yuv,ote,yazi,civ,RX,RY,T,SAG,ARK,UST,D,onizle,pisir_hepsi
# her kamyon: dingiller (z, tür), damper menteşesi, damper boyu ve yüksekliği, biçim, boya, yan yazı
KM_={'emektar':dict(ax=[(2.745,'s'),(-1.105,'d'),(-2.405,'d')],hz=-3.155,L=4.45,H=1.18,tip='kasa',boya='d9a013',yazi='EMEKTAR NAKLİYAT',on=3.55),
 'karaca':dict(ax=[(2.745,'s'),(-1.105,'d'),(-2.505,'d')],hz=-3.30,L=4.65,H=1.26,tip='yarim',boya='1f5fa8',yazi='KARACA',on=3.75),
 'sarp':dict(ax=[(2.745,'s'),(1.02,'s'),(-1.95,'d'),(-3.32,'d')],hz=-4.10,L=5.45,H=1.42,tip='kaya',boya='e2780c',yazi='SARP 8x4',on=3.75),
 'elmas':dict(ax=[(2.745,'s'),(-1.205,'d'),(-2.565,'d')],hz=-3.36,L=4.72,H=1.44,tip='lux',boya='7d8086',yazi='KARA ELMAS',on=3.75),
 'ayi':dict(ax=[(3.988,'s'),(-.91,'d'),(-2.54,'d')],hz=-3.42,L=5.05,H=1.40,tip='kaya',boya='55604a',yazi='BOZ AYI',on=2.0,r=.62),
 'kral':dict(ax=[(4.996,'s'),(-1.0,'d'),(-2.44,'d')],hz=-3.30,L=5.30,H=1.36,tip='lux',boya='6d1622',yazi='YOL KRALI',on=2.4)}
C_=KM_[AD]; AX=C_['ax']; HZ=C_['hz']; L_B=C_['L']; H_B=C_['H']; TIP=C_['tip']; TR=C_.get('r',.52); HY=1.22+(.10 if TR>.55 else 0)
mat('boya',C_['boya'],.24,.0,pas=.03 if AD!='emektar' else .16,boya=1,kir_=.30); mat('bakir','b8703a',.22,1.,pas=0,kir_=.25); mat('led','e8eef2',.12,.1,pas=0,kir_=.1); mat('mercek','20262b',.04,.2,pas=0,kir_=.08); mat('hardox','4d5256',.42,.55,pas=.30,kir_=.9); mat('ic_sac','7b7f82',.34,.8,'metal_plate',1.4,.35,pas=.10,ton=1.5,kir_=1.0); mat('parlak','c6cacd',.20,.95,pas=0,kir_=.35); mat('kpl','17191b',.46,0,pas=0,kir_=.35)
VUR='bakir' if AD=='elmas' else 'krom'
def yansit(s): return Matrix.Scale(s,4,(1,0,0))
# ======================= KABİN =======================
def kabin():
    B='boya'
    # --- gövde: ön cam üstü, direkler, kapı çevresi, arka yan
    onc=yuvar([(0,1.86),(1.165,1.86),(1.135,2.80),(0,2.80)],[0,.10,.14,0],7); on_=[p for p in onc if p[0]>1e-6]
    zd0,zd1=3.665,2.235; gap=.0055
    kapD=yuvar([(uz(zd0),1.205),(uz(zd1),1.205),(uz(zd1),2.865),(uz(zd0),2.865)],[.05,.06,.09,.09]); kapH=yuvar([(uz(zd0)-gap,1.205-gap),(uz(zd1)+gap,1.205-gap),(uz(zd1)+gap,2.865+gap),(uz(zd0)-gap,2.865+gap)],[.055,.065,.095,.095])
    dis=[(0,1.745),(uz(3.71),1.745),(uz(3.71),1.166),(uz(2.03),1.166),(uz(1.98),1.0),(UM,1.0),(UM,2.935),(0,2.935),(0,2.80)]+on_[::-1]+[(0,1.86)]
    panel(dis,[B,'kpl'],[kapH],kal=.03,cz=(1.858,),mi=lambda y:0,w=1.25); fitil(onc,.013,.002)
    supur(cevre(0,1.20,1.80,.004),[(-.02,-.050),(.004,-.050),(.010,-.044),(.010,.046),(.002,.054),(-.02,.054)],'kpl',w=1.,ang=50)      # cam altı siyah bant
    for i in range(9): supur(cevre(.10+i*.115,.17+i*.115,1.80,.016),[(-.004,-.006),(.002,-.006),(.002,.006),(-.004,.006)],'petek',w=.5)
    kc=yuvar([(uz(3.555),1.90),(uz(3.20),1.965),(uz(2.375),1.965),(uz(2.375),2.765),(uz(3.535),2.765)],[.05,.10,.05,.09,.12],6)
    panel(kapD,B,[kc],kal=.030,g='kapi',w=1.25); fitil(kc,.012,.002,g='kapi')
    panel(yuvar([(uz(3.52),1.33),(uz(2.36),1.33),(uz(2.36),1.62),(uz(3.44),1.70)],[.05,.05,.05,.08]),B,ic=-.008,kal=.010,rr=.007,g='kapi',w=1.)      # kapı kabartması
    hz=uz(2.43); panel(yuvar([(hz-.125,1.745),(hz+.080,1.745),(hz+.080,1.840),(hz-.125,1.840)],.022),'kpl',ic=-.001,kal=.006,rr=.003,g='kapi',w=1.2); p=S(hz-.02,1.80,-.026)[0]; rbox(p,(.020,.032,.175),.009,B if AD=='karaca' else VUR,seg=3,g='kapi',w=1.4)
    for y in(1.36,1.80): lathe([(0,-.055),(.013,-.055),(.013,.055),(0,.055)],'siyah',fr(tuple(S(uz(zd0)-.004,y,-.006)[0]),(PI/2,0,0)),10,w=.8)
    supur([(S(u,1.245,0)[0],S(u,1.245,0)[1],Y1) for u in[uz(3.62)+i*(uz(2.28)-uz(3.62))/8 for i in range(9)]],[(-.002,-.026),(.014,-.022),(.017,.0),(.013,.020),(-.002,.026)],'kpl',g='kapi')
    # --- çatı
    def halka(d,y0):
        f,x,b=F0-.05-egim(2.935)-d,gen(2.935)-d,ZB+d; r=max(.10,R0-d*.55); q=.045; L=[]
        for i in range(9): t=i/9; L.append(((x-r)*t,f+.05*(1-t*t)*(1 if d<.2 else .8)))
        for i in range(9): a=i/8*PI/2; L.append((x-r+r*math.sin(a),f-r+r*math.cos(a)))
        for i in range(1,8): L.append((x,lerp(f-r,b+q,i/8)))
        for i in range(6): a=i/5*PI/2; L.append((x-q+q*math.cos(a),b+q-q*math.sin(a)))
        for i in range(1,7): L.append(((x-q)*(1-i/6),b))
        return [Vector((a,y0,z)) for a,z in L]
    yk=.17 if AD=='elmas' else .125; RN=[halka(0,2.935)]+[halka(.17*(1-math.cos(a)),2.935+yk*math.sin(a)) for a in[i/7*PI/2 for i in range(1,8)]]; t0=RN[-1]
    for t in(.22,.45,.7,1.): RN.append([Vector((p.x*(1-t),p.y+.045*(1-(1-t)**2),2.72+(p.z-2.72)*(1-t))) for p in t0])
    n=len(t0); mk([p for r in RN for p in r],[[i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j] for i in range(len(RN)-1) for j in range(n-1)],B,w=1.05,ang=60); ct=2.935+yk
    supur([(p,Vector((q.x,0,q.z)).normalized(),Y1) for p,q in [S(uz(z),2.932,0) for z in(3.45,3.2,2.9,2.6,2.3,2.0,1.8,1.64)]],[(-.004,-.012),(.016,-.010),(.022,.004),(.016,.006),(.012,-.002),(-.004,.004)],B,w=.8)
    rbox((0,ct+.040,2.35),(.74,.05,.60),.022,B,seg=3,asim=True); rbox((0,ct+.068,2.35),(.62,.02,.48),.008,'mercek',asim=True)      # tavan kapağı
    # --- arka duvar
    arka_=lambda u,y,d=0.:(Vector((u,y,ZB+d)),Vector((0,0,-1))); X=lambda y:gen(y); aw=yuvar([(0,2.10),(.42,2.10),(.42,2.60),(0,2.60)],[0,.07,.07,0])
    panel([(0,1.0),(X(1.),1.0)]+[(X(y),y) for y in(1.3,1.6,1.9,2.2,2.5,2.8,2.935)]+[(0,2.935),(0,2.60)]+[p for p in aw if p[0]>1e-6][::-1]+[(0,2.10)],B,yuz=arka_,kal=.02,ul=[.2,.4,.6,.8,1.,1.15],w=.7); fitil(aw,.011,.002,yuz=arka_,w=.6)
    for x in(.62,.82,1.02): supur([(Vector((x,y,ZB)),Vector((0,0,-1)),Vector((1,0,0))) for y in(1.12,2.80)],[(-.006,-.04),(.012,-.026),(.012,.026),(-.006,.04)],B,w=.5)
    rbox((.45,1.02,2.7),(1.55,.05,2.1),.01,'sasi',w=.4)
    tube([S(UM-.004,y,.006)[0] for y in[1.0+i*.1 for i in range(20)]],.013,B,8,w=.8)
    panel(yuvar([(uz(2.10),1.93),(uz(1.72),1.93),(uz(1.72),2.78),(uz(2.10),2.78)],.05),B,ic=-.007,kal=.009,rr=.006,w=.9)
    for i in range(7): rbox(S(uz(1.91),1.40+i*.045,-.010)[0],(.012,.022,.28),.004,'kpl',w=1.)
    tube(cr([S(uz(2.165),1.32,.0)[0],S(uz(2.165),1.34,-.05)[0],S(uz(2.165),1.42,-.06)[0],S(uz(2.165),1.98,-.06)[0],S(uz(2.165),2.52,-.06)[0],S(uz(2.165),2.60,-.05)[0],S(uz(2.165),2.62,0)[0]],26),.0135,'kpl' if AD!='elmas' else 'krom',10,w=1.)
    # --- güneşlik
    vm='mercek' if AD!='sarp' else B; vy=cevre(0,1.28,2.83,.0); supur(vy,[(.0,.085),(.045,.088),(.150,.010),(.172,-.062),(.163,-.066),(.138,-.002),(.040,.072),(.0,.070)],vm,w=1.,ang=50)
    for u in(.02,.45,.88,1.20): p,q=S(u,2.86,0); q=Vector((q.x,0,q.z)).normalized(); tube([p+Y1*-.03,p+q*.12+Y1*-.02],.008,'siyah',6,w=.5)
    # --- silecekler
    for x0,x1 in((.88,.20),(.04,-.62)):
        q=lambda x,y,d:(lambda p:Vector((math.copysign(p.x,x) if x else 0,p.y,p.z)))(S(abs(x),y,d)[0]); a=q(x0,1.835,-.035); b=q((x0+x1)/2,1.985,-.05); lathe([(0,.022),(.016,.02),(.019,0)],'siyah',Matrix.Translation(q(x0,1.83,-.018)),12,asim=True); tube([a,b],.0075,'siyah',6,asim=True); m_=(x0+x1)/2; w_=.33
        tube([q(m_+w_-2*w_*i/8,1.93+.085*i/8,-.020) for i in range(9)],.008,'lastik',5,asim=True); tube([q(m_+w_*.6-1.2*w_*i/5,1.955+.052*i/5,-.038) for i in range(6)],.005,'siyah',5,asim=True)
    # --- ön yüz
    CG_=UL_=None; y0,y1=.86,1.742
    KS=yuvar([(1.045,.86),(1.300,.86),(1.350,1.160),(uz(3.71),1.160),(uz(3.71),1.740),(1.045,1.740)],[.02,.03,.02,.02,.012,.012])
    def kos_izgara(a,b,ya,yb,n):
        panel(yuvar([(a,ya),(b,ya),(b,yb),(a,yb)],.018),'kpl',ic=-.0015,kal=.004,rr=.002)
        for i in range(n): supur(cevre(a+.018,b-.018,ya+(i+.6)*(yb-ya)/n,.0),[(-.010,-.010),(.010,-.012),(.013,-.006),(-.004,.012),(-.010,.012)],'siyah',w=.8)
    arma=lambda y,d=-.03:Matrix.Translation(S(0,y,d)[0])
    if AD=='karaca':
        panel(KS,B,w=1.2); kos_izgara(1.09,1.385,1.42,1.67,5)
        g1=yuvar([(0,1.545),(.93,1.545),(.96,1.675),(0,1.675)],[0,.025,.03,0]); g2=yuvar([(0,.955),(.80,.955),(.97,1.47),(0,1.47)],[0,.05,.05,0]); a=[p for p in g1 if p[0]>1e-6]; b=[p for p in g2 if p[0]>1e-6]
        panel([(0,.86),(1.037,.86),(1.037,1.740),(0,1.740),(0,1.675)]+a[::-1]+[(0,1.545),(0,1.47)]+b[::-1]+[(0,.955)],B,w=1.2,kal=.05)
        for g in(g1,g2): fitil(g,.008,-.001,'kpl')
        panel(g1,'petek',ic=.03,kal=.01,w=.7); panel(g2,'petek',ic=.05,kal=.01,w=.7)
        supur(cevre(0,.945,1.610,-.010),[(-.02,-.034),(.012,-.030),(.018,-.020),(.018,.020),(.012,.030),(-.02,.034)],'krom',w=1.3,ang=50); yaz('KARACA',.072,'siyah',arma(1.608,-.006)@T(0,0,.004),.010,1.5,asim=True,w=2.)
        for i in range(5): u1=.785+.036*i; supur(cevre(0,u1,1.01+i*.099,-.012),[(-.03,-.026),(.016,-.026),(.024,-.016),(.024,.018),(.014,.028),(-.03,.034)],'kpl',w=1.1,ang=50); supur(cevre(0,u1-.01,1.01+i*.099,.0125),[(0,-.004),(.0028,-.004),(.0028,.005),(0,.005)],'krom',w=.8)
        F=arma(1.255,-.040); tor([(0,.016),(.078,.016),(.088,.008),(.088,-.03),(0,-.03)],'krom',F,36,g='ana',w=1.6); tor([(0,.020),(.066,.020),(.070,.015)],'boya',F,36,g='ana',w=1.4); [yazi('K',F@T(0,0,.021),.10,'krom',.004,g='ana')]
    elif AD=='sarp':
        panel(KS,B,w=1.2); kos_izgara(1.10,1.38,1.50,1.69,4)
        g2=yuvar([(0,.94),(.70,.94),(.955,1.22),(.955,1.60),(.86,1.685),(0,1.685)],[0,.04,.05,.04,.04,0]); b=[p for p in g2 if p[0]>1e-6]
        panel([(0,.86),(1.037,.86),(1.037,1.740),(0,1.740),(0,1.685)]+b[::-1]+[(0,.94)],B,w=1.2,kal=.05); fitil(g2,.012,-.003,'kpl'); panel(g2,'petek',ic=.05,kal=.01,w=.7)
        # petek örgü
        po=Polygon(g2).buffer(-.012); r=.034
        for i in range(-1,30):
            for j in range(-1,16):
                cx,cy=i*r*1.62+(j%2)*r*.81,.95+j*r*1.42
                if cx<-.02: continue
                h=[(cx+math.cos(k*PI/3+PI/6)*r*.93,cy+math.sin(k*PI/3+PI/6)*r*.93) for k in range(6)]
                if all(po.contains(Point(max(q[0],.001),q[1])) for q in h): tube([S(max(0,q[0]),q[1],.018)[0] for q in h],.0058,'siyah',4,True,w=.6)
        # çapraz kuşak ve arma
        pts=[(-.90+i*1.80/18,1.20+.34*abs(-1+i/9)) for i in range(19)]; L=[]
        for u,y in pts: p,q=S(abs(u),y,-.008); p=Vector((math.copysign(p.x,u) if u else 0,p.y,p.z)); L.append((p,Vector((0,0,1)),Vector((0,1,0))))
        supur(L,[(-.01,-.032),(.010,-.032),(.018,-.022),(.018,.022),(.010,.032),(-.01,.032)],'krom',asim=True,w=1.3,ang=50)
        F=arma(1.24,-.045); tor([(.0,.022),(.105,.022),(.118,.012),(.118,-.03),(0,-.03)],'krom',F,40,g='ana',w=1.6); tor([(0,.026),(.092,.026),(.098,.020)],'siyah',F,40,g='ana',w=1.4); yaz('SARP',.066,'krom',F@T(0,0,.028),.008,1.05,asim=True,w=2.2)
    else:
        panel(KS,B,w=1.2); kos_izgara(1.10,1.38,1.46,1.69,5)
        g2=yuvar([(0,.925),(.90,.925),(.985,1.05),(.955,1.69),(0,1.69)],[0,.05,.05,.05,0]); b=[p for p in g2 if p[0]>1e-6]
        panel([(0,.86),(1.037,.86),(1.037,1.740),(0,1.740),(0,1.69)]+b[::-1]+[(0,.925)],B,w=1.2,kal=.05); fitil(g2,.013,-.004,'bakir',w=1.3); panel(g2,'petek',ic=.05,kal=.01,w=.7)
        for i in range(6): e=.905+.0 if i else .87; supur(cevre(0,min(.955,.90+i*.03 if i<3 else .955),1.00+i*.113,-.014),[(-.03,-.036),(.022,-.040),(.032,-.028),(.032,.010),(.018,.030),(-.03,.036)],B,w=1.2,ang=50); supur(cevre(0,.93,1.00+i*.113,.0165),[(0,-.034),(.004,-.034),(.004,-.024),(0,-.024)],'bakir',w=.9)
        F=arma(1.30,-.055); yaz('V8',.17,'bakir',F,.030,1.0,asim=True,w=2.); supur(cevre(0,.50,1.655,-.02),[(-.02,-.026),(.030,-.022),(.034,.0),(.030,.022),(-.02,.026)],'krom',w=1.3); yaz('KARA ELMAS',.045,'siyah',arma(1.654,-.012)@T(0,0,.006),.008,1.5,asim=True,w=2.)
    # --- basamaklar, çamurluk
    for z in(3.722,3.408): rbox((1.085,.80,z),(.29,.76,.022),.006,'kpl',w=.8)
    rbox((.945,.80,3.565),(.02,.76,.31),.004,'kpl',w=.6)
    for y in(.455,.790,1.135): rbox((1.10,y,3.565),(.27,.026,.30),.006,'kpl',w=.8); rbox((1.105,y+.015,3.565),(.25,.010,.27),.003,'baklava',w=1.3); rbox((1.236,y+.004,3.565),(.012,.034,.30),.004,'alu',w=1.1)
    panel(yuvar([(uz(3.70),.42),(uz(3.43),.42),(uz(3.43),1.10),(uz(3.70),1.10)],.03),B,[yuvar([(uz(3.66),.50),(uz(3.47),.50),(uz(3.47),.72),(uz(3.66),.72)],.03),yuvar([(uz(3.66),.82),(uz(3.47),.82),(uz(3.47),1.04),(uz(3.66),1.04)],.03)],kal=.02,w=1.) 
    AY,AZ=.52,2.745; ar=[]
    for i in range(33): a=math.radians(-8+i*(196/32)); d=Vector((0,math.sin(a),math.cos(a))); ar.append((Vector((0,AY,AZ))+d*.640,d,Vector((1,0,0))))
    supur(ar,[(.0,.72),(.020,.72),(.020,1.205),(.036,1.230),(.032,1.262),(.008,1.270),(-.026,1.264),(-.026,1.252),(.0,1.250),(.004,1.22)],'kpl',w=1.05,ang=40)
    rbox((.98,.44,2.065),(.46,.44,.012),.004,'lastik',rot=(-.06,0,0),w=.9)
    # --- tampon
    bu=1.44; bm={'karaca':'kpl','sarp':'hardox','elmas':B}[AD]
    bp=lambda y0,y1,d,m,u0=0.,u1=bu,w=1.2,e=.018:supur(cevre(u0,u1,1.0,d),[(-.08,y0-1.),(-e,y0-1.),(0,y0-1.+e),(0,y1-1.-e),(-e,y1-1.),(-.08,y1-1.)],m,w=w,ang=35)
    bp(.30,.46,.075,bm); bp(.71,.845,.085,B if AD!='sarp' else 'hardox'); bp(.455,.715,.070,B if AD=='karaca' else bm,0,.50)
    supur(cevre(0,bu,1.0,.0),[(-.03,-.55),(.0,-.55),(.0,-.28),(-.03,-.28)],'petek',w=.7); supur(cevre(0,bu-.02,1.0,.080),[(-.06,-.160),(-.004,-.160),(-.004,-.150),(-.06,-.150)],'baklava',w=1.)
    bp(.46,.71,.055,bm,1.30,bu)
    if AD=='sarp':        # delikli koruma sacı, köşe cıvataları, çeki halkaları
        for i in range(12): p,q=S(.06+i*.115,1.0,-.088); [tor([(0,.002),(.020,.002),(.024,.0),(.024,-.004)],'petek',Matrix.Translation(Vector((p.x,yy,p.z)))@Vector((q.x,0,q.z)).to_track_quat('Z','Y').to_matrix().to_4x4(),14,g='ana',asim=False,w=.8) for yy in(.345,.405)]
    for x in(.36,): tor([(.030,-.020),(.058,-.020),(.064,-.010),(.064,.010),(.058,.020),(.030,.020),(.024,.0),(.030,-.020)],'kirmizi',T(x,.42,4.115)@SAG,20,g='ana',asim=False,w=1.); rbox((x,.42,4.06),(.07,.10,.06),.01,'sasi')
    rbox((0,.585,4.108),(.54,.120,.010),.004,'beyaz',asim=True,w=1.5); rbox((0,.585,4.102),(.57,.145,.010),.006,'siyah',asim=True); yaz({'karaca':'06 KRC 06','sarp':'61 SRP 84','elmas':'34 V8 034'}[AD],.088,'siyah',Matrix.Translation((.02,.585,4.1145)),.003,1.05,asim=True,w=1.6)
    # --- farlar: siyah yuva, iki mercek, led çizgi
    FX=.86; Ff=Matrix.Translation((FX,.585,4.028))@Matrix.Rotation(.085,4,'Y'); fp=yuvar([(-.345,-.075),(-.30,-.112),(.33,-.112),(.36,-.02),(.33,.112),(-.345,.112)],[.02,.03,.03,.03,.02,.02],5)
    levha([fp,yuvar([(p[0]*.945,p[1]*.86) for p in yuvar([(-.345,-.075),(-.30,-.112),(.33,-.112),(.36,-.02),(.33,.112),(-.345,.112)],[.02,.03,.03,.03,.02,.02],5)],0)[::-1]],.06,'kpl' if AD!='elmas' else 'krom',Ff@T(0,0,.030),w=1.4); rbox((0,0,-.05),(.66,.21,.02),.002,'petek',F=Ff,w=.6)
    for cx,r in((-.175,.074),(.035,.074),(.225,.052)):
        lathe([(r+.012,.040),(r+.006,.050),(r-.004,.046),(r*.80,.010),(r*.52,-.012)],VUR,Ff@T(cx,.005,0),30,w=1.7); lathe([(0,.030),(r*.32,.026),(r*.52,.012),(r*.56,-.02)],'led' if r>.06 else 'lens',Ff@T(cx,.005,0),26,w=1.9); lathe([(r+.012,.040),(r+.018,.020),(r+.018,-.04)],'siyah',Ff@T(cx,.005,0),26,w=.8)
    for a,b in(((-.325,.094),(.30,.094)),): rbox(((a[0]+b[0])/2,a[1],.046),(b[0]-a[0],.014,.014),.005,'led',F=Ff,w=1.4)
    # --- aynalar: aerodinamik gövde
    for y in(2.70,2.12): tube(cr([S(1.33,y,0)[0],Vector((1.36,y+.01,3.80)),Vector((1.475,y+.01,3.80))],10),.017,'kpl',10)
    AR='kpl' if AD=='sarp' else B
    for (yy,h_,ry) in((2.47,.47,-.16),(2.10,.20,-.20)):
        Fm=fr((1.485,yy,3.800),(0,ry,0)); w_=.24; b_=bmesh.new(); bmesh.ops.create_uvsphere(b_,u_segments=20,v_segments=12,radius=1); vs=[]
        for v in b_.verts: c=v.co; sg=lambda t,e:math.copysign(abs(t)**e,t); vs.append(Fm@Vector((sg(c.x,.5)*w_*.52,sg(c.z,.45)*h_*.52,max(-.028,(c.y*.5+.5)*.13-.028))))
        fs=[[v.index for v in f.verts] for f in b_.faces]; b_.free(); mk(vs,fs,AR if h_>.3 else 'kpl',w=1.1,ang=50); rbox((0,0,-.031),(w_*.86,h_*.90,.006),.002,'ayna',F=Fm,w=1.4)
    # --- tavan: tepe lambası çubuğu / projektör, korna
    if AD=='elmas':
        tube(cr([(1.02,ct-.06,3.02),(1.02,ct+.12,3.12),(.90,ct+.145,3.18),(0,ct+.165,3.22)],22),.022,'krom',12,w=1.1)
        for x in(.27,.80): F=fr((x,ct+.145,3.27),(.05,x*.10,0)); lathe([(0,-.05),(.05,-.045),(.092,-.02),(.100,.02),(.100,.045),(.092,.052)],'siyah',F,30,w=1.); lathe([(.092,.052),(.086,.050),(.05,.018),(0,.010)],'krom',F,30,w=1.5); [lathe([(0,.030),(.020,.026),(.024,.012)],'led',F@T(math.cos(a)*.045,math.sin(a)*.045,.012),14,w=1.3) for a in(.5,2.6,4.7)]; rbox((x,ct+.05,3.20),(.04,.10,.03),.006,'siyah')
        for x,h in((-.50,.60),(.50,.60)): 
            if x>0: p=Vector((x,ct+.09,2.72)); lathe([(0,-.10),(.030,-.10),(.034,-.07),(.012,-.045),(.012,.05),(.016,h*.45),(.026,h*.70),(.048,h*.80),(.066,h*.85),(.062,h*.85),(.044,h*.80),(.02,h*.7),(0,h*.6)],'krom',Matrix.Translation(p),24,w=1.2)
        # kabin arkası krom egzoz bacaları
        for q in(1,): x=1.05; tube([(x,1.0,1.44),(x,2.9,1.44)],.075,'krom',22,w=1.1); tube(cr([(x,2.9,1.44),(x,3.25,1.44),(x,3.45,1.40),(x,3.56,1.30)],14),.062,'krom',20,w=1.); tor([(.0765,-.0),(.088,.0),(.088,.95),(.0765,.95)],'parlak',T(x,1.55,1.44)@UST,26,g='ana',asim=False,w=1.1); [rbox((x,yy,1.55),(.05,.05,.20),.01,'sasi') for yy in(1.4,2.55)]
        # boru koruma
        tube(cr([(.62,.33,4.10),(.62,.33,4.22),(.62,.60,4.24),(.62,1.12,4.20),(.55,1.20,4.19),(0,1.20,4.22)],40),.034,'krom',14,w=1.1); tube([(.62,.62,4.24),(0,.62,4.27)],.030,'krom',12,w=1.); tube([(.62,.40,4.20),(.60,.40,4.06)],.03,'siyah',10)
    else:
        rbox((0,ct+.035,3.02),(1.30 if AD=='sarp' else 1.0,.055,.10),.018,'siyah',asim=True,w=1.); [rbox((x,ct+.012,3.02),(.05,.04,.08),.008,'siyah') for x in(.40,)]
        for x in(.30,) if AD=='karaca' else (.22,.48): F=fr((x,ct+.095,3.10),(.05,0,0)); rbox((0,0,0),(.155,.085,.07),.014,'siyah',F=F,seg=3); [lathe([(0,.045),(.022,.040),(.028,.034)],'led',F@T(d,0,0),14,w=1.4) for d in(-.04,.04)]
    tube([(.80,ct-.02,3.00),(.80,ct+.05,2.99),(.80,ct+.85,2.74)],.0045,'siyah',5,asim=True); lathe([(0,.03),(.016,.026),(.022,0)],'lastik',fr((.80,ct-.03,3.0),(-PI/2,0,0)),12,asim=True)
    ML=[(.0,ct-.012,3.42),(.40,ct-.016,3.40),(.86,ct-.045,3.32)]
    for x,y,z in ML: rbox((x,y+.004,z),(.14,.030,.080),.012,'siyah',asim=x==0)
    # --- hava alığı (sağ arka), hortumlar
    rbox((-1.03,2.02,1.47),(.27,1.60,.18),.05,'kpl',seg=3,asim=True,w=.9); rbox((-1.03,2.98,1.46),(.33,.36,.26),.05,'kpl',seg=3,asim=True); [rbox((-1.03,2.86+i*.045,1.325),(.27,.018,.02),.004,'siyah',asim=True) for i in range(6)]; [rbox((-1.195,2.86+i*.045,1.46),(.02,.018,.19),.004,'siyah',asim=True) for i in range(6)]
    # --- lambalar
    lam=lambda n,c,d,r=.010,F=None:rbox(c,d,r,'lam',seg=2,g=n,F=F)
    lam('l_sig',(0,0,0),(.13,.060,.030),F=Matrix.Translation(Vector((1.205,.655,3.935)))@Matrix.Rotation(math.radians(42),4,'Y')); lam('l_sig',(1.262,1.10,2.13),(.016,.045,.085),.006); rbox((1.254,1.10,2.13),(.012,.06,.10),.004,'siyah')
    for x,y,z in ML: lam('l_ust',(x,y+.024,z+.004),(.110,.026,.060))
    lam('l_yan',(1.258,1.06,1.74),(.012,.028,.085),.005)
    for a,b in(((-.325,.094),(.30,.094)),): lam('l_gun',((a[0]+b[0])/2,a[1],.0535),(b[0]-a[0]-.02,.009,.006),.002,F=Ff)
    # --- camlar
    MT['cam']=MT['lens']; panel(onc,'cam',ic=.010,kal=.002,rr=.001,g='cam_on'); panel(kc,'cam',ic=.010,kal=.002,rr=.001,g='cam_kapi'); panel(aw,'cam',yuz=arka_,ic=.008,kal=.002,rr=.001,g='cam_on',ul=[.25])
# ======================= ŞASİ =======================
def sasi():
    n0=len(OB); ZF=C_['on']; ZR=HZ-.10; arka=[a[0] for a in AX if a[1]=='d']; on=[a[0] for a in AX if a[1]=='s']; k=TR-.52
    L=[(.375,.80),(.465,.80),(.465,.812),(.387,.812),(.387,1.038),(.465,1.038),(.465,1.05),(.375,1.05)]; L=[(x,y+k*.7) for x,y in L]; ekstru(L,ZR,ZF,'sasi',w=.8,ang=25); yk=k*.7
    z=ZR+.12
    while z<ZF-.3: rbox((.19,.925+yk,z),(.38,.16,.07),.012,'sasi',w=.6); [civata((.466,.925+yk+a*.05,z+b*.02)) for a in(-1,1) for b in(-1,1)]; z+=.68
    rbox((.42,1.085+yk,(HZ+1.45)/2),(.10,.07,1.45-HZ),.01,'sasi',w=.7)       # yardımcı şasi
    for zz in(HZ+.6,HZ+1.8,HZ+3.0,HZ+4.2): rbox((.475,1.03+yk,zz),(.016,.20,.16),.003,'sasi',w=.7); [civata((.484,1.0+yk+a*.06,zz+b*.05)) for a in(-1,1) for b in(-1,1)]
    if YENI: rbox((0,.98,3.80),(1.0,.16,.06),.012,'sasi',asim=True); rbox((0,.80,2.80),(.62,.55,1.35),.08,'tava',asim=True,seg=3,w=.6); rbox((0,.50,2.95),(.44,.18,.80),.05,'tava',asim=True,seg=3,w=.7); lathe([(0,-.45),(.12,-.45),(.16,-.2),(.24,.0),(.24,.1),(0,.1)],'tava',fr((0,.76,1.95)),24,asim=True,w=.7)
    # damper menteşesi
    hy=HY; pim(-.62,.62,hy,HZ,.045,'celik',asim=True) if 0 else None; tor([(0,-.60),(.040,-.60),(.045,-.595),(.045,.595),(.040,.60),(0,.60)],'celik',T(0,hy,HZ)@SAG,20,g='ana'); yan([yuv([(HZ-.10,.85+yk),(HZ+.32,.85+yk),(HZ+.10,hy+.07),(HZ-.09,hy+.07)],.03),daire(HZ,hy,.05)[::-1]],.44,.035,'sasi',g='ana',asim=False)
    # hidrolik tank ve pompa hortumu (kabin arkası)
    if AD in('karaca','sarp','elmas','emektar'):
        rbox((-.40,1.52,1.33),(.62,.78,.24),.03,'boya' if AD!='emektar' else 'sasi',seg=3,asim=True,w=.9); lathe([(0,.05),(.035,.05),(.04,.03),(.04,0)],'galv',fr((-.55,1.91,1.33),(-PI/2,0,0)),16,asim=True); lathe([(0,.012),(.03,.012),(.036,0)],'galv',fr((-.22,1.30,1.21),(0,PI,0)),16,asim=True); rbox((-.60,1.55,1.206),(.03,.26,.006),.002,'lens',asim=True,w=1.4); yaz('HİDROLİK YAĞ',.040,'beyaz',fr((-.36,1.72,1.208),(0,PI,0)),.002,1.05,asim=True,w=1.8); tube(cr([(-.20,1.30,1.20),(-.16,1.18,1.10),(-.10,1.10,.8),(0,1.02,.5)],14),.022,'siyah',10,asim=True,w=.6)
    # arka çamurluklar
    for z in arka:
        ya=[]
        for i in range(21): a=math.radians(14+i*(152/20)); d=Vector((0,math.sin(a),math.cos(a))); ya.append((Vector((0,TR,z))+d*(TR+.075),d,Vector((1,0,0))))
        supur(ya,[(.0,.63),(.010,.63),(.012,1.215),(.006,1.240),(-.026,1.242),(-.026,1.232),(.0,1.230),(.002,1.21)],'kpl',w=.9,ang=40)
        for i in(4,16): p,d,_=ya[i]; tube([(.46,.98+yk,z+(p.z-z)*.55),(p+d*-.012)+Vector((.66,0,0)),(p+d*-.012)+Vector((1.2,0,0))],.013,'galv',6,w=.6)
    for z in on[1:]:      # ikinci dümenli dingil
        ya=[]
        for i in range(25): a=math.radians(2+i*(176/24)); d=Vector((0,math.sin(a),math.cos(a))); ya.append((Vector((0,TR,z))+d*(TR+.09),d,Vector((1,0,0))))
        supur(ya,[(.0,.74),(.012,.74),(.014,1.225),(.030,1.245),(.026,1.262),(-.026,1.264),(-.026,1.252),(.0,1.250),(.002,1.21)],'kpl',w=1.,ang=40)
    za=min(arka)-TR-.12; rbox((.94,.42+k,za),(.56,.46,.012),.004,'lastik',w=.9); yaz(C_['yazi'].split()[0],.055,'beyaz',fr((.94,.40+k,za-.007),(0,PI,0)),.002,1.05,asim=True,w=1.4) if 0 else None
    # arka: çarpma çubuğu, lamba kutuları, plaka
    ZT=min(za-.06,HZ-.16); rbox((.55,.62+k,ZT-.02),(1.14,.14,.07),.014,'sasi'); rbox((.40,.80+yk,ZT+.05),(.08,.34,.10),.012,'sasi'); rbox((.88,.80+k,ZT-.005),(.54,.17,.06),.014,'siyah',w=1.1); tube(cr([(.60,.92+k,ZT-.05),(.60,.92+k,ZT-.075),(1.16,.92+k,ZT-.075),(1.16,.70+k,ZT-.075),(.60,.70+k,ZT-.075)],20),.007,'kpl',6,w=.7) if 0 else None
    for i in range(7): rbox((.14+i*.16,.62+k,ZT-.0565),(.075,.12,.003),.0,'kirmizi' if i%2 else 'beyaz',w=1.,rot=(0,0,-.35)) if i<7 and .14+i*.16<1.08 else None
    rbox((0,.80+k,ZT-.03),(.52,.115,.008),.003,'beyaz',asim=True,w=1.2); yaz({'emektar':'34 EMK 35','karaca':'06 KRC 06','sarp':'61 SRP 84','elmas':'34 V8 034','ayi':'08 AYI 66','kral':'34 KRL 34'}[AD],.085,'siyah',fr((0,.80+k,ZT-.0355),(0,PI,0)),.003,1.05,asim=True,w=1.5); rbox((0,.80+yk,ZT+.0),(.60,.15,.05),.01,'sasi',asim=True)
    # dingiller
    for z,t in AX:
        if not YENI and AD!='emektar' and t=='s': continue
        c=TR; lathe([(0,0),(.062,0),(.062,.80),(0,.80)],'sasi',fr((0,c,z),(0,PI/2,0)),16,w=.6); lathe([(.10,.60),(.20,.605),(.207,.64),(.207,.78),(.08,.80)],'celik',fr((0,c,z),(0,PI/2,0)),24,w=.6)
        for i in range(6 if t=='d' else 4): q=1.24-i*.17; rbox((.56,c+.20+yk*.3-i*.016,z),(.080,.014,q),.003,'sasi',seg=1,w=.6)
        for e in(-.06,.06): tube([(.525,c+.24,z+e),(.525,c-.08,z+e),(.595,c-.08,z+e),(.595,c+.24,z+e)],.010,'celik',6,w=.6)
        tube([(.62,c+.04,z+.12),(.50,1.0+yk,z+.22)],.026,'siyah',10,w=.7)
        if t=='d': lathe([(0,-.24),(.09,-.22),(.17,-.10),(.19,0),(.17,.10),(.09,.22),(0,.24)],'sasi',fr((0,c,z),(0,PI/2,0)),20,asim=True,w=.7); lathe([(0,.17),(.15,.16),(.17,.10)],'sasi',fr((0,c,z),(0,PI,0)),20,asim=True)
    a0=max(arka); tube([(0,.66,1.2),(0,TR+.04,a0+.2)],.045,'sasi',12,asim=True); tube([(0,TR,arka[0]-.2),(0,TR,arka[-1]+.2)],.045,'sasi',12,asim=True) if len(arka)>1 else None
    # depo, akü, hava tüpleri: ön dingil ile arka dingil arasındaki boşluğa
    if YENI or AD=='emektar':
        zu=(on[-1]-TR-.16) if len(on)>1 else 1.72; zd=max(arka)+TR+.10; bos=zu-zd; dp=min(1.30,bos-.72) if len(on)==1 else bos-.10
        if AD=='sarp':      # iki dümenli dingil arası kısa: depo ikinci dingilin arkasında
            zu=1.02-TR-.14; dp=min(1.25,zu-zd-.60)
        TZ0,TZ1=zd+.02,zd+.02+dp
        tk=yuvar([(.57,.38),(1.185,.38),(1.185,.985),(.57,.985)],.11,8); kesit=lambda d,z:[(p[0],p[1],z) for p in otele(yonlu(tk),d)]; Z_=[(.10,TZ0),(.035,TZ0+.004),(.008,TZ0+.018),(0,TZ0+.045)]; Z_=Z_+[(0,(TZ0+TZ1)/2)]+[(d,TZ0+TZ1-z) for d,z in Z_[::-1]]; vs=[p for d,z in Z_ for p in kesit(d,z)]; n=len(tk)
        mk(vs,[[i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j] for i in range(len(Z_)-1) for j in range(n)]+[list(range(n))[::-1],[(len(Z_)-1)*n+j for j in range(n)]],'parlak' if AD=='elmas' else 'alu',w=1.3,ang=40)
        for z in(TZ0+.22,TZ1-.22): q=otele(yonlu(tk),-.004); supur([(Vector((a,b,z)),(Vector((a,b,0))-Vector((.878,.69,0))).normalized(),Vector((0,0,1))) for a,b in q+q[:1]],[(-.001,-.030),(.006,-.030),(.006,.030),(-.001,.030)],'celik',kap=False,w=1.,ang=30); rbox((.52,.72,z),(.13,.52,.07),.01,'sasi')
        rbox((1.0,.996,(TZ0+TZ1)/2),(.26,.012,.30),.003,'baklava',w=1.2); C_['depo']=(TZ0,TZ1)
        zc=(TZ1+zu)/2; w_=max(.30,zu-TZ1-.10)
        if zu-TZ1>.36: rbox((.88,.78,zc),(.56,.38,w_),.03,'siyah',seg=3,w=1.1); rbox((.88,.975,zc),(.58,.03,w_+.02),.012,'kpl',w=1.); [rbox((1.165,.88,zc+d),(.016,.09,.045),.005,'galv') for d in(-w_*.3,w_*.3)]; [lathe([(0,-w_/2),(.05,-w_/2+.005),(.092,-w_/2+.03),(.10,-w_/2+.07),(.10,w_/2-.07),(.092,w_/2-.03),(.05,w_/2-.005),(0,w_/2)],'sasi',fr((x,.48,zc)),22,w=1.) for x in(.76,1.02)]
        # yan koruma: depo altı
        [tube([(1.17,yy,TZ0+.02),(1.17,yy,zu-.02)],.020,'alu',10,w=.7) for yy in(.30,)]
    lm=lambda n,c,d:rbox(c,d,.006,'lam',g=n)
    lm('la_sig',(1.07,.80+k,ZT-.040),(.11,.11,.014)); lm('la_fren',(.91,.80+k,ZT-.040),(.16,.11,.014)); lm('la_geri',(.75,.80+k,ZT-.040),(.10,.11,.014))
    for o in OB[n0:]:
        if o['g'] in('ana','kapi'): o['w']*=.80; o['g']='sas_'
# ======================= DAMPER ======================= (yerel: menteşe 0, +z öne)
def damper():
    n0=len(OB); L=L_B; H=H_B; Z0=-.36; B='boya'; IC='ic_sac'; W=1.20
    # iç kesit: ortadan kenara
    if TIP=='yarim': ic=[(0,.115),(.62,.115)]+[(.62+.50*math.sin(a),.615-.50*math.cos(a)) for a in[i/10*PI*.46 for i in range(1,11)]]+[(W-.045,H)]
    elif TIP=='kaya': ic=[(0,.115),(.86,.115),(1.03,.26),(1.10,.50),(W-.040,H)]
    elif TIP=='lux': ic=[(0,.115),(.80,.115)]+[(.80+.32*math.sin(a),.435-.32*math.cos(a)) for a in[i/7*PI*.47 for i in range(1,8)]]+[(W-.045,H)]
    else: ic=[(0,.115),(1.06,.115),(1.12,.17),(W-.045,H)]
    # dış kesit: kalınlık .014
    def ot(P,d):
        o=[]
        for i in range(len(P)):
            a=Vector(P[max(0,i-1)]); b=Vector(P[i]); c=Vector(P[min(len(P)-1,i+1)]); t=(c-a).normalized(); n=Vector((t.y,-t.x)); o.append((b.x+n.x*d if i else 0.,b.y+n.y*d))
        return o
    dis=ot(ic,.014); m=len(ic); zs=[Z0+(L-Z0)*i/14 for i in range(15)]
    def yuzey(P,mt,ters,w,cks=False):
        vs=[Vector((x,y,z)) for z in zs for x,y in P]; k=len(P); f=[[i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j] for i in range(14) for j in range(k-1)]
        return vs,([q[::-1] for q in f] if ters else f)
    # tek ağ: iç + dış + kenar (yönleri kendi içinde tutarlı)
    a,fa=yuzey(ic,IC,False,1); b,fb=yuzey(dis,B,True,1); k=m; N=len(a); F=fa+[[q+N for q in f] for f in fb]; I=[0]*len(fa)+[1]*len(fb)
    for i in(0,14): F+=[[i*k+j,i*k+j+1,N+i*k+j+1,N+i*k+j] for j in range(k-1)]; I+=[1]*(k-1)
    F+=[[i*k+k-1,(i+1)*k+k-1,N+(i+1)*k+k-1,N+i*k+k-1] for i in range(14)]; I+=[1]*14
    me=mk(a+b,F,[IC,B],w=1.15,ang=40,mi=I)
    X=lambda y:next((lerp(dis[i][0],dis[i+1][0],(y-dis[i][1])/max(1e-6,dis[i+1][1]-dis[i][1])) for i in range(m-1) if dis[i][1]<=y<=dis[i+1][1] and dis[i+1][1]>dis[i][1]+1e-5),dis[-1][0])
    # üst kuşak
    for z0,z1 in((Z0,L),): rbox((W-.020,H+.030,(z0+z1)/2),(.105,.095,z1-z0),.016,B,w=1.1,seg=3)
    # kaburgalar: dış kesit boyunca
    def kab(z,g=.05,d=.055,y0=.10,y1=H,m_=B,w=.9):
        P=[(x,y) for x,y in dis if y>=y0-1e-6 and y<=y1]; P=[(0.,dis[0][1])]+P if y0<=.12 else [(X(y0),y0)]+P; yo=[]
        for i in range(len(P)): p=Vector(P[i]); q=Vector(P[min(len(P)-1,i+1)])-Vector(P[max(0,i-1)]); q=q.normalized() if q.length>1e-6 else Vector((1,0)); yo.append((Vector((p.x,p.y,z)),Vector((q.y,-q.x,0)),Vector((0,0,1))))
        supur(yo,[(-.004,-g),(d*.8,-g*.82),(d,-g*.62),(d,g*.62),(d*.8,g*.82),(-.004,g)],m_,w=w,ang=40)
    LZ=L-.12
    if TIP=='yarim':
        for z in(Z0+.09,1.05,2.35,LZ-.10): kab(z,.065,.050)
        # uzun yan bant ve yazı zemini
        for y in(.80,): pass
        ymy=.93; my=.075
    elif TIP=='kaya':
        n=7
        for i in range(n): kab(lerp(Z0+.08,LZ,i/(n-1)),.052,.070)
        for y in(.52,.52+(H-.52)*.5): rbox((X(y)+.030,y,(Z0+L)/2),(.075,.075,L-Z0-.1),.012,B,w=.9)
        ymy=.52+(H-.52)*.25+.0; my=.075
    elif TIP=='lux':
        for z in(Z0+.09,LZ): kab(z,.075,.060)
        for y,mm in((.62,VUR if AD=='elmas' else 'krom'),(H-.10,VUR if AD=='elmas' else 'krom')): rbox((X(y)+.010,y,(Z0+L)/2),(.020,.028,L-Z0-.28),.006,mm,w=1.1)
        for i in range(9): z=lerp(Z0+.45,LZ-.35,i/8); supur([(Vector((X(y)+.0,y,z+(y-.62)*.35)),Vector((1,0,0)),Vector((0,0,1))) for y in[.66+j*(H-.80)/5 for j in range(6)]],[(-.004,-.030),(.014,-.016),(.014,.016),(-.004,.030)],B,w=.8)
        ymy=(.62+H)/2-.05; my=.05
    else:
        for i in range(8): kab(lerp(Z0+.07,LZ,i/7),.040,.050)
        rbox((X(.60)+.018,.60,(Z0+L)/2),(.045,.060,L-Z0-.08),.01,B,w=.9); ymy=.84; my=.055
    # yan yazı levhası (iki yanda da düz okunur)
    zm=(Z0+L)/2+(0 if TIP!='yarim' else .0); fw_=len(C_['yazi'])*.205+.22; boyh=.30; koyu=AD in('elmas','kral','karaca','ayi')
    rbox((X(ymy)+my,ymy,zm),(.018,.40,fw_),.006,'kpl' if not koyu else B,w=1.2) if TIP!='lux' else rbox((X(ymy)+.020,ymy,zm),(.018,.40,fw_),.006,'kpl',w=1.2)
    xm=X(ymy)+(my if TIP!='lux' else .020)+.0105
    for s in(1,-1): yaz(C_['yazi'],boyh,'bakir' if AD=='elmas' else 'krom' if AD=='kral' else 'beyaz',fr((s*xm,ymy,zm),(0,s*PI/2,0)),.004,1.06,asim=True,w=1.6)
    # ön duvar + kabin üstü saçak
    on_t=H+.06; SY={'kaya':1.95,'yarim':1.62,'lux':1.80,'kasa':H+.06}[TIP]
    if AD in('ayi','kral'): SY=min(SY,1.62)
    def duv(P,z0_,z1_,m1,m2): pass
    # ön duvar: iki yüzlü eğimsiz levha
    pr=[(0,.10),(ic[1][0],.10)]+[p for p in dis[2:]]+[(dis[-1][0],on_t),(dis[-1][0]-.10 if SY>on_t+.05 else dis[-1][0],max(on_t+.001,SY)),(0,max(on_t+.001,SY))]
    levha([[(x,y) for x,y in yonlu(pr)]],.016,IC,T(0,0,L-.012),w=1.,ang=30); levha([[(x,y) for x,y in yonlu(pr)]],.012,B,T(0,0,L+.004),w=1.,ang=30)
    for x in(.24,.62,.98): rbox((x,(.12+max(on_t,SY))/2,L+.035),(.09,max(on_t,SY)-.14,.055),.012,B,w=.8)
    for y in(.55,1.05): rbox((.54,y,L+.030),(1.08,.07,.045),.01,B,w=.8)
    if SY>on_t+.05:      # saçak: kabinin üstünü taştan korur
        E={'kaya':.80,'yarim':.50,'lux':.62}[TIP]
        if AD in('ayi','kral'): E=min(E,.40)
        rbox((.545,SY+.012,L+E/2),(1.09,.022,E),.006,B,w=1.); rbox((.545,SY-.03,L+E-.02),(1.10,.075,.045),.012,B,w=1.); [rbox((x,SY-.028,L+E/2),(.05,.05,E-.06),.01,B,w=.6) for x in(.30,.80)]
        prizma([(L,SY+.02),(L+E,SY+.02),(L+E,SY-.07),(L,on_t-.02)],1.075,1.105,.006,B,g='ana',asim=False)
        for i in range(5): rbox((.12+i*.21,SY-.03,L+E+.0035),(.10,.05,.002),0,'kirmizi' if i%2 else 'beyaz',w=1.)
    # taban altı: boyuna kirişler, traversler, kaldırma yatağı, menteşe kulakları
    rbox((.42,.045,(L+Z0)/2+.05),(.10,.10,L-Z0-.12),.012,'sasi',w=.7)
    z=Z0+.25
    while z<L-.1: xt=ic[1][0]+.04; rbox((xt/2,.078,z),(xt,.055,.055),.008,'sasi',w=.6); z+=.42
    yan([yuv([(-.10,-.07),(.10,-.07),(.18,.10),(-.18,.10)],.03),daire(0,0,.046)[::-1]],.335,.03,'sasi',g='ana',asim=False)
    # merdiven (solda önde) ve kürek
    for d in(0,.32): tube([(W+.075,.62,L-.95+d),(W+.075,H+.02,L-.95+d)],.014,'galv',8,asim=True)
    for i in range(3): tube([(W+.075,.70+i*(H-.72)/2.6,L-.95),(W+.075,.70+i*(H-.72)/2.6,L-.63)],.012,'galv',8,asim=True)
    # branda sandığı (yarim, lux)
    if TIP in('yarim','lux'): tube([(-(W-.02),H+.115,Z0+.10),(-(W-.02),H+.115,L-.10)],.050,'kpl',14,asim=True,w=.9); [tor([(.052,-.02),(.058,-.02),(.058,.02),(.052,.02)],'galv',T(-(W-.02),H+.115,z),16,g='ana') for z in(Z0+.4,L/2,L-.45)]
    # yan işaret lambaları
    for z in(.35,L*.5,L-.55): rbox((W+.034,H+.030,z),(.010,.05,.11),.003,'siyah',w=.8); rbox((W+.041,H+.030,z),(.010,.030,.085),.003,'lam',g='lb_yan')
    # ---- arka kapak: üstten menteşeli
    n1=len(OB); GY=H+.02; gz=Z0-.028
    kp=[(0,.10),(ic[1][0]+.0,.10)]+[(x-.012,y) for x,y in dis[2:]]+[(dis[-1][0]-.012,H-.03),(0,H-.03)]; levha([yonlu(kp)],.020,IC,T(0,0,gz),w=1.,ang=30); levha([yonlu(kp)],.010,B,T(0,0,gz-.015),w=1.1,ang=30)
    kv=[(x-.03,y) for x,y in dis[1:]]; cer=[(Vector((x,y,gz-.02)),Vector((0,0,-1)),Vector((n_.y,-n_.x,0)) ) for (x,y),n_ in[(kv[i],(Vector(kv[min(len(kv)-1,i+1)])-Vector(kv[max(0,i-1)])).normalized()) for i in range(len(kv))]]
    supur(cer,[(-.004,-.045),(.045,-.045),(.052,-.035),(.052,.0),(.045,.012),(-.004,.012)],B,w=1.,ang=40); rbox((.55,H-.075,gz-.045),(1.12,.09,.055),.012,B,w=1.); rbox((.40,.155,gz-.045),(.84,.09,.055),.012,B,w=1.)
    for x in(.34,.72): rbox((x,(.18+H-.1)/2,gz-.040),(.085,H-.32,.045),.012,B,w=.9)
    yan([yuv([(gz-.07,H-.10),(gz+.03,H-.10),(gz+.05,GY+.12),(gz-.05,GY+.12)],.02)],W-.09,.03,B,g='ana',asim=False); tor([(0,-.05),(.030,-.05),(.030,.05),(0,.05)],'celik',T(W-.09,GY+.07,gz)@SAG,14,g='ana',asim=False)
    yaz(C_['yazi'].split()[0],.17,'bakir' if AD=='elmas' else 'krom' if AD=='kral' else 'beyaz',fr((0,(.18+H)/2,gz-.066),(0,PI,0)),.004,1.15,asim=True,w=1.6); rbox((0,(.18+H)/2,gz-.052),(1.35 if len(C_['yazi'].split()[0])<6 else 1.5,.26,.022),.006,'kpl' if not koyu or TIP=='lux' else B,asim=True,w=1.2)
    for i in range(6): rbox((.11+i*.19,.155,gz-.0735),(.09,.07,.002),0,'kirmizi' if i%2 else 'beyaz',w=.9)
    n2=len(OB)
    for i,o in enumerate(OB[n0:],n0):
        if o['g'].startswith('lb'): continue
        o['g']='bed_' if i<n1 else 'gat_'
        if i>=n1: o.data.transform(parca.GM(T(0,-(GY+.07),-gz)))       # kapak kendi menteşesine göre
    C_['gate']=(0,GY+.07,gz)
if YENI and BOL!='govde': kabin()
if YENI and BOL!='kabin' and RES_>64 or RES_<=64 or BOL=='govde': sasi(); damper()
ADL={'ana':'ck','kapi':'kapi','sas_':'sas','bed_':'bed','gat_':'gat'}
for o in OB:
    g=o['g']
    if g=='kapi': o['g']='ck_k'
    elif g in ADL: o['g']=ADL[g]+('_a' if o['asim'] else '_s')
SOL=[k for k in{o['g'] for o in OB} if not k.endswith('_a')]
if RES_<=64:
    # tekerler yalnız önizlemede
    for z,t in AX:
        for x,e in(((1.02,.32),) if t=='s' else ((1.055,.29),(.73,.29))): D['g']='tk'; k=TR/.52; tor([(.30*k,-e/2),(.46*k,-e/2),(TR,-e/2+.05),(TR,e/2-.05),(.46*k,e/2),(.30*k,e/2)],'lastik',T(x,TR,z)@SAG,40); tor([(.30*k,-.12),(.29*k,.1),(.2*k,.02),(.1,.05),(0,.05)],'alu',T(x,TR,z)@SAG,32)
    MB=T(0,HY,HZ)@RX(-float(os.environ.get('KALK','0'))); Y={}
    for g in{o['g'] for o in OB}:
        M=[I4]
        if g.startswith(('bed','lb_')): M=[MB]
        if g.startswith('gat'): M=[MB@T(*C_['gate'])@RX(float(os.environ.get('KALK','0'))*.95)]
        Y[g]=M if g.endswith('_a') else M+[parca.Matrix.Scale(-1,4,(1,0,0))@q for q in M]
    dz=1.4 if AD in('ayi','kral') else 0
    if AD in('ayi','kral'): onizle(O_,[((6.6,2.9,-6.6),(0,1.4,-1.0),38),((7.4,2.6,2.8),(0,1.4,-.6),38),((3.2,4.6,3.6),(0,1.6,-.8),36),((-6.6,2.9,-6.6),(0,1.4,-1.0),38)],Y,SPP_,cam=('cam_on','cam_kapi'),W=1100,H=760)
    else: onizle(O_,[((5.6,2.5,9.6),(0,1.55,.9),42),((8.6,2.4,.6),(0,1.6,.4),38),((-5.8,3.2,-7.6),(0,1.5,-.8),40),((2.2,1.75,8.4),(.25,1.55,3.6),52),((3.4,5.4,-.2),(0,1.7,-1.),34),((3.2,2.6,2.8),(1.0,1.6,1.6),32)],Y,SPP_,cam=('cam_on','cam_kapi'),W=1100,H=760)
else:
    import json
    Y={}
    for g in{o['g'] for o in OB}:
        if g.startswith(('bed','lb_')): Y[g]=[T(0,HY,HZ)]
        elif g.startswith('gat'): Y[g]=[T(0,HY,HZ)@T(*C_['gate'])]
    pisir_hepsi(O_,AD+'_'+BOL,RES_,SPP_,Y,cam=('cam_on','cam_kapi'),ayna=SOL)
print('OLCU',AD,{'hy':HY,'hz':HZ,'L':L_B,'H':H_B,'gate':[round(q,4) for q in C_.get('gate',())],'depo':[round(q,3) for q in C_.get('depo',())]})
