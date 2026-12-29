# Şoför: iskelet (armature) + yumuşak ağırlıklı skinned mesh + animasyon klipleri
import sys,os; sys.path.insert(0,os.path.dirname(__file__))
from kit import *
reset(); S=bpy.context.scene; S.render.fps=30
B={'hips':((0,.98,0),(0,1.12,0),None),'spine':((0,1.12,0),(0,1.3,0),'hips'),'chest':((0,1.3,0),(0,1.5,0),'spine'),'neck':((0,1.5,0),(0,1.58,.01),'chest'),'head':((0,1.58,.01),(0,1.8,.01),'neck')}
for s,n in((1,'L'),(-1,'R')):
    B.update({'arm'+n:((s*.19,1.46,0),(s*.23,1.17,0),'chest'),'fore'+n:((s*.23,1.17,0),(s*.25,.92,.02),'arm'+n),'hand'+n:((s*.25,.92,.02),(s*.255,.8,.03),'fore'+n),
     'thigh'+n:((s*.1,.96,0),(s*.105,.52,.01),'hips'),'shin'+n:((s*.105,.52,.01),(s*.11,.1,-.01),'thigh'+n),'foot'+n:((s*.11,.1,-.01),(s*.115,.03,.16),'shin'+n)})
arm=bpy.data.armatures.new('rig'); rig=bpy.data.objects.new('rig',arm); S.collection.objects.link(rig); bpy.context.view_layer.objects.active=rig; rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
for n,(a,b,p) in B.items():
    e=arm.edit_bones.new(n); e.head,e.tail=G(a),G(b)
    if p: e.parent=arm.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT')
p=Part('sofor'); W=[]
def loft(secs,seg=14,cap=True):
    # secs: (merkez, rx, rz, malzeme, {kemik:ağırlık})
    o=len(p.v); vs=[]
    for c,rx,rz,m,w in secs:
        for i in range(seg):
            t=i/seg*math.tau; q=2.4; cx,sz=math.cos(t),math.sin(t)
            k=(abs(cx)**q+abs(sz)**q)**(-1/q); vs.append((c[0]+cx*k*rx,c[1],c[2]+sz*k*rz)); W.append(w)
    p.v+=[Vector(v) for v in vs]
    for k in range(len(secs)-1):
        for i in range(seg): j=(i+1)%seg; p.f.append([o+k*seg+i,o+(k+1)*seg+i,o+(k+1)*seg+j,o+k*seg+j]); p.m.append(MN.index(secs[k+1][3]))
    if cap:
        p.f.append([o+i for i in range(seg)]); p.m.append(MN.index(secs[0][3])); e=o+(len(secs)-1)*seg; p.f.append([e+i for i in range(seg)][::-1]); p.m.append(MN.index(secs[-1][3]))
def rigid(fn,bone):
    a=len(p.v); fn(); W.extend([{bone:1}]*(len(p.v)-a))
loft([((0,.9,0),.1,.09,'jeans',{'hips':1}),((0,.94,0),.17,.115,'jeans',{'hips':1}),((0,1.03,0),.175,.12,'jeans',{'hips':1}),((0,1.05,0),.178,.123,'boot',{'hips':1}),((0,1.08,0),.178,.123,'boot',{'hips':.8,'spine':.2}),
 ((0,1.081,0),.19,.135,'vest',{'hips':.8,'spine':.2}),((0,1.16,.005),.188,.135,'vest',{'hips':.3,'spine':.7}),((0,1.21,.005),.19,.136,'vestS',{'spine':1}),((0,1.3,.005),.195,.138,'vest',{'spine':.5,'chest':.5}),((0,1.35,.005),.2,.14,'vestS',{'chest':1}),((0,1.42,.0),.2,.135,'vest',{'chest':1}),((0,1.48,-.005),.175,.115,'vest',{'chest':1}),((0,1.525,-.005),.1,.085,'shirt',{'chest':1}),((0,1.55,.0),.068,.068,'shirt',{'chest':.5,'neck':.5})],18)
