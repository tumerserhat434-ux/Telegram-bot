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
# Yıllanmış boya: güneşte solmuş üst yüzler, kenardan dökülen boya, astar halkası, pas akıntısı, girintide yağlı kir, eteğe sıçramış çamur, hafif ezikler.
# c: boya, dok: dökülme, akin: pas akıntısı, cam: çamur, sol: solma, astar: alttaki astar rengi, tabaka: dökülünce görünen (pas yerine çıplak çelik için 'celik')
def eski(n,c,r=.62,dok=1.,akin=1.,cam=1.,sol=1.,astar='6b4a3c',yag=1.,ezik=1.,metal=0,tex=None,ts=1.,ton=None):
    M=bpy.data.materials.new(n); M.use_nodes=True; t=M.node_tree; N=t.nodes; L=t.links; b=N['Principled BSDF']; tc=N.new('ShaderNodeTexCoord').outputs['Object']; b.inputs['Roughness'].default_value=.8
    def bag(i,v): L.new(v,i) if not isinstance(v,(int,float,tuple)) else setattr(i,'default_value',v)
    def olc(s): q=N.new('ShaderNodeMapping'); q.inputs['Scale'].default_value=s; L.new(tc,q.inputs[0]); return q.outputs[0]
    def nz(s,d=6,ro=.6,v=None): q=N.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=s; q.inputs['Detail'].default_value=d; q.inputs['Roughness'].default_value=ro; L.new(v or tc,q.inputs['Vector']); return q.outputs['Fac']
    def ss(v,a,b_,c_=0.,d=1.): q=N.new('ShaderNodeMapRange'); q.interpolation_type='SMOOTHSTEP'; bag(q.inputs['Value'],v); [bag(q.inputs[k],x) for k,x in(('From Min',a),('From Max',b_),('To Min',c_),('To Max',d))]; return q.outputs[0]
    def mt(op,x,y=0.,cl=True): q=N.new('ShaderNodeMath'); q.operation=op; q.use_clamp=cl; bag(q.inputs[0],x); bag(q.inputs[1],y); return q.outputs[0]
    ca=lambda *a:a[0] if len(a)==1 else mt('MULTIPLY',a[0],ca(*a[1:])); en=lambda *a:a[0] if len(a)==1 else mt('MAXIMUM',a[0],en(*a[1:])); ek=lambda x,y:mt('ADD',x,y)
    def mx(f,x,y,bt='MIX'):
        q=N.new('ShaderNodeMix'); q.data_type='RGBA'; q.blend_type=bt; bag(q.inputs[0],f); i=[s for s in q.inputs if s.type=='RGBA']; bag(i[0],x); bag(i[1],y); return [s for s in q.outputs if s.type=='RGBA'][0]
    ge=N.new('ShaderNodeNewGeometry'); sp=N.new('ShaderNodeSeparateXYZ'); L.new(ge.outputs['Position'],sp.inputs[0]); sn=N.new('ShaderNodeSeparateXYZ'); L.new(ge.outputs['Normal'],sn.inputs[0]); Z=sp.outputs['Z']; NZ=sn.outputs['Z']
    bv=N.new('ShaderNodeBevel'); bv.samples=4; bv.inputs['Radius'].default_value=.022; dt=N.new('ShaderNodeVectorMath'); dt.operation='DOT_PRODUCT'; L.new(bv.outputs[0],dt.inputs[0]); L.new(ge.outputs['Normal'],dt.inputs[1]); kn=mt('SUBTRACT',1.,dt.outputs['Value'])
    ao=N.new('ShaderNodeAmbientOcclusion'); ao.samples=5; ao.inputs['Distance'].default_value=.22; gir=ss(ao.outputs['AO'],.80,.25); a2=N.new('ShaderNodeAmbientOcclusion'); a2.samples=3; a2.inputs['Distance'].default_value=.03; dis=ss(a2.outputs['AO'],.45,.85)
    n0=nz(.9,3); n1=nz(2.6,6); n2=nz(11,8,.68); n3=nz(46,6,.7); n4=nz(5.2,6,.65); dik=ss(mt('ABSOLUTE',NZ),.75,.25); ust=ss(NZ,.25,.9)
    kv=ss(ca(kn,dis),.02,.16)
    ch=en(ca(kv,ss(ek(mt('MULTIPLY',n2,.7),mt('MULTIPLY',n1,.5)),.50,.64)),ca(ss(n2,.60,.635),ss(n1,.52,.62)),ca(ss(n3,.655,.69),ss(n4,.48,.62))); ch=mt('MULTIPLY',ch,min(1.,dok)) if dok<=1 else ss(ch,0.,1./dok)
    hl=ca(en(ca(kv,ss(n2,.36,.60)),ca(ss(n2,.54,.63),ss(n1,.46,.60)),ca(ss(n3,.58,.69),ss(n4,.42,.60))),min(1.,dok))
    ak=ca(ss(nz(1.,5,.6,olc((17,17,.55))),.53,.68),ss(n1,.40,.60),dik,akin*.85); is_=ca(ss(nz(1.,4,.6,olc((9,9,.35))),.50,.72),dik,.55)
    C=lin(c); g=C[0]*.21+C[1]*.72+C[2]*.07; k=lambda s,l:tuple((g+(x-g)*s)*l for x in C[:3])+(1,)
    if tex:
        f=foto(t,tex,'diff',ts,tc); 
        if ton: h=N.new('ShaderNodeRGBToBW'); L.new(f,h.inputs[0]); w=mt('MULTIPLY',h.outputs[0],ton); cc=N.new('ShaderNodeCombineColor'); [L.new(w,i) for i in cc.inputs[:3]]; f=mx(1.,cc.outputs[0],C,'MULTIPLY')
        col=f
    else:
        col=mx(ss(n0,.32,.68),k(.92,.74),k(1.,1.06)); col=mx(ca(ss(n4,.38,.68),.45),col,k(.72,.62)); sl=ca(en(ca(ust,.9),ca(ss(n1,.45,.72),.55)),sol,.75); col=mx(sl,col,tuple(min(1,x*.62+g*.35+.085) for x in C[:3])+(1,)); col=mx(ca(ss(n3,.40,.66),.22),col,k(.8,1.35))
        cz=ca(ss(nz(1.,2,.5,olc((3,70,70))),.655,.70),ss(n4,.50,.62),.5); col=mx(cz,col,k(.45,1.5))
    col=mx(ca(is_,.7),col,lin('2b231a')); col=mx(ca(ak,.9),col,mx(n2,lin('5b2d14'),lin('8a4a1e'))); col=mx(ca(hl,.8),col,mx(ss(n3,.4,.6),lin(astar),lin('7a4424')))
    pas=mx(.35,foto(t,'rusty_metal_02','diff',.7,tc),lin('4a2715')); col=mx(ch,col,pas)
    yg=ca(gir,ss(n4,.25,.62,.55,1.),yag,.86); col=mx(yg,col,lin('15120f'))
    # çamur: etekten yukarı seyrelir; benek benek sıçramış, kurumuş
    yu=ss(Z,1.55,.25); dg=mt('ADD',mt('MULTIPLY',mt('SUBTRACT',n1,.5,False),1.5,False),mt('MULTIPLY',mt('SUBTRACT',n2,.5,False),.55,False),False); cm=en(ca(ss(mt('ADD',yu,dg,False),.42,.92),.90),ca(ss(ek(ca(ss(Z,2.3,.5),.22),n3),.76,.80),ss(n4,.45,.6),.7),ca(ust,ss(n1,.36,.62,.18,.62))); cm=ca(cm,cam)
    col=mx(cm,col,mx(ss(n3,.35,.65),lin('3d3022'),mx(n1,lin('5d4a35'),lin('7b6a52')))); L.new(col,b.inputs['Base Color'])
    B=N.new('ShaderNodeBump'); B.inputs['Strength'].default_value=.75; B.inputs['Distance'].default_value=.0035; h=mt('ADD',mt('SUBTRACT',mt('MULTIPLY',n3,.22),mt('MULTIPLY',ch,.75),False),mt('MULTIPLY',cm,mt('MULTIPLY',n2,1.1)),False)
    if tex: q=foto(t,tex,'disp',ts,tc,True) if os.path.exists(f'{A}/{tex}/1k/{tex}_disp_1k.jpg') else f; h=mt('ADD',h,mt('MULTIPLY',q,1.6),False)
    L.new(h,B.inputs['Height']); B2=N.new('ShaderNodeBump'); B2.inputs['Strength'].default_value=.55*ezik; B2.inputs['Distance'].default_value=.05; L.new(nz(1.9,2,.4),B2.inputs['Height']); L.new(B2.outputs[0],B.inputs['Normal']); L.new(B.outputs[0],b.inputs['Normal'])
    R=en(mt('ADD',mt('MULTIPLY',n4,.24),r-.12),ca(en(ch,cm,ca(hl,.8)),.93)); R=mt('SUBTRACT',R,ca(yg,ss(n1,.5,.7),.30)); cc=N.new('ShaderNodeCombineColor'); L.new(R,cc.inputs[0]); L.new(ca(mt('SUBTRACT',1.,en(ch,cm,hl)),float(metal)),cc.inputs[1]); cc.inputs[2].default_value=0; e=N.new('ShaderNodeEmission'); e.name='rm'; L.new(cc.outputs[0],e.inputs[0])
    MT[n]=M; return M
