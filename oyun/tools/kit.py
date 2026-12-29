# Blender modelleme kiti. Oyun koordinatı: x=sol, y=yukarı, z=ileri (metre)
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, Quaternion, noise
from mathutils.bvhtree import BVHTree
def lin(c): return c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4
def hexc(h): return tuple(lin(int(h[i:i+2],16)/255) for i in (0,2,4))
# ad: (renk, pürüz, metal, doku katmanı, bayrak)
F=dict(none=0,paint=1,head=2,brake=3,sigL=4,sigR=5,rev=6,dash=7,beacon=8,win=9)
M=dict(
 paint=('ffffff',.32,.15,0,'paint'), white=('e4e4de',.4,.05,0,0), black=('17181a',.55,.1,0,0),
 plastic=('26282b',.72,0,0,0), frame=('2a2c30',.6,.6,0,0), steel=('8b9096',.42,.9,0,0),
 chrome=('d8dce0',.14,1,0,0), dark=('0c0d0e',.9,0,0,0), rubber=('191a1b',.92,0,0,0),
 rim=('b9bdc2',.35,.85,0,0), yellow=('e7a516',.42,.1,0,0), orange=('dd5a12',.45,.1,0,0), red=('b3231c',.45,.1,0,0),
 seat=('3a3f49',.9,0,0,0), trim=('6b6558',.8,0,0,0), rug=('7a1f24',.95,0,0,0),
 head=('fff6dc',.15,.1,0,'head'), brake=('8e0f0c',.2,0,0,'brake'), sigL=('e07b10',.2,0,0,'sigL'), sigR=('e07b10',.2,0,0,'sigR'),
 rev=('dcdcdc',.2,0,0,'rev'), dash=('0a2a22',.3,0,0,'dash'), beacon=('f08a00',.2,0,0,'beacon'), reflect=('d9dcd2',.25,.3,0,0),
 wood=('a77f52',.85,0,8,0), wood2=('7d5c3b',.88,0,8,0), woodraw=('cda878',.85,0,8,0), bark=('5a4636',.95,0,12,0), endgrain=('d3ae7d',.9,0,0,0),
 card=('a9824f',.9,0,0,0), card2=('98713f',.9,0,0,0), film=('cfd6d8',.25,0,0,0), sack=('c9c3b2',.95,0,0,0), sack2=('b7b1a2',.95,0,0,0), brick=('9b4a30',.95,0,0,0),
 corr=('9aa6ac',.55,.5,7,0), corrR=('8d3b2c',.6,.4,7,0), corrB=('3f6c86',.55,.4,7,0), corrG=('5d7a58',.6,.4,7,0), rust=('7d4a2c',.85,.4,7,0),
 plaster=('dcd3c0',.92,0,9,0), plasterW=('e9e7df',.92,0,9,0), plasterY=('d9bd86',.92,0,9,0), plasterB=('a9bfc4',.92,0,9,0), plasterP=('cf9f86',.92,0,9,0),
 tile=('a34d32',.85,0,10,0), conc=('9d9c96',.92,0,11,0), concD=('75756f',.94,0,11,0), rock=('8b867c',.95,0,3,0), gravel=('9d968a',.95,0,4,0), lead=('6e7a7c',.5,.6,0,0),
 winglass=('26323a',.12,.2,0,'win'), glass=('9fb4b8',.05,0,0,0), signB=('1c4c9a',.5,0,0,0), signG=('17683a',.5,0,0,0),
 vest=('e8d21c',.85,0,0,0), vestS=('d6dad8',.3,.2,0,0), shirt=('2f4460',.92,0,0,0), jeans=('2b3547',.95,0,0,0), boot=('3a2a1d',.8,0,0,0), sole=('151414',.9,0,0,0),
 skin=('c58d68',.6,0,0,0), hair=('1d1511',.8,0,0,0), cap=('9c1f1b',.85,0,0,0), eye=('f0ede6',.3,0,0,0),
)
MN=list(M)

