import sys,os; sys.path.insert(0,os.path.dirname(__file__))
from kit import *
P=[]
def part(*a,**k): p=Part(*a,**k); P.append(p); return p
def tyre(p,r,w,x,rimmat,lug=.03,n=22,seg=44,rim=.56,bolts=10,side=1):
    h=w/2; R=r-lug
    p.lathe([(x-h*.72,r*rim),(x-h,r*(rim+.1)),(x-h*1.02,R*.84),(x-h*.9,R*.965),(x-h*.7,R),(x+h*.7,R),(x+h*.9,R*.965),(x+h*1.02,R*.84),(x+h,r*(rim+.1)),(x+h*.72,r*rim)],'rubber',seg)
    for i in range(n):        # çamur dişleri: gerçek geometri (displacement)
        for s in(-1,1):
            t=(i+(.5 if s>0 else 0))/n*math.tau; m=p.xf
            p.xf=m@Matrix.Rotation(t,4,'X'); p.box((x+s*h*.5,R+lug*.35,0),(h*.92,lug*1.3,r*.13),'rubber',0,rot=(0,s*.42,0)); p.xf=m
    o=x+side*h*.55
    q=[(x+side*h*.74,r*rim*1.03),(x+side*h*.76,r*rim*.95),(o,r*rim*.9),(o+side*.015,r*rim*.98),(o,r*rim*.8),(o-side*.05,r*rim*.62),(o-side*.03,r*.2),(o+side*.05,r*.17),(o+side*.06,0.001)]
    p.lathe(q if side<0 else q[::-1],rimmat,32,auto=False); p.lathe([(x-side*h*.74,r*rim*1.03),(x-side*h*.5,r*rim*.92),(x,r*rim*.9),(x+.001,.001)][::(1 if side>0 else -1)],'frame',24,auto=False)
    for i in range(8):        # jant pencereleri
        t=(i+.5)/8*math.tau; c=(o-side*.022,math.cos(t)*r*rim*.72,math.sin(t)*r*rim*.72); p.rod(c,(c[0]+side*.004,c[1],c[2]),r*.055,'dark',10)
    for i in range(bolts):
        t=i/bolts*math.tau; c=(o-side*.03,math.cos(t)*r*.27,math.sin(t)*r*.27); p.rod(c,(c[0]+side*.035,c[1],c[2]),.014,'chrome',6)
w=part('wheel_truck'); tyre(w,.52,.34,0,'rim')
w=part('wheel_dual'); tyre(w,.52,.29,.18,'rim'); tyre(w,.52,.29,-.16,'frame',bolts=0)
# fotoğraf jantlı tırlar için yalnız lastik (dış yüz ayrı ağda)
def tyre0(p,r,w,x):
    h=w/2; R=r-.028
    p.lathe([(x-h*.72,r*.56),(x-h,r*.66),(x-h*1.02,R*.84),(x-h*.9,R*.965),(x-h*.7,R),(x+h*.7,R),(x+h*.9,R*.965),(x+h*.98,R*.84),(x+h*.9,r*.6),(x+h*.2,r*.55),(x+h*.2,.001)],'rubber',40)
    for i in range(24):
        for s in(-1,1):
            t=(i+(.5 if s>0 else 0))/24*math.tau; m=p.xf
            p.xf=m@Matrix.Rotation(t,4,'X'); p.box((x+s*h*.5,R+.01,0),(h*.92,.036,r*.13),'rubber',0,rot=(0,s*.42,0)); p.xf=m
    p.lathe([(x-h*.6,.001),(x-h*.6,r*.57)],'frame',20,auto=False)
w=part('tekerF'); tyre0(w,.52,.32,0)
w=part('tekerR'); tyre0(w,.52,.29,.125); tyre0(w,.52,.29,-.2)
w=part('wheel_forkF'); tyre(w,.36,.26,0,'yellow',.02,16,32,.5,6)
w=part('wheel_forkR'); tyre(w,.28,.2,0,'yellow',.015,14,28,.5,6)
w=part('wheel_loader'); tyre(w,.78,.58,0,'yellow',.055,18,44,.5,12)

