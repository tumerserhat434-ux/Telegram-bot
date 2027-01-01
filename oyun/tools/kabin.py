# Tır kabininin içi: ayrıntılı model + Cycles ile pişmiş ışık/renk + normal haritası -> kabin.glb, kabin_c.png, kabin_n.png
# kullanım: python kabin.py <çıktı klasörü> [çözünürlük] [örnek] [stil: temel|emektar|bozkir|ayi|kuzey|kral]
# Koordinat (oyun): x=sol, y=yukarı, z=ileri; sürücü x=+.58, göz (.58,2.47,1.47), direksiyon (.58,1.97,1.92)
import bpy,bmesh,math,sys,os,random
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kabin_stil import STIL
from mathutils import Vector,Matrix,Euler,noise
O=sys.argv[1]; RES=int(sys.argv[2]) if len(sys.argv)>2 else 2048; SPP=int(sys.argv[3]) if len(sys.argv)>3 else 64
ST=sys.argv[4] if len(sys.argv)>4 else 'temel'; Q=STIL[ST]; TM=ST=='temel'
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; rnd=random.Random(5)
G=lambda v:Vector((v[0],-v[2],v[1]))
clamp=lambda x,a=0,b=1:max(a,min(b,x)); lerp=lambda a,b,t:a+(b-a)*t
def ss(a,b,x): x=clamp((x-a)/(b-a)); return x*x*(3-2*x)
# --- malzemeler
MT={}
def mat(n,c,r=.6,m=0,bump=None,c2=None,vs=30,line=None):
    if n in Q['m'] and not line: return mat(n,*Q['m'][n],line=1) if len(Q['m'][n])>5 else mat(n,*(tuple(Q['m'][n])+(.6,0,None,None,30)[len(Q['m'][n])-1:]),line=1)
    M=bpy.data.materials.new(n); M.use_nodes=True; t=M.node_tree; N=t.nodes; L=t.links; b=N['Principled BSDF']; tc=N.new('ShaderNodeTexCoord').outputs['Object']
    lin=lambda h:tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in(int(h[i:i+2],16)/255 for i in(0,2,4)))+(1,)
    b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=0; M['metal']=m; M['rough']=r
    nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=vs; nz.inputs['Detail'].default_value=6; L.new(tc,nz.inputs['Vector'])
    rp=N.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].position=.35; rp.color_ramp.elements[1].position=.68; a=lin(c); q=lin(c2) if c2 else tuple(x*1.35 for x in a[:3])+(1,); rp.color_ramp.elements[0].color=a; rp.color_ramp.elements[1].color=q; L.new(nz.outputs['Fac'],rp.inputs['Fac']); col=rp.outputs['Color']
    # toz: yukarı bakan yüzeylerde ve köşelerde
    ge=N.new('ShaderNodeNewGeometry'); sp=N.new('ShaderNodeSeparateXYZ'); L.new(ge.outputs['Normal'],sp.inputs[0]); n2=N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=7; n2.inputs['Detail'].default_value=8; L.new(tc,n2.inputs['Vector'])
    k=N.new('ShaderNodeMath'); k.operation='MULTIPLY'; L.new(sp.outputs['Z'],k.inputs[0]); L.new(n2.outputs['Fac'],k.inputs[1]); mr=N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=.38; mr.inputs['From Max'].default_value=.95; mr.inputs['To Max'].default_value=Q['toz']; L.new(k.outputs[0],mr.inputs['Value'])
    mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs['B'].default_value=lin('8a7a64'); L.new(mr.outputs[0],mx.inputs['Factor']); L.new(col,mx.inputs['A']); col=mx.outputs['Result']
    # aşınma: dışbükey kenarlar açılır
    pt=N.new('ShaderNodeMapRange'); pt.inputs['From Min'].default_value=.53; pt.inputs['From Max'].default_value=.62; pt.inputs['To Max'].default_value=Q['asinma']; L.new(ge.outputs['Pointiness'],pt.inputs['Value']); m2=N.new('ShaderNodeMix'); m2.data_type='RGBA'; m2.inputs['B'].default_value=lin('b9b2a6') if m else lin('6d6a66'); L.new(pt.outputs[0],m2.inputs['Factor']); L.new(col,m2.inputs['A']); L.new(m2.outputs['Result'],b.inputs['Base Color'])
    if bump:
        kind,s,st=bump
        if kind=='deri':
            v=N.new('ShaderNodeTexVoronoi'); v.feature='DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value=s; h=v.outputs['Distance']; L.new(tc,v.inputs['Vector']); cr=N.new('ShaderNodeMapRange'); cr.inputs['From Max'].default_value=.18; L.new(h,cr.inputs['Value']); h=cr.outputs[0]
        elif kind=='kumas':
            w1=N.new('ShaderNodeTexWave'); w1.inputs['Scale'].default_value=s; w1.bands_direction='X'; w2=N.new('ShaderNodeTexWave'); w2.inputs['Scale'].default_value=s; w2.bands_direction='Z'; L.new(tc,w1.inputs['Vector']); L.new(tc,w2.inputs['Vector']); q=N.new('ShaderNodeMath'); q.operation='ADD'; L.new(w1.outputs['Fac'],q.inputs[0]); L.new(w2.outputs['Fac'],q.inputs[1]); h=q.outputs[0]
        else:
            v=N.new('ShaderNodeTexNoise'); v.inputs['Scale'].default_value=s; v.inputs['Detail'].default_value=4; L.new(tc,v.inputs['Vector']); h=v.outputs['Fac']
        B=N.new('ShaderNodeBump'); B.inputs['Strength'].default_value=st; B.inputs['Distance'].default_value=.0012; L.new(h,B.inputs['Height']); L.new(B.outputs[0],b.inputs['Normal'])
    MT[n]=M; return M
mat('ust','55565a',.62,0,('deri',117,.55)); mat('alt','988d7b',.68,0,('deri',108,.5)); mat('siyah','2b2c2f',.45,0,('g',120,.2)); mat('piyano','0b0b0c',.12,0)
mat('deri','3a3431',.5,0,('deri',85,.8),'4a433e'); mat('kumas','4a525e',.95,0,('kumas',36,.9),'5d6675',90); mat('desen','857a6e',.95,0,('kumas',36,.9),'9a8c7b',60); mat('tavan','b3aa99',.96,0,('g',168,.8),'c0b7a5',160); mat('kilim','6a1f22',.98,0,('kumas',21,1),'8a3a2c',18); mat('hali','42403d',.98,0,('g',96,1),'5a554d',120)
mat('metal','8b8d90',.32,1); mat('krom','c9ccd0',.12,1); mat('lastik','141414',.88,0,('g',64,.5)); mat('ahsap','6b3d20',.28,0,None,'a5683a',9); mat('sari','d9a21a',.4); mat('kirmizi','b3221a',.4); mat('beyaz','d9d6cc',.6); mat('kagit','e9e4d6',.9,0,None,'d8d2c0',40); mat('mavi','1746a8',.12); mat('camg','cfe4f2',.1); mat('dis','303236',.6,0,('g',120,.3)); mat('perde','40372f',.95,0,('kumas',28,.8),'57493c',30); mat('yatak','4a4f58',.95,0,('kumas',28,.8),'5b616b',50); mat('kizil','6e2a22',.95,0,('kumas',26,.8),'8b3a2c',12); mat('ikon','dfe3e6',.5); mat('led','ffffff',.5); mat('panel','7d8a7c',.42); mat('dikis','d9d6cc',.8); mat('simit','3a3431',.5,0,('deri',85,.8)); mat('simit2','3a3431',.5); mat('altin','c79a3a',.2,1); mat('yesil','2c6b35',.7); mat('dantel','e8e2d2',.95); mat('cicek','c2263a',.7)
for q in ('yesilL','0b2a12',.2),('kizilT','8f1f1a',.25),('cayR','5a1606',.1),('sandik','4d5148',.6,0,('g',150,.3)),('mavi2','3f6f86',.35),('tunc','7a5a2c',.35,1),('aynacam','6d7a84',.08,1),('puskul','c9b98a',.8),('siper','6f6b56',.9): mat(*q)
OB=[]
def mk(n,vs,fs,m,smooth=True,w=1,g='kb_ic',mi=None,ang=40):
    me=bpy.data.meshes.new(n); me.from_pydata([G(v) for v in vs],[],fs); o=bpy.data.objects.new(n,me); sc.collection.objects.link(o)
    for q in(m if isinstance(m,(list,tuple)) else [m]): me.materials.append(MT[q])
    if mi: me.polygons.foreach_set('material_index',mi)
    b=bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-5); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(me); b.free()
    for p in me.polygons: p.use_smooth=smooth
    if smooth: me.set_sharp_from_angle(angle=math.radians(ang))
    o['w']=w; o['g']=g; OB.append(o); return o
def fr(c,rot=(0,0,0)): return Matrix.Translation(Vector(c))@Euler(rot,'YXZ').to_matrix().to_4x4()      # yerel eksenler oyun düzeninde
def bm2(b,F): 
    b.verts.index_update(); return [F@v.co for v in b.verts],[[v.index for v in f.verts] for f in b.faces]
def rbox(c,d,r,m,rot=(0,0,0),seg=3,F=None,**k):
    b=bmesh.new(); bmesh.ops.create_cube(b,size=1)
    for v in b.verts: v.co=Vector((v.co.x*d[0],v.co.y*d[1],v.co.z*d[2]))
    r=min(r,min(d)*.49)
    if r>0: bmesh.ops.bevel(b,geom=b.edges[:],offset=r,segments=seg,affect='EDGES',profile=.5)
    v,f=bm2(b,(F or Matrix.Identity(4))@fr(c,rot)); b.free(); return mk('rb',v,f,m,**k)
def lathe(prof,m,F,seg=32,**k):      # prof: (yarıçap, z) yerel z ekseni çevresinde
    vs=[];fs=[];n=len(prof)
    for i in range(seg):
        t=i/seg*math.tau
        for r,z in prof: vs.append(F@Vector((math.cos(t)*r,math.sin(t)*r,z)))
    for i in range(seg):
        j=(i+1)%seg
        for q in range(n-1): fs.append([i*n+q,j*n+q,j*n+q+1,i*n+q+1])
    return mk('la',vs,fs,m,**k)
