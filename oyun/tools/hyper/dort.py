# 4. adım: kaplamayı oyuna göre hazırla (boya maskesi, gölge, metal, yazılar), lambaları koy, paketle
# python dort.py <ayar.json> <ad> <çıktı klasörü> <assets/tir>
import sys,os,json,base64,io,struct;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,cv2
from PIL import Image
from ortak import *
ad,O,AS=sys.argv[2:5];A=json.load(open(sys.argv[1]))[ad];rd=lambda t:np.load(f'{O}/p_{t}.npy');c=rd('renk')[...,:3];mr=rd('mr');no=rd('yon')[...,:3];ao=rd('golge')[...,0];ye=rd('yer');X=np.stack([ye[...,0],ye[...,2],-ye[...,1]],-1);dl=ye[...,3]>.5;ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
# konumu kenar payına da yay
im=cv2.distanceTransformWithLabels((~dl).astype('u1'),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);lab=im[1];yy,xx=np.where(dl);X=X[yy,xx][lab-1]
kutu=lambda b:np.all([(X[...,i]>=b[2*i])&(X[...,i]<=b[2*i+1]) for i in range(3)],0)
lin=lambda q:np.where(q<=.04045,q/12.92,((q+.055)/1.055)**2.4);srg=lambda q:np.where(q<=.0031308,q*12.92,1.055*np.maximum(q,0)**(1/2.4)-.055)
hsv=cv2.cvtColor(c.astype('f4'),cv2.COLOR_RGB2HSV);h,s,v=hsv[...,0],hsv[...,1],hsv[...,2];r=A['boya'];dh=np.abs((h-r.get('ton',0)+180)%360-180);bm=(1-ss(r.get('tol',9)*.6,r.get('tol',9),dh))*ss(r['doy'],r['doy']+.14,s)*ss(.10,.2,v) if 'ton' in r else (1-ss(r['doy'],r['doy']+.1,s))*ss(*r['acik'],v)     # acik: gri/bej boya, parlaklıktan
kb=np.zeros(bm.shape,bool)
for b in r['kutu']:kb|=kutu(b)
bm*=kb;c=lin(c.astype(float));rg=mr[...,1].copy();me=mr[...,2].copy()
LU=np.array([.2126,.7152,.0722]);by=(bm>.95)&dl;pc=np.median(c[by],0);ref=float(pc@LU)
# yazı/amblem temizliği: kutudaki açık renk boyaya, ızgaradaki koyuya döner
for b in A.get('sil_boya',[]):
    k=kutu(b);bm=np.where(k,1,bm);c[k]=pc;rg[k]=.7;me[k]=0;no[k]=[.5,.5,1]
for b in A.get('sil_koyu',[]):
    k=kutu(b)&(c@LU>.035);c[k]=[.012,.012,.013]
bm=cv2.GaussianBlur(bm.astype('f4'),(3,3),0);to=np.clip((c@LU)/ref,.45,1.35)[...,None];b1=bm[...,None];c=c*(1-b1)+pc*to*b1;rg=rg*(1-bm)+(np.clip(rg*.62,.30,.62))*bm;me=me*(1-bm)
for b,m,q,*lm in A.get('metal',[]):     # krom/çelik parçalar
    k=kutu(b)&(bm<.3);sv=(c.max(-1)-c.min(-1));k&=(sv<.10)&(c@LU>(lm[0] if lm else .03));me[k]=m;rg[k]=np.clip(rg[k]*q,.16,.8);c[k]=np.minimum(c[k]*1.25,.85)