loft([((0,1.52,0),.055,.058,'skin',{'neck':1}),((0,1.6,.01),.052,.056,'skin',{'neck':.5,'head':.5})],10)
loft([((0,1.585,.035),.03,.035,'skin',{'head':1}),((0,1.61,.03),.058,.07,'skin',{'head':1}),((0,1.65,.018),.071,.088,'skin',{'head':1}),((0,1.7,.01),.076,.096,'skin',{'head':1}),((0,1.735,.005),.079,.099,'skin',{'head':1}),((0,1.74,.003),.085,.104,'cap',{'head':1}),((0,1.785,.0),.08,.098,'cap',{'head':1}),((0,1.82,-.005),.055,.07,'cap',{'head':1}),((0,1.835,-.005),.015,.02,'cap',{'head':1})],16)
def face():
    p.box((0,1.747,.13),(.13,.012,.1),'cap',.005,rot=(.15,0,0)); p.box((0,1.673,.108),(.022,.045,.03),'skin',.008); p.box((0,1.643,.103),(.066,.016,.02),'hair',.006)
    p.box((0,1.69,-.055),(.15,.075,.09),'hair',.02)
    for s in(-1,1): p.box((s*.031,1.698,.0985),(.024,.012,.008),'eye',.003); p.box((s*.031,1.698,.103),(.01,.011,.004),'hair',0); p.box((s*.031,1.717,.102),(.034,.007,.008),'hair',0); p.box((s*.08,1.685,.0),(.014,.045,.03),'skin',.006)
rigid(face,'head')
for s,n in((1,'L'),(-1,'R')):
    x=s
    loft([((x*.155,1.475,0),.05,.062,'shirt',{'chest':.7,'arm'+n:.3}),((x*.195,1.46,0),.058,.064,'shirt',{'arm'+n:.8,'chest':.2}),((x*.21,1.38,0),.054,.058,'shirt',{'arm'+n:1}),((x*.222,1.25,0),.046,.05,'shirt',{'arm'+n:1}),((x*.23,1.18,0),.043,.047,'shirt',{'arm'+n:.5,'fore'+n:.5}),((x*.235,1.1,.005),.041,.044,'shirt',{'fore'+n:1}),((x*.246,.97,.015),.034,.037,'shirt',{'fore'+n:1}),((x*.247,.965,.015),.027,.03,'skin',{'fore'+n:1}),((x*.25,.915,.02),.023,.028,'skin',{'fore'+n:.5,'hand'+n:.5})],10)
    rigid(lambda:(p.box((x*.252,.865,.025),(.035,.09,.075),'vestS',.012),p.box((x*.254,.79,.03),(.03,.08,.068),'vestS',.012,rot=(-.15,0,0)),p.box((x*.24,.86,.072),(.026,.065,.026),'vestS',.01,rot=(.4,0,0))),'hand'+n)
    loft([((x*.09,.98,0),.09,.1,'jeans',{'hips':.6,'thigh'+n:.4}),((x*.098,.88,0),.088,.098,'jeans',{'thigh'+n:1}),((x*.102,.7,.003),.074,.082,'jeans',{'thigh'+n:1}),((x*.105,.56,.008),.062,.068,'jeans',{'thigh'+n:.75,'shin'+n:.25}),((x*.106,.5,.01),.06,.066,'jeans',{'thigh'+n:.3,'shin'+n:.7}),((x*.108,.4,.0),.058,.066,'jeans',{'shin'+n:1}),((x*.11,.27,-.008),.054,.06,'jeans',{'shin'+n:1}),((x*.11,.265,-.008),.06,.066,'boot',{'shin'+n:1}),((x*.11,.12,-.008),.055,.066,'boot',{'shin'+n:.7,'foot'+n:.3})],12)
    rigid(lambda:(p.box((x*.113,.075,.045),(.1,.1,.26),'boot',.03),p.box((x*.113,.018,.05),(.112,.036,.29),'sole',.01)),'foot'+n)
ob=build([p],ground=False)['sofor']; ob.parent=rig
gs={n:ob.vertex_groups.new(name=n) for n in B}
for i,w in enumerate(W):
    for n,k in w.items(): gs[n].add([i],k,'REPLACE')
