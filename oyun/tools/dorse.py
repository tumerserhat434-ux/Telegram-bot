# Açık sal dorse: ayrıntılı çelik şasi + ahşap güverte; Poly Haven fotoğraf dokuları ve pişmiş ışık -> dorse.glb, dorse_{a,n,r,l}
# kullanım: python dorse.py <doku kökü> <çıktı> [çözünürlük] [örnek]
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pisir import *
import random
A,O=sys.argv[1:3]; RES=int(sys.argv[3]) if len(sys.argv)>3 else 2048; SPP=int(sys.argv[4]) if len(sys.argv)>4 else 96; rnd=random.Random(3)
# --- malzeme: fotoğraf dokusu (kutu izdüşüm) + kenar aşınması + pas + çamur tozu
def foto(t,n,kind,sc_,co,nc=False,don=0):
    q=t.nodes.new('ShaderNodeTexImage'); p=f'{A}/{n}/1k/{n}_{kind}_1k.jpg'; q.image=bpy.data.images.load(p,check_existing=True); q.projection='BOX'; q.projection_blend=.15
    if nc: q.image.colorspace_settings.name='Non-Color'
    m=t.nodes.new('ShaderNodeMapping'); m.inputs['Scale'].default_value=(1/sc_,)*3; m.inputs['Rotation'].default_value=(0,0,don); t.links.new(co,m.inputs[0]); t.links.new(m.outputs[0],q.inputs[0]); return q.outputs[0]