def tube(P,r,m,seg=10,closed=False,**k):
    P=[Vector(p) for p in P]; n=len(P); vs=[];fs=[]; up=None
    for i in range(n):
        a=P[(i-1)%n] if closed or i else P[0]; b=P[(i+1)%n] if closed or i<n-1 else P[-1]; t=(b-a).normalized()
        if up is None: up=Vector((0,1,0)) if abs(t.y)<.9 else Vector((1,0,0))
        s=t.cross(up).normalized(); up=s.cross(t).normalized(); R=r(i/(n-1)) if callable(r) else r
        for j in range(seg): q=j/seg*math.tau; vs.append(P[i]+s*math.cos(q)*R+up*math.sin(q)*R)
    for i in range(n if closed else n-1):
        for j in range(seg): a=i*seg+j; b=i*seg+(j+1)%seg; c=((i+1)%n)*seg+(j+1)%seg; d=((i+1)%n)*seg+j; fs.append([a,b,c,d])
    if not closed: fs+=[list(range(seg))[::-1],[(n-1)*seg+j for j in range(seg)]]
    return mk('tu',vs,fs,m,**k)
def cr(P,n):      # Catmull-Rom örnekleme
    P=[Vector(p) for p in P]; out=[]; N=len(P)-1
    for i in range(n+1):
        t=i/n*N; k=min(int(t),N-1); u=t-k; a,b,c,d=P[max(0,k-1)],P[k],P[k+1],P[min(N,k+2)]
        out.append(.5*((2*b)+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3))
    return out
def loft(xs,prof,m,cap=True,closed=True,mi=None,**k):
    R=[prof(x) for x in xs]; n=len(R[0]); vs=[(x,y,z) for x,r in zip(xs,R) for z,y in r]; fs=[]; I=[]
    for i in range(len(xs)-1):
        for j in range(n if closed else n-1): a=i*n+j; b=i*n+(j+1)%n; fs.append([a,b,b+n,a+n]); I.append(mi(xs[i],j/n) if mi else 0)
    if cap and closed: fs+=[list(range(n))[::-1],[(len(xs)-1)*n+j for j in range(n)]]; I+=[0,0]
    return mk('lo',vs,fs,m,mi=I if mi else None,**k)
def quadface(name,F,w,h,m='siyah'):      # ekran yüzeyi: UV'si tam 0..1 (dinamik tuval)
    v=[F@Vector((sx*w/2,sy*h/2,0)) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))]; return mk(name,v,[[0,1,2,3]],m,False,g=name)
# --- kabuk
XW=1.2; YF=1.16; YS=1.98; YT=3.0
rbox((0,YF-.03,1.80),(2.44,.06,2.2),.01,'hali',w=.45)
rbox((0,1.52,2.86),(2.44,.86,.05),.01,Q.get('duvar','hali'),w=.35)
for s in(1,-1): rbox((s*1.2,1.55,2.72),(.05,.86,.34),.01,'alt',w=.5); rbox((s*1.19,YF+.03,1.9),(.08,.09,1.7),.02,'siyah',w=.6)

for s in(1,-1): rbox((s*.58,YF+.008,1.95),(.62,.018,.62),.008,'lastik',w=.7); [rbox((s*.58-.27+i*.06,YF+.02,1.95),(.012,.008,.56),.003,'lastik',w=.5,seg=1) for i in range(10)]
rbox((0,YF+.1,1.45),(.5,.24,1.35),.05,'alt',w=.6); rbox((0,YF+.225,1.35),(.42,.03,.9),.012,'lastik',w=.6)       # motor tüneli
def tavan(x):
    e=(abs(x)/XW); d=.10*e**6; return [(.78,YT-.02-d),(1.2,YT-d),(1.9,YT+.005-d),(2.3,YT-.01-d),(2.5,YT-.05-d),(2.62,YT-.12-d)]
xs=[-XW+2*XW*i/30 for i in range(31)]
loft(xs,lambda x:[tuple(p) for p in(q.xy for q in cr([(a,b,0) for a,b in tavan(x)],16))],'tavan',cap=False,closed=False,w=.5)
# ön üst konsol
def kons(x):
    e=clamp(1-(abs(x)/1.12)**8); h=(.17 if Q['konsol']!='raf' else .09)*e+.02; y=YT-.03-.10*(abs(x)/XW)**6; return [tuple(q.xy) for q in cr([(2.6,y-.11,0),(2.56,y-.09-h*.45,0),(2.42,y-.05-h,0),(2.28,y-.05-h*.95,0),(2.2,y-h*.45,0),(2.17,y+.02,0),(2.4,y+.03,0),(2.6,y-.02,0)],26)]
if Q['konsol'] in('var','luks','raf'):
    loft([-1.12+2.24*i/40 for i in range(41)],kons,'alt',w=.75)
if Q['konsol'] in('var','luks'):
    for x in(-.72,-.24,.24,.72):
        lk=Q['konsol']=='luks'; rbox((x,YT-.165,2.205),(.44 if lk else .40,.10 if lk else .085,.03),.012,'ahsap' if lk else 'ust',rot=(-.38,0,0),w=.9); rbox((x,YT-.195,2.185),(.07,.014,.014),.005,'krom' if lk else 'metal',rot=(-.38,0,0),w=1)
        if lk: rbox((x,YT-.165,2.198),(.455,.114,.018),.012,'krom',rot=(-.38,0,0),w=.6)
if Q['konsol']=='yok':       # boyalı sac tavan: enine nervürler, tek lamba
    for z in(.98,1.32,1.66,2.0,2.3): rbox((0,YT-.045,z),(2.2,.035,.05),.014,'tavan',w=.6)
    lathe([(.0,.035),(.05,.032),(.062,.02),(.066,.0)],'beyaz',fr((0,YT-.05,1.82),(math.pi/2,0,0)),24,w=1); lathe([(.066,.022),(.074,.012),(.076,.0)],'krom',fr((0,YT-.05,1.82),(math.pi/2,0,0)),24,w=1); rbox((0,YT-.115,2.56),(2.1,.05,.035),.012,'tavan',w=.6)
if Q['konsol']=='panel':     # arazi: vidalı sac kutu, korumalı anahtarlar, boydan tutamak
    rbox((0,YT-.13,2.36),(1.5,.17,.30),.012,'panel',rot=(-.16,0,0),w=.9,seg=1); F=fr((0,YT-.145,2.205),(-.16,math.pi,0))
    for i in range(12):
        x=-.55+i*.1; rbox((x,.02,.004),(.07,.07,.008),.002,'siyah',F=F,seg=1,w=1.1); lathe([(.009,.0),(.009,.012),(.005,.014),(.0055,.034),(.0,.038)],'krom',F@Matrix.Translation((x,.02,.006))@Matrix.Rotation(-.5 if i%3 else .5,4,'X'),10,w=1.4); rbox((x,-.028,.003),(.045,.010,.004),.001,'ikon',F=F,seg=1,w=1.4)
        for q in(-.03,.03): rbox((x+q,.02,.014),(.004,.055,.026),.001,'kirmizi' if i in(2,7) else 'panel',F=F,seg=1,w=.8)
    for sx in(-1,1):
        for sy in(-1,1): lathe([(.0,.005),(.008,.004),(.009,0)],'metal',F@Matrix.Translation((sx*.72,sy*.065,.0)),6)
    tube(cr([(-1.0,YT-.12,2.2),(-.98,YT-.24,2.17),(-.85,YT-.27,2.15),(0,YT-.27,2.15),(.85,YT-.27,2.15),(.98,YT-.24,2.17),(1.0,YT-.12,2.2)],40),.015,'siyah',10,w=.8)
if Q['konsol']=='raf':       # sığ raf: telsiz ve iki hoparlör
    for x in(-.62,.62): F=fr((x,YT-.135,2.20),(-.45,math.pi,0)); lathe([(.062,-.004),(.066,.008),(.055,.012),(.052,.006),(.03,.0),(.0,.004)],'siyah',F,28,w=1); [rbox((0,-.045+i*.015,.010),(.10*math.sqrt(1-((-.045+i*.015)/.056)**2),.004,.004),.001,'metal',F=F,seg=1,w=.8) for i in range(7)]
    rbox((.02,YT-.165,2.27),(.24,.065,.17),.008,'siyah',w=1.1); F=fr((.02,YT-.165,2.183),(0,math.pi,0)); rbox((.03,.004,.0),(.075,.03,.003),.001,'mavi',F=F,w=1.3); [lathe([(.011,0),(.0105,.012),(.0,.013)],'krom',F@Matrix.Translation((a,-.004,0)),14,w=1.2) for a in(-.09,-.055,.095)]
for s in(1,-1):
    if 'perde' not in Q.get('ek2',()): rbox((s*.56,YT-.262,2.52),(.62,.17,.016),.007,Q.get('siper','tavan'),rot=(.95,0,0),w=.7); tube([(s*.27,YT-.215,2.44),(s*.85,YT-.215,2.44)],.006,'siyah',8)     # güneşlikler
    (rbox((s*.2,YT-.1,2.1),(.11,.02,.07),.008,'siyah',w=.8),rbox((s*.2,YT-.112,2.1),(.085,.006,.05),.003,'ikon',w=.8)) if Q['konsol']!='yok' else 0          # okuma lambası
# ön cam çerçevesi (siyah bant) + direkler
WB=lambda x:(x,YS+.035,2.80-.13*(abs(x)/XW)**3); WT=lambda x:(x,YT-.10,2.60-.11*(abs(x)/XW)**3)
def bant(a,b,k): 
    v=[];f=[]
    for i in range(31): x=-1.12+2.24*i/30; p,q=Vector(WB(x)),Vector(WT(x)); v+=[p.lerp(q,a)+Vector((0,0,.004)),p.lerp(q,b)+Vector((0,0,.004))]
    for i in range(30): f.append([i*2,i*2+1,i*2+3,i*2+2])
    mk('bant',v,f,'siyah',w=.4)
