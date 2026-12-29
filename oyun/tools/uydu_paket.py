# uydu.js'in karolarını tek resme dizer -> assets/uydu.js   kullanım: python uydu_paket.py <karo klasörü> <çıktı.js> [önizleme.png]
import sys,io,base64,numpy as np
from PIL import Image
K,O=sys.argv[1:3];T=256;im=Image.new('RGB',(16*T,16*T))
for j in range(16):
    for i in range(16): im.paste(Image.open(f'{K}/k_{j}_{i}.png').convert('RGB'),(i*T,j*T))
b=io.BytesIO();im.save(b,'WEBP',quality=80,method=6)
open(O,'w').write('window.UYDU="data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()+'";\n');print(len(b.getvalue())//1024,'KB')
if len(sys.argv)>3: im.resize((1400,1400),Image.LANCZOS).save(sys.argv[3])
