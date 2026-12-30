# Arayüzün fırça darbeleri, tekerlek izi ve logosu: her şey gürültüden çizilir, hazır görsel kullanılmaz.
# python tools/firca.py <ara klasör> <Anton-Regular.ttf> <çıktı: assets/arayuz.css>
import sys,base64,numpy as np
from scipy.ndimage import gaussian_filter as gf, gaussian_filter1d as g1, map_coordinates as mc
from PIL import Image,ImageDraw,ImageFont
O,FT=sys.argv[1:3]
def nz(r,h,w,sy,sx):
    n=gf(r.standard_normal((h,w)),(sy,sx),mode='reflect'); return n/n.std()
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def firca(sd,w=1200,h=170,sol=.03,sag=.30,ust=.10,egri=6,dol=1.,ic1=0):
    """alfa maskesi: solda kısa, sağda uzun kuru kıl uçları"""
    r=np.random.default_rng(sd); y=np.arange(h)[:,None]/h; x=np.arange(w)[None]/w
    kil=nz(r,h,w,.9,160)*.75+nz(r,h,w,2.6,260)*.8+nz(r,h,w,.6,26)*.32
    k1=g1(r.standard_normal(h),1.1); k1/=k1.std(); k2=g1(r.standard_normal(h),9); k2/=k2.std()
    x0=sol*(.45+.28*k1+.35*k2)[:,None]; x1=1-sag*(.30+.17*k1+.22*k2)[:,None]
    e=g1(r.standard_normal((2,w)),60,axis=1); e/=e.std(); f=g1(r.standard_normal((2,w)),7,axis=1); f/=f.std()
    a=(ust*(1+.30*e[0]+.12*f[0]))[None]; b=(1-ust*(1+.30*e[1]+.12*f[1]))[None]
    ic=np.minimum.reduce([(x-x0)/.012,(x1-x)/.02,(y-a)/.035,(b-y)/.035])
    kuru=ss(1-sag*1.5,1.0,x)*1.9+ss(sol*2.6,0,x)*.9+ss(.16,0,np.minimum(y-a,b-y))*.9
    if ic1: kil=kil+2.6*ss(.44,.30,abs(y-.5))*ss(sol*.6,sol*1.8,x)*ss(ic1+.1,ic1-.12,x)  # yazının geldiği yer dolu: kuru çizgi yazının üstünü çizmesin
    m=ss(-.25,.35,kil+1.75*dol-kuru*1.25)*ss(0,1,ic)
    m*=1-.10*ss(.6,1.8,nz(r,h,w,.7,70))
    # sıçrayan damlalar
    for _ in range(26):
        cx=w*(1-sag*r.uniform(0,.75)); cy=h*r.uniform(.06,.94); q=r.uniform(.6,2.6); Y,X=np.ogrid[:h,:w]; m=np.maximum(m,np.clip(q-np.hypot(X-cx,(Y-cy)*1.3)+.5,0,1)*.9)
    if egri:
        X,Y=np.meshgrid(np.arange(w),np.arange(h)); m=mc(m,[Y-egri*np.sin(X/w*np.pi*1.2),X],order=1)
    return np.clip(m,0,1)
def yaz(m,ad,renk=(255,255,255)):
    im=np.zeros(m.shape+(4,),np.uint8); im[...,:3]=renk; im[...,3]=(m*255).astype(np.uint8); Image.fromarray(im).save(f'{O}/{ad}.webp',quality=70,alpha_quality=72,method=6)
yaz(firca(3,sag=.20,ust=.07,ic1=.80),'f1'); yaz(firca(11,sag=.13,ust=.05,dol=1.15,egri=3),'f2'); yaz(firca(23,w=900,h=230,sag=.62,sol=.02,ust=.05,dol=.95),'f3')
yaz(firca(31,w=1200,h=44,sag=.45,sol=.10,ust=.16,egri=3),'cz'); yaz(firca(47,w=720,h=190,sag=.09,sol=.05,ust=.045,egri=2,dol=1.35,ic1=.93),'dg')
# --- logo
r=np.random.default_rng(5); W,H=1500,820; F=ImageFont.truetype(FT,372)
def yazi(t,x,y,b=372,sp=6):
    im=Image.new('L',(W,H)); d=ImageDraw.Draw(im); f=ImageFont.truetype(FT,b)
    for c in t: d.text((x,y),c,font=f,fill=255,anchor='ls'); x+=d.textlength(c,font=f)+sp
    return np.asarray(im,float)/255
