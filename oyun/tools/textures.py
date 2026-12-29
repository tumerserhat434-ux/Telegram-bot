# Prosedürel gürültüden döşenebilir PBR dokular (renk + normal + yükseklik)
import numpy as np, sys, math
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, map_coordinates
N=512; R=np.random.default_rng(5)
def fbm(beta,lo=1,hi=256,ax=1,ay=1):       # spektral (FFT) gürültü: kusursuz döşenir
    f=np.fft.fftfreq(N)*N; X,Y=np.meshgrid(f*ax,f*ay); r=np.hypot(X,Y); a=np.where((r>=lo)&(r<=hi),1/np.maximum(r,1e-6)**beta,0)
    n=np.fft.ifft2(a*np.exp(2j*math.pi*R.random((N,N)))).real; n-=n.mean(); return n/n.std()
def s(n,k=1): return .5+.5*np.tanh(n*k)
def wor(c,second=False,jit=1):               # Worley/hücre
    P=(np.stack(np.meshgrid(np.arange(c),np.arange(c)),-1).reshape(-1,2)+.5+(R.random((c*c,2))-.5)*jit)*N/c
    from scipy.spatial import cKDTree
    Q=np.concatenate([P+[i*N,j*N] for i in(-1,0,1) for j in(-1,0,1)]); I=np.tile(np.arange(c*c),9)
    g=np.stack(np.meshgrid(np.arange(N),np.arange(N)),-1).reshape(-1,2); d,i=cKDTree(Q).query(g,k=2)
    return d[:,0].reshape(N,N)*c/N,d[:,1].reshape(N,N)*c/N,I[i[:,0]].reshape(N,N)
def warp(a,k,b=1.8):
    y,x=np.mgrid[0:N,0:N]; return map_coordinates(a,[y+fbm(b)*k,x+fbm(b)*k],order=1,mode='grid-wrap')
def mix(a,b,t): return a*(1-t[...,None])+b*t[...,None]
C=lambda h:np.array([int(h[i:i+2],16)/255 for i in(0,2,4)])
def norm01(h): return (h-h.min())/(h.max()-h.min())
def stones(c,lv,seed=0):
    h=np.zeros((N,N)); idm=np.zeros((N,N))
    for cc,a in lv:
        d1,d2,i=wor(cc,jit=.9); e=np.clip((d2-d1)*1.6,0,1)**.55*a; r=R.random(cc*cc)[i]; m=e*(.5+.7*r)>h; h=np.where(m,e*(.5+.7*r),h); idm=np.where(m,r,idm)
    return h,idm
A=[];H=[];K=[]
def put(a,h,k): A.append(np.clip(a,0,1)); H.append(norm01(h)); K.append(k)
# 0 çamur: yumuşak yığınlar, yarıklar, küçük taşlar
b=warp(fbm(1.7,2,90),10); cl=np.abs(warp(fbm(1.5,4,60),8)); sm=fbm(1.0,30,200); st,si=stones(26,[(26,1)]); sm_=np.where(si>.93,st,0)
h=s(b,.7)*.6+np.clip(cl,0,1.2)*.3+sm*.025+sm_*.35
put(mix(mix(np.full((N,N,3),C('3b2a1c')),C('6b5038'),s(b+.3*sm,.8)),C('857a69'),np.clip(sm_*2,0,1)*.45)*(.75+.35*np.clip(cl,0,1))[...,None],h,5)
# 1 çimen
g=np.zeros((N,N)); col=np.zeros((N,N)); im=Image.new('F',(N,N),0); im2=Image.new('F',(N,N),0); D=ImageDraw.Draw(im);D2=ImageDraw.Draw(im2)
for k in range(15000):
    x,y=R.random(2)*N; a=R.normal(-1.57,.8); l=R.uniform(8,24); z=k/15000*.8+.2*R.random(); c=R.random(); 
    for ox in(-N,0,N):
        for oy in(-N,0,N):
            X,Y=x+ox,y+oy
            if -30<X<N+30 and -30<Y<N+30: D.line([X,Y,X+math.cos(a)*l,Y+math.sin(a)*l],z,2); D2.line([X,Y,X+math.cos(a)*l,Y+math.sin(a)*l],c,2)
