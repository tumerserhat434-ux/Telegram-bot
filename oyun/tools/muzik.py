# Ana menü müziği: "Çamur Yolu" yol temasını notalardan çalar (FluidR3 GM kayıtları, MIT) ve oyuna gömer -> assets/muzik.js
# kullanım: python muzik.py <soundfont.sf2> <geçici klasör> <assets çıktı klasörü>
import sys,os,subprocess,base64,numpy as np,random,struct
from scipy.signal import butter,sosfilt,sosfiltfilt,fftconvolve
SF,T,O=sys.argv[1:4]; SR=44100; BPM=84; PPQ=480; R=random.Random(12)
E4,G4=64,67
# 40 ölçü 4/4, mi minör: A (tema) - B (yükseliş) - A' - C (bağlama sorar, gitar cevaplar) - A'' ; sonu başına bağlanır
BAR=4*PPQ; NB=40; END=NB*BAR
AK={'Em':[40,47,52,55,59,64],'G':[43,47,50,55,59,67],'D':[38,45,50,57,62,66],'C':[36,48,52,55,60,64],'Am':[33,45,52,57,60,64],'Bm':[35,47,54,59,62,66],'B7':[35,47,51,57,59,66]}
YOL=('Em Em G D '*2+'C G D Em C G Am B7 '+'Em Em G D '*2+'Am Em C D Am Em C B7 '+'Em Em G D C D Em Em').split(); assert len(YOL)==NB
ev=[]                                            # (tik, kanal, tür, a, b)
def nota(t,ch,n,v,d,j=6): t=int(t+R.gauss(0,j)); t=max(0,t); v=int(max(1,min(127,v+R.gauss(0,4)))); ev.append((t,ch,'on',n,v)); ev.append((int(t+d),ch,'off',n,0))
def kay(t,ch,a,b,d,n=14):                         # sürgü: perdeyi a yarım sesten b'ye kaydır (aralık 12)
    for i in range(n+1): k=i/n; k=k*k*(3-2*k); ev.append((int(t+d*k),ch,'pb',int(8192+(a+(b-a)*k)/12*8191),0))
def tit(t,ch,d,g=.22,hz=5.2):                    # vibrato
    n=int(d/PPQ*60/BPM*40)
    for i in range(n): k=i/n; ev.append((int(t+d*k),ch,'pb',int(8192+g*min(1,k*2.5)*np.sin(k*d/PPQ*60/BPM*hz*6.283)/12*8191),0))
def q(b,p): return b*BAR+p*PPQ
# 0 çelik telli gitar (arpej), 1 temiz elektro (ritim), 2 bas, 3 sürgü gitar (ezgi), 4 org, 5 bağlama yerine uzun saplı tel (banjo+gitar), 9 davul, 6 yaylı zemin
PR={0:25,1:27,2:33,3:28,4:16,5:105,6:48,7:25}
for b,a in enumerate(YOL):
    k=AK[a]; bol=b//8; n2=YOL[(b+1)%NB]
    # arpejli akustik
    ds=[0,3,2,4,3,5,4,3] if b%2 else [0,2,3,4,5,4,3,2]
    for i,s in enumerate(ds): sw=.06 if i%2 else 0; nota(q(b,i*.5+sw),0,k[s],(74 if i in(0,3,6) else 58)+(6 if bol in(1,4) else 0),PPQ*1.35)
    if bol in(1,3,4):                             # elektro: 2 ve 4'te sönük vuruş
        for p in(1,3,3.5):
            for j,n in enumerate(k[2:6]): nota(q(b,p)+j*9,1,n,(58 if p!=3.5 else 42),PPQ*(.42 if p<3.5 else .3))
    # bas
    r=k[0] if k[0]>=33 else k[0]+12
    if b>=4 or b<0:
        nota(q(b,0),2,r,92,PPQ*1.35); nota(q(b,1.5),2,r,74,PPQ*.45); nota(q(b,2),2,r+7 if a!='B7' else r+6,80,PPQ*.9); nota(q(b,3),2,r,78,PPQ*.45)
        nx=AK[n2][0]; nota(q(b,3.5),2,(nx if nx>=33 else nx+12)-(2 if nx-r>0 else -2),72,PPQ*.42)
    else: nota(q(b,0),2,r,74,PPQ*3.6)
    # org zemin
    if bol in(1,2,4) or b>=6:
        for n in k[3:6]: nota(q(b,0)+R.randint(0,20),4,n,44 if bol!=1 else 52,BAR*.98,0)
    if bol in(1,3,4):
        for n in(k[2]+12,k[4]+12 if k[4]<62 else k[4]): nota(q(b,0),6,n,40+(b%8)*3,BAR*1.02,0)
    # davul
    if b>=4:
        dol=b%8==7
        for p in((0,2.5) if bol!=3 else (0,)): nota(q(b,p),9,36,96 if p==0 else 78,60,3)
        if bol!=3: nota(q(b,1.5),9,36,58,60,3)
        for p in(1,3): nota(q(b,p),9,38 if bol in(1,4) else 37,86 if bol in(1,4) else 74,60,3)
        for i in range(8): nota(q(b,i*.5+(.06 if i%2 else 0)),9,(51 if bol in(1,4) else 42) if not(i==7 and b%4==3 and bol not in(1,4)) else 46,((62 if i%2==0 else 44) if bol not in(1,4) else (44 if i%2==0 else 30)),40,4)
        nota(q(b,2.75),9,38,26,40,3)
        if b%8==0: nota(q(b,0),9,49,84,80,2)
        if dol:
            for i,(p,n) in enumerate(((3,45),(3.25,45),(3.5,43),(3.75,41))): nota(q(b,p),9,n,72+i*7,60,3)
    else:
        for i in range(4): nota(q(b,i+.5),9,70,40,40,4)
