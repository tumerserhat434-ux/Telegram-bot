# Akaryakıt istasyonu: saçak, ada, iki pompa, fiyat kulesi, elde tutulan pompa tabancası -> istasyon.glb, istasyon_{a,n,r}.png, istasyon_l.exr
# Yarısı modellenir; öbür yarı oyunda yarım tur döndürülür (yazılar iki yandan da düz okunur).
# kullanım: python istasyon.py <doku kökü> <çıktı> <yazı.ttf> [çözünürlük] [örnek]
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pisir import *
import malz; from malz import mat
from PIL import Image,ImageDraw,ImageFont
import random
A,O,FT=sys.argv[1:4]; RES=int(sys.argv[4]) if len(sys.argv)>4 else 2048; SPP=int(sys.argv[5]) if len(sys.argv)>5 else 64; rnd=random.Random(5); malz.kok(A); PI=math.pi
mat('mavi','0f4a5c',.34,0,pas=.35,kir_=.7); mat('beyaz','d9dad5',.36,0,pas=.22); mat('kehri','e8930f',.34,0,pas=.15); mat('siyah','1b1d1f',.55,0,pas=0); mat('koyu','2a2e31',.5,.1,pas=.3,kir_=.6); mat('inox','a9adaf',.32,.85,pas=.12); mat('galv','b4b8ba',.45,.4,pas=.3)
mat('sari','dca617',.45,0,pas=.45); mat('cam','0c1114',.08,0,pas=0); mat('lastik','161616',.85,0,pas=0); mat('kirmizi','b02217',.32,0,pas=.1); mat('alu','8f9496',.38,.8,pas=0); mat('plastik','0e3f8a',.42,0,pas=0)
mat('beton','9a968d',.85,0,'concrete_floor_worn_001',1.6,.7,pas=0,kir_=.35); mat('tavan','c9cbc8',.5,.05,'corrugated_iron',1.3,.55,pas=.1,ton=2.2); mat('cati','7d8285',.55,.3,'corrugated_iron',1.6,.6,pas=.25,ton=1.5)
F=lambda s:ImageFont.truetype(FT,s)
def etiket(n,W,H,ciz,x0,y0,w,h,eks='x',yon=1,r=.4):      # düz resim; dünya konumundan izdüşer
    im=Image.new('RGB',(W,H),(240,240,236)); ciz(ImageDraw.Draw(im),W,H); p=f'{O}/et_{n}.png'; im.save(p); M=bpy.data.materials.new(n); M.use_nodes=True; t=M.node_tree; N=t.nodes; L=t.links; b=N['Principled BSDF']; b.inputs['Roughness'].default_value=.8
    ge=N.new('ShaderNodeTexCoord'); s=N.new('ShaderNodeSeparateXYZ'); L.new(ge.outputs['Object'],s.inputs[0]); c=N.new('ShaderNodeCombineXYZ')
    def mr(v,a,b_): q=N.new('ShaderNodeMapRange'); q.clamp=False; L.new(v,q.inputs['Value']); [setattr(q.inputs[k],'default_value',x) for k,x in(('From Min',a),('From Max',b_),('To Min',0),('To Max',1))]; return q.outputs[0]
    k=s.outputs['X'] if eks=='x' else s.outputs['Y']; a,b_=(x0,x0+w) if yon>0 else (x0+w,x0)
    L.new(mr(k,*((a,b_) if eks=='x' else (-a,-b_))),c.inputs[0]); L.new(mr(s.outputs['Z'],y0,y0+h),c.inputs[1]); q=N.new('ShaderNodeTexImage'); q.image=bpy.data.images.load(p); q.extension='EXTEND'; L.new(c.outputs[0],q.inputs[0])
    nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=16; nz.inputs['Detail'].default_value=8; L.new(ge.outputs['Object'],nz.inputs['Vector']); m=N.new('ShaderNodeMapRange'); L.new(nz.outputs['Fac'],m.inputs['Value']); [setattr(m.inputs[k_],'default_value',v) for k_,v in(('From Min',.5),('From Max',.8),('To Min',0),('To Max',.4))]
    x=N.new('ShaderNodeMix'); x.data_type='RGBA'; L.new(m.outputs[0],x.inputs[0]); L.new(q.outputs[0],[i for i in x.inputs if i.name=='A' and i.type=='RGBA'][0]); [i for i in x.inputs if i.name=='B' and i.type=='RGBA'][0].default_value=lin('6d5c46'); L.new([o for o in x.outputs if o.type=='RGBA'][0],b.inputs['Base Color'])
    e=N.new('ShaderNodeEmission'); e.name='rm'; e.inputs[0].default_value=(r,0,0,1); MT[n]=M