g=np.array(im);col=np.array(im2); d=s(fbm(1.6,1,12),.9)
put(mix(mix(np.full((N,N,3),C('3f4a22')),C('76803c'),col),C('9b8f55'),np.clip(d-.45,0,1)*.9)*(.45+.6*g)[...,None],g,3)
# 2 kaya: katman + çatlak
r1=warp(fbm(1.9,1,120),22); st=np.sin(warp(np.mgrid[0:N,0:N][0]/N*math.tau*7,16)*1+r1*.8); d1,d2,_=wor(7); cr=np.clip(np.abs(warp(fbm(1.7,1,60),14))*5,0,1)*.6+.4*np.clip(np.abs(warp(fbm(1.5,4,120),9))*4,0,1); h=s(r1,.7)*.7+st*.12+cr*.35+fbm(.9,40,220)*.02
put(mix(np.full((N,N,3),C('5f5a52')),C('a39a8b'),norm01(h)*.8+.1*s(fbm(1.2)))*(.6+.4*cr)[...,None]*(1+.05*fbm(.6,60,250))[...,None],h,7)
# 3 çakıl
h,i=stones(0,[(18,1),(30,.75),(52,.5)]); h=gaussian_filter(h,.7,mode='wrap'); put(mix(mix(np.full((N,N,3),C('6e675c')),C('b5ab9b'),i),C('8f7a63'),(i*7%1>.75)*.6)*(.28+.8*h)[...,None]*(1+.05*fbm(.5,60))[...,None],h,6)
# 4 orman zemini: iğne yaprak
im=Image.new('F',(N,N),0);im2=Image.new('F',(N,N),0);D=ImageDraw.Draw(im);D2=ImageDraw.Draw(im2)
for k in range(12000):
    x,y=R.random(2)*N;a=R.random()*6.28;l=R.uniform(6,18);c=R.random();z=k/12000
    for ox in(-N,0,N):
        for oy in(-N,0,N):
            X,Y=x+ox,y+oy
            if -20<X<N+20 and -20<Y<N+20: D.line([X,Y,X+math.cos(a)*l,Y+math.sin(a)*l],z,1);D2.line([X,Y,X+math.cos(a)*l,Y+math.sin(a)*l],c,1)
z=np.array(im);c=np.array(im2);m=s(fbm(1.7,1,20)-.6,1.4); put(mix(mix(np.full((N,N,3),C('33271a')),C('7c5a35'),c),C('4a5a26'),m*.8)*(.5+.6*z)[...,None],z*.6+m*.4,3)
# 5 kuru toprak
b=warp(fbm(1.8,1,100),8);st,si=stones(0,[(40,1)]);p=np.where(si>.8,st,0);h=s(b,.6)*.5+p*.5+fbm(.8,40)*.03; put(mix(mix(np.full((N,N,3),C('6a5237')),C('9a7d57'),s(b)),C('a59a88'),np.clip(p*2,0,1)*.8)*(1+.06*fbm(.7,30))[...,None],h,4)
y,x=np.mgrid[0:N,0:N]/N; ru=np.clip(warp(fbm(1.7,1,60),12)-.9,0,1)
# 6 oluklu sac
h=.5+.5*np.sin(x*math.tau*16); put(mix(np.full((N,N,3),C('e6e6e4')),C('8a6a50'),ru*.8)*(.82+.18*h)[...,None]*(1+.03*fbm(1.2,2,200,1,.15))[...,None],h,9)
# 7 ahşap kalas (y boyunca damar)
pl=np.floor(x*6);e=np.abs((x*6)%1-.5)*2;gr=fbm(1.2,1,200,.12 if 0 else 1,.08)
gr=np.fft.ifft2(np.fft.fft2(R.standard_normal((N,N)))*np.exp(-(np.fft.fftfreq(N)[:,None]*N/5)**2)*np.exp(-(np.fft.fftfreq(N)[None]*N/110)**2)).real;gr/=gr.std()
h=np.where(e>.955,0,.75+.12*np.tanh(gr)); put(np.ones((N,N,3))*(.78+.13*np.tanh(gr)+.13*(R.random(6)[pl.astype(int)]-.5))[...,None]*np.where(e>.955,.3,1)[...,None],h,3)
# 8 sıva
b=fbm(1.3,3,200);dr=s(fbm(1.8,1,30)-1.2,1.5);put(np.ones((N,N,3))*(.92+.035*b)[...,None]*(1-.28*dr)[...,None],b*.2+fbm(.7,40)*.05,1.5)
# 9 kiremit (z-y düzleminde sıra)
ro=8;co=12;yy=(y*ro)%1;xx=(x*co+(np.floor(y*ro)%2)*.5)%1;id_=R.random((ro,co+1))[np.floor(y*ro).astype(int),np.floor(x*co+(np.floor(y*ro)%2)*.5).astype(int)%co];h=np.sin(xx*math.pi)**.6*.6+yy*.5;put(np.ones((N,N,3))*(.62+.35*id_)[...,None]*(.45+.55*np.clip(np.sin(xx*math.pi)*2.2,0,1)*np.clip((1-yy)*6,0,1))[...,None]*(1+.05*fbm(1))[...,None],h,8)
# 10 beton
b=fbm(1.6,1,150);po=np.where(fbm(.9,30,120)>2.1,1,0);po=gaussian_filter(po*1.,1,mode='wrap');put(np.ones((N,N,3))*(.88+.07*np.tanh(b))[...,None]*(1-.4*po)[...,None],-po+.08*b,2)
# 11 kabuk
b=np.abs(warp(fbm(1.4,2,90,.22,1),7,1.6));h=np.clip(b,0,1.4);put(np.ones((N,N,3))*(.35+.55*norm01(h))[...,None],h,8)
AL=np.concatenate(A);NR=[]
for h,k in zip(H,K):
    h2=gaussian_filter(h,.6,mode='wrap');gx=(np.roll(h2,-1,1)-np.roll(h2,1,1))*k;gy=(np.roll(h2,-1,0)-np.roll(h2,1,0))*k;l=np.sqrt(gx*gx+gy*gy+1);NR.append(np.stack([.5-.5*gx/l,.5-.5*gy/l,h],-1))
