# kabin2.py içine girer: torpidonun arkasındaki sac, iki parçalı cam direği ve kabine özel eşyalar
E2=Q.get('ek2',()); ES=1
rbox((0,1.46,2.72),(2.36,.62,.24),.02,'siyah',w=.3)
XR=Matrix.Rotation(-math.pi/2,4,'X'); UP=(-math.pi/2,0,0)
if Q.get('bol'):
    a,b_=Vector(WB(0)),Vector(WT(0)); d=(b_-a); n=12
    for w_,dz,m_ in((.052,.0,Q.get('cer','siyah')),(.074,.014,'lastik')):
        vs=[];fs=[]
        for i in range(n+1):
            p=a.lerp(b_,-.04+1.08*i/n)
            for q,z in((-w_/2,.02),(-w_/2*.8,-.018),(w_/2*.8,-.018),(w_/2,.02)): vs.append((q,p.y,p.z+z+dz))
        for i in range(n):
            for j in range(4): k=i*4+j;l=i*4+(j+1)%4; fs.append([k,l,l+4,k+4])
        mk('orta_direk',vs,fs,m_,w=.9,ang=40)
    for s in(-1,1):      # cam lastiği: her camın çevresi
        P=[]
        for t in range(41):
            u=t/40*4; x0,x1=(.035,1.06); 
            if u<1: x,y=lerp(x0,x1,u),.05
            elif u<2: x,y=x1,lerp(.05,.95,u-1)
            elif u<3: x,y=lerp(x1,x0,u-2),.95
            else: x,y=x0,lerp(.95,.05,u-3)
            p=Vector(WB(s*x)).lerp(Vector(WT(s*x)),y); P.append((p.x,p.y,p.z-.004))
        tube(P[:-1],.010,'lastik',7,True,w=.7)
def vida(p,rot,m='metal',r=.006): lathe([(.0,r*.8),(r,r*.6),(r*1.15,0)],m,fr(p,rot),8,w=1)
def radyo(F,w,h,d,ek='yesilL',tel=1):      # telsiz: gövde, ekran, düğmeler, ahize ve kıvrımlı kablo
    rbox((0,0,-d/2),(w,h,d),.008,'siyah',F=F,w=1.3); rbox((0,0,.002),(w*.96,h*.9,.006),.003,'ust',F=F,w=1.3); rbox((-w*.10,h*.12,.006),(w*.42,h*.42,.004),.002,ek,F=F,w=1.6)
    for x in(-w*.40,w*.38): lathe([(h*.19,0),(h*.18,.018),(h*.13,.021),(.0,.021)],'siyah',F@Matrix.Translation((x,0,.005)),24,w=1.6)
    for i in range(6): rbox((-w*.28+i*w*.075,-h*.25,.007),(w*.055,h*.13,.007),.002,'siyah' if i%3 else 'ikon',F=F,seg=1,w=1.8)
    rbox((w*.22,h*.05,.006),(w*.10,h*.5,.003),.001,'siyah',F=F,seg=1,w=1.3)
if 'tavanradyo' in E2:
    F=fr((-.06 if ST=='karakurt' else -.30,YT-.155,2.30),(-.10,math.pi,0)); rbox((0,.02,-.09),(.34,.15,.20),.012,'panel',F=F,w=1); radyo(F@Matrix.Translation((0,-.0,.012)),.27,.085,.10)
    for s in(-1,1): vida(tuple(F@Vector((s*.155,.075,.012))),(-.1,math.pi,0))
    K_=F@Vector((.17,-.04,.02)); L_=K_+Vector((.0,-.26,-.02)); rbox(tuple(L_),(.055,.085,.032),.012,'siyah',rot=(-.1,0,.1),w=1.3)
    P=[]
    for i in range(181): t=i/180; a_=t*20*math.tau; c=K_.lerp(L_+Vector((0,-.045,0)),t)+Vector((.05*math.sin(t*math.pi),-.13*t*(1-t)*2,-.03*math.sin(t*math.pi))); P.append(c+Vector((math.cos(a_)*.0065,0,math.sin(a_)*.0065)))
    tube(P,.0022,'siyah',5,w=.5)