bant(-.04,.055,0); bant(.94,1.05,0)
for s in(1,-1):
    P=cr([(s*1.17,YS-.12,2.70),(s*1.155,YS+.1,2.665),(s*1.13,2.45,2.585),(s*1.1,YT-.12,2.475),(s*1.05,YT-.03,2.38)],18)
    vs=[];fs=[]
    for i,p in enumerate(P):
        for a,b in((-.062,.035),(-.05,-.03),(-.01,-.075),(.05,-.085),(.075,-.05),(.07,.03),(.0,.06)): vs.append((p.x+s*a*.95,p.y,p.z+b))
    n=7
    for i in range(len(P)-1):
        for j in range(n): a=i*n+j;b=i*n+(j+1)%n; fs.append([a,b,b+n,a+n])
    mk('adirek',vs,fs,'tavan',w=.8,ang=60)
    tube(cr([(s*1.085,2.18,2.545),(s*1.02,2.24,2.50),(s*1.0,2.42,2.455),(s*1.02,2.6,2.41),(s*1.065,2.66,2.44)],20),.014,'siyah',10,w=.9)   # tutamak
    rbox((s*1.155,2.05,1.02),(.11,1.95,.34),.04,'tavan',w=.5); rbox((s*1.09,2.62,1.05),(.02,.07,.05),.008,'siyah'); tube([(s*1.08,2.6,1.05),(s*1.05,1.9,1.0),(s*.92,1.35,1.05)],.004,'siyah',6); rbox((s*1.065,2.2,1.03),(.004,1.0,.045),.001,'siyah',rot=(0,0,s*.06),w=.6)
    rbox((s*1.15,2.94,1.75),(.09,.09,1.45),.03,'tavan',w=.5)
    # kapı içi
    def kapi(z0=1.2,z1=2.62):
        N=36 if Q['desen']!='baklava' else 80; M_=26 if Q['desen']!='baklava' else 44; vs=[];fs=[];I=[]
        for i in range(N+1):
            z=lerp(z0,z1,i/N)
            for j in range(M_+1):
                y=lerp(1.14,YS+.02,j/M_); d=0
                kol=ss(.0,.05,y-1.66)*ss(.0,.045,1.78-y)*ss(z0+.05,z0+.2,z)*ss(2.45,2.3,z); d+=Q['kol']*kol                      # kol dayama
                cep=ss(1.24,1.27,y)*ss(1.44,1.41,y)*ss(z0+.1,z0+.15,z)*ss(2.5,2.45,z); d+=.05*cep
                ust=ss(YS-.05,YS-.0,y); d+=.025*ust
                hop=clamp(1-math.hypot(z-2.36,y-1.56)/.085); d+=.012*(hop>0)
                ek=ss(1.79,1.80,y)*ss(YS-.05,YS-.06,y); d-=.006*ek
                if Q['desen']=='baklava' and ek>.9: d+=.012-.012*math.exp(-(min(abs(math.remainder((z+y)*1.0,.075)),abs(math.remainder((z-y)*1.0,.075)))/.008)**2)
                vs.append((s*(1.165-d),y,z)); 
        for i in range(N):
            for j in range(M_):
                a=i*(M_+1)+j; fs.append([a,a+1,a+M_+2,a+M_+1]); y=lerp(1.14,YS+.02,(j+.5)/M_); I.append(1 if 1.80<y<YS-.06 else 0 if y>1.78 else 2)
        mk('kapi',vs,fs,Q.get('kapi',['ust','kumas','alt']),mi=I,w=.8,ang=50)
    kapi()
    if Q['kapi_t']=='sac':       # cam kolu, kayış tutamak, vidalar
        F=fr((s*1.150,1.70,1.86),(0,-s*math.pi/2,0)); lathe([(.026,0),(.026,.01),(.014,.014),(.012,.03),(.0,.03)],'krom',F,20,w=1.2); rbox((.05,-.03,.028),(.125,.018,.010),.004,'krom',F=F,rot=(0,0,-.55),w=1.2); lathe([(.012,.03),(.015,.045),(.014,.065),(.0,.07)],'siyah',F@Matrix.Translation((.10,-.063,0)),16,w=1.2)
        tube(cr([(s*1.145,1.84,1.55),(s*1.105,1.835,1.66),(s*1.105,1.835,1.78),(s*1.145,1.84,1.9)],12),.013,'deri',8,w=1); [lathe([(.0,.004),(.007,.003),(.008,0)],'krom',fr((s*1.166,yy,zz),(0,-s*math.pi/2,0)),8) for yy in(1.2,1.92) for zz in(1.3,1.6,1.95,2.3,2.55)]
    if Q['kapi_t']=='luks':
        rbox((s*1.140,1.785,1.9),(.014,.030,1.36),.006,'ahsap',w=1.3); rbox((s*1.138,1.767,1.9),(.014,.005,1.36),.002,'krom',w=1)
    if Q['led']: rbox((s*1.137,1.803 if Q['kapi_t']=='luks' else 1.79,1.9),(.010,.005,1.34),.002,'led',g='kb_led'); rbox((s*1.09,1.247,1.8),(.02,.006,1.0),.002,'led',g='kb_led')
    F=fr((s*1.146,1.56,2.36),(0,-s*math.pi/2,0)); lathe([(.078,0),(.078,.012),(.07,.016),(.0,.017)],'siyah',F); [lathe([(r,.017),(r+.003,.021),(r+.006,.017)],'ust',F,24) for r in(.012,.026,.04,.054)]
    (rbox((s*1.08,1.80,2.2),(.05,.012,.16),.005,'siyah',w=1.2),[rbox((s*1.08,1.81,2.15+i*.045),(.03,.014,.03),.004,'ust',w=1.3) for i in range(3)]) if Q['kapi_t']!='sac' else 0
    rbox((s*1.13,1.88,2.32),(.02,.05,.13),.01,'siyah'); rbox((s*1.112,1.88,2.31),(.012,.02,.095),.005,'krom',w=1.2); rbox((s*1.1,1.72,1.75),(.05,.025,.5),.012,'deri',w=1) if Q['kapi_t']!='sac' else 0
    rbox((s*1.15,YS+.022,1.9),(.06,.03,1.4),.012,'lastik',w=.5)
    # dış aynalar
    rbox((s*1.60,2.52,2.86),(.27,.5,.12),.05,'dis',rot=(0,-s*.22,0),w=.7,g='kb_dis'); rbox((s*1.60,2.14,2.86),(.26,.2,.12),.045,'dis',rot=(0,-s*.22,0),w=.7,g='kb_dis')
    for y in(2.72,2.12): tube([(s*1.2,y,2.66),(s*1.36,y+.02,2.82),(s*1.5,y+.02,2.86)],.016,'dis',8,g='kb_dis',w=.6)
    for y,h in((2.52,.42),(2.14,.14)): quadface('kb_ayna'+('L' if s>0 else 'R')+('0' if y>2.3 else '1'),fr((s*1.6-s*math.sin(.22)*.066*0+s*.0145,y,2.86-.0645),(0,math.pi-s*.22,0)),.215,h)
# arka duvar, yatak, perde
rbox((0,2.1,.78),(2.36,1.9,.05),.01,'tavan',w=.4); rbox((0,1.62,.98),(2.2,.12,.46),.045,'yatak',w=.5); rbox((0,1.36,.98),(2.2,.42,.42),.02,'alt',w=.35)
for i in range(9): rbox((-1.0+i*.25,2.35,.815),(.235,.62,.03),.014,'yatak',w=.35)
rbox((-.72,1.73,.95),(.46,.1,.3),.045,'beyaz',w=.6); rbox((.35,1.70,.98),(.7,.05,.42),.02,'kizil',rot=(0,.05,0),w=.7)
for s in(1,-1):
    vs=[];fs=[]
    for i in range(41):
        z=.86+i/40*.30; w=.022*math.sin(i*1.35)
        for y in(1.72,2.2,2.86): vs.append((s*(1.07+w),y,z))
    for i in range(40):
        for j in range(2): a=i*3+j; fs.append([a,a+1,a+4,a+3])
    mk('perde',vs,fs,'perde',w=.5,ang=80)
# --- torpido
li=lambda P,n:[Vector(P[min(int(i/n*(len(P)-1)),len(P)-2)]).lerp(Vector(P[min(int(i/n*(len(P)-1)),len(P)-2)+1]),i/n*(len(P)-1)-min(int(i/n*(len(P)-1)),len(P)-2)) for i in range(n+1)]
def off(x): 
    if Q['dash']=='kutu': return Q['orta']*math.exp(-((x-.02)/.30)**8)
    return .10*math.exp(-((x-.02)/.25)**4) -.055*ss(-.35,-.6,x) +.09*ss(.93,1.2,x)+.05*ss(-.95,-1.2,x)
def dash(x):
    if Q['dash']=='kutu':
        o=off(x); e=.045*(abs(x)/XW)**4; al=Q['altk']; q=.004; return [tuple(v.xy) for v in li([(2.84-.1*(abs(x)/XW)**3,1.99-e,0),(2.62,2.04-e,0),(2.42,2.05-e,0),(2.275-o,2.046-e,0),(2.250-o,2.034-e,0),(2.252-o,2.012-e,0),(2.292-o,1.835-e,0),(2.294-o,1.806-e,0),(2.302-o,1.798-e,0)]+([(2.40-o*.8,1.79,0),(2.55-o*.5,1.785,0),(2.7,1.78,0),(2.84,1.8,0)] if al else [(2.36-o*.8,1.60,0),(2.46-o*.5,1.47,0),(2.7,1.44,0),(2.84,1.6,0)]),60)]
    o=off(x); b=.02*math.exp(-((x-.02)/.25)**4); e=.045*(abs(x)/XW)**4; return [tuple(q.xy) for q in cr([(2.84-.1*(abs(x)/XW)**3,1.99-e,0),(2.62,2.045-e,0),(2.42,2.06+b-e,0),(2.305-o,2.045+b-e,0),(2.268-o,2.005+b-e,0),(2.272-o,1.93-e,0),(2.292-o,1.835-e,0),(2.262-o,1.805-e,0),(2.272-o,1.765-e,0),(2.36-o*.8,1.60,0),(2.46-o*.5,1.47,0),(2.7,1.44,0),(2.84,1.6,0)],60)]
def dmi(x,t): return 0 if t<.40 or t>.95 else 1
loft([-XW+2*XW*i/70 for i in range(71)],dash,Q.get('dashm',['ust','alt']),mi=dmi,w=1.5,ang=60)
def S(x,y):      # torpido yüzünde nokta: (z) ve eğim
    o=off(x); e=.045*(abs(x)/XW)**4; t=clamp((y+e-1.835)/(.17)); return 2.292-o-.024*t
def yuz(x,y,dy=0): 
    h=(S(x+.02,y)-S(x-.02,y))/.04; return fr((x,y,S(x,y)),(.14,math.pi+math.atan(-h) if False else math.pi-math.atan(h),0))     # yerel +z sürücüye bakar
# ahşap şerit
def serit(x0,x1,y0,y1,m,k=.004):
    vs=[];fs=[];N=int((x1-x0)/.03)+2
    for i in range(N+1):
        x=lerp(x0,x1,i/N)
        for y,d in((y0-.004,-.003),(y0,k),(y1,k),(y1+.004,-.003)): vs.append((x,y-.045*(abs(x)/XW)**4,S(x,y-.045*(abs(x)/XW)**4)-d))
    for i in range(N):
        for j in range(3): a=i*4+j; fs.append([a,a+1,a+5,a+4])
    mk('serit',vs,fs,m,w=1.4,ang=30)
