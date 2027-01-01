# torpidodaki yerler: python kabin_yer.py <kabin_parca klasörü> izgara <png> [x0 x1 y0 y1]   ızgaralı düz bakış (sürücü gözünden, x sağa azalır)
#                     python kabin_yer.py <kabin_parca klasörü> kay <m>   torpidoyu yukarı al
#                     python kabin_yer.py <kabin_parca klasörü> koy <yer/<tır>.json>   her öğe {x,y,...} yüzeye ışınla oturtulur -> yer.json (p,n)
import sys,os,json;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from ortak import *
from mathutils.bvhtree import BVHTree
from PIL import Image,ImageDraw
K,ne,dst=sys.argv[1:4];D=np.load(K+'/p.npz');X=D['X_torpido'][D['VM_torpido']];F=D['FF_torpido']
if ne=='kay':      # torpidoyu <dst> m yukarı al
    Z=dict(D);Z['X_torpido']=Z['X_torpido']+[0,float(dst),0];np.savez(K+'/p.npz',**Z);print('kaydı',dst)
elif ne=='izgara':
    x0,x1,y0,y1=[float(q) for q in sys.argv[4:8]] if len(sys.argv)>7 else (X[:,0].min(),X[:,0].max(),X[:,1].min(),X[:,1].max());bos();w=1800;h=int(w*(y1-y0)/(x1-x0));s,cam=sahne(w,h,16);im=lambda n:np.array(Image.open(f'{K}/p_{n}.png').convert('RGB'));m=malz('m',resim('c',im('c')),resim('o',im('o'),0),resim('n',im('n'),0));ag('t',X,F,D['UU_torpido'][F]).data.materials.append(m)
    c=np.array([(x0+x1)/2,(y0+y1)/2,X[:,2].min()-2]);cam.data.type='ORTHO';cam.data.ortho_scale=x1-x0;cam.location=Vector(B(c[None])[0]);d=Vector(B(np.array([[0,0,1.]]))[0]);cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler();s.render.filepath=dst;bpy.ops.render.render(write_still=True)
    I=Image.open(dst).convert('RGB');g=ImageDraw.Draw(I);px=lambda x:(x1-x)/(x1-x0)*w;py=lambda y:(y1-y)/(y1-y0)*h;ad=.05
    for i in range(int(np.ceil(x0/ad)),int(x1/ad)+1):g.line([px(i*ad),0,px(i*ad),h],fill=(255,60,60) if i%2==0 else (120,60,60));i%2==0 and g.text((px(i*ad)+2,2),f'{i*ad:.1f}',fill=(255,255,0))
    for i in range(int(np.ceil(y0/ad)),int(y1/ad)+1):g.line([0,py(i*ad),w,py(i*ad)],fill=(60,200,60) if i%2==0 else (50,110,50));g.text((2,py(i*ad)+1),f'{i*ad:.2f}',fill=(255,255,0))
    I.save(dst);print('kutu',X.min(0).round(3),X.max(0).round(3))
else:
    Y=json.load(open(dst));T=BVHTree.FromPolygons([tuple(v) for v in X],F.tolist())
    def koy(q):
        if 'p' in q:return q
        # yüzey yönü: öğenin kapladığı alandan düzlem (oyuk ve pürüz yönü bozmasın)
        r=q.pop('ort',q['r']*1.22 if 'r' in q else q.get('w',.03)*.4);x,y=q.pop('x'),q.pop('y');P=[]
        for i in range(24):
            a=i*np.pi/12;h=T.ray_cast(Vector((x+np.cos(a)*r,y+np.sin(a)*r,0)),Vector((0,0,1)))
            if h[0] is not None:P.append(h[0])
        P=np.array(P);z=np.median(P[:,2]);P=P[abs(P[:,2]-z)<.06];c=P.mean(0);_,_,v=np.linalg.svd(P-c);n=v[2]*-np.sign(v[2][2]);e=q.pop('egim',None)
        if e is not None:n=np.array([n[0]*(1 if not q.pop('duz',0) else 0),np.sin(np.radians(e)),-np.cos(np.radians(e))]);n/=np.linalg.norm(n)
        zz=c[2]-(n[0]*(x-c[0])+n[1]*(y-c[1]))/n[2];p=np.array([x,y,zz])
        kb=q.pop('kabar',0)      # ekranlar: yüzey ortada kabarıksa camı o kadar öne al (kabar = boy/en)
        if kb:
            D=[T.ray_cast(Vector((x+i*q['w']*.05,y+j*q['w']*kb*.1,0)),Vector((0,0,1)))[0] for i in range(-9,10) for j in range(-4,5)];D=[float(np.dot(np.array(h)-p,n)) for h in D if h is not None];D=[d for d in D if d<.05];print('kabarık',round(max(D),4));p=p+n*max(0,max(D))
        p=p+n*q.pop('one',0);q['p']=p.round(4).tolist();q['n']=[round(float(i),4) for i in n];return q
    for k,v in Y.items():
        if isinstance(v,list) and v and isinstance(v[0],dict):Y[k]=[koy(q) for q in v]
        elif isinstance(v,dict):Y[k]=koy(v)
    json.dump(Y,open(K+'/yer.json','w'),ensure_ascii=False,separators=(',',':'));print(json.dumps(Y)[:700])