def cab(pre,z0,fairing,body):
    """Öne çekik kabin: panellerden kurulu, içi gerçek (koltuk, gösterge, direksiyon)."""
    b=body; zf=z0+1.05; zb=z0-1.0; X=1.22; yb=1.12; yw=1.98; yt=3.0; zt=zf-.2
    b.box((0,yb,z0),(2.4,.08,2.0),'plastic'); b.box((0,yb+.05,z0),(2.3,.02,1.9),'rug',0)
    b.box((0,(yb+yt)/2,zb),(2.44,yt-yb,.06),'paint',.02)                       # arka duvar
    b.box((0,2.35,zb+.05),(2.3,1.2,.04),'trim',.01)
    b.prism([(zb,yt-.04),(zb,yt+.16),(z0-.2,yt+.24),(zt-.1,yt+.13),(zt+.06,yt-.03)],-X,X,'paint',.045,14)      # tavan
    b.box((0,yt-.06,z0-.1),(2.2,.03,1.6),'trim',.01)
    b.prism([(zf-.05,yb-.1),(zf+.05,yb),(zf+.05,yw-.12),(zf-.03,yw),(zf-.12,yw),(zf-.12,yb-.1)],-X,X,'paint',.035,14)          # ön panel
    for s in(-1,1):
        b.slab([(s*(X-.0),yw-.05,zf-.02),(s*(X-.13),yw-.05,zf+.0),(s*(X-.15),yt+.03,zt-.0),(s*(X-.0),yt+.03,zt-.06)],.07,'paint')  # A direği
        b.box((s*(X-.03),2.05,zb+.17),(.07,1.95,.34),'paint',.015)               # B direği
        b.box((s*(X-.03),yb+.03,z0+.1),(.06,.14,1.9),'paint',.01)
    # ızgara, tampon, farlar
    b.prism([(zf+.03,1.3),(zf+.075,1.32),(zf+.075,1.86),(zf+.03,1.9)],-.86,.86,'black',.02,10)
    for i in range(7): b.prism([(zf+.06,1.345+i*.072),(zf+.115,1.352+i*.072),(zf+.1,1.385+i*.072),(zf+.06,1.39+i*.072)],-.82,.82,'chrome' if i in(0,6) else 'plastic',.006,10)
    for x in(-.5,-.17,.17,.5): b.box((x,1.6,zf+.085),(.022,.5,.03),'black',.004)
    b.lathe([(0,.001),(.02,.075),(.03,.085),(.0,.095)],'chrome',20,'z',(0,1.6,zf+.11))
    b.prism([(zf-.45,.48),(zf+.16,.46),(zf+.25,.58),(zf+.24,.98),(zf+.1,1.08),(zf-.45,1.08)],-1.24,1.24,'plastic',.04,14)
    b.prism([(zf+.22,1.0),(zf+.28,1.0),(zf+.28,1.04),(zf+.14,1.07)],-1.0,1.0,'paint',.012,12)
    b.box((0,.66,zf+.24),(1.0,.2,.03),'dark',.01); b.box((0,.88,zf+.245),(.56,.13,.02),'white',.004)
    for i in range(3): b.box((0,.6+i*.06,zf+.262),(.98,.018,.02),'frame',.004)
    for s in(-1,1):
        b.box((s*.9,.8,zf+.235),(.6,.27,.09),'chrome',.03); b.box((s*.9,.8,zf+.262),(.55,.225,.06),'black',.02)
        for x,q in((.77,.098),(1.0,.085)): b.lathe([(-.03,q*1.12),(.012,q*1.1),(.012,q),(-.02,q*.96)],'chrome',18,'z',(s*x,.8,zf+.29)); b.lathe([(.0,q*.98),(.02,q*.7),(.026,.001)],'head',18,'z',(s*x,.8,zf+.285))
        b.box((s*1.16,.8,zf+.24),(.09,.2,.09),'sigL' if s>0 else 'sigR',.02); b.rod((s*.62,.6,zf+.21),(s*.62,.6,zf+.27),.055,'head',14)
        b.rod((s*.4,.55,zf+.2),(s*.4,.55,zf+.33),.028,'red',8)
        b.prism([(zf-.04,1.32),(zf+.07,1.34),(zf+.07,1.84),(zf-.04,1.9)],s*.98 if s>0 else -1.1,1.1 if s>0 else -.98,'black',.012)   # köşe hava deflektörü
        # çamurluk + basamak
        for k in range(7):
            a=math.radians(-15+k*30); a2=a+math.radians(30); r=.66; zc=z0+.1
            b.slab([(s*1.25,.52+math.sin(a)*r,zc+math.cos(a)*r),(s*1.25,.52+math.sin(a2)*r,zc+math.cos(a2)*r),(s*.82,.52+math.sin(a2)*r,zc+math.cos(a2)*r),(s*.82,.52+math.sin(a)*r,zc+math.cos(a)*r)],-.03*s,'plastic')
        # aynalar
        b.rod((s*1.2,2.75,zf-.1),(s*1.46,2.72,zf+.08),.018,'black',6); b.rod((s*1.2,2.1,zf-.1),(s*1.46,2.14,zf+.08),.018,'black',6)
        b.box((s*1.47,2.44,zf+.08),(.2,.56,.1),'black',.03); b.box((s*1.47,2.44,zf+.025),(.16,.48,.01),'winglass',0)
        b.box((s*1.0,yt+.2,zt-.16),(.16,.06,.08),'beacon',.02)
    # güneşlik + korna boruları
    b.prism([(zt+.0,yt+.12),(zt+.02,yt+.14),(zt+.3,yt-.06),(zt+.28,yt-.09)],-1.12,1.12,'black',.006,12)
    for x in(-.78,-.27,.27,.78): b.lathe([(-.09,.02),(-.05,.095),(.03,.105),(.035,.095)],'chrome',18,'z',(x,yt+.3,zt+.02)); b.lathe([(.0,.098),(.025,.06),(.03,.001)],'head',18,'z',(x,yt+.3,zt+.02)); b.rod((x,yt+.1,zt-.04),(x,yt+.22,zt-.02),.015,'black',6)
    b.rod((-1.0,yt+.19,zt-.05),(1.0,yt+.19,zt-.05),.018,'chrome',8)
    for x in(-.35,-.55): b.rod((x,yt+.3,z0-.3),(x,yt+.3,z0+.25),.02,'chrome',8,.06)
    if fairing:
        b.prism([(zb,yt+.12),(zb,yt+.72),(zb+.35,yt+.74),(zt-.35,yt+.2),(zt-.3,yt+.14)],-1.08,1.08,'paint',.07,10)
        b.box((0,yt+.5,z0-.02),(1.2,.1,.02),'white',0,rot=(-.5,0,0))
    # iç mekân
    b.prism([(zf-.12,1.5),(zf-.12,2.02),(zf-.35,2.03),(zf-.55,1.93),(zf-.55,1.72),(zf-.4,1.5)],-1.14,1.14,'plastic',.02)
    b.prism([(zf-.5,1.9),(zf-.4,2.14),(zf-.3,2.14),(zf-.3,1.95)],.22,1.0,'black',.02); b.quad([(.94,1.93,zf-.505),(.28,1.93,zf-.505),(.28,2.11,zf-.425),(.94,2.11,zf-.425)],'dash')
    b.box((-.1,1.8,zf-.56),(.34,.2,.02),'dash',.005); b.box((0,1.45,z0+.3),(.3,.5,.5),'plastic',.03)
    b.rod((.12,1.6,z0+.12),(.12,1.86,z0+.08),.014,'chrome',6); b.rod((.12,1.84,z0+.08),(.12,1.92,z0+.08),.035,'black',8)
    for x in(.58,-.58):
        b.box((x,1.32,z0-.28),(.42,.3,.42),'black',.03); b.box((x,1.52,z0-.25),(.52,.15,.52),'seat',.05); b.box((x,1.95,z0-.52),(.5,.8,.14),'seat',.05,rot=(-.12,0,0)); b.box((x,2.46,z0-.58),(.28,.2,.1),'seat',.04)
    b.box((0,1.55,zb+.2),(2.2,.12,.34),'rug',.04)
    st=part(pre+'_steer',(.58,1.97,z0+.38),body.name); m=Matrix.Rotation(math.radians(-28),4,'X'); st.xf=Matrix.Identity(4)
    n=20; R=.25
    for i in range(n):
        a,c=i/n*math.tau,(i+1)/n*math.tau; st.rod((math.cos(a)*R,0,math.sin(a)*R),(math.cos(c)*R,0,math.sin(c)*R),.018,'black',6,cap=False)
    for a in(0,2.3,3.98): st.rod((0,-.03,0),(math.sin(a)*R,0,-math.cos(a)*R),.016,'plastic',6)
    st.rod((0,-.06,0),(0,.0,0),.07,'plastic',12); b.rod((.58,1.6,z0+.62),(.58,1.95,z0+.4),.035,'plastic',8)
    # camlar
    g=part(pre+'_glass',(0,0,0),body.name)
    for i in range(12):
        u,v=1-i/6,1-(i+1)/6; g.quad([(u*(X-.12),yw-.03,zf-.02),(v*(X-.12),yw-.03,zf-.02),(v*(X-.14),yt+.02,zt-.02),(u*(X-.14),yt+.02,zt-.02)],'glass')
    # ön yüz kavisi: köşeler geriye döner
    for q in(b,g):
        for i,p in enumerate(q.v):
            w=min(1,max(0,(p.z-(zt-.32 if p.y>2.7 else zf-.34))/.22)); x=min(1.05,abs(p.x)/X); q.v[i]=Vector((p.x,p.y,p.z-w*.19*x**4))
    for s in(-1,1):
        n='L' if s>0 else 'R'
        d=part(pre+'_door'+n,(s*X,0,zf-.16),body.name); zz=1.5
        d.box((-s*.03,(yb+yw)/2+.05,-zz/2),(.06,yw-yb-.02,zz),'paint',.02); d.box((-s*.07,(yb+yw)/2,-zz/2),(.03,yw-yb-.12,zz-.1),'trim',.01)
        d.box((s*.015,yw-.1,-zz+.16),(.03,.05,.2),'chrome',.01); d.box((-s*.03,yt-.02,-zz/2-.06),(.05,.06,zz-.12),'paint',.01); d.box((-s*.03,(yw+yt)/2,-zz+.03),(.05,yt-yw,.06),'paint',.01)
        d.box((0,1.5,-zz/2-.1),(.012,.12,1.1),'white',0)
        dg=part(pre+'_door'+n+'_glass',(0,0,0),d.name); q=[(-s*.03,yw,-.02),(-s*.03,yw,-zz+.05),(-s*.03,yt-.04,-zz+.05),(-s*.03,yt-.04,-.2)]; dg.quad(q if s>0 else q[::-1],'glass')
        for k in range(2): b.box((s*1.12,.55+k*.32,z0-.62 if 0 else z0+.92),(.26,.04,.34),'steel',.01)
    for i,x in enumerate((.75,-.1)):
        wp=part(pre+'_wiper%d'%i,(x,yw+.0,zf+.03),body.name); wp.rod((0,0,0),(-.62,.12,-.02),.01,'black',5); wp.box((-.5,.2,-.03),(.62,.025,.015),'black',0,rot=(0,0,-.19))