for x0,x1,y0,y1,m_ in Q['serit']: serit(x0,x1,y0,y1,m_,.005 if m_ in('metal','krom') else .004)
if Q['led']: serit(-1.13,1.12,1.826,1.8305,'led',.007); OB[-1]['g']='kb_led'
# gösterge yuvası
BX=.58; BW=.315
def dav(x):
    u=(x-BX)/BW; h=max(0,1-abs(u)**Q.get('us',5))**.45; y=2.05+.165*h; return [tuple(q.xy) for q in cr([(2.62,2.03,0),(2.5,2.045+.10*h,0),(2.37,y,0),(2.262,y-.004,0),(2.244,y-.016,0),(2.262,y-.026,0),(2.36,y-.034,0),(2.385,y-.09*h-.02,0),(2.42,2.02,0),(2.6,2.0,0)],40)]
if Q['pod']=='dav': loft([BX-BW+2*BW*i/48 for i in range(49)],dav,Q.get('podm','ust'),w=1.7,ang=55)
def yan(s):      # davlumbazın yan yanakları
    vs=[];fs=[]
    for i in range(13):
        y=1.93+.255*i/12; u=clamp((y-1.93)/.255); z=2.27+.012*u; 
        for a,b in((.292,.09),(.292,.0),(.305,-.012),(.322,0),(.324,.09)): vs.append((BX+s*(a-.02*u**4),y,z+b))
    for i in range(12):
        for j in range(4): a=i*5+j; fs.append([a,a+1,a+6,a+5])
    mk('yan',vs,fs,Q.get('podm','ust'),w=1.4,ang=60)
if Q['pod']=='dav': yan(1); yan(-1)
if Q['pod']=='kutu':
    P_=fr((BX,2.083,2.36),(.16,math.pi,0)); rbox((0,0,-.075),(.64,.27,.12),.012,'panel',F=P_,w=1.1); [rbox(c_,d_,.007,'panel',F=P_,w=1.3) for c_,d_ in(((0,.128,.02),(.65,.022,.10)),((0,-.125,.006),(.65,.024,.06)),((-.312,0,.012),(.024,.25,.08)),((.312,0,.012),(.024,.25,.08)))]; [lathe([(.0,.005),(.007,.004),(.008,0)],'metal',P_@Matrix.Translation((a,b,.052 if b>0 else .036)),8) for a in(-.312,.312) for b in(-.125,.128)]
if Q['pod']=='tablet': rbox((BX,2.080,2.366),(.60,.235,.016),.010,'piyano',rot=(.16,0,0),w=1.3,seg=3); rbox((BX,2.02,2.42),(.2,.09,.05),.01,'siyah'); rbox((BX,1.9675,2.334),(.50,.004,.006),.001,'led',g='kb_led')
else: rbox((BX,2.075,2.372),(.60,.25,.012),.004,'siyah',rot=(.16,0,0),w=1.2)
FC=fr((BX,2.083,2.352),(.16,math.pi,0)); quadface('kb_gosterge',FC,.54,.2)
for i,x in enumerate((BX+.135,BX-.135) if Q['pod']!='tablet' else ()): lathe([(.088,.0),(.092,.008),(.089,.014),(.084,.008),(.083,.0)],Q.get('halka','krom'),FC@Matrix.Translation((0,0,.001))@Matrix.Translation(((BX-x),.0,0)),40,w=1.2)
rbox((BX,1.957,2.262),(.62,.03,.05),.012,Q.get('podm','ust'),w=1.2) if Q['pod']=='dav' else 0
# orta konsol: ekran, düğmeler, düğmecikler, havalandırma
ES=Q['es']; FE=yuz(.02,1.955)@Matrix.Translation((0,0,.028))@Matrix.Rotation(-.10,4,'Y')
if Q['ekran']=='telefon': FE=fr((.05,2.125,2.335),(.10,math.pi-.22,0)); rbox((0,.014,-.002),(.226*ES+.012,.126*ES+.010,.012),.006,'siyah',F=FE,w=1.6,seg=3); rbox((0,-.045,-.012),(.05,.10,.016),.006,'siyah',F=FE,w=1.2); tube(cr([(.05,2.05,2.42),(.05,2.075,2.40),(.052,2.09,2.36)],8),.009,'siyah',8,w=1)
elif Q['ekran']=='tablet':
    FE=fr((-.02,2.10,2.33),(.06,math.pi-.16,0)); rbox((0,.012,-.010),(.226*ES+.05,.126*ES+.045,.032),.010,'siyah',F=FE,w=1.4); [rbox((a*(.113*ES+.019),.012+b*(.063*ES+.016),-.008),(.034,.034,.040),.010,'sari',F=FE,w=1.2) for a in(-1,1) for b in(-1,1)]; tube([(-.02,2.0,2.44),(-.02,2.06,2.39),(-.02,2.095,2.355)],.014,'metal',10,w=1)
else:
    rbox((0,.014 if ES!=1 else .01,-.012),(.226*ES+.036,.126*ES+(.022 if ES!=1 else .032),.055 if ES<1.2 else .022),.012,'piyano',F=FE,w=1.4,seg=3)
    if ES>1.3: rbox((0,.014,-.014),(.226*ES+.044,.126*ES+.030,.018),.012,'krom',F=FE,w=1,seg=3)
quadface('kb_ekran',FE@Matrix.Translation((0,.014,.0165 if Q['ekran'] not in('telefon',) and ES<1.2 else .0045 if Q['ekran']=='telefon' else .0005)),.226*ES,.126*ES)
if ES==1 and Q['ekran']=='gomme':
    for i in range(5): rbox((-.09+i*.045,-.061,.016),(.028,.011,.006),.002,'ust',F=FE,w=1.6)
def vent(x,y,r=.047):
    F=yuz(x,y); lathe([(r+.012,-.004),(r+.013,.008),(r+.006,.013),(r,.009),(r-.002,-.012),(.0,-.014)],'ust',F,36,w=1.5); lathe([(r+.0145,-.002),(r+.017,.005),(r+.0125,.0095)],'metal',F,36,w=1.2)
    for i in range(-3,4): rbox((0,i*r*.27,.0),(2*math.sqrt(max(0,r*r-(i*r*.27)**2))-.004,.0025,.016),.001,'siyah',rot=(.5,0,0),F=F,seg=1,w=1.2)
    lathe([(.009,.0),(.009,.012),(.006,.014),(.0,.014)],'siyah',F,14,w=1.4)
def ventk(x,y,w_=.16,h_=.06,c='ust'):
    F=yuz(x,y); rbox((0,0,.0),(w_+.02,h_+.018,.016),.004,c,F=F,w=1.3); rbox((0,0,.007),(w_,h_,.006),.002,'siyah',F=F,w=1); n=max(2,int(h_/.012)); [rbox((0,-h_/2+(i+.5)*h_/n,.011),(w_-.006,.0025,.010),.0008,c if c!='ust' else 'siyah',rot=(.5,0,0),F=F,seg=1,w=1.1) for i in range(n)]; rbox((w_*.2,0,.017),(.012,h_*.5,.006),.002,'metal',F=F,w=1.2)
if Q['vent']=='yuvarlak':
    vent(1.02,1.95); vent(-.98,1.955); vent(.235 if ES<1.2 else .262,1.955,.04 if ES<1.2 else .034)
    if ES<1.2: vent(-.24,1.955); vent(-.40,1.955)
    else: vent(-.27,1.955); vent(-.62,1.955)
elif Q['vent']=='kutu': ventk(-.27,1.945,.15,.07); ventk(-.47,1.945,.15,.07); ventk(-1.0,1.945,.13,.07); ventk(1.02,1.945,.11,.07)
elif Q['vent']=='ince': ventk(-.36,1.965,.30,.024); ventk(-.90,1.965,.36,.024); ventk(1.02,1.965,.13,.024); ventk(.245,1.965,.05,.024)
else: [ventk(x,1.975,.12,.028,'panel') for x in(-1.0,1.03)]
if Q['klima']:
    FK=yuz(.02,1.855)@Matrix.Rotation(-.14,4,'Y')
    for i in range(3):
        F=FK@Matrix.Translation((-.085+i*.085,-.028,.004)); lathe([(.031,-.004),(.031,.004),(.027,.006),(.024,.006),(.0225,.024),(.02,.027),(.0,.027)],'siyah',F,28,w=1.6); lathe([(.0322,-.003),(.034,.003),(.0312,.0055)],'krom',F,28); rbox((0,.012,.0275),(.003,.016,.002),.0005,'ikon',F=F,seg=1,w=1.6)
def dugme(F,x,y,w=.03,h=.022,m='siyah',ik=1):
    rbox((x,y,.003),(w,h,.012),.0035,m,F=F,rot=(.1,0,0),w=1.6)
    if ik: 
        k=rnd.randrange(4)
        if k==0: rbox((x,y,.0105),(.010,.0018,.001),0,'ikon',F=F,w=2); rbox((x,y+.004,.0105),(.006,.0016,.001),0,'ikon',F=F,w=2)
        elif k==1: lathe([(.0045,.0100),(.0045,.0106),(.003,.0106)],'ikon',F@Matrix.Translation((x,y,.0)),12,w=2)
        elif k==2: rbox((x,y,.0105),(.0018,.010,.001),0,'ikon',F=F,w=2); rbox((x+.004,y,.0105),(.0016,.006,.001),0,'ikon',F=F,w=2)
        else: rbox((x,y,.0105),(.009,.006,.001),0,'ikon',F=F,w=2)
def cek(x,y,m='siyah',r_=.013,b_=.034): F=yuz(x,y); lathe([(.016,0),(.016,.003),(.006,.005),(.005,b_-.010),(r_*.8,b_-.008),(r_,b_),(r_*.8,b_+.009),(.0,b_+.011)],m,F,16,w=1.5); lathe([(.017,-.001),(.019,.002),(.0155,.0035)],'krom',F,16,w=1)
def salter(F,x,y,kor=0): rbox((x,y,.002),(.036,.05,.006),.002,'siyah',F=F,seg=1,w=1.2); lathe([(.008,.0),(.008,.010),(.0045,.012),(.005,.030),(.0,.033)],'krom',F@Matrix.Translation((x,y,.004))@Matrix.Rotation(-.45,4,'X'),10,w=1.4); [rbox((x+q,y,.012),(.003,.045,.022),.001,'kirmizi',F=F,seg=1,w=.8) for q in((-.017,.017) if kor else ())]; rbox((x,y-.034,.0015),(.026,.007,.003),.001,'ikon',F=F,seg=1,w=1.4)
if Q['dug']=='dugme':
    FD=yuz(-.27,1.875); [dugme(FD,-.075+i*.034,-.012-j*.028) for i in range(5) for j in range(2)]
    FD=yuz(.93,1.88); rbox((0,-.02,.0),(.15,.075,.008),.004,'siyah',F=FD,w=1.2); [dugme(FD,-.052+i*.034,-.005-j*.028) for i in range(4) for j in range(2)]