def mat(n,c,r=.5,m=0,tex=None,ts=1.,guc=.6,pas=.5,boya=0,ton=None):
    M=bpy.data.materials.new(n); M.use_nodes=True; t=M.node_tree; N=t.nodes; L=t.links; b=N['Principled BSDF']; tc=N.new('ShaderNodeTexCoord').outputs['Object']; b.inputs['Roughness'].default_value=.8
    def nz(s,d=8,ro=.6): q=N.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=s; q.inputs['Detail'].default_value=d; q.inputs['Roughness'].default_value=ro; L.new(tc,q.inputs['Vector']); return q.outputs['Fac']
    def mr(v,a,b_,c_=0,d=1): q=N.new('ShaderNodeMapRange'); q.interpolation_type='SMOOTHSTEP'; L.new(v,q.inputs['Value']); [setattr(q.inputs[k],'default_value',x) for k,x in(('From Min',a),('From Max',b_),('To Min',c_),('To Max',d))]; return q.outputs[0]
    def mt(op,x,y):
        q=N.new('ShaderNodeMath'); q.operation=op; q.use_clamp=op!='MULTIPLY'
        for i,v in enumerate((x,y)): (L.new(v,q.inputs[i]) if not isinstance(v,(int,float)) else setattr(q.inputs[i],'default_value',v))
        return q.outputs[0]
    def mx(f,x,y,bt='MIX'):
        q=N.new('ShaderNodeMix'); q.data_type='RGBA'; q.blend_type=bt
        for k,v in(('Factor',f),('A',x),('B',y)): 
            i=q.inputs[k] if k!='Factor' else q.inputs[0]; i=[s for s in q.inputs if s.name==k and (s.type=='RGBA' if k!='Factor' else s.type=='VALUE')][0]; (L.new(v,i) if not isinstance(v,(int,float,tuple)) else setattr(i,'default_value',v))
        return [s for s in q.outputs if s.type=='RGBA'][0]
    ge=N.new('ShaderNodeNewGeometry'); sp=N.new('ShaderNodeSeparateXYZ'); L.new(ge.outputs['Position'],sp.inputs[0]); sn=N.new('ShaderNodeSeparateXYZ'); L.new(ge.outputs['Normal'],sn.inputs[0])
    col=lin(c); n1=nz(2.3); n2=nz(19,10,.7); n3=nz(75,6)
    if tex:
        dn=math.pi/2 if 'plank' in tex else 0; f=foto(t,tex,'diff',ts,tc,False,dn); 
        if ton: g=N.new('ShaderNodeRGBToBW'); L.new(f,g.inputs[0]); q=N.new('ShaderNodeMath'); q.operation='MULTIPLY'; L.new(g.outputs[0],q.inputs[0]); q.inputs[1].default_value=ton; cc=N.new('ShaderNodeCombineColor'); [L.new(q.outputs[0],i) for i in cc.inputs[:3]]; f=mx(1.,cc.outputs[0],col,'MULTIPLY')
        col=f
    else: col=mx(mr(n1,.3,.75,0,.55),col,tuple(x*.72 for x in col[:3])+(1,)); col=mx(mr(n3,.35,.7,0,.18),col,tuple(min(1,x*1.7+.01) for x in lin(c)[:3])+(1,))
    # pas: dışbükey kenarlar + gürültü lekeleri; altında fotoğraf pası
    ed=mr(ge.outputs['Pointiness'],.53,.62); ch=mt('ADD',mt('MULTIPLY',ed,mr(n2,.50,.62)),mt('MULTIPLY',mr(n2,.655,.69),mr(n1,.60,.70))); ch=mt('MULTIPLY',ch,pas)
    ru=mx(.6,foto(t,'rusty_metal_02','diff',.9,tc),lin('5a3018')); col=mx(ch,col,ru) if pas else col
    ak=N.new('ShaderNodeTexNoise'); ak.inputs['Scale'].default_value=9; mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,.06); L.new(tc,mp.inputs[0]); L.new(mp.outputs[0],ak.inputs['Vector']); kir=mt('MULTIPLY',mr(ak.outputs['Fac'],.52,.72),.30)      # akıntı izi
    al=mt('MULTIPLY',mr(sp.outputs['Z'],1.25,.35),mr(n1,.25,.7,.35,.95)); du=mt('MULTIPLY',mr(sn.outputs['Z'],.4,.95),mr(n2,.4,.62,.1,.45)); toz=mt('MULTIPLY',mt('MAXIMUM',mt('MAXIMUM',al,du),kir),.62 if not tex or 'plank' not in tex else .22)
    col=mx(toz,col,mx(n2,lin('4a3a29'),lin('7a654b'))); L.new(col,b.inputs['Base Color'])
    if tex:
        nm=N.new('ShaderNodeNormalMap')
        h=foto(t,tex,'disp',ts,tc,True,dn) if os.path.exists(f'{A}/{tex}/1k/{tex}_disp_1k.jpg') else f; B=N.new('ShaderNodeBump'); B.inputs['Strength'].default_value=guc; B.inputs['Distance'].default_value=.006; L.new(h,B.inputs['Height']); L.new(B.outputs[0],b.inputs['Normal'])
    else: B=N.new('ShaderNodeBump'); B.inputs['Strength'].default_value=.35; B.inputs['Distance'].default_value=.0016; L.new(mt('SUBTRACT',mt('MULTIPLY',n3,.35),ch),B.inputs['Height']); L.new(B.outputs[0],b.inputs['Normal'])
    # pürüz / metal / boya maskesi (ışıma olarak pişer)
    R=mt('MAXIMUM',mt('ADD',mt('MULTIPLY',n2,.18),r-.09),mt('MULTIPLY',mt('MAXIMUM',ch,toz),.92)); kl=mt('SUBTRACT',1.,mt('MAXIMUM',ch,toz)); cc=N.new('ShaderNodeCombineColor'); L.new(R,cc.inputs[0]); L.new(mt('MULTIPLY',kl,m),cc.inputs[1]); L.new(mt('MULTIPLY',kl,boya),cc.inputs[2]); e=N.new('ShaderNodeEmission'); e.name='rm'; L.new(cc.outputs[0],e.inputs[0])
    MT[n]=M; return M
