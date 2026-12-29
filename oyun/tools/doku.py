# Poly Haven fotoğraf dokuları, HDRI gökyüzleri ve pişmiş ağaç kartları -> assets/*.js (base64 WebP)
# kullanım: python doku.py <asset kökü> <hdr klasörü> <pişmiş klasörü> <assets çıktı klasörü>
import sys,os,io,json,base64,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
from scipy.ndimage import distance_transform_edt,gaussian_filter
from hdr import hdr
A,HD,BK,O=sys.argv[-4:]; LU=np.array([.2126,.7152,.0722])
def enc(a,q,mode=None,**k):
    b=io.BytesIO(); im=a if isinstance(a,Image.Image) else Image.fromarray(a,mode) if mode else Image.fromarray(a); im.save(b,'WEBP',quality=q,method=5,**k); return 'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
def rd(n,t,sz,m='RGB'): return np.asarray(Image.open(f'{A}/{n}/1k/{n}_{t}_1k.jpg').convert(m).resize((sz,sz),3))/255.
# ad, boyut, hedef ortalama (doğrusal), renk miktarı, zıtlık
L=[('brown_mud_03',1024,(.088,.058,.034),.9,1),('forrest_ground_01',1024,(.105,.103,.044),1,1),('rock_face_03',1024,(.2,.17,.135),.65,1.05),('rocky_trail',1024,(.2,.162,.12),.9,1),('sparse_grass',1024,(.05,.034,.013),.8,1),('brown_mud_dry',1024,(.2,.135,.074),.9,1),
 ('corrugated_iron',512,.62,.4,1.2),('weathered_planks',1024,.6,.5,1),('white_plaster_02',512,.8,.6,1.3),('clay_roof_tiles_02',1024,.5,.35,.8),('concrete_wall_006',512,.72,.5,1),('pine_bark',512,.42,.5,1),('rusty_metal_02',512,(.42,.3,.14),1,1)]
a_,n_,r_=[],[],[]
for n,sz,tg,ch,ct in L:
    c=rd(n,'diff',sz)**2.2; l=(c@LU)[...,None]; c=l+(c-l)*ch; m=c.mean((0,1)); t=np.array(tg if isinstance(tg,tuple) else (tg,)*3); c=c/m*t; mm=t; c=np.clip(mm*np.power(np.maximum(c,1e-5)/mm,ct),0,1)
    a_.append(enc((c**(1/2.2)*255).astype('u1'),80))
    g=rd(n,'nor_gl',sz); h=rd(n,'disp',sz,'L') if os.path.exists(f'{A}/{n}/1k/{n}_disp_1k.jpg') else c@LU; lo,hi=np.percentile(h,(1,99)); h=np.clip((h-lo)/(hi-lo+1e-6),0,1)
    n_.append(enc((np.stack([g[...,0],1-g[...,1],h],-1)*255).astype('u1'),84))
    ro=rd(n,'rough',512,'L') if os.path.exists(f'{A}/{n}/1k/{n}_rough_1k.jpg') else rd(n,'arm',512)[...,1]; r_.append(enc((ro*255).astype('u1'),74)); print(n,len(a_[-1])//1024,len(n_[-1])//1024,len(r_[-1])//1024,'ort',c.mean((0,1)).round(3),'pürüz',ro.mean().round(2))
open(O+'/doku.js','w').write('window.TEX='+json.dumps({'a':a_,'n':n_,'r':r_})+';\n')
# gökyüzü: güneş ortada, üst yarım küre, küp kök kodlama (0..16)
G={}
for k,(f,s) in {'gun':('kloofendal_48d_partly_cloudy_puresky',1),'aksam':('kloppenheim_06_puresky',1),'kapali':('kloofendal_overcast_puresky',1)}.items():
    x=hdr(f'{HD}/{f}.hdr'); l=gaussian_filter(np.minimum(x@LU,60),3); y0,x0=np.unravel_index(l.argmax(),l.shape); H,W=l.shape; x=np.roll(x,W//2-x0,1)[:H//2+8]; el=90-y0/H*180
    e=np.clip(np.minimum(x,16)/16,0,1)**(1/3); im=Image.fromarray((e*255+np.random.default_rng(1).uniform(0,.99,e.shape)).clip(0,255).astype('u1')).resize((2048,512),3); G[k]={'i':enc(im,95),'el':round(float(np.radians(el)),4),'v':(H//2+8)/(H//2)}; print(k,'güneş yük',round(el,1),len(G[k]['i'])//1024)
open(O+'/gok.js','w').write('window.GOK='+json.dumps(G)+';\n')
# ağaç atlasları
def fill(im,grow=1.):
    a=np.asarray(im.convert('RGBA')).copy(); al=a[...,3]/255.; m=al<.3; i=distance_transform_edt(m,return_distances=False,return_indices=True); a[...,:3]=a[...,:3][i[0],i[1]]; a[...,3]=(np.clip(al*grow,0,1)*255).astype('u1'); return Image.fromarray(a,'RGBA')
T={'k':{}}; far=Image.new('RGBA',(1280,512))
for j,n in enumerate(('cam0','cam1','cam2','mese','cali')):
    at=Image.new('RGBA',(1024,1024))
    for i in range(4): at.paste(Image.open(f'{BK}/{n}_v{i}.png').resize((256,768),1),(i*256,0))
    for i,p in enumerate(((0,1),(2,3),(4,5),(6,))):
        s=Image.new('RGBA',(256,256))
        for q in p: s=Image.alpha_composite(s,Image.open(f'{BK}/{n}_h{q}.png').convert('RGBA'))
        at.paste(s,(i*256,768))
    J=json.load(open(f'{BK}/{n}.json')); z=J['z']; T['k'][n]={'h':round(J['h'],3),'R':round(J['R'],3),'z':[round((z[0]+z[2])/2,3),round((z[2]+z[4])/2,3),round((z[4]+z[6])/2,3),round((z[6]+z[7])/2,3)],'a':enc(fill(at,1.15),80,exact=True,alpha_quality=80)}
    u=Image.open(f'{BK}/{n}_uzak.png').convert('RGBA'); w,h=u.size; T['k'][n]['uw']=round(J['h']*w/h if w/h<1 else 2*J['R'],3); far.paste(u.resize((256,512),1),(j*256,0)); print(n,len(T['k'][n]['a'])//1024)
T['uzak']=enc(fill(far,1.25),84,exact=True,alpha_quality=80)
g=Image.new('RGBA',(1024,640))
for i in range(4): g.paste(Image.open(f'{BK}/ot{i}.png').convert('RGBA'),(i%2*512,i//2*320))
T['ot']=enc(fill(g,1.3),82,exact=True,alpha_quality=80); g.save(BK+'/_ot.png'); far.save(BK+'/_uzak.png')
open(O+'/agac.js','w').write('window.AGAC='+json.dumps(T)+';\n')
for f in('doku','gok','agac'): print(f,os.path.getsize(f'{O}/{f}.js')//1024,'KB')
