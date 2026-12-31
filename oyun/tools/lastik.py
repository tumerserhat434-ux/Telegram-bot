# Arazi lastiği: diş ve yanak yüksekliği -> normal, renk, kir; dişleri gerçek geometri olan üç boy ağ -> assets/lastik.js
# kullanım: python lastik.py <doku kökü> <yazı tipi.ttf> <assets/lastik.js> [önizleme klasörü]
import sys,os,io,base64,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
A,FT,OUT=sys.argv[1:4]; PV=sys.argv[4] if len(sys.argv)>4 else None
N=1024; SS=2; HT,HY=600,344                      # doku satırları: sırt 0-600, yanak 600-944, jant içi 944-1024
CAM=os.environ.get('TIP')=='camur'     # çamur lastiği: seyrek, derin, ortada buluşan kalın dişler (assets/lastik2.js)
P5,PT,D=(3,.182,.036) if CAM else (5,.109,.019)                            # bir döşemede 5 diş adımı, adım boyu, diş derinliği (m)
rs=np.random.RandomState(4)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def nz(h,w,cy,cx,seed,okt=4):                     # x'te dikişsiz gürültü
    r=np.random.RandomState(seed); o=np.zeros((h,w),'f4'); k=1.; t=0
    for i in range(okt):
        a=r.rand(max(2,int(cy*2**i))+1,int(cx*2**i)).astype('f4'); a=np.concatenate([a[:,-2:],a,a[:,:2]],1); n=a.shape[1]-4
        gx=np.tile(((np.arange(w)+.5)/w*n+2-.5).astype('f4'),(h,1)); gy=np.tile(((np.arange(h)+.5)/h*(a.shape[0]-1)).astype('f4')[:,None],(1,w)); o+=k*cv2.remap(a,gx,gy,cv2.INTER_CUBIC); t+=k; k*=.55
    return o/t
def adim(p): return p-np.floor(p)
SL=.30 if CAM else .42                                            # diş eğimi (adım cinsinden)
QK=.012 if CAM else .045; QS=.150                                  # orta blok kenarı, omuz (yarı genişlik .15)
def kay(q): return SL*np.clip((QS-q)/(QS-QK),0,1.)
LG=.40 if CAM else .60                                            # dişin adımdaki payı
def sirt(ph,q):                                   # yükseklik (0 dip, 1 tepe); ph: adım, q: yanal (m)
    aq=np.abs(q); s=np.where(q>0,0.,.5); f=adim(ph+s-kay(aq)); e=.05
    lug=ss(-e*.5,e*.9,f)*(1-ss(LG-e*.9,LG+e*.5,f)); lug=np.maximum(lug,0)
    lug=lug*ss(QK-.0005,QK+.0045,aq)
    # dişte iki kılcal yarık + iç kenarda pah
    sp=np.abs(f-LG*.5-.03*np.sin(aq*240)); lug*=1-.42*(1-ss(.012,.026,sp))*ss(.060,.066,aq)*(1-ss(.128,.134,aq))
    # orta: zikzak blok sırası
    zz=.018*(2*np.abs(adim(ph)*2%2-1)-1)*.35; c=q-zz; fb=adim(ph*1.+.25+c*4.2); blk=(1-ss(.0315,.0355,np.abs(c)))*ss(0,.07,fb)*(1-ss(.80,.87,fb)); blk*=1-.5*(1-ss(.0012,.0026,np.abs(c))); blk*=0 if CAM else 1
    # dişler arası bağ + taş atıcı kabarcık
    bag=.38*(1-ss(.012,.018,np.abs(aq-.078)))*(1-lug); g=adim(ph+s-kay(aq)); ta=.30*(1-ss(.35,.6,np.hypot((g-(LG+1)/2)/.10,(aq-.115)/.011)))
    return np.maximum(np.maximum(lug,blk),np.maximum(bag,ta))
