# istasyon.py çıktısını oyuna gömülü dosyaya çevirir: python istasyon_paket.py <klasör> <assets/istasyon.js>   (istasyon.q.glb: gltf-transform quantize)
import os,sys,base64,io,bpy,cv2,numpy as np
from PIL import Image
O,out=sys.argv[1:3]; rd=lambda n:cv2.imread(O+'/'+n,cv2.IMREAD_UNCHANGED)[...,:3][...,::-1].astype('f4')
I=bpy.data.images.load(O+'/istasyon_l.exr'); l=np.empty(len(I.pixels),'f4'); I.pixels.foreach_get(l); l=l.reshape(I.size[1],I.size[0],-1)[::-1]; m=(l[...,:3].max(-1)>0).astype('f4'); v=np.log(np.maximum(l[...,:3].mean(-1),1e-3)); md=cv2.medianBlur(v.astype('f4'),3); num=np.zeros_like(v); den=np.zeros_like(v)
for y in range(-3,4):
    for x in range(-3,4): q=lambda a:np.roll(a,(y,x),(0,1)); w=q(m)*np.exp(-(x*x+y*y)/8-((q(md)-md)/.8)**2); num+=w*q(v); den+=w
g=np.where(den>1e-6,np.exp(num/np.maximum(den,1e-6)),0)
a=rd('istasyon_a.png'); N=a.shape[0]; ao=cv2.resize(g.astype('f4'),(N,N),interpolation=cv2.INTER_CUBIC); ao=np.clip(ao,0,1)**.5*.58+.46; mb=a.max(-1)>0; r=rd('istasyon_r.png'); r[...,2]=0
c=(a/255)**2.2*np.where(mb,ao,1)[...,None]; print('ao',np.percentile(ao[mb],[5,50,95]))
def webp(x,q):
    b=io.BytesIO(); Image.fromarray(np.clip(x,0,255).astype('u1')).save(b,'WEBP',quality=q,method=6); print(len(b.getvalue())//1024,'KB'); return 'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
gl=base64.b64encode(open(O+'/istasyon.q.glb','rb').read()).decode(); open(out,'w').write('window.ISTASYON={g:"%s",\nc:"%s",\no:"%s",\nn:"%s"};\n'%(gl,webp(c**(1/2.2)*255,86),webp(cv2.resize(r,(N//2,N//2),interpolation=cv2.INTER_AREA),82),webp(rd('istasyon_n.png'),80))); print(os.path.getsize(out)//1024,'KB toplam')