def yaz(t,boy,m,F0,g,kal=.012,orta=True,ara=1.):      # kabartma harf
    c=bpy.data.curves.new('t','FONT'); c.body=t; c.font=YF; c.size=boy; c.extrude=kal/2; c.resolution_u=2; c.space_character=ara; c.align_x='CENTER' if orta else 'LEFT'; c.align_y='CENTER'; o=bpy.data.objects.new('t',c); sc.collection.objects.link(o); d=bpy.context.evaluated_depsgraph_get(); me=o.evaluated_get(d).to_mesh(); v=[F0@Vector(q.co) for q in me.vertices]; f=[list(p.vertices) for p in me.polygons]; bpy.data.objects.remove(o); return mk(v,f,m,g=g,smooth=False)
YF=bpy.data.fonts.load(FT)
def civata(p,m='galv',r=.018,h=.014,F0=None,**k): lathe([(0,h),(r*.9,h),(r,0)],m,(F0 or fr(p,(-PI/2,0,0))),6,**k)
# ---- ada: yuvarlak uçlu beton, çelik köşebent, sarı-siyah uyarı bandı
AX,AZ,AY=3.75,.72,.19; ya=[(AX-AZ+math.cos(t)*AZ,math.sin(t)*AZ) for t in[-PI/2+i/14*PI for i in range(15)]]
pol=[(0,-AZ)]+ya+[(0,AZ)]; IC=[(0,-AZ+.05)]+[(AX-AZ+math.cos(t)*(AZ-.05),math.sin(t)*(AZ-.05)) for t in[-PI/2+i/14*PI for i in range(15)]]+[(0,AZ-.05)]
def yatay(P,y0,y1,m,**k): n=len(P); I=ear.triangulate_float64(np.array(P,float),np.array([n],np.uint32)).reshape(-1,3); return mk([(a,y,b) for y in(y0,y1) for a,b in P],[[i,i+1,i+1+n,i+n] for i in range(n-1)]+[[int(i)+n for i in q] for q in I],m,**k)
yatay(IC,0,AY+.004,'beton',w=1.0); n=len(pol); yk=pol
mk([(a,y,b) for y in(-.12,AY-.012) for a,b in pol]+[(a,AY+.006,b) for a,b in[(x*.997,z*.985) for x,z in pol]]+[(a,AY+.002,b) for a,b in IC],[[i+k*n,i+1+k*n,i+1+(k+1)*n,i+(k+1)*n] for i in range(n-1) for k in range(3)],['sari','siyah'],mi=[1 if i in(3,4,7,8,11,12) else 0 for i in range(n-1) for k in range(3)],w=1.1,ang=50)
# ---- direk (x=2.55): ayak levhası, kaplama, köşe koruma, tabela
KX=2.62; SY=5.02
rbox((KX,AY+.012,0),(.56,.024,.56),.004,'galv'); [civata((KX+a*.22,AY+.024,b*.22)) for a in(-1,1) for b in(-1,1)]
for s in(-1,1): levha([[(-.14,0),(.0,0),(.0,.18)]],.012,'galv',fr((KX+s*.16+(0 if s<0 else .14),AY+.02,0),(0,0,0)) if s<0 else fr((KX+.16,AY+.02,0),(0,PI,0)))
rbox((KX,(AY+SY)/2,0),(.34,SY-AY-.02,.34),.025,'beyaz',seg=3,w=1.0); rbox((KX,.75,0),(.36,.9,.36),.03,'sari',seg=3); [rbox((KX,y,0),(.364,.12,.364),.03,'siyah',seg=2) for y in(.45,.75,1.05)]; rbox((KX,SY-.12,0),(.44,.16,.44),.02,'mavi'); rbox((KX,1.30,0),(.352,.02,.352),.004,'inox')
def u1(d,W,H):
    d.rectangle((0,0,W,H),fill=(236,236,232)); d.rectangle((0,0,W,70),fill=(176,34,23)); d.text((W/2,36),'DİKKAT',font=F(44),fill=(255,255,255),anchor='mm')
    for i,(a,b) in enumerate((('MOTORU','DURDUR'),('SİGARA','İÇİLMEZ'),('TELEFON','KAPALI'))):
        y=150+i*118; d.ellipse((22,y-46,114,y+46),outline=(190,30,24),width=11); d.line((40,y+30,97,y-30),fill=(190,30,24),width=10); d.rectangle((50,y-10,88,y+10),fill=(30,30,32)); d.line((40,y+30,97,y-30),fill=(190,30,24),width=10); d.text((132,y-22),a,font=F(38),fill=(28,30,32),anchor='lm'); d.text((132,y+22),b,font=F(38),fill=(28,30,32),anchor='lm')