W=N*SS; H=HT*SS; QM=.205                          # q aralığı ±QM: omuzdan yanağa sarkan kısım dahil
q=((np.arange(H)+.5)/H*2-1)*QM; ph=(np.arange(W)+.5)/W*P5; PH,Q=np.meshgrid(ph,q); h=sirt(PH,Q).astype('f4')
aq=np.abs(Q); kuy=1-ss(.172,.198,aq)              # omuzdan aşağı sönen diş kuyruğu
h=h*kuy; h=cv2.GaussianBlur(h,(0,0),1.6)
asin=nz(H,W,14,30,1); kopuk=ss(.60,.70,nz(H,W,26,50,2))*(h>.6); hm=h*D*1000-kopuk*1.1-(asin-.5)*.8*(h>.5)-nz(H,W,60,120,3)*.35
def kucult(a): return cv2.resize(a,(N,a.shape[0]//SS),interpolation=cv2.INTER_AREA)
mmT=P5*PT*1000/W, 2*QM*1000/H
# --- yanak: yazılar, tırtıl, halkalar (r .575..0.925, çevrenin 1/3'ü)
HY2=HY*SS; rr=.575+(np.arange(HY2)+.5)/HY2*.35; th=(np.arange(W)+.5)/W; TH,RR=np.meshgrid(th,rr); y=np.zeros((HY2,W),'f4')
hal=lambda c,w,k:k*(1-ss(w*.5,w,np.abs(RR-c)))
y+=hal(.602,.008,3.)+hal(.628,.0035,1.4)+hal(.862,.0035,1.6)+hal(.900,.005,2.2)+hal(.668,.0022,.8)
y+=1.1*(.5+.5*np.sin(TH*np.pi*2*110))*ss(.640,.646,RR)*(1-ss(.658,.664,RR)); y+=1.6*(np.abs(adim(TH*60)-.5)<.28)*ss(.872,.876,RR)*(1-ss(.888,.892,RR))
def yazi(t,yuk,c,x,k,ara=0):
    f=ImageFont.truetype(FT,int(yuk/.35*HY2)); im=Image.new('L',(W,HY2)); d=ImageDraw.Draw(im); w=sum(d.textlength(ch,font=f)+ara for ch in t); px=x*W-w/2; cy=(c-.575)/.35*HY2
    for ch in t: d.text((px,cy),ch,font=f,fill=255,anchor='lm'); px+=d.textlength(ch,font=f)+ara
    return cv2.GaussianBlur(np.asarray(im)[::-1].astype('f4')/255 if 0 else np.asarray(im).astype('f4')/255,(0,0),1.3)*k
ys=np.zeros_like(y); ys+=yazi('BATAK ADAM' if CAM else 'ÇAMUR KRALI',.080,.765,.31,3.,12)+yazi('315/80 R22.5',.046,.745,.80,2.2,4)+yazi('M+S  156/150 L',.027,.792,.80,1.5,3)
_a=int((.640-.575)/.35*HY2);_b=int((.890-.575)/.35*HY2);ys[_a:_b]=ys[_a:_b][::-1].copy(); y+=ys; yn=nz(HY2,W,10,40,5); ym=y-(yn-.5)*.7-nz(HY2,W,60,200,6)*.25
mmY=(.52*2*np.pi*.75/3*1000/W, .35*.52*1000/HY2)
# --- jant içi (koyu sac)
HJ=(N-HT-HY); J=nz(HJ*SS,W,4,16,7)
def normal(z,mx,my,k=1.):
    u=(np.roll(z,-1,1)-np.roll(z,1,1))/(2*mx); v=np.gradient(z,axis=0)/my; n=np.dstack([-u*k,v*k,np.ones_like(z)]); return n/np.linalg.norm(n,axis=2,keepdims=True)
def cub(n): return cv2.resize(n.astype('f4'),(N,n.shape[0]//SS),interpolation=cv2.INTER_AREA)
nT=cub(normal(hm,*mmT,.62)); nY=cub(normal(ym,*mmY,1.25)); nJ=cub(normal(J*2,1.,1.,.6)); nn=np.vstack([nT,nY,nJ]); nn/=np.linalg.norm(nn,axis=2,keepdims=True)
# --- renk: lastik + kurumuş çamur (gerçek toprak fotoğrafı) + omuz tozu
im=cv2.imread(f'{A}/brown_mud_dry/1k/brown_mud_dry_diff_1k.jpg')[...,::-1].astype('f4')/255; mud=np.vstack([np.roll(im,300,1),im])[:N]**2.2*.62
hk=kucult(h); ho=cv2.GaussianBlur(np.hstack([hk]*3),(0,0),9)[:,N:2*N]; ao=np.clip(1-(ho-hk*.82)*1.05,.22,1); ao=np.where(hk>.8,np.maximum(ao,.86),ao)
gT=1-ss(.18,.62,hk); n1=kucult(nz(H,W,10,18,8)); kirT=np.clip(gT*(.55+.75*ss(.35,.6,n1)),0,1)*.94+ss(.55,.72,n1)*.30*(1-gT); kirT=np.maximum(kirT,ss(.150,.195,np.abs(q[::SS]))[:,None]*.34*(.5+n1))
yk=kucult(ym); yb=cv2.GaussianBlur(np.hstack([yk]*3),(0,0),5)[:,N:2*N]; aoY=np.clip(1+(yk-yb)*.10,.62,1.18); n2=kucult(nz(HY2,W,7,26,9)); yz=kucult(ys)/3
rk=rr[::SS][:,None]; kirY=.62*np.clip((.24+.55*ss(.42,.68,n2))*(1-.62*np.clip(yz,0,1))+.3*ss(.05,-.35,yk-yb),0,.9)*(.65+.35*ss(.60,.80,rk))
last=np.array([.030,.029,.028]); BR=lambda n:last*(.75+.6*n[...,None])
cT=(BR(n1)*(1-kirT[...,None])+mud[:HT]*kirT[...,None])*ao[...,None]; cY=(BR(n2)*(1+.35*np.clip(yz,0,1))[...,None]*(1-kirY[...,None])+mud[HT:HT+HY]*.72*kirY[...,None])*aoY[...,None]
j=kucult(J); cJ=np.array([.030,.026,.022])*(.5+j[...,None]); c=np.vstack([cT,cY,cJ])
rg=np.vstack([.80+.16*kirT-.10*(hk>.85)*(1-kirT),.66+.28*kirY,np.full((HJ,N),.85)]); orm=np.dstack([rg,np.zeros((N,N)),np.zeros((N,N))])
# --- ağ: her satır diş kenarlarını izler; tepe/dip köşeleri gerçek girinti
def ag(NP,isik=False):
    X=lambda x:x/.168*.15
    # (x, r/R, sönme: 1=diş derinliği tam, 0=düz, q)
    yan=[(.0,1.,0,.0),(.040,1.,0,.040),(.052,1.,1,.052),(.100,.997,1,.100),(.147,.990,1,.147),(.162,.972,1,.166),(.168,.925,.42,.192)]
    al=[(.168,.925),(.1695,.86),(.165,.76),(.153,.66),(.140,.605),(.134,.575)]
    e=.045; V=[];NR=[];UV=[];F=[]
    M=4 if not isik else 2
    def halka(x,r,ph0,ph1,dd,n,uf,v,tip):          # bir satır köşe; ph dizisi adım içindeki dört yer
        b=len(V)
        for k in range(NP):
            for m in range(M):
                f=ph0[m]; d=dd[m]; a=(k+f)/NP*2*np.pi; R=r-d; V.append((x if tip else x,np.cos(a)*R,np.sin(a)*R)); NR.append((n[0],np.cos(a)*n[1],np.sin(a)*n[1])); UV.append((uf(k+f),v))
        # kapanış
        for m in range(1): f=ph0[0]; a=f/NP*2*np.pi; R=r-dd[0]; V.append((x,np.cos(a)*R,np.sin(a)*R)); NR.append((n[0],np.cos(a)*n[1],np.sin(a)*n[1])); UV.append((uf(NP+f),v))
        return b
    LN=NP*M+1
    def bag(a,b,ters):
        for i in range(NP*M):
            p,q_,s,t=a+i,a+i+1,b+i+1,b+i; F.extend([(p,q_,s),(p,s,t)] if not ters else [(p,s,q_),(p,t,s)])
    Rm=1.; DD=D/.52
    rows=[(-1,k) for k in range(len(yan)-1,0,-1)]+[(1,k) for k in range(len(yan))]; bs=[]
    pr=[(s*yan[k][0],yan[k][1]) for s,k in rows]
    for i,(s,k) in enumerate(rows):
        x,r,so,q0=yan[k]; sh=float(kay(np.float64(q0)))-(0 if s>0 else .5); t=k==0
        if k==0: sh=float(kay(np.float64(0)))-.25
        elif k==1: sh+=0
        fz=[sh-e*.5,sh+e*.9,sh+LG-e*.9,sh+LG+e*.5]; dd=[DD*so,0,0,DD*so]
        if isik: fz=[sh,sh+LG]; dd=[DD*so*.35]*2
        a=np.array(pr[max(0,i-1)]);b=np.array(pr[min(len(pr)-1,i+1)]); tg=b-a; n=np.array([-tg[1],tg[0]*1.]); n=np.array([-(b[1]-a[1]),b[0]-a[0]])/np.hypot(*(b-a))
        bs.append(halka(s*X(x)/.52,r,fz,None,dd,n,lambda p:p/P5,((s*q0/QM+1)/2*HT)/N,1))
    for i in range(len(bs)-1): bag(bs[i],bs[i+1],False)
    # yanaklar
    for s in(1,-1):
        L=[]
        for i,(x,r) in enumerate(al):
            a=np.array(al[max(0,i-1)]);b=np.array(al[min(len(al)-1,i+1)]); n=np.array([(a[1]-b[1]),(b[0]-a[0])]); n=n/np.hypot(*n); 
            k=len(yan)-1; sh=float(kay(np.float64(yan[k][3])))-(0 if s>0 else .5); g=1-min(1,i/2); fz=[sh+m/M*(1-g)+g*([-e*.5,e*.9,LG-e*.9,LG+e*.5][m] if M==4 else [0,LG][m]) for m in range(M)]; dd=[DD*.42*(1 if m in(0,3) and M==4 and i==0 else 0) for m in range(M)]
            if i==0 and isik: dd=[DD*.42*.35]*2
            # yazı dışarıdan düz okunsun: dış yüzde u açıyla ters
            L.append(halka(s*X(x)/.52,r,fz,None,dd,(s*n[0],-n[1] if 0 else n[1]),(lambda p,s=s:-p/NP*3*s),(HT+(r-.575)/.35*HY*.996+.5)/N,1))
        for i in range(len(L)-1): bag(L[i],L[i+1],s<0)
    # dış yüz: topuktan janta inen koyu tambur
    L=[halka(X(x)/.52,r,[m/M for m in range(M)],None,[0]*M,n,lambda p:p/NP*2,v/N,1) for x,r,n,v in((.134,.578,(.3,-.95),950),(.118,.560,(.6,-.8),960),(.045,.553,(.2,-.98),972),(.0,.545,(.8,-.6),985),(-.012,.30,(1.,0),1000))]
    for i in range(len(L)-1): bag(L[i],L[i+1],False)
    # iç yüz: koyu jant tablası
    for s in(-1,):
        L=[halka(s*X(x)/.52,r,[m/M for m in range(M)],None,[0]*M,n,lambda p:p/NP*2,v/N,1) for x,r,n,v in((.134,.578,(.0,-1.),950),(.02,.55,(-.3,-.95),965),(.005,.30,(-1.,0),985),(.05,.17,(-1.,0),1000),(.06,.001,(-1.,0),1015))]
        for i in range(len(L)-1): bag(L[i],L[i+1],True)
    V_=np.array(V);NR_=np.array(NR,'f8');F_=np.array(F)
    fn=np.cross(V_[F_[:,1]]-V_[F_[:,0]],V_[F_[:,2]]-V_[F_[:,0]]); dt=(fn*NR_[F_].mean(1)).sum(1); print('ters',(dt<-1e-12).sum(),'/',len(F_))
    return V_,NR_,np.array(UV),F_
def b64(a): return base64.b64encode(a.tobytes()).decode()
o='window.LASTIK'+('2' if CAM else '')+'={HT:%d,'%HT
for ad,np_,isk in((('tir',18,False),('tirL',18,True)) if CAM else (('tir',30,False),('tirL',30,True),('buyuk',20,False),('kucuk',15,False))):
    V,NR,UV,F=ag(np_,isk); print(ad,len(V),len(F),V.min(0),V.max(0),UV.min(0),UV.max(0)); o+='%s:{p:"%s",n:"%s",u:"%s",i:"%s"},'%(ad,b64(np.round(V*32000).astype('<i2')),b64(np.round(NR*127).astype('i1')),b64(np.round(UV*4000).astype('<i2')),b64(F.astype('<u2')))
def wp(x,q): b=io.BytesIO(); Image.fromarray(np.clip(x*255+.5,0,255).astype('u1')).save(b,'WEBP',quality=q,method=6); print(len(b.getvalue())//1024,'KB'); return 'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
C=np.clip(c,0,1)**(1/2.2); NM=nn*.5+.5
open(OUT,'w').write(o+'c:"%s",o:"%s",m:"%s"};\n'%(wp(C,88),wp(cv2.resize(orm.astype('f4'),(512,512),interpolation=cv2.INTER_AREA),80),wp(NM,88))); print(os.path.getsize(OUT)//1024,'KB')
if PV: Image.fromarray((np.hstack([C,NM])*255).clip(0,255).astype('u1')).save(PV+'/lastik.png')
