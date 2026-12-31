# Hyper3D adamını oyundaki iskelete oturt: ağırlıklar Rocketbox gövdesinden, duruş iskeletin dinlenme pozuna çevrilir, sade ağa pişirilir
# python adam.py <pbr.glb> <insan.glb> <çalışma klasörü> [kisi.json'daki ad]   -> adam.npz
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from ham import *;from ortak import *
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
GL,IN,O=sys.argv[1:4];import json;KI=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/kisi.json'))[sys.argv[4]] if len(sys.argv)>4 else None
D=oku(GL);BO=KI['boy'] if KI else 1.835;P=D['P']*BO/1.9;P[:,1]+=-.896-P[:,1].min();F=D['F'];N=D['N'];D=dict(D)
if KI:
    P[:,2]+=KI['dz']*BO/1.8
    if 'sil' in KI:      # görselden kalan tutulan alet: beyaz levha
        q=np.array(KI['sil'])*BO/1.8;q[2:4]-=.896;q[4:]+=KI['dz']*BO/1.8;m=P[F].mean(1);u=D['U'][F].mean(1);c=D['c'];h,w=c.shape[:2];x=c[np.clip(((1-u[:,1])*h).astype(int),0,h-1),np.clip((u[:,0]*w).astype(int),0,w-1)].astype(float)/255
        at=np.all([(m[:,i]>q[2*i])&(m[:,i]<q[2*i+1]) for i in range(3)],0)&(x.max(1)-x.min(1)<.09)&(x.max(1)>.45);print('silinen',at.sum());F=F[~at];uu,F=np.unique(F,return_inverse=True);F=F.reshape(-1,3);P=P[uu];N=N[uu];D['U']=D['U'][uu];D['F']=F
# --- iskelet (dinlenme)
bos();bpy.ops.import_scene.gltf(filepath=IN);r=bpy.data.objects['isci1'];a=bpy.data.objects['isci1_ag'];r.animation_data_clear()
for b in r.pose.bones:b.matrix_basis.identity()
bpy.context.view_layer.update();m=a.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();m.calc_loop_triangles()
B_=[b.name for b in r.pose.bones];pa=[B_.index(b.parent.name) if b.parent else -1 for b in r.pose.bones];J=G(np.array([(r.matrix_world@b.matrix).to_translation() for b in r.pose.bones]))
RV=G(np.array([a.matrix_world@v.co for v in m.vertices]));RT=np.array([t.vertices for t in m.loop_triangles if 'helmet' not in a.data.materials[t.material_index].name]);RW=np.zeros((len(RV),len(B_)));gi={g.index:B_.index(g.name) for g in a.vertex_groups if g.name in B_}
for v in a.data.vertices:
    for g in v.groups:
        if g.group in gi:RW[v.index,gi[g.group]]+=g.weight
hd=B_.index('Bip01 Head')
for i,n in enumerate(B_):
    if 'lip' in n:RW[:,hd]+=RW[:,i];RW[:,i]=0
RW/=RW.sum(1,keepdims=True)
# --- adamın eklemleri (oyun ekseni; sol x+). verilmeyenler iskeletle aynı
E={'Thigh':(.10,0,-.005),'Calf':(.135,-.40,-.01),'Foot':(.172,-.79,-.06),'Toe0':(.187,-.876,.075),'UpperArm':(.222,.522,-.028),'Forearm':(.345,.285,-.022),'Hand':(.453,.072,.088),
 'Finger0':(.420,.045,.105),'Finger01':(.409,.003,.137),'Finger02':(.413,-.022,.161),'Finger1':(.487,.005,.157),'Finger11':(.484,-.038,.178),'Finger12':(.470,-.062,.182),'Finger2':(.492,0,.134),'Finger21':(.488,-.045,.149),'Finger22':(.474,-.073,.147),
 'Finger3':(.493,-.002,.111),'Finger31':(.488,-.045,.121),'Finger32':(.472,-.075,.121),'Finger4':(.485,-.005,.088),'Finger41':(.484,-.040,.096),'Finger42':(.476,-.062,.098)}