elif Q['dug']=='cek': [cek(.94+i*.045,1.90,'siyah') for i in range(4)]; [cek(.94+i*.045,1.855,'beyaz' if i==1 else 'siyah') for i in range(3)]; [cek(-.17-i*.05,1.862,'siyah') for i in range(3)]
elif Q['dug']=='salter': FD=yuz(-.30,1.89); rbox((0,-.004,-.001),(.30,.115,.006),.004,'panel',F=FD,seg=1,w=1); [salter(FD,-.12+i*.048,.004,i in(1,4)) for i in range(6)]; FD=yuz(.95,1.89); rbox((0,-.004,-.001),(.22,.115,.006),.004,'panel',F=FD,seg=1,w=1); [salter(FD,-.075+i*.05,.004,i==3) for i in range(4)]
elif Q['dug']=='cam': FD=yuz(.95,1.88); rbox((0,-.01,.001),(.17,.06,.008),.005,'piyano',F=FD,w=1.3); [rbox((-.06+i*.03,-.01,.0055),(.011,.0022,.001),0,'ikon',F=FD,seg=1,w=1.6) for i in range(5)]; FD=yuz(-.33,1.875); rbox((0,-.012,.001),(.24,.045,.008),.005,'piyano',F=FD,w=1.3); [rbox((-.09+i*.036,-.012,.0055),(.011,.0022,.001),0,'ikon',F=FD,seg=1,w=1.6) for i in range(6)]
# el freni valfi (sarı), imdat (kırmızı)
for x,m,r in((.30,'sari',.02),(.245,'kirmizi',.017)): F=yuz(x,1.865); lathe([(.024,-.003),(.024,.003),(.02,.005)],'metal',F,20); lathe([(.008,.0),(.008,.022),(r,.026),(r,.038),(r*.75,.042),(.0,.042)],m,F,20,w=1.4)
# CB telsiz + kıvrımlı kablo
if 'telsiz' in Q['ek']:
    rbox((-.5,2.105,2.42),(.19,.055,.17),.008,'siyah',rot=(.05,.12,0),w=1.3); F=fr((-.49,2.106,2.334),(.05,math.pi+.12,0)); [lathe([(.011,0),(.0105,.012),(.0,.013)],'krom',F@Matrix.Translation((-.07+i*.045,-.006,0)),14,w=1.3) for i in range(2)]; rbox((.03,.002,.0),(.07,.026,.003),.001,'mavi',F=F,w=1.4)
    rbox((-.33,1.79,2.18),(.055,.085,.032),.012,'siyah',rot=(-.2,0,.1),w=1.3); 
    P=[]
    for i in range(241): 
        t=i/240; a=t*26*math.tau; c=Vector((-.33,1.745,2.18)).lerp(Vector((-.5,2.085,2.33)),t)+Vector((0,-.32*t*(1-t)*1.1,-.05*math.sin(t*math.pi))); P.append(c+Vector((math.cos(a)*.007,0,math.sin(a)*.007)))
    tube(P,.0022,'siyah',5,w=.5)
# yolcu gözü: torpido kapağı, evrak, termos, bardak
if not Q['altk']: FT=fr((-.74,1.69,2.335),(-.52,math.pi,0)); rbox((0,0,0),(.62,.17,.02),.012,'alt',F=FT,w=1.2); rbox((0,.055,.013),(.14,.026,.012),.006,'siyah',F=FT,w=1.3)
else: FT=yuz(-.74,1.905); rbox((0,0,0),(.58,.115,.014),.006,'panel',F=FT,w=1.2); lathe([(.016,0),(.016,.01),(.011,.018),(.0,.02)],'krom',FT@Matrix.Translation((0,.03,.007)),16,w=1.3)
rbox((-.72,2.075,2.52),(.24,.008,.33),.002,'ahsap',rot=(.03,.25,0),w=1.1) if 'evrak' in Q['ek'] else 0; [rbox((-.72+.004*i,2.081+.002*i,2.51),(.21,.0015,.297),0,'kagit',rot=(.03,.25+.04*i,0),seg=1,w=1.1) for i in range(3) if 'evrak' in Q['ek']]; rbox((-.755,2.09,2.655),(.07,.012,.03),.004,'metal',rot=(.03,.25,0)) if 'evrak' in Q['ek'] else 0
if 'evrak' in Q['ek']:
    for i in range(9): rbox((-.70+.01*math.sin(i*2),2.0862,2.42+i*.022),(.13-.03*(i%3),.0004,.004),0,'siyah',rot=(0,.25,0),seg=1,w=1)
F=fr((-.14,1.625,2.02),(-math.pi/2,0,0)); rbox((0,1.60,2.02),(.34,.05,.24),.02,'ust',w=1); 
for x in(-.09,.07): F=fr((x,1.626,2.03),(-math.pi/2,0,0)); lathe([(.047,.0),(.047,.004),(.04,.004),(.039,-.01),(.0,-.012)],'siyah',F,26)
if 'termos' in Q['ek']: F=fr((-.09,1.62,2.03),(-math.pi/2,0,0)); lathe([(.034,0),(.036,.02),(.036,.17),(.033,.18),(.033,.19)],'metal',F,28,w=1.2); lathe([(.035,.185),(.036,.19),(.036,.235),(.03,.245),(.0,.246)],'siyah',F,28,w=1.2)
F=fr((.07,1.62,2.03),(-math.pi/2,0,0)); lathe([(.024,0),(.034,.085),(.0325,.086),(.023,.006),(.0,.006)],'beyaz',F,24,w=1.2)
# vites konsolu
rbox((.2,1.50,1.93),(.2,.24,.4),.05,'alt',w=1) if Q['kapi_t']!='sac' else rbox((.2,1.44,1.90),(.24,.30,.36),.02,'panel',w=.8); lathe([(.06,0),(.055,.02),(.03,.05),(.018,.08)],Q.get('koruk','deri'),fr((.2,1.61,1.86),(-math.pi/2,0,0)),24,w=1.2)
tube([(.2,1.62,1.86),(.21,1.76,1.85),(.225,1.875,1.86)],.0085,'krom',12,g='kb_vites',w=1.2); lathe([(.0,-.032),(.017,-.03),(.026,-.012),(.027,.004),(.021,.02),(.0,.026)],Q.get('topuz','deri'),fr((.227,1.895,1.862),(-math.pi/2,0,0)),24,g='kb_vites',w=1.6)
# pedallar
for x,w,h in((.46,.10,.13),(.62,.11,.10),(.77,.09,.09)):
    rbox((x,1.33,2.33),(w,h,.022),.008,'lastik',rot=(-.65,0,0),w=1); [rbox((x,1.29+i*.022,2.30+i*.019),(w*.86,.005,.03),.001,'siyah',rot=(-.65,0,0),seg=1,w=.8) for i in range(4)]; tube([(x,1.35,2.36),(x,1.52,2.45)],.012,'metal',8)
# direksiyon kolonu + kollar
tube([(.58,1.60,2.30),(.58,1.80,2.12),(.58,1.915,1.985)],lambda t:.058-.012*t,'ust',20,w=1.2)
for s in(1,-1): tube(cr([(.58+s*.04,1.89,2.02),(.58+s*.13,1.915,2.03),(.58+s*.20,1.935,2.035)],10),lambda t:.008+.004*t,'siyah',10,w=1.4); rbox((.58+s*.215,1.94,2.036),(.03,.018,.018),.006,'siyah',w=1.4)
# ayna, nazarlık, tespih
rbox((0,2.70,2.505),(.27,.075,.025),.012,'siyah',rot=(-.1,0,0),w=1); quadface('kb_aynaI',fr((0,2.70,2.489),(.1,math.pi,0)),.25,.06); tube([(0,2.74,2.515),(0,2.83,2.56)],.009,'siyah',8)
if Q['sus']=='nazar':
    tube([(.0,2.665,2.50),(.0,2.56,2.50)],.0011,'mavi',5,g='kb_sus'); F=fr((0,2.535,2.50),(0,math.pi,0))
    for r,z,m in((.026,.004,'mavi'),(.017,.0058,'beyaz'),(.0115,.0068,'camg'),(.006,.0078,'siyah')): lathe([(r,-z),(r*1.02,0),(r,z),(r*.5,z+.0012),(.0,z+.0014)],m,F,26,g='kb_sus',w=2)
    for i in range(3): tube([(-.008+i*.008,2.51,2.50),(-.01+i*.01,2.45,2.50)],.0009,'mavi',4,g='kb_sus')
    for i in range(33):
        a=i/33*math.tau; p=(.045*math.sin(a),2.575+.085*math.cos(a)-.01*(math.sin(a)**2),2.492+.008*math.sin(a*2)); lathe([(.0,-.0048),(.0036,-.0034),(.0048,0),(.0036,.0034),(.0,.0048)],'kizil',fr(p),8,g='kb_sus',w=1.6)
