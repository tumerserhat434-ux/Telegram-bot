# Köy malzemeleri: 24 katmanlı doku dizisi -> assets/koy_doku.js   (python koy_doku.py <Poly Haven kökü> <assets>)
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
def b64(a,q): f=io.BytesIO(); Image.fromarray((np.clip(a,0,1)*255+.5).astype('u1')).save(f,'JPEG',quality=q,subsampling=0 if q in(79,) else 2,optimize=True); return 'data:image/jpeg;base64,'+base64.b64encode(f.getvalue()).decode()
D=[];Q=[];ort=[]
for c,n,r in L: D.append(b64(c,80)); Q.append(b64(np.dstack([n,r]),79)); ort.append([round(float(v),3) for v in np.clip(c,0,1).mean((0,1))])
open(f'{O}/koy_doku.js','w').write('window.KOYD='+json.dumps(dict(c=D,n=Q))+';'); print('katman',len(L),'MB',(sum(map(len,D))+sum(map(len,Q)))/1e6,ort)