# ezgi: (ölçü, vuruş, nota, süre, sürgü başı)
A=[(0,0,64,1.5,-2),(0,1.5,67,.5,0),(0,2,69,1,-1),(0,3,67,.5,0),(0,3.5,64,.5,0),(1,0,62,.75,0),(1,.75,64,2.6,-2),(2,0,67,1.5,-2),(2,1.5,69,.5,0),(2,2,71,1.4,-2),(2,3.5,69,.5,0),(3,0,69,1,-1),(3,1,66,.5,0),(3,1.5,62,2.2,0)]
A2=[(0,0,71,1.5,-2),(0,1.5,69,.5,0),(0,2,67,1,0),(0,3,64,.9,-1),(1,0,67,.5,0),(1,.5,69,.5,0),(1,1,64,2.6,-2),(2,0,67,1,-2),(2,1,71,1,-2),(2,2,74,1.5,-3),(2,3.5,71,.5,0),(3,0,69,1.5,-2),(3,1.5,66,.5,0),(3,2,64,1.9,0)]
B=[(0,0,76,2,-4),(0,2,74,.5,0),(0,2.5,72,.5,0),(0,3,71,1,0),(1,0,71,1.5,-2),(1,1.5,67,.5,0),(1,2,62,1.8,0),(2,0,69,1.5,-3),(2,1.5,71,.5,0),(2,2,74,1.8,-2),(3,0,71,1,0),(3,1,67,.5,0),(3,1.5,64,2.3,-2),
   (4,0,76,1.5,-4),(4,1.5,79,.5,0),(4,2,76,1.8,-1),(5,0,74,1.5,-2),(5,1.5,71,.5,0),(5,2,67,1.8,0),(6,0,72,1,-2),(6,1,71,.5,0),(6,1.5,69,2.3,0),(7,0,71,1,-1),(7,1,69,.5,0),(7,1.5,66,.5,0),(7,2,63,1.9,0)]
def surgu(L,b0,v=84,ch=3):
    for b,p,n,d,s in L:
        t=q(b0+b,p); D=d*PPQ
        ev.append((t-12,ch,'pb',int(8192+s/12*8191),0)); nota(t,ch,n,v,D*.99,2)
        if s: kay(t,ch,s,0,min(PPQ*.42,D*.4))
        if d>=1: tit(t+min(PPQ*.55,D*.45),ch,D*.5)
        ev.append((int(t+D-4),ch,'pb',8192,0))