if 'teyp' in E2 or 'telsizT' in E2:
    F=fr((.02,YT-.165,2.185),(-.38,math.pi,0)); radyo(F,.23,.068,.05,'mavi' if 'teyp' in E2 else 'yesilL')
if 'perde' in E2:      # ön camın üstünde püsküllü perde
    vs=[];fs=[];N=132
    for i in range(N+1):
        x=-1.04+2.08*i/N; q=Vector(WT(x)); sk=.085+.045*abs(math.sin(i/N*math.pi*9)); D_=-.11*(abs(x)/XW)**3; q=Vector((x,YT-.20,2.47+D_))
        for y,z in((.02,.0),(.0,-.008),(-sk*.55,-.012),(-sk,-.008)): vs.append((x,q.y+y-.005,q.z+z+.006*math.sin(i*1.9)))
    for i in range(N):
        for j in range(3): a=i*4+j; fs.append([a,a+1,a+5,a+4])
    mk('onperde',vs,fs,'perde',w=1.1,ang=70); tube([(vs[i*4+3][0],vs[i*4+3][1],vs[i*4+3][2]) for i in range(0,N+1)],.0042,'puskul',5,w=.7)
    for i in range(0,N+1,3):
        x,y,z=vs[i*4+3]; lathe([(.0,.006),(.006,.004),(.006,-.002),(.0032,-.006),(.0085,-.034),(.0,-.033)],'puskul',fr((x,y-.006,z),UP),7,w=.8)
if 'cay' in E2:        # orta konsolda tabağıyla ince belli bardak
    rbox((-.20,1.60,1.80),(.46,.10,.56),.04,'ust',w=1); F=fr((-.10,1.652,1.86),UP)
    lathe([(.0,.0),(.040,.0),(.052,.009),(.050,.011),(.036,.004),(.0,.004)],'kizilT',F,30,w=1.3); lathe([(.0,.006),(.020,.006),(.0225,.026),(.0175,.046),(.0200,.066),(.0,.066)],'cayR',F,26,w=1.5); lathe([(.0215,.006),(.024,.026),(.0190,.046),(.0245,.080)],'camg',F,26,g='kb_cam'); tube([(-.06,1.662,1.885),(-.125,1.664,1.90)],.0018,'krom',6,w=1)
    for x in(-.22,-.33): lathe([(.044,.0),(.044,.004),(.037,.004),(.036,-.010),(.0,-.012)],'siyah',fr((x,1.652,1.82),UP),26,w=1.1)
    lathe([(.0,.0),(.024,.0),(.024,.012),(.0,.013)],'metal',fr((-.155,1.652,1.70),UP),20,w=1.2)
if 'tup' in E2:
    F=fr((.98,1.17,2.20),UP); lathe([(.0,.0),(.050,.0),(.053,.02),(.053,.27),(.040,.315),(.016,.33),(.016,.36),(.0,.36)],'kirmizi',F,26,w=1.1); lathe([(.0535,.10),(.0537,.20)],'beyaz',F,26,w=1); rbox((.98,1.545,2.18),(.03,.02,.10),.005,'siyah',w=1); tube(cr([(.96,1.52,2.18),(.91,1.48,2.16),(.915,1.28,2.16)],12),.008,'lastik',8); [tube([(.98+math.cos(i/20*math.tau)*.056,yy,2.20+math.sin(i/20*math.tau)*.056) for i in range(20)],.004,'metal',5,True) for yy in(1.26,1.40)]
if 'kasa' in E2:       # koltuklar arasındaki sert plastik sandık
    c=(-.16,1.545,1.62); rbox(c,(.44,.20,.52),.022,'sandik',w=1.1); rbox((c[0],c[1]+.105,c[2]),(.455,.028,.535),.012,'sandik',w=1.3)
    for x in(-.12,.12): rbox((c[0]+x,c[1]+.06,c[2]+.265),(.05,.075,.016),.004,'siyah',w=1.2)
    for i in range(4): rbox((c[0]-.13+i*.085,c[1]+.121,c[2]-.02),(.030,.006,.36),.003,'sandik',w=1)
    for x in(-.10,.08): lathe([(.044,.0),(.044,.005),(.037,.005),(.036,.001),(.0,.0)],'siyah',fr((c[0]+x,c[1]+.119,c[2]+.17),UP),26,w=1)
