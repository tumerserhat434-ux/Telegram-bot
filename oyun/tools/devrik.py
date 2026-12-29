# Yola devrilen köknar: taranmış ağaçtan (Poly Haven fir_tree_01 ve fir_sapling_medium, CC0) dal görüntüleri + kabuklu gövde, testereyle ayrılan üç parça
# kullanım: python devrik.py dal <asset kökü> <iş klasörü>   (dalları tepeden çeker)
#           python devrik.py kur <asset kökü> <iş klasörü>   (atlas + devrik.glb)
import bpy,sys,os,math,random
import numpy as np
from mathutils import Vector
M,A,O=sys.argv[-3:]; D=os.path.abspath(f'{A}/fir_tree_01/1k'); P=lambda f:os.path.join(os.path.abspath(O),f)
from PIL import Image
if M=='dal':
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.abspath(f'{A}/fir_sapling_medium/1k/_fir_sapling_medium_a_LOD0.gltf')); s=bpy.context.scene
    s.render.engine='CYCLES'; s.cycles.samples=20; s.cycles.max_bounces=2; s.cycles.use_denoising=False; s.render.film_transparent=True; s.view_settings.view_transform='Standard'; s.render.resolution_x=s.render.resolution_y=1400
    s.world=bpy.data.worlds.new('w'); s.world.use_nodes=True; s.world.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); s.world.node_tree.nodes['Background'].inputs[1].default_value=1.9
    for m in bpy.data.materials:
        t=m.node_tree.nodes; b=next((q for q in t if q.type=='BSDF_PRINCIPLED'),None)
        if not b: continue
        ln=b.inputs['Base Color'].links; d=t.new('ShaderNodeBsdfDiffuse'); o=next(q for q in t if q.type=='OUTPUT_MATERIAL')
        if ln: m.node_tree.links.new(ln[0].from_socket,d.inputs[0])
        m.node_tree.links.new(d.outputs[0],o.inputs[0])
    c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=6.4; co=bpy.data.objects.new('c',c); s.collection.objects.link(co); s.camera=co; co.location=(0,0,60)
    for i,(a,b) in enumerate(((.9,2.3),(2.2,3.5),(3.3,4.6))): c.clip_start=60-b; c.clip_end=60-a; s.render.filepath=P(f'dal{i}.png'); bpy.ops.render.render(write_still=True)
    sys.exit()
rnd=random.Random(5); u=rnd.uniform; rg=np.random.default_rng(3)
# --- atlas 1024x1024: üstte 4 dal (512x320), altta kabuk (640x384) ve kesit (384x384)
at=np.zeros((1024,1024,4),'f4'); B=[]
from scipy import ndimage as nd
for i in range(3):
    im=np.asarray(Image.open(P(f'dal{i}.png')).convert('RGBA')).astype('f4')/255; H=im.shape[0]; y,x=np.mgrid[0:H,0:H]; dx=(x-H/2)/H*6.4; dy=(H/2-y)/H*6.4; an=np.arctan2(dy,dx); r=np.hypot(dx,dy); hist=[]
    for k in range(72): t=-math.pi+k/72*math.tau; d=np.abs((an-t+math.pi)%math.tau-math.pi); hist.append(((im[...,3]>.5)&(d<.3)&(r>1.2)).sum()-1.3*((im[...,3]>.5)&(d>.42)&(d<.6)&(r>1.2)).sum())
    o=np.argsort(hist)[::-1]; q=[o[0]]; q+=[k for k in o if min((k-q[0])%72,(q[0]-k)%72)>12][:1]; B+=[(i,-math.pi+k/72*math.tau) for k in q]