M=J.copy();UC={}
if KI:
    for sd in'LR':
        for k,q in KI.get(sd,KI['L']).items():
            q=np.array(q,float);q[0]*=-1 if sd=='R' and 'R' not in KI else 1;q=q*BO/1.8+[0,-.896,KI['dz']*BO/1.8]
            if k=='uc':UC['Bip01 '+sd+' Hand']=q
            else:M[B_.index('Bip01 '+sd+' '+k)]=q
    E={}
for k,(x,y,z) in E.items():M[B_.index('Bip01 L '+k)]=(x,y,z);M[B_.index('Bip01 R '+k)]=(-x,y,z)
# kemik uçları (parmak ucu, ayak ucu, baş üstü) yön için
def ucu(Q,i,s):
    n=B_[i];p=Q[pa[i]];return Q[i]+(Q[i]-p)*s
cj=[[k for k in range(len(B_)) if pa[k]==i and 'lip' not in B_[k]] for i in range(len(B_))];R=[np.eye(3)]*len(B_);H=[np.eye(3)]*len(B_)   # R: saf dönüş, H: boy uydurmalı
def donus(u,v):          # u -> v en kısa dönüş
    u=u/np.linalg.norm(u);v=v/np.linalg.norm(v);w=np.cross(u,v);c=u@v;K=np.array([[0,-w[2],w[1]],[w[2],0,-w[0]],[-w[1],w[0],0]]);return np.eye(3)+K+K@K/(1+c)
sira=[];kl=[i for i in range(len(B_)) if pa[i]<0]
while kl:i=kl.pop();sira.append(i);kl+=cj[i]
for i in sira:           # A: adam -> iskelet
    n=B_[i];p=R[pa[i]] if pa[i]>=0 else np.eye(3);c=cj[i]
    if any(q in n for q in('Pelvis','Spine','Neck','Head','Clavicle')):A=np.eye(3)
    elif n in UC:
        o=[J[k] for k in c if 'Finger2' in B_[k]][0]-J[i];A=donus(p@(UC[n]-M[i]),o)@p
    elif 'Finger' in n and KI:A=p
    elif 'Hand' in n:
        a0=np.stack([M[k]-M[i] for k in c]);b0=np.stack([J[k]-J[i] for k in c]);U,_,V=np.linalg.svd(b0.T@a0);A=U@np.diag([1,1,np.sign(np.linalg.det(U@V))])@V
    else:
        if c:u=M[c[0]]-M[i];v=J[c[0]]-J[i]
        else:u=M[i]-M[pa[i]];v=J[i]-J[pa[i]]
        A=p if 'Toe' in n else donus(p@u,v)@p
        k=np.clip(np.linalg.norm(v)/np.linalg.norm(u),.8,1.3) if c else 1;d=v/np.linalg.norm(v);R[i]=A;H[i]=(np.eye(3)+(k-1)*np.outer(d,d))@A;continue
    R[i]=H[i]=A