elif Q['sus']!='yok':
    tube([(.0,2.665,2.50),(.0,2.575,2.50)],.0012,'siyah',5,g='kb_sus'); F=fr((0,2.53,2.50),(0,math.pi,0))
    if Q['sus']=='cam':
        P_=[(-.006,-.045),(.006,-.045),(.006,-.03),(.036,-.03),(.016,-.006),(.028,-.006),(.011,.016),(.020,.016),(.0,.045)]; P_=P_+[(-a,b) for a,b in P_[::-1][1:-2]]; n=len(P_); mk('cam',[F@Vector((a,b,z)) for z in(-.0015,.0015) for a,b in P_],[list(range(n)),list(range(n,2*n))[::-1]]+[[i,(i+1)%n,(i+1)%n+n,i+n] for i in range(n)],'yesil',False,g='kb_sus',w=2)
    elif Q['sus']=='kunye':
        for q in(-.006,.006): rbox((q,-.002+q,q*.5),(.028,.048,.0018),.0008,'metal',rot=(0,0,q*14),F=F,g='kb_sus',w=2)
    elif Q['sus']=='halka':
        rbox((0,.0,0),(.016,.085,.003),.001,'dikis',F=F,g='kb_sus',w=1.6); tube([F@Vector((math.cos(i/20*math.tau)*.016,-.056+math.sin(i/20*math.tau)*.016,0)) for i in range(20)],.0028,'krom',6,True,g='kb_sus',w=1.4)
    elif Q['sus']=='tac':      # altın taç
        n=40; vs=[];fs=[]
        for i in range(n):
            t=i/n*math.tau; h=.018+.022*abs(math.cos(t*2.5))**1.5
            for r_,y in((.026,-.02),(.030,-.02+h),(.028,-.02+h),(.024,-.02)): vs.append(F@Vector((math.cos(t)*r_,y,math.sin(t)*r_)))
        for i in range(n):
            for j in range(4): a=i*4+j;b_=i*4+(j+1)%4;c=((i+1)%n)*4+(j+1)%4;d=((i+1)%n)*4+j; fs.append([a,b_,c,d])
        mk('tac',vs,fs,'altin',g='kb_sus',w=2,ang=50); [lathe([(.0,-.004),(.0035,-.002),(.0035,.002),(.0,.004)],'altin',F@Matrix.Translation((math.cos(i/5*math.tau)*.0305,.024,math.sin(i/5*math.tau)*.0305)),8,g='kb_sus',w=2) for i in range(5)]
# --- koltuklar
def koltuk(cx,g='kb_ic',w=1.1,dz=0,dy=0,F=None):
    dz_=Q['desen']; N=26 if dz_!='baklava' else 44;MM=34 if dz_!='baklava' else 76;T=.10; HY=Q.get('boy',.90); bas_=Q.get('bas',1); yk=Q.get('yanak',1.)
    def dsn(u,v,k):      # dikiş oluğu: yatay / dikey / baklava
        if dz_=='baklava': a=math.remainder(u*.25+v,.072); b=math.remainder(u*.25-v,.072); return -.010*max(math.exp(-(a/.012)**2),math.exp(-(b/.012)**2))+.004
        if dz_=='dikey': return -.009*abs(math.cos(u*math.pi*5))**10
        return -.007*abs(math.cos(k))**8
    def govde(fn,nm):
        vs=[];fs=[];I=[]
        for side in(0,1):
            for j in range(MM+1):
                for i in range(N+1): vs.append(fn(i/N*2-1,j/MM,side))
        W=N+1;K=(MM+1)*W
        for side in(0,1):
            for j in range(MM):
                for i in range(N): a=side*K+j*W+i; fs.append([a,a+1,a+W+1,a+W]); u=abs((i+.5)/N*2-1); I.append(0 if side or u>.66 else 2 if .22<u<.30 else 1)
        for j in range(MM): 
            for i in(0,N): a=j*W+i; fs.append([a,a+W,a+W+K,a+K]); I.append(0)
        for i in range(N):
            for j in(0,MM): a=j*W+i; fs.append([a,a+1,a+1+K,a+K]); I.append(0)
        if F: vs=[F@Vector(v) for v in vs]
        o=mk(nm,vs,fs,['deri','kumas','desen'],mi=I,w=w,g=g,ang=70); return o
    def sirt(u,t,s):
        y=1.60+t*HY; hw=.245*(1-.0*t)-(.075*ss(.70,.80,t)-.01*ss(.8,.9,t))*bas_; hw*=1-.10*ss(.93,1,t)-.06*ss(.06,0,t); x=u*hw
        lean=.17*(t*HY/.9-.1); e=max(0,1-abs(u)**7)*max(0,1-abs(2*t-1)**14); th=.045+.045*e**.5
        if s: return (cx+x,y,1.235-lean-th+dz)
        b=.055*yk*ss(.55,.95,abs(u))*(1-ss(.62,.78,t))*ss(0,.12,t); q=0 if abs(u)>.62 or dz_=='baklava' and t>.97 else dsn(u,t*HY,t*math.pi*9); dik=-.010*math.exp(-((abs(u)-.64)/.035)**2); bel=.018*math.exp(-((t-.25)/.16)**2); bas=.03*ss(.78,.9,t)*bas_
        return (cx+x,y,1.27-lean+th-.05+b+q+dik+bel+bas+dz)
    def oturak(u,t,s):
        z=1.18+t*.50; hw=.255*(1-.05*t); hw*=1-.06*ss(.94,1,t); x=u*hw; e=max(0,1-abs(u)**7)*max(0,1-abs(2*t-1)**12); th=.05*e**.5
        if s: return (cx+x,1.50-th*.6,z+dz)
        b=.035*yk*ss(.6,.95,abs(u)); q=0 if abs(u)>.62 else dsn(u,t*.5,t*math.pi*5); dik=-.010*math.exp(-((abs(u)-.64)/.035)**2)
        return (cx+x,1.585+th*.6+b+q+dik-.02*(t-.5)**2*4*ss(.5,1,t)-.012*math.exp(-((t-.45)/.3)**2*2-(u/.5)**2),z+dz)
    govde(sirt,'sirt'); govde(oturak,'oturak'); f=F or Matrix.Identity(4)
    rbox((cx,1.47,1.42+dz),(.46,.05,.46),.02,'siyah',F=f,g=g,w=.6)
    if g=='kb_ic':
        for i in range(5): rbox((cx,1.215+i*.05,1.42),(.40-.02*(i%2),.045,.38-.02*(i%2)),.02,'lastik',w=.5)
        for q in((1,-1) if Q['kapi_t']=='luks' else (1,) if Q['kapi_t']!='sac' else ()): rbox((cx-q*(.31 if cx>0 else -.31),1.80,1.42),(.06,.045,.36),.02,'deri',w=1); rbox((cx-q*(.31 if cx>0 else -.31),1.775,1.42),(.062,.008,.34),.003,'ahsap' if Q['kapi_t']=='luks' else 'siyah',w=1)
        rbox((cx+(.29 if cx>0 else -.29),1.52,1.42),(.03,.09,.3),.012,'siyah',w=.8); rbox((cx-(.26 if cx>0 else -.26),1.64,1.27),(.03,.06,.035),.008,'kirmizi')
koltuk(.58); koltuk(-.58)
if TM: koltuk(0,'kb_koltuk',1.0,-1.43)      # forklift/kepçe/ekskavatör koltuğu (tabanı y=1.445, orijine taşınır)
# --- direksiyon (kendi eksenli: yerel düzlemde, +y sürücüye)
D_=Q['dir']; R=D_['R']; TR=D_['t']; vs=[];fs=[];I=[]
for i in range(96):      # simit: deri, parmak yeri, dikiş oluğu
    a=i/96*math.tau; tv=1+D_['parmak']*math.exp(-(min(abs(math.remainder(a-math.radians(q),math.tau)) for q in(35,145))/.2)**2)
    for j in range(16):
        b=j/16*math.tau; r=TR*tv; d=-.0011*math.exp(-(math.remainder(b-math.pi,math.tau)/.16)**2)*(D_['dikis'] is not None); rr=R+(r+d)*math.cos(b); vs.append((math.cos(a)*rr,(r*1.12+d)*math.sin(b),-math.sin(a)*rr))
for i in range(96):
    for j in range(16): a=i*16+j;b=i*16+(j+1)%16;c=((i+1)%96)*16+(j+1)%16;d=((i+1)%96)*16+j; fs.append([a,b,c,d]); t=(i+.5)/96*360; I.append(1 if D_['iki'] and (55<t<125 or 235<t<305) else 0)
mk('simit',vs,fs,['simit','simit2'],mi=I,w=1.8,g='kb_direk',ang=180)
if D_['dikis']:
    for i in range(120): a=i/120*math.tau; rr=R-TR-.0002; rbox((math.cos(a)*rr,.0015*(-1)**i,-math.sin(a)*rr),(.0012,.0012,.0075),0,D_['dikis'],rot=(0,a+.35*(-1)**i,0),seg=1,g='kb_direk',w=.8)
if D_['iki']: [tube([(math.cos(math.radians(q))*(R+math.cos(k/12*math.tau)*(TR+.0012)),math.sin(k/12*math.tau)*(TR*1.12+.0012),-math.sin(math.radians(q))*(R+math.cos(k/12*math.tau)*(TR+.0012))) for k in range(12)],.0016,'krom',6,True,g='kb_direk',w=1) for q in(55,125,235,305)]
XR=Matrix.Rotation(-math.pi/2,4,'X')
if D_['gobek']=='korna':      # eski: krom göbek, korna halkası, çift çubuk kollar
    lathe([(.0,-.05),(.045,-.05),(.055,-.025),(.052,-.004),(.036,.006),(.0,.008)],'simit',XR,40,g='kb_direk',w=1.4); lathe([(.036,.004),(.034,.012),(.024,.018),(.0,.020)],'krom',XR,32,g='kb_direk',w=1.5); tube([(math.cos(i/40*math.tau)*.125,.006,-math.sin(i/40*math.tau)*.125) for i in range(40)],.0045,'krom',8,True,g='kb_direk',w=1); [tube([(math.cos(q)*.04,.004,-math.sin(q)*.04),(math.cos(q)*.125,.006,-math.sin(q)*.125)],.0035,'krom',6,g='kb_direk') for q in(math.pi/2,-math.pi/2)]
    for q in(0,math.pi):
        for o_ in(-.016,.016): tube([(math.cos(q)*.045,-.010,o_),(math.cos(q)*(R-.004),-.002,o_*1.5)],.0055,'simit',8,g='kb_direk',w=1.2)
