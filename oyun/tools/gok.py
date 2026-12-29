# Gökyüzü panoramaları -> assets/gok.js   kullanım: python gok.py <Poly Haven .hdr klasörü> <çıktı.js>
import sys,json,base64,io,numpy as np
from hdr import hdr
from PIL import Image
from scipy.ndimage import gaussian_filter
HD,OUT=sys.argv[1:3];G={}
def enc(im,q,**k):b=io.BytesIO();im.save(b,'WEBP',quality=q,method=6,**k);return 'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
LU=np.array([.2126,.7152,.0722])
for k,f,sz,q in (('gun','kloofendal_48d_partly_cloudy_puresky',(2048,512),98),('aksam','kloppenheim_06_puresky',(2048,512),98),('kapali','kloofendal_overcast_puresky',(2048,512),100)):
    x=hdr(f'{HD}/{f}.hdr');l=gaussian_filter(np.minimum(x@LU,60),3);y0,x0=np.unravel_index(l.argmax(),l.shape);H,W=l.shape;x=np.roll(x,W//2-x0,1)[:H//2+8];el=90-y0/H*180
    e=np.clip(np.minimum(x,16)/16,0,1)**(1/3);im=Image.fromarray((e*255+np.random.default_rng(1).uniform(0,.99,e.shape)).clip(0,255).astype('u1')).resize(sz,3)
    G[k]={'i':enc(im,q),'el':round(float(np.radians(el)),4),'v':(H//2+8)/(H//2)};d=np.asarray(Image.open(io.BytesIO(base64.b64decode(G[k]['i'].split(',')[1]))).convert('RGB')).astype(float)-np.asarray(im);print(k,len(G[k]['i'])//1024,np.abs(d).mean((0,1)).round(2),np.abs(d).max())
open(OUT,'w').write('window.GOK='+json.dumps(G)+';\n')