o=sys.argv[1]
Image.fromarray((AL*255).astype('u1')).save(o+'/albedo.jpg',quality=84);Image.fromarray((np.concatenate(NR)*255).astype('u1')).save(o+'/normal.jpg',quality=88,subsampling=0)
# yaprak atlasları
def pine():
    S=512;im=Image.new('RGBA',(S,S),(38,52,26,0));D=ImageDraw.Draw(im)
    def tw(x,y,a,l,w):
        ex,ey=x+math.cos(a)*l,y+math.sin(a)*l;D.line([x,y,ex,ey],(70,52,34,255),w);n=int(l/3)
        for i in range(n):
            t=i/n;px,py=x+(ex-x)*t,y+(ey-y)*t
            for sd in(-1,1):
                b=a+sd*R.uniform(.6,1.15);q=R.uniform(16,27)*(1-.35*t);c=R.integers(0,46);D.line([px,py,px+math.cos(b)*q,py+math.sin(b)*q],(int(34+c*.8),int(58+c*1.1),int(28+c*.45),255),3)
    for i in range(13):
        y=S-10-i*36;l=(200-i*9)*R.uniform(.85,1.05)*(.55 if i==0 else 1)
        for sd in(-1,1): tw(S/2,y,-math.pi/2+sd*R.uniform(.85,1.1),l,4)
    tw(S/2,S,-math.pi/2,S-30,8);return im
def leaf():
    S=512;im=Image.new('RGBA',(S,S),(70,84,34,0));D=ImageDraw.Draw(im)
    for i in range(330):
        a=R.random()*6.28;r=230*R.random()**.6;x,y=S/2+math.cos(a)*r,S/2+math.sin(a)*r;b=R.random()*6.28;l=R.uniform(24,38);w=l*.36;c=R.integers(0,70);u=np.array([math.cos(b),math.sin(b)]);v=np.array([-u[1],u[0]])
        D.polygon([tuple(np.array([x,y])+u*l*k+v*w*q) for k,q in((0,0),(.3,.8),(.65,.7),(1,0),(.65,-.7),(.3,-.8))],(int(62+c),int(84+c*.75),int(28+c*.2),255))
    return im
at=Image.new('RGBA',(1024,512));at.paste(pine(),(0,0));at.paste(leaf(),(512,0));at.quantize(128,method=2).save(o+'/leaf.png',optimize=True)
at.convert('RGBA');print('doku tamam')