for k,z in((1,.176),(-1,-.176)): etiket('uyari%d'%(k>0),360,470,u1,KX-.15,1.55,.30,.39,'x',k); rbox((KX,1.745,z),(.30,.39,.006),.0,'uyari%d'%(k>0),seg=1,w=2.4); rbox((KX,1.745,z-.003*k),(.316,.406,.006),.002,'inox',seg=1)
# yangın tüpü + kutusu (dış yüz)
FT0=fr((KX+.27,.62,0)); lathe([(0,0),(.07,.0),(.078,.012),(.08,.05),(.08,.40),(.066,.45),(.03,.475),(.022,.50),(0,.50)],'kirmizi',FT0@Matrix.Rotation(-PI/2,4,'X'),20,w=1.2); rbox((KX+.27,1.14,.0),(.03,.05,.03),.006,'siyah'); rbox((KX+.27,1.18,.035),(.018,.014,.12),.004,'siyah'); tube(cr([(KX+.27,1.14,.03),(KX+.27,1.13,.11),(KX+.29,1.0,.115),(KX+.29,.80,.10)],12),.011,'lastik',6); rbox((KX+.19,.98,0),(.03,.05,.2),.004,'galv'); rbox((KX+.27,.60,0),(.19,.02,.19),.004,'galv')
# yağmur oluğu inişi, elektrik borusu
tube([(KX-.21,AY+.1,.09),(KX-.21,SY-.1,.09)],.032,'galv',10); tube([(KX-.21,AY+.12,.09),(KX-.27,AY+.05,.10)],.032,'galv',10); [rbox((KX-.2,y,.09),(.05,.03,.09),.004,'galv') for y in(1.4,3.0,4.5)]; tube([(KX-.19,AY,-.08),(KX-.19,SY,-.08)],.014,'galv',6)
# ---- uç bariyeri: boru kemer
tube(cr([(3.36,AY-.02,-.40),(3.36,.55,-.40),(3.36,.82,-.33),(3.36,.88,0),(3.36,.82,.33),(3.36,.55,.40),(3.36,AY-.02,.40)],24),.045,'sari',12,w=1.1); [lathe([(.0,.0),(.085,.0),(.085,.012),(.047,.018)],'galv',fr((3.36,AY,z),(-PI/2,0,0)),14) for z in(-.40,.40)]
for z,a in((-.38,.50),(.38,.50)): tube([(3.36,a,z-.0),(3.36,a+.1,z+.0)],.0465,'siyah',12)
# çöp kovası + cam suyu standı (adanın ortası)
rbox((.02+.24,AY+.42,0),(.34,.72,.34),.03,'koyu',seg=3); rbox((.26,AY+.80,0),(.36,.05,.36),.015,'mavi'); rbox((.26,AY+.80,.0),(.2,.054,.2),.02,'siyah'); lathe([(0,0),(.09,0),(.11,.2),(.115,.205),(.10,.205),(.095,.05),(0,.05)],'plastik',fr((.26,AY+.83,.05),(-PI/2,0,0)),18); tube([(.26,AY+.95,.06),(.31,AY+1.42,.10)],.011,'siyah',6); rbox((.315,AY+1.44,.10),(.26,.035,.03),.005,'lastik',rot=(0,.3,0))
# ---- POMPA (x=1.35)
PX=1.35; PY=AY
def on(d,W,H):
    d.rectangle((0,0,W,H),fill=(15,74,92)); d.polygon([(0,H*.60),(W,H*.34),(W,H*.46),(0,H*.72)],fill=(232,147,15)); d.polygon([(0,H*.76),(W,H*.50),(W,H*.53),(0,H*.79)],fill=(236,236,230)); d.text((W*.5,H*.16),'KARAYEL',font=F(104),fill=(240,240,236),anchor='mm'); d.text((W*.5,H*.285),'PETROL',font=F(46),fill=(232,147,15),anchor='mm')
    d.rounded_rectangle((W*.60,H*.70,W*.95,H*.93),14,fill=(240,240,236)); d.text((W*.775,H*.765),'MOTORİN',font=F(34),fill=(15,17,19),anchor='mm'); d.text((W*.775,H*.86),'EN 590',font=F(38),fill=(190,30,24),anchor='mm')
