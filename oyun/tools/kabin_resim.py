# Galerideki kabin resimleri: python kabin_resim.py <ad>=<ekran görüntüsü.png> ... -> assets/tir/ic.js (window.TIRI)
import sys,io,os,base64
from PIL import Image
L=[]
for a in sys.argv[1:]:
    k,p=a.split('=',1); im=Image.open(p).convert('RGB').resize((480,316),Image.LANCZOS); b=io.BytesIO(); im.save(b,'WEBP',quality=80); L.append(f'{k}:"data:image/webp;base64,{base64.b64encode(b.getvalue()).decode()}"')
o=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../assets/tir/ic.js'); open(o,'w').write('window.TIRI={'+',\n'.join(L)+'};\n'); print(os.path.getsize(o)//1024,'KB')