def chassis(b,z1,z2,axles,r=.52):
    for s in(-1,1):
        b.box((s*.42,.92,(z1+z2)/2),(.09,.26,z1-z2),'frame',.015)
    for z in[z2+.1]+[z2+.9+i*1.1 for i in range(int((z1-z2-1)/1.1))]: b.box((0,.92,z),(.8,.14,.1),'frame',.01)
    for z in axles:
        b.rod((-.85,r,z),(.85,r,z),.075,'frame',10); b.lathe([(-.2,.02),(-.16,.15),(0,.22),(.16,.15),(.2,.02)],'frame',14,c=(0,r,z))
        for s in(-1,1):
            b.box((s*.62,.68,z),(.08,.05,1.0),'steel',.01); b.box((s*.62,.63,z),(.08,.04,.7),'steel',.01); b.rod((s*.6,.6,z+.2),(s*.45,1.0,z+.28),.045,'yellow',8)
    b.rod((0,.62,z1-1),(0,.55,axles[-1]),.05,'steel',8)
def tail(b,z,y,w=1.0):
    for s in(-1,1):
        b.box((s*w,y,z),(.42,.16,.06),'black',.015); b.box((s*(w+.12),y,z-.035),(.12,.12,.02),'sigL' if s>0 else 'sigR',.01); b.box((s*w,y,z-.035),(.1,.12,.02),'brake',.01); b.box((s*(w-.12),y,z-.035),(.1,.12,.02),'rev',.01)
        b.box((s*w,y-.42,z-.02),(.55,.5,.02),'rubber',0)
    b.box((0,y,z),(.52,.12,.02),'white',.004)