if 'sise' in E2:       # su şişesi
    F=fr((-.08 if ST=='karakurt' else -.26,1.665,1.79),UP); lathe([(.0,.0),(.030,.0),(.033,.012),(.033,.05),(.030,.058),(.033,.066),(.033,.12),(.031,.127),(.033,.134),(.032,.17),(.014,.205),(.0135,.222)],'camg',F,30,g='kb_cam'); lathe([(.0334,.07),(.0336,.118)],'mavi',F,30,w=1.4); lathe([(.0155,.216),(.0155,.234),(.0,.236)],'beyaz',F,20,w=1.2)
if 'termos2' in E2 or 'termos' in E2:
    x_=(-.08,1.665,1.79) if ST=='tatrak' else (-.13,1.60,1.86)
    if ST!='tatrak': rbox((-.16,1.55,1.84),(.42,.11,.52),.04,'alt',w=1); lathe([(.046,.0),(.046,.005),(.039,.005),(.038,-.010),(.0,-.012)],'siyah',fr((-.26,1.607,1.88),UP),26,w=1.1)
    F=fr(x_,UP); lathe([(.0,.0),(.034,.0),(.037,.014),(.037,.17),(.034,.185),(.0,.186)],'metal',F,32,w=1.3); lathe([(.0362,.182),(.037,.188),(.036,.236),(.030,.246),(.0,.247)],'siyah',F,32,w=1.3)
if 'tutamak' in E2: tube(cr([(-1.06,2.06,2.60),(-1.06,2.16,2.545),(-1.02,2.20,2.52),(-.50,2.20,2.52),(-.46,2.16,2.545),(-.46,2.06,2.60)],24),.013,'siyah',10,w=1) if 0 else None
if 'fan' in E2:        # tel kafesli vantilatör
    F=fr((0,2.66,2.36),(.12,math.pi,0)) if ST=='riverland' else fr((-.62,2.235,2.46),(-.05,math.pi+.30,0)); r0=.085
    lathe([(.0,-.075),(.026,-.072),(.030,-.040),(.026,-.012),(.0,-.010)],'krom' if ST=='riverland' else 'siyah',F,22,w=1.3)
    for z_,rr in((.0,1.),(.024,.97),(.038,.72),(.044,.44),(.046,.18)): tube([F@Vector((math.cos(i/36*math.tau)*r0*rr,math.sin(i/36*math.tau)*r0*rr,z_)) for i in range(36)],.0016,'krom',5,True,w=.8)
    for i in range(16): a=i/16*math.tau; tube([F@Vector((math.cos(a)*r0*q,math.sin(a)*r0*q,z_)) for q,z_ in((1.,.0),(.97,.024),(.72,.038),(.44,.044),(.12,.046))],.0011,'krom',4,w=.6)
    for i in range(4):
        vs=[];fs=[]
        for j in range(9):
            t=j/8; q=lerp(.016,r0*.88,t); w_=.55*math.sin(math.pi*min(1,.25+t*.62)); 
            for k in(-1,0,1): a=i*math.pi/2+k*w_*.62; vs.append(tuple(F@Vector((math.cos(a)*q,math.sin(a)*q,.014+k*.009))))
        for j in range(8):
            for k in range(2): a=j*3+k; fs.append([a,a+1,a+4,a+3])
        mk('kanat',vs,fs,'metal' if ST=='riverland' else 'mavi2',w=1,ang=80)
    if ST=='riverland': tube([(0,2.71,2.40),(0,2.86,2.46)],.007,'krom',8)
    else: tube([(-.62,2.05,2.50),(-.62,2.12,2.50),(-.62,2.17,2.485)],.008,'metal',8); lathe([(.0,.018),(.030,.014),(.040,.0)],'siyah',fr((-.62,2.045,2.50),UP),22,w=1)
