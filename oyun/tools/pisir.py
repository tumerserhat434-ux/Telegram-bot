# Ayrıntılı, dokusu pişirilmiş modeller için ortak kit (dorse.py kullanır). Koordinat: x=sol, y=yukarı, z=ileri
import bpy,bmesh,math
from mathutils import Vector,Matrix,Euler
import mapbox_earcut as ear, numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
G=lambda v:Vector((v[0],-v[2],v[1])); lerp=lambda a,b,t:a+(b-a)*t; I4=Matrix.Identity(4)
lin=lambda h:tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in(int(h[i:i+2],16)/255 for i in(0,2,4)))+(1,)
MT={}; OB=[]
def fr(c,rot=(0,0,0)): return Matrix.Translation(Vector(c))@Euler(rot,'YXZ').to_matrix().to_4x4()
def mk(vs,fs,m,smooth=True,w=1,g='ana',mi=None,ang=35,asim=False):
    me=bpy.data.meshes.new('p'); me.from_pydata([G(v) for v in vs],[],fs); o=bpy.data.objects.new('p',me); sc.collection.objects.link(o)
    for q in(m if isinstance(m,(list,tuple)) else [m]): me.materials.append(MT[q])
    if mi: me.polygons.foreach_set('material_index',mi)
    b=bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-5); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(me); b.free()
    for p in me.polygons: p.use_smooth=smooth
    if smooth: me.set_sharp_from_angle(angle=math.radians(ang))
    o['w']=w; o['g']=g; o['asim']=int(asim); OB.append(o); return o
def rbox(c,d,r,m,rot=(0,0,0),seg=2,F=None,**k):
    b=bmesh.new(); bmesh.ops.create_cube(b,size=1)
    for v in b.verts: v.co=Vector((v.co.x*d[0],v.co.y*d[1],v.co.z*d[2]))
    r=min(r,min(d)*.49)
    if r>0: bmesh.ops.bevel(b,geom=b.edges[:],offset=r,segments=seg,affect='EDGES',profile=.5)
    b.verts.index_update(); M=(F or I4)@fr(c,rot); v=[M@x.co for x in b.verts]; f=[[x.index for x in q.verts] for q in b.faces]; b.free(); return mk(v,f,m,**k)
def lathe(prof,m,F,seg=24,**k):
    vs=[];fs=[];n=len(prof)
    for i in range(seg):
        t=i/seg*math.tau
        for r,z in prof: vs.append(F@Vector((math.cos(t)*r,math.sin(t)*r,z)))
    for i in range(seg):
        j=(i+1)%seg
        for q in range(n-1): fs.append([i*n+q,j*n+q,j*n+q+1,i*n+q+1])
    return mk(vs,fs,m,**k)
def cr(P,n):
    P=[Vector(p) for p in P]; out=[]; N=len(P)-1
    for i in range(n+1):
        t=i/n*N; k=min(int(t),N-1); u=t-k; a,b,c,d=P[max(0,k-1)],P[k],P[k+1],P[min(N,k+2)]; out.append(.5*((2*b)+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3))
    return out
def tube(P,r,m,seg=8,closed=False,**k):
    P=[Vector(p) for p in P]; n=len(P); vs=[];fs=[]; up=None
    for i in range(n):
        a=P[(i-1)%n] if closed or i else P[0]; b=P[(i+1)%n] if closed or i<n-1 else P[-1]; t=(b-a).normalized()
        if up is None: up=Vector((0,1,0)) if abs(t.y)<.9 else Vector((1,0,0))
        s=t.cross(up).normalized(); up=s.cross(t).normalized()
        for j in range(seg): q=j/seg*math.tau; vs.append(P[i]+s*math.cos(q)*r+up*math.sin(q)*r)
    for i in range(n if closed else n-1):
        for j in range(seg): a=i*seg+j; b=i*seg+(j+1)%seg; c=((i+1)%n)*seg+(j+1)%seg; d=((i+1)%n)*seg+j; fs.append([a,b,c,d])
    if not closed: fs+=[list(range(seg))[::-1],[(n-1)*seg+j for j in range(seg)]]
    return mk(vs,fs,m,**k)
def levha(rings,t,m,F,**k):      # delikli sac: 2B halkalar (dış + delikler), t kalınlık; F: yerel xy düzlemi
    rs=[np.array(r,float) for r in rings]; v=np.concatenate(rs); I=ear.triangulate_float64(v,np.cumsum([len(r) for r in rs]).astype(np.uint32)).reshape(-1,3); n=len(v)
    vs=[F@Vector((a,b,z)) for z in(-t/2,t/2) for a,b in v]; fs=[[int(i) for i in q] for q in I]+[[int(i)+n for i in q[::-1]] for q in I]; o=0
    for r in rs:
        for i in range(len(r)): a=o+i;b=o+(i+1)%len(r); fs.append([a,b,b+n,a+n])
        o+=len(r)
    return mk(vs,fs,m,**k)
def daire(x,y,r,n=14): return [(x+math.cos(i/n*math.tau)*r,y+math.sin(i/n*math.tau)*r) for i in range(n)]
def ekstru(P,z0,z1,m,F=I4,kap=True,kapali=True,**k):      # 2B kesit (xy) z boyunca
    n=len(P); vs=[F@Vector((a,b,z)) for z in(z0,z1) for a,b in P]; fs=[[i,(i+1)%n,(i+1)%n+n,i+n] for i in range(n if kapali else n-1)]
    if kap and kapali:
        I=ear.triangulate_float64(np.array(P,float),np.array([n],np.uint32)).reshape(-1,3); fs+=[[int(i) for i in q] for q in I]+[[int(i)+n for i in q[::-1]] for q in I]
    return mk(vs,fs,m,**k)
def sel(L):
    bpy.ops.object.select_all(action='DESELECT')
    for o in L: o.select_set(True)
    bpy.context.view_layer.objects.active=L[0]
def uvle(L):      # her parçayı aç, dünya ölçüsüne göre ölçekle
    for o in L:
        me=o.data; sel([o]); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=.0,scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
        uv=me.uv_layers[0].data; au=0
        for p in me.polygons: q=[uv[l].uv for l in p.loop_indices]; au+=abs(sum(q[i].x*q[(i+1)%len(q)].y-q[(i+1)%len(q)].x*q[i].y for i in range(len(q))))/2
        k=math.sqrt(sum(p.area for p in me.polygons)/max(au,1e-9))*o['w']*.05
        for d in uv: d.uv=d.uv*k
def birles(L,n):
    sel(L)
    if len(L)>1: bpy.ops.object.join()
    o=bpy.context.view_layer.objects.active; o.name=n; o.data.name=n; return o
def paketle(L,m=.0011):
    sel(L); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True,margin=m,margin_method='FRACTION'); bpy.ops.object.mode_set(mode='OBJECT')