class Part:
    def __init__(s,name,loc=(0,0,0),parent=None):
        s.name,s.loc,s.parent=name,Vector(loc),parent
        s.v=[];s.f=[];s.m=[];s.xf=Matrix.Identity(4);s.jit={}
    def add(s,verts,faces,mat):
        o=len(s.v); s.v+=[s.xf@Vector(p) for p in verts]
        k=MN.index(mat); s.f+=[[i+o for i in f] for f in faces]; s.m+=[k]*len(faces); return s
    def bm(s,b,mat):
        b.verts.ensure_lookup_table(); b.verts.index_update()
        s.add([v.co.copy() for v in b.verts],[[v.index for v in f.verts] for f in b.faces],mat); b.free(); return s
    def box(s,c,d,mat,bev=.012,rot=None,sub=0):
        b=bmesh.new(); bmesh.ops.create_cube(b,size=1)
        for v in b.verts: v.co=Vector((v.co.x*d[0],v.co.y*d[1],v.co.z*d[2]))
        bev=min(bev,min(d)*.45)
        if bev>0: bmesh.ops.bevel(b,geom=b.edges[:],offset=bev,segments=1,affect='EDGES',profile=.5)
        if sub: bmesh.ops.subdivide_edges(b,edges=[e for e in b.edges if e.calc_length()>sub],cuts=2,use_grid_fill=True)
        m=Matrix.Translation(c)
        if rot: m=m@Matrix.Rotation(rot[2],4,'Z')@Matrix.Rotation(rot[1],4,'Y')@Matrix.Rotation(rot[0],4,'X')
        b.transform(m); return s.bm(b,mat)
    def rod(s,a,b_,r,mat,seg=10,r2=None,cap=True):
        a,b_=Vector(a),Vector(b_); d=b_-a; q=Vector((0,0,1)).rotation_difference(d.normalized())
        r2=r if r2 is None else r2; vs=[];fs=[]
        for k,(p,rr) in enumerate(((a,r),(b_,r2))):
            for i in range(seg):
                t=i/seg*math.tau; vs.append(p+q@Vector((math.cos(t)*rr,math.sin(t)*rr,0)))
        fs=[[i,(i+1)%seg,(i+1)%seg+seg,i+seg] for i in range(seg)]
        if cap: fs+=[list(range(seg))[::-1],list(range(seg,2*seg))]
        return s.add(vs,fs,mat)
    def lathe(s,prof,mat,seg=24,axis='x',c=(0,0,0),auto=True):
        # prof: (eksen, yarıçap) listesi
        if auto:              # yüzeyler hep dışa baksın: süpürülen hacmin işaretine göre sırala
            V=sum((p[1]**2+p[1]*q[1]+q[1]**2)*(q[0]-p[0]) for p,q in zip(prof,prof[1:]))
            if V>0: prof=prof[::-1]
        vs=[];fs=[];n=len(prof)
        for i in range(seg):
            t=i/seg*math.tau
            for a,r in prof:
                p=(a,math.cos(t)*r,math.sin(t)*r) if axis=='x' else (math.sin(t)*r,a,math.cos(t)*r) if axis=='y' else (math.cos(t)*r,math.sin(t)*r,a)
                vs.append(Vector(p)+Vector(c))
        for i in range(seg):
            j=(i+1)%seg
            for k in range(n-1): fs.append([i*n+k,i*n+k+1,j*n+k+1,j*n+k])
        return s.add(vs,fs,mat)
    def prism(s,prof,x0,x1,mat,bev=0.0,seg=1):
        # prof: (z,y) kesit, x boyunca uzatılır
        n=len(prof); b=bmesh.new()
        A=[b.verts.new((x0,y,z)) for z,y in prof]; B=[b.verts.new((x1,y,z)) for z,y in prof]
        b.faces.new(A); b.faces.new(B[::-1])
        for i in range(n): b.faces.new([A[i],B[i],B[(i+1)%n],A[(i+1)%n]])
        bmesh.ops.recalc_face_normals(b,faces=b.faces)
        if bev: bmesh.ops.bevel(b,geom=b.edges[:],offset=bev,segments=2 if seg>1 else 1,affect='EDGES',profile=.5)
        for i in range(1,seg): bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],plane_co=(x0+(x1-x0)*i/seg,0,0),plane_no=(1,0,0))
        return s.bm(b,mat)
    def quad(s,p,mat): return s.add(p,[[0,1,2,3]],mat)
    def slab(s,p,t,mat):
        # 4 köşeli panel, t kalınlık
        p=[Vector(q) for q in p]; n=(p[1]-p[0]).cross(p[2]-p[0]).normalized()*t
        b=bmesh.new(); A=[b.verts.new(q) for q in p]; B=[b.verts.new(q-n) for q in p]
        b.faces.new(A); b.faces.new(B[::-1])
        for i in range(4): b.faces.new([A[i],B[i],B[(i+1)%4],A[(i+1)%4]])
        bmesh.ops.recalc_face_normals(b,faces=b.faces); return s.bm(b,mat)
    def rockify(s,r,sc,seed,mat,sub=3,amp=.45,flat=.0):
        # ikosfer + prosedürel gürültü displacement
        b=bmesh.new(); bmesh.ops.create_icosphere(b,subdivisions=sub,radius=1); o=Vector((seed*7.3,seed*3.1,seed*1.7))
        for v in b.verts:
            n=v.co.normalized(); d=noise.multi_fractal(n*1.1+o,1.0,2.0,4)*amp*.5+abs(noise.noise(n*2.3+o))*amp*.8
            q=n*(1-amp*.4+d); q.y=max(q.y,-.55)
            v.co=Vector((q.x*sc[0],q.y*sc[1],q.z*sc[2]))*r
        return s.bm(b,mat)