rbox((PX,PY+.055,0),(.96,.11,.50),.008,'siyah')
rbox((PX,PY+.60,0),(1.02,1.0,.56),.035,'mavi',seg=3,w=1.1)
for k in(1,-1):
    Z=.283*k; etiket('pon%d'%(k>0),620,560,on,PX-.40,PY+.20,.80,.72,'x',k,.34); rbox((PX,PY+.56,Z),(.80,.72,.012),.004,'pon%d'%(k>0),seg=1,w=2.0); tube([(PX+a,b,Z) for a,b in((-.41,PY+.19),(.41,PY+.19),(.41,PY+.93),(-.41,PY+.93))],.006,'inox',4,closed=True)
    lathe([(0,.012),(.016,.012),(.019,.0)],'inox',fr((PX+.34*k,PY+.86,Z),(0,0 if k>0 else PI,0)),14); [rbox((PX,PY+.135+i*.018,Z+.002*k),(.6,.007,.01),.001,'siyah',seg=1) for i in range(3)]
# yan panjur
for s in(-1,1): [rbox((PX+s*.512,PY+.35+i*.035,0),(.012,.02,.32),.003,'koyu',rot=(0,0,.5*s),seg=1) for i in range(9)]
# orta kuşak: paslanmaz tezgah + tabanca yuvaları
rbox((PX,PY+1.13,0),(1.06,.07,.62),.012,'inox',seg=2); rbox((PX,PY+1.34,0),(.98,.36,.40),.02,'koyu',seg=2)
def yuva(x,k):
    Fy=fr((x,PY+1.335,.20*k),(0,0 if k>0 else PI,0)); rbox((0,0,.045),(.19,.33,.10),.02,'siyah',F=Fy,seg=2); rbox((0,-.02,.092),(.12,.24,.02),.012,'lastik',F=Fy); [rbox((a,-.02,.105),(.022,.26,.05),.008,'siyah',F=Fy) for a in(-.075,.075)]; rbox((0,.135,.085),(.13,.05,.07),.012,'kehri' if x*k>PX*k else 'mavi',F=Fy); rbox((0,-.155,.10),(.15,.025,.07),.008,'inox',F=Fy)
# üst gövde: gösterge kafası
rbox((PX,PY+1.78,0),(1.04,.54,.50),.05,'beyaz',seg=3,w=1.1); rbox((PX,PY+2.10,0),(1.10,.13,.54),.03,'mavi',seg=3); rbox((PX,PY+2.045,0),(1.106,.022,.546),.004,'kehri')
def tus(d,W,H):
    d.rectangle((0,0,W,H),fill=(36,40,43))
    for i in range(12): x=22+i%3*58;y=18+i//3*50; d.rounded_rectangle((x,y,x+46,y+38),7,fill=(208,210,206) if i not in(9,11) else ((190,40,30) if i==9 else (40,150,70))); d.text((x+23,y+19),'123456789C0✓'[i] if i!=11 else 'OK',font=F(24 if i!=11 else 18),fill=(20,22,24),anchor='mm')