# --- TIR çekici
t=part('tir_body'); cab('tir',1.75,False,t)          # yalnız kabin içi kamerada görünür
import json
OLCU=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'foto','olcu.json')))
def sasi(ad):          # fotoğraf kaplamalı gövdenin altına giden gerçek şasi
    o=OLCU[ad]; zf,z1,z2=[w[2] for w in o['w']]; r=o['w'][0][1]; t=part('sasi_'+ad); chassis(t,zf+.62,-3.1,[zf,z1,z2],r)
    if r<.55:
        for s in(-1,1):
            for z in(z1,z2):
                for k in range(5):
                    a=math.radians(15+k*30);a2=a+math.radians(30);q=.62
                    t.slab([(s*1.25,.52+math.sin(a)*q,z+math.cos(a)*q),(s*1.25,.52+math.sin(a2)*q,z+math.cos(a2)*q),(s*.62,.52+math.sin(a2)*q,z+math.cos(a2)*q),(s*.62,.52+math.sin(a)*q,z+math.cos(a)*q)],-.025*s,'plastic')
    t.lathe([(0,.001),(0,.42),(-.05,.45),(-.12,.45)],'steel',26,'y',(0,1.24,-1.72)); t.box((0,1.12,-1.72),(.95,.12,.7),'frame',.02); t.box((0,1.235,-2.12),(.18,.02,.4),'dark',0)
    zb=o['arka']; t.box((0,1.075,(zb-.55)/2-.1),(1.0,.03,zb+.5),'steel',.006)              # kabin arkası yürüme sacı
    t.box((0,.75,zf-.6),(.72,.6,1.1),'dark',.05)                                            # motor altı
    for i,m in enumerate(('red','yellow','black')): t.rod((-.2+i*.12,1.75,zb-.03),(-.2+i*.12,1.28,zb-.5),.02,m,6); t.rod((-.2+i*.12,1.28,zb-.5),(-.1+i*.06,1.2,-.7),.02,m,6)
    tail(t,-3.12,.95,.8)
for ad in OLCU: sasi(ad)
# --- DORSE (açık sal)
d=part('dorse_body'); top=1.36
d.box((0,top-.04,0),(2.5,.08,11),'wood2',.01,sub=2)
for i in range(18): d.box((0,top+.004,-5.2+i*.61),(2.44,.012,.55),'wood',0)
for s in(-1,1):
    d.box((s*1.24,top-.08,0),(.05,.16,11.02),'paint',.01); d.box((s*.45,1.05,-1.0),(.12,.36,8.6),'frame',.015); d.box((s*.45,1.2,4.4),(.12,.14,2.2),'frame',.01)
    for i in range(9): d.box((s*1.27,top-.08,-4.8+i*1.2),(.015,.06,.14),'beacon' if i%2 else 'reflect',0)
    for i in range(10): d.box((s*1.2,top-.2,-4.9+i*1.08),(.05,.09,.06),'steel',0)
    d.box((s*.55,.62,2.3),(.12,.75,.12),'steel',.01); d.box((s*.55,.24,2.3),(.26,.04,.26),'steel',.01)       # dayama ayağı
    d.box((s*1.18,.8,-.3),(.05,.42,2.3),'steel',.01)                                                          # yan koruma
    for z in(-2.4,-3.7,-5.0):
        for k in range(5):
            a=math.radians(15+k*30);a2=a+math.radians(30);r=.6
            d.slab([(s*1.25,.5+math.sin(a)*r,z+math.cos(a)*r),(s*1.25,.5+math.sin(a2)*r,z+math.cos(a2)*r),(s*.7,.5+math.sin(a2)*r,z+math.cos(a2)*r),(s*.7,.5+math.sin(a)*r,z+math.cos(a)*r)],-.025*s,'plastic')