else:
    rg=D_['gr']; lathe([(.0,-.05),(rg*.68,-.05),(rg*.89,-.03),(rg,-.012),(rg,.0),(rg*.92,.010),(rg*.68,.016),(.0,.019)],D_['gm'],XR,40,g='kb_direk',w=1.6); lathe([(rg*.70,.0165),(rg*.676,.0185),(rg*.635,.0172)],D_['hm'],XR,40,g='kb_direk',w=1.4)
    if D_['gobek']=='yastik': rbox((0,.012,.012),(.20,.022,.13),.012,D_['gm'],g='kb_direk',w=1.6,seg=3); rbox((0,.0235,.012),(.07,.002,.022),.001,'metal',g='kb_direk',w=1.6)
    if D_['gobek']=='tac': [rbox((-.018+i*.009,.0195,-.008+h_/2),(.005,.003,h_),.001,'altin',g='kb_direk',w=2) for i,h_ in enumerate((.026,.014,.030,.014,.026))]; rbox((0,.0195,-.011),(.044,.003,.007),.001,'altin',g='kb_direk',w=2)
    if D_['gobek']=='civata': [lathe([(.0,.006),(.006,.005),(.007,0)],'metal',Matrix.Translation((math.cos(i/6*math.tau)*rg*.8,.014,math.sin(i/6*math.tau)*rg*.8))@XR,6,g='kb_direk',w=1.6) for i in range(6)]
    for q,wd,m1,bt in D_['kol']:
        a=math.radians(q); D=Vector((math.cos(a),0,-math.sin(a))); E=Vector((math.sin(a),0,math.cos(a))); vs=[];fs=[]
        for i in range(9):
            t=i/8; r=lerp(.055,R-.006,t); w=wd*(1-.35*math.sin(t*math.pi))*.5; y=lerp(-.004,0,t); h=.010
            for a_,b_ in((-1,-.4),(-.85,.7),(-.4,1),(.4,1),(.85,.7),(1,-.4),(.5,-1),(-.5,-1)): p=D*r+E*(w*a_); vs.append((p.x,y+h*b_,p.z))
        for i in range(8):
            for j in range(8): a1=i*8+j;b1=i*8+(j+1)%8; fs.append([a1,b1,b1+8,a1+8])
        mk('kol',vs,fs,m1,w=1.6,g='kb_direk',ang=70)
        if bt==1:
            for i in range(3): c=D*(.105+i*.026); rbox((c.x,.0115,c.z),(.018,.006,.018),.003,'ust',rot=(0,a,0),g='kb_direk',w=2); rbox((c.x,.0149,c.z),(.007,.0004,.0016),0,'ikon',g='kb_direk',seg=1,w=2)
        if bt==2:
            for i in range(3): c=D*(.10+i*.034); lathe([(.0,.0125),(.007,.012),(.0085,.009)],'siyah',Matrix.Translation(c)@XR,12,g='kb_direk',w=1)
# küçük direksiyon topuzu (forklift/kepçe)
if TM: lathe([(.008,0),(.008,.018),(.017,.024),(.021,.036),(.017,.050),(.0,.054)],'siyah',fr((0,.008,-.232),(-math.pi/2,0,0)),20,g='kb_topuz',w=1.6)
# --- stile özel eşyalar
EKS=Q['ek']; HYK=Q.get('boy',.90)
if 'dantel' in EKS:      # torpido üstünde dantel örtü, plastik çiçek, vantilatör, teyp
    vs=[];fs=[];N=56
    for i in range(N+1):
        x=-1.02+1.02*i/N; sk=.030+.026*abs(math.sin(i/N*math.pi*14))
        for z,y in((2.56,2.052),(2.42,2.055),(2.285,2.053),(2.246-off(x),2.045),(2.240-off(x),2.045-sk*.5),(2.243-off(x),2.045-sk)): vs.append((x,y-.045*(abs(x)/XW)**4,z))
    for i in range(N):
        for j in range(5): a=i*6+j; fs.append([a,a+1,a+7,a+6])
    mk('dantel',vs,fs,'dantel',w=1.1,ang=70)
    for i in range(29): x=-1.0+.98*i/28; lathe([(.0,.001),(.006,.0012),(.0095,.0),(.006,-.0012),(.0,-.001)],'dantel',fr((x,2.049-.045*(abs(x)/XW)**4-.055,2.241)),8,w=.8)
    lathe([(.020,0),(.026,.02),(.018,.055),(.022,.066),(.018,.064),(.0,.05)],'mavi',fr((-.30,2.05,2.47),(-math.pi/2,0,0)),20,w=1)
    for i in range(9):
        a=i*2.4; e=.02+.030*(i%3)/2; t=Vector((-.30+math.cos(a)*e*1.7,2.17+.018*(i%4),2.47+math.sin(a)*e)); tube(cr([(-.30,2.10,2.47),(-.30+math.cos(a)*e*.7,2.14,2.47+math.sin(a)*e*.5),tuple(t)],6),.0016,'yesil',5,w=.5)
        for k in range(6): b=k/6*math.tau; rbox((t.x+math.cos(b)*.011,t.y,t.z+math.sin(b)*.011),(.016,.004,.012),.0018,'cicek' if i%3 else 'sari',rot=(0,-b,.35),seg=1,w=.8)
        lathe([(.0,.005),(.005,.003),(.005,-.003),(.0,-.005)],'sari',fr(tuple(t),(-math.pi/2,0,0)),8,w=.8)
    F=fr((-.98,2.135,2.42),(0,math.pi+.35,0)); lathe([(.03,-.05),(.034,-.03),(.03,.0),(.0,.0)],'siyah',F,18,w=1); [tube([F@Vector((math.cos(i/24*math.tau)*r_,math.sin(i/24*math.tau)*r_,z_)) for i in range(24)],.0016,'krom',5,True,w=.7) for r_,z_ in((.075,.012),(.072,.034),(.055,.040),(.036,.043),(.018,.044))]; [tube([F@Vector((0,0,.045)),F@Vector((math.cos(i/12*math.tau)*.055,math.sin(i/12*math.tau)*.055,.040)),F@Vector((math.cos(i/12*math.tau)*.076,math.sin(i/12*math.tau)*.076,.012))],.0012,'krom',4,w=.5) for i in range(12)]; [rbox((math.cos(q)*.034,math.sin(q)*.034,.022),(.055,.030,.002),.001,'mavi',rot=(.5,0,q),F=F,w=1) for q in(0,2.09,4.19)]; tube([(-.98,2.05,2.44),(-.98,2.10,2.44)],.012,'siyah',10)
    F=yuz(.02,1.905); rbox((0,0,.0),(.20,.066,.022),.003,'siyah',F=F,w=1.4); rbox((0,.0,.0115),(.12,.018,.002),.001,'piyano',F=F,w=1.4); rbox((0,.021,.0115),(.10,.010,.002),.001,'mavi',F=F,w=1.4); [lathe([(.014,0),(.0135,.016),(.0,.017)],'krom',F@Matrix.Translation((q,0,.010)),20,w=1.4) for q in(-.08,.08)]; [rbox((-.045+i*.018,-.022,.012),(.014,.009,.006),.0015,'krom',F=F,seg=1,w=1.4) for i in range(6)]
    [rbox((.02,1.812-.0,0),(0,0,0),0,'siyah') for _ in()]
    for i in range(3): F=yuz(-.02+i*.045,1.842); rbox((0,0,.0),(.006,.032,.004),.001,'siyah',F=F,seg=1); rbox((0,.008-i*.007,.006),(.016,.008,.010),.002,'kirmizi' if i==0 else 'siyah',F=F,w=1.4)
    rbox((-.30,1.56,2.66),(.46,.34,.26),.03,'panel',w=.7); [tube(cr([(-.1+i*.05,1.74,2.70),(.1+i*.09,1.70,2.62+i*.03),(.35+i*.06,1.66,2.66),(.5+i*.08,1.72,2.80)],16),.006+.002*(i%2),('siyah','kirmizi','siyah','sari')[i],6,w=.4) for i in range(4)]
    rbox((.24,2.052,2.36),(.10,.0015,.16),0,'kagit',rot=(0,.5,0),seg=1)
if 'boncuk' in EKS:      # sürücü koltuğunda boncuklu kılıf
    for k in range(24):
        for i in range(13):
            u=-.6+1.2*i/12+(.05 if k%2 else 0); t=.10+k*.036; hw=.245; lean=.17*(t*HYK/.9-.1); y=1.60+t*HYK; e=max(0,1-abs(u)**7)*max(0,1-abs(2*t-1)**14); th=.045+.045*e**.5; z=1.27-lean+th-.05+.018*math.exp(-((t-.25)/.16)**2)+.006; lathe([(.0,-.0085),(.0085,-.004),(.0085,.004),(.0,.0085)],'ahsap',fr((.58+u*hw,y,z),(0,math.pi/2,0)),6,w=.8)
    for k in range(14):
        for i in range(13):
            u=-.6+1.2*i/12+(.05 if k%2 else 0); t=.12+k*.058; hw=.255; e=max(0,1-abs(u)**7)*max(0,1-abs(2*t-1)**12); th=.05*e**.5; y=1.585+th*.6-.02*(t-.5)**2*4*ss(.5,1,t)-.012*math.exp(-((t-.45)/.3)**2*2-(u/.5)**2)+.006; lathe([(.0,-.0085),(.0085,-.004),(.0085,.004),(.0,.0085)],'ahsap',fr((.58+u*hw,y,1.18+t*.5),(0,math.pi/2,0)),6,w=.8)
if 'arazi' in EKS:       # yolcu tutamağı, yangın tüpü, ilk yardım, emniyet kemerleri, arazi vitesi, zımba
    tube(cr([(-.98,1.93,2.285),(-.96,1.93,2.215),(-.88,1.93,2.20),(-.62,1.93,2.20),(-.54,1.93,2.215),(-.52,1.93,2.285)],24),.014,'siyah',10,w=1.1)
    F=fr((-1.02,1.52,1.22),(-math.pi/2,0,0)); lathe([(.0,.0),(.055,.0),(.058,.02),(.058,.30),(.045,.345),(.018,.36),(.018,.39),(.0,.39)],'kirmizi',F,26,w=1.1); lathe([(.0585,.10),(.0587,.22)],'beyaz',F,26,w=1); rbox((-1.02,1.925,1.24),(.03,.02,.10),.005,'siyah',w=1); tube(cr([(-1.0,1.90,1.24),(-.94,1.86,1.27),(-.945,1.66,1.27)],12),.008,'siyah',8,w=.8); [lathe([(.0595,q),(.062,q+.004),(.062,q+.020),(.0595,q+.024)],'metal',F,26,w=.8) for q in(.06,.26)]
    rbox((-.35,2.34,.86),(.34,.24,.12),.012,'beyaz',w=1); rbox((-.35,2.34,.923),(.10,.030,.004),.001,'kirmizi',w=1); rbox((-.35,2.34,.923),(.030,.10,.004),.001,'kirmizi',w=1)
    for cx in(.58,-.58):
        for q in(-.12,.12): tube(cr([(cx+q,2.36,1.16),(cx+q,2.30,1.235),(cx+q*1.05,2.0,1.285),(cx+q*1.1,1.75,1.335),(cx+q*1.3,1.66,1.37)],16),.008,'sari',4,w=.8); rbox((cx+q*1.05,2.03,1.289),(.056,.05,.016),.004,'siyah',rot=(-.2,0,0),w=1)
    tube([(.08,1.60,1.98),(.075,1.76,1.965)],.008,'metal',10,w=1); lathe([(.0,-.02),(.018,-.012),(.018,.012),(.0,.02)],'kirmizi',fr((.075,1.775,1.962),(-math.pi/2,0,0)),16,w=1.3)
    for x in(-.62,-.28): lathe([(.042,0),(.045,.012),(.038,.016),(.036,.008),(.0,.008)],'siyah',yuz(x,1.955) if False else fr((x,2.055,2.44),(-math.pi/2,0,0)),24,w=1)
    F=fr((-.45,2.085,2.40),(.35,math.pi,0)); rbox((0,0,0),(.26,.075,.06),.006,'panel',F=F,seg=1,w=1.1); [lathe([(.026,.03),(.028,.034),(.024,.036),(.022,.032),(.0,.032)],'ikon' if i<2 else 'siyah',F@Matrix.Translation((-.085+i*.085,0,0)),24,w=1.4) for i in range(3)]; [lathe([(.027,.030),(.031,.036),(.026,.039)],'metal',F@Matrix.Translation((-.085+i*.085,0,0)),24,w=1) for i in range(3)]; [rbox((-.085+i*.085,.006,.0335),(.002,.018,.001),0,'kirmizi',rot=(0,0,.6-i*.5),F=F,seg=1) for i in range(2)]
    [lathe([(.0,.004),(.007,.003),(.008,0)],'metal',yuz(-1.1+i*.2,1.99),6,w=1) for i in range(12) if abs(-1.1+i*.2-.58)>.34]