mat('boya','24456b',.36,.0,pas=1.,boya=1); mat('sasi','24272b',.5,.1,pas=.9); mat('celik','8d9296',.42,.85,pas=.75); mat('galv','b4b8ba',.45,.35,pas=.25); mat('siyah','17181a',.6,0,pas=0); mat('lastik','161616',.9,0,pas=0); mat('ahsap','8a6a48',.82,0,'weathered_planks',1.35,.9,pas=0); mat('ahsap2','7d5c3b',.82,0,'brown_planks_03',1.5,.9,pas=0)
mat('kontra','6b4a30',.7,0,'raw_plank_wall',1.6,.6,pas=0); mat('kirmizi','a81f18',.4,0,pas=.1); mat('beyaz','d8d6cd',.4,0,pas=.1); mat('sari','d8a51c',.4,0,pas=.1); mat('serit_s','e6b21a',.25,0,pas=0); mat('serit_k','b3140f',.25,0,pas=0); mat('serit_b','e9e9e4',.25,0,pas=0); mat('baklava','8a8d8f',.45,.8,'metal_plate',.9,.8,pas=.2,ton=1.7); mat('aku','20262b',.5,0,pas=0); mat('hort_k','a3241c',.45,0,pas=0); mat('hort_s','caa21d',.45,0,pas=0); mat('hort_m','232d3a',.45,0,pas=0)
T=1.375; ZF,ZR=5.40,-5.48; HW=1.25
R90=Matrix.Rotation(math.pi/2,4,'Y')      # yerel xy -> (z ekseni boyunca, y): levha/ekstru yüzünü yana çevirir
yan=lambda x:Matrix.Translation((x,0,0))@Matrix(((0,0,1,0),(0,1,0,0),(1,0,0,0),(0,0,0,1)))      # yerel (a,b,c) -> (x+c, b, a)
# --- güverte: boyuna kalaslar (arka yarı modellenir; ön yarı 180 derece dönmüş kopyası)
W=.198; NP=12
for i in range(NP):
    x=-HW+.062+(i+.5)*W*(2*HW-.124)/(NP*W); z=ZR+.06; k0=rnd.uniform(1.2,2.9); cuts=[z,z+k0,0.0] if k0<4.6 else [z,0.]
    if rnd.random()<.6: cuts=[z,z+k0,z+k0+rnd.uniform(1.6,2.2),0.] if z+k0+2.3<-.4 else cuts
    for a,b in zip(cuts,cuts[1:]):
        h=rnd.uniform(-.004,.003); rbox((x,T-.022+h,(a+b)/2),((2*HW-.124)/NP-.007,.044,b-a-.006),.004,'ahsap' if rnd.random()<.7 else 'ahsap2',rot=(rnd.uniform(-.0006,.0006),0,rnd.uniform(-.008,.008)),g='guv',seg=1,w=1.15,asim=True)
        for zz in(a+.06,b-.06):
            for s in(-1,1): lathe([(.0,.0025),(.007,.002),(.0085,-.002)],'celik',fr((x+s*.05,T+h,zz),(-math.pi/2,0,0)),8,g='guv',asim=True,w=.8)
for z in(-4.62,-2.75,-.93):      # gömme bağlama kanalı ve halkalar
    rbox((0,T+.0015,z),(2.36,.007,.085),.002,'celik',g='guv',seg=1,asim=True,w=1.1)
    for x in(-1.0,-.45,.45,1.0): lathe([(.036,.0015),(.042,.006),(.036,.0075),(.031,.004),(.029,-.004),(.0,-.004)],'galv',fr((x,T+.003,z),(-math.pi/2,0,0)),20,g='guv',asim=True); tube([(x+math.cos(a)*.021,T+.004,z+math.sin(a)*.021) for a in[i/14*math.tau for i in range(14)]],.0045,'celik',6,True,g='guv',asim=True)
# --- yan kuşak (C profil), kazık yuvaları, ip kancaları, işaret bandı  [x>0 yarısı; öbür yan aynası]
P=[(1.188,T+.006),(1.246,T+.006),(1.25,T+.002),(1.25,T-.158),(1.246,T-.164),(1.196,T-.164),(1.196,T-.157),(1.241,T-.157),(1.241,T-.006),(1.188,T-.006)]; ekstru(P,ZR,ZF,'boya',w=1.25,ang=25)
for z in[-5.22+i*.905 for i in range(12)]:
    F=fr((1.262,T-.078,z)); rbox((0,0,0),(.03,.13,.105),.006,'boya',F=F,seg=1,w=1.1); rbox((0,.066,0),(.018,.004,.07),0,'siyah',F=F,seg=1); 
    for a in(-.04,.04): lathe([(.0,.006),(.008,.005),(.009,0)],'celik',F@Matrix.Translation((.015,-.045,a))@Matrix.Rotation(math.pi/2,4,'Y'),6)
for z in[-4.77+i*.905 for i in range(11)]: tube(cr([(1.236,T-.15,z-.045),(1.25,T-.19,z-.04),(1.258,T-.205,z),(1.25,T-.19,z+.04),(1.236,T-.15,z+.045)],10),.0075,'celik',6)
for i in range(24): 
    z=ZR+.16+i*.455
    if all(abs(z-(-5.22+j*.905))>.10 for j in range(12)): rbox((1.2512,T-.112,z),(.0016,.05,.26),0,'serit_s',seg=1,w=1.2)
