# parca.pisir_hepsi çıktısını oyuna gömer: python paket.py <klasör> <ad> <GLOBAL ifadesi> <assets/x.js>   (<ad>.q.glb: gltf-transform quantize)
# boyalı yerde renk oyunda verilir: yalnız hafif ton kalır, pas ve kir ayrılır (ref: boyanın parlaklığı)
import os,sys,base64,io
os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
import bpy,cv2,numpy as np
from PIL import Image
O,ad,GL,out=sys.argv[1:5]; q1,q2,q3=(int(x) for x in(sys.argv[5] if len(sys.argv)>5 else '86,84,78').split(',')); rd=lambda n:cv2.imread(f'{O}/{ad}_{n}.png',cv2.IMREAD_UNCHANGED)[...,:3][...,::-1].astype('f4')
I=bpy.data.images.load(f'{O}/{ad}_l.exr'); l=np.empty(len(I.pixels),'f4'); I.pixels.foreach_get(l); l=l.reshape(I.size[1],I.size[0],-1)[::-1]; m=(l[...,:3].max(-1)>0).astype('f4'); v=np.log(np.maximum(l[...,:3].mean(-1),1e-3)); md=cv2.medianBlur(v.astype('f4'),3); num=np.zeros_like(v); den=np.zeros_like(v)
for y in range(-3,4):
    for x in range(-3,4): q=lambda a:np.roll(a,(y,x),(0,1)); w=q(m)*np.exp(-(x*x+y*y)/8-((q(md)-md)/.8)**2); num+=w*q(v); den+=w
g=np.where(den>1e-6,np.exp(num/np.maximum(den,1e-6)),0)
a=rd('a'); N=a.shape[0]; ao=cv2.resize(g.astype('f4'),(N,N),interpolation=cv2.INTER_CUBIC); ao=np.clip(ao,0,1)**.5*.72+.30; mb=a.max(-1)>0; r=rd('r'); r=r if r.shape[0]==N else cv2.resize(r,(N,N),interpolation=cv2.INTER_LINEAR); LU=np.array([.2126,.7152,.0722]); c=(a/255)**2.2
bm=np.clip((r[...,2]/255-.45)/.3,0,1); bm=bm*bm*(3-2*bm); by=(bm>.95)&mb; pc=np.median(c[by],0) if by.any() else np.full(3,.2); ref=float(pc@LU); to=np.clip((c@LU)/ref,.75,1.25)[...,None]; c=c*(1-bm[...,None])+pc*to*bm[...,None]; r[...,2]=bm*255; c=c*np.where(mb,ao,1)[...,None]; print('boya parlaklığı',ref,pc,'ao',np.percentile(ao[mb],[5,50,95]),'dolu',mb.mean())
def webp(x,q):
    b=io.BytesIO(); Image.fromarray(np.clip(x,0,255).astype('u1')).save(b,'WEBP',quality=q,method=6); print(len(b.getvalue())//1024,'KB'); return 'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
gl=base64.b64encode(open(f'{O}/{ad}.q.glb','rb').read()).decode(); open(out,'w').write(GL+'={ref:%.4f,g:"%s",\nc:"%s",\no:"%s",\nn:"%s"};\n'%(ref,gl,webp(c**(1/2.2)*255,q1),webp(cv2.resize(r,(N//2,N//2),interpolation=cv2.INTER_AREA),q2),webp(cv2.resize(rd('n'),(min(N,2048),)*2,interpolation=cv2.INTER_AREA),q3))); print(os.path.getsize(out)//1024,'KB toplam')