surgu(A,4,78); surgu(B,8,88); surgu(A,16,82); surgu(A2,20,84); surgu(A2,32,88); surgu([(0,0,72,1.5,-3),(0,1.5,71,.5,0),(0,2,67,1.8,0),(1,0,69,1.5,-2),(1,1.5,66,.5,0),(1,2,62,1.8,0),(2,0,64,3.6,-2)],36,82)
# C bölümü: bağlama tavrı (çift tel, çırpma) ve gitar cevabı
BG=[(0,0,69,.5),(0,.5,72,.25),(0,.75,71,.25),(0,1,69,.5),(0,1.5,67,.5),(0,2,69,1.5),(0,3.5,67,.25),(0,3.75,69,.25),(1,0,71,.5),(1,.5,69,.25),(1,.75,67,.25),(1,1,64,1.4),
    (4,0,76,.5),(4,.5,74,.25),(4,.75,72,.25),(4,1,71,.5),(4,1.5,72,.5),(4,2,69,1.5),(4,3.5,71,.25),(4,3.75,72,.25),(5,0,71,.5),(5,.5,69,.25),(5,.75,67,.25),(5,1,64,1.4)]
for b,p,n,d in BG:
    t=q(24+b,p); m=max(1,int(d/.25))
    for i in range(m): vv=96 if i==0 else 62+8*(i%2); nota(t+i*PPQ*.25,5,n,vv,PPQ*.3,4); nota(t+i*PPQ*.25+7,7,n-12,vv-22,PPQ*.3,4); nota(t+i*PPQ*.25+5,7,57 if b%4==0 else 52,46,PPQ*.3,4)
surgu([(2,0,67,1,-3),(2,1,64,.5,0),(2,1.5,60,.5,0),(2,2,64,1.8,-2),(3,0,66,1.5,-2),(3,1.5,69,.5,0),(3,2,62,1.8,0),(6,0,67,1,-3),(6,1,72,1,-2),(6,2,71,1.8,0),(7,0,69,1,-1),(7,1,66,1,0),(7,2,63,1.9,-1)],24,86)
# --- MIDI yaz: her çalgı ayrı kayıt (karışım elde yapılır)
def vl(n):
    n=int(n); b=[n&127]; n>>=7
    while n: b.insert(0,n&127|128); n>>=7
    return bytes(b)
def mid(ch,f):
    L=sorted([e for e in ev if e[1]==ch],key=lambda e:(e[0],e[2]=='on')); d=b'\x00\xff\x51\x03'+int(6e7/BPM).to_bytes(3,'big')
    if ch!=9: d+=b'\x00'+bytes([0xC0|ch,PR[ch]])
    d+=b''.join(b'\x00'+bytes([0xB0|ch,c,v]) for c,v in((101,0),(100,0),(6,12),(38,0),(7,110),(10,64)))
    t0=0; ek=[]
    for r in(0,1): ek+=[(e[0]+r*END,*e[1:]) for e in L]       # iki kez çal: ikinci tur kesintisiz döngü olur (kuyruklar üst üste)
    for t,c,k,a,b in sorted(ek,key=lambda e:e[0]):
        d+=vl(max(0,t-t0)); t0=max(t0,t); d+=bytes([0x90|c,a,b]) if k=='on' else bytes([0x80|c,a,0]) if k=='off' else bytes([0xE0|c,min(16383,max(0,a))&127,min(16383,max(0,a))>>7])
    d+=vl(PPQ*8)+b'\xff\x2f\x00'; open(f,'wb').write(b'MThd'+struct.pack('>IHHH',6,0,1,PPQ)+b'MTrk'+struct.pack('>I',len(d))+d)