for z in(-3.05,.55,4.05): rbox((1.258,T-.045,z+.225),(.014,.038,.10),.005,'siyah')      # yan işaret lambası yuvası
# çektirme ırgatları
for z in(-3.86,-2.05,1.57,3.38):
    F=fr((1.15,T-.215,z)); rbox((.05,.01,-.045),(.09,.11,.007),.002,'celik',F=F,seg=1); rbox((.05,.01,.045),(.09,.11,.007),.002,'celik',F=F,seg=1); lathe([(.0,-.055),(.022,-.055),(.022,-.04),(.03,-.036),(.03,.036),(.022,.04),(.022,.07),(.0,.07)],'galv',F@Matrix.Translation((.05,-.012,0)),16); lathe([(.034,.0),(.034,.008),(.02,.009)],'galv',F@Matrix.Translation((.05,-.012,.05)),12); rbox((.05,-.012,0),(.066,.066,.06),.03,'hort_s',F=F,w=.8)
# --- ana kirişler: önde boyun, arkada derin gövde; delikli gövde sacı
yb=lambda z: 1.09 if z>3.2 else lerp(1.09,.86,min(1,(3.2-z)/.75)) if z>-1.6 else .86
N=[(ZR+.05),-1.6,2.45,3.2,5.2]; top=T-.10
out=[(z,yb(z)) for z in N]+[(5.2,top),(ZR+.05,top)]; hol=[daire(z,1.06,.062) for z in(-4.35,-3.05,-1.7,-1.1,-.5,.1,.7,1.3,1.9)]
levha([out]+[h[::-1] for h in hol],.010,'sasi',yan(.47),w=.9,ang=30)
for a,b in zip(N,N[1:]): 
    for y0,y1 in((yb(a),yb(b)),(top,top)): d=Vector((0,y1-y0,b-a)); rbox((.47,(y0+y1)/2,(a+b)/2),(.14,.016,d.length+.004),.003,'sasi',rot=(-math.atan2(y1-y0,b-a),0,0),seg=1)
for z in(-4.7,-3.7,-2.7,-1.4,-.8,-.2,.4,1.0,1.6,2.2,3.0,3.9): rbox((.505,(yb(z)+top)/2,z),(.055,top-yb(z)-.02,.008),0,'sasi',seg=1,w=.7)
# enine traversler + konsollar (üçgen, delikli)
for i,z in enumerate([ZR+.32+j*.505 for j in range(21)]):
    rbox((.235,T-.095,z),(.47,.09,.05),.004,'sasi',seg=1,w=.6); L_=[(.475,T-.052),(1.196,T-.052),(1.196,T-.125),(.475,T-.235)]; levha([L_,daire(.66,T-.128,.034,10)[::-1],daire(.84,T-.112,.024,10)[::-1]],.007,'sasi',fr((0,0,z)),w=.75); rbox((.835,T-.049,z),(.72,.007,.055),.001,'sasi',seg=1,w=.6)
# --- dingiller, trailing arm, hava körüğü, amortisör, fren
for z in(-2.4,-3.7,-5.0):
    lathe([(.0,.0),(.062,.0),(.062,.80),(.0,.80)],'sasi',fr((0,.52,z),(0,math.pi/2,0)),18,w=.7); lathe([(.10,.60),(.205,.605),(.212,.64),(.212,.80),(.2,.81),(.08,.81)],'celik',fr((0,.52,z),(0,math.pi/2,0)),28,w=.6)
    tube(cr([(.47,.80,z+.56),(.47,.70,z+.42),(.47,.63,z+.1),(.47,.60,z-.1),(.47,.61,z-.34)],14),.034,'sasi',8); rbox((.47,.75,z+.56),(.10,.24,.13),.01,'sasi'); lathe([(.0,-.07),(.028,-.07),(.028,.07),(.0,.07)],'celik',fr((.47,.80,z+.56),(0,math.pi/2,0)),10)
    for c in(-.05,.05): tube([(.44+0,.61,z+c),(.44,.44,z+c),(.50,.44,z+c),(.50,.61,z+c)],.009,'celik',6)
    lathe([(.0,.0),(.075,.0),(.08,.03),(.105,.05),(.118,.085),(.105,.115),(.098,.12),(.108,.135),(.118,.165),(.105,.195),(.08,.205),(.075,.22),(.0,.22)],'lastik',fr((.47,.635,z-.34),(-math.pi/2,0,0)),22)
    tube([(.40,.60,z-.12),(.40,.90,z+.10)],.022,'siyah',10); tube([(.40,.72,z-.03),(.40,.92,z+.115)],.031,'sasi',10)
    lathe([(.0,.0),(.07,.0),(.078,.02),(.078,.05),(.085,.055),(.085,.065),(.078,.07),(.078,.12),(.05,.14),(.0,.14)],'sasi',fr((.29,.60,z+.12),(0,0,0)),18); tube(cr([(.29,.64,z+.28),(.25,.80,z+.3),(.2,.9,z+.1)],10),.009,'hort_m',6)
