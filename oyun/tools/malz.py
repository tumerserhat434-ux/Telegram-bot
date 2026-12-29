# Pişirilecek malzemeler: Poly Haven fotoğraf dokusu (kutu izdüşüm) + kenar aşınması + pas + çamur tozu (dorse.py ve istasyon.py kullanır)
# önce: malz.kok(<doku kökü>)
from pisir import *
import os
A=''
def kok(a): global A; A=a
def foto(t,n,kind,sc_,co,nc=False,don=0):
    q=t.nodes.new('ShaderNodeTexImage'); p=f'{A}/{n}/1k/{n}_{kind}_1k.jpg'; q.image=bpy.data.images.load(p,check_existing=True); q.projection='BOX'; q.projection_blend=.15
    if nc: q.image.colorspace_settings.name='Non-Color'
    m=t.nodes.new('ShaderNodeMapping'); m.inputs['Scale'].default_value=(1/sc_,)*3; m.inputs['Rotation'].default_value=(0,0,don); t.links.new(co,m.inputs[0]); t.links.new(m.outputs[0],q.inputs[0]); return q.outputs[0]
def mat(n,c,r=.5,m=0,tex=None,ts=1.,guc=.6,pas=.5,boya=0,ton=None,kir_=1.):
    M=bpy.data.materials.new(n); M.use_nodes=True; t=M.node_tree; N=t.nodes; L=t.links; b=N['Principled BSDF']; tc=N.new('ShaderNodeTexCoord').outputs['Object']; b.inputs['Roughness'].default_value=.8
    def nz(s,d=8,ro=.6): q=N.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=s; q.inputs['Detail'].default_value=d; q.inputs['Roughness'].default_value=ro; L.new(tc,q.inputs['Vector']); return q.outputs['Fac']
    def mr(v,a,b_,c_=0,d=1): q=N.new('ShaderNodeMapRange'); q.interpolation_type='SMOOTHSTEP'; L.new(v,q.inputs['Value']); [setattr(q.inputs[k],'default_value',x) for k,x in(('From Min',a),('From Max',b_),('To Min',c_),('To Max',d))]; return q.outputs[0]
    def mt(op,x,y):
        q=N.new('ShaderNodeMath'); q.operation=op; q.use_clamp=op!='MULTIPLY'
        for i,v in enumerate((x,y)): (L.new(v,q.inputs[i]) if not isinstance(v,(int,float)) else setattr(q.inputs[i],'default_value',v))
        return q.outputs[0]
    def mx(f,x,y,bt='MIX'):
        q=N.new('ShaderNodeMix'); q.data_type='RGBA'; q.blend_type=bt
        for k,v in(('Factor',f),('A',x),('B',y)): 
            i=q.inputs[k] if k!='Factor' else q.inputs[0]; i=[s for s in q.inputs if s.name==k and (s.type=='RGBA' if k!='Factor' else s.type=='VALUE')][0]; (L.new(v,i) if not isinstance(v,(int,float,tuple)) else setattr(i,'default_value',v))
        return [s for s in q.outputs if s.type=='RGBA'][0]
    ge=N.new('ShaderNodeNewGeometry'); sp=N.new('ShaderNodeSeparateXYZ'); L.new(ge.outputs['Position'],sp.inputs[0]); sn=N.new('ShaderNodeSeparateXYZ'); L.new(ge.outputs['Normal'],sn.inputs[0])
    col=lin(c); n1=nz(2.3); n2=nz(19,10,.7); n3=nz(75,6)
    if tex:
        dn=math.pi/2 if 'plank' in tex else 0; f=foto(t,tex,'diff',ts,tc,False,dn); 
        if ton: g=N.new('ShaderNodeRGBToBW'); L.new(f,g.inputs[0]); q=N.new('ShaderNodeMath'); q.operation='MULTIPLY'; L.new(g.outputs[0],q.inputs[0]); q.inputs[1].default_value=ton; cc=N.new('ShaderNodeCombineColor'); [L.new(q.outputs[0],i) for i in cc.inputs[:3]]; f=mx(1.,cc.outputs[0],col,'MULTIPLY')
        col=f
    else: col=mx(mr(n1,.3,.75,0,.55),col,tuple(x*.72 for x in col[:3])+(1,)); col=mx(mr(n3,.35,.7,0,.18),col,tuple(min(1,x*1.7+.01) for x in lin(c)[:3])+(1,))
    # pas: dışbükey kenarlar + gürültü lekeleri; altında fotoğraf pası
    ed=mr(ge.outputs['Pointiness'],.53,.62); ch=mt('ADD',mt('MULTIPLY',ed,mr(n2,.50,.62)),mt('MULTIPLY',mr(n2,.655,.69),mr(n1,.60,.70))); ch=mt('MULTIPLY',ch,pas)
    ru=mx(.6,foto(t,'rusty_metal_02','diff',.9,tc),lin('5a3018')); col=mx(ch,col,ru) if pas else col
    ak=N.new('ShaderNodeTexNoise'); ak.inputs['Scale'].default_value=9; mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,.06); L.new(tc,mp.inputs[0]); L.new(mp.outputs[0],ak.inputs['Vector']); kir=mt('MULTIPLY',mr(ak.outputs['Fac'],.52,.72),.30)      # akıntı izi
    al=mt('MULTIPLY',mr(sp.outputs['Z'],1.25,.35),mr(n1,.25,.7,.35,.95)); du=mt('MULTIPLY',mr(sn.outputs['Z'],.4,.95),mr(n2,.4,.62,.1,.45)); toz=mt('MULTIPLY',mt('MAXIMUM',mt('MAXIMUM',al,du),kir),.62 if not tex or 'plank' not in tex else .22); toz=mt('MULTIPLY',toz,kir_)
    col=mx(toz,col,mx(n2,lin('4a3a29'),lin('7a654b'))); L.new(col,b.inputs['Base Color'])
    if tex:
        nm=N.new('ShaderNodeNormalMap')
        h=foto(t,tex,'disp',ts,tc,True,dn) if os.path.exists(f'{A}/{tex}/1k/{tex}_disp_1k.jpg') else f; B=N.new('ShaderNodeBump'); B.inputs['Strength'].default_value=guc; B.inputs['Distance'].default_value=.006; L.new(h,B.inputs['Height']); L.new(B.outputs[0],b.inputs['Normal'])
    else: B=N.new('ShaderNodeBump'); B.inputs['Strength'].default_value=.35; B.inputs['Distance'].default_value=.0016; L.new(mt('SUBTRACT',mt('MULTIPLY',n3,.35),ch),B.inputs['Height']); L.new(B.outputs[0],b.inputs['Normal'])
    # pürüz / metal / boya maskesi (ışıma olarak pişer)
    R=mt('MAXIMUM',mt('ADD',mt('MULTIPLY',n2,.18),r-.09),mt('MULTIPLY',mt('MAXIMUM',ch,toz),.92)); kl=mt('SUBTRACT',1.,mt('MAXIMUM',ch,toz)); cc=N.new('ShaderNodeCombineColor'); L.new(R,cc.inputs[0]); L.new(mt('MULTIPLY',kl,m),cc.inputs[1]); L.new(mt('MULTIPLY',kl,boya),cc.inputs[2]); e=N.new('ShaderNodeEmission'); e.name='rm'; L.new(cc.outputs[0],e.inputs[0])
    MT[n]=M; return M