def G(v): return Vector((v[0],-v[2],v[1]))
def ao(parts,world,ground=True,rays=40,dist=1.1,floor=.42):
    vs=[];fs=[]
    for p in parts:
        o=len(vs); w=world[p.name]; vs+=[w+v for v in p.v]; fs+=[[i+o for i in f] for f in p.f]
    if ground: o=len(vs); vs+=[Vector(q) for q in((-30,-.02,-30),(-30,-.02,30),(30,-.02,30),(30,-.02,-30))]; fs.append([o,o+1,o+2,o+3])
    t=BVHTree.FromPolygons(vs,fs); rnd=random.Random(3); dirs=[]
    while len(dirs)<rays:
        d=Vector((rnd.uniform(-1,1),rnd.uniform(-1,1),rnd.uniform(-1,1)))
        if .1<d.length<1: dirs.append(d.normalized())
    out={}
    for p in parts:
        w=world[p.name]; N=[Vector() for _ in p.v]
        for f in p.f:
            n=(p.v[f[1]]-p.v[f[0]]).cross(p.v[f[2]]-p.v[f[0]])
            if n.length>1e-12:
                n.normalize()
                for i in f: N[i]+=n
        r=[]
        for v,n in zip(p.v,N):
            n=n.normalized() if n.length>1e-6 else Vector((0,1,0)); o=w+v+n*.02; hit=0;tot=0
            for d in dirs:
                c=d.dot(n)
                if c<.08: continue
                tot+=c; h=t.ray_cast(o,d,dist)
                if h[0] is not None: hit+=c*(1-h[3]/dist)
            r.append(floor+(1-floor)*(1-hit/max(tot,1e-6))**1.25)
        out[p.name]=r
    return out
def build(parts,do_ao=True,ground=True,smooth=35,extra=None):
    by={p.name:p for p in parts}; world={}
    def W(p): return p.loc+(W(by[p.parent]) if p.parent else Vector())
    for p in parts: world[p.name]=W(p)
    A=ao([p for p in parts if not p.name.endswith('_glass')],world,ground) if do_ao else {}
    objs={}; mat=bpy.data.materials.get('uber') or bpy.data.materials.new('uber')
    for p in parts:
        me=bpy.data.meshes.new(p.name); me.from_pydata([G(v) for v in p.v],[],p.f)
        ob=bpy.data.objects.new(p.name,me); bpy.context.scene.collection.objects.link(ob); objs[p.name]=ob
        ob.location=G(p.loc)
        if p.parent: ob.parent=objs[p.parent]
        me.materials.append(mat)
        if p.v:
            col=me.color_attributes.new('Col','FLOAT_COLOR','CORNER'); u=me.uv_layers.new(name='UVMap'); u2=me.uv_layers.new(name='UV2')
            a=A.get(p.name); cl=[];U=[];U2=[]
            for f,k in zip(p.f,p.m):
                h,r,m,l,fl=M[MN[k]]; c=hexc(h); fl=F[fl] if fl else 0
                for i in f:
                    q=a[i] if a else 1
                    cl+=[c[0]*q,c[1]*q,c[2]*q,1]; U+=[r,1-m]; U2+=[l/16,1-fl/16]
            col.data.foreach_set('color',cl); u.data.foreach_set('uv',U); u2.data.foreach_set('uv',U2)
            for q in me.polygons: q.use_smooth=True
            me.set_sharp_from_angle(angle=math.radians(smooth)); me.update()
    return objs
def reset(): bpy.ops.wm.read_factory_settings(use_empty=True)
def export(path,anim=False):
    bpy.ops.export_scene.gltf(filepath=path,export_format='GLB',export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_active_vertex_color_when_no_material=True,
      export_animations=anim,export_animation_mode='ACTIONS' if anim else 'ACTIVE_ACTIONS',export_materials='EXPORT',export_yup=True,export_skins=True)
    t=sum(len(p.vertices)-2 for o in bpy.data.objects if o.type=='MESH' for p in o.data.polygons)
    print('OK',path,'ucgen',t)