A=np.array(H);t=J-np.einsum('nij,nj->ni',A,M);Ai=np.linalg.inv(A);ti=M-np.einsum('nij,nj->ni',Ai,J)
don=lambda X,W,A,t:np.einsum('vb,bij,vj->vi',W,A,X)+W@t
# --- Rocketbox'ı adamın duruşuna getir, yüzeyinden ağırlık örnekle
RP=don(RV,RW,Ai,ti);rg=np.random.default_rng(1);q=RP[RT];ar=np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1);ar=np.maximum(ar,ar.mean()*.15);sc=rg.choice(len(RT),160000,p=ar/ar.sum());w=rg.dirichlet((1,1,1),len(sc));SP=np.einsum('ni,nij->nj',w,q[sc]);SW=np.einsum('ni,nij->nj',w,RW[RT[sc]])
fn=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);fn/=np.linalg.norm(fn,axis=1)[:,None]+1e-12;SN=fn[sc]
# kaynaşmış köşeler
_,ix,vb=np.unique(np.round(P/2e-5).astype(np.int64),axis=0,return_index=True,return_inverse=True);vb=vb.ravel();K=P[ix];KF=vb[F];KN=np.zeros_like(K);np.add.at(KN,vb,N);KN/=np.linalg.norm(KN,axis=1)[:,None]+1e-9;print('köşe',len(K))
if KI:
    for i,n in enumerate(B_):
        if 'Finger' in n:SW[:,B_.index(n.split(' Finger')[0]+' Hand')]+=SW[:,i];SW[:,i]=0
d,i=cKDTree(np.c_[SP,SN*.05]).query(np.c_[K,KN*.05],k=16,workers=-1);g=1/(d+.004)**2;g/=g.sum(1,keepdims=True);W=np.einsum('vk,vkb->vb',g,SW[i])
ix_=lambda n:B_.index('Bip01 '+n);kol=[i for i,n in enumerate(B_) if any(q in n for q in('UpperArm','Forearm','Hand','Finger'))]
# koltuk altının altında kol gövdeden ayrı bir ada: bağlı parçalarla kesin ayrım
from scipy.sparse.csgraph import connected_components
e=np.concatenate([KF[:,[0,1]],KF[:,[1,2]],KF[:,[2,0]]]);YA=.335 if not KI else KI.get('koltuk',1.22)*BO/1.8-.896
if KI:gov=lambda s,y:np.interp((y+.896)/BO*1.8,*np.array(KI['gov'].get(s,KI['gov']['L']),float)[::-1].T)*BO/1.8      # gövde/kol sınırı: [y, x]
def ada(m):
    q=e[m[e].all(1)];return connected_components(coo_matrix((np.ones(len(q)),(q[:,0],q[:,1])),shape=(len(K),)*2),directed=False)[1]
KOL={}
for s,sg in(('L',1),('R',-1)):
    m=(K[:,1]<YA)&(K[:,0]*sg>.0);l=ada(m);k=l[np.argmin(np.where(m,np.linalg.norm(K-(M[ix_(s+' Hand')]-[0,.1,0] if not KI else (M[ix_(s+' Hand')]+UC['Bip01 '+s+' Hand'])/2),axis=1),9))];kl=m&(l==k)
    if KI:           # yelek kola değiyor: kol, kemiklerine yakınlıkla ayrılır
        S_=[M[ix_(s+' UpperArm')],M[ix_(s+' Forearm')],M[ix_(s+' Hand')],UC['Bip01 '+s+' Hand']];S_[3]=S_[3]+(S_[3]-S_[2])*.35;kl=np.zeros(len(K),bool)
        for a0,b0,r0 in zip(S_,S_[1:],(.17,.165,.14)):u=b0-a0;tt=np.clip((K-a0)@u/(u@u),0,1);kl|=np.linalg.norm(K-a0-tt[:,None]*u,axis=1)<r0
        kl&=(K[:,1]<YA)&(K[:,1]>min(q[1] for q in S_)-.05)&((K[:,0]*sg>gov(s,K[:,1]))|(K[:,2]>.215)&(K[:,0]*sg>.1))
    print(s,'kol adası',kl.sum(),K[kl].min(0).round(2),K[kl].max(0).round(2));KOL[s]=kl;ka=[i for i in kol if (' '+s+' ') in B_[i]];sil=[i for i in range(len(B_)) if i not in ka]
    W[np.ix_(kl,sil)]=0;bz=kl&(W.sum(1)<1e-6);W[bz,ix_(s+' Forearm')]=1;W[np.ix_((K[:,1]<YA)&~kl,ka)]=0;W[np.ix_((K[:,0]*sg<.02),ka)]=0
    ob=[ix_(('R ' if s=='L' else 'L ')+k) for k in('Thigh','Calf','Foot','Toe0')];W[np.ix_((K[:,0]*sg>.03)&(K[:,1]<-.1),ob)]=0