def yat(m,k=.17,e=-.075):
    X,Y=np.meshgrid(np.arange(W,dtype=float),np.arange(H,dtype=float)); X0=X-(H/2-Y)*k; Y0=Y-(X-W/2)*e; return mc(m,[Y0,X0],order=1)
def yip(m):
    b=gf(m,1.7)+.13*nz(r,H,W,1.5,5)+.07*nz(r,H,W,5,14); q=ss(.42,.58,b)*ss(.02,.12,gf(m,3)); s=ss(-.2,.5,nz(r,H,W,.9,60)*.8+nz(r,H,W,.8,9)*.5+1.75); return q*(.25+.75*s)*(1-.8*ss(1.9,2.4,nz(r,H,W,2.2,3)))
A=yip(yat(yazi('ÇAMUR',300,430))); B=yip(yat(yazi('YOLU',620,770,340)))
# tekerlek izi: iki sıra çapraz diş, soldan yazının altına kıvrılır
iz=Image.new('L',(W*2,H*2)); d=ImageDraw.Draw(iz); n=44
P=lambda t:(60+t*1150*(.35+.65*t)+0,H-40-t*150-250*np.exp(-((t-.0)/.30)**2)*0-430*(1-t)**3*0-190*np.sin(t*1.5)*(1-t))
for i in range(n):
    t=i/n; p=np.array(P(t)); q=np.array(P(t+.01)); u=(q-p)/np.linalg.norm(q-p); v=np.array([-u[1],u[0]]); g=84*(1-.35*t); L=1150*(.35+1.3*t)/n*.36
    for s in(-1,1):
        o=p+u*(9 if s>0 else 0); c=[o+v*s*g*.10,o+v*s*g*.10+u*L,o+v*s*g*.62+u*(L*1.9),o+v*s*g+u*(L*1.9),o+v*s*g+u*(L*.95),o+v*s*g*.6+u*L*.9]
        d.polygon([tuple(k*2) for k in c],fill=255)
T=np.asarray(iz.resize((W,H),Image.LANCZOS),float)/255; T=yip(T)*(.55+.45*ss(-.8,.6,nz(r,H,W,14,40)))
im=np.zeros((H,W,4)); y=np.linspace(0,1,H)[:,None]
def kat(m,c):
    global im; a=m[...,None]; im[...,:3]=im[...,:3]*(1-a)+np.array(c)*a; im[...,3]=im[...,3]*(1-m)+m
kat(T,(.93,.92,.89)); g=np.clip(gf(np.maximum(A,B),7)*2.2,0,1); kat(ss(.15,.8,g)*.92,(.055,.058,.06)); kat(A,(.965,.955,.925)); kat(B,(.99,.72,.07))
a=im[...,3]; ys,xs=np.where(a>.03); im=im[max(0,ys.min()-6):ys.max()+6,max(0,xs.min()-6):xs.max()+6]; I=Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8)); I.thumbnail((900,900),Image.LANCZOS); I.save(f'{O}/logo.webp',quality=82,alpha_quality=85,method=6); print(I.size)
U=lambda a: 'url(data:image/webp;base64,'+base64.b64encode(open(f'{O}/{a}.webp','rb').read()).decode()+')'
open(sys.argv[3],'w').write('/* tools/firca.py ile çizildi */\n:root{'+';'.join(f'--{a}:{U(a)}' for a in('f1','f2','f3','cz1','dg','logo') if a!='cz1')+f';--cizgi:{U("cz")}'+'}\n')