if 'kapitone' in E2:   # düğmeli kapitone tavan
    N=72;M_=46;vs=[];fs=[]
    for i in range(N+1):
        x=-1.08+2.16*i/N
        for j in range(M_+1):
            z=.88+1.28*j/M_; a=math.remainder(x+z,.16); b=math.remainder(x-z,.16); h=.020*(1-math.exp(-(a/.030)**2))*(1-math.exp(-(b/.030)**2)); vs.append((x,YT-.016-.10*(abs(x)/XW)**6-h,z))
    for i in range(N):
        for j in range(M_): a=i*(M_+1)+j; fs.append([a,a+1,a+M_+2,a+M_+1])
    mk('kapitone',vs,fs,'tavan',w=.8,ang=80)
    for i in range(-7,8):
        for j in range(5,14):
            if (i+j)%2==0: x,z=i*.08*1.0,j*.08*2-.0; 
            if (i+j)%2==0 and .9<z<2.14 and 0: lathe([(.0,.006),(.007,.003),(.008,.0)],'deri',fr((x,YT-.02,z),(math.pi/2,0,0)),8)
if 'fincan' in E2:
    rbox((-.17,1.56,1.80),(.40,.10,.52),.04,'ust',w=1); F=fr((-.08,1.612,1.76),UP); lathe([(.0,.0),(.028,.0),(.036,.012),(.037,.075),(.034,.076),(.033,.014),(.0,.010)],'beyaz',F,28,w=1.3); lathe([(.0,.060),(.034,.060)],'cayR',F,24,w=1.2); tube(cr([(-.045,1.672,1.76),(-.022,1.668,1.76),(-.018,1.645,1.76),(-.046,1.628,1.76)],12),.005,'beyaz',8,w=1)
    for x in(-.18,-.28): lathe([(.044,.0),(.044,.005),(.037,.005),(.036,-.010),(.0,-.012)],'krom',fr((x,1.612,1.84),UP),26,w=1.1)
if 'fener' in E2:      # orta direkte asılı minik fener
    tube([(0,2.70,2.555),(0,2.62,2.545)],.0016,'siyah',5,g='kb_sus'); F=fr((0,2.545,2.545),UP); lathe([(.0,-.035),(.020,-.034),(.022,-.026),(.014,-.022)],'tunc',F,16,g='kb_sus',w=1.4); lathe([(.013,-.022),(.016,.0),(.013,.022)],'ikon',F,16,g='kb_sus',w=1.4); lathe([(.016,.022),(.018,.028),(.010,.040),(.006,.052),(.0,.054)],'tunc',F,16,g='kb_sus',w=1.4); [tube([F@Vector((math.cos(i*math.pi/2)*.017,math.sin(i*math.pi/2)*.017,z_)) for z_ in(-.026,0,.026)],.0014,'tunc',5,g='kb_sus') for i in range(4)]
if 'kamera' in E2: rbox((-.02,2.80,2.50),(.13,.075,.09),.018,'siyah',w=1.1,seg=3); rbox((.96,2.40,2.50),(.105,.30,.030),.010,'siyah',rot=(-.32,.45,0),w=1.1,seg=3); rbox((.955,2.40,2.484),(.090,.275,.004),.003,'aynacam',rot=(-.32,.45,0),w=1.2)
if 'pano' in E2:       # yolcu koltuğunda klipsli evrak
    rbox((-.17,1.55,1.80),(.40,.11,.52),.04,'alt',w=1); F=fr((-.17,1.612,1.74),(-math.pi/2+.04,.12,0)); rbox((0,0,0),(.23,.32,.006),.003,'ahsap',F=F,w=1.1); rbox((0,-.008,.004),(.205,.285,.001),0,'kagit',F=F,seg=1,w=1.4); rbox((0,.14,.010),(.09,.028,.014),.004,'krom',F=F,w=1.2); [rbox((-.01*(i%2),.095-i*.018,.0048),(.165-.03*(i%3),.003,.0004),0,'siyah',F=F,seg=1,w=1.4) for i in range(11)]; tube([F@Vector((.07,-.12,.011)),F@Vector((.09,.02,.011))],.004,'mavi',8,w=1)
if 'ogs' in E2: rbox((-.30,2.735,2.50),(.07,.25,.05),.012,'metal',rot=(-.35,0,0),w=1); rbox((-.52,2.10,2.52),(.045,.085,.035),.010,'siyah',w=1.1,seg=3)