def kart(d,W,H): d.rectangle((0,0,W,H),fill=(24,27,30)); d.rounded_rectangle((14,14,W-14,60),8,fill=(70,170,120)); d.text((W/2,37),'KART / NAKİT',font=F(19),fill=(8,20,14),anchor='mm'); d.rectangle((26,88,W-26,98),fill=(3,3,3)); d.text((W/2,128),'FİLO',font=F(28),fill=(232,147,15),anchor='mm')
for k in(1,-1):
    Fk=fr((PX,PY+1.80,.25*k),(0,0 if k>0 else PI,0)); yuva(PX+.30*k,k); yuva(PX-.30*k,k)
    levha([[(-.47,-.19),(.17,-.19),(.17,.19),(-.47,.19)],[(-.43,-.15),(.13,-.15),(.13,.15),(-.43,.15)][::-1]],.022,'siyah',Fk@Matrix.Translation((0,0,.008))); rbox((-.15,0,-.002),(.57,.31,.012),.0,'cam',F=Fk,seg=1)
    x0=PX+(.21 if k>0 else -.45); etiket('tus%d'%(k>0),196,220,tus,x0,PY+1.77,.24,.23,'x',k); etiket('kart%d'%(k>0),196,150,kart,x0,PY+1.605,.24,.145,'x',k); rbox((.33,.085,.004),(.24,.23,.014),.004,'tus%d'%(k>0),F=Fk,seg=1,w=2.); rbox((.33,-.1225,.004),(.24,.145,.02),.004,'kart%d'%(k>0),F=Fk,seg=1,w=2.)
    rbox((PX+.12*k,PY+1.335,.205*k),(.10,.24,.02),.006,'siyah'); [lathe([(0,.018),(.026,.016),(.03,.0)],m,fr((PX+.12*k,PY+y,.215*k),(0,0 if k>0 else PI,0)),14) for m,y in(('kirmizi',1.27),('galv',1.39))]
# hortum kolonları: yanlarda yükselen boru + makara başı
for s in(-1,1):
    tube([(PX+s*.56,PY+1.16,0),(PX+s*.56,PY+2.38,0)],.026,'inox',10); [rbox((PX+s*.54,PY+y,0),(.08,.05,.07),.008,'galv') for y in(1.25,1.95)]; Fh=fr((PX+s*.56,PY+2.40,0),(0,PI/2,0)); lathe([(0,-.03),(.065,-.03),(.075,-.02),(.075,.02),(.065,.03),(0,.03)],'siyah',Fh,18); lathe([(.03,-.036),(.03,.036),(0,.036)],'inox',Fh,10)
# ---- SAÇAK (z>=0 yarısı)
CX,CZ,CY,CH=5.4,4.7,SY,.86
P=[(0,CY+.03),(CZ-.10,CY+.03)]
rbox((0,CY+.02,CZ/2-.03),(2*CX-.12,.04,CZ-.06),.0,'tavan',seg=1,w=.62)
for i in range(1,9): rbox((-CX+i*1.2,CY+.0,CZ/2-.03),(.025,.012,CZ-.08),.0,'beyaz',seg=1,w=.6)
def alin(L,F0,g='ana',logo=0):      # cephe panelleri: beyaz üst, kehribar çizgi, mavi alt; derzler
    n=max(1,round(L/1.35)); 
    for i in range(n): w=L/n; x=-L/2+(i+.5)*w; rbox((x,.60,0),(w-.012,.50,.07),.008,'beyaz',F=F0,seg=1,w=1.05); rbox((x,.165,.012),(w-.012,.31,.085),.008,'mavi',F=F0,seg=1,w=1.05)
    rbox((0,.335,.03),(L+.03,.05,.09),.008,'kehri',F=F0); rbox((0,.86,-.01),(L+.04,.035,.13),.008,'galv',F=F0); rbox((0,.0,-.01),(L+.02,.03,.11),.006,'galv',F=F0); rbox((0,.43,-.045),(L-.02,.84,.02),0,'koyu',F=F0,seg=1,w=.3)