print('dallar',B)
for n,(i,t) in enumerate(B[:4]):
    im=np.asarray(Image.open(P(f'dal{i}.png')).convert('RGBA')).astype('f4')/255; H=im.shape[0]; W_,h_=512,320; L,w=2.7,1.7; v,uu=np.mgrid[0:h_,0:W_]; a=(uu+.5)/W_*L+.12; b=(.5-(v+.5)/h_)*w; X=a*math.cos(t)-b*math.sin(t); Y=a*math.sin(t)+b*math.cos(t)
    c=[(H/2-Y/6.4*H),(X/6.4*H+H/2)]; pm=im.copy(); pm[...,:3]*=pm[...,3:]; o=np.stack([nd.map_coordinates(pm[...,k],c,order=1) for k in range(4)],-1); o[...,:3]/=np.maximum(o[...,3:],1e-3)
    e=np.abs(b)/(.16+a*.36)+nd.gaussian_filter(rg.normal(size=(h_,W_)),4)*2.2; o[...,3]*=np.clip((1.05-e)*8,0,1)*np.clip((L-a)*9,0,1); print('dolu',n,(o[...,3]>.5).mean())
    at[(n//2)*320:(n//2)*320+320,(n%2)*512:(n%2)*512+512]=o
kb=Image.open(f'{D}/textures/fir_tree_01_bark_diff_1k.jpg').convert('RGB'); kn=Image.open(f'{D}/textures/fir_tree_01_bark_nor_gl_1k.jpg').convert('RGB'); at[640:,:640,:3]=np.asarray(kb.resize((640,384)))/255.; at[640:,:640,3]=1
y,x=np.mgrid[0:384,0:384]; dx,dy=(x-190)/178,(y-194)/178; r=np.hypot(dx,dy)*(1+.03*np.sin(np.arctan2(dy,dx)*3+1)); an=np.arctan2(dy,dx); ns=nd.gaussian_filter(rg.normal(size=(384,384)),1.2)*.9; rr=r+nd.gaussian_filter(rg.normal(size=(384,384)),22)*1.2
ring=.5+.5*np.sin(rr*82+np.sin(rr*9)*3); c=np.stack([.80-.13*ring-.10*np.clip(1-r*2.2,0,1),.62-.14*ring-.12*np.clip(1-r*2.2,0,1),.40-.12*ring-.10*np.clip(1-r*2.2,0,1)],-1)*(1+ns*.16)[...,None]
for k in range(5): t=rg.uniform(0,6.28); c*=1-.3*np.exp(-((np.abs((an-t+3.1416)%6.2832-3.1416)*r)/.02)**2)[...,None]*((r>.12)&(r<rg.uniform(.5,.95)))[...,None]
kbk=(np.clip((r-.91)*30,0,1))[...,None]; c=c*(1-kbk)+np.array([.17,.12,.085])*(1+ns[...,None])*kbk; at[640:,640:,:3]=c; at[640:,640:,3]=1
# saydam yerlerin rengi taşmasın diye yeşile doldur
m=at[...,3]<.35; ix=nd.distance_transform_edt(m,return_distances=False,return_indices=True); at[...,:3]=np.where(m[...,None],at[ix[0],ix[1],:3],at[...,:3])
Image.fromarray((np.clip(at,0,1)*255).astype('u1')).save(P('devrik_c.webp'),quality=86,method=6,exact=True); nm=np.zeros((1024,1024,3),'u1'); nm[...]=(128,128,255); nm[640:,:640]=np.asarray(kn.resize((640,384))); Image.fromarray(nm).resize((512,512),Image.LANCZOS).save(P('devrik_n.webp'),quality=84)
# --- geometri (oyun eksenleri: x, y yukarı, z = dipten tepeye)
bpy.ops.wm.read_factory_settings(use_empty=True); G=lambda v:(v[0],-v[2],v[1]); T=11.6; C=[0,4.1,7.3,T]
yol=lambda z:(.10*math.sin(z*.55+.4)-.04,.07*math.sin(z*.4+2)); kal=lambda z:.285*(1-z/T)**.8+.022+.10*math.exp(-z*2.4)
def uv(x,y): return(x/1024,1-y/1024)
mat=bpy.data.materials.new('dv')
for k,ad in enumerate('abc'):
    z0,z1=C[k],C[k+1]; mz=(z0+z1)/2; cx,cy=yol(mz); V=[];F=[];U=[];N=[]
    def vk(p,n,t): V.append(G((p[0]-cx,p[1]-cy,p[2]-mz))); N.append(Vector(G(n)).normalized()); U.append(uv(*t)); return len(V)-1
    n=16; S=max(4,int((z1-z0)/.42)); R0=[]
    for i in range(S+1):
        z=z0+(z1-z0)*i/S; X,Y=yol(z); r=kal(z)
        for seg in((0,) if i in(0,S) else(0,1)):
            row=[]
            for j in range(n+1):
                a=j/n*math.tau; q=r*(1+.05*math.sin(a*3+z*2)+.035*math.sin(a*5-z*3.3)+(.16*math.exp(-z*2)*math.cos(a*5) if z<1.5 else 0)); d=(math.cos(a),math.sin(a),0); row.append((d,q,X,Y,z,j))
            R0.append((i,seg,row))
    # her iki halka arası ayrı kabuk karesi (atlas döşemesi: aynalı)
    for i in range(S):
        g=[]
        for e in(0,1):
            z=z0+(z1-z0)*(i+e)/S; X,Y=yol(z); r=kal(z); rw=[]
            for j in range(n+1):
                a=j/n*math.tau; f=lambda a,z:(1+.05*math.sin(a*3+z*2)+.035*math.sin(a*5-z*3.3)+(.16*math.exp(-z*2)*math.cos(a*5) if z<1.5 else 0)); q=r*f(a,z); t=(i+e)%4/4 if (i+e)%4 or e==0 else 1; t=t if (i//4)%2==0 else 1-t; rw.append(vk((X+math.cos(a)*q,Y+math.sin(a)*q,z),(math.cos(a),math.sin(a),.03),(8+624*j/n,648+368*t)))
            g.append(rw)
        for j in range(n): F.append((g[0][j],g[0][j+1],g[1][j+1],g[1][j]))
    for z,s in((z0,-1),(z1,1)):
        X,Y=yol(z); r=kal(z)*1.004; ce=vk((X,Y,z),(0,0,s),(830,834)); rg_=[]
        for j in range(n): a=j/n*math.tau; q=r*(1+.05*math.sin(a*3+z*2)+.035*math.sin(a*5-z*3.3)+(.16*math.exp(-z*2)*math.cos(a*5) if z<1.5 else 0)); rg_.append(vk((X+math.cos(a)*q,Y+math.sin(a)*q,z),(0,0,s),(830+math.cos(a)*186,834-math.sin(a)*186)))
        for j in range(n): F.append((ce,rg_[j],rg_[(j+1)%n]) if s>0 else (ce,rg_[(j+1)%n],rg_[j]))
    def cubuk(z,a,L,r,kv):   # dal odunu
        X,Y=yol(z); d=Vector((math.cos(a),math.sin(a),0)); o=Vector((X,Y,z)); pr=None; s=4
        for i in range(s+1):
            t=i/s; p=o+d*(t*L)+Vector((0,-.18*L*t*t if kv else 0,t*L*.42)); q=r*(1-.75*t); sd=d.cross(Vector((0,0,1))).normalized(); up=sd.cross(d); rw=[vk(p+(sd*math.cos(b)+up*math.sin(b))*q,sd*math.cos(b)+up*math.sin(b),(20+60*j,660+300*t)) for j,b in enumerate((0,1.57,3.14,4.71,6.28))]
            if pr: [F.append((pr[j],rw[j],rw[j+1],pr[j+1])) for j in range(4)]
            pr=rw
        return o,d
    def dal(z,a,L,w,no):
        o,d=cubuk(z,a,L*.8,.011+.010*L/2.4,1); sd=Vector((0,0,1)).cross(d).normalized(); e=Vector((0,0,1)); x0,y0=(no%2)*512,(no//2)*320; gr=[]; tl=u(-.35,.35); s=5
        yan=(e*math.cos(tl)+sd*math.sin(tl)).normalized()
        for i in range(s+1):
            t=i/s; p=o+d*(t*L)+Vector((0,-.18*L*(t*.9)**2,t*L*.36)); rw=[]
            for j,b in enumerate((-1,0,1)):
                ax=(d*(1 if b else 0)); q=p+(sd if abs(math.sin(a))>2 else yan.cross(d).normalized()*0+yan)*0; yy=yan-d*yan.dot(d); yy.normalize(); up=d.cross(yy); q=p+yy*(b*w/2)+up*(abs(b)*w*.10); nn=(q-Vector((o.x,o.y,o.z-.6)))*.5+Vector((0,.35,0)); rw.append(vk(q,nn,(x0+3+506*t,y0+160-b*156)))
            gr.append(rw)
        for i in range(s):
            for j in range(2): F.append((gr[i][j],gr[i+1][j],gr[i+1][j+1],gr[i][j+1]))
    if ad=='a':
        for i in range(9): cubuk(u(1.2,3.95),u(0,6.28),u(.12,.5),.016,0)
        for z,a in((3.3,.5),(3.7,2.4),(2.7,-.2)): dal(z,a,u(1.0,1.5),u(.8,1.0),rnd.randrange(4))
    else:
        nd_=15 if ad=='b' else 46
        for i in range(nd_):
            z=z0+.12+(z1-z0-.35)*((i+u(0,.8))/nd_); a=i*2.399+u(-.3,.3); a=a%math.tau; L=2.35*(1-((z-3.6)/8.6))**.8*u(.8,1.1)+.12
            if math.sin(a)<-.35: L*=.42            # yere gelen dallar kırık
            dal(z,a,L,L*.64+.1,rnd.randrange(4))
        for i in range(4): cubuk(u(z0+.2,z1-.6),u(0,6.28),u(.15,.4),.014,0)
    if ad=='c':
        for a in(0,2.1,4.2): 
            X,Y=yol(T); o=Vector((X,Y,T-.55)); gr=[]
            for i in range(3):
                t=i/2; rw=[]
                for b in(-1,0,1): d=Vector((math.cos(a),math.sin(a),0)); q=o+Vector((0,0,t*.95))+d*(b*.3); rw.append(vk(q,d.cross(Vector((0,0,1)))+Vector((0,.5,0)),(3+506*t,160-b*156)))
                gr.append(rw)
            for i in range(2):
                for j in range(2): F.append((gr[i][j],gr[i+1][j],gr[i+1][j+1],gr[i][j+1]))
    me=bpy.data.meshes.new('dv_'+ad); me.from_pydata(V,[],F); ob=bpy.data.objects.new('dv_'+ad,me); bpy.context.scene.collection.objects.link(ob); me.materials.append(mat); ul=me.uv_layers.new(name='UVMap'); li=np.empty(len(me.loops),'i4'); me.loops.foreach_get('vertex_index',li); ul.data.foreach_set('uv',np.array(U,'f4')[li].ravel()); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.normals_split_custom_set_from_vertices(N); print(ad,'ucgen',sum(len(p.vertices)-2 for p in me.polygons),'merkez',mz,'r',kal(z0),kal(z1))
bpy.ops.export_scene.gltf(filepath=P('devrik.glb'),export_format='GLB',export_yup=True,export_materials='NONE')
