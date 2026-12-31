# pişmiş adam -> iskeletli glb + kaplamalar (js): python adam3.py <klasör> <insan.glb> <assets/sofor.js> [ad: işçi i1..i5]   (CANTA=<npz> ile sırt çantası da giydirilir)
import sys,os,io,base64;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from ortak import *
from PIL import Image
O,IN,CK=sys.argv[1:4];AD=sys.argv[4] if len(sys.argv)>4 else 'sofor';D=np.load(O+'/pis.npz');A=np.load(O+'/adam.npz');B_=list(A['B']);X=D['X'];FF=D['FF'];VM=D['VM'];w=D['w'];c=D['renk'].astype(float)/255
import cv2
def webp(x,q):
    b=io.BytesIO();Image.fromarray(np.clip(x*255+.5,0,255).astype('u1')).save(b,'WEBP',quality=q,method=6);print(len(b.getvalue())//1024,'KB');return 'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
ao=D['golge'].astype(float)[...,:1]/255;c=c*(.72+.28*ao);mr=D['mr'].astype(float)/255;orm=np.concatenate([ao,np.clip(mr[...,1:2]*.8+.2,.45,1),mr[...,2:3]*.6],-1);yo=D['yon'].astype(float)/255
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=IN);r=bpy.data.objects['isci1'];r.animation_data_clear()
for q in list(bpy.data.objects):
    if q is not r:bpy.data.objects.remove(q)
for b in r.pose.bones:b.matrix_basis.identity()
# ten: ayrı malzeme adı (oyunda yumuşak ışık geçirgenliği)
U=D['UU'];R_=c.shape[0]-1;px=(U[FF].mean(1)*R_).astype(int);hsv=cv2.cvtColor(c.astype('f4'),cv2.COLOR_RGB2HSV);h=hsv[R_-px[:,1],px[:,0]];y=X[VM[FF]].mean(1);ten=(w[VM[FF]].mean(1)[:,B_.index('Bip01 Head')]>.3)&(h[:,0]<40)&(h[:,1]>.2)&(h[:,2]>.38);print('ten yüz',ten.sum())
me=bpy.data.meshes.new('sofor_ag');me.from_pydata(B(X).tolist(),[],VM[FF].tolist());uv=me.uv_layers.new(name='uv');uv.uv.foreach_set('vector',U[FF].astype('f4').ravel())
for n in('body_'+AD,'head_'+AD):me.materials.append(bpy.data.materials.new(n))
me.polygons.foreach_set('material_index',ten.astype('i4'));me.polygons.foreach_set('use_smooth',np.ones(len(FF),bool));me.update();o=bpy.data.objects.new('sofor_ag',me);bpy.context.scene.collection.objects.link(o)
for i,n in enumerate(B_):
    if w[:,i].max()<=0:continue
    g=o.vertex_groups.new(name=n)
    for v in np.where(w[:,i]>0)[0]:g.add([int(v)],float(w[v,i]),'REPLACE')