# --- çamurluklar: tek parça yarım kemer, kıvrık kenar; paçalık
for z in(-2.4,-3.7,-5.0):
    vs=[];fs=[];n=30; pr=[(.705,-.03),(.705,0),(1.235,0),(1.25,-.006),(1.255,-.04),(1.247,-.04),(1.242,-.012),(1.23,-.008),(.712,-.008),(.712,-.03)]
    for i in range(n+1):
        a=math.radians(8+164*i/n); 
        for x,d in pr: r=.615+d; vs.append((x,.50+math.sin(a)*r,z+math.cos(a)*r))
    k=len(pr)
    for i in range(n):
        for j in range(k): a=i*k+j;b=i*k+(j+1)%k; fs.append([a,b,b+k,a+k])
    mk(vs,fs,'siyah',w=1.,ang=40)
    for q in(-.3,.3): tube([(.5,.98,z+q),(.72,1.06,z+q),(1.2,1.06,z+q)],.014,'celik',8)
rbox((.98,.40,-5.655),(.52,.42,.012),.003,'lastik',rot=(.04,0,0),w=1.1); rbox((.98,.605,-5.652),(.54,.03,.022),.004,'galv')
# --- dayama ayağı, dişli kutusu
rbox((.60,.86,2.55),(.13,.86,.13),.012,'boya',w=1.1); rbox((.60,.55,2.55),(.10,.30,.10),.008,'galv'); rbox((.60,.39,2.55),(.27,.018,.25),.005,'celik'); [rbox((.60,.42,2.55+s*.075),(.09,.06,.012),.002,'celik') for s in(-1,1)]; lathe([(.0,-.08),(.018,-.08),(.018,.08),(.0,.08)],'celik',fr((.60,.435,2.55),(0,math.pi/2,0)),10)
rbox((.60,1.0,2.625),(.15,.2,.03),.008,'boya'); [lathe([(.0,.007),(.011,.006),(.012,0)],'celik',fr((.60+a*.055,1.0+b*.08,2.64)),6) for a in(-1,1) for b in(-1,1)]; tube([(.0,.99,2.55),(.56,.99,2.55)],.02,'celik',10)
tube([(.60,.62,2.50),(.49,1.02,1.75)],.022,'sasi',8); tube([(.60,.66,2.55),(.0,1.08,2.55)],.018,'sasi',8)
tube([(.66,.98,2.55),(1.02,.98,2.55),(1.05,.98,2.55),(1.05,.76,2.55),(1.05,.74,2.55),(1.16,.74,2.55)],.011,'galv',8,asim=True)      # çevirme kolu yalnız solda
# --- yan koruma (alüminyum iki ray)
for y in(.50,.80):
    ekstru([(1.19,y-.055),(1.212,y-.06),(1.226,y-.048),(1.226,y-.02),(1.219,y-.014),(1.219,y+.014),(1.226,y+.02),(1.226,y+.048),(1.212,y+.06),(1.19,y+.055)],-1.62,2.18,'galv',w=1.1); rbox((1.208,y,-1.635),(.038,.12,.03),.012,'siyah'); rbox((1.208,y,2.195),(.038,.12,.03),.012,'siyah')
    rbox((1.2275,y,.28),(.0016,.03,.9),0,'serit_s',seg=1)
