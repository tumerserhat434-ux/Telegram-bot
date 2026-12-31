# Köy ve sanayi malzemeleri: 30 katmanlı doku dizisi -> assets/koy_doku.js   (python koy_doku.py <Poly Haven kökü> <assets>)
import sys,io,base64,json,math,random,numpy as np
from PIL import Image,ImageDraw,ImageFilter
from scipy.ndimage import gaussian_filter as gf
A,O=sys.argv[1:3]; N=1024; R=np.random.default_rng(3)
def im(n,k): 
    try: return np.asarray(Image.open(f'{A}/{n}/1k/{n}_{k}_1k.jpg').convert('RGB').resize((N,N),Image.LANCZOS)).astype(float)/255
    except FileNotFoundError: return None
def ph(n,ton=1.,doy=1.,ka=.6,kes=None,ro=None):
    d,q,r,a=(im(n,k) for k in('diff','nor_gl','rough','ao')); q=q if q is not None else np.full((N,N,3),.5); r=r[...,1] if r is not None else np.full((N,N),.8); a=a[...,1] if a is not None else np.ones((N,N))
    if kes:   # alt parçayı al, aynalayıp dikişsiz yap
        f=lambda x: np.asarray(Image.fromarray((np.clip(x[int(N*kes):],0,1)*255).astype('u1')).resize((N,N//2),Image.LANCZOS)).astype(float)/255
        d,q=f(d),f(q); r,a=f(r),f(a); q2=q.copy(); q2[...,1]=1-q2[...,1]; d,r,a=(np.concatenate([x,x[::-1]]) for x in(d,r,a)); q=np.concatenate([q,q2[::-1]])
    g=d.mean(2,keepdims=True); d=(g+(d-g)*doy)*(1-ka+ka*a[...,None])*ton; return d,q[...,:2],r if ro is None else r*0+ro
def gur(s,o=5): # döşenebilir gürültü
    y=np.zeros((N,N)); 
    for i in range(o): y+=gf(R.standard_normal((N,N)),s/2**i,mode='wrap')*(s/2**i)*.62**i
    y-=y.min(); return y/y.max()
def nor(h,k): gx=(np.roll(h,-1,1)-np.roll(h,1,1))*k; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*k; z=1/np.sqrt(1+gx**2+gy**2); return np.stack([.5-gx*z*.5,.5+gy*z*.5],2)
def duz(c,r,n,k=1.): return np.ones((N,N,3))*c*(1-.18*(n[...,None]-.5)*k),nor(n,2.),np.full((N,N),r)
def uc():  # kütük alnı: yaş halkaları, çatlaklar
    y,x=np.mgrid[0:N,0:N]/N-.5; a=np.arctan2(y,x); n1,n2=gur(90),gur(12,3); d=np.hypot(x*1.04+.02,y)+.03*(n1-.5); h=.5+.5*np.sin(d*2*math.pi*34+4*n1); h=h*.6+.4*n2; c=np.stack([.62-.10*h,.46-.10*h,.29-.09*h],2)*(1.05-.7*np.clip(d-.12,0,1))[...,None]; k=np.ones((N,N))
    for w in R.uniform(-math.pi,math.pi,9): g=np.abs(np.angle(np.exp(1j*(a-w-.25*(n1-.5)))))*d; k*=1-.75*np.exp(-(g/.0035)**2)*np.clip((d-R.uniform(.02,.2))*9,0,1)
    k*=1-.8*np.clip((d-.44)*40,0,1); c=c*k[...,None]; return np.clip(c*.9,0,1),nor(h*.25+k,3.),np.full((N,N),.9)
def kumas():
    c=Image.new('RGB',(N,N),(214,210,200)); d=ImageDraw.Draw(c); H=N//2; y0=lambda q:(1-q//2)*H; 
    X,Y=H,y0(1); [d.rectangle((X+i*32,Y,X+i*32+(14 if i%3 else 20),Y+H),fill=(158,60,48) if i%3 else (62,84,112)) for i in range(16)]
    X,Y=0,y0(2); d.rectangle((X,Y,X+H,Y+H),fill=(196,176,140)); 
    for i in range(8): d.rectangle((X+i*64,Y,X+i*64+26,Y+H),fill=(150,72,58)); 
    o=c.copy(); e=ImageDraw.Draw(o); [e.rectangle((X,Y+i*64,X+H,Y+i*64+26),fill=(92,104,82)) for i in range(8)]; c=Image.blend(c,o,.5); d=ImageDraw.Draw(c)
    X,Y=H,y0(3); d.rectangle((X,Y,X+H,Y+H),fill=(188,20,30)); sx,sy=H/1.5,H; f=lambda u,v:(X+u*sx,Y+H/2+v*sy)   # ay yıldız (bayrak 3:2)
    def el(u,r,col): a,b=f(u-r,-r); p,q=f(u+r,r); d.ellipse((a,b,p,q),fill=col)
    el(.5,.25,(240,238,232)); el(.5625,.2,(188,20,30)); P=[]
    for i in range(10): w=math.pi+i*math.pi/5; r=.125 if i%2==0 else .125*.382; P.append(f(.5+.3333+.0208-.0208+math.cos(w)*r+.0,math.sin(w)*r))
    d.polygon(P,fill=(240,238,232)); a=np.asarray(c).astype(float)/255; y,x=np.mgrid[0:N,0:N]; w=.5+.25*np.sin(x*2*math.pi/4)*np.sin(y*2*math.pi/4); kir=gur(60); fl=gur(30,3); return a*(.86+.14*w)[...,None]*(1.02-.22*kir)[...,None]**1.6*.92,nor(fl*2+w*.05,3.),np.full((N,N),.95)
def branda():   # çadır bezi: sık dokuma, kırışık, leke
    y,x=np.mgrid[0:N,0:N]; w=.5+.25*np.sin(x*2*math.pi/8)+.25*np.sin(y*2*math.pi/8); k=gur(120,4); l=gur(50); kv=np.abs(gur(70,3)-.5)*2; return np.ones((N,N,3))*np.array([.78,.76,.70])*((.90+.10*w)*(1.05-.30*l**2)*(.86+.14*np.clip(kv*4,0,1)))[...,None],nor(w*.10+k*7+np.clip(kv*3,0,1)*1.2,2.),np.full((N,N),.93)
n1=gur(80); n2=gur(14,4); pas=np.clip((n2-.60)*9,0,1)*np.clip((n1-.35)*3,0,1); by=duz(np.array([.90,.89,.87]),.5,n1); by=(by[0]*(1-.16*n2[...,None])*(1-pas[...,None])+pas[...,None]*np.array([.30,.15,.08]),nor(n2-.4*pas,2.5),.42+.4*pas+.1*n2)
L=[ph('weathered_brown_planks',1.0,.75),ph('old_planks_02',1.1,.9),ph('wood_planks_grey',1.25,.8),ph('wood_trunk_wall',1.1,.85),ph('brown_planks_09',.92,.8),ph('rough_wood',.98,.9),ph('castle_wall_slates',.82,.75),ph('old_stone_wall',.92,.75),ph('mossy_stone_wall',1.05,.85),ph('roof_slates_02',.82,.8),ph('clay_roof_tiles_03',.80,.70),ph('ceramic_roof_01',.80,.80),ph('rusty_corrugated_iron',1.0,.62),ph('plaster_stone_wall_01',.98,.75),ph('blue_painted_planks',1.0,.85),ph('green_rough_planks',.9,.7),ph('reed_roof_03',1.12,.9,kes=.42),uc(),duz(np.array([.5,.5,.5]),.1,gur(40)),ph('rusty_metal_02',.9,.8,ka=.3),by,kumas(),ph('concrete_wall_006',1.0,.8),branda()]
# 24-29: sanayi yapıları. Boya nötr gri tonda durur, gölgelendirici rengi yalnız boyaya uygular (pas kendi renginde kalır)
def boya(n,esik,k,akma=.0,ton=.80):   # n: normal/pürüz kaynağı; büyük lekeler hâlinde dökülmüş boya, altından pas
    q=ph(n,1,1)[1] if n else np.full((N,N,2),.5); d=im('rusty_metal_02','diff'); pm=np.clip(((d[...,0]-d[...,2])/np.maximum(d[...,0],.05)-.25)*2,0,1); b=gur(150,4); b=(b-b.mean())/b.std()*.16+.5; m=pm*.45+b*.75+gur(16,4)*.25
    if akma: a=gf(R.standard_normal((N,N)),(120,3),mode='wrap'); m+=akma*np.clip(a/a.std(),0,3)*.12
    m=np.clip((m-esik)*k,0,1); kn=np.clip(gf(m,2.2,mode='wrap')*1.6,0,1)*(1-m); g=gur(60)[...,None]; ince=gur(5,3)[...,None]; ps=(np.array([.33,.185,.115])*(1-ince)+np.array([.50,.285,.150])*ince)*(.78+.44*g)
    c=np.ones((N,N,3))*ton*(.86+.22*g-.05*ince)
    if n: w=im(n,'diff').mean(2); w=w/w.mean(); c=c*np.clip(w,.5,1.25)[...,None]
    c=c*(1-.30*kn[...,None])+.10*kn[...,None]*np.array([.5,.3,.18]); c=c*(1-m[...,None])+ps*m[...,None]
    h=gf(-m*2.+ince[...,0]*m*1.4,.8,mode='wrap'); q2=nor(h,2.2)-.5; print('pas',n,round(float(m.mean()),3)); return c,np.clip(q+q2,0,1),np.clip(.40+.10*g[...,0]+.46*m,0,1)
def siva():
    d,q,r=ph('white_plaster_02',1.,.5); e,_,_=ph('worn_mossy_plasterwall',1.,.55); m=np.clip((gur(130,4)-.52)*5,0,1)[...,None]*.75; g=d.mean(); d=d/g*.70; e=e/e.mean()*.60; return d*(1-m)+e*m,q,r
def yazilar():   # tabela şeritleri: 8 satır x 1024 (her satır 8:1)
    from PIL import ImageFont; F=lambda b,p='/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf':ImageFont.truetype(p,b); I=Image.new('RGB',(N,N),(120,120,120)); d=ImageDraw.Draw(I); h=128
    def s(i,x0,x1,z,f,t,b=62,cer=None):
        y=i*h; d.rectangle((x0,y,x1,y+h-1),fill=z); cer and d.rectangle((x0+7,y+7,x1-8,y+h-8),outline=cer,width=4); fo=F(b); w=d.textlength(t,font=fo)
        while w>x1-x0-50: b-=2; fo=F(b); w=d.textlength(t,font=fo)
        d.text(((x0+x1)/2,y+h/2),t,font=fo,fill=f,anchor='mm')
    B=(232,228,218); s(0,0,1024,(28,62,112),B,'OTO TAMİR  ·  ELEKTRİK',70,B); s(1,0,1024,(34,84,58),B,'KAYNAK VE TORNA',72,B); s(2,0,1024,(142,34,28),B,'LASTİK  ·  YAĞ  ·  BAKIM',70,B)
    s(3,0,512,(230,226,214),(26,54,98),'SAHA OFİSİ',62,(26,54,98)); s(3,512,1024,(230,226,214),(150,32,26),'GİRİLMEZ',66,(150,32,26)); s(4,0,1024,(30,34,38),(236,150,40),'KARAYEL  LOJİSTİK',84)
    s(5,0,1024,(20,70,74),B,'DAĞ RADYO 98.4  ·  GÖREV MERKEZİ',60,B); s(6,0,512,(224,176,30),(24,22,20),'YÜKSEK GERİLİM',54,(24,22,20)); s(6,512,1024,(224,176,30),(24,22,20),'DİKKAT  MADEN',54,(24,22,20))
    y=7*h; s(7,0,512,(30,44,66),B,'KARAYEL',88); d.rectangle((512,y,1024,y+h),fill=(222,170,28)); [d.polygon([(512+k*64,y+h),(544+k*64,y+h),(608+k*64,y),(576+k*64,y)],fill=(26,24,22)) for k in range(-1,8)]
    c=np.asarray(I).astype(float)/255; k=gur(90)[...,None]; p=np.clip((gur(11,4)-.66)*8,0,1)[...,None]*np.clip((gur(120)-.4)*3,0,1)[...,None]; c=(c*.86+.05)*(1.05-.28*k); c=c*(1-p)+p*np.array([.26,.14,.08]); return c,nor(gur(30)*.6-p[...,0]*.5,2.),np.clip(.42+.4*p[...,0]+.1*k[...,0],0,1)
def yazilar2():   # ikinci tabela sayfası: çarşı ve resmî yapılar; 7. satırın başında bayrak (3:2)
    from PIL import ImageFont; F=lambda b,p='/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf':ImageFont.truetype(p,b); I=Image.new('RGB',(N,N),(120,120,120)); d=ImageDraw.Draw(I); h=128; B=(234,230,220)
    def s(i,x0,x1,z,f,t,b=62,cer=None):
        y=i*h; d.rectangle((x0,y,x1,y+h-1),fill=z); cer and d.rectangle((x0+7,y+7,x1-8,y+h-8),outline=cer,width=4); fo=F(b); w=d.textlength(t,font=fo)
        while w>x1-x0-50: b-=2; fo=F(b); w=d.textlength(t,font=fo)
        d.text(((x0+x1)/2,y+h/2),t,font=fo,fill=f,anchor='mm')
    s(0,0,1024,(24,86,52),B,'ÖZ BAKKAL  ·  MARKET',78,B); s(1,0,512,(34,48,84),B,'BELEDİYE',74); s(1,512,1024,(34,48,84),B,'GÜMRÜK İDARESİ',56); s(2,0,1024,(28,58,108),B,'SINIR KAPISI  ·  GÜMRÜK',78,B); s(3,0,1024,(206,202,190),(30,52,88),'BOZDAĞ ÇİMENTO',96); s(4,0,1024,(120,46,30),B,'KIZILTOPRAK TUĞLA',88,B)
    s(5,0,512,(96,30,34),(236,206,150),'KIRAATHANE',64,(236,206,150)); s(5,512,1024,(226,224,216),(170,34,30),'ECZANE',74,(170,34,30)); s(6,0,512,(196,132,40),(40,24,14),'EKMEK FIRINI',62,(40,24,14)); s(6,512,1024,(38,40,44),B,'BERBER  ·  TERZİ',56,B)
    s(7,192,608,(160,30,26),B,'DUR',84,B); s(7,608,1024,(224,176,30),(24,22,20),'KONTROL NOKTASI',44,(24,22,20)); y=7*h; d.rectangle((0,y,191,y+h),fill=(196,20,28)); q=4; J=Image.new('RGB',(192*q,h*q),(196,20,28)); e=ImageDraw.Draw(J); C=lambda x,yy,r,f:e.ellipse(((x-r)*q,(yy-r)*q,(x+r)*q,(yy+r)*q),fill=f); C(64,64,32,(240,238,232)); C(72,64,25.6,(196,20,28)); e.polygon([((108-16*np.cos(k*np.pi/5)*(1 if k%2==0 else .382))*q,(64-16*np.sin(k*np.pi/5)*(1 if k%2==0 else .382))*q) for k in range(10)],fill=(240,238,232)); I.paste(J.resize((192,h),Image.LANCZOS),(0,y))
    c=np.asarray(I).astype(float)/255; k=gur(90)[...,None]; p=np.clip((gur(11,4)-.70)*8,0,1)[...,None]*np.clip((gur(120)-.45)*3,0,1)[...,None]; p[7*h:,:192]=0; c=(c*.86+.05)*(1.05-.26*k); c=c*(1-p)+p*np.array([.26,.14,.08]); return c,nor(gur(30)*.6-p[...,0]*.5,2.),np.clip(.42+.4*p[...,0]+.1*k[...,0],0,1)
def tugla(): d,q,r=ph('red_brick_plaster_patch_02',.92,.72); return d,q,r
def kepenk(): d,q,r=ph('painted_metal_shutter',1.,.25); d=d/d.mean()*.62; b=boya('painted_metal_shutter',.95,7,.5); m=np.clip((b[0][...,:1]-b[0][...,2:])*4,0,1); return d*(1-m)+b[0]*m,b[1],b[2]
L+=[boya('box_profile_metal_sheet',.95,6,1.),boya(None,.93,8,.6),tugla(),siva(),kepenk(),yazilar(),yazilar2()]
def b64(a,q): f=io.BytesIO(); Image.fromarray((np.clip(a,0,1)*255+.5).astype('u1')).save(f,'JPEG',quality=q,subsampling=0 if q in(79,) else 2,optimize=True); return 'data:image/jpeg;base64,'+base64.b64encode(f.getvalue()).decode()
D=[];Q=[];ort=[]
for c,n,r in L: D.append(b64(c,80)); Q.append(b64(np.dstack([n,r]),79)); ort.append([round(float(v),3) for v in np.clip(c,0,1).mean((0,1))])
open(f'{O}/koy_doku.js','w').write('window.KOYD='+json.dumps(dict(c=D,n=Q))+';'); print('katman',len(L),'MB',(sum(map(len,D))+sum(map(len,Q)))/1e6,ort)