alin(2*CX,fr((0,CY-.04,CZ))); alin(2*CZ,fr((CX,CY-.04,0),(0,PI/2,0)))
rbox((CX+.0,CY+.39,CZ),(.13,.92,.13),.02,'mavi'); rbox((-CX+.0,CY+.39,CZ),(.13,.92,.13),.02,'mavi')
rbox((0,CY+.60,CZ/2-.04),(2*CX-.14,.03,CZ-.1),0,'cati',seg=1,w=.4); [rbox((x,CY+.66,CZ/2-.05),(.05,.07,CZ-.2),.01,'cati',seg=1,w=.35) for x in(-4,-2.4,-.8,.8,2.4,4)]; lathe([(0,.25),(.12,.25),(.12,0)],'galv',fr((1.6,CY+.62,2.),(-PI/2,0,0)),14); rbox((-2.6,CY+.86,2.4),(.9,.45,.7),.03,'galv')
yaz('KARAYEL',.47,'mavi',fr((-1.55,CY+.585,CZ+.052)),'l_yazi',.03,ara=1.06); yaz('PETROL',.47,'kehri',fr((1.95,CY+.585,CZ+.052)),'l_yazi2',.03,ara=1.06); yaz('KARAYEL',.46,'mavi',fr((CX+.052,CY+.585,0),(0,PI/2,0)),'l_yazi',.03,ara=1.06)
rbox((0,CY+.075,CZ+.062),(2*CX-.5,.028,.012),.004,'beyaz',g='l_serit'); rbox((CX+.062,CY+.075,0),(.012,.028,2*CZ-.5),.004,'beyaz',g='l_serit')
for x in(-3.6,0,3.6):      # tavan armatürleri
    rbox((x,CY-.02,2.5),(.72,.05,.72),.012,'beyaz'); rbox((x,CY-.047,2.5),(.60,.012,.60),.004,'beyaz',g='l_tavan')
