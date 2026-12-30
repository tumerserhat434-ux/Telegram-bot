# Menü sahneleri: üretilen fotoğraf plakalarını küçültür, su birikintisi maskesini çıkarır, tek JS dosyasına koyar.
# Menü kartlarının resimleri oyunun içinden çekilmiş karelerdir (kart klasörü: is, uzun, haber ve tır adları).
# python tools/sahne_paket.py <saha.png> <garaj.png> <kart klasörü> <çıktı: assets/sahne.js>
import sys,io,os,base64,numpy as np
from scipy.ndimage import gaussian_filter as gf
from PIL import Image
def b(im,q,**k): f=io.BytesIO(); im.save(f,'webp',quality=q,method=6,**k); return 'data:image/webp;base64,'+base64.b64encode(f.getvalue()).decode()
def boy(p,w=2880): return Image.open(p).convert('RGB').resize((w,w*9//16),Image.LANCZOS)
s,g=boy(sys.argv[1]),boy(sys.argv[2])
# ıslaklık: çamurda pürüzsüz ve gökyüzünü yansıtan yerler; garajda bütün cilalı beton, parlak lekelerde daha çok
def pur(im,yuz):
    a=np.asarray(im.resize((960,540),Image.LANCZOS),float)/255; l=a@[.3,.59,.11]; v=np.sqrt(np.maximum(gf(l*l,3)-gf(l,3)**2,0))/(gf(l,3)+.04)
    return a,l,v
a,l,v=pur(s,0); y=np.linspace(0,1,540)[:,None]; su=np.clip((.17-v)/.10,0,1)*np.clip((gf(l,2)-.16)/.10,0,1); su=gf(su,1.6)*np.clip((y-.60)/.04,0,1); m1=np.clip(su*1.25,0,1)
a,l,v=pur(g,1); m2=np.clip(.45+1.3*(gf(l,3)-.12),.62,1)*np.clip((y-.585)/.03,0,1)
M=lambda m: b(Image.fromarray((m*255).astype(np.uint8)).resize((480,270),Image.LANCZOS),70)
o=f"window.SAHNE={{saha:'{b(s,80)}',garaj:'{b(g,80)}',sahaM:'{M(m1)}',garajM:'{M(m2)}',k:{{"+','.join(f"{f[:-4]}:'{b(Image.open(os.path.join(sys.argv[3],f)).convert('RGB'),78)}'" for f in sorted(os.listdir(sys.argv[3])))+'}};'
open(sys.argv[4],'w').write(o); print(len(o)//1024,'KB')
