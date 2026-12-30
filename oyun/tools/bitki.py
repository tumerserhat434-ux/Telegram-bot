# Yol kenarı bitki kartları: Poly Haven (CC0) ot, çiçek, ısırgan, eğrelti ve çalılardan 12 görünüş (8-11: mor yayla çiçekleri, eğrelti, mantar kısmen elde modellenmiş) -> <çıktı>/bitki{0..11}.png (512x512, alttan hizalı kare)
# kullanım: python bitki.py <doku kökü> <çıktı> [ilk] [son]; sonra: python bitki.py paket <çıktı> <assets/bitki.js>
import sys,os
if sys.argv[1]=='paket':
    from PIL import Image; import base64,io,cv2,numpy as np
    A=Image.new('RGBA',(2048,1536)); esk=Image.open(sys.argv[4]).convert('RGBA') if len(sys.argv)>4 else None
    if esk: A.paste(esk.crop((0,0,2048,1024)),(0,0))
    for k in range(12):
        if esk and not os.path.exists(f'{sys.argv[2]}/bitki{k}.png'): continue
        q=np.asarray(Image.open(f'{sys.argv[2]}/bitki{k}.png').convert('RGBA')).astype('f4'); c=q[...,:3]/255; mx,mn=c.max(-1),c.min(-1); st=(mx-mn)/np.maximum(mx,1e-4)
        if k in(8,9):   # beyaz ve pembe taç yapraklar -> yayla moru
            be=np.clip((mx-.50)/.15,0,1)*np.clip((.30-st)/.1,0,1); pe=np.clip((c[...,0]-c[...,1]-.10)/.1,0,1)*np.clip((c[...,2]-c[...,1]-.02)/.06,0,1); m=np.maximum(be,pe)[...,None]; v=np.array([.52,.30,.86] if k==8 else [.60,.32,.84]); q[...,:3]=255*(c*(1-m)+np.clip(mx,.3,1)[...,None]*v*1.12*m).clip(0,1)
        if k in(8,9): g=q[...,:3].mean(-1,keepdims=True); q[...,:3]=(g+(q[...,:3]-g)*.72)*[1.04,1,.96]
        if k==3: q[...,:3]=np.clip(q[...,:3]*[1.22,1.10,1.02],0,255)   # koyu çayır otunu komşularına yaklaştır
        x=np.abs(np.arange(512)-255.5)/256; q[...,3]*=np.clip((1-x)/.06,0,1)[None]
        A.paste(Image.fromarray(q.astype('u1')),((k%4)*512,(k//4)*512))
    a=np.asarray(A).astype('f4'); al=a[...,3:]/255; c=a[...,:3]*al; w=al.copy()         # saydam kenara rengi yay: koyu saçak olmasın
    C=c.copy(); Wt=w.copy()
    for r in(2,5,12,30):
        q=lambda x:cv2.blur(x,(2*r+1,2*r+1)).reshape(x.shape); C=C+q(c)*.02; Wt=Wt+q(w)*.02
    rgb=np.where(al>.98,a[...,:3],C/np.maximum(Wt,1e-5)); o=np.concatenate([np.clip(rgb,0,255),a[...,3:]],-1).astype('u1'); b=io.BytesIO(); Image.fromarray(o).save(b,'WEBP',quality=82,method=6,exact=True); s=base64.b64encode(b.getvalue()).decode(); open(sys.argv[3],'w').write('window.BITKI="data:image/webp;base64,'+s+'";\n'); print(len(s)//1024,'KB'); sys.exit()
import bpy,math,random
A,O=sys.argv[1:3]; k0=int(sys.argv[3]) if len(sys.argv)>3 else 0; k1=int(sys.argv[4]) if len(sys.argv)>4 else 12; os.makedirs(O,exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; src={}
# [tür, adet, ölçek, en, derinlik, yerden]  (en: karenin yarısına oranı; kare 1 birim)
G1,G2='grass_medium_01','grass_medium_02'
K=[
 [(G2,20,1.15,.84,.1),('dandelion_01',5,1.9,.7,.12),('flower_empodium',9,1.7,.8,.1)],
 [(G2,16,1.0,.84,.1),('flower_ursinia',9,1.7,.8,.12),('celandine_01',8,1.6,.8,.12)],
 [(G2,14,1.1,.84,.1),('flower_heliophila',5,1.05,.7,.1),('periwinkle_plant',6,1.1,.75,.1)],
 [(G1,30,2.7,.50,.14),(G2,22,1.7,.72,.12)],
 [('nettle_plant',34,3.5,.72,.2),(G2,9,.9,.8,.1)],
 [('fern_02',6,.86,.34,.15),(G2,6,.6,.8,.1)],
 [('shrub_02',9,.40,.42,.16),(G2,12,.42,.84,.1),('shrub_03',5,.75,.7,.1)],
 [('shrub_03',30,1.75,.72,.2),(G2,9,.5,.84,.1)],
 [(G2,18,1.05,.84,.1),('lupin',13,1.,.74,.14),('flower_heliophila',3,.95,.7,.1)],
 [(G2,16,.95,.84,.1),('periwinkle_plant',12,1.15,.8,.12),('flower_heliophila',5,.95,.72,.1),('flower_empodium',3,1.4,.7,.1)],
 [('egrelti',6,.86,.34,.14),(G2,4,.5,.8,.1)],
 [('mantar',9,1.,.62,.16),(G2,7,.5,.84,.1),('moss_01',7,1.6,.6,.12)]]
AL=dict(shrub_02=('_a','_c'),nettle_plant=('tall',),flower_heliophila=('medium','small'),fern_02=('_b','_c','_a'),dandelion_01=('_a','_c'),flower_empodium=('_a','_b','_c','_d'))
def mal(ad,c,c2=None):
    m=bpy.data.materials.new(ad); m.use_nodes=True; t=m.node_tree.nodes; L=m.node_tree.links; t.clear(); o=t.new('ShaderNodeOutputMaterial'); d=t.new('ShaderNodeBsdfDiffuse'); e=t.new('ShaderNodeEmission'); e.inputs[1].default_value=.35; a=t.new('ShaderNodeAddShader'); r=t.new('ShaderNodeValToRGB'); n=t.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=38; r.color_ramp.elements[0].position=.35; r.color_ramp.elements[1].position=.65; r.color_ramp.elements[0].color=(*c,1); r.color_ramp.elements[1].color=(*(c2 or c),1); L.new(n.outputs[0],r.inputs[0]); L.new(r.outputs[0],d.inputs[0]); L.new(r.outputs[0],e.inputs[0]); L.new(d.outputs[0],a.inputs[0]); L.new(e.outputs[0],a.inputs[1]); L.new(a.outputs[0],o.inputs[0]); return m
def orgu(ad,V,F,mi,ms):
    me=bpy.data.meshes.new(ad); me.from_pydata(V,[],F); [me.materials.append(m) for m in ms]; [setattr(p,'material_index',i) for p,i in zip(me.polygons,mi)]; o=bpy.data.objects.new(ad,me); s.collection.objects.link(o); return o
def don(V,F,mi,P,m,n=7):   # P: [z,yarıçap] döndürülmüş yüzey
    b=len(V); 
    for z,r in P: V+=[(r*math.cos(i*6.2832/n),r*math.sin(i*6.2832/n),z) for i in range(n)]
    for j in range(len(P)-1): F+=[(b+j*n+i,b+j*n+(i+1)%n,b+(j+1)*n+(i+1)%n,b+(j+1)*n+i) for i in range(n)]; mi+=[m]*n
def elde(n):
    R=random.Random(n); L=[]
    if n=='lupin':   # mor başaklı yayla çiçeği (acı bakla / yüksük otu görünümünde)
        ms=[mal('sap',(.10,.17,.045)),mal('yp',(.09,.19,.05),(.14,.26,.07)),mal('mor',(.24,.10,.50),(.42,.22,.72)),mal('mor2',(.50,.32,.74),(.66,.50,.84)),mal('tom',(.20,.22,.16),(.26,.16,.34))]
        for q in range(4):
            V,F,mi=[],[],[]; H=R.uniform(.40,.60); don(V,F,mi,[(0,.0050),(H*.6,.0042),(H,.002)],0,5); N=17
            for i in range(N):
                f=i/(N-1); z=H*(.42+.58*f); k=R.randint(6,8); r=.026*(1-f*.72)*(1 if i else .8)
                for j in range(k):
                    a=j/k*6.283+i*.7+R.uniform(-.2,.2); c,sn=math.cos(a),math.sin(a); u=r*R.uniform(.85,1.2); w=u*.42; b=len(V); y=z+R.uniform(-.004,.004); m=4 if f>.88 else 3 if R.random()<.3 else 2
                    V+=[(c*.004,sn*.004,y),(c*u*.6-sn*w,sn*u*.6+c*w,y+.010*(1-f*.5)),(c*u*1.15,sn*u*1.15,y+.002-.006*(1-f)),(c*u*.6+sn*w,sn*u*.6-c*w,y+.010*(1-f*.5)),(c*u*.7,sn*u*.7,y-.010*(1-f*.5))]; F+=[(b,b+1,b+2),(b,b+2,b+3),(b+1,b+4,b+2),(b+3,b+2,b+4)]; mi+=[m]*4
            for i in range(9):   # el ayası yapraklar
                z=H*R.uniform(.08,.45); a=R.uniform(0,6.28); l=R.uniform(.05,.10); cx,cy,cz=math.cos(a)*l,math.sin(a)*l,z+l*.5; b=len(V); V+=[(0,0,z),(cx,cy,cz),(cx+.002,cy,cz)]; F+=[(b,b+1,b+2)]; mi+=[0]
                for j in range(7):
                    t=a+(j-3)*.72; e=R.uniform(.035,.055); c,sn=math.cos(t),math.sin(t); b=len(V); V+=[(cx,cy,cz),(cx+c*e*.55-sn*e*.17,cy+sn*e*.55+c*e*.17,cz+.004),(cx+c*e,cy+sn*e,cz-.008),(cx+c*e*.55+sn*e*.17,cy+sn*e*.55-c*e*.17,cz+.004)]; F+=[(b,b+1,b+2),(b,b+2,b+3)]; mi+=[1]*2
            L.append(orgu(n+str(q),V,F,mi,ms))
    elif n=='egrelti':   # iki kat tüysü gerçek eğrelti
        ms=[mal('esap',(.16,.13,.04)),mal('eyp',(.050,.13,.022),(.11,.21,.045)),mal('eyp2',(.12,.20,.04),(.20,.24,.06))]
        for q in range(3):
            V,F,mi=[],[],[]
            for i in range(13):
                a=i*2.4+R.uniform(-.3,.3); Lf=R.uniform(.38,.62); ei=R.uniform(.35,.95); c,sn=math.cos(a),math.sin(a); m=2 if R.random()<.25 else 1; N=26
                def nokta(f): return (Lf*(math.sin(ei)*f+.30*f*f),Lf*(math.cos(ei)*f*1.15-.62*f*f*math.sin(ei)-.12*f*f*f))
                for j in range(N):
                    f=j/N; x,z=nokta(f); x1,z1=nokta((j+1)/N); b=len(V); V+=[(c*x-sn*.002,sn*x+c*.002,z),(c*x+sn*.002,sn*x-c*.002,z),(c*x1,sn*x1,z1)]; F+=[(b,b+1,b+2)]; mi+=[0]
                    if f<.16: continue
                    pl=Lf*.34*math.sin(min(1,(f-.10)*1.5+.25)*3.1416*.5+0)*(1-f)**.75+.004
                    for y in(1,-1):
                        dx,dz=x1-x,z1-z; dl=math.hypot(dx,dz); dx/=dl; dz/=dl; M=6
                        for t in range(M):   # yaprakçık: dişli lobler
                            g0=t/M; g1=(t+.9)/M; wd=Lf*.030*(1-g0)**.6+.0015
                            def pt(g,o): s_=y*pl*g; al=pl*g*.38+o; return (c*(x+dx*al)-sn*s_,sn*(x+dx*al)+c*s_,z+dz*al-abs(s_)*.22)
                            b=len(V); V+=[pt(g0,-wd*.45),pt(g0,wd*.45),pt((g0+g1)/2+.05,wd),pt(g1,0),pt((g0+g1)/2+.05,-wd)]; F+=[(b,b+1,b+2,b+3,b+4)]; mi+=[m]
            L.append(orgu(n+str(q),V,F,mi,ms))
    elif n=='mantar':
        ms=[mal('msap',(.62,.55,.42),(.48,.40,.28)),mal('mk',(.20,.095,.040),(.32,.17,.075)),mal('malt',(.62,.52,.30)),mal('mt',(.62,.33,.05),(.70,.42,.09))]
        for q in range(4):
            V,F,mi=[],[],[]; H=R.uniform(.07,.13); r=H*R.uniform(.42,.62); sar=q==3; e=H*.16; don(V,F,mi,[(0,e*1.5),(H*.25,e*1.35),(H*.8,e)],0,10); k=3 if sar else 1
            don(V,F,mi,[(H*.80,e),(H*.79,r*.92),(H*.83,r)],2,18); don(V,F,mi,[(H*.83,r),(H*.93,r*.93),(H*1.04,r*.72),(H*1.11,r*.40),(H*(1.02 if sar else 1.13),r*.02)],k,18); o=orgu(n+str(q),V,F,mi,ms); [setattr(p,'use_smooth',True) for p in o.data.polygons]; L.append(o)
    return L
ELD={'lupin','egrelti','mantar'}
for n in sorted({t[0] for q in K[k0:k1] for t in q}):
    if n in ELD: src[n]=elde(n); continue
    b=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{A}/{n}/1k/{n}_1k.gltf'); L=[o for o in bpy.data.objects if o not in b and o.type=='MESH']
    if n.startswith('grass'): L=[o for o in L if 'tall' not in o.name and 'tiny' not in o.name]
    elif n in AL: L=[o for o in L if any(w in o.name for w in AL[n])]
    src[n]=L
for m in bpy.data.materials:
    if not m.node_tree or not any(q.type=='BSDF_PRINCIPLED' for q in m.node_tree.nodes): continue
    t=m.node_tree.nodes; L=m.node_tree.links; b=next((q for q in t if q.type=='BSDF_PRINCIPLED'),None)
    if not b or not b.inputs['Base Color'].links: continue
    c=b.inputs['Base Color'].links[0].from_socket; o=next(q for q in t if q.type=='OUTPUT_MATERIAL'); d=t.new('ShaderNodeBsdfDiffuse'); e=t.new('ShaderNodeEmission'); e.inputs[1].default_value=.4; a=t.new('ShaderNodeAddShader'); L.new(c,d.inputs[0]); L.new(c,e.inputs[0]); L.new(d.outputs[0],a.inputs[0]); L.new(e.outputs[0],a.inputs[1])
    sp=t.new('ShaderNodeSeparateColor'); L.new(c,sp.inputs[0]); mt=t.new('ShaderNodeMath'); mt.operation='GREATER_THAN'; mt.inputs[1].default_value=.008; L.new(sp.outputs[1],mt.inputs[0]); tr=t.new('ShaderNodeBsdfTransparent'); mx=t.new('ShaderNodeMixShader'); L.new(mt.outputs[0],mx.inputs[0]); L.new(tr.outputs[0],mx.inputs[1]); L.new(a.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],o.inputs[0])
s.render.engine='CYCLES'; s.cycles.samples=20; s.cycles.transparent_max_bounces=32; s.render.film_transparent=True; s.view_settings.view_transform='Standard'; s.world=bpy.data.worlds.new('w'); s.world.use_nodes=True; w=s.world.node_tree.nodes['Background']; w.inputs[0].default_value=(1,1,1,1)
for o in list(bpy.data.objects): o.hide_render=True
c=bpy.data.cameras.new('c'); c.type='ORTHO'; co=bpy.data.objects.new('c',c); s.collection.objects.link(co); s.camera=co; co.rotation_euler=(math.pi/2,0,0); c.ortho_scale=1; co.location=(0,-5,.49); s.render.resolution_x=s.render.resolution_y=512
for k in range(k0,k1):
    R=random.Random(5+k); T=[]
    for n,ad,sc,en,de in K[k]:
        for i in range(ad):
            g=src[n][i%len(src[n])] if len(src[n])<4 else R.choice(src[n]); o=g.copy(); o.hide_render=False; s.collection.objects.link(o); x=((i+.5)/ad*2-1) if n[0]=='g' else R.uniform(-1,1); o.location=(x*en*.5,R.uniform(-de,de),0); o.rotation_mode='XYZ'; o.rotation_euler=(R.uniform(-.08,.08),R.uniform(-.1,.1)+x*.12,R.uniform(0,6.28)); q=sc*R.uniform(.72,1.1)*(1-.28*abs(x)); o.scale=(q,q,q); T.append(o)
    s.render.filepath=os.path.abspath(f'{O}/bitki{k}.png'); bpy.ops.render.render(write_still=True)
    for o in T: bpy.data.objects.remove(o)