# hoparlör, kamera
rbox((KX-.6,CY-.06,.5),(.2,.12,.2),.02,'siyah'); rbox((4.6,CY-.10,4.1),(.07,.07,.2),.015,'beyaz',rot=(.35,-.6,0)); tube([(4.6,CY,4.1),(4.6,CY-.07,4.1)],.014,'beyaz',6)
# ---- FİYAT KULESİ (kendi merkezi; z>=0 yarısı) — pişirirken uzağa konur
TQ=Vector((14,0,0)); FQ=lambda x,y,z,r=(0,0,0):fr((14+x,y,z),r)
rbox((0,.10,.2),(2.3,.30,.40),.03,'beton',F=FQ(0,0,0),g='kule'); 
for s in(-1,1): rbox((14+s*.86,3.3,.055),(.14,6.4,.11),.012,'koyu',g='kule'); rbox((14+s*.86,.27,.1),(.30,.02,.2),.003,'galv',g='kule'); [civata((14+s*.86+a*.11,.28,.16),g='kule') for a in(-1,1)]
PN=[(5.55,1.55,'mavi'),(4.05,.62,'siyah'),(3.38,.62,'siyah'),(2.71,.62,'siyah'),(2.10,.50,'mavi')]
for y,h,m in PN: rbox((14,y,.075),(1.72,h-.03,.15),.03,m,seg=3,g='kule',w=1.1)
rbox((14,6.36,.07),(1.80,.05,.17),.012,'kehri',g='kule'); rbox((14,4.74,.152),(1.72,.05,.02),.006,'kehri',g='kule')
def damla(F0,s,m,g): P=[(math.sin(t)*(1 if math.cos(t)<.0 else .95)*s*(1-.55*max(0,math.cos(t))**1.2),s*(-.2+math.cos(t)*(1.25 if math.cos(t)>0 else .85))) for t in[i/28*math.tau for i in range(28)]]; levha([P],.03,m,F0,g=g)
damla(FQ(0,5.86,.165),.27,'kehri','l_kule2'); damla(FQ(.035,5.79,.185),.13,'mavi','kule'); yaz('KARAYEL',.33,'beyaz',FQ(0,5.29,.165),'l_kule1',.03); yaz('PETROL',.17,'kehri',FQ(0,5.03,.165),'l_kule2',.03,ara=1.25)
for y,t,f in((4.05,'MOTORİN','42,00'),(3.38,'AdBlue','18,50'),(2.71,'YIKAMA','250')): yaz(t,.155,'beyaz',FQ(-.74,y,.158),'l_kule1',.014,False); yaz(f,.36,'kehri',FQ(.44,y-.01,.158),'l_rakam',.014)
yaz('24 SAAT AÇIK',.17,'beyaz',FQ(0,2.10,.158),'l_kule1',.014,ara=1.1)
# ---- TABANCA (merkez: kabza; uç +z): pişirirken kenarda durur
NQ=lambda x,y,z,r=(0,0,0):fr((14+x,8.5+y,6+z),r); nt=lambda P,r,m,s=10,**k:tube([(14+a,8.5+b,6+c) for a,b,c in P],r,m,s,g='tab',w=2.2,**k); nb=lambda c,d,r,m,rot=(0,0,0),**k:rbox((14+c[0],8.5+c[1],6+c[2]),d,r,m,rot=rot,g='tab',w=2.2,**k)
nt(cr([(0,-.085,-.20),(0,-.035,-.15),(0,-.004,-.09),(0,0,-.02),(0,.006,.05)],14),.0185,'alu',12); nt(cr([(0,-.02,-.115),(0,.002,-.06),(0,.004,-.01),(0,.010,.045)],8),.0225,'plastik',12)
nb((0,.018,.095),(.066,.082,.115),.018,'alu',(-.12,0,0),seg=3); nb((0,.040,.09),(.058,.052,.135),.018,'plastik',(-.12,0,0),seg=3); lathe([(0,.036),(.02,.036),(.026,.026),(.026,-.036),(0,-.036)],'alu',NQ(0,.0,.09,(0,PI/2,0)),16,g='tab',w=2)
lathe([(.0,.0),(.027,.0),(.03,.006),(.03,.03),(.024,.042),(.0,.042)],'inox',NQ(0,.026,.145,(.16,0,0)),16,g='tab',w=2); nt(cr([(0,.022,.17),(0,.018,.24),(0,-.004,.31),(0,-.052,.375)],14),.0135,'alu',12); nt([(0,.0195,.232),(0,.0135,.262)],.0165,'inox',12)
nt(cr([(0,-.022,.115),(0,-.058,.07),(0,-.066,.01),(0,-.060,-.06),(0,-.048,-.115)],14),.0062,'siyah',8); nt(cr([(0,-.02,.128),(0,-.080,.110),(0,-.100,.04),(0,-.098,-.05),(0,-.080,-.125),(0,-.052,-.165)],18),.0055,'alu',8)
lathe([(.0,-.03),(.024,-.03),(.026,-.02),(.026,.02),(.02,.035),(0,.035)],'inox',NQ(0,-.098,-.212,(-.85,0,0)),14,g='tab',w=2); lathe([(.0,-.10),(.0185,-.10),(.021,-.05),(.021,.0),(0,.0)],'lastik',NQ(0,-.121,-.232,(-.85,0,0)),12,g='tab',w=2)
# ---- birleştir, pişir
ANA=[o for o in OB if not o['g'].startswith('l_')]; uvle(ANA); LM={}
for o in OB:
    if o['g'].startswith('l_'): LM.setdefault(o['g'],[]).append(o)