bo=W.sum(1)<1e-6;W[bo,ix_('Pelvis')]=1;W/=W.sum(1,keepdims=True)
# komşularla yumuşat (parmaklarda az)
if KI:              # kol ile gövde arasındaki köprü üçgenler atılır
    lb=np.where(KOL['L']|KOL['R'],1,np.where(K[:,1]<YA,2,0));at=((lb[KF]==1).any(1)&(lb[KF]==2).any(1));kv=np.unique(KF[at]);print('köprü',at.sum());KF=KF[~at];F=F[~at]
    l=connected_components(coo_matrix((np.ones(len(KF)*2),(KF[:,[0,1]].T.ravel(),KF[:,[1,2]].T.ravel())),shape=(len(K),)*2),directed=False)[1];sy=np.bincount(l[KF[:,0]],minlength=l.max()+1);ku=np.zeros(l.max()+1,bool);ku[l[kv]]=True;at=(ku&(sy<900))[l[KF[:,0]]];print('kırıntı',at.sum());KF=KF[~at];F=F[~at];D['F']=F;e=e[~((lb[e]==1).any(1)&(lb[e]==2).any(1))]
e=np.concatenate([e,e[:,::-1]]);Y=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(K),)*2).tocsr();Y.data[:]=1;Y=coo_matrix(Y).multiply(1/np.maximum(np.asarray(Y.sum(1)),1)).tocsr();el=W[:,[i for i in kol if 'Finger' in B_[i] or 'Hand' in B_[i]]].sum(1)
for k in range(60):
    W2=Y@W;f=np.where(el>.3,.5 if k<10 else 0,1)[:,None]*.7;W=W*(1-f)+W2*f
# belde asılı fener, telsiz, anahtar: leğen kemiğine sabit; kafa: tek parça
fen=(np.abs(K[:,0])>.205)&(np.abs(K[:,0])<.335)&(K[:,1]<.33)&(K[:,1]>-.12)&(W[:,kol].sum(1)<.5);esya=fen&(KI is None)&((K[:,1]>.02)|(K[:,0]<-.215)&(K[:,1]>-.108))&~((K[:,1]<.0)&(K[:,0]>-.225)&(K[:,0]<0));W[esya]=0;W[esya,ix_('Pelvis')]=1
an=(KI is None)&(K[:,1]<.10)&(K[:,1]>-.11)&(K[:,0]<-.10)&(K[:,0]>-.19)&(K[:,2]>.135);W[an]=0;W[an,ix_('Pelvis')]=1
h=np.clip((K[:,1]-(KI['cene']*BO/1.8-.896 if KI else .665)-(np.maximum(-K[:,2],0))*.35)/.05,0,1)*(np.abs(K[:,0])<(.17 if KI else .14));h=h*h*(3-2*h);W*=1-h[:,None];W[:,hd]+=h
W[W<.01]=0;s4=np.sort(W,1)[:,-4][:,None];W[W<s4]=0;W/=W.sum(1,keepdims=True)
Q=don(K,W,A,t);An=np.einsum('vb,bij->vij',W,np.transpose(Ai,(0,2,1)));QN=np.einsum('vij,vj->vi',An[vb],N);QN/=np.linalg.norm(QN,axis=1)[:,None]+1e-9
os.makedirs(O,exist_ok=True);np.savez(O+'/adam.npz',Q=Q,QN=QN,vb=vb,F=F,KF=KF,U=D['U'],W=W.astype('f4'),B=B_,J=J,M=M,K=K,A=A,t=t,c=D['c'],mr=D['mr'],n=D['n']);print('tamam',Q.min(0).round(3),Q.max(0).round(3))
