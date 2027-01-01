# kabin.py çıktısını oyuna gömülü dosyaya çevirir: python kabin_paket.py <klasör> <assets/kabin.js>   (glb önceden gltfpack/meshopt ile küçültülür: kabin.q.glb)
import json,os,sys,base64,io,bpy,cv2
import numpy as np
from PIL import Image
O,out=sys.argv[1:3]; AD=sys.argv[3] if len(sys.argv)>3 else ''      # AD: tırın kabini (assets/kabin/<ad>.js)
rd=lambda n:cv2.imread(O+'/'+n,cv2.IMREAD_UNCHANGED)
def isik(ad):
    I=bpy.data.images.load(O+'/'+ad); l=np.empty(len(I.pixels),'f4'); I.pixels.foreach_get(l); l=l.reshape(I.size[1],I.size[0],-1)[::-1].copy(); m=(l[...,:3].max(-1)>0).astype('f4'); g=l[...,:3].mean(-1)
    # maskeli gürültü süzme: log uzayda, ada sınırını aşmadan
    v=np.log(np.maximum(g,1e-3))
    for d,s in((7,1.3),(9,.9),(11,.6)):
        num=np.zeros_like(v);den=np.zeros_like(v);r=d//2
        md=cv2.medianBlur(v,3)
        for y in range(-r,r+1):
            for x in range(-r,r+1):
                q=np.roll(v,(y,x),(0,1)); qm=np.roll(m,(y,x),(0,1)); w=qm*np.exp(-(x*x+y*y)/(2*(r*.6)**2)-((np.roll(md,(y,x),(0,1))-md)/s)**2); num+=w*q; den+=w
        v=np.where(den>1e-6,num/np.maximum(den,1e-6),v)
    g=np.exp(v)*m
    print('ışık',np.percentile(g[m>0],[5,25,50,75,95]))
    return np.clip(g**.45*.86+.14,0,1),m            # tek yönlü pencere ışığı: gölge derin ama siyah değil
ao,m=isik('kabin_l.exr')
def doldur(a,mk,n=6):
    a=a.copy();mk=mk.copy()
    for _ in range(n):
        k=np.ones((3,3),'f4'); w=cv2.filter2D(mk,-1,k); b=np.stack([cv2.filter2D(a[...,i]*mk,-1,k) for i in range(a.shape[2])],-1)/np.maximum(w,1e-6)[...,None]; t=(mk==0)&(w>0); a[t]=b[t]; mk[t]=1
    return a
a=rd('kabin_a.png')[...,:3][...,::-1].astype('f4'); a=255*(a/255)**.78; N=a.shape[0]
r=rd('kabin_r.png')[...,:3][...,::-1].astype('f4'); r=cv2.resize(r,(N//2,N//2),interpolation=cv2.INTER_AREA)
orm=np.dstack([ao*255,r[...,0],r[...,1]]); orm=doldur(orm,m)
n=rd('kabin_n.png')[...,:3][...,::-1]
if n.dtype!=np.uint8: n=(n/257).astype('u1')
def jpg(x,q,sz=None):
    im=Image.fromarray(np.clip(x,0,255).astype('u1'))
    if sz: im=im.resize((sz,sz),Image.LANCZOS)
    b=io.BytesIO(); im.save(b,'WEBP',quality=q,method=6); print(len(b.getvalue())//1024,'KB'); return 'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
c,o_,n_=jpg(a,86),jpg(orm,88),jpg(n,82)
# Hyper3D parçaları (varsa): ayrı ağ, kaplama ve ışık -> h:{g,c,n,o}; yer: göstergelerin, düğmelerin ve ekranın yeri
hx=''
if len(sys.argv)>4:
    PK=sys.argv[4]; b,mb=isik('p_l.exr'); rp=lambda k:cv2.imread(f'{PK}/p_{k}.png')[...,::-1].astype('f4'); yr=open(PK+'/yer.json').read(); yj=json.loads(yr); hc=255*(rp('c')/255)**yj.get('gama',.74)*yj.get('renk',[1,1,1]); ho=rp('o'); N=hc.shape[0]; ho=cv2.resize(ho,(N//2,N//2),interpolation=cv2.INTER_AREA); b=np.clip(b*1.12,.3,1); b=cv2.resize(doldur(b[...,None]*255,mb),(N//2,N//2)); ho=np.dstack([b,np.clip(ho[...,1]*.85+38,90,255),ho[...,2]*.7])
    hx=',\nh:{g:"%s",\nc:"%s",\nn:"%s",\no:"%s"},\nyer:%s'%(base64.b64encode(open(O+'/p.q.glb','rb').read()).decode(),jpg(hc,88),jpg(rp('n'),84),jpg(ho,86),yr.replace('\n',''))
gl=base64.b64encode(open(O+'/kabin.q.glb','rb').read()).decode()
open(out,'w').write(('(window.KABINT=window.KABINT||{}).%s={'%AD if AD else 'window.KABIN={')+'g:"%s",\nc:"%s",\nn:"%s",\no:"%s"%s};\n'%(gl,c,n_,o_,hx)); print(os.path.getsize(out)//1024,'KB toplam')