for z in(-1.35,-.1,1.0,1.95): rbox((1.165,.82,z),(.05,.76,.06),.006,'sasi',seg=1); tube([(1.15,.60,z),(.52,1.05,z)],.014,'sasi',6)
# --- sol: takım dolabı; sağ: hava tankları + istepne
F=fr((.86,.74,1.48)); rbox((0,0,0),(.56,.46,.74),.03,'siyah',F=F,seg=3,asim=True,w=1.1); rbox((.283,-.0,0),(.012,.39,.66),.02,'siyah',F=F,seg=3,asim=True,w=1.2); [rbox((.293,.12,a),(.014,.075,.045),.006,'galv',F=F,asim=True) for a in(-.2,.2)]; rbox((.291,-.08,0),(.004,.10,.17),.002,'serit_s',F=F,asim=True); [rbox((0,.24,a),(.6,.012,.05),.002,'galv',F=F,seg=1,asim=True) for a in(-.25,.25)]
for y in(.80,): 
    for x in(-.72,-1.0):
        lathe([(.0,-.47),(.06,-.465),(.105,-.44),(.12,-.40),(.12,.40),(.105,.44),(.06,.465),(.0,.47)],'sasi',fr((x,.92-.0,1.45)),24,asim=True); [lathe([(.1225,-.018),(.126,-.016),(.126,.016),(.1225,.018)],'galv',fr((x,.92,1.45+a)),24,asim=True) for a in(-.25,.25)]; lathe([(.0,-.03),(.012,-.03),(.012,0),(.0,0)],'celik',fr((x,.80,1.6),(-math.pi/2,0,0)),8,asim=True)
def tekerlek(F,**k):
    pr=[(.29,-.10),(.33,-.13),(.42,-.145),(.485,-.135),(.51,-.11),(.517,-.05),(.517,.05),(.51,.11),(.485,.135),(.42,.145),(.33,.13),(.29,.10)]; lathe(pr,'lastik',F,40,**k); lathe([(.292,-.11),(.30,-.125),(.305,-.12),(.28,-.09),(.27,.02),(.2,.05),(.17,.06),(.145,.055),(.14,.02),(.0,.02)],'galv',F,32,**k)
    for i in range(10): a=i/10*math.tau; lathe([(.0,.075),(.012,.073),(.013,.05)],'celik',F@Matrix.Translation((math.cos(a)*.17,math.sin(a)*.17,0)),6,**k)
    for i in range(36):      # sırt dişleri
        a=i/36*math.tau
        for s in(-1,1): rbox((.519,0,s*.06),(.012,.055,.085),.003,'lastik',F=F@Matrix.Rotation(a+s*.04,4,'Z')@Matrix.Rotation(s*.35,4,'X'),seg=1,**{**k,'w':.6})
tekerlek(fr((-.80,.60,.36),(math.pi/2,0,0)),asim=True); tube([(-.45,.86,.36),(-.8,.86,.36),(-.8,.48,.36)],.02,'celik',8,asim=True); [tube(cr([(-.8+s*.40,1.02,.36),(-.8+s*.42,.72,.36),(-.8+s*.36,.47,.36)],10),.016,'sasi',8,asim=True) for s in(-1,1)]; rbox((-.8,.47,.36),(.76,.02,.08),.004,'sasi',asim=True)
# --- ön ayna: çerçeve + oluklu sac + zincirler + hortumlar
HB=1.22; tr=[]
rbox((1.205,T+HB/2,5.44),(.09,HB,.09),.012,'boya',w=1.2); rbox((.6,T+HB,5.44),(1.24,.09,.095),.014,'boya',w=1.2); rbox((.6,T+.05,5.44),(1.2,.10,.07),.01,'boya')
n=9; w_=1.16/n; PR=[]
for i in range(n): a=i*w_; PR+=[(a,0),(a+w_*.30,0),(a+w_*.42,.032),(a+w_*.88,.032)]
PR+=[(1.16,0)]; KP=[(a,5.432+d) for a,d in PR]+[(a,5.426+d) for a,d in PR[::-1]]; ekstru([(a,-z) for a,z in KP],T+.095,T+HB-.04,'boya',F=Matrix(((1,0,0,0),(0,0,1,0),(0,-1,0,0),(0,0,0,1))),w=1.2,ang=20)      # kapalı ince sac: iki yüzü de görünür
for x in(.0,.6): rbox((x,T+HB/2,5.485),(.07,HB-.1,.045),.008,'boya',asim=x==0)
rbox((.62,T+.78,5.385),(1.1,.035,.05),.004,'galv')      # zincir rafı
for i in range(5):
    x=.16+i*.225+rnd.uniform(-.03,.03); L_=rnd.uniform(.30,.6)
    for j in range(int(L_/.034)):
        c=(x+math.sin(j*.7+i)*.003,T+.765-j*.034,5.392); q=[(c[0]+(math.cos(a)*.0125 if j%2 else 0),c[1]+math.sin(a)*.024,c[2]+(0 if j%2 else math.cos(a)*.0125)) for a in[k/8*math.tau for k in range(8)]]; tube(q,.0048,'celik',5,True,w=.6)
    rbox((x,T+.78,5.36),(.012,.05,.03),.003,'celik')
