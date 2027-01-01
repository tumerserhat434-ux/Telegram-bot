# Hyper3D kabin parçaları -> tek kaplamada sade ağlar: python kabin_parca.py <çıktı klasörü> <kaplama px> <ad>=<pbr.glb>;<tür>;<ölçü>;<üçgen>;<kaplama payı>[;ek] ...
# tür: torpido (ölçü: gen,boy,der,orta x,taban y,arka z[,yatıklık m[,gösterge merkezi x,istenen x[,üstten bire bir kalan m]]]; ek: 1 = arkası kesilir)  direksiyon (ölçü: yarıçap)  kol (ölçü: boy; taban y=0)  on (öne bakan küçük parça: ölçü boy; ek: kalan ön derinlik m; ek2: alttan atılan oran)  cubuk (dik duran parça öne yatırılır: boy)
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from ortak import *
from ham import oku
from PIL import Image
import xatlas,cv2
CK,R_=sys.argv[1],int(sys.argv[2]);os.makedirs(CK,exist_ok=True);PR=[]
def cev(P,m): return P@np.array(m,float).T
for a in sys.argv[3:]:
    ad,r=a.split('=');q=r.split(';');D=dict(oku(q[0]));P=D['P'];F=D['F'];t=q[1];o=[float(x) for x in q[2].split(',')];P=P-(P.min(0)+P.max(0))/2;ek=float(q[5]) if len(q)>5 else 0
    if len(q)>6: y=P[:,1].min()+np.ptp(P[:,1])*float(q[6]);F=F[(P[F][:,:,1]>y).all(1)];u=np.unique(F);P[~np.isin(np.arange(len(P)),u)]=P[u].mean(0);P-=(P[u].min(0)+P[u].max(0))/2      # ek2: altı at
    if t=='torpido':
        P=P*[-1,1,-1];d=np.ptp(P,0);P=P/d*[o[0],o[1],o[2]];
        if len(o)>9:y=(P[:,1].max()-P[:,1])/o[1]*d[1]*o[0]/d[0];h=d[1]*o[0]/d[0];P[:,1]=-np.where(y<o[9],y,o[9]+(y-o[9])*(o[1]-o[9])/(h-o[9]))      # üstteki o[9] m bire bir (göstergeler yuvarlak kalır), altı sıkışır
        P+=[o[3],o[4]-P[:,1].min(),o[5]-P[:,2].max()]
        if len(o)>7:      # gösterge kümesi direksiyonun arkasına: o[7] merkezindeki bölge o[8]'e kayar, uçlar yerinde
            e=o[0]/2;u=P[:,0]-o[3];g=lambda q:q*q*(3-2*q);P[:,0]+=(o[8]-o[7])*g(np.clip((e-u)/max(e-o[7]-.3,.08),0,1))*g(np.clip((u+.35)/.6,0,1))
        if len(o)>6: P[:,2]+=np.clip((P[:,1]-o[4])/o[1],0,1)*o[6]*np.clip((o[5]-P[:,2])/o[2]*1.6,0,1)      # yüz yukarı bakar: üst kenar öne (cama) yatar
    elif t=='direksiyon':      # simit düzlemi: en uzak halkadan düzlem uydur, göbek ortada
        k=np.linalg.norm(P[:,:2],axis=1);s=P[k>np.percentile(k,60)];c=s.mean(0);_,_,v=np.linalg.svd((s-c)[::max(1,len(s)//20000)],full_matrices=False);n=v[2]*np.sign(v[2][2]);x=np.array([1,0,0])-n*n[0];x/=np.linalg.norm(x);y=np.cross(n,x);P=(P-c)@np.stack([x,y,n],1);h=(P[:,:2].min(0)+P[:,:2].max(0))/2;P[:,:2]-=h;w=np.ptp(P[:,:2],0);print(ad,'eğim',np.degrees(np.arccos(n[2])).round(1),'oran',(w[0]/w[1]).round(3));P[:,:2]*=2*o[0]/w;P[:,2]*=2*o[0]/w.mean();P=cev(P,[[-1,0,0],[0,0,1],[0,1,0]])
    elif t=='kol': P=P*[-1,1,-1]*(o[0]/np.ptp(P[:,1]));P[:,1]-=P[:,1].min();b=P[P[:,1]<o[0]*.06];P[:,[0,2]]-=(b[:,[0,2]].min(0)+b[:,[0,2]].max(0))/2
    elif t=='on':          # yüzü +z
        P=P*(o[0]/np.ptp(P[:,1]))
        if ek:
            z=P[:,2].max()-ek;P[:,2]=np.maximum(P[:,2],z);F=F[(P[F][:,:,2]>z+1e-6).any(1)]
        P[:,2]-=P[:,2].min()
    elif t=='cubuk':       # taban z=0, ucu +z
        P=P*(o[0]/np.ptp(P[:,1]));P[:,1]-=P[:,1].min();b=P[P[:,1]<o[0]*.2];P[:,[0,2]]-=(b[:,[0,2]].min(0)+b[:,[0,2]].max(0))/2
        if ek: P[:,1]=np.maximum(P[:,1],ek);F=F[(P[F][:,:,1]>ek+1e-6).any(1)];P[:,1]-=ek
        P=cev(P,[[1,0,0],[0,0,-1],[0,1,0]])
    PR.append(dict(ad=ad,D=D,P=P,F=F,az=int(q[3]),pay=float(q[4]),r=np.ptp(P,0).max()))
top=sum(p['pay'] for p in PR);X_=[];AT=[]
for p in PR:
    P,F=p['P'],p['F'];e=p['r']*1e-5;_,i,KF=np.unique((P/e).round().astype(np.int64),axis=0,return_index=True,return_inverse=True);KF=KF.ravel()[F];Q=P[i];KF=KF[(KF[:,0]!=KF[:,1])&(KF[:,1]!=KF[:,2])&(KF[:,0]!=KF[:,2])]
    bos();s=1/p['r'];ob=ag('az',Q*s,KF);bpy.context.view_layer.objects.active=ob;ob.select_set(True);d=ob.modifiers.new('d','DECIMATE');d.ratio=min(1,p['az']/len(KF));bpy.ops.object.modifier_apply(modifier='d');me=ob.data;X=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',X);X=G(X.reshape(-1,3)).astype(float)/s;me.calc_loop_triangles();FA=np.array([t.vertices for t in me.loop_triangles]);al=np.linalg.norm(np.cross(X[FA[:,1]]-X[FA[:,0]],X[FA[:,2]]-X[FA[:,0]]),axis=1).sum()/2;p['k']=np.sqrt(p['pay']/top/al);p['X']=X;p['FA']=FA
t=R_*.86
while 1:
    c=xatlas.ChartOptions();c.max_iterations=3;c.max_cost=5;o=xatlas.PackOptions();o.resolution=R_;o.padding=3;o.texels_per_unit=t;a=xatlas.Atlas()
    for p in PR:a.add_mesh((p['X']*p['k']).astype('f4'),p['FA'].astype('u4'))
    a.generate(c,o)
    if a.atlas_count==1:break
    t*=.97
bos();s,_=sahne(64,64,4,0);im=bpy.data.images.new('b',R_,R_,alpha=True,float_buffer=True,is_data=True);im.generated_color=(0,0,0,0);ml=bpy.data.materials.new('l');ml.use_nodes=True;x=ml.node_tree.nodes.new('ShaderNodeTexImage');x.image=im;ml.node_tree.nodes.active=x;b=s.render.bake;b.margin=0;b.use_clear=False;s.cycles.use_denoising=False;N={};HL=[]
for j,p in enumerate(PR):
    VM,FF,UU=a[j];FF=FF.astype(int);UU=UU.astype(float)
    if UU.max()>1.001:UU/=[a.width,a.height]
    k=1/p['r'];of=np.array([j*4.,0,0]);l=ag('l',p['X']*k+of,VM[FF],UU[FF]);l.data.materials.append(ml);h=ag('h',p['P']*k+of,p['F'],p['D']['U'][p['F']]);HL.append((h,l,p));print(p['ad'],'üçgen',len(FF),'texel/m',round(t*p['k']));N['X_'+p['ad']]=p['X'];N['VM_'+p['ad']]=VM;N['FF_'+p['ad']]=FF;N['UU_'+p['ad']]=UU
b.cage_extrusion=.006;b.max_ray_distance=.016;Z={}
for h,l,p in HL:
    D=p['D'];p['m']={'c':malz('c',resim('c',D['c'],0),duz=1),'o':malz('o',resim('m',D['mr'],0),duz=1),'n':malz('n',resim('c2',D['c']),None,resim('n',D['n'],0))}
for tur in 'con':
    im.pixels.foreach_set(np.zeros(R_*R_*4,'f4'))
    for h,l,p in HL:
        bpy.ops.object.select_all(action='DESELECT');h.data.materials.clear();h.data.materials.append(p['m'][tur]);l.select_set(True);h.select_set(True);bpy.context.view_layer.objects.active=l;b.use_selected_to_active=True;s.cycles.samples=4
        if tur=='n':b.normal_space='TANGENT';bpy.ops.object.bake(type='NORMAL')
        else:bpy.ops.object.bake(type='EMIT')
    q=np.empty(R_*R_*4,'f4');im.pixels.foreach_get(q);q=q.reshape(R_,R_,4)[::-1].copy();m=(q[...,3]>.5).astype('f4');z=q[...,:3]*m[...,None]
    for _ in range(10):
        w=cv2.blur(m,(3,3));y=cv2.blur(z,(3,3))/np.maximum(w,1e-6)[...,None];g=(m==0)&(w>0);z[g]=y[g];m[g]=1
    Z[tur]=z
Z['n'][Z['n'].sum(-1)==0]=(.5,.5,1)
for k in 'con':Image.fromarray(np.clip(Z[k]*255+.5,0,255).astype('u1')).save(f'{CK}/p_{k}.png')
np.savez(CK+'/p.npz',ad=[p['ad'] for p in PR],**N);print('BITTI',CK)
