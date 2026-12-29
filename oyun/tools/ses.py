# Gerçek kayıtlardan oyun sesleri: kusursuz döngüler, tek tek ayrılmış adımlar, çamur/çakıl tekerlek dokuları -> assets/ses.js
# kullanım: python ses.py <kayıt klasörü> <assets çıktı klasörü> [dinleme klasörü]
import sys,os,subprocess,json,base64,numpy as np
from scipy.signal import butter,sosfiltfilt,fftconvolve
from scipy.ndimage import uniform_filter1d
A,O=sys.argv[1:3]; DBG=sys.argv[3] if len(sys.argv)>3 else None; SR=44100; R=np.random.default_rng(4)
def ld(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{A}/{f}','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,'f4').astype('f8')
def flt(x,k,f,o=2): return sosfiltfilt(butter(o,np.array(f)/(SR/2),k,output='sos'),x)
hp=lambda x,f:flt(x,'highpass',f); lp=lambda x,f:flt(x,'lowpass',f); bp=lambda x,a,b:flt(x,'bandpass',(a,b))
rms=lambda x:np.sqrt(np.mean(x**2)+1e-12)
def lv(x,r,c=.97): x=x*r/rms(x); return np.tanh(x/c)*c
def rs(x,k): n=int(len(x)/k); return np.interp(np.arange(n)*k,np.arange(len(x)),x)
def loop(x,W=.18,ton=True):   # en iyi örtüşen uzunluk + çapraz geçiş
    w=int(W*SR); n=len(x); t=x[:w]
    if ton:
        a=n-w-int(.7*SR); s=x[a:n]; c=fftconvolve(s,t[::-1],'valid'); e=np.sqrt(fftconvolve(s**2,np.ones(w),'valid')+1e-9); L=a+int(np.argmax(c/e))
    else: L=n-w
    k=np.linspace(0,1,w); f,g=(k,1-k) if ton else (np.sqrt(k),np.sqrt(1-k)); y=x[:L].copy(); y[:w]=x[:w]*f+x[L:L+w]*g; return y
def norm_periyot(x,lo,hi):
    y=x[:SR*4]; A_=np.fft.irfft(np.abs(np.fft.rfft(y,2*len(y)))**2); a,b=int(SR/hi),int(SR/lo); return SR/(a+np.argmax(A_[a:b]))
def eq(x,*b):
    y=x.copy()
    for a,c,g in b: y=y+bp(x,a,c)*(10**(g/20)-1)
    return y
def split(x,thr=.3,pre=.012,dur=.34,gap=.3,hpf=110):   # vuruşları bul, tek tek kes
    x=hp(x,hpf); e=np.sqrt(np.convolve(x**2,np.ones(900)/900,'same')); out=[]; i=0; p=np.percentile(e,99.5)
    while i<len(x)-int(.12*SR):
        if e[i]>p*thr:
            j=i+int(np.argmax(e[i:i+int(.12*SR)])); a=max(0,i-int(pre*SR)); s=x[a:a+int(dur*SR)].copy()
            if len(s)>.15*SR: out.append((e[j],s))
            i=a+int(gap*SR)
        else: i+=200
    return [s for _,s in out]
def one(s,r=.12,fo=.4,top=9000):
    s=lp(s,top) if top<20000 else s; n=len(s); a=60; s[:a]*=np.linspace(0,1,a); k=int(n*fo); s[-k:]*=np.linspace(1,0,k)**1.5; m=int(min(n,.18*SR)); s=s*r/rms(s[:m]); return np.tanh(s/.85)*.85
def cloud(gr,sec,rate,lo=.7,hi=1.35,seed=1,env=None):   # taneleri rastgele üst üste bindir: döngü
    r=np.random.default_rng(seed); n=int(sec*SR); y=np.zeros(n)
    for q in range(int(rate*sec)):
        g=gr[r.integers(len(gr))]; g=rs(g,r.uniform(lo,hi)); p=r.integers(n); idx=(p+np.arange(len(g)))%n; y[idx]+=g*r.uniform(.35,1)
    return y