for i,(m) in enumerate(('hort_k','hort_s','hort_m')):
    x=-.16+i*.16; lathe([(.0,.05),(.02,.05),(.024,.035),(.024,.0)],m,fr((x,1.30,5.50)),14,asim=True); rbox((x,1.30,5.495),(.06,.07,.02),.004,'celik',asim=True)
tube(cr([(0,1.09,4.6),(0,1.085,5.0),(.1,1.12,5.3)],8),.014,'siyah',8,asim=True)
rbox((0,1.232-.012,4.45),(1.0,.02,1.5),.004,'celik',w=.8,asim=True); lathe([(.0,-.11),(.045,-.11),(.045,-.085),(.03,-.08),(.03,-.02),(.05,0),(.0,0)],'celik',fr((0,1.215,4.45),(-math.pi/2,0,0)),18,asim=True)      # kaplin plakası, king pin
# --- arka: tampon, lamba kutusu, uzun araç levhası, takoz, plaka
rbox((.62,T-.09,-5.50),(1.26,.18,.05),.008,'boya',w=1.2); rbox((.60,.66,-5.60),(1.24,.13,.07),.012,'galv',w=1.1); [tube([(.47,.70,-5.58),(.47,.95,-5.3)],.03,'sasi',8)]
for i in range(8): rbox((.10+i*.148,.66,-5.6362),(.074,.10,.0016),0,'serit_k' if i%2 else 'serit_b',seg=1)
for i in range(3): rbox((.30+i*.36,T-.045,-5.5262),(.26,.045,.0016),0,'serit_k',seg=1)
rbox((.93,1.02,-5.52),(.50,.17,.07),.012,'siyah'); rbox((.30,1.02,-5.525),(.0,.0,.0),0,'siyah') if False else None
rbox((0,1.02,-5.53),(.54,.13,.012),.004,'beyaz',asim=True); rbox((0,1.02,-5.522),(.58,.17,.012),.004,'siyah',asim=True)
for i in range(7): rbox((-.19+i*.063,1.02,-5.5372),(.032 if i not in(2,) else .012,.07,.001),0,'siyah',seg=1,asim=True)
rbox((1.15,T-.09,-5.545),(.09,.13,.05),.018,'lastik',seg=3)
[rbox((.80,.72,-1.62-.0+a*.0),(.2,.16,.09),.01,'hort_s') for a in(0,)]
# elektrik/hava hattı şasi boyunca
tube(cr([(.38,1.17,4.9),(.38,1.15,3),(.385,1.14,1),(.38,1.15,-1),(.38,1.14,-3),(.38,1.12,-5.2)],50),.011,'siyah',6,w=.5); tube(cr([(.36,1.12,4.9),(.355,1.11,2),(.36,1.12,-1),(.355,1.10,-4)],40),.008,'hort_m',6,w=.5)
# --- lambalar (oyunda ışıyan parçalar; ayrı ağlar)
mat('lam','ffffff',.2)
def lamba(n,c,d,r=.012,**k): rbox(c,d,r,'lam',seg=3,g=n,**k)
lamba('l_fren',(1.085,1.02,-5.562),(.15,.115,.03)); lamba('l_geri',(.72,1.02,-5.562),(.07,.115,.03)); lamba('l_sig',(.94,1.02,-5.562),(.10,.115,.03)); lamba('l_stop',(.82,1.02,-5.562),(.08,.115,.03))
for z in(-3.05,.55,4.05): lamba('l_yan',(1.268,T-.045,z+.225),(.012,.028,.085),.005)
lamba('l_ust',(1.20,T+HB-.0,5.492),(.05,.03,.02),.008)
# --- birleştir, aynala, pişir
ANA=[o for o in OB if not o['g'].startswith('l_')]; uvle(ANA); LM={}
for o in OB:
    if o['g'].startswith('l_'): LM.setdefault(o['g'],[]).append(o)