r.name=AD;o.parent=r;o.matrix_parent_inverse=r.matrix_world.inverted();m=o.modifiers.new('a','ARMATURE');m.object=r;bpy.context.view_layer.update()
if os.environ.get('CANTA'):      # sırt çantası: sırta oturt, askıları gövdeye sar, askı ağırlığını gövdeden al
    from scipy.spatial import cKDTree
    C=np.load(os.environ['CANTA']);Y=C['X'].copy();k=.52/np.ptp(Y[:,1]);Y*=k;h=1.9/.52;aski=Y[:,2]*h<-.31;Y[aski,2]=-.31/h+(Y[aski,2]+.31/h)*2.6;Y[:,[0,2]]*=-1      # ham ölçü: 1.9 birim boy
    Q=A['Q'];N=np.zeros((len(Q),3));np.add.at(N,A['vb'],A['QN']);N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9;g=(np.abs(Q[:,0])<.2)&(Q[:,1]>.0)&(Q[:,1]<.75)&(A['W'][:,B_.index('Bip01 Head')]<.3)&(A['W'][:,[i for i,n in enumerate(B_) if any(t in n for t in('UpperArm','Forearm','Hand','Finger'))]].sum(1)<.25);T=cKDTree(Q[g]);Qg,Ng,Wg=Q[g],N[g],A['W'][g].astype(float)
    om=np.sort(Qg[(np.abs(np.abs(Qg[:,0])-.13)<.012),1])[-30:].mean();sr=np.sort(Qg[(np.abs(Qg[:,0])<.12)&(np.abs(Qg[:,1]-(om-.2))<.1),2])[:200].mean();Y+=[0,om-.225,sr-.31/h+.012];print('omuz',om.round(3),'sırt',sr.round(3))
    Y[aski,0]+=np.sign(Y[aski,0])*.05*np.clip((Y[aski,2]-sr)/.08,0,1)*np.clip((Y[aski,1]-om+.30)/.15,0,1)
    for tur in range(14):
        d,i=T.query(Y,k=6);u=Y[:,None]-Qg[i];n_=Ng[i].mean(1);n_/=np.linalg.norm(n_,axis=1,keepdims=True)+1e-9;sd=(u*Ng[i]).sum(2).mean(1);it=np.where(aski,np.clip(.006-sd,0,.05),0);J_=cKDTree(Y[aski]);nb=J_.query(Y[aski],k=24)[1];nb2=J_.query(Y[aski],k=70)[1];v=n_[aski][nb2].mean(1);v/=np.linalg.norm(v,axis=1,keepdims=True)+1e-9;m_=it[aski][nb].max(1);v=(v*m_[:,None])[nb2].mean(1);Y[aski]+=v*.7
        if m_.max()<.001:break
    # boşta kalan askı gövdeye yaslanır: en yakın iç yüzü 3 mm kalana dek, kalınlığı bozulmadan
    for tur in range(60):
        d,i=T.query(Y,k=6);n_=Ng[i].mean(1);n_/=np.linalg.norm(n_,axis=1,keepdims=True)+1e-9;sd=((Y[:,None]-Qg[i])*Ng[i]).sum(2).mean(1);nb=cKDTree(Y[aski]).query(Y[aski],k=16)[1];q_=np.clip((Y[aski][:,2]-sr+.01)/.06,0,1);m_=np.clip(sd[aski][nb].min(1)-.003,-.03,.2)*q_;u=Y[aski][:,None]-Qg[i[aski]][:,:1];v=n_[aski][nb].mean(1)*m_[:,None];nb3=cKDTree(Y[aski]).query(Y[aski],k=30)[1];Y[aski]-=v[nb3].mean(1)*.45
    d,i=T.query(Y,k=8);g_=1/(d+.01);g_/=g_.sum(1,keepdims=True);wc=np.einsum('vk,vkb->vb',g_,Wg[i]);sp=np.zeros(len(B_));sp[B_.index('Bip01 Spine2')]=1;y=np.clip((Y[:,2]-sr)/.06,0,1)[:,None]*aski[:,None];wc=wc*y+sp*(1-y);wc[wc<.02]=0;wc/=wc.sum(1,keepdims=True)
    CF=C['VM'][C['FF']];cm=bpy.data.meshes.new('canta');cm.from_pydata(B(Y).tolist(),[],CF.tolist());cm.uv_layers.new(name='uv').uv.foreach_set('vector',C['UU'][C['FF']].astype('f4').ravel());cm.materials.append(bpy.data.materials.new('canta'));cm.polygons.foreach_set('use_smooth',np.ones(len(CF),bool));cm.update();co=bpy.data.objects.new('canta',cm);bpy.context.scene.collection.objects.link(co)
    for i_,n in enumerate(B_):
        if wc[:,i_].max()<=0:continue
        g=co.vertex_groups.new(name=n)
        for v in np.where(wc[:,i_]>0)[0]:g.add([int(v)],float(wc[v,i_]),'REPLACE')
    co.parent=r;co.matrix_parent_inverse=r.matrix_world.inverted();m=co.modifiers.new('a','ARMATURE');m.object=r;bpy.context.view_layer.update()
    # bakış: önden, arkadan, yandan
    if os.environ.get('BAK'):
        s,c_=sahne(700,900,12)
        if os.path.exists(os.environ['CANTA']+'.png'):cm.materials[0]=malz('ck',resim('ck',np.array(Image.open(os.environ['CANTA']+'.png').convert('RGB'))))
        o.data.materials[0]=malz('g',resim('c',(c*255).astype('u1')));o.data.materials[1]=o.data.materials[0]
        for q_,e in enumerate(('z','-z','x')):dik(s,c_,e,(0,.3,0),1.3,O+f'/cb{q_}.png',0)
        sys.exit()
bpy.ops.export_scene.gltf(filepath=O+'/'+AD+'.glb',export_format='GLB',export_animations=False,export_yup=True,export_skins=True,export_image_format='NONE',export_vertex_color='NONE',export_tangents=False,export_morph=False,export_def_bones=False)
g=open(O+'/'+AD+'.glb','rb').read();print('glb',len(g)//1024,'KB')
open(CK,'w').write(('window.SOFOR=' if AD=='sofor' else '(window.ISCI=window.ISCI||{}).%s='%AD)+'{g:"%s",\nc:"%s",\no:"%s",\nn:"%s"};\n'%(base64.b64encode(g).decode(),webp(c,90),webp(cv2.resize(orm.astype('f4'),((R_+1)//2,)*2,interpolation=cv2.INTER_AREA),86),webp(yo,86)));print(os.path.getsize(CK)//1024,'KB toplam')
