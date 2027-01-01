# Torpido referans resmi: kabin fotoğrafına bakılarak kabaca modellenir, Cycles ile stüdyo fotoğrafı gibi çizilir, Hyper3D'ye verilir.
# python torpido_ref.py <dafar|volgrad|zilar|tatrak> <çıktı.png> [genişlik] [örnek]     x sağa (yolcu), y geriye (cam), z yukarı; metre
import bpy,bmesh,sys,math,random
from mathutils import Vector as V,Matrix as M
K,O=sys.argv[1:3];W=int(sys.argv[3]) if len(sys.argv)>3 else 1200;SP=int(sys.argv[4]) if len(sys.argv)>4 else 48
random.seed(7);bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
def mat(n,c,r=.5,m=0,tane=0,asin=0,alt=(.02,.02,.02),kir=0,im=None):
    a=bpy.data.materials.new(n);a.use_nodes=True;N=a.node_tree.nodes;L=a.node_tree.links;b=N['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m
    if im:b.inputs['Emission Color'].default_value=(*im,1);b.inputs['Emission Strength'].default_value=.8
    tc=N.new('ShaderNodeTexCoord');nz=lambda o,d:(lambda n:(setattr(n.inputs['Scale'],'default_value',o),setattr(n.inputs['Detail'],'default_value',d),L.new(tc.outputs['Object'],n.inputs['Vector']),n)[-1])(N.new('ShaderNodeTexNoise'))
    def mth(o,x,y):
        q=N.new('ShaderNodeMath');q.operation=o;q.use_clamp=True
        for i,v in enumerate((x,y)):
            if isinstance(v,(int,float)):q.inputs[i].default_value=v
            else:L.new(v,q.inputs[i])
        return q.outputs[0]
    renk=None
    if kir or asin:
        n1=nz(5,8);mx=N.new('ShaderNodeMix');mx.data_type='RGBA';mx.inputs[6].default_value=(*c,1);mx.inputs[7].default_value=(*[v*.55 for v in c],1);L.new(mth('MULTIPLY',mth('SUBTRACT',n1.outputs['Fac'],.38),2.2*max(kir,.25)),mx.inputs[0]);renk=mx.outputs[2]
    if asin:
        bv=N.new('ShaderNodeBevel');bv.samples=8;bv.inputs['Radius'].default_value=.02;g=N.new('ShaderNodeNewGeometry');d=N.new('ShaderNodeVectorMath');d.operation='DOT_PRODUCT';L.new(bv.outputs[0],d.inputs[0]);L.new(g.outputs['Normal'],d.inputs[1]);ke=mth('SUBTRACT',1,d.outputs['Value'])
        n2=nz(60,9);n3=nz(3,3);k=mth('MULTIPLY',mth('SUBTRACT',mth('ADD',mth('MULTIPLY',ke,2.2),mth('ADD',mth('MULTIPLY',n2.outputs['Fac'],asin),mth('MULTIPLY',n3.outputs['Fac'],.3))),.572),26)
        mx=N.new('ShaderNodeMix');mx.data_type='RGBA';L.new(renk,mx.inputs[6]);mx.inputs[7].default_value=(*alt,1);L.new(k,mx.inputs[0]);renk=mx.outputs[2]
    if renk:L.new(renk,b.inputs['Base Color'])
    if tane:
        v=N.new('ShaderNodeTexVoronoi');v.inputs['Scale'].default_value=420;L.new(tc.outputs['Object'],v.inputs['Vector']);bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=tane;bp.inputs['Distance'].default_value=.0006;L.new(v.outputs['Distance'],bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal'])
    if n=='cam':b.inputs['Specular IOR Level'].default_value=.15
    return a
P=dict(
 koyu=mat('koyu',(.024,.025,.027),.52,0,.5,0,kir=.4),sey=mat('sey',(.012,.0125,.014),.38),ust=mat('ust',(.022,.023,.025),.66,0,.8),gri=mat('gri',(.16,.155,.145),.55,0,.5,kir=.3),krom=mat('krom',(.7,.7,.72),.2,1),mmetal=mat('mmetal',(.42,.43,.45),.34,1),
 cam=mat('cam',(.002,.0025,.0035),.16),beyaz=mat('beyaz',(.7,.7,.68),.5),kirm=mat('kirm',(.45,.012,.01),.35),turun=mat('turun',(.75,.2,.01),.3),yesil=mat('yesil',(.05,.35,.1),.3),
 kzl=mat('kzl',(.3,.033,.016),.42,.0,0,.62,(.05,.035,.028),.9),hak=mat('hak',(.15,.155,.125),.5,.25,0,.6,(.05,.04,.03),.9),eskiM=mat('eskiM',(.05,.05,.052),.5,.1,.25,.58,(.1,.095,.085),.8),kara=mat('kara',(.003,.003,.003),.9),lcd=mat('lcd',(.1,.13,.1),.2))
B=[]
def nes(n,bm,m,bev=0,seg=3,duz=True):
    me=bpy.data.meshes.new(n);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free();o=bpy.data.objects.new(n,me);s.collection.objects.link(o);me.materials.append(P[m])
    if duz:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    if bev:
        b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=seg;b.limit_method='ANGLE';b.angle_limit=.5;b.harden_normals=True
    return o
def govde(n,kes,m,bev=.014,seg=4):
    """kes: [(x,[(y,z)...])] kesitleri boyunca gövde"""
    bm=bmesh.new();R=[[bm.verts.new((x,y,z)) for y,z in p] for x,p in kes];k=len(R[0])
    for a,b in zip(R,R[1:]):
        for i in range(k):bm.faces.new((a[i],b[i],b[(i+1)%k],a[(i+1)%k]))
    bm.faces.new(R[0]);bm.faces.new(R[-1][::-1]);o=nes(n,bm,m,bev,seg);B.append(o);return o
def isin(x,z,o=None):
    """önden bakınca (x,z) noktasındaki yüzey ve normali"""
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();e=None
    for b in B if o is None else [o]:
        m=b.matrix_world;k=m.inverted();r=b.evaluated_get(dg).ray_cast(k@V((x,-3,z)),k.to_3x3()@V((0,1,0)))
        if r[0]:
            q=m@r[1]
            if e is None or q.y<e[0].y:e=(q,(m.to_3x3()@r[2]).normalized())
    if e is None:raise SystemExit(f'yüzey yok {x} {z}')
    return e
def yer(x,z,d=0,o=None,n=None):
    p,q=isin(x,z,o);q=n or q;X=V((0,0,1)).cross(-q).normalized()*-1;X=V((1,0,0)) if X.length<.1 else X;X=-X if X.x<0 else X;Z=(-q).cross(X)*-1;Z=-Z if Z.z<0 else Z
    return M((( *[X[0],-q[0],Z[0]],p[0]+q[0]*d),(X[1],-q[1],Z[1],p[1]+q[1]*d),(X[2],-q[2],Z[2],p[2]+q[2]*d),(0,0,0,1)))   # yerel: x sağ, y içeri, z yukarı
def yk(w,h,r,n=7):
    r=min(r,w/2-1e-5,h/2-1e-5);return [(cx*(w/2-r)+r*math.cos(a),cz*(h/2-r)+r*math.sin(a)) for cx,cz,b in((1,1,0),(-1,1,1),(-1,-1,2),(1,-1,3)) for a in[(b+i/(n-1))*math.pi/2 for i in range(n)]]
def levha(T,w,h,r,a,b,m,bev=.002,n='l',u=None):
    """yuvarlak köşeli levha: a önü (eksi: dışarı), b arkası"""
    p=u or yk(w,h,r);bm=bmesh.new();A=[bm.verts.new((x,a,z)) for x,z in p];C=[bm.verts.new((x,b,z)) for x,z in p];bm.faces.new(A);bm.faces.new(C[::-1])
    for i in range(len(p)):j=(i+1)%len(p);bm.faces.new((A[i],C[i],C[j],A[j]))
    o=nes(n,bm,m,bev,2,True);o.matrix_world=T;return o
def cerceve(T,w,h,r,k,a,b,m,bev=.0015):
    p=yk(w,h,r);q=yk(w-2*k,h-2*k,max(r-k,.001));bm=bmesh.new();L=[[bm.verts.new((x,y,z)) for x,z in c] for c,y in((p,b),(p,a),(q,a),(q,b))];n=len(p)
    for i in range(3):
        for j in range(n):t=(j+1)%n;bm.faces.new((L[i][j],L[i][t],L[i+1][t],L[i+1][j]))
    o=nes('c',bm,m,bev,2);o.matrix_world=T;return o
def oyuk(T,w,h,r,d,o=None,daire=0):
    c=levha(T,w,h,r,-.05,d,'kara',0,'oy',[(w/2*math.cos(a*math.tau/40),w/2*math.sin(a*math.tau/40)) for a in range(40)] if daire else None);c.hide_render=True;c.display_type='WIRE'
    for b in B if o is None else [o]:
        q=b.modifiers.new('o','BOOLEAN');q.object=c;q.operation='DIFFERENCE';q.solver='EXACT';q.material_mode='TRANSFER'
def sil(T,r,a,b,m,x=0,z=0,r2=None,n=28,bev=.001):
    bm=bmesh.new();A=[];C=[]
    for i in range(n):t=i/n*math.tau;A.append(bm.verts.new((x+r*math.cos(t),a,z+r*math.sin(t))));C.append(bm.verts.new((x+(r2 or r)*math.cos(t),b,z+(r2 or r)*math.sin(t))))
    bm.faces.new(A);bm.faces.new(C[::-1])
    for i in range(n):j=(i+1)%n;bm.faces.new((A[i],C[i],C[j],A[j]))
    o=nes('s',bm,m,bev,2);o.matrix_world=T;return o
def simit(T,r,k,m,y=0,x=0,z=0):
    bm=bmesh.new();n,q=48,10;R=[[bm.verts.new((x+(r+k*math.cos(b))*math.cos(a),y+k*math.sin(b),z+(r+k*math.cos(b))*math.sin(a))) for b in[j/q*math.tau for j in range(q)]] for a in[i/n*math.tau for i in range(n)]]
    for i in range(n):
        for j in range(q):bm.faces.new((R[i][j],R[(i+1)%n][j],R[(i+1)%n][(j+1)%q],R[i][(j+1)%q]))
    o=nes('t',bm,m);o.matrix_world=T;return o
def boru(T,p,r,m):
    c=bpy.data.curves.new('b','CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=6;c.use_fill_caps=True;q=c.splines.new('BEZIER');q.bezier_points.add(len(p)-1)
    for a,b in zip(q.bezier_points,p):a.co=b;a.handle_left_type=a.handle_right_type='AUTO'
    c.materials.append(P[m]);o=bpy.data.objects.new('b',c);s.collection.objects.link(o);o.matrix_world=T;return o
def saat(x,z,r,hal='krom',k=.005,d=.045,o=None,n=None):
    T=yer(x,z,0,o,n);oyuk(T,2*r,2*r,0,d,o,1)
    if hal:simit(T,r+k*.3,k,hal)
def vida(x,z,r=.0055,m='mmetal'):T=yer(x,z);sil(T,r,-.003,.002,m,n=14);levha(T,r*1.4,r*.3,.0005,-.0034,-.002,'kara',0)
def tus(x,z,w=.034,h=.05,m='sey',im=None,o=None,T=None):
    T=T or yer(x,z,0,o);cerceve(T,w+.008,h+.008,.004,.004,-.004,.004,'sey');a=T@M.Rotation(.13*random.choice((-1,1)),4,'X');levha(a,w,h,.003,-.009,.004,m,.0015)
    if im:
        levha(a@M.Translation((0,0,-h*.3)),w*.42,h*.05,.0005,-.0094,-.008,im,0);q=random.randint(0,2);u=a@M.Translation((0,0,h*.14));R=u@M.Rotation(.0,4,'X')
        if q==0:cerceve(R,w*.42,w*.3,.003,.0016,-.0095,-.008,im,0);levha(R,w*.14,.0016,.0004,-.0095,-.008,im,0)
        elif q==1:simit(R,w*.17,.0008,im,-.009);levha(R,.0016,w*.3,.0004,-.0095,-.008,im,0)
        else:
            for i in(-1,0,1):levha(R@M.Translation((i*w*.02,0,i*w*.12)),w*.36,.0016,.0004,-.0095,-.008,im,0)
def cek(x,z,m='kirm',b=.03,o=None):
    T=yer(x,z,0,o);sil(T,.011,-.006,.004,'mmetal',n=6);R=T@M.Rotation(random.uniform(-.35,.35),4,'X');sil(R,.0035,-.02,0,'krom',n=10);sil(R,.0075,-b-.012,-.016,m,r2=.005,n=14,bev=.003)
def dugme(x,z,r=.016,m='sey',hal=None,o=None):
    T=yer(x,z,0,o)
    if hal:sil(T,r*1.35,-.004,.003,hal)
    sil(T,r,-.022,.003,m,r2=r*1.12,bev=.003);levha(T,r*.18,r*.9,.0005,-.0226,-.02,'beyaz',0)
def lamba(x,z,r,m):T=yer(x,z);sil(T,r*1.3,-.004,.003,'mmetal');sil(T,r*.8,-.014,0,m,r2=r,bev=.004)
def izgara(x,z,w,h,hal='sey',k=.01,n=5,dik=0,T=None):
    T=T or yer(x,z);oyuk(T,w,h,.008,.05);cerceve(T,w+2*k,h+2*k,.012,k,-.006,.006,hal)
    for i in range(n):
        R=T@M.Translation(((i+.5)/n*w-w/2,.006,0) if dik else (0,.006,(i+.5)/n*h-h/2))@M.Rotation(.45,4,'Z' if dik else 'X');levha(R,*((.004,h) if dik else (w,.004)),.001,-.008,.012,'sey',0)
    for i in range(3):levha(T@M.Translation((0,.022,(i-1)*h/3) if dik else ((i-1)*w/3,.022,0)),*((w,.003) if dik else (.003,h)),.0005,0,.004,'sey',0)
    levha(T@M.Translation((0,-.004,0)),.02,.014,.004,-.008,.004,'sey',.002)
def teyp(x,z,w=.19,h=.06,m='sey'):
    T=yer(x,z);levha(T,w,h,.006,-.008,.01,m,.002);levha(T@M.Translation((0,0,h*.14)),w*.5,h*.34,.002,-.0088,-.006,'lcd',0)
    for i in(-1,1):sil(T,.012,-.024,0,'sey',x=i*w*.41,z=h*.06,bev=.003)
    for i in range(6):levha(T@M.Translation(((i-2.5)*w*.1,0,-h*.3)),w*.085,h*.2,.0015,-.012,0,'koyu',.001)
def dikis(p,r=.0022,m='kara'):
    """gövde üstünde derz çizgisi: (x,z) noktaları"""
    q=[isin(x,z)[0] for x,z in p];boru(M.Identity(4),q,r,m)
def kutu(x,z,w,h,r,m,d=.012,o=None,bev=.006,T=None):T=T or yer(x,z,0,o);o2=levha(T,w,h,r,-d,.03,m,bev,'k');B.append(o2);return o2
def ara(a,b,t):return [(p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t) for p,q in zip(a,b)]
def yum(D,n=8):
    """kesitler arası yumuşak geçiş"""
    R=[]
    for (x,p),(y,q) in zip(D,D[1:]):
        for i in range(n):t=i/n;R.append((x+(y-x)*t,ara(p,q,t*t*(3-2*t))))
    return R+[D[-1]]
def direk(x,z,T=None):   # direksiyon kolonu boşluğu
    T=M(((1,0,0,x),(0,1,0,-.25),(0,0,1,z),(0,0,0,1)));oyuk(T,.2,.24,.05,.33);oyuk(T,.2,.24,.05,.33)
exec(open(__file__.rsplit('/',1)[0]+'/torpido_ref_tir.py').read())
for o in s.objects:
    if o.type=='MESH' and not o.hide_render:q=o.modifiers.new('n','WEIGHTED_NORMAL');q.keep_sharp=True;q.weight=80
# --- stüdyo
w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.85,.87,.9,1);w.node_tree.nodes['Background'].inputs[1].default_value=.5
def isik(p,h,e,b):l=bpy.data.objects.new('l',bpy.data.lights.new('l','AREA'));l.data.energy=e;l.data.size=b;l.location=p;l.rotation_euler=(V(h)-V(p)).to_track_quat('-Z','Y').to_euler();s.collection.objects.link(l)
isik((-1.6,-2.2,2.4),(0,0,0),70,1.6);isik((2,-1.8,1.6),(0,0,0),38,1.4);isik((0,-.2,2.6),(0,0,0),30,2.2)
H=globals().get('BOY',.78);c=bpy.data.objects.new('c',bpy.data.cameras.new('c'));s.collection.objects.link(c);s.camera=c;c.data.lens=95;h=V((0,0,globals().get('ORTA',.0)));d=V((0,-1,.26)).normalized();c.location=h+d*6.6;c.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
s.render.engine='CYCLES';s.cycles.samples=SP;s.cycles.use_denoising=True;s.render.film_transparent=True;s.render.resolution_x=W;s.render.resolution_y=int(W*H/2.45);s.view_settings.view_transform='Standard';s.render.image_settings.file_format='PNG';s.render.filepath=O+'_.png';bpy.ops.render.render(write_still=True)
from PIL import Image
i=Image.open(O+'_.png').convert('RGBA');z=Image.new('RGBA',i.size,(238,238,238,255));z.alpha_composite(i);z.convert('RGB').save(O);print('tamam',O,i.size)