GR=[([o for o in ANA if o['g']==g],n) for g,n in(('ana','ist'),('kule','kule'),('tab','tabanca'))]; ana,kule,tab=[birles(*q) for q in GR]; BK=[ana,kule,tab]; paketle(BK)
def kopya(o,M,n): q=o.copy(); q.data=o.data.copy(); q.name=n; sc.collection.objects.link(q); q.data.transform(M); return q
D=Matrix.Rotation(PI,4,'Z'); K=[kopya(ana,D,'k1'),kopya(kule,Matrix.Translation((14,0,0))@D@Matrix.Translation((-14,0,0)),'k2')]
tri=lambda o:sum(len(p.vertices)-2 for p in o.data.polygons); print('ucgen',{o.name:tri(o) for o in BK},'isik',sum(tri(o) for L in LM.values() for o in L))
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.use_denoising=False; sc.cycles.diffuse_bounces=4; w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=1
bpy.ops.mesh.primitive_plane_add(size=80,location=(0,0,0)); zem=bpy.context.object; zm=bpy.data.materials.new('zem'); zm.use_nodes=True; zm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.3,.28,.25,1); zem.data.materials.append(zm)
if RES<=64:      # hızlı önizleme
    for i,(p,h,l) in enumerate((((11,-13,3.2),(0,0,2.6),30),((2.6,-3.4,2.0),(1.2,0,1.25),32),((19,-13,4),(14,0,3.3),30),((14.55,-6.55,8.75),(14,-6.05,8.48),26))):
        c=bpy.data.cameras.new('c'); c.lens=l; o=bpy.data.objects.new('c',c); sc.collection.objects.link(o); o.location=p; o.rotation_euler=(Vector(h)-Vector(p)).to_track_quat('-Z','Y').to_euler(); sc.camera=o; sc.render.resolution_x,sc.render.resolution_y=960,620; sc.cycles.samples=20; sc.cycles.use_denoising=False; sc.render.filepath=f'{O}/on{i}.png'; bpy.ops.render.render(write_still=True)
    sys.exit()
def img(n,nc,s=RES,fl=False):
    I=bpy.data.images.new(n,s,s,float_buffer=fl)
    if not fl: I.colorspace_settings.name='Non-Color' if nc else 'sRGB'
    for M in MT.values(): t=M.node_tree.nodes; q=t.get('bk') or t.new('ShaderNodeTexImage'); q.name='bk'; q.image=I; [setattr(x,'select',False) for x in t]; q.select=True; t.active=q
    return I
def kay(I,n,f='PNG'): I.filepath_raw=O+'/'+n; I.file_format=f; I.save()
for M in MT.values(): M.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=0
sc.render.bake.margin=5; sc.render.bake.use_clear=False; sel(BK)
I=img('n',True); sc.cycles.samples=8; bpy.ops.object.bake(type='NORMAL'); kay(I,'istasyon_n.png')
I=img('a',False); sc.cycles.samples=12; bpy.ops.object.bake(type='DIFFUSE',pass_filter={'COLOR'}); kay(I,'istasyon_a.png')
I=img('r',True); sv={}
for n,M in MT.items(): t=M.node_tree; ot=t.nodes['Material Output']; sv[n]=ot.inputs[0].links[0].from_socket; t.links.new(t.nodes['rm'].outputs[0],ot.inputs[0])
sc.cycles.samples=8; bpy.ops.object.bake(type='EMIT'); kay(I,'istasyon_r.png')
for n,M in MT.items(): t=M.node_tree; t.links.new(sv[n],t.nodes['Material Output'].inputs[0])
I=img('l',True,RES//2,True); sc.cycles.samples=SPP; bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'}); kay(I,'istasyon_l.exr','OPEN_EXR')
LL=[birles(L,n) for n,L in LM.items()]
for o in(kule,*[o for o in LL if o.name.startswith(('l_kule','l_rakam'))]): o.data.transform(Matrix.Translation((-14,0,0)))
tab.data.transform(Matrix.Translation((-14,6,-8.5))); M=bpy.data.materials.new('ist')
for o in BK+LL: o.data.materials.clear(); o.data.materials.append(M); [setattr(p,'material_index',0) for p in o.data.polygons]
sel(BK+LL); bpy.ops.export_scene.gltf(filepath=O+'/istasyon.glb',export_format='GLB',use_selection=True,export_yup=True,export_animations=False,export_tangents=False); print('BITTI')