Z={}
def put(k,x,lp_=False,q=72): Z[k]=(x,lp_,q)
sat=lambda x,g:np.tanh(x/rms(x)*g)
# --- motorlar
INF={}
def engine(k,f,lo,hi,mul,E,g,r=.2,seg=None):
    x=ld(f); x=hp(x[int(seg[0]*SR):int(seg[1]*SR)] if seg else x,28); T=norm_periyot(x,lo,hi); INF[k]=round(T*mul); y=eq(x,*E); y=loop(lv(sat(y,g),r)); put(k,y,True,96); print(k,f,'temel %.1f Hz -> %d d/d'%(T,INF[k]),'%.2f sn'%(len(y)/SR))
engine('rolanti','esc_3-128160-A.wav',36,48,20,((60,140,5),(140,420,3),(3500,9000,-5)),.55)
engine('govde','esc_1-22882-A.wav',40,50,15,((50,200,3),(200,900,7)),.7,seg=(1.9,5))
engine('surus','esc_5-243773-A.wav',24,29.5,60,((60,200,4),(200,700,4),(3000,9000,-6)),.7)
engine('yuk','esc_5-243783-A.wav',23,29.5,60,((60,180,5),(180,650,7),(650,1600,4),(3500,9000,-5)),1.25,.24)
engine('takir','esc_3-259622-A.wav',30,60,20,((300,1200,4),(5000,12000,-8)),.6,.14)
engine('loder','esc_1-50661-A.wav',36,42,30,((60,200,2),(200,900,6)),.75)
engine('ekskavator','esc_5-209992-B.wav',34,39,20,((60,200,2),(200,1200,7)),.75)
engine('forklift','esc_5-232272-A.wav',40,47,30,((90,300,4),(300,1500,6)),.7)
st=ld('Car_Engine_Start_Up.ogg'); put('mars',lv(eq(rs(st,.78),(80,300,4),(2500,8000,-6)),.2))
# --- adımlar
def steps(k,L,r,n,**o):
    for i,s in enumerate(L[:n]): put(f'{k}{i}',one(s,r,**o))
    print(k,len(L[:n]))
