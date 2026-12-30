# Microsoft Rocketbox (MIT) işçi avatarları + hareket yakalama klipleri -> tek GLB
# kullanım: python insan.py <rocketbox dosyaları klasörü> <çıktı.glb>
import bpy,sys,os,math
from mathutils import Matrix,Vector,Quaternion
R,OUT=sys.argv[-2:]; bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; S.render.fps=30
def imp(f):
    a=set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=os.path.join(R,f)); return [o for o in bpy.data.objects if o not in a]
FACE='Eye Jaw Lip Tongue Mouth Masseter Caninus Eyebrow Cheek Nose'.split()
def avatar(n,name,drop,sz):
    ob=imp(f'Construction_Male_0{n}.fbx'); rig=next(o for o in ob if o.type=='ARMATURE'); me=next(o for o in ob if o.type=='MESH')
    if rig.animation_data: rig.animation_data_clear()
    # malzemeye göre maske/cam at
    d=me.data; mi=[i for i,m in enumerate(d.materials) if any(k in m.name for k in drop)]
    import bmesh; b=bmesh.new(); b.from_mesh(d); bmesh.ops.delete(b,geom=[f for f in b.faces if f.material_index in mi],context='FACES')
    if n==1:   # kaynak siperi: baret malzemesinde, yüzün önünde kalan ayrık parçalar
        b.faces.ensure_lookup_table(); hel=next(i for i,m in enumerate(d.materials) if 'helmet' in m.name); seen=set(); isl=[]
        for f in b.faces:
            if f.material_index!=hel or f in seen: continue
            st=[f]; seen.add(f); g=[]
            while st:
                q=st.pop(); g.append(q)
                for e in q.edges:
                    for h in e.link_faces:
                        if h not in seen and h.material_index==hel: seen.add(h); st.append(h)
            isl.append(g)
        kill=[]
        for g in isl:
            if len(g)<120: kill+=g
        bmesh.ops.delete(b,geom=kill,context='FACES')
    b.to_mesh(d); b.free()
    # yüz kemiklerinin ağırlığını kafaya aktar
    vg=me.vertex_groups; hd=vg['Bip01 Head'].index; fi={g.index for g in vg if any(k in g.name for k in FACE)}
    for v in d.vertices:
        w=sum(g.weight for g in v.groups if g.group in fi)
        if w>0: vg[hd].add([v.index],w,'ADD')
    for g in [g for g in vg if g.index in fi]: vg.remove(g)
    bpy.context.view_layer.objects.active=rig; bpy.ops.object.mode_set(mode='EDIT')
    for e in [e for e in rig.data.edit_bones if any(k in e.name for k in FACE)]: rig.data.edit_bones.remove(e)
    bpy.ops.object.mode_set(mode='OBJECT')
    for m in d.materials:
        k=m.name.split('_')[1]
        if k not in sz: continue
        m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); p=nt.nodes.new('ShaderNodeBsdfPrincipled'); o=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(p.outputs[0],o.inputs[0]); p.inputs['Metallic'].default_value=0
        p.inputs['Roughness'].default_value={'body':.86,'head':.56,'helmet':.38,'tools':.7}.get(k,.8)
        for t in('color','normal'):
            f=os.path.join(R,f'{m.name}_{t}.tga')
            if not os.path.exists(f): continue
            im=bpy.data.images.load(f); s=sz[k]; im.scale(s,s*im.size[1]//im.size[0]); im.pack(); x=nt.nodes.new('ShaderNodeTexImage'); x.image=im
            if t=='color': nt.links.new(x.outputs[0],p.inputs['Base Color'])
            else:
                im.colorspace_settings.name='Non-Color'; q=nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(x.outputs[0],q.inputs['Color']); nt.links.new(q.outputs[0],p.inputs['Normal'])
        m.name=k+'_'+name
    for o in ob:
        if o not in(rig,me): bpy.data.objects.remove(o)
    rig.name=name; me.name=name+'_ag'; rig.location=(0,0,0); rig.rotation_mode='QUATERNION'; return rig,me
SZ={'body':1024,'head':512,'helmet':256,'tools':256}
A=[avatar(1,'isci1',['opacity'],SZ),avatar(7,'isci7',[],{**SZ,'body':512,'head':256}),avatar(8,'isci8',[],{**SZ,'body':512,'head':256})]
rig=A[0][0]; bpy.context.view_layer.update()
order=[b.name for b in rig.data.bones]; rest={b.name:b.matrix_local.copy() for b in rig.data.bones}; par={b.name:b.parent.name if b.parent else None for b in rig.data.bones}
RW=rig.matrix_world.copy(); print('rig dünya',RW)
CL=[('idle','m_idle_neutral_02',3,8),('walk','m_walk_neutral',2,0),('run','m_run_neutral',1,0),('sit','m_sit_chair_idle_neutral_01',6,6),('wave','m_wave_01',2,0),('work','m_work_mid',3,8),('konus','m_gestic_talk_neutral_01',3,8)]
for b in rig.pose.bones: b.rotation_mode='QUATERNION'
rig.animation_data_create()
for name,f,step,mx in CL:
    ob=imp(f+'.max.fbx'); src=next(o for o in ob if o.type=='ARMATURE'); act=src.animation_data.action; a,z=(int(round(v)) for v in act.frame_range)
    if mx: z=min(z,a+mx*30)
    fr=list(range(a,z+1,step)); P=[]
    for t in fr:
        S.frame_set(t); W=src.matrix_world.copy(); q={}
        for n in order: q[n]=(W@src.pose.bones[n].matrix)
        P.append(q)
    # döngü değilse son kareleri başa karıştır
    hip=[p['Bip01 Pelvis'].to_translation() for p in P]; print(name,f,a,z,'kalça',[round(v,3) for v in hip[0]],[round(v,3) for v in hip[-1]],'ayak',round(min(min(p[k].to_translation().z for k in('Bip01 L Foot','Bip01 R Foot')) for p in P),3))
    n=len(P); drift=(hip[-1]-hip[0]) if name in('walk','run') else Vector(); ctr=Vector((hip[0].x,hip[0].y,0)) if name in('walk','run') else Vector((sum(h.x for h in hip)/n,sum(h.y for h in hip)/n,0))
    if name=='sit': ctr.z=hip[0].z-.98
    L=[]
    for i,p in enumerate(P):
        l={}
        for b in order:
            m=(P[i][par[b]].inverted()@p[b]) if par[b] else p[b]; l[b]=[m.to_quaternion(),m.to_translation()]
        l['Bip01 Pelvis'][1]=l['Bip01 Pelvis'][1]-ctr-drift*(i/(n-1)); L.append(l)
    if mx or name in('wave',):
        K=min(12,n//4)
        for i in range(K):
            w=(i+1)/(K+1); j=n-K+i
            for b in order: L[j][b][0]=L[j][b][0].slerp(L[0][b][0],w); L[j][b][1]=L[j][b][1].lerp(L[0][b][1],w)
        L.append(L[0]); fr.append(fr[-1]+step)
    ac=bpy.data.actions.new(name); rig.animation_data.action=ac
    RI=RW.inverted(); son={}
    for i,l in enumerate(L):
        for b in order:
            pb=rig.pose.bones[b]
            if par[b]: rl=(rest[par[b]].inverted()@rest[b]); q=rl.to_quaternion().inverted()@l[b][0]
            else:
                m=RI@Matrix.LocRotScale(l[b][1],l[b][0],Vector((.01,.01,.01))); bm=rest[b].inverted()@m; q=bm.to_quaternion(); pb.location=bm.to_translation(); pb.keyframe_insert('location',frame=(fr[i]-fr[0]))
            if b in son: q.make_compatible(son[b])        # işaret değişirse ara kareler bozulur, bacak savrulur
            son[b]=q.copy(); pb.rotation_quaternion=q; pb.keyframe_insert('rotation_quaternion',frame=(fr[i]-fr[0]))
    if name=='sit':   # eller direksiyona: iki kemikli IK pişir
        for t in range(0,fr[-1]-fr[0]+1,step):
            S.frame_set(t); bpy.context.view_layer.update()
            for s,sd in((1,'L'),(-1,'R')):
                U,F,H=(rig.pose.bones[f'Bip01 {sd} {x}'] for x in('UpperArm','Forearm','Hand')); tg=Vector((s*.19,-.47,1.2)); W=lambda x:(RW@x.matrix).to_translation()
                a0,b0,c0=W(U),W(F),W(H); la,lb=(b0-a0).length,(c0-b0).length; d=min((tg-a0).length,la+lb-.004); ax=(tg-a0).normalized(); k=(la*la-lb*lb+d*d)/(2*d); h=math.sqrt(max(0,la*la-k*k)); pole=Vector((s*.55,.1,-1)); pole=(pole-ax*pole.dot(ax)).normalized(); el=a0+ax*k+pole*h
                for bn,fr0,to in((U,b0-a0,el-a0),):
                    dq=fr0.rotation_difference(to); m=RW@bn.matrix; m=Matrix.LocRotScale(m.to_translation(),dq@m.to_quaternion(),m.to_scale()); bn.matrix=RI@m; bpy.context.view_layer.update()
                b1,c1=W(F),W(H); dq=(c1-b1).rotation_difference(tg-b1); m=RW@F.matrix; F.matrix=RI@Matrix.LocRotScale(m.to_translation(),dq@m.to_quaternion(),m.to_scale()); bpy.context.view_layer.update()
                for x in(U,F): x.keyframe_insert('rotation_quaternion',frame=t)
    tr=rig.animation_data.nla_tracks.new(); tr.name=name; st=tr.strips.new(name,0,ac); st.name=name; rig.animation_data.action=None; tr.mute=True
    for o in ob: bpy.data.objects.remove(o)
for r,_ in A:
    for b in r.pose.bones: b.matrix_basis=Matrix()
for o in S.objects: o.select_set(False)
S.frame_set(0)
bpy.ops.export_scene.gltf(filepath=OUT,export_format='GLB',export_animations=True,export_animation_mode='NLA_TRACKS',export_yup=True,export_skins=True,export_force_sampling=False,export_optimize_animation_size=True,export_image_format='WEBP',export_image_quality=80,export_vertex_color='NONE',export_tangents=False,export_morph=False,export_def_bones=False)
print('OK',os.path.getsize(OUT))