for z in range(-5,6): d.box((0,top-.14,z),(2.4,.1,.08),'frame',0)
for z in(-2.4,-3.7,-5.0): d.rod((-.95,.52,z),(.95,.52,z),.07,'frame',10); d.box((0,.8,z),(1.0,.12,.12),'frame',.01)
d.box((0,top+.6,5.46),(2.5,1.2,.06),'paint',.02)
for i in range(6): d.box((-1.1+i*.44,top+.6,5.41),(.06,1.16,.05),'steel',.01)
d.box((-.95,1.0,1.2),(.5,.42,.8),'plastic',.03); d.rod((.9,.8,1.0),(.9,.8,1.9),.17,'black',14); tail(d,-5.53,1.12,.95)
# --- DAMPERLİ KAMYON
k=part('kamyon_body'); cab('kamyon',2.35,False,k); k=part('kamyon_sasi'); chassis(k,3.2,-3.6,[2.35,-1.5,-2.8]); tail(k,-3.62,.95,.8)
for s in(-1,1): k.box((s*.45,1.12,-1.3),(.1,.12,4.6),'frame',.01)
k.box((0,.75,1.7),(.72,.6,1.1),'dark',.05)
bd=part('kamyon_bed',(0,1.22,-3.55),'kamyon_sasi'); L=4.55; H=1.15
bd.box((0,.06,L/2),(2.44,.1,L),'paint',.02); bd.box((0,.115,L/2),(2.3,.02,L-.1),'steel',0)
for s in(-1,1):
    bd.box((s*1.21,H/2+.06,L/2),(.07,H,L),'paint',.02); bd.box((s*1.22,H+.08,L/2),(.13,.09,L+.04),'paint',.02); bd.box((s*1.17,H/2+.08,L/2),(.015,H-.08,L-.1),'steel',0)
    for i in range(6): bd.box((s*1.26,H/2+.05,.35+i*.78),(.08,H-.04,.1),'paint',.015)
    bd.box((s*.45,-.02,L/2),(.12,.12,L),'frame',.01)
bd.box((0,H/2+.16,L),(2.48,H+.24,.07),'paint',.02); bd.box((0,H+.3,L+.3),(2.44,.07,.7),'paint',.02)
tg=part('kamyon_gate',(0,H+.08,.0),'kamyon_bed'); tg.box((0,-H/2,-.02),(2.36,H,.06),'paint',.015)
for x in(-.8,0,.8): tg.box((x,-H/2,-.07),(.1,H-.05,.06),'paint',.01)
# --- FORKLIFT
f=part('fork_body')
yay=lambda z,y,r,a,b,n=7:[(z+math.cos(math.radians(a+(b-a)*i/n))*r,y+math.sin(math.radians(a+(b-a)*i/n))*r) for i in range(n+1)]
# yan gövde: teker yuvaları açık; tekerler tam görünür
f.prism([(.34,.2),(.34,.47),(-.36,.47)]+[(-.44,.88),(-1.1,.92),(-1.34,.74),(-1.38,.34)]+[(-1.24,.24)]+yay(-.85,.28,.37,172,8)+[(-.44,.2)],-.56,.56,'paint',.018)
f.prism([(-.98,.70),(-.98,.905),(-1.2,.915),(-1.43,.72),(-1.43,.26),(-1.26,.24),(-1.235,.36),(-1.19,.46),(-1.1,.58)],-.575,.575,'black',.02)
f.box((0,.42,-.85),(.62,.44,.9),'frame',.02); f.box((0,.42,.72),(.66,.36,.78),'frame',.02)       # dar iç şasi: tekerlerin arası
f.rod((-.44,.28,-.85),(.44,.28,-.85),.06,'frame',10); f.rod((-.46,.36,.75),(.46,.36,.75),.08,'frame',10)
for s in(-1,1):
    q=yay(.75,.36,.44,12,168,6)
    for (z1,y1),(z2,y2) in zip(q,q[1:]): f.slab([(s*.65,y1,z1),(s*.65,y2,z2),(s*.33,y2,z2),(s*.33,y1,z1)],-.022*s,'paint')     # ön çamurluk