gr=split(ld('esc_4-218304-A.wav'))+split(ld('esc_4-218304-B.wav')); dr=split(ld('esc_5-243025-A.wav')); steps('cakil',gr,.13,8,top=8000)
sand=[hp(ld(f'fan_Sand{a}{i}.ogg'),120) for a in 'LR' for i in(1,2,3)]
def mix(a,b,ka,kb): n=max(len(a),len(b)); y=np.zeros(n); y[:len(a)]+=a/rms(a)*ka; y[:len(b)]+=b/rms(b)*kb; return y
def tok(f,d,s): t=np.arange(int(.09*SR))/SR; return np.sin(2*np.pi*f*t*(1-1.6*t))*np.exp(-t/d)*s   # topuğun toprağa tok basışı
def body(s,f): y=s/rms(s); q=tok(f,.022,5.5); n=min(len(q),len(y)); y=y.copy(); y[300:300+n-300]+=q[:n-300]; return y
steps('toprak',[body(mix(dr[i%len(dr)],sand[i%6],1,.35),88+7*i) for i in range(6)],.12,6,top=5200)
gs=split(ld('esc_4-194979-A.wav'),thr=.45,gap=.4,dur=.36,hpf=220); lv1=[hp(ld(f),200) for f in('step_leaves01.ogg','step_leaves02.ogg')]
steps('ot',[body(mix(gs[i%len(gs)],lv1[i%2],1,.5),80+6*i)*1. for i in range(5)],.085,5,top=6500)
def trim(x,t=.06): m=np.abs(x); a=np.argmax(m>m.max()*t); b=len(x)-np.argmax(m[::-1]>m.max()*.02); return x[max(0,a-150):b]
mud=[trim(hp(ld('mud_%02d.ogg'%i),90)) for i in range(1,26)]
steps('camur',[body(mix(mud[i-1][:int(.42*SR)],dr[j%len(dr)],1,.3),76+5*j) for j,i in enumerate((4,5,13,14,3,20,17,2))],.13,8,top=6000)
wd=[trim(hp(ld(f'step_wood0{i}.ogg'),45),.02) for i in(1,2,3)]; steps('ahsap',[mix(wd[i],sand[i],1,.12) for i in range(3)],.12,3,top=4500)
# --- tekerlek/zemin dokuları (gerçek adım ve çamur tanelerinden)
sh=[one(s.copy(),.12,.8) for s in gr+dr]; sm=[s[:int(.16*SR)]*np.linspace(1,0,min(len(s),int(.16*SR)))**.7 for s in sh]
g=cloud(sm,5,95,.55,1.2,2); g2=cloud(sm,5,40,1.1,1.9,3); put('d_cakil',lv(lp(g+.5*g2,6500),.13),True)
ms=[one(m.copy(),.12,.6) for m in mud]; c=cloud(ms,5,26,.55,1.05,5)+.8*cloud([lp(m,900) for m in ms],5,20,.4,.75,6); put('d_camur',lv(lp(c,5200),.14),True)
fr=cloud([bp(s,250,2600) for s in sm],4,150,.5,.8,7); q=cloud([bp(m,180,1500) for m in ms],4,34,.35,.6,8); put('d_kay',lv(fr/rms(fr)+.9*q/rms(q),.14),True)
sp=[trim(ld(f'splash{i}.wav')) for i in(1,2)]; put('d_su',lv(cloud(sp+[sp[0][:SR]],5,5,.6,1.2,9)/.05+cloud(sp,5,12,.8,1.6,10)/.05,.12),True)
put('suya',one(sp[1][:int(1.2*SR)],.12))
# --- ortam
put('ruzgar',lv(loop(hp(ld('esc_3-136608-A.wav'),90),.6,False),.1),True); 
# yağmur: dört gerçek kayıt farklı boylarda üst üste (kulak tekrarı duymaz) -> açık hava; kabin: çatıya vuran damlalar
def uz(x,n,W=1.2):   # kısa kaydı kendi üstüne çapraz geçişle n örneğe uzat
    w=int(W*SR); y=np.zeros(n+w); i=0; r=np.random.default_rng(len(x))
    while i<n: o=r.integers(0,max(1,len(x)//4)); q=x[o:].copy(); m=min(len(q),n+w-i); q=q[:m]; k=min(w,len(q)//2); q[:k]*=np.sqrt(np.linspace(0,1,k)); q[-k:]*=np.sqrt(np.linspace(1,0,k)); y[i:i+m]+=q; i+=m-k
    return y[:n]
def duz(x,s=.5): e=np.sqrt(np.maximum(uniform_filter1d(x**2,int(s*SR)),0))+1e-4; return x/e*rms(x)   # ses düzeyi dalgalanmasın
n=int(14*SR); y1=hp(ld('esc_3-157149-A.wav'),140); y2=hp(ld('rain3.ogg')[SR*3:SR*24],160); y3=hp(ld('esc_1-17367-A.wav'),200); y4=hp(ld('esc_5-181766-A.wav'),260)
z=1.0*uz(y1,n)/rms(y1)+.75*uz(duz(y2),n)/rms(y2)+.35*uz(y4,n)/rms(y4); z=lp(z,9500); put('yagmur',lv(loop(duz(z,1.5),1.2,False),.1),True,80)
t1=hp(ld('esc_2-117625-A.wav'),70); t2=hp(ld('rainwin.wav')[SR:SR*8],90); z=1.0*uz(t1,n)/rms(t1)+.6*uz(t2,n)/rms(t2); z=eq(lp(z,5200),(120,420,4)); put('yagmur_kabin',lv(loop(duz(z,1.5),1.2,False),.1),True,80)
z=.9*uz(y3,int(6*SR))/rms(y3)+.5*uz(y1,int(6*SR))/rms(y1); put('fiskiye',lv(loop(eq(z,(1200,6000,4)),.8,False),.11),True)
# uzak gök gürültüsü: yavaş açılıp sönen, tizleri havada kaybolmuş gerçek kayıtlar
for i,(f,k,c) in enumerate((('esc_3-144891-A.wav',.8,900),('esc_4-125070-A.wav',.74,700),('esc_2-39441-A.wav',.7,650),('esc_3-103050-A.wav',.85,420),('esc_1-101296-A.wav',.72,800))):
    x=ld(f); m=np.abs(x)>1e-4; x=x[np.argmax(m):len(x)-np.argmax(m[::-1])]; x=lp(hp(rs(x,k),24),c); ir=np.random.default_rng(i).normal(size=int(2.6*SR))*np.exp(-np.arange(int(2.6*SR))/SR*1.7); ir=lp(ir,500); w=fftconvolve(np.concatenate([x,np.zeros(int(2.2*SR))]),ir/np.sqrt(np.sum(ir**2)))[:len(x)+int(2.2*SR)]; x=np.concatenate([x,np.zeros(int(2.2*SR))]); y=x/rms(x)*.75+w/rms(w)*.8; a=int(.25*SR); y[:a]*=np.linspace(0,1,a)**1.5; q=int(2.4*SR); y[-q:]*=np.linspace(1,0,q)**1.6; put(f'gok{i}',np.tanh(y*.16/rms(y)/.9)*.9,False,64)
b=hp(ld('birds_i.ogg'),900); put('kuslar',lv(loop(b[SR*2:SR*20],1,False),.05,.6),True); b2=hp(ld('esc_3-155577-A.wav'),1600); put('kuslar2',lv(loop(b2,.6,False),.045,.6),True)
# --- araç
h=ld('esc_2-54086-A.wav'); e=np.sqrt(np.convolve(h**2,np.ones(2000)/2000,'same')); i0=int(1.12*SR); h=hp(h[i0:i0+int(.62*SR)],150); hh=loop(h,.12); n=int(1.4*SR)
def tile(x,n): return np.tile(x,n//len(x)+1)[:n]
def chord(K): L=[loop(rs(tile(hh,int(2.2*SR)),k),.12) for k in K]; m=min(len(x) for x in L); return loop(sum(x[:m]/rms(x) for x in L),.12)
put('korna',lv(eq(chord((.5,.63)),(150,500,4)),.2),True); put('korna_kucuk',lv(hh,.16),True)
put('kapi_ac',one(rs(ld('Car_Door_Open.ogg'),.85),.12,.3)); put('kapi_kapat',one(rs(ld('Car_Door_Close.ogg'),.8),.2,.3)); put('el_freni',one(ld('Car_Parking_Brake.ogg'),.1,.2)); put('flasor',one(trim(ld('blink1.wav'))[:int(.2*SR)],.06,.3))
for i in range(1,5): put(f'darbe{i}',one(ld(f'gd_impact_{i}.wav'),.18,.4))
m=ld('mech_loop.flac'); put('hidrolik',lv(eq(loop(m[int(.25*SR):int(1.55*SR)]),(300,1500,10)),.13),True)
# --- motorlu testere (aynı kaydın rölanti ve kesme bölümleri), kırılan dal
c=ld('esc_4-149294-B.wav'); put('testere_kes',lv(loop(hp(c[int(.3*SR):int(4.7*SR)],70),.5,False),.16),True)
c=ld('esc_4-149294-A.wav'); put('testere_ral',lv(loop(hp(c[int(3.05*SR):int(4.2*SR)],70),.2,False),.09),True)
c=trim(ld('dal_kir.wav')); put('dal_kir',one(c[:int(1.4*SR)],.16,.35))
D={}; tot=0
for k,(x,L,q) in Z.items():
    P=int(.12*SR); y=np.concatenate([x[-P:],x,x[:P]]) if L else x; p=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','libmp3lame','-b:a',f'{q}k','-ar','44100','-f','mp3','-'],input=y.astype('f4').tobytes(),capture_output=True,check=True).stdout; tot+=len(p); D[k]=[base64.b64encode(p).decode(),round(len(x)/SR,5) if L else 0]
    if DBG: os.makedirs(DBG,exist_ok=True); subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-',f'{DBG}/{k}.wav'],input=x.astype('f4').tobytes(),check=True)
open(O+'/ses.js','w').write('window.SES='+json.dumps({'d':D,'rpm':INF})+';\n'); print(len(D),'ses',tot//1024,'KB',INF)