gv=np.clip(ao,0,1)**.55;gv=np.where(bm>.5,gv*.74+.26,gv*.62+.42);c=c*gv[...,None]+(1-bm[...,None])*np.array([.0065,.0055,.0046])*np.clip(ao,0,1)[...,None];print('boya ref %.4f'%ref,srg(pc).round(3),'boyalı %.2f'%by.mean(),'metal %.3f'%(me>.4).mean())
# yazı renkleri: ayrılmış üst şerit
YR=dict(krem=((.72,.66,.54),.6,0),krom=((.62,.63,.65),.28,.9),siyah=((.015,.015,.016),.6,0),beyaz=((.8,.8,.78),.5,0));UVY={};c[:70]=0
for i,(k,(q,ru,m)) in enumerate(YR.items()):
    c[:70,i*128:i*128+128]=q;rg[:70,i*128:i*128+128]=ru;me[:70,i*128:i*128+128]=m;bm[:70,i*128:i*128+128]=0;no[:70,i*128:i*128+128]=[.5,.5,1];UVY[k]=((i*128+64)/2048,1-32/2048)
def webp(x,q):
    b=io.BytesIO();Image.fromarray(np.clip(x*255+.5,0,255).astype('u1')).save(b,'WEBP',quality=q,method=6);print(len(b.getvalue())//1024,'KB');return 'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
Z=np.load(O+'/iki.npz');T=np.load(O+'/yuksek.npz')['T'].astype(float)
def der(ek,s,b):         # kutunun önündeki yüzey: eksen, yön, [a0,a1,b0,b1]
    ax={0:(2,1),2:(0,1)}[ek];t=T[...,:3].mean(1);m=(t[:,ax[0]]>b[0])&(t[:,ax[0]]<b[1])&(t[:,ax[1]]>b[2])&(t[:,ax[1]]<b[3])&(T[...,3+ek].mean(1)*s>.4);return np.percentile(t[m][:,ek]*s,b[4] if len(b)>4 else 90)*s
GV=Z['govde'].astype(float);tk=GV[...,0].min(1)<-1e-4;PK={'yari':GV[~tk]}
if tk.any():PK['tek']=GV[tk]

for k in('cam_on','fit_on','cam_kapi','fit_kapi'):PK[k]=Z[k].astype(float)
# yazının oturacağı düzlem: kutudaki yüzeye uydurulur (eğik kaput, kapı)
def duz(ek,b):
    ax={0:(2,1),2:(0,1)}[ek];t=T[...,:3].mean(1);m=(t[:,ax[0]]>b[0])&(t[:,ax[0]]<b[1])&(t[:,ax[1]]>b[2])&(t[:,ax[1]]<b[3])&(T[...,3+ek].mean(1)>.4)&(t[:,0]>0);w=np.linalg.norm(np.cross(T[m][:,1,:3]-T[m][:,0,:3],T[m][:,2,:3]-T[m][:,0,:3]),axis=1);t=t[m];w=np.sqrt(w/w.max());or_=ek==2 and b[0]<0;M=np.stack([np.ones(len(t)),t[:,ax[0]]*(0 if or_ else 1),t[:,ax[1]]],1);d=t[:,ek];ok=np.ones(len(t),bool)
    for _ in range(6):
        k=np.linalg.lstsq(M[ok]*w[ok,None],d[ok]*w[ok],rcond=None)[0];e=d-M@k;ok=e>np.percentile(e,25)
    k[0]+=np.percentile(d-M@k,b[4] if len(b)>4 else 90);return k
# yazılar: kalın harfler, ince kabartma
bos();Y=[]
DAG=[[(-1,0),(-.62,.62),(-.42,.42),(-.12,.86),(.04,1),(.5,.42),(.62,.5),(1,0),(.74,0),(.56,.24),(.42,.16),(.08,.66),(-.02,.5),(-.16,.66),(-.5,0)]];YIL=[[(np.sin(i*np.pi/5)*(1 if i%2==0 else .40)*.6,.5+.6*np.cos(i*np.pi/5)*(1 if i%2==0 else .40)) for i in range(10)]]
def yazi(m,fnt,boy,en,rk,eks,mer,kal=.004,duz=None):
    cu=bpy.data.curves.new('y','FONT');cu.body=m;cu.font=bpy.data.fonts.load(fnt);cu.size=1;cu.extrude=kal/boy;cu.resolution_u=3;cu.align_x='CENTER';cu.align_y='CENTER';o=bpy.data.objects.new('y',cu);bpy.context.scene.collection.objects.link(o);g=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(g).to_mesh();e.calc_loop_triangles();V=np.array([v.co for v in e.vertices]);f=np.array([t.vertices for t in e.loop_triangles])
    if m in('dag','yildiz'):
        from shapely.geometry import Polygon;from shapely.ops import triangulate as tr
        V=[];f=[];h=kal/boy
        for P in(DAG if m=='dag' else YIL):
            p=Polygon(P)
            for q in __import__('shapely').constrained_delaunay_triangles(p).geoms:
                a=np.array(q.exterior.coords)[:3];a=a if np.linalg.det([a[1]-a[0],a[2]-a[0]])>0 else a[::-1];n=len(V);V+=[(x,y,h) for x,y in a];f.append((n,n+1,n+2))
            R=np.array(p.exterior.coords)[:-1];R=R if p.exterior.is_ccw else R[::-1]
            for i in range(len(R)):
                a,b=R[i],R[(i+1)%len(R)];n=len(V);V+=[(*a,-h),(*b,-h),(*b,h),(*a,h)];f+=[(n,n+1,n+2),(n,n+2,n+3)]
        V=np.array(V,float);f=np.array(f)
    hy=V[:,1].max()-V[:,1].min();V[:,1]-=(V[:,1].max()+V[:,1].min())/2;V[:,0]-=(V[:,0].max()+V[:,0].min())/2;V*=[boy/hy,boy/hy,boy];V[:,0]*=en
    d={'x':([0,0,-1.],[0,1,0],[1,0,0]),'-x':([0,0,1.],[0,1,0],[-1,0,0]),'z':([1.,0,0],[0,1,0],[0,0,1])}[eks];W=V@np.array(d,float)+np.array(mer)
    if duz is not None:
        i=0 if eks!='z' else 2;s=-1 if eks=='-x' else 1;W[:,i]+=s*(duz[0]+duz[1]*W[:,2 if i==0 else 0]+duz[2]*W[:,1])
    t=W[f];n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);n/=np.maximum(np.linalg.norm(n,axis=1),1e-12)[:,None];u=np.zeros((len(f),3,2))+UVY[rk];Y.append(np.concatenate([t,np.repeat(n[:,None],3,1),u],2));print(m,len(f),W.min(0).round(2),W.max(0).round(2))
