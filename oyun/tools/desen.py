# Araç boya desenleri: 10 kaplama, 2x5 yaprak. Yan yüze serilir (sol: arka, sağ: ön; alt: etek, üst: tavan).
# kullanım: python desen.py <çıktı.png>
import numpy as np,cv2,sys,math
W,H,S=1024,384,2;w,h=W*S,H*S;rg=np.random.default_rng(7)
X,Y=np.meshgrid(np.linspace(0,1,w,dtype=np.float32),np.linspace(0,1,h,dtype=np.float32))   # Y: 0 üst
def nz(sx,sy,o=5,t=0):
    r=np.zeros((h,w),np.float32);a=1;T=0
    for i in range(o):
        g=rg.random((max(2,int(sy*2**i))+1,max(2,int(sx*2**i))+1)).astype(np.float32);r+=a*cv2.resize(g,(w,h),interpolation=cv2.INTER_CUBIC);T+=a;a*=.5
    return r/T
def c(q):q=q.lstrip('#');return np.array([int(q[i:i+2],16)for i in(0,2,4)],np.float32)/255
def ram(t,K):
    t=np.clip(t,0,1);o=np.zeros((h,w,3),np.float32)
    for i in range(3):o[...,i]=np.interp(t,[k[0]for k in K],[c(k[1])[i]for k in K])
    return o
