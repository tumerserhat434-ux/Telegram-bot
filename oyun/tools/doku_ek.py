# Bölge yollarının zemin dokuları (Poly Haven, CC0): kırık asfalt ve kum, var olan doku.js dizisinin sonuna eklenir
# kullanım: python doku_ek.py <asset kökü> <doku.js>
import sys,io,json,base64,numpy as np
from PIL import Image
A,O=sys.argv[1:3];LU=np.array([.2126,.7152,.0722]);T=json.loads(open(O).read()[len('window.TEX='):].rstrip().rstrip(';'))
def enc(a,q): b=io.BytesIO();Image.fromarray(a).save(b,'WEBP',quality=q,method=5);return 'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
def rd(n,t,s,m='RGB'): return np.asarray(Image.open(f'{A}/{n}/1k/{n}_{t}_1k.jpg').convert(m).resize((s,s),3))/255.
for k in 'anr': T[k]=T[k][:13]
for n,tg,ch,ct in (('road_damaged',(.165,.158,.150),.40,1.75),('coast_sand_01',(.30,.225,.135),.9,1)):
    c=rd(n,'diff',1024)**2.2;l=(c@LU)[...,None];c=l+(c-l)*ch;m=c.mean((0,1));t=np.array(tg);c=np.clip(t*np.power(np.maximum(c/m*t,1e-5)/t,ct),0,1)
    T['a'].append(enc((c**(1/2.2)*255).astype('u1'),80));g=rd(n,'nor_gl',1024);h=rd(n,'disp',1024,'L');lo,hi=np.percentile(h,(1,99));h=np.clip((h-lo)/(hi-lo+1e-6),0,1)
    T['n'].append(enc((np.stack([g[...,0],1-g[...,1],h],-1)*255).astype('u1'),84));T['r'].append(enc((rd(n,'rough',512,'L')*255).astype('u1'),74));print(n,[len(T[k][-1])//1024 for k in 'anr'])
open(O,'w').write('window.TEX='+json.dumps(T)+';\n')