ob.modifiers.new('Armature','ARMATURE').object=rig
rig.animation_data_create(); 
def clip(name,frames,fn,step=2):
    act=bpy.data.actions.new(name); rig.animation_data.action=act
    for b in rig.pose.bones: b.rotation_mode='QUATERNION'
    for f in range(0,frames+1,step):
        pose,off=fn(f/frames)
        for b in rig.pose.bones:
            r=pose.get(b.name,(0,0,0)); R=b.bone.matrix_local.to_quaternion()
            q=Quaternion((1,0,0),r[0])@Quaternion((0,0,1),r[1])@Quaternion((0,-1,0),r[2])      # oyun ekseni x,y,z -> blender
            b.rotation_quaternion=R.inverted()@q@R; b.keyframe_insert('rotation_quaternion',frame=f)
        h=rig.pose.bones['hips']; h.location=h.bone.matrix_local.to_3x3().inverted()@G(off); h.keyframe_insert('location',frame=f)
    t=rig.animation_data.nla_tracks.new(); t.name=name; st=t.strips.new(name,0,act); st.name=name; rig.animation_data.action=None; t.mute=True
s=math.sin; T=math.tau
# x dönüşü: + öne eğilme (kafa öne), uzuvda + geriye savrulma
def walk(A,K,E,lean,bob):
    def f(t):
        a=t*T; o={'spine':(lean,-.06*s(a),0),'chest':(lean*.5,.14*s(a),0),'head':(-lean,-.08*s(a),0),'hips':(0,.08*s(a),.03*s(a))}
        for sd,n in((0,'L'),(math.pi,'R')):
            q=a+sd; o['thigh'+n]=(-A*s(q)-.08,0,0); o['shin'+n]=(.08+K*max(0,math.cos(q))**1.3+.12*max(0,-math.cos(q)),0,0); o['foot'+n]=(.25*s(q)-.05,0,0)
            o['arm'+n]=(A*.8*s(q),0,(.09 if n=='L' else -.09)); o['fore'+n]=(-E-.2*max(0,-s(q)),0,0)
        return o,(0,bob*abs(math.cos(a))-bob,0)
    return f
clip('walk',30,walk(.52,.95,.25,.05,.035)); clip('run',20,walk(.85,1.6,1.35,.2,.07))
def idle(t):
    b=s(t*T); return {'chest':(.02*b,0,0),'spine':(.01*b,.03*s(t*T),0),'head':(-.02*b,.18*s(t*T*1),0),'armL':(.03*b,0,.1),'armR':(.03*b,0,-.1),'foreL':(-.2,0,0),'foreR':(-.2,0,0),'thighL':(0,0,.05),'thighR':(0,0,-.05)},(0,.004*b-.004,0)
clip('idle',90,idle,6)
def sit(t):
    b=s(t*T); return {'thighL':(-1.45,.1,.0),'thighR':(-1.45,-.1,0),'shinL':(1.1,0,0),'shinR':(1.1,0,0),'spine':(-.08+.01*b,0,0),'chest':(.02*b,0,0),'armL':(-.85,0,.12),'armR':(-.85,0,-.12),'foreL':(-.6,0,-.1),'foreR':(-.6,0,.1)},(0,0,0)
clip('sit',60,sit,6)
def wave(t):
    o,l=idle(t); o['armR']=(-.3,0,-2.5); o['foreR']=(0,0,-.35+.45*s(t*T*4)); return o,l
clip('wave',60,wave)
def work(t):
    a=s(t*T); return {'spine':(.35+.08*a,0,0),'chest':(.15,0,0),'armL':(-.9+.25*a,0,.05),'armR':(-.9+.25*a,0,-.05),'foreL':(-.7-.2*a,0,-.2),'foreR':(-.7-.2*a,0,.2),'thighL':(-.2,0,.06),'thighR':(-.2,0,-.06),'shinL':(.25,0,0),'shinR':(.25,0,0),'head':(-.2,0,0)},(0,-.02,-.03)
clip('work',40,work)
for b in rig.pose.bones: b.rotation_quaternion=(1,0,0,0); b.location=(0,0,0)
for o in bpy.context.selected_objects: o.select_set(False)
bpy.ops.export_scene.gltf(filepath=sys.argv[-1],export_format='GLB',export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_animations=True,export_animation_mode='NLA_TRACKS',export_yup=True,export_skins=True,export_force_sampling=True)
print('OK sofor',len(p.f))