def mix(a,b,t):return a+(b-a)*np.clip(t,0,1)[...,None]
def ss(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def poli(P,ad=1):
    m=np.zeros((h,w),np.uint8);cv2.fillPoly(m,[np.round(np.array(p)*16).astype(np.int32)for p in P],255,cv2.LINE_AA,4);return m.astype(np.float32)/255
def eskit(a,k=1):
    # güneşte solma, ince fırça izi, birkaç çizik
    s=nz(3,2,4);a=a*(1+.16*k*(s[...,None]-.5));g=a.mean(2,keepdims=True);a=a+(g-a)*(.10*k+.12*k*ss(.45,.7,nz(5,3,5))[...,None]);a*=1+.035*(nz(400,8,1)[...,None]-.5)
    m=np.zeros((h,w),np.uint8)
    for _ in range(46):
        x,y=rg.random()*w,rg.random()*h;l=rg.random()*150+20;t=rg.normal()*.35;cv2.line(m,(int(x),int(y)),(int(x+l),int(y+l*t)),int(60+rg.random()*90),1,cv2.LINE_AA)
    return np.clip(a+(m.astype(np.float32)/255*.10)[...,None],0,1)
R=[]
# ---- geçişli boyalar
def gecis(K,b1,b2,eg=.22):
    n=nz(2,2,3)-.5;t=1-Y+(X-.5)*eg+n*.10;a=ram(t,K)
    e=.30+.32*(1-X)**1.6-(1-Y);a=mix(a,np.broadcast_to(c(b1),a.shape),ss(-.004,.004,.028-np.abs(e))*.9);a=mix(a,np.broadcast_to(c(b2),a.shape),ss(-.003,.003,.009-np.abs(e-.055))*.8);return a
R+=[gecis([(0,'#2a0d12'),(.28,'#6d1a18'),(.55,'#b5461c'),(.8,'#cf8a3a'),(1,'#d9c08a')],'#e2cda0','#3a1012'),
    gecis([(0,'#0a1018'),(.35,'#14304a'),(.65,'#2b5f74'),(1,'#93a7a6')],'#c9d2cf','#0b1520'),
    gecis([(0,'#121a12'),(.32,'#24402a'),(.62,'#5a6d3c'),(1,'#cbc49c')],'#e0d9b8','#162216'),
    gecis([(0,'#0d0c0c'),(.38,'#2a1a14'),(.66,'#8a4a28'),(.86,'#b97a4c'),(1,'#d3a77c')],'#e0b78c','#120d0b')]
# ---- kamuflaj
n1,n2,n3=nz(7,3.2,4),nz(9,4,4),nz(12,5,4);a=np.broadcast_to(c('#6d6a4c'),(h,w,3)).copy()
a=mix(a,np.broadcast_to(c('#3c4a2c'),a.shape),ss(.505,.522,n1));a=mix(a,np.broadcast_to(c('#4a3524'),a.shape),ss(.535,.552,n2));a=mix(a,np.broadcast_to(c('#1b2018'),a.shape),ss(.57,.585,n3));R.append(a)
# ---- eski usul şeritler
a=ram(1-Y,[(0,'#3a2418'),(1,'#d8ccb0')])*0+c('#d6cab0');e0=.62-.30*ss(.35,.95,X)
for d,q,k in((.30,'#3b2318',.40),(.135,'#7c2f1b',.068),(.045,'#b5561f',.068),(-.04,'#d0933a',.055)):
    if d==.30:a=mix(a,np.broadcast_to(c(q),a.shape),ss(-.002,.002,Y-e0-.115))
    else:a=mix(a,np.broadcast_to(c(q),a.shape),ss(-.002,.002,k/2-np.abs(Y-e0-d+.04)))
R.append(a)
# ---- alev: önden arkaya uzanan diller
f=np.full((h,w),-9.,np.float32)
D=[(.90,.16,.10,.5),(.76,.13,.36,1.9),(.63,.12,.20,3.0),(.50,.115,.46,.4),(.38,.10,.30,2.2),(.26,.085,.56,4.0),(.97,.10,.55,5.2),(.57,.055,.62,1.2),(.83,.06,.66,3.6)]
for y0,g,uc,fz in D:
    t=np.clip((X-uc)/(1-uc),0,1);cy=y0+.055*np.sin(fz+X*9)*(1-t)+.03*np.sin(fz*2+X*17)*(1-t);f=np.maximum(f,np.where(X>uc,g*t**.62*(1-.38*np.exp(-((t-.45)/.2)**2))-np.abs(Y-cy),-9))
f=np.maximum(f,X-.90+.05*np.sin(Y*30));f=cv2.GaussianBlur(np.maximum(f,-.05),(0,0),5)
a=np.broadcast_to(c('#17181a'),(h,w,3))*(1+.25*(nz(3,2,3)[...,None]-.5));ic=ram(f/.115+.25*(X-.6),[(0,'#7a1710'),(.25,'#a92f12'),(.55,'#cc6417'),(.85,'#d99a34'),(1,'#e0b867')])
a=mix(a,np.broadcast_to(c('#d8cdb4'),a.shape),ss(-.013,-.009,f)*.85);a=mix(a,np.broadcast_to(c('#2a0b08'),a.shape),ss(-.0065,-.004,f));a=mix(a,ic,ss(0,.004,f));R.append(a)
# ---- dağ: sıra sıra sırtlar ve çamlar
a=ram(1-Y+.05*(nz(3,3,3)-.5),[(0,'#33464a'),(.35,'#5d7577'),(.6,'#95a09a'),(.8,'#b9a98e'),(1,'#8d8a83')])
x=np.arange(w)
def sirt(k,tb,g,se):
    r=np.random.default_rng(se);y=np.zeros(w);amp=g
    for i in range(7):
        N=int(k*2**i)+2;y+=np.interp(x,np.linspace(0,w,N),r.random(N))*amp;amp*=.5
    return tb-y
for i,(k,tb,g,q)in enumerate(((3,.62,.20,'#7f8f90'),(4,.72,.19,'#58706f'),(5,.82,.16,'#38524d'))):
    y=sirt(k,tb,g,20+i);m=ss(-.0015,.0015,Y-y[None,:].astype(np.float32));k2=np.broadcast_to(c(q),a.shape)*(1+.30*(nz(14,9,4)[...,None]-.5));k2=mix(k2,np.broadcast_to(c('#a9b0a8'),a.shape),ss(0,.22,Y-y[None,:])*.35);a=mix(a,k2.astype(np.float32),m)
for tb,q,n,b in((.90,'#24382f',120,.17),(1.0,'#131d18',80,.27)):
    y=sirt(4,tb,.10,int(tb*100));P=[]
    for i in range(n):
        x0=(i+rg.random()*.8)/n*w;bo=b*h*(.6+rg.random()*.6);yt=(y[int(min(w-1,x0))])*h+.05*h;K=int(8+rg.random()*4);L,Rr=[],[]
        for j in range(K):
            t0=j/K;t1=(j+1)/K;q1=bo*.17*(t1**.9)*(.8+rg.random()*.35);L+=[(x0-q1*.45*t0/t1,yt-bo*(1-t0)),(x0-q1,yt-bo*(1-t1)-bo*.01)];Rr+=[(x0+q1*.45*t0/t1,yt-bo*(1-t0)),(x0+q1*(.85+rg.random()*.3),yt-bo*(1-t1)-bo*.01)]
        P.append(L+Rr[::-1])

    im=np.zeros((h,w),np.uint8)
    for p in P:cv2.fillPoly(im,[np.round(np.array(p)*16).astype(np.int32)],255,cv2.LINE_AA,4)
    m=np.maximum(im.astype(np.float32)/255,ss(-.002,.002,Y-y[None,:].astype(np.float32)-.045));a=mix(a,np.broadcast_to(c(q),a.shape),m)
R.append(a)
# ---- kilim
KR=dict(k='#7c2019',l='#1f3047',o='#b77d2c',b='#d5c7a4',s='#191516',y='#3f4f34');a=np.broadcast_to(c(KR['k']),(h,w,3)).copy();p=h//64
def bant(y0,sat,ku):
    global a
    n=len(sat);
    for j,s in enumerate(sat):
        s=s+s[-2::-1];
        for i in range(w//p+1):
            a[(y0+j)*p:(y0+j+1)*p,i*p:(i+1)*p]=c(KR[s[i%max(1,len(s)-1)]])
def baklava(R0,ren,zem):
    L=[]
    for j in range(2*R0+1):
        d=abs(j-R0);L.append(''.join((ren[min(len(ren)-1,(i+d)//2)]if i+d<=R0 else zem[0]if(i+d-R0)%6<3 else zem[1])for i in range(R0+4,-1,-1)))
    return L
bant(34,['s'],0);bant(35,['b'],0);bant(36,['oooll','ollll','lllll'],0);bant(39,['b'],0)
bant(40,baklava(8,'boolbk','sk'),0);bant(57,['b'],0);bant(58,['oooll','ollll'],0);bant(60,['b'],0);bant(61,['s','s','s','s'],0);bant(6,['b'],0);bant(8,['o'],0)
a=cv2.GaussianBlur(a,(0,0),1.3)*(1+.10*(nz(300,200,1)[...,None]-.5));R.append(a)
# ---- altın işleme: kıvrık dallar ve laleler
a=ram(1-Y,[(0,'#4a0f17'),(.45,'#3d0c14'),(1,'#0f0708')]);m=np.zeros((h,w),np.uint8)
def yol(P,k0,k1):
    P=np.array(P);n=len(P)
    for i in range(n-1):cv2.line(m,tuple(np.round(P[i]*16).astype(int)),tuple(np.round(P[i+1]*16).astype(int)),255,max(1,int(round(k0+(k1-k0)*i/n))),cv2.LINE_AA,4)
def yap(x,y,a0,L,g):
    P=[];Q=[]
    for i in range(17):
        t=i/16;q=g*math.sin(math.pi*t)**.8;e=a0+.5*t;px,py=x+math.cos(e)*L*t,y+math.sin(e)*L*t;nx,ny=-math.sin(e),math.cos(e);P.append((px+nx*q,py+ny*q));Q.append((px-nx*q*.55,py-ny*q*.55))
    cv2.fillPoly(m,[np.round(np.array(P+Q[::-1])*16).astype(np.int32)],255,cv2.LINE_AA,4)
def lale(x,y,s,yn):
    for q in(-1,0,1):yap(x,y,yn*math.pi/2+q*.42-.25,s*(1.25 if q==0 else 1.15),s*.20)
    cv2.circle(m,(int(x),int(y)),int(s*.17),255,-1,cv2.LINE_AA)
cy=.70*h;T=w/8
yol([(x,cy+math.sin(x/T*math.pi)*.085*h)for x in range(0,w,6)],7,7)
for i in range(9):
    x0=i*T-T*.1;yn=1 if i%2 else -1;y0=cy+math.sin(x0/T*math.pi)*.085*h;P=[]
    for j in range(150):
        t=j/149;r=.155*h*(1-t)**.85+4;an=yn*(math.pi/2-t*math.pi*3.6);P.append((x0+T*.55+math.cos(an+math.pi*(yn<0)*0)*r*1.05-.0*t,cy-yn*.055*h*0+yn*-.03*h+math.sin(an)*r))
    yol(P,8,3)
    for j in(18,44,70,96):yap(*P[j],math.atan2(P[j+1][1]-P[j][1],P[j+1][0]-P[j][0])-yn*.9,.075*h*(1-j/190),.016*h)
    lale(x0+T*.02,cy-yn*.135*h,.105*h,-yn)
for y,k in((.40,5),(.425,2),(.965,6),(.94,2),(.13,3)):cv2.line(m,(0,int(y*h)),(w,int(y*h)),255,k,cv2.LINE_AA)
M=m.astype(np.float32)/255;go=cv2.dilate(m,np.ones((5,5),np.uint8)).astype(np.float32)/255;a=mix(a,np.broadcast_to(c('#120507'),a.shape),cv2.GaussianBlur(go,(0,0),2)*.8)
al=ram(.5+.5*np.sin(X*40+Y*9)*.35+.3*(nz(20,10,3)-.5)+.25*(cv2.GaussianBlur(M,(0,0),3)-cv2.GaussianBlur(np.roll(M,(5,5),(0,1)),(0,0),3)),[(0,'#6e4a1a'),(.5,'#b98d3e'),(1,'#e6cf8d')]);a=mix(a,al,M);R.append(a)
o=np.zeros((H*5,W*2,3),np.float32)
for i,a in enumerate(R):o[(i//2)*H:(i//2+1)*H,(i%2)*W:(i%2+1)*W]=cv2.resize(eskit(a.astype(np.float32)),(W,H),interpolation=cv2.INTER_AREA)
cv2.imwrite(sys.argv[1],(o[...,::-1]*255).astype(np.uint8));print([''.join('%02x'%int(v*255)for v in cv2.resize(a.astype(np.float32),(1,1),interpolation=cv2.INTER_AREA)[0,0])for a in R])
