# dorse.py çıktısını oyuna gömülü dosyaya çevirir: python dorse_paket.py <klasör> <assets/dorse.js>   (dorse.q.glb: gltf-transform quantize)
import os,sys,base64,io,bpy,cv2,numpy as np
from PIL import Image
O,out=sys.argv[1:3]; rd=lambda n:cv2.imread(O+'/'+n,cv2.IMREAD_UNCHANGED)[...,:3][...,::-1].astype('f4')
I=bpy.data.images.load(O+'/dorse_l.exr'); l=np.empty(len(I.pixels),'f4'); I.pixels.foreach_get(l); l=l.reshape(I.size[1],I.size[0],-1)[::-1]; m=(l[...,:3].max(-1)>0).astype('f4'); v=np.log(np.maximum(l[...,:3].mean(-1),1e-3)); md=cv2.medianBlur(v.astype('f4'),3); num=np.zeros_like(v); den=np.zeros_like(v)
for y in range(-3,4):
    for x in range(-3,4): q=lambda a:np.roll(a,(y,x),(0,1)); w=q(m)*np.exp(-(x*x+y*y)/8-((q(md)-md)/.8)**2); num+=w*q(v); den+=w
g=np.where(den>1e-6,np.exp(num/np.maximum(den,1e-6)),0)
def doldur(a,mk,n=5):
    a=a.copy();mk=mk.copy();k=np.ones((3,3),'f4')
    for _ in range(n): w=cv2.filter2D(mk,-1,k); b=np.dstack([cv2.filter2D(a[...,i]*mk,-1,k) for i in range(a.shape[2])])/np.maximum(w,1e-6)[...,None]; t=(mk==0)&(w>0); a[t]=b[t]; mk[t]=1
    return a
g=doldur(g[...,None].astype('f4'),m)[...,0] if False else g
a=rd('dorse_a.png'); N=a.shape[0]; ao=cv2.resize(g.astype('f4'),(N,N),interpolation=cv2.INTER_CUBIC); ao=np.clip(ao,0,1)**.55*.82+.18; mb=(a.max(-1)>0); r=rd('dorse_r.png'); LU=np.array([.2126,.7152,.0722]); c=(a/255)**2.2
# boya: renk oyunda verilir; boyalı yerde yalnız hafif ton oynaması kalsın, pas ve kir keskin ayrılsın
bm=np.clip((r[...,2]/255-.45)/.3,0,1); bm=bm*bm*(3-2*bm); by=(bm>.95)&mb; pc=np.median(c[by],0); ref=float(pc@LU); to=np.clip((c@LU)/ref,.7,1.3)[...,None]; c=c*(1-bm[...,None])+pc*to*bm[...,None]; r[...,2]=bm*255; c=c*np.where(mb,ao,1)[...,None]; print('boya parlaklığı',ref,'ao',np.percentile(ao[mb],[5,50,95]))
r2=cv2.resize(r,(N//2,N//2),interpolation=cv2.INTER_AREA)
def jpg(x,q):
    b=io.BytesIO(); Image.fromarray(np.clip(x,0,255).astype('u1')).save(b,'WEBP',quality=q,method=6); print(len(b.getvalue())//1024,'KB'); return 'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
gl=base64.b64encode(open(O+'/dorse.q.glb','rb').read()).decode(); open(out,'w').write('window.DORSE={ref:%.4f,g:"%s",\nc:"%s",\no:"%s",\nn:"%s"};\n'%(ref,gl,jpg(c**(1/2.2)*255,84),jpg(r2,86),jpg(rd('dorse_n.png'),80))); print(os.path.getsize(out)//1024,'KB toplam')
