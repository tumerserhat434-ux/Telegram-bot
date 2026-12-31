'use strict';
// ---- Tamir atölyesi: aracı içeri park et, ustalar kolon liftlerle kaldırıp animasyonla tamir etsin; çok hasarlıyı çekici getirir ----
const _tm1=V3(),_tm2=V3(),_tm3=V3(),_tmq=new THREE.Quaternion(),_tmm=new THREE.Matrix4();
const Tamir={
  U:[],G:null,CEK:900,
  // ustaların atölyedeki yerleri (yerel u, v, dönüş, duruş): kapı önü, tezgâh başı, motoru sökülmüş araba
  EV:[[-1.95,6.9,.25,'idle'],[-7.38,-5.3,-PI/2,'work'],[.75,-1.95,PI,'work']],
  dk(q){const c=Math.cos(q.a),k=Math.sin(q.a);return{q,a:q.a,c,k,X:q.ox,Z:q.oz}},
  al:(D,u,v,y=0,o=V3())=>o.set(D.X+u*D.c+v*D.k,y,D.Z-u*D.k+v*D.c),
  yer:(D,p)=>{const x=p.x-D.X,z=p.z-D.Z;return[x*D.c-z*D.k,x*D.k+z*D.c]},
  // en yakın atölye ve aracın içerideki durumu
  bak(v,R=34){let b=null,bd=R*R;for(const q of SRV)if(q.tip=='tamir'){const d=(q.ox-v.pos.x)**2+(q.oz-v.pos.z)**2;if(d<bd){bd=d;b=q}}if(!b)return null;const D=this.dk(b),f=v.fwd,n=v.toW(_tm1.set(0,0,this.burun(v)),_tm1),[u,w]=this.yer(D,n),h=Math.hypot(f.x,f.z)||1,ys=-(f.x*D.k+f.z*D.c)/h,yn=(f.x*D.c-f.z*D.k)/h,[mu,mw]=this.yer(D,v.pos);
    return{D,u,w,ys,yn,mu,mw,d:Math.sqrt(bd),ic:ys>.955&&Math.abs(u-TBOL.x)<.95&&w<TBOL.z1&&w>TBOL.z0&&Math.abs(v.speed)<.4}},
  burun:v=>v.d.on||3.1,
  // yaklaşırken ne yapılacağını söyler
  soz(v){const s=this.bak(v);if(!s||s.ic)return'';const kapida=Math.abs(s.u-TBOL.x)<2.2&&s.w<9;if(kapida&&s.ys>.8){if(s.w<TBOL.z0)return'Çok ileri girdin, biraz geri al';if(s.w<TBOL.z1)return Math.abs(v.speed)>.4?'Tamam, dur':Math.abs(s.u-TBOL.x)>=.95?'Aracı sarı çizgilerin arasına ortala':'Aracı düzelt, sarı çizgilere paralel dursun';return`Yavaşça ilerle · ${Math.max(1,Math.round(s.w-TBOL.on))} m`}
    return s.d<30&&Bakim.yuzde(v)>=4?'Tamir için aracı burnu önde atölyeye sok, sarı çizgilerin arasına park et':''},
  act(v){if(v.type!='tir'&&v.type!='kamyon')return null;const s=this.bak(v,18);if(!s||!s.ic)return null;const y=Bakim.yuzde(v);return{t:y<4?'Ustalarla konuş · boya, geliştirme':`Ustalara tamir ettir · hasar %${y}`,f:()=>UI.garage(v,'tamirci')}},
  // --- ustalar
  kur(scene){this.G=scene;for(const q of SRV)if(q.tip=='tamir'){const D=this.dk(q);q.us=this.EV.map((e,i)=>{const b=Me.mk(i==1?'isci8':'isci7'),p=this.al(D,e[0],e[1]);p.y=groundH(p.x,p.z)+(e[1]<5?.07:0);b.o.position.copy(p);b.o.rotation.y=q.a+e[2];b.play(e[3],0);b.mx.update(Math.random()*3);scene.add(b.o);G.npcs.push({b,X:p.x,Z:p.z});return{b,D,e,u:e[0],v:e[1],a:e[2],Y:[],i}})}},
  // yürüyen ustalar: noktadan noktaya, sonra istenen yöne döner
  yuru(k,dt,hz){const p=k.Y[0];if(!p){k.a+=wrapA(k.ha-k.a)*Math.min(1,dt*7);return true}const du=p[0]-k.u,dv=p[1]-k.v,d=Math.hypot(du,dv),s=hz*dt;k.a+=wrapA(Math.atan2(du,dv)-k.a)*Math.min(1,dt*9);if(d<=s){k.u=p[0];k.v=p[1];k.Y.shift()}else{k.u+=du/d*s;k.v+=dv/d*s}return false},
  git(k,Y,ha,kl){k.Y=Y.map(p=>[p[0],p[1]]);k.ha=ha;k.kl=kl;k.yol=1;k.b.play('walk',.2)},
  // --- sahne
  // aracın yerel noktası -> atölye yereli
  av(s,x,z){const p=s.v.toW(_tm2.set(x,0,z),_tm2);return this.yer(s.D,p)},
  basla(v,L,boya){const S=this.bak(v,18);if(!S)return false;v.park=true;v.sel='N';v.thr=0;v.steer=0;if(v.on){v.on=false;Snd.stopEng()}if(G.winch)G.winch=null;
    const kap=L.includes('kap'),tek=L.includes('lastik')||L.includes('fren'),mot=['motor','yag','su'].some(k=>L.includes(k)),hs=Hasar.L(v),D=S.D,on=this.burun(v),o=Bakim.of(v),zar=(kap?1-o.kap:0)+(mot?1-o.motor:0);
    const s=Bakim.s={v,L,D,kap,tek,mot,on,t:0,n:0,m:1,cam:G.cam,T0:2.9,T1:2.1,W:clamp(5.5+L.length*.8+zar*5,6,13),us:D.q.us,y0:groundH(v.pos.x,v.pos.z)};s.boya=L[0]=='boya'?boya||'':null;s.by=s.boya!==null;if(s.by){s.T1=.6;s.W=13}s.T=s.T0+s.T1+s.W+4.2;
    // liftler: ön dingil ve en arkadaki dingil; ortada kalan teker sökülür
    const zs=[...new Set(v.wh.map(w=>w.z))].sort((a,b)=>b-a),zl=[zs[0],zs[zs.length-1]];s.zt=zs.length>2?zs[1]:zs[1];s.kal=s.by?0:v.trailer?.2:.72;s.lf=[];for(const z of zl)for(const q of[1,-1]){const w=v.wh.filter(w=>Math.abs(w.z-z)<.1&&w.x*q>0).sort((a,b)=>Math.abs(b.x)-Math.abs(a.x))[0];if(w)s.lf.push({x:Math.abs(w.x)+(Math.abs(z-zs[0])<.1?.17:.30),z,q,r:w.r})}
    s.tw=v.wh.filter(w=>Math.abs(w.z-s.zt)<.1&&w.x<0).sort((a,b)=>a.x-b.x)[0]||v.wh[0];
    // en derin ezik kaynakçının işi
    let e=null;for(const q of hs)if(q[4]<-.6&&(!e||q[5]>e[5]))e=q;s.ex=clamp(e?e[0]:.35,-.75,.75);s.ey=clamp(e?e[1]:1.0,.8,1.35);s.ed=e?e[5]*.8:0;
    this.alet(s);
    const[A,B,C]=[s.us[1],s.us[0],s.us[2]],P=(x,z)=>this.av(s,x,z),yon=(x,z)=>{const p=P(x,z),q=P(x,z-1);return Math.atan2(q[0]-p[0],q[1]-p[1])},h0=yon(0,0);
    // A önde (kaynak ya da motor), B sağ yanda teker, C sağ ön köşede çekiç
    this.git(A,[[-7.45,this.av(s,0,on+.72)[1]],P(s.ex,on+.66)],h0,'kaynak');A.b.play('run',.2);
    const Bz=s.zt+(s.tw?0:.5);this.git(B,[[-2.75,4.4],P(-(Math.abs(s.tw.x)+(s.by?1.25:1.02)),s.by?s.zt+.9:Bz)],h0-PI/2,'teker');
    this.git(C,[P(s.by?-2.24:-2.05,on-.62)],h0-PI/2,'cekic');
    G.act=null;$('#oyun').classList.add('yik');$('#yikB').hidden=false;$('#yikB span').textContent=s.by?'Ustalar boyuyor':'Ustalar çalışıyor';UI.free();Snd.airHiss(.8,.4);return true},
  // lift, takım ve kaynak ışığı ağları (bir kez kurulur)
  alet(s){if(!this.K){const g=this.K=new THREE.Group(),m=(n,go=1)=>{const o=new THREE.Mesh(Koy.M[n].g[0],Koy.mt);o.castShadow=!!go;o.receiveShadow=true;g.add(o);return o};this.lf=[0,1,2,3].map(()=>({g:m('t_lift'),k:m('t_liftk')}));this.ck=m('t_cekic');this.so=m('t_somun');this.so2=m('t_somun');this.so3=m('t_somun');this.sa=m('t_saloma');this.ma=m('t_maske');
      const c=document.createElement('canvas');c.width=c.height=64;const x=c.getContext('2d'),r=x.createRadialGradient(32,32,0,32,32,32);r.addColorStop(0,'#fff');r.addColorStop(.14,'rgba(190,225,255,.95)');r.addColorStop(.4,'rgba(90,150,255,.28)');r.addColorStop(1,'rgba(40,80,255,0)');x.fillStyle=r;x.fillRect(0,0,64,64);const t=new THREE.CanvasTexture(c);this.is=[1,1].map(()=>{const p=new THREE.Sprite(new THREE.SpriteMaterial({map:t,blending:THREE.AdditiveBlending,depthWrite:false,transparent:true,fog:false}));g.add(p);return p});this.is[1].material.depthTest=false;this.is[1].material.opacity=.35}
    this.G.add(this.K);this.K.visible=true},
  // aracın kaldırılması: yalnız görüntü, fizik yerinde durur
  kaldir(s,h){const v=s.v;v.kalk=h;if(v.trailer)v.trailer.kalkE=h},
  adim(dt){const s=Bakim.s;
    for(const q of SRV)if(q.us)for(const k of q.us)if(k.yol){const son=this.yuru(k,dt,s?(k.b.cur=='run'?3.1:1.75):1.5);const p=this.al(q.us[0].D,k.u,k.v);p.y=groundH(p.x,p.z)+(k.v<5?.07:0);k.b.o.position.copy(p);k.b.o.rotation.y=q.a+k.a;if(son&&Math.abs(wrapA(k.ha-k.a))<.04){k.yol=0;k.b.play(k.kl=='ev'?k.e[3]:'idle',.25)}}
    if(!s)return;const v=s.v;s.t+=dt;v.park=true;v.thr=0;const t=s.t,a=s.T0,b=a+s.T1,c=b+s.W,h=t<a?0:t<b?sstep(a,b,t):t<c?1:1-sstep(c,c+1.7,t);this.kaldir(s,h*s.kal);
    if(s.by&&t>b)Boya.sahne(s);if(!s.by&&t>a-.1&&t<b){if(!s.l1){s.l1=1;Snd.play('hidrolik',.7,.8);Snd.noise(s.T1,'bandpass',420,560,3,.10)}}if(t>c&&!s.l2){s.l2=1;Snd.airHiss(1.2,.35);for(const k of s.us){const e=k.e;this.git(k,k.i==1?[[-7.45,k.v],[e[0],e[1]]]:k.i==0?[[-2.75,4.4],[e[0],e[1]]]:[[e[0],e[1]]],e[2],'ev')}}
    s.is=t>b&&t<c;s.ilr=clamp((t-b)/s.W);
    // ezikler çekiç vurdukça kademe kademe düzelir
    if(s.kap&&s.is){const m=1-Math.floor(s.ilr*5.2)/5;if(m<s.m){s.m=Math.max(0,m);if(Hasar.L(v).length)Hasar.ez(v,s.m);if(v.trailer&&Hasar.dorse.length)Hasar.ez(v.trailer,s.m)}}
    $('#yikB i').style.width=clamp(t/(s.T-.4))*100+'%';if(t>s.T)Bakim.bitir()},
  son(){const s=Bakim.s;if(!s)return;const v=s.v;this.kaldir(s,0);v.kalk=0;if(this.K){this.K.visible=false;this.K.removeFromParent()}if(s.kap){Hasar.sil(v);if(v.trailer)Hasar.sil(v.trailer)}if(s.tw?.sp)s.tw.sp.position.x=0;for(const k of s.us)if(k.kl!='ev'){const e=k.e;k.u=e[0];k.v=e[1];k.a=k.ha=e[2];k.Y=[];k.yol=1;k.kl='ev'}},
  // --- eller ve takımlar: insan canlandırması çalıştıktan sonra
  poz(dt){const s=Bakim.s;if(!s||!this.K?.visible)return;const v=s.v,M=v.root,t=s.t,a=s.T0,D=s.D,c1=s.T0+s.T1+s.W+1.7;M.updateMatrixWorld(true);
    const gel=sstep(.2,a-.3,t)*(1-sstep(c1,c1+1.9,t));s.lf.forEach((l,i)=>{const L=this.lf[i],u=l.x+(1-gel)*(l.q>0?1.05:1.9),p=v.toW(_tm1.set(u*l.q,0,l.z),_tm1),f=v.fwd,h=Math.atan2(f.x,f.z)+(l.q>0?PI:0),y=s.y0+.07;L.g.position.set(p.x,y,p.z);L.g.rotation.y=h;L.k.position.set(p.x,y+Math.max(0,(v.kalk||0)-.02),p.z);L.k.rotation.y=h});for(let i=s.lf.length;i<4;i++)this.lf[i].g.visible=this.lf[i].k.visible=false;if(s.by)for(const l of this.lf)l.g.visible=l.k.visible=false;else s.lf.forEach((l,i)=>this.lf[i].g.visible=this.lf[i].k.visible=true);
    const[A,B,C]=[s.us[1],s.us[0],s.us[2]],is=s.is;this.ck.visible=is&&!C.yol;this.so.visible=is&&!B.yol;this.sa.visible=this.ma.visible=is&&!A.yol;this.is[0].visible=this.is[1].visible=false;
    const W=(x,y,z,o=V3())=>M.localToWorld(o.set(x,y,z)),Y=(b,x,y,z)=>V3(x,y,z).transformDirection(b.o.matrixWorld),yer=(b,x,y,z)=>V3(x,y,z).applyMatrix4(b.o.matrixWorld);
    // parça dünyada: konum p, ileri (z) yön f, yukarı u
    const koy=(o,p,f,u)=>{const z=f.clone().normalize(),x=V3().crossVectors(u,z).normalize(),y=V3().crossVectors(z,x);o.position.copy(p);o.quaternion.setFromRotationMatrix(_tmm.makeBasis(x,y,z));o.updateMatrixWorld()};
    const tut=(b,h,p,d,k=1.15)=>Trafik.tut(b,h,[p.x,p.y,p.z],d,k);
    this.so2.visible=this.so3.visible=false;
    // boya: üç usta boya tabancasıyla püskürtür, bulut astar ya da yeni renkte
    if(s.by){this.sa.visible=this.ck.visible=this.so.visible=false;this.ma.visible=is&&!A.yol;if(!is)return;const r=s.ilr>.38?s.yr||s.bo?.r:Boya.as;[[A,this.so],[B,this.so2],[C,this.so3]].forEach(([k,o],i)=>{if(k.yol)return;const b=k.b;b.o.updateWorldMatrix(true,true);const E=b.el||El.hazir(b),g=b.o.position,f1=t*1.15+i*2.1,yu=1.25+.42*Math.sin(f1*.37),sx=.34*Math.sin(f1);Yolda.egil(b,clamp(.55-(yu-1.1)*.6,.06,.7));const el=yer(b,sx-.10,yu,.50),f=Y(b,.10*Math.cos(f1),-.05,1);o.visible=true;koy(o,el,f,V3(0,1,0));tut(b,E.h.R,el.clone().add(V3(0,-.06,0)).addScaledVector(f,-.03),Y(b,0,.95,.2),1.25);tut(b,E.h.L,yer(b,.30,.92,.26),Y(b,-.3,.2,.9),.5);
        if(i==0){const H=E.B.Head;koy(this.ma,H.getWorldPosition(V3()).add(Y(b,0,.09,.02)),f,V3(0,1,0))}
        if(r&&Math.random()<dt*34){const c=[r.r,r.g,r.b].map(q=>Math.min(1,Math.pow(q,.4545)*.95+.05)),n=el.clone().addScaledVector(f,.17);Particles.emit(0,n.x,n.y+.03,n.z,f.x*1.0+rnd(.55),f.y+rnd(.5),f.z*1.0+rnd(.55),.04,.5,c,.34,1.4,.02,.9)}});if((s.ks=(s.ks||0)-dt)<0){s.ks=.42;Snd.noise(.44,'highpass',3600,4300,.8,.045)}return}
    // A: kaynak (kaporta işi varsa) ya da motor başında anahtar
    if(is&&!A.yol){const b=A.b;b.o.updateWorldMatrix(true,true);const E=b.el||El.hazir(b),yak=.5+.5*Math.sin(t*.9),y=s.ey+s.kal*.55,uc=W(s.ex+Math.sin(t*.55)*.22,Math.min(1.5,s.ey+.12*Math.sin(t*.8)),s.on-s.ed*s.m*.8+.02),g=b.o.position;Yolda.egil(b,clamp(1.62-(uc.y-g.y),.12,.85));
      const om=yer(b,-.26,uc.y-g.y+.16,.18),f=uc.clone().sub(om).normalize(),el=uc.clone().addScaledVector(f,-.37);koy(this.sa,el,f,V3(0,1,0));tut(b,E.h.R,el,Y(b,-.2,.9,.3),1.2);tut(b,E.h.L,yer(b,.30,Math.min(1.25,uc.y-g.y+.05),.50),Y(b,0,.3,.9),.5);
      const H=E.B.Head,hp=H.getWorldPosition(V3());koy(this.ma,hp.add(Y(b,0,.09,.02)),uc.clone().sub(hp),V3(0,1,0));
      const yan=Math.sin(t*1.7)>-.55;if(yan){const k=.55+Math.random()*.6;for(const[i,q]of this.is.entries()){q.visible=true;q.position.copy(uc);const z=(i?1.5:.42)*k;q.scale.set(z,z,1)}if(Math.random()<dt*60)for(let i=0;i<3;i++)Particles.emit(0,uc.x,uc.y,uc.z,rnd(1.7)-f.x*1.2,.2+Math.random()*1.7,rnd(1.7)-f.z*1.2,.014,.35+Math.random()*.35,[1,.76,.38],.95,0,1);if(Math.random()<dt*9)Particles.emit(0,uc.x,uc.y+.05,uc.z,rnd(.15),.45,rnd(.15),.07,1.3,[.52,.54,.56],.16,.6,-.04,.8);if((s.ks=(s.ks||0)-dt)<0){s.ks=.16;Snd.noise(.2,'highpass',5200,3600+Math.random()*2500,.7,.06+Math.random()*.05)}}}
    // B: havalı somun sökücü; teker çıkar, geri takılır
    if(!B.yol&&t>s.T0){const w=s.tw,b=B.b,k=s.ilr,cik=s.tek?sstep(.30,.42,k)*(1-sstep(.60,.74,k)):0;if(w.sp)w.sp.position.x=(w.s<0?-1:1)*cik*.42;if(is){b.o.updateWorldMatrix(true,true);const E=b.el||El.hazir(b),wy=(w.r+w.comp)+0,g=b.o.position,c=W(w.x-.16-cik*.42,wy,w.z),yk=c.y-g.y;Yolda.egil(b,clamp(1.5-yk,.25,1.25));
        const vr=k<.28||k>.76,j=Math.floor(t*1.6)*2.51,uc=c.clone();if(vr||!s.tek){uc.addScaledVector(Y(b,1,0,0),Math.cos(j)*.12);uc.y+=Math.sin(j)*.12;const f=Y(b,0,-.05,1),el=uc.clone().addScaledVector(f,-.17);this.so.visible=true;koy(this.so,el.clone(),f,V3(0,1,0));tut(b,E.h.R,el.clone().add(V3(0,-.06,0)).addScaledVector(f,-.03),Y(b,0,.95,.2),1.25);tut(b,E.h.L,el.clone().addScaledVector(f,.05).add(V3(0,-.045,0)),Y(b,-.5,.2,.8),.8);if((s.ss=(s.ss||0)-dt)<0){s.ss=.62;Snd.noise(.34,'bandpass',1500,2100,2.4,.15);Snd.ratchet()}}
        else{this.so.visible=false;for(const h of[E.h.L,E.h.R]){const p=c.clone().addScaledVector(Y(b,1,0,0),h.sg*.42);p.y-=.10;p.addScaledVector(Y(b,0,0,1),-.02);El.hedef(h,p,Y(b,-h.sg*.5,.1,.85),Y(b,0,1,.1),h.p,h.q);h.c=.55;El.coz(h,Y(b,h.sg*.9,-.6,-.3))}if(cik>.02&&cik<.98&&!s.tk){s.tk=1;Snd.thump(.5)}}}}
    // C: çekiçle kaporta düzeltir
    if(is&&!C.yol){const b=C.b;b.o.updateWorldMatrix(true,true);const E=b.el||El.hazir(b),f0=(t*1.45)%1,vu=f0<.62?1-Math.pow(f0/.62,1.5)*0-.0:0,sal=f0<.55?sstep(0,.55,f0):1-Math.pow((f0-.55)/.45,2.2),g=b.o.position,hy=1.24+.12*Math.sin(Math.floor(t*1.45)*2.1),yz=Math.min(-.98,-(v.d.w2||1.22)),uc=W(yz,0,s.on-.62);uc.y=g.y+hy;
      Yolda.egil(b,.14+.16*(1-sal));const X=Y(b,1,0,0),F=Y(b,0,0,1),ac=lerp(.12,1.55,sal),d=V3(0,Math.cos(PI/2-ac),0).addScaledVector(F,Math.sin(PI/2-ac)).normalize(),mz=.62-.20*sal,el=yer(b,-.20,hy+.02+.30*sal,mz-.30),ks=d;koy(this.ck,el,V3().crossVectors(X,ks).normalize().multiplyScalar(-1).negate(),ks);{const y=ks.clone(),z=V3().crossVectors(X,y).normalize(),x=V3().crossVectors(y,z);this.ck.quaternion.setFromRotationMatrix(_tmm.makeBasis(x,y,z));this.ck.updateMatrixWorld()}tut(b,E.h.R,el,ks.clone(),1.25);tut(b,E.h.L,yer(b,.24,hy-.12,.60),Y(b,-.2,.55,.8),.3);
      const n=Math.floor(t*1.45);if(n!=s.vn){s.vn=n;const p=el.clone().addScaledVector(ks,.36);Snd.play('teneke',.55,.8+Math.random()*.35,{rv:1});Snd.demir?.();for(let i=0;i<5;i++)Particles.emit(0,p.x,p.y,p.z,rnd(1.4),.4+Math.random(),rnd(1.4),.012,.25,[1,.75,.4],.9,0,1)}}
  },
  // akşam ve gece tamirde far ışığı atölyenin tavan lambası olur (ek ışık yok)
  isik(l,nt){const s=Bakim.s;if(!s){if(l.angle!=.62){l.angle=.62;l.penumbra=.8}return}const y=s.y0+.07,q=this.av(s,-2.4,s.on+.1),h=this.av(s,-.2,s.on-1.6);this.al(s.D,q[0],q[1],y+5.1,l.position);this.al(s.D,h[0],h[1],y+.6,l.target.position);l.target.updateMatrixWorld();l.angle=1.12;l.penumbra=1;l.intensity=4+30*nt},
  // --- kamera: geniş plan, lift, kaynak, teker, çekiç, son geniş plan
  kamera(cam,dt){const s=Bakim.s,D=s.D,t=s.t,v=s.v,y=s.y0+.07,b=s.T0+s.T1,k=(t-b)/s.W,L=(u,w,h,o)=>{this.al(D,u,w,y+h,o);return o},P=(x,h,z,o)=>{const q=this.av(s,x,z);return L(q[0],q[1],h,o)};let p=_tm1,h=_tm3,f=50;
    if(s.by&&t>=b&&k<.88){if(k<.26){P(-1.75-k*.8,1.75,s.on+1.55,p);P(-.1,1.25,s.on-.1,h);f=52}else if(k<.60){P(-3.7,2.25+(k-.26)*.4,s.on+1.35,p);P(-.75,1.55,s.on-1.7,h);f=56}else{P(-3.9,2.35,s.on+1.2-(k-.6)*3.2,p);P(-.75,1.65,s.on-1.6,h);f=58}}
    else if(t<s.T0+.4){L(-.9-t*.12,3.9-t*.15,2.1,p);L(-5.3,-3.2,1.25,h);f=58}
    else if(t<b){P(-2.75,1.75+(t-s.T0)*.1,s.on+.75,p);P(-.5,1.15,s.on-2.2,h);f=58}
    else if(k<.30){P(-1.75-k*.8,1.75,s.on+1.55,p);P(s.ex*.6-.1,1.25,s.on-.1,h);f=50}
    else if(k<.62){P(-3.15,1.25,s.zt+1.5-(k-.3)*1.6,p);P(-1.35,.95,s.zt-.05,h);f=50}
    else if(k<.88){P(-3.2,1.65,s.on+.35+(k-.62)*1.6,p);P(-1.25,1.35,s.on-1.0,h);f=50}
    else{L(1.6-(t-b)*.03,3.6,3.3,p);L(-5.1,-3,1.3,h);f=54}
    cam.position.copy(p);cam.lookAt(h);if(cam.fov!=f||cam.near!=.12){cam.fov=f;cam.near=.12;cam.updateProjectionMatrix()}cam.updateMatrixWorld()},
  // iş bitince usta aracı kapının önüne, burnu dışarı bakacak şekilde çıkarır
  cikar(v){const S=this.bak(v,18);if(!S)return;const D=S.D;for(const w of v.trailer?[22,25,28,20,18]:[14,17,20,24])for(const u of[-5.1,-3.5,-6.5,-1,2,5])for(const e of[0,.35,-.35,.8,-.8,PI/2,-PI/2]){const p=this.al(D,u,w),a=D.a+e;if(YolCek.bos(v,p.x,p.z,a)){YolCek.koy(v,p.x,p.z,a);v.park=true;Snd.airHiss(.5,.3);G.msg('Usta aracı kapının önüne çıkardı','iyi');return}}G.msg('Kapının önü dolu, geri geri çık','kotu')},
  // --- çekici: ağır hasarlı aracı en yakın atölyenin kapısına bırakır
  cekU(){return Math.min(Math.max(0,G.money),this.CEK)},
  cek(v){const q=Bakim.yakin('tamir',v.pos);if(!q||Kapi.b)return;const D=this.dk(q.q),c=this.cekU(),a=q.a+PI;let P=null;for(const w of[13,16,19,22,26,30])for(const u of[-5.1,-4.2,-6,-2.5]){const p=this.al(D,u,w);if(!P&&YolCek.bos(v,p.x,p.z,a))P=p}if(!P)P=this.al(D,-5.1,16);G.money-=c;YolCek.koy(v,P.x,P.z,a);v.dur?.();G.gT=0;Snd.cash();Snd.airHiss(.8,.45);Save.now();G.msg('Çekici aracı '+SITES[q.s].ad+' tamircisinin kapısına bıraktı (−'+UI.para(c)+')','iyi')}
};