FN='/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
for q in A['yazi']:
    b=q['kutu'];ek={'x':0,'z':2}[q['eks']];p=0;k=duz(ek,b);k[0]+=q.get('one',.002);print(q['m'],'düzlem',k.round(3))
    if ek==0:
        for s in(1,-1):yazi(q['m'],FN,q['boy'],q.get('en',1),q['renk'],'x' if s>0 else '-x',[0,(b[2]+b[3])/2,(b[0]+b[1])/2],duz=k)
    else:yazi(q['m'],FN,q['boy'],q.get('en',1),q['renk'],'z',[(b[0]+b[1])/2,(b[2]+b[3])/2,0],duz=k)
if Y:PK['yazi']=np.concatenate(Y)
# lambalar: ince cam kapaklar (ışık bayrağı oyunda)
def kapak(b,ek,s,z,k=.006):
    a0,a1,b0,b1=b;e=.01;P=[(a0,b0,-k),(a1,b0,-k),(a1,b1,-k),(a0,b1,-k),(a0+e,b0+e,k),(a1-e,b0+e,k),(a1-e,b1-e,k),(a0+e,b1-e,k)];F=[(4,5,6),(4,6,7)]+[t for i in range(4) for t in((i,(i+1)%4,4+(i+1)%4),(i,4+(i+1)%4,4+i))];V=np.array([[x,y,z*s+w] for x,y,w in P]);
    V[:,2]*=s;t=V[np.array(F)]
    if s<0:t=t[:,::-1]
    n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);n/=np.linalg.norm(n,axis=1)[:,None];return np.concatenate([t,np.repeat(n[:,None],3,1),np.zeros((len(t),3,2))],2)
