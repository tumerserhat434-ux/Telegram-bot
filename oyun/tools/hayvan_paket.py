# Hayvanları tek dosyada toplar: hayvan_paket.py <blend kökü> <hayvan_sdf çıktıları (.npy)> <çıktı klasörü>
# Örgü (iki ayrıntı seviyesi) + kemik ağırlıkları + klip başına kemik matrisleri (yarım duyarlık) + doku
import bpy,sys,os,io,json,base64,glob,numpy as np
from PIL import Image
from mathutils import Matrix
kok,sdf,cik=sys.argv[1:4]; HAY={}; blob=bytearray(); C=np.array([[1,0,0,0],[0,0,1,0],[0,-1,0,0],[0,0,0,1.]])   # Blender -> oyun ekseni
def ekle(a): 
    while len(blob)%4: blob.append(0)
    o=len(blob); blob.extend(a.tobytes()); return o
def paket(ad,L,B,K,im,png=False,q=84,**ek):
    e=dict(L=[],b=len(B),k={},**ek); sc=max(np.abs(l['P']).max() for l in L)*1.02; e['s']=round(float(sc),5)
    for l in L:
        n=len(l['P']); P=np.zeros((n,4),'i2'); P[:,:3]=np.round(l['P']/sc*32767); N=np.zeros((n,4),'i1'); N[:,:3]=np.round(l['N']*127); U=np.round(np.clip(l['U'],0,1)*65535).astype('u2'); W=np.floor(l['W']*255+.5).astype(int); W[:,0]+=255-W.sum(1)
        o=ekle(P); ekle(N); ekle(U); ekle(l['I'].astype('u1')); ekle(W.astype('u1')); ekle(np.round(np.clip(l['C'],0,1)*255).astype('u1')); ekle(l['F'].astype('u2').ravel()); e['L'].append([o,n,l['F'].size])
    R=[]; 
    for k,(fps,M) in K.items(): e['k'][k]=[len(R),len(M),fps]; R+=list(M)
    R=np.array(R)[:,:,:3,:].astype('f2'); e['r']=len(R); e['o']=ekle(R)
    f=io.BytesIO(); I=Image.fromarray((np.clip(im,0,1)*255).astype('u1')); I.save(f,'PNG' if png else 'JPEG',**({} if png else dict(quality=q))); e['t']=('data:image/%s;base64,'%('png' if png else 'jpeg'))+base64.b64encode(f.getvalue()).decode(); HAY[ad]=e
    print(ad,[(l[1],l[2]//3) for l in e['L']],len(B),e['r'],len(f.getvalue())//1024,'KB',e['k'])
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import hayvan_sdf as H
for f in sorted(glob.glob(sdf+'/*.npy')):
    ad=os.path.basename(f)[:-4]; r=np.load(f,allow_pickle=True).item(); B=r['B']; sig={'_':r['sig'],**({k:.72 for k in('HAL','HAR','FAL','FAR')} if 'HCL' in B and 'on' in B else {})}; L=[]
    for V,F,N,uv,c in r['L']:
        i,w=H.agirlik(V,B,sig,r['yan']); k=np.ones((len(V),4)) if c is None else np.hstack([c**(1/2.2),np.zeros((len(V),1))]); L.append(dict(P=V,N=N,U=uv,I=i,W=w,C=k,F=F))
    if r['ek'] is not None:   # kuş kanatları
        V,F=r['ek']; n=len(V); nm=list(B); I=np.zeros((n,4),int); W=np.zeros((n,4)); 
        for j,p in enumerate(V): t='L' if p[0]>0 else 'R'; k=float(np.clip((abs(p[0])-.16)/.10,0,1)); I[j,:2]=[nm.index('K'+t),nm.index('U'+t)]; W[j,:2]=[1-k,k]
        F2=np.vstack([F,F[:,::-1]+n]); V2=np.vstack([V,V-[0,.002,0]]); N2=np.vstack([np.tile([0,1,0],(n,1)),np.tile([0,-1,0],(n,1))]); c=np.array([[.13,.135,.15,0] if j%2==0 else [.07,.07,.085,0] for j in range(n)])
        for l in L: b=len(l['P']); l.update(P=np.vstack([l['P'],V2]),N=np.vstack([l['N'],N2]),U=np.vstack([l['U'],np.zeros((2*n,2))]),I=np.vstack([l['I'],I,I]),W=np.vstack([l['W'],W,W]),C=np.vstack([l['C'],c,c*[.8,.8,.8,1]]),F=np.vstack([l['F'],F2+b]))
    paket(ad,L,B,{k:(fps,[H.poz(B,q) for q in Q]) for k,(n,fps,Q) in r['K'].items()},r['im']**(1/2.2))
# --- iskeletli CC0 modeller
def blend(ad,yol,parca,olcek,klip,hedef,boy=768,renk=None,png=False,q=84):
    bpy.ops.wm.open_mainfile(filepath=os.path.join(kok,yol),use_scripts=False,load_ui=False); sc=bpy.context.scene; arm=next(o for o in bpy.data.objects if o.type=='ARMATURE'); imgs=[]; X=[[],[]]; dg=bpy.context.evaluated_depsgraph_get(); kul=set()
    for o in bpy.data.objects: 
        o.hide_set(False); o.hide_viewport=False
    for on,kr in parca.items():
        o=bpy.data.objects[on]
        for m in list(o.modifiers): o.modifiers.remove(m)
        for lod in(0,1):
            D=None; rt=hedef[lod] if on not in('Eyes',) else (1,.4)[lod]
            if rt<1: D=o.modifiers.new('d','DECIMATE'); D.ratio=rt
            bpy.context.view_layer.update(); e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me=e.to_mesh(); me.calc_loop_triangles(); uvl=me.uv_layers.active; mw=o.matrix_world; gn=[g.name for g in o.vertex_groups]; bd=[b.name for b in arm.data.bones]; Q={}; P=[];N=[];U=[];I=[];W=[];Cc=[];F=[]
            for t in me.loop_triangles:
                mt=o.data.materials[t.material_index].name if o.data.materials else ''; r=next((v for k,v in kr.items() if k=='*' or k==mt),None); f=[]
                if r is None: continue
                if isinstance(r,str) and r not in imgs: imgs.append(r)
                uo=[0,0] if not uvl else [float(np.floor(min(uvl.data[li].uv[j] for li in t.loops)+1e-4)) for j in(0,1)]
                for li in t.loops:
                    vi=me.loops[li].vertex_index; uv=(uvl.data[li].uv[0]-uo[0],uvl.data[li].uv[1]-uo[1]) if uvl else (0,0); key=(vi,round(uv[0],4),round(uv[1],4),str(r))
                    if key not in Q:
                        Q[key]=len(P); v=me.vertices[vi]; P.append(mw@v.co); N.append((mw.to_3x3()@v.normal).normalized()); g=sorted([(x.weight,bd.index(gn[x.group])) for x in v.groups if gn[x.group] in bd and x.weight>0],reverse=True)[:4] or [(1,0)]; s=sum(a for a,_ in g); g+=[(0,0)]*(4-len(g)); W.append([a/s for a,_ in g]); I.append([b for _,b in g])
                        if isinstance(r,str): U.append(((imgs.index(r),uv[0]),1-uv[1])); Cc.append((1,1,1,1))
                        else: U.append(((0,0),0)); Cc.append((*r,0))
                    f.append(Q[key])
                F.append(f)
            uu=[(k[1],v) for k,v in U]; print('   uv',ad,on,lod,min(a for a,_ in uu),max(a for a,_ in uu),min(v for _,v in uu),max(v for _,v in uu))
            b=sum(len(a['P']) for a in X[lod]); X[lod].append(dict(P=np.array(P),N=np.array(N),U=U,I=np.array(I),W=np.array(W),C=np.array(Cc,float),F=np.array(F)+b)); e.to_mesh_clear()
            if D: o.modifiers.remove(D)
    n=len(imgs); A=[]
    for i in imgs: g=bpy.data.images.get(i) or bpy.data.images.load(os.path.join(kok,os.path.dirname(yol),i)); g.scale(boy,boy) if g.size[0]!=boy else None; a=np.array(g.pixels[:]).reshape(boy,boy,-1)[::-1]; A.append(a[...,:4] if png else a[...,:3])
    im=np.hstack(A); L=[]; T=C*olcek; T[3,3]=1; aw=np.array(arm.matrix_world); 
    for l in X: d={k:np.vstack([a[k] for a in l]) for k in 'PNIWCF'}; d['U']=np.array([((k+.002+.996*u)/n,v) for a in l for (k,u),v in a['U']]); d['P']=d['P']@(C[:3,:3].T)*olcek; d['N']=d['N']@C[:3,:3].T; L.append(d)
    K={}; Ti=np.linalg.inv(T); arm.animation_data_create(); arm.data.pose_position='POSE'; rest={b.name:np.array(b.matrix_local) for b in arm.data.bones}; ai=np.linalg.inv(aw)
    for k,(act,a,b,s,fps) in klip.items():
        ac=bpy.data.actions[act]; arm.animation_data.action=ac
        try: arm.animation_data.action_slot=ac.slots[0]
        except Exception: pass
        M=[]
        for i in range(int((b-a)/s)+1):
            fr=a+i*s; sc.frame_set(int(fr),subframe=fr-int(fr)); pb=arm.evaluated_get(bpy.context.evaluated_depsgraph_get()).pose.bones; M.append([T@aw@np.array(pb[x].matrix)@np.linalg.inv(rest[x])@ai@Ti for x in rest])
        M=np.array(M); print('  ',ad,k,len(M),'kök',np.round(M[:,0,:3,3].min(0),3),np.round(M[:,0,:3,3].max(0),3)); K[k]=(fps,M)
    paket(ad,L,list(rest),K,im,png,q)
goz=(.05,.04,.035)
blend('geyik','old-deer-male/deer1.blend',{'Body':{'*':'body'},'Head':{'*':'head'},'Horns':{'*':'deer-antlers.png'},'Eyes':{'*':goz}},.36,{'dur':('Idle.000',0,158,2,12),'bak':('LookAround.000',0,138,2,12),'ye':('Eat.001',0,116,2,12),'kos':('Run',0,13.5,.5,48)},(1,.30),768)
blend('disi','deer-female/doe.blend',{'Body':{'*':'doe-body'},'Head':{'*':'doe-head'},'Eyes':{'*':goz}},.31,{'dur':('Idle.000',0,158,2,12),'bak':('LookAround.000',0,148,2,12),'ye':('Eat.001',0,116,2,12),'kos':('Run',0,12.5,.5,48)},(1,.30),768)
blend('tavsan','rabbit-0/rabbit.blend',{'Rabbit':{'*':'rabbot-skinn'}},.030,{'dur':('Sitting.000',0,297,3,8),'bak':('Guarding',0,237,3,8),'zip':('Jump',0,24,1,30),'kos':('Running',0,15,1,30)},(1,.32),768)
blend('tavuk','chicken-animated/chicken_0/chickenV2.blend',{'Chicken':{'*':'UV-Texture.png'},'Eyes':{'*':goz}},.034,{'dur':('Idle1',1,73,2,12),'ye':('Eating',1,53,1.5,16),'yuru':('Walk',1,53,1.5,16)},(1,.32),1024)
blend('kelebek','butterfly-animated/Butterfly/butterfly.blend',{'Butterfly':{'*':'butterfly-skin'}},.0125,{'uc':('Flying',0,9.5,.5,48),'kon':('Sitting1',0,0,1,1),'ac':('Sitting2',0,0,1,1)},(1,.6),256,png=True)
open(cik+'/hayvan.js','w').write('window.HAYVAN='+json.dumps(HAY,separators=(',',':'))+';HAYVAN.b="'+base64.b64encode(bytes(blob)).decode()+'";'); print('toplam',os.path.getsize(cik+'/hayvan.js')/1e6,'MB')
