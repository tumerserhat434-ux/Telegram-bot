# Doğa ve köy sesleri: CC0 kayıtlardan en temiz çağrıları ayıklar, çan seslerini üretir -> assets/ses_doga.js
# kullanım: python -I ses_doga.py <ham klasör> <çıktı.js>
import sys,subprocess,numpy as np,base64,json,os,tempfile
A,O=sys.argv[1:3]; SR=32000
def oku(f):
    r=subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True); return np.frombuffer(r.stdout,'f4').astype(float)
def hp(x,f0,f1=None):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); H=1/(1+(f0/np.maximum(f,1))**6); 
    if f1: H=H/(1+(f/f1)**8)
    return np.fft.irfft(X*H,len(x))
def olay(x,en=2.6,bos=.16,az=.18,n=1):   # sessizlikle ayrılmış en güçlü çağrılar
    w=int(SR*.02); e=np.sqrt(np.convolve(x**2,np.ones(w)/w,'same')); t=np.percentile(e,20); th=max(e.max()*.09,t*2.2); a=e>th; i=np.flatnonzero(a)
    if not len(i): return []
    L=[]; s=p=i[0]
    for k in i[1:]:
        if k-p>bos*SR: L.append((s,p)); s=k
        p=k
    L.append((s,p)); o=[]
    for s,p in L:
        if p-s<az*SR: continue
        p=min(p,s+int(en*SR)); o.append((e[s:p].max()/max(t,1e-5),max(0,s-int(.03*SR)),min(len(x),p+int(.12*SR))))
    return sorted(o,reverse=True)[:n]
def kes(x,s,p,tepe=.8):
    y=x[s:p].copy(); f=int(.012*SR); g=int(.10*SR); y[:f]*=np.linspace(0,1,f); y[-g:]*=np.linspace(1,0,g)**1.5; return y/np.abs(y).max()*tepe
def dongu(x,L,x0=0,cf=.6):   # dikişsiz döngü
    n=int(L*SR); c=int(cf*SR); y=x[x0:x0+n+c].copy(); k=np.linspace(0,np.pi/2,c); y[:c]=y[:c]*np.sin(k)+y[n:n+c]*np.cos(k); return y[:n]