GR=[[o for o in ANA if o['g']=='ana' and not o['asim']],[o for o in ANA if o['g']=='ana' and o['asim']],[o for o in ANA if o['g']=='guv']]; sim,asi,guv=[birles(L,n) for L,n in zip(GR,('dorse_s','dorse_a','dorse_g'))]; BK=[sim,asi,guv]; paketle(BK)
def kopya(o,M,n):
    q=o.copy(); q.data=o.data.copy(); q.name=n; sc.collection.objects.link(q); q.data.transform(M)
    if M.determinant()<0: q.data.flip_normals()
    return q
KS=kopya(sim,Matrix.Scale(-1,4,(1,0,0)),'k_s'); KG=kopya(guv,Matrix.Rotation(math.pi,4,'Z'),'k_g')
print('ucgen',{o.name:sum(len(p.vertices)-2 for p in o.data.polygons) for o in(sim,asi,guv)})
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.use_denoising=False; sc.cycles.diffuse_bounces=3; w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=1
bpy.ops.mesh.primitive_plane_add(size=60,location=(0,0,0)); zem=bpy.context.object; zm=bpy.data.materials.new('zem'); zm.use_nodes=True; zm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.12,.1,.08,1); zem.data.materials.append(zm)
bpy.ops.wm.save_as_mainfile(filepath=O+'/dorse.blend')
if RES>64:
    def img(n,nc,s=RES,fl=False):
        I=bpy.data.images.new(n,s,s,float_buffer=fl); 
        if not fl: I.colorspace_settings.name='Non-Color' if nc else 'sRGB'
        for M in MT.values(): t=M.node_tree.nodes; q=t.get('bk') or t.new('ShaderNodeTexImage'); q.name='bk'; q.image=I; [setattr(x,'select',False) for x in t]; q.select=True; t.active=q
        return I
    def yaz(I,n,f='PNG'): I.filepath_raw=O+'/'+n; I.file_format=f; I.save()
    for M in MT.values(): b=M.node_tree.nodes['Principled BSDF']; b.inputs['Metallic'].default_value=0
    sc.render.bake.margin=5; sc.render.bake.use_clear=False; sel(BK)
    I=img('n',True); sc.cycles.samples=8; bpy.ops.object.bake(type='NORMAL'); yaz(I,'dorse_n.png')
    I=img('a',False); sc.cycles.samples=12; bpy.ops.object.bake(type='DIFFUSE',pass_filter={'COLOR'}); yaz(I,'dorse_a.png')
    I=img('r',True); sv={}
    for n,M in MT.items(): t=M.node_tree; ot=t.nodes['Material Output']; sv[n]=ot.inputs[0].links[0].from_socket; t.links.new(t.nodes['rm'].outputs[0],ot.inputs[0])
    sc.cycles.samples=8; bpy.ops.object.bake(type='EMIT'); yaz(I,'dorse_r.png')
    for n,M in MT.items(): t=M.node_tree; t.links.new(sv[n],t.nodes['Material Output'].inputs[0])
    I=img('l',True,RES//2,True); sc.cycles.samples=SPP; bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'}); yaz(I,'dorse_l.exr','OPEN_EXR')
M=bpy.data.materials.new('dorse'); LL=[]
for n,L in LM.items():
    for s,t in((1,'L'),(-1,'R')): 
        q=[kopya(o,Matrix.Scale(s,4,(1,0,0)),n+t+str(i)) for i,o in enumerate(L)]; LL.append(birles(q,n+t))
print('toplam',sum((len(p.vertices)-2)*(1 if o is asi else 2) for o in BK for p in o.data.polygons))      # ayna ve dönmüş kopyayı oyun yükleme anında üretir (js/tirlar.js Dorse)
for o in BK+LL: o.data.materials.clear(); o.data.materials.append(M); [setattr(p,'material_index',0) for p in o.data.polygons]
sel(BK+LL); bpy.ops.export_scene.gltf(filepath=O+'/dorse.glb',export_format='GLB',use_selection=True,export_yup=True,export_animations=False,export_tangents=False); print('BITTI')