f.prism([(.3,.45),(.3,.62),(1.0,.62),(1.0,.45)],-.33,.33,'paint',.02); f.box((0,.64,-.62),(.9,.04,.6),'plastic',.02)
f.box((0,.98,-.52),(.5,.13,.5),'seat',.05); f.box((0,1.28,-.78),(.48,.55,.12),'seat',.05,rot=(-.15,0,0)); f.box((0,.42,.1),(1.0,.05,.7),'plastic',.01)
f.prism([(.55,.6),(.62,1.1),(.72,1.12),(.85,.6)],-.45,.45,'plastic',.02); f.quad([(.2,1.0,.605),(-.2,1.0,.605),(-.2,1.09,.622),(.2,1.09,.622)],'dash')
for s in(-1,1):
    f.rod((s*.5,.62,.82),(s*.48,2.08,.42),.032,'black',8); f.rod((s*.5,.9,-1.0),(s*.48,2.08,-.82),.032,'black',8); f.rod((s*.48,2.08,.45),(s*.48,2.08,-.85),.032,'black',8)
    f.box((s*.52,.9,.86),(.13,.13,.07),'head',.02); f.box((s*.48,.62,-1.43),(.13,.09,.02),'brake',.01); f.box((s*.5,.35,.3),(.18,.04,.3),'steel',.01)
    f.rod((s*.46,1.95,.5),(s*.46,1.95,.58),.06,'head',10); f.rod((.2+s*.06,1.1,.5),(.2+s*.06,1.28,.44),.01,'black',5)
for i in range(7): f.rod((-.48,2.09,.38-i*.19),(.48,2.09,.38-i*.19),.016,'black',6)
f.rod((0,2.11,-.7),(0,2.24,-.7),.05,'beacon',10); f.rod((-.3,.9,-1.2),(.3,.9,-1.2),.12,'steel',14); f.rod((-.3,1.0,-1.25),(-.3,1.0,-.9),.03,'frame',6)
fs=part('fork_steer',(0,1.2,.35),'fork_body')
for i in range(14):
    a,c=i/14*math.tau,(i+1)/14*math.tau; fs.rod((math.cos(a)*.17,0,math.sin(a)*.17),(math.cos(c)*.17,0,math.sin(c)*.17),.014,'black',6,cap=False)
fs.rod((-.17,0,0),(.17,0,0),.012,'black',5); fs.rod((0,-.2,.1),(0,0,0),.02,'black',6)
ms=part('fork_mast',(0,.3,1.1),'fork_body')
for s in(-1,1): ms.box((s*.36,.85,0),(.08,2.0,.13),'black',.01); ms.rod((s*.24,-.05,-.03),(s*.24,1.5,-.03),.035,'steel',8)
for y in(-.05,1.8): ms.box((0,y,-.03),(.72,.09,.06),'black',.01)
mi=part('fork_inner',(0,0,0),'fork_mast')
for s in(-1,1): mi.box((s*.28,.85,.02),(.07,1.96,.1),'frame',.01); mi.rod((s*.17,0,.02),(s*.17,1.75,.02),.012,'steel',5)
mi.box((0,1.78,.02),(.6,.08,.08),'frame',.01)
fc=part('fork_carriage',(0,-.25,.09),'fork_mast')
for y in(.08,.42): fc.box((0,y,.02),(.98,.1,.05),'frame',.01)
for s in(-1,1): fc.box((s*.24,.24,.06),(.12,.5,.045),'steel',.006); fc.prism([(.04,-.005),(.04,.045),(1.14,.02),(1.14,-.0)],s*.24-.06,s*.24+.06,'steel',.004)
for i in range(6): fc.box((-.45+i*.18,.78,.0),(.025,.66,.03),'black',0)
fc.box((0,1.1,.0),(.96,.04,.04),'black',0)
# --- LASTİKLİ KEPÇE (loder)
r=part('loader_body')
r.prism([(-.3,.8),(-.3,1.55),(-1.3,1.6),(-1.35,1.95),(-3.0,1.85),(-3.25,1.5),(-3.25,.85),(-2.4,.7)],-.85,.85,'paint',.05)
r.box((0,1.0,-3.2),(2.0,.5,.2),'black',.05)
for i in range(6): r.box((0,1.25+i*.08,-3.27),(1.2,.03,.04),'dark',0)
for s in(-1,1):
    r.box((s*1.0,1.62,-1.75),(.6,.06,1.5),'black',.02); r.box((s*.9,.95,-.55),(.3,.05,.4),'steel',.01); r.box((s*.9,1.3,-.55),(.3,.05,.4),'steel',.01)
    r.box((s*.68,1.6,-3.2),(.22,.12,.1),'brake',.02); r.box((s*.7,3.22,.1),(.18,.11,.06),'head',.02); r.box((s*.7,3.22,-1.2),(.18,.11,.06),'head',.02)
    for z,zz in((.12,.05),(-1.2,-1.1)): r.rod((s*.68,1.6,z),(s*.66,3.2,zz),.045,'black',8)