for n,s,b in A['lamba']:
    z=der(2,s,b);t=kapak(b,2,s,z);PK[n+'L']=np.concatenate([PK[n+'L'],t]) if n+'L' in PK else t;a=t.copy();a[...,0]*=-1;a[...,3]*=-1;a=a[:,::-1];PK[n+'R']=np.concatenate([PK[n+'R'],a]) if n+'R' in PK else a;print(n,'z',round(z,3))
for b in A['far']:print('far',[round((b[0]+b[1])/2,3),round((b[2]+b[3])/2,3),round(der(2,1,b),3)])
# glb: konum float, normal bayt, uv ushort
bn=b'';J=dict(asset=dict(version='2.0'),extensionsUsed=['KHR_mesh_quantization'],extensionsRequired=['KHR_mesh_quantization'],scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],accessors=[],bufferViews=[])
def bv(a,ct,ty,norm=0,hd=34962,st=None,**k):
    global bn
    while len(bn)%4:bn+=b'\0'
    d=a.tobytes();v=dict(buffer=0,byteOffset=len(bn),byteLength=len(d),target=hd)
    if st:v['byteStride']=st
    J['bufferViews'].append(v);bn+=d;q=dict(bufferView=len(J['bufferViews'])-1,componentType=ct,count=len(a) ,type=ty,**k)
    if norm:q['normalized']=True
    J['accessors'].append(q);return len(J['accessors'])-1
for n,t in PK.items():
    V=t.reshape(-1,8).copy();V[:,7]=1-V[:,7];p=V[:,:3].astype('<f4');nn=np.zeros((len(V),4),'i1');nn[:,:3]=np.round(np.clip(V[:,3:6],-1,1)*127);uv=np.round(np.clip(V[:,6:],0,1)*65535).astype('<u2');R=np.concatenate([np.round(p/1e-5).astype(np.int64),nn.astype(np.int64),uv.astype(np.int64)],1);_,i,v=np.unique(R,axis=0,return_index=True,return_inverse=True);o=np.argsort(i);ye2=np.empty(len(o),int);ye2[o]=np.arange(len(o));i=i[o];v=ye2[v.ravel()];p,nn,uv=p[i],nn[i],uv[i]
    at=dict(POSITION=bv(p,5126,'VEC3',min=p.min(0).tolist(),max=p.max(0).tolist()),NORMAL=bv(nn,5120,'VEC3',1,st=4),TEXCOORD_0=bv(uv,5123,'VEC2',1));ix=bv(v.astype('<u4') if len(i)>65535 else v.astype('<u2'),5125 if len(i)>65535 else 5123,'SCALAR',hd=34963);J['meshes'].append(dict(primitives=[dict(attributes=at,indices=ix)]));J['nodes'].append(dict(mesh=len(J['meshes'])-1,name=n));J['scenes'][0]['nodes'].append(len(J['nodes'])-1);print(n,'üçgen',len(t),'köşe',len(i))
while len(bn)%4:bn+=b'\0'
J['buffers']=[dict(byteLength=len(bn))];js=json.dumps(J,separators=(',',':')).encode();js+=b' '*(-len(js)%4);G_=struct.pack('<4sII',b'glTF',2,28+len(js)+len(bn))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(bn),b'BIN\0')+bn
y2=lambda a:cv2.resize(a.astype('f4'),(1024,1024),interpolation=cv2.INTER_AREA);orm=y2(np.stack([rg,me,bm],-1));C=srg(np.clip(c,0,1));np.save(O+'/son_c.npy',(C*255).astype('u1'))
open(f'{AS}/{ad}.js','w').write('(window.TIRV=window.TIRV||{}).%s={ref:%.4f,g:"%s",\nc:"%s",\no:"%s",\nn:"%s"};\n'%(ad,ref,base64.b64encode(G_).decode(),webp(C,88),webp(orm,86),webp(no,84)));
if os.path.exists(O+'/jant.js'):open(f'{AS}/{ad}.js','a').write(open(O+'/jant.js').read())      # tools/jant.py <O>/jant.js <ad>
print(os.path.getsize(f'{AS}/{ad}.js')//1024,'KB toplam')