L_=int(END/PPQ*60/BPM*SR); W={}
ps=[]
for ch in(0,1,2,3,4,5,6,7,9): mid(ch,f'{T}/k{ch}.mid'); ps.append((ch,subprocess.Popen(['fluidsynth','-ni','-q','-g','.7','-R','0','-C','0','-r',str(SR),'-O','float','-T','raw','-F',f'{T}/k{ch}.raw',SF,f'{T}/k{ch}.mid'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)))
for ch,p in ps: p.wait(); a=np.fromfile(f'{T}/k{ch}.raw','f4').reshape(-1,2).astype('f8'); a=np.pad(a,((0,max(0,2*L_-len(a))),(0,0))); W[ch]=a[:2*L_]
sos=lambda k,f,o=2: butter(o,np.array(f)/(SR/2),k,output='sos')
def flt(x,k,f,o=2): return sosfilt(sos(k,f,o),x,axis=0)
def pik(x,a,b,g): return x+flt(x,'bandpass',(a,b),1)*(10**(g/20)-1)
def pan(x,p): m=x.mean(1); return np.stack([m*np.cos((p+1)*np.pi/4),m*np.sin((p+1)*np.pi/4)],1)*1.3
def rms(x): return np.sqrt((x**2).mean()+1e-12)
def lv(x,db): return x*10**(db/20)/ (np.sqrt(np.mean(np.sort(np.abs(x.mean(1)))[-len(x)//4:]**2))+1e-9)
# sürgü gitar: lambalı amfi (yumuşak doyum + kabin süzgeci) + yankı
g=lv(flt(W[3],'highpass',110),0); g=np.tanh(g*1.9+.12)-np.tanh(.12); g=flt(flt(g,'lowpass',3600,2),'highpass',140); g=pik(g,1200,2600,4); d=int(SR*60/BPM*.75); y=np.zeros_like(g); y[d:,0]=g[:-d,1]; y2=np.zeros_like(g); y2[2*d:,1]=g[:-2*d,0]; g=pan(g,.12)+.2*flt(y,'lowpass',2200)+.12*flt(y2,'lowpass',1800)
bas=lv(flt(W[2],'lowpass',2600),0); bas=np.tanh(bas*1.2)/1.2
e=lv(W[1],0); e=np.tanh(e*1.2); e=flt(flt(e,'lowpass',4200),'highpass',180)
nb=np.random.default_rng(3)
def oda(x,sec,a,hp=220,lp=5200):                 # oda yankısı
    n=int(sec*SR); ir=np.stack([nb.standard_normal(n),nb.standard_normal(n)],1)*np.exp(-np.arange(n)/SR*6.9/sec)[:,None]; ir[:int(.012*SR)]*=.0; ir=flt(flt(ir,'lowpass',lp),'highpass',hp); ir/=np.sqrt((ir**2).sum(0)); return np.stack([fftconvolve(x[:,i],ir[:,i])[:len(x)] for i in(0,1)],1)*a
K={0:pan(lv(flt(pik(W[0],2500,6000,2.5),'highpass',95),-13.5),-.32),1:pan(lv(e,-20),.45),2:pan(lv(bas,-11.5),0),3:lv(g,-12.5),4:pan(lv(flt(W[4],'lowpass',2600),-25),.25),5:pan(lv(pik(W[5],1500,4000,3),-15.5),-.2),6:lv(flt(W[6],'lowpass',3800),-26),7:pan(lv(W[7],-20),.05),9:lv(flt(W[9],'highpass',35),-14)}
kuru=sum(K.values()); yan=oda(K[0]*.5+K[3]*.9+K[5]*.8+K[9]*.35+K[1]*.4+K[7]*.5,1.9,.34)
m=kuru+yan; m=flt(m,'highpass',32); m=pik(m,180,420,-1.6); m=pik(m,60,110,1.2); m=pik(m,7000,14000,2.0)
# bant doyumu + yumuşak sıkıştırma
en=np.sqrt(sosfiltfilt(sos('lowpass',5.,1),(m**2).mean(1)).clip(1e-9)); th=np.percentile(en,60); kz=np.where(en>th,(en/th)**-.38,1); m=m*kz[:,None]; m=m/np.percentile(np.abs(m),99.7)*.82; m=np.tanh(m*1.15)/1.05
y=m[L_:2*L_]; print('sure',L_/SR,'rms',rms(y),'tepe',abs(y).max())
y.astype('f4').tofile(f'{T}/m.raw')
subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i',f'{T}/m.raw','-c:a','libmp3lame','-b:a','96k',f'{T}/m.mp3'],check=True)
subprocess.run(['ffmpeg','-y','-v','error','-i',f'{T}/m.mp3','-lavfi','showspectrumpic=s=1200x400:legend=0',f'{T}/m.png'])
open(O+'/muzik.js','w').write('window.MUZIK={L:%.6f,d:"%s"};\n'%(L_/SR,base64.b64encode(open(f'{T}/m.mp3','rb').read()).decode())); print(os.path.getsize(O+'/muzik.js'))