r.rod((-.4,1.9,-2.2),(-.4,2.7,-2.2),.06,'steel',12); r.box((0,1.58,-.55),(1.4,.08,1.4),'plastic',.02); r.box((0,3.24,-.52),(1.55,.12,1.5),'paint',.04); r.rod((.4,3.3,-.9),(.4,3.46,-.9),.06,'beacon',10)
r.box((0,1.85,-.72),(.5,.14,.5),'seat',.05); r.box((0,2.22,-.97),(.5,.62,.12),'seat',.05,rot=(-.1,0,0)); r.box((0,1.68,-.72),(.3,.2,.3),'black',.02)
r.box((0,1.95,.0),(.8,.3,.16),'plastic',.03); r.quad([(.25,2.0,-.085),(-.25,2.0,-.085),(-.25,2.09,-.085),(.25,2.09,-.085)],'dash')
for x in(-.36,-.44): r.rod((x,1.75,-.5),(x,2.08,-.42),.014,'black',6); r.rod((x,2.05,-.43),(x,2.12,-.41),.026,'black',8)
g=part('loader_glass',(0,0,0),'loader_body'); g.quad([(.66,1.7,.1),(-.66,1.7,.1),(-.64,3.18,.05),(.64,3.18,.05)],'glass')
for s in(-1,1): q=[(s*.67,1.75,.1),(s*.67,1.75,-1.2),(s*.65,3.18,-1.1),(s*.65,3.18,.05)]; g.quad(q if s>0 else q[::-1],'glass')
ls=part('loader_steer',(0,2.2,-.2),'loader_body')
for i in range(14):
    a,c=i/14*math.tau,(i+1)/14*math.tau; ls.rod((math.cos(a)*.18,0,math.sin(a)*.18),(math.cos(c)*.18,0,math.sin(c)*.18),.015,'black',6,cap=False)
ls.rod((-.18,0,0),(.18,0,0),.012,'black',5); ls.rod((0,-.25,.12),(0,0,0),.025,'black',6)
lf=part('loader_front',(0,0,0),'loader_body')
lf.prism([(.15,.7),(.2,1.35),(.55,2.0),(.95,2.0),(1.6,1.2),(1.9,.75),(1.5,.6)],-.42,.42,'paint',.04)
for s in(-1,1): lf.box((s*1.0,1.66,1.35),(.55,.05,1.1),'black',.02); lf.rod((s*.62,.78,1.35),(0,.78,1.35),.12,'frame',10); lf.box((s*.5,1.9,.7),(.12,.3,.3),'paint',.03)
la=part('loader_arm',(0,1.85,.7),'loader_front')
for s in(-1,1): la.prism([(-.14,.0),(.0,.16),(1.2,.02),(2.3,-1.0),(2.32,-1.24),(2.1,-1.24),(1.1,-.3),(.0,-.16)],s*.56-.06,s*.56+.06,'paint',.02)
la.rod((-.6,-.35,1.35),(.6,-.35,1.35),.09,'paint',12); la.box((0,-.1,1.35),(.16,.75,.14),'paint',.02); la.rod((0,.2,.1),(0,.2,1.3),.06,'black',10); la.rod((0,.2,1.0),(0,.2,1.4),.04,'chrome',8); la.rod((0,-.42,1.4),(0,-.8,2.2),.05,'paint',8)
lb=part('loader_bucket',(0,-1.12,2.22),'loader_arm'); W=1.35
pr=[(.0,.62),(-.08,.3),(-.04,-.1),(.18,-.42),(1.15,-.55)]
for i in range(4):
    (z1,y1),(z2,y2)=pr[i],pr[i+1]; lb.slab([(W,y1,z1),(-W,y1,z1),(-W,y2,z2),(W,y2,z2)],.035,'steel' if i>2 else 'paint')
for s in(-1,1): lb.prism([(.0,.62),(-.08,.3),(-.04,-.1),(.18,-.42),(1.15,-.55),(.7,.1)],s*W-.02,s*W+.02,'paint')
for i in range(8): lb.box((-1.2+i*.343,-.545,1.2),(.1,.05,.26),'steel',.01)
lb.box((0,.0,-.16),(1.3,.2,.14),'frame',.02)
# --- EKSKAVATÖR
e=part('exc_body')
for s in(-1,1):
    x=s*1.12; n=44; L=1.45; R=.42; per=4*L+math.tau*R
    e.box((x,.46,0),(.34,.42,2.9),'frame',.05); e.rod((x-.2,.46,L),(x+.2,.46,L),.34,'black',18); e.rod((x-.2,.46,-L),(x+.2,.46,-L),.34,'black',18)
    for z in(-1.0,-.5,0,.5,1.0): e.rod((x-.22,.22,z),(x+.22,.22,z),.13,'black',10)
    for i in range(n):
        q=i/n*per
        if q<2*L: p=(.46-R,-L+q); a=0
        elif q<2*L+math.pi*R: a=(q-2*L)/R; p=(.46-math.cos(a)*R,L+math.sin(a)*R)
        elif q<4*L+math.pi*R: p=(.46+R,L-(q-2*L-math.pi*R)); a=math.pi
        else: a=math.pi+(q-4*L-math.pi*R)/R; p=(.46-math.cos(a)*R,-L+math.sin(a)*R)
        e.box((x,p[0],p[1]),(.6,.045,.155),'frame',0,rot=(-a,0,0)); 
