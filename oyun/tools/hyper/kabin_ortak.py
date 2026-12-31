# ortak küçük parçalar -> assets/kabin/parca.js: python kabin_ortak.py <kabin_parca klasörü> <sıkıştırılmış glb> <çıktı.js>
import sys,base64,io,cv2,numpy as np
from PIL import Image
K,g,o=sys.argv[1:4];im=lambda n:np.array(Image.open(f'{K}/p_{n}.png').convert('RGB')).astype('f4')
def w(x,q):
    b=io.BytesIO();Image.fromarray(np.clip(x,0,255).astype('u1')).save(b,'WEBP',quality=q,method=6);print(len(b.getvalue())//1024,'KB');return 'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
c,r=im('c'),im('o');r=np.dstack([np.full(r.shape[:2],205.),np.clip(r[...,1]*.85+38,90,255),r[...,2]*.7])
open(o,'w').write('window.KPARCA={g:"%s",\nc:"%s",\nn:"%s",\no:"%s"};\n'%(base64.b64encode(open(g,'rb').read()).decode(),w(c,90),w(im('n'),86),w(cv2.resize(r,(512,512),interpolation=cv2.INTER_AREA),88)))