if 'spor' in EKS:        # telefon şarj yuvası, kutu içecek, karbon kenarlık
    rbox((-.14,1.632,1.95),(.17,.010,.12),.004,'lastik',w=1); rbox((-.14,1.642,1.95),(.075,.008,.15),.003,'piyano',rot=(0,.15,0),w=1.5,seg=3); F=fr((.07,1.62,2.03),(-math.pi/2,0,0)); lathe([(.0,.0),(.024,.0),(.027,.006),(.027,.125),(.023,.133),(.0,.131)],'desen',F,28,w=1.2)
    for q in(-.30,.34): rbox((q,1.86,2.17),(.012,.14,.02),.005,'metal',rot=(-.2,0,0),w=1) if q>1 else None
if 'vip' in EKS:         # espresso makinesi, fincan, ayak halısı, tv, yastık
    F=fr((-.86,2.055,2.47),(0,math.pi+.35,0)); rbox((0,.075,0),(.13,.15,.16),.018,'piyano',F=F,w=1.2,seg=3); rbox((0,.125,.075),(.09,.03,.03),.006,'krom',F=F,w=1.2); rbox((0,.012,.085),(.10,.012,.07),.004,'krom',F=F,w=1.2); lathe([(.0,.0),(.012,.0),(.019,.03),(.0175,.031),(.011,.004),(.0,.004)],'beyaz',F@fr((0,.019,.09),(-math.pi/2,0,0)),18,w=1.4)
    F=fr((.07,1.62,2.03),(-math.pi/2,0,0)); lathe([(.0,.0),(.038,.0),(.045,.008),(.043,.009),(.034,.004),(.0,.004)],'beyaz',F,28,w=1.1); lathe([(.0,.004),(.018,.005),(.032,.045),(.030,.046),(.016,.010),(.0,.010)],'beyaz',F,28,w=1.2); lathe([(.0,.038),(.0285,.038)],'ahsap',F,20)
    rbox((-.25,2.40,.835),(.62,.36,.03),.010,'piyano',w=.8,seg=3); rbox((0,YF+.012,1.95),(2.2,.020,1.0),.008,'kilim',w=.8)
    [rbox((q*.30,1.80,1.02),(.36,.24,.12),.055,'desen',rot=(-.25,q*.1,0),w=.9,seg=4) for q in(1,-2.2)]
    lathe([(.0,.0),(.02,.0),(.02,.035),(.008,.045),(.008,.055),(.013,.057),(.013,.072),(.0,.072)],'altin',fr((-.25,2.055,2.45),(-math.pi/2,0,0)),20,w=1.2)
if Q['led'] and Q['konsol']!='yok': rbox((0,YT-.236,2.30),(2.0,.004,.008),.001,'led',g='kb_led')
if 'yildiz' in EKS:
    for i in range(90):
        x=rnd.uniform(-1.02,1.02); z=rnd.uniform(.9,2.14); e=abs(x)/XW; rbox((x,YT-.022-.10*e**6,z),(.006,.004,.006),0,'led',g='kb_led',seg=1)
# silecekler (orijin: mil)
for i,x in enumerate((.86,-.12)):
    tube([(0,0,0),(-.05,.02,.0),(-.42,.05,-.0)],lambda t:.011-.005*t,'dis',8,g='kb_silecek%d'%i,w=1); rbox((-.42,.056,-.004),(.62,.012,.014),.003,'lastik',rot=(0,0,-.02),g='kb_silecek%d'%i,w=1); lathe([(.018,-.012),(.018,.012),(.012,.018),(.0,.018)],'dis',fr((0,0,0)),16,g='kb_silecek%d'%i)
# --- birleştir, UV, paketle
grp={}
for o in OB: grp.setdefault(o['g'],[]).append(o)
EK={n for n in grp if n in('kb_gosterge','kb_ekran','kb_led') or n.startswith('kb_ayna')}
def sel(L):
    bpy.ops.object.select_all(action='DESELECT')
    for o in L: o.select_set(True)
    bpy.context.view_layer.objects.active=L[0]
for n,L in grp.items():
    if n in EK: continue
    for o in L:
        me=o.data; sel([o]); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(62),island_margin=.0,scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
        uv=me.uv_layers[0].data; au=0
        for p in me.polygons:
            q=[uv[l].uv for l in p.loop_indices]; au+=abs(sum(q[i].x*q[(i+1)%len(q)].y-q[(i+1)%len(q)].x*q[i].y for i in range(len(q))))/2
        ar=sum(p.area for p in me.polygons); k=math.sqrt(ar/max(au,1e-9))*o['w']
        for d in uv: d.uv=d.uv*k*.2
OUT=[]
for n,L in grp.items():
    sel(L)
    if len(L)>1: bpy.ops.object.join()
    o=bpy.context.view_layer.objects.active; o.name=n; o.data.name=n; OUT.append(o)
    if n in EK: 
        me=o.data; u=me.uv_layers.new(name='UVMap'); 
        for p in me.polygons:
            for l in p.loop_indices:
                if n=='kb_led': u.data[l].uv=(.5,.5); continue
                v=me.loops[l].vertex_index; u.data[l].uv=((0,0),(1,0),(1,1),(0,1))[v]
BK=[o for o in OUT if o.name not in EK]; sel(BK); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True,margin=.0012,margin_method='FRACTION'); bpy.ops.object.mode_set(mode='OBJECT')
tri=sum(len(p.vertices)-2 for o in OUT for p in o.data.polygons); print('ucgen',tri,{o.name:sum(len(p.vertices)-2 for p in o.data.polygons) for o in OUT})
bpy.ops.wm.save_as_mainfile(filepath=O+'/kabin.blend')
if RES<=64: print('ONIZLEME'); sys.exit()
# --- pişirme: camlardan giren gök ışığı + sekme
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=SPP; sc.cycles.use_denoising=False; sc.cycles.diffuse_bounces=5; sc.cycles.max_bounces=6
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=(1,1,1,1); bg.inputs[1].default_value=1
def img(n,nc):
    I=bpy.data.images.new(n,RES,RES,float_buffer=False); I.colorspace_settings.name='Non-Color' if nc else 'sRGB'
    for M in MT.values():
        t=M.node_tree.nodes; q=t.get('bk') or t.new('ShaderNodeTexImage'); q.name='bk'; q.image=I; t.active=q
    return I
off_={'kb_koltuk':(6,0,0),'kb_direk':(9,0,0),'kb_topuz':(9,1,0),'kb_silecek0':(12,0,0),'kb_silecek1':(12,1,0),'kb_dis':None}
for o in OUT:
    if off_.get(o.name): o.location=G(off_[o.name])
for n in EK: bpy.data.objects[n].hide_render=not n.startswith('kb_g')
sc.render.bake.margin=6; sc.render.bake.use_clear=False
sel(BK)
I=img('kabin_n',True); sc.cycles.samples=4; bpy.ops.object.bake(type='NORMAL'); I.filepath_raw=O+'/kabin_n.png'; I.file_format='PNG'; I.save()
I=img('kabin_a',False); sc.cycles.samples=8; bpy.ops.object.bake(type='DIFFUSE',pass_filter={'COLOR'}); I.filepath_raw=O+'/kabin_a.png'; I.file_format='PNG'; I.save()
for M in MT.values():      # pürüz+metal ışıma olarak
    t=M.node_tree; e=t.nodes.new('ShaderNodeEmission'); e.name='rm'; e.inputs[0].default_value=(M['rough'],M['metal'],0,1); M['_o']=1
I=img('kabin_r',True); sv={}
for n,M in MT.items(): t=M.node_tree; ot=t.nodes['Material Output']; sv[n]=ot.inputs[0].links[0].from_socket; t.links.new(t.nodes['rm'].outputs[0],ot.inputs[0])
sc.cycles.samples=1; bpy.ops.object.bake(type='EMIT'); I.filepath_raw=O+'/kabin_r.png'; I.file_format='PNG'; I.save()
for n,M in MT.items(): t=M.node_tree; t.links.new(sv[n],t.nodes['Material Output'].inputs[0])
# ışık: beyaz gövdede yalnız aydınlanma (renk ayrı) -> gürültü az, süzmek kolay
I=bpy.data.images.new('kabin_l',RES//2,RES//2,float_buffer=True); 
for M in MT.values(): M.node_tree.nodes['bk'].image=I
sc.cycles.samples=SPP; sc.render.bake.margin=4; bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'}); I.filepath_raw=O+'/kabin_l.exr'; I.file_format='OPEN_EXR'; I.save()
for o in OUT:
    if off_.get(o.name): o.location=(0,0,0)
M=bpy.data.materials.new('kabin')
for o in OUT: o.data.materials.clear(); o.data.materials.append(M); [setattr(p,'material_index',0) for p in o.data.polygons]
bpy.ops.export_scene.gltf(filepath=O+'/kabin.glb',export_format='GLB',export_materials='EXPORT',export_yup=True,export_animations=False,export_tangents=False); print('BITTI')