D={}
def yaz(ad,y,br=48,dng=0):
    if dng: y=np.concatenate([y[-int(.05*SR):],y,y[:int(.12*SR)]])
    t=tempfile.mktemp('.mp3'); subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-b:a',f'{br}k',t],input=y.astype('f4').tobytes()); b=open(t,'rb').read(); os.remove(t); D[ad]=[base64.b64encode(b).decode(),round(dng,3)]; print(f'{ad:10s}{len(y)/SR:6.2f} s {len(b)//1024:4d} KB')
F=A+'/forest-bird-sounds/forest_birds/Forest Birds/Forest Birds '
for i,k in enumerate([1,2,3,5,6,7,8,9,10]): x=hp(oku(F+f'{k}.wav'),700); o=olay(x,3.2,.5); yaz(f'kus{i}',kes(x,*o[0][1:]) if o else kes(x,0,len(x)),40)
E_=A+'/esc/'; S={'horoz':['1-27724-A-1','1-44831-A-1','4-164859-A-1','5-200334-A-1'],'tavuk':[],'inek':[],'koyun':[],'karga':[],'kurbaga':[]}; lst=[l.split() for l in open(E_+'l')]
for ad,c,f0,en,say in(('horoz','rooster',250,3.,2),('tavuk','hen',300,1.6,4),('inek','cow',70,3.2,3),('koyun','sheep',160,2.,4),('karga','crow',300,1.8,4)):
    H=[]
    for f,k in lst:
        if k!=c or not os.path.exists(E_+f): continue
        x=hp(oku(E_+f),f0)
        for q,s,p in olay(x,en,.22,.2,2): H.append((q,f,x,s,p))
    H.sort(key=lambda h:-h[0]); g=[]; 
    for h in H:
        if sum(1 for z in g if z[1]==h[1])<(2 if len(H)<say*1.5 else 1) and len(g)<say: g.append(h)
    for i,(q,f,x,s,p) in enumerate(g): print('  ',f,round(q,1)); yaz(ad+str(i),kes(x,s,p),40)
K=A+'/frog-croaks/'; R=A+'/ribbit-frog-sounds/'
for i,f in enumerate([K+'croak_01_0.mp3',K+'croak_02.mp3',K+'croak_03.mp3',K+'croak_04.mp3',R+'ribbit_01.mp3',R+'ribbit_02.mp3']): x=hp(oku(f),120); yaz(f'kurb{i}',kes(x,0,len(x)),40)
G=A+'/dog-sounds/dog/Dog/'; x=hp(oku(A+'/dog-barking-mono/dog_barking_mono.wav'),120)
yaz('kopek0',kes(x,0,len(x)),40)
for i,f in enumerate(['Dog Bark.wav','Dog Bark 2.wav','Dog Bark 3.wav']): x=hp(oku(G+f),120); yaz(f'kopek{i+1}',kes(x,0,len(x)),40)
# gece: baykuş benzeri kuş, cırcır ve böcek döngüleri
B=A+'/birdcricketfrog-and-mosquito-sounds/birdsCrickets/birdsCrickets/'; x=hp(oku(B+'birdNight.wav'),200); yaz('gece0',kes(x,0,len(x)),40)
def baykus(f,s): 
    def h(L,k): t=np.arange(int(L*SR))/SR; a=np.sin(np.pi*np.clip(t/L,0,1))**.8; fr=f*(1+.035*np.sin(np.pi*t/L)); p=2*np.pi*np.cumsum(fr)/SR; return a*k*(np.sin(p)+.16*np.sin(2*p)+.05*np.sin(3*p))+a*k*.02*np.random.default_rng(3).normal(size=len(t))
    b=lambda q:np.zeros(int(q*SR)); return np.concatenate([h(.42,.8)]+([b(.55),h(.16,.5),b(.10),h(.75,1.)] if s else [b(.34),h(.30,.6),b(.28),h(.5,.9)]))
yaz('baykus0',baykus(385,1)*.6,40); yaz('baykus1',baykus(330,0)*.6,40)
H=[]
for f,k in lst:
    if k in('crickets','insects') and os.path.exists(E_+f): x=hp(oku(E_+f),1800); e=np.sqrt(np.mean(x.reshape(-1,3200)**2,1)); H.append((k,e.std()/max(e.mean(),1e-6),f,x))
H.sort(key=lambda h:h[1]); 
for ad,k in(('circir0','crickets'),('circir1','crickets'),('bocek0','insects')):
    h=next(h for h in H if h[0]==k); H.remove(h); y=dongu(h[3],4.0); y=y/np.sqrt(np.mean(y**2))*.12; print('  ',h[2],round(h[1],2)); yaz(ad,np.clip(y,-.95,.95),40,4.0)
# boyun çanı: dövme demir ve pirinç çanın kısmi tonları
r=np.random.default_rng(8)
def can(f,d,n):
    L=1.5; t=np.arange(int(L*SR))/SR; y=np.zeros(len(t)); a=0.
    for _ in range(n):
        for m,g,q in((1,1,1),(1.52,.7,.7),(2.31,.55,.5),(3.07,.35,.34),(4.4,.22,.2),(5.9,.12,.13)): i=int(a*SR); u=t[:len(t)-i]; y[i:]+=g*np.sin(2*np.pi*f*m*(1+r.normal()*.002)*u)*np.exp(-u/(d*q))*r.uniform(.6,1)*(1-np.exp(-u*900))
        a+=r.uniform(.11,.30)
    y[-3000:]*=np.linspace(1,0,3000); return y/np.abs(y).max()*.6
for i,(f,d,n) in enumerate([(640,.34,2),(560,.40,3),(910,.26,2),(1080,.22,3)]): yaz(f'can{i}',can(f,d,n),40)
open(O,'w').write('window.SESD='+json.dumps(D,separators=(',',':'))+';\n'); print(os.path.getsize(O)//1024,'KB')
