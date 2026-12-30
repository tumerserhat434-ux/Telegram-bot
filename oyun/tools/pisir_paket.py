# pisir_son.py çıktısını oyuna gömer: python pisir_paket.py <klasör> <ad> <GLOBAL> <assets/x.js> [doku boyu]   (ad.q.glb: gltf-transform quantize)
import sys,base64,io,os
os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
import bpy,cv2,numpy as np
from PIL import Image
O,ad,G,out=sys.argv[1:5]; rd=lambda n:cv2.imread(f'{O}/{ad}_{n}.png',cv2.IMREAD_UNCHANGED)[...,:3][...,::-1].astype('f4')
I=bpy.data.images.load(f'{O}/{ad}_l.exr'); l=np.empty(len(I.pixels),'f4'); I.pixels.foreach_get(l); l=l.reshape(I.size[1],I.size[0],-1)[::-1][...,:3].mean(-1); l=cv2.GaussianBlur(cv2.medianBlur(l.astype('f4'),3),(0,0),1.1)
a=rd('a'); mb=a.max(-1)>0; ao=np.clip(l,0,1)**.5*.72+.30; c=(a/255)**2.2*np.where(mb,ao,1)[...,None]; r=rd('r')
o=np.stack([np.clip(ao,0,1)*255,r[...,0],r[...,1]],-1); print('ao',np.percentile(ao[mb],[5,50,95]),'pürüz',np.median(r[...,0][mb]),'metal',(r[...,1][mb]>128).mean(),'dolu',mb.mean())   # three: yeşil pürüz, mavi metal
def webp(x,q):
    b=io.BytesIO(); Image.fromarray(np.clip(x,0,255).astype('u1')).save(b,'WEBP',quality=q,method=6); print(len(b.getvalue())//1024,'KB'); return 'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
N=a.shape[0]; D=dict(g=base64.b64encode(open(f'{O}/{ad}.q.glb','rb').read()).decode(),c=webp(c**(1/2.2)*255,86),n=webp(rd('n'),78),o=webp(cv2.resize(o,(N//2,N//2),interpolation=cv2.INTER_AREA),82))
open(out,'w').write(f'window.{G}={{'+',\n'.join(f'{k}:"{v}"' for k,v in D.items())+'};\n'); print(os.path.getsize(out)//1024,'KB toplam')