e.box((0,.62,0),(1.9,.3,1.5),'frame',.05); e.rod((0,.75,0),(0,.95,0),.6,'black',26)
h=part('exc_house',(0,.95,0),'exc_body')
h.box((0,.12,-.45),(2.4,.2,3.3),'black',.03); h.prism([(-2.05,.2),(-2.3,.4),(-2.3,1.0),(-2.1,1.15),(-.7,1.15),(-.7,.2)],-1.22,1.22,'paint',.05)
h.box((-.82,.65,.25),(.75,.9,1.7),'paint',.04); h.box((0,1.17,-1.4),(1.4,.05,1.0),'black',.02); h.rod((-.6,1.15,-1.5),(-.6,1.65,-1.5),.06,'steel',10)
for i in range(6): h.box((-1.23,.45+i*.09,-1.4),(.02,.04,.9),'dark',0); h.box((1.23,.45+i*.09,-1.4),(.02,.04,.9),'dark',0)
c0=.72
for x in(.28,1.18):
    h.rod((x,.2,1.12),(x,1.95,.82),.045,'paint',8); h.rod((x,.2,-.5),(x,1.95,-.45),.045,'paint',8)
h.box((c0,2.0,.18),(1.0,.1,1.42),'paint',.04); h.box((c0,.45,.3),(.96,.5,1.55),'paint',.03); h.box((c0,.95,-.12),(.5,.14,.5),'seat',.05); h.box((c0,1.3,-.36),(.5,.62,.12),'seat',.05,rot=(-.1,0,0))
for x in(c0-.3,c0+.3): h.box((x,1.1,.05),(.1,.08,.4),'black',.02); h.rod((x,1.12,.22),(x,1.34,.24),.02,'black',6)
h.quad([(c0-.1,1.0,1.0),(c0-.36,1.0,1.0),(c0-.36,1.2,1.0),(c0-.1,1.2,1.0)],'dash'); h.box((c0,2.08,.85),(.6,.1,.08),'head',.02); h.box((-.8,1.15,1.08),(.18,.12,.08),'head',.02); h.rod((c0,2.05,-.3),(c0,2.2,-.3),.06,'beacon',10)
g=part('exc_glass',(0,0,0),'exc_house'); g.quad([(1.18,.7,1.03),(.28,.7,1.03),(.28,1.95,.83),(1.18,1.95,.83)],'glass')
for x,s in((1.19,1),(.27,-1)): q=[(x,.7,1.02),(x,.7,-.48),(x,1.95,-.45),(x,1.95,.82)]; g.quad(q if s>0 else q[::-1],'glass')
for s in(-1,1): h.box((-.18+s*.32,.65,1.05),(.08,.9,.7),'paint',.02)
bo=part('exc_boom',(-.18,.75,1.05),'exc_house')     # +z boyunca, kaz boynu
bo.prism([(-.18,-.12),(-.12,.2),(1.7,1.18),(2.4,1.22),(5.1,.14),(5.12,-.14),(4.9,-.16),(2.2,.62),(1.7,.58),(.1,-.2)],-.2,.2,'paint',.03)
bo.rod((-.3,.0,0),(.3,.0,0),.09,'steel',12); bo.box((0,1.3,2.0),(.14,.2,.4),'paint',.02); bo.box((.23,.95,2.0),(.06,.12,.12),'head',.02)
for s in(-1,1): bo.rod((s*.1,1.24,2.3),(s*.1,.35,4.7),.018,'black',5)
sk=part('exc_stick',(0,0,5.0),'exc_boom'); sk.prism([(-.75,.12),(-.7,.32),(.05,.36),(2.65,.1),(2.68,-.1),(2.5,-.12),(.0,-.22)],-.16,.16,'paint',.03); sk.rod((-.2,0,0),(.2,0,0),.09,'steel',12); sk.box((0,.4,.3),(.1,.14,.2),'paint',.01)
bk=part('exc_bucket',(0,0,2.58),'exc_stick'); W=.62   # ağzı -y yönünde kıvrılır
pr=[(-.1,.12),(.34,.18),(.78,-.06),(.92,-.46),(.72,-.86),(.3,-1.05)]
for i in range(5): (z1,y1),(z2,y2)=pr[i],pr[i+1]; bk.slab([(-W,y1,z1),(W,y1,z1),(W,y2,z2),(-W,y2,z2)],.035,'frame')
for s in(-1,1): bk.prism(pr+[(-.02,-.45)],s*W-.02,s*W+.02,'frame')
for i in range(5): bk.box((-.5+i*.25,-1.1,.18),(.09,.05,.28),'steel',.01,rot=(-.42,0,0))
bk.rod((-.2,.0,0),(.2,.0,0),.07,'steel',10)
reset()
groups={}
for p in P:
    q=p
    while q.parent: q=next(x for x in P if x.name==q.parent)
    groups.setdefault(q.name,[]).append(p)
for n,g in groups.items(): build(g,ground=not n.startswith('wheel'))
export(sys.argv[-1])
