# garaj.py çıktısını oyuna paketler: ışık haritasına yer çizgilerini işler, dokuları küçültür -> assets/garaj.js
# kullanım: python garaj_paket.py <doku klasörü> <garaj.py çıktısı> <assets>
import sys,io,json,math,base64,glob,subprocess,os,numpy as np
from PIL import Image,ImageDraw,ImageFilter
from scipy.ndimage import gaussian_filter,zoom
A,O,C=sys.argv[1:4]; R=np.random.default_rng(5); J=json.load(open(O+'/garaj.json')); KM=J['KM']; Q=np.load(O+'/isik.npy')
def gur(h,w,s,t=0): a=gaussian_filter(R.standard_normal((h//s+4,w//s+4)),1.2,mode='wrap'); a=zoom(a,s,order=1)[:h,:w]; return (a-a.min())/(a.max()-a.min())
def lin(h): return np.array([((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in(0,2,4)])
# --- zemin boyası: 64 px = 1 m
P=64; X0,Z0=-13,-7; W,H=1664,1280; SS=3; m=Image.new('L',(W*SS,H*SS)); d=ImageDraw.Draw(m); px=lambda x,z:((x-X0)*P*SS,(z-Z0)*P*SS); TA=-1.17
def rot(x,z): return (x*math.cos(TA)+z*math.sin(TA),-x*math.sin(TA)+z*math.cos(TA))
def cizgi(a,b,w): 
    a,b=np.array(a,float),np.array(b,float); t=(b-a)/np.linalg.norm(b-a); n=np.array([-t[1],t[0]])*w/2; d.polygon([px(*(a+n)),px(*(b+n)),px(*(b-n)),px(*(a-n))],fill=255)
for s in(-1,1): cizgi(rot(s*2.05,-5.4),rot(s*2.05,5.2),.13)
cizgi(rot(-2.05,5.13),rot(2.05,5.13),.13)
beyaz=np.asarray(m.resize((W,H),Image.LANCZOS))/255.; m=Image.new('L',(W*SS,H*SS)); d=ImageDraw.Draw(m); z=Z0+1.75
for i in range(60): x=X0+i*.44; d.polygon([px(x,z-.1),px(x+.22,z-.1),px(x+.38,z+.1),px(x+.16,z+.1)],fill=255)
sari=np.asarray(m.resize((W,H),Image.LANCZOS))/255.; m=Image.new('L',(W*SS,H*SS)); d=ImageDraw.Draw(m); d.rectangle([*px(X0,z-.1),*px(X0+26,z+.1)],fill=255); serit=np.asarray(m.resize((W,H),Image.LANCZOS))/255.
as_=np.clip((gur(H,W,3)*.6+gur(H,W,14)*.7-.42)*4,0,1); T=np.ones((H,W,3))
T=T*(1-(beyaz*as_*.95)[...,None])+(beyaz*as_*.95)[...,None]*np.array([2.5,2.5,2.4]); k=(serit*as_)[...,None]; T=T*(1-k)+k*(sari[...,None]*np.array([2.5,1.55,.12])+(1-sari[...,None])*.16)
# yağ ve lastik izleri, ızgaralı su kanalı
yy,xx=np.mgrid[:H,:W]; X=X0+xx/P; ZZ=Z0+yy/P
for _ in range(26): cx,cz,r=R.uniform(-9,9),R.uniform(-4,9),R.uniform(.08,.45); q=np.hypot(X-cx,(ZZ-cz)*R.uniform(.8,1.4))/r+gur(H,W,24)*.9; T*=(1-.45*np.clip(1.5-q,0,1))[...,None]
for s in(-1,1):
    for of in(0,.35): lx=X*math.cos(-TA)+ZZ*math.sin(-TA)+of; T*=(1-.22*np.exp(-((lx-s*1.05)/.13)**2)*np.clip(gur(H,W,40)*1.7-.3,0,1))[...,None]
kn=(np.abs(ZZ-5.2)<.2); T[kn]=np.where((((X[kn]*P).astype(int)%4)<2)[:,None],.05,.62); ke=(np.abs(np.abs(ZZ-5.2)-.215)<.02); T[ke]=.8
T*=(.86+.26*gur(H,W,60))[...,None]; Q[:H,:W]*=T
E=np.clip(Q/KM,0,1); E=np.where(E<=.0031308,E*12.92,1.055*E**(1/2.4)-.055); L=Image.fromarray((E*255+R.uniform(-.5,.5,E.shape)).clip(0,255).astype('u1'))
# --- tuğla: örgü, derz, tuğladan tuğlaya renk farkı (1,9 m'de 8 tuğla, 24 sıra)
N=1024; hh=np.zeros((N,N)); id_=np.zeros((N,N),int); u=np.arange(N)/N; sr=(u*24).astype(int); fy=u*24-sr; 
for y in range(N): q=u*8+(sr[y]%2)*.5; i=q.astype(int)%8; fx=q-q.astype(int); e=np.minimum(np.minimum(fx,1-fx)*8/8*237.5,min(fy[y],1-fy[y])*79); hh[y]=np.clip((e-4.5)/3.5,0,1); id_[y]=sr[y]*8+i
def ts(s): a=gaussian_filter(R.standard_normal((N,N)),s,mode='wrap'); return (a-a.mean())/a.std()
ton=R.normal(0,1,24*8)[id_]; ton2=R.uniform(0,1,24*8)[id_]; b=lin('8f3a26')[None,None]*(1+.17*ton[...,None])*(1+.10*ts(1)[...,None]+.10*ts(6)[...,None]); b=np.where((ton2>.9)[...,None],b*.55,b); dz=lin('8d8579')*(1+.12*ts(1)[...,None]); hx=np.clip(hh+.10*ts(1.5)*hh,0,1); al=np.clip(dz*(1-hh[...,None])+b*hh[...,None],0,1); al*=(1-.35*np.clip(ts(40)*.5,0,1))[...,None]
def nrm(h,k): gx=(np.roll(h,-1,1)-np.roll(h,1,1))*k; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*k; n=np.stack([-gx,gy,np.ones_like(gx)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True); return Image.fromarray(((n*.5+.5)*255).astype('u1'))
s2=lambda a:Image.fromarray((np.where(a<=.0031308,a*12.92,1.055*np.clip(a,0,1)**(1/2.4)-.055)*255).clip(0,255).astype('u1')); tc,tn=s2(al),nrm(gaussian_filter(hx,1,mode='wrap'),1.6)
def dk(n,k,s): return Image.open([f for f in glob.glob(f'{A}/{n}/**/*{k}*',recursive=True) if f.endswith(('.jpg','.png'))][0]).convert('RGB').resize((s,s),Image.LANCZOS)
def ton_(im,h,k=1.): a=(np.asarray(im)/255.)**2.2; l=a.mean(-1,keepdims=True); l=1+(l/l.mean()-1)*k; return s2(np.clip(l*lin(h)*(1+(a/a.mean((0,1))-a.mean(-1,keepdims=True)/a.mean())*.25),0,1))
def b64(im,q): f=io.BytesIO(); im.save(f,'WEBP',quality=q,method=6); print(im.size,len(f.getvalue())//1024,'KB'); return 'data:image/webp;base64,'+base64.b64encode(f.getvalue()).decode()
D={'KM':KM,'isik':b64(L,84),'zc':b64(ton_(dk('concrete_floor_worn_001','diff',1024),'9b9a94',1.5),62),'zn':b64(dk('concrete_floor_worn_001','nor_gl',512),62),'sc':b64(ton_(dk('box_profile_metal_sheet','diff',512),'a4aaab',.9),66),'sn':b64(dk('box_profile_metal_sheet','nor_gl',512),70),'tc':b64(tc.resize((768,768),Image.LANCZOS),62),'tn':b64(tn.resize((768,768),Image.LANCZOS),62),'kc':b64(ton_(dk('painted_metal_shutter','diff',512),'b3b9bb',.9),62),'kn':b64(dk('painted_metal_shutter','nor_gl',512),68),'ec':b64(Image.open(O+'/esya_c.png'),72),'ea':b64(Image.open(O+'/esya_a.png'),60)}
subprocess.run(['npx','gltf-transform','quantize',O+'/garaj.glb',O+'/garaj.q.glb','--pattern','{NORMAL,TEXCOORD_*,COLOR_0}','--quantize-color','8','--quantize-texcoord','14'],cwd=os.environ.get('GT','.'),check=True,capture_output=True)
g=open(O+'/garaj.q.glb','rb').read(); D['g']=base64.b64encode(g).decode(); open(C+'/garaj.js','w').write('window.GARAJ='+json.dumps(D)+';\n'); print('glb',len(g)//1024,'toplam',os.path.getsize(C+'/garaj.js')//1024,'KB')
