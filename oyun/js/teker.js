'use strict';
// ---- Lastik patlaması: takoz + kriko, bijonları sök, yedeği yuvarla, tak, sık; patlağı lastikçide tamir ettir ----
// Modeller assets/lastikci.js (tools/lastikci.py). Yedek teker dorsenin sağ altındaki taşıyıcıda durur.
const YTAS=[-.80,.60,.36],BJ_R=.1675,FL={tek:.112,cift:.138},TX={tek:0,cift:.125},TEKF={tamir:350,yeni:1500,mobil:2500};
// sahalardaki lastikçiler: [x, z, açı] (saha yereli)
const LASTIKCI={depo:[-33,9,2.356],koy:[47,29,4.712],santiye:[40,-23,5.498],ocak:[-46,-4,1.571],hizar:[44,2,4.712],kasaba:[38,41,4.712],sanayi:[46,-17,5.89],cimento:[-26,-47,1.178],maden:[41,-7,4.712],gumruk:[24,-42,4.712],
  ciftlik:[-16,41,2.356],sehir:[7,58,2.749],kereste:[47,5,3.927],yayla:[46,10,4.712],enerji:[-46,11,1.178],altin:[-37,-22,0],liman:[-51,-3,1.178],petrol:[-3,-45,.785],lojistik:[-9,-54,5.89],tugla:[-42,-15,1.571]};
const _t8=V3(),_t9=V3(),_t10=V3(),_tq=new THREE.Quaternion(),_tm=new THREE.Matrix4();
const Teker={P:null,L:[],s:null,Y:{st:'iyi',yer:'tas'},kalan:900,el:null,ipucu:'',kam:0,kt:0,is:0,
  async yukle(){const D=window.LTK;window.LTK=null;if(!D)return;const b=atob(D.g),a=new Uint8Array(b.length);for(let i=0;i<b.length;i++)a[i]=b.charCodeAt(i);
    const tx=async(s,c)=>{const t=await loadImg(s);t.flipY=false;t.colorSpace=c?THREE.SRGBColorSpace:THREE.NoColorSpace;t.anisotropy=c?6:3;t.needsUpdate=true;return t},[g,c,n,o]=await Promise.all([new THREE.GLTFLoader().parseAsync(a.buffer,''),tx(D.c,1),tx(D.n),tx(D.o)]);const P={};for(const q of g.scene.children)P[q.name]=q.geometry;
    this.m=new THREE.MeshStandardMaterial({map:c,normalMap:n,roughnessMap:o,metalnessMap:o,roughness:1,metalness:1});this.ml=new THREE.MeshStandardMaterial({map:c,roughness:.5,emissive:0xffffff,emissiveMap:c,emissiveIntensity:.25});this.P=P},
  mesh(n){const q=new THREE.Mesh(this.P[n],n=='ly'?this.ml:this.m);q.castShadow=q.receiveShadow=true;return q},
  // ================= lastikçi dükkânları (saha kurulurken) =================
  dukkanlar(){if(!this.P)return;for(const s in LASTIKCI){const[x,z,a]=LASTIKCI[s],S=SITES[s],X=S.x+x,Z=S.z+z,c=Math.cos(a),k=Math.sin(a),y=macroH(X,Z),g=new THREE.Group();g.position.set(X,y,Z);g.rotation.y=a;G.sg[s].add(g);const ko=(n,...p)=>{const q=this.mesh(n);q.position.set(...p);g.add(q);return q};ko('dk',0,0,0);ko('ly',0,0,0);ko('mk',1,.09,1.9);const md=ko('md',1,.89,1.9);ko('kc',2.9,.09,1.55);
      const at=(u,v,hw,hl)=>Col.add({x:X+u*c+v*k,z:Z-u*k+v*c,s:k,c,hw,hl});at(0,-.7,3.4,1.9);at(1,1.9,.5,.5);at(2.9,1.55,.4,.35);BETON.push({x:X,z:Z,a,t:.6});const L=(u,v)=>[X+u*c+v*k,Z-u*k+v*c],us=L(-.35,2.35),hz=L(-1.5,3.5);SRV.push({tip:'lastik',s,x:L(0,6)[0],z:L(0,6)[1],a});this.L.push({s,x:X,y,z:Z,a,g,md,us,hz,m:null})}},
  // ustalar
  ustalar(scene){for(const q of this.L){const b=Me.mk('isci8'),[x,z]=q.us;b.o.position.set(x,groundH(x,z),z);b.o.rotation.y=q.a;b.play('idle',0);b.mx.update(Math.random()*3);scene.add(b.o);q.b=b;G.npcs.push({b,X:x,Z:z})}},
  yakin(p,R=60){let b=null,bd=R;for(const q of this.L){const d=Math.hypot(q.x-p.x,q.z-p.z);if(d<bd){bd=d;b=q}}return b},
  // ================= teker parçaları =================
  T:w=>w.stF>0?'tek':'cift',
  // bijonsuz jant + tek bijon ağı: jantın kendi modelinden ayrılır
  jant(k,T){const K=k+T;this.jg??={};return this.jg[K]??=(()=>{const g=Lastik.jant(k,T),p=g.attributes.position,x=g.index.array,fl=FL[T]+.003,ic=i=>{if(p.getX(i)<fl)return-1;for(let n=0;n<10;n++){const t=(n+.5)/10*TAU;if(Math.hypot(p.getY(i)-BJ_R*Math.cos(t),p.getZ(i)-BJ_R*Math.sin(t))<.027)return n}return-1},A=[],B=[];for(let i=0;i<x.length;i+=3){const a=ic(x[i]),q=a>=0&&ic(x[i+1])==a&&ic(x[i+2])==a;(q?a==0?B:[]:A).push(x[i],x[i+1],x[i+2])}
      const j=g.clone();j.setIndex(A);let b=this.P.so;if(B.length>20){const t=.05*TAU,M=new Map(),n={};for(const i of B)if(!M.has(i))M.set(i,M.size);b=new THREE.BufferGeometry();for(const s in g.attributes){const a=g.attributes[s],o=new Float32Array(M.size*a.itemSize);for(const[i,k]of M)for(let c=0;c<a.itemSize;c++)o[k*a.itemSize+c]=a.getComponent(i,c)-(s=='position'?[FL[T],BJ_R*Math.cos(t),BJ_R*Math.sin(t)][c]:0);b.setAttribute(s,new THREE.BufferAttribute(o,a.itemSize))}b.setIndex(B.map(i=>M.get(i)))}return{j,b,oz:B.length>20}})()},
  mat(){if(this.lm)return;const g=(q)=>{q.u.uMud.value=.5;return q};this.lm=g(uberMat({foto:Lastik.t,side:THREE.DoubleSide}));this.fw=g(uberMat());this.lm2=g(uberMat({foto:Lastik.t}));},
  // patlak lastik: dişte yırtık; her karede yere değen dibi ezilir
  yirtik(T,wd){this.yg??={};return this.yg[T]??=(()=>{const g=Lastik.kur(G.q=='dusuk'?'tirL':'tir',.52,[[T=='tek'?.32:.295,TX[T]]]),p=g.attributes.position,x=g.index.array,Y=[],A0=2.1,an=i=>Math.abs(wrapA(Math.atan2(p.getZ(i),p.getY(i))-A0)),r=i=>Math.hypot(p.getY(i),p.getZ(i));for(let i=0;i<x.length;i+=3){let a=0,q=0,s=0;for(let k=0;k<3;k++){a+=an(x[i+k])/3;q+=r(x[i+k])/3;s+=(p.getX(x[i+k])-TX[T])/3}const J=.05*Math.sin(s*70)+.03*Math.sin(s*151);if(!(q>.42&&a<.19+J&&s>-.115||q>.34&&a<.10+J&&s>.02))Y.push(x[i],x[i+1],x[i+2])}
      for(let i=0;i<p.count;i++){const a=an(i),q=r(i);if(q>.40&&a<.34){const k=(1-a/.34)**2*(.012+.035*Math.abs(Math.sin(i*12.9898)));p.setY(i,p.getY(i)*(1+k/q));p.setZ(i,p.getZ(i)*(1+k/q))}}g.setIndex(Y);g.userData.p0=p.array.slice();p.setUsage(THREE.DynamicDrawUsage);return g})()},
  ez(g,T,dy,dz,dus){const p=g.attributes.position,a=p.array,b=g.userData.p0,R=.52,h0=.29,q=(R-dus-h0)/(R-h0),bl=1.1*dus/.085*.42,x0=TX[T];for(let i=0;i<a.length;i+=3){const y=b[i+1],z=b[i+2],h=y*dy+z*dz;if(h>h0){const n=h0+(h-h0)*q-h,k=clamp((h-h0)/(R-h0));a[i]=x0+(b[i]-x0)*(1+bl*4*k*(1-k)+.12*k);a[i+1]=y+dy*n;a[i+2]=z+dz*n}else{a[i]=b[i];a[i+1]=y;a[i+2]=z}}p.needsUpdate=true},
  // serbest teker: grup merkezi lastiğin ortasında, mil x ekseninde
  serbest(T,kod,pat){this.mat();const g=new THREE.Group(),i=new THREE.Group(),{j,b}=this.jant(kod,T),l=new THREE.Mesh(pat?this.yirtik(T):this.dl?.[T]||((this.dl??={})[T]=Lastik.kur(G.q=='dusuk'?'tirL':'tir',.52,[[T=='tek'?.32:.295,TX[T]]])),pat?this.lm:this.lm2),k=new THREE.Mesh(j,this.fw);if(pat)this.ez(l.geometry,T,-1,0,0);for(const q of[l,k]){q.castShadow=q.receiveShadow=true;q.position.x=-TX[T];i.add(q)}g.add(i);g.ic=i;g.T=T;g.pat=pat;return g},
  parla(a){this.mat();const k=a&&!this.kam?(.055+.045*Math.sin(G.t*4.6))*(1-.72*GU.uNight.value):0;for(const[m,q]of[[this.lm,.8],[this.lm2,.8],[this.fw,.22]])m.emissive.setRGB(k*q*1.15,k*q*.52,k*q*.08)},
  // ================= patlama =================
  tir:()=>Vehs[0],
  tekerler(){const v=Vehs[0];return[v,v.trailer].flatMap(q=>q?q.wh.map((w,i)=>({v:q,w,i})):[])},
  patlat(q,ses=1){const{v,w,i}=q;if(this.s||!this.P||!w.sp)return;const T=this.T(w);this.s={v,w,i,vi:v==Vehs[0]?0:1,T,as:0,n:0,t:0,kal:0,jh:0,bi:[],yan:w.s>0?'Sol':'Sağ'};w.pat=1;w.dus=T=='tek'?.085:.05;this.giy();if(ses){Snd.patla?.();v.bump=1;const p=v.toW(_t8.set(w.x,.3,w.z),_t8);for(let k=0;k<26;k++)Particles.emit(k<12?0:1,p.x+rnd(.3),p.y,p.z+rnd(.3),v.v.x*.5+rnd(3),1+Math.random()*2.5,v.v.z*.5+rnd(3),k<12?.5:.05,k<12?1.1:1.4,k<12?DUST:[.03,.03,.03],k<12?.3:1,k<12?1:0,k<12?-.02:1);if(w.stF>0){Vehs[0].w.y+=w.s*.22}G.msg('Lastik patladı! '+this.ad()+' teker. Yavaşla, düz bir yerde dur','kotu');if(!v.haz)Vehs[0].haz=true}},
  ad(){const s=this.s,v=s.v,L=[...new Set(v.wh.map(w=>w.z))].sort((a,b)=>b-a),k=L.indexOf(s.w.z);return s.yan+' '+(s.vi?`dorse ${k+1}. dingil`:s.w.stF>0?'ön':L.length>2?(k==1?'orta':'arka'):'arka')},
  // patlak tekerin görünümü: dış lastik ayrı ağ olur
  giy(){const s=this.s,w=s.w,sp=w.sp,[l,j]=sp.children;this.mat();s.l0=l.geometry;s.j0=j.geometry;const R=w.r/.52,kod=Vehs[0].kod,{j:jg,b}=this.jant(kod,s.T);if(s.T=='cift'){s.ic=new THREE.Mesh((this.dl2??=Lastik.kur(G.q=='dusuk'?'tirL':'tir',.52,[[.295,-.2]])),Lastik.mat(s.v));s.ic.scale.setScalar(R);s.ic.castShadow=true;sp.add(s.ic)}else s.ic=null;l.visible=j.visible=false;
    const g=s.g=this.serbest(s.T,kod,1);g.scale.setScalar(R);s.R=R;sp.add(g);g.position.x=TX[s.T]*R;s.b=[];for(let n=0;n<10;n++){const m=new THREE.Mesh(b,this.fw);m.castShadow=true;sp.add(m);s.b.push(m)}s.gb=this.mesh('gb');s.gb.position.x=(FL[s.T]-.02)*R;sp.add(s.gb);s.gb.visible=false;if(s.T=='cift'){s.ja=this.mesh('ja');s.ja.visible=false;sp.add(s.ja);s.ja.position.x=-.2*R}this.bijon()},
  soy(){const s=this.s;if(!s)return;const w=s.w,[l,j]=w.sp.children;l.visible=j.visible=true;for(const q of[s.ic,s.g,s.gb,s.ja,...s.b])q?.removeFromParent();for(const q of s.alet||[])q.removeFromParent();s.F?.m.removeFromParent();w.pat=w.kal=0;w.dl=0;s.v.sleep=0;this.s=null;this.kam=0},
  // bijonların yeri: k 0 takılı, 1 gevşek, 2 sökülmüş (yerde yığın)
  byer:(n,T)=>{const t=(n+.5)/10*TAU;return[FL[T],BJ_R*Math.cos(t),BJ_R*Math.sin(t)]},
  bijon(){const s=this.s;s.b.forEach((m,n)=>{const[x,y,z]=this.byer(n,s.T),k=s.bi[n]||0;m.visible=k<2;m.position.set((x+(k==1?.006:0)+(m.ck||0))*s.R,y*s.R,z*s.R);m.scale.setScalar(s.R);m.rotation.x=m.dn||0})},
  // ================= yer hesapları =================
  // tekerin yanı: out dışa, dz öne; araç yatay düzleminde dünya noktası
  yan(s,out,dz,o=V3()){const w=s.w;s.v.toW(o.set(w.x+w.s*out,0,w.z+dz),o);o.y=groundH(o.x,o.z);return o},
  merkez(s,o=V3()){const w=s.w;return s.v.toW(o.set(w.x,w.r+w.comp-.022,w.z),o)},
  yon(v){const f=v.fwd;return Math.atan2(f.x,f.z)},
  // tekere bakan yön (dıştan içe)
  bak(s){const h=this.yon(s.v);return h-s.w.s*PI/2},
  zo(s){return s.w.stF>0?-.82:s.vi?.66:s.v.wh.some(q=>q.z<s.w.z-.5&&q.z>s.w.z-1.6)?.72:-.72},
  tas(o=V3()){const d=Vehs[1];return d.toW(o.set(YTAS[0]-.75,0,YTAS[2]),o)},
  uz:p=>Math.hypot(p.x-Me.pos.x,p.z-Me.pos.z),
  // ================= eylemler =================
  // hold: basılı tutunca t dolar, dolunca son()
  isle(ad,T,son,her,kam=1){return{t:ad,hold:1,f:dt=>{const s=this.s||(this.gs??={t:0});if(!(dt>0))return;if(this.isAd!=ad){this.isAd=ad;s.t=0}this.kt=.35;if(kam&&this.s)this.kam=1;s.t+=dt;this.dolu=clamp(s.t/T);her?.(s,this.dolu,dt);if(s.t>=T){s.t=0;this.isAd=null;son(s)}}}},
  act(){if(!this.P||G.veh||G.yolcu||Menu.ac)return;const s=this.s,Y=this.Y,el=this.el,v=Vehs[0];
    if(el)return this.elAct(el);
    if(s&&Math.hypot(s.v.pos.x-Me.pos.x,s.v.pos.z-Me.pos.z)<16){const p=this.yan(s,.95,0,_t8),d=this.uz(p);if(d<1.9||this.kam){const a=this.tekAct(s);if(a)return a}
      if(s.F?.yer=='yer'&&this.uz(s.F)<1.5&&(s.as>=10))return{t:'Patlak tekeri al',f:()=>this.al(s.F)}}
    // yedek
    const d=Vehs[1];if(Y.yer=='yer'||Y.yer=='hazir'){if(this.uz(Y)<1.7)return{t:Y.st=='patlak'?'Patlak tekeri al':Y.yer=='hazir'?'Tekeri ustadan al':'Yedek tekeri yuvarla',f:()=>this.al(Y)}}
    if(Y.yer=='tas'&&Y.st!='yok'&&this.uz(this.tas(_t8))<1.7&&d.v.length()<.3){if(s&&s.as==5&&Y.st=='iyi')return this.isle('Yedek tekeri indir',2.6,()=>this.indir(),this.vinc(1),0);if(!s&&Y.st=='patlak'&&this.yakin(Me.pos,75))return this.isle('Patlak tekeri indir',2.6,()=>this.indir(),this.vinc(1),0)}
    const u=this.yakin(Me.pos,14);if(u&&Math.hypot(u.us[0]-Me.pos.x,u.us[1]-Me.pos.z)<2.7){if(Y.yer=='usta')return{t:'Usta çalışıyor',f(){}};if(Y.st=='yok')return{t:`Yeni lastik al · ${UI.para(TEKF.yeni)}`,f:()=>this.yeniAl(u)};if(Y.st=='patlak')return{t:'Usta ile konuş',f:()=>G.msg('Usta: Patlak teker dorsenin altında, indir getir hemen yapalım')};return{t:'Usta ile konuş',f:()=>G.msg('Usta: Lastiklerin sağlam, yolun açık olsun','iyi')}}
    return},
  vinc(yon){return(s,k)=>{this.ip=yon>0?k:1-k;if((this.vT=(this.vT||0)-1/60)<0){this.vT=.22;Snd.ratchet()}}},
  tekAct(s){const Y=this.Y,v=s.v;if(v.v.length()>.25||Vehs[0].v.length()>.25)return{t:'Tır duruyor olmalı',f(){}};
    switch(s.as){
      case 0:if(Y.st!='iyi'){const f=Math.min(Math.max(0,G.money),TEKF.mobil);return{t:`Gezici lastikçi çağır · ${UI.para(f)}`,f:()=>this.mobil(f)}}if(Vehs[0].on)return{t:'Önce motoru durdur',f:()=>G.msg('Motoru durdur, el freni çekili kalsın','kotu')};return this.isle('Takozu ve krikoyu yerleştir',1.8,()=>{s.as=1;Vehs[0].park=true;this.aletKur(s);Snd.demir?.();Snd.thump(.4)});
      case 1:return this.isle(`Bijonları gevşet ${s.n}/10`,.62,()=>{s.bi[this.sira(s.n)]=1;s.n++;Snd.demir?.();this.bijon();if(s.n>=10){s.n=0;s.as=2;s.sh=1}},(q,k)=>{q.kg=k;if(k<.1)Snd.gicir(.8,1)});
      case 2:return this.isle('Krikoyla kaldır',4.6,()=>{s.kal=.17;s.as=3;Snd.click();G.msg('Teker havada. Bijonları sök','iyi')},(q,k)=>{s.kal=.17*k;s.jh=k;const n=k*9|0;if(n!=s.pn){s.pn=n;Snd.ratchet()}});
      case 3:return this.isle(`Bijonları sök ${s.n}/10`,.42,()=>{const i=this.sira(s.n);s.bi[i]=2;s.b[i].ck=0;this.yigin(s,1);s.n++;Snd.click();this.bijon();if(s.n>=10){s.n=0;s.as=4}},(q,k)=>{const m=s.b[this.sira(s.n)];m.ck=.05*k;m.dn=(m.dn||0)+.5;this.bijon()});
      case 4:return this.isle('Patlak tekeri çek',1.5,()=>this.cikar(s),(q,k)=>{s.g.position.x=TX[s.T]*s.R+.62*k*k;s.g.rotation.z=.05*Math.sin(k*14);if(k<.05)Snd.thump(.3)});
      case 6:return null;
      case 7:return this.isle(`Bijonları tak ${s.n}/10`,.36,()=>{const i=this.sira(s.n);s.bi[i]=1;s.b[i].ck=0;this.yigin(s,-1);s.n++;Snd.click();this.bijon();if(s.n>=10){s.n=0;s.as=8}},(q,k)=>{const i=this.sira(s.n),m=s.b[i];s.bi[i]=1;m.ck=.05*(1-k);m.dn=(m.dn||0)-.5;this.bijon()});
      case 8:return this.isle('Krikoyu indir',2.2,()=>{s.kal=0;s.as=9;Snd.thump(.4)},(q,k)=>{s.kal=.17*(1-k);s.jh=1-k;if(k<.05)Snd.airHiss?.(.4,.3)});
      case 9:return this.isle(`Bijonları sık ${s.n}/10`,.55,()=>{s.bi[this.sira(s.n)]=0;s.n++;Snd.ratchet();Snd.click();this.bijon();if(s.n>=10)this.takildi(s)},(q,k)=>{q.kg=k});}
    return null},
  // yıldız sırası: karşılıklı bijonlar
  sira:n=>[0,5,2,7,4,9,1,6,3,8][n%10],
  elAct(el){const s=this.s,Y=this.Y;if(s&&s.as==5&&el.st=='iyi'){s.as=6}
    if(s&&s.as==6&&el==Y&&el.st=='iyi'&&this.uz(this.yan(s,1.0,0,_t8))<1.6)return this.isle('Yedek tekeri tak',1.6,()=>this.tak(s),(q,k)=>{s.tk=k});
    if(el.st=='patlak'||el.st=='iyi'&&!(s&&s.as==6)){if(this.uz(this.tas(_t8))<1.8&&!(el!=Y&&Y.yer=='tas'&&Y.st!='yok'))return this.isle(el.st=='patlak'?'Patlağı taşıyıcıya as':'Yedeği yerine as',2.6,()=>this.as(el),this.vinc(-1),0);
      const u=this.yakin(Me.pos,14);if(u&&el.st=='patlak'&&Math.hypot(u.us[0]-Me.pos.x,u.us[1]-Me.pos.z)<2.9)return{t:`Lastiği ustaya ver · ${UI.para(Math.min(TEKF.tamir,Math.max(0,G.money)))}`,f:()=>this.ver(u,el)}}
    return{t:'Tekeri bırak',f:()=>this.birak()}},
  // ================= adımların sonuçları =================
  aletKur(s){const P=s.alet=[],ek=n=>{const m=this.mesh(n);G.scene.add(m);P.push(m);return m};s.kr=ek('kr');s.kp=ek('kp');s.kk=ek('kk');s.tz=ek('tz');s.bj=ek('bj');s.bj.visible=false;s.yg=[];for(let i=0;i<10;i++){const m=new THREE.Mesh(this.jant(Vehs[0].kod,s.T).b,this.fw);m.castShadow=true;m.visible=false;G.scene.add(m);P.push(m);s.yg.push(m)}},
  yigin(s,d){s.yn=clamp((s.yn||0)+d,0,10);s.yg.forEach((m,i)=>m.visible=i<s.yn)},
  cikar(s){const T=s.T;s.as=5;s.g.visible=false;s.gb.visible=true;if(s.ja)s.ja.visible=true;const m=this.serbest(T,Vehs[0].kod,1);m.scale.setScalar(s.R);G.scene.add(m);const p=this.yan(s,.62,-this.zo(s)*1.9,V3());s.F={st:'patlak',yer:'yer',m,x:p.x,z:p.z,a:this.yon(s.v),don:0,R:s.R};this.kam=0;Snd.thump(.6);G.msg(this.Y.yer=='tas'?'Patlak teker çıktı. Yedek dorsenin sağ altında, onu indir':'Patlak teker çıktı. Yedeği getir','iyi')},
  indir(){const Y=this.Y,p=this.tas(V3());Object.assign(Y,{yer:'yer',x:p.x,z:p.z,a:this.yon(Vehs[1]),don:0});this.ip=0;Snd.thump(.5);this.yedekM();G.msg(Y.st=='iyi'?'Yedek yerde. Al, tekere kadar yuvarla':'Patlak teker yerde. Yuvarla, ustaya götür','iyi')},
  al(o){this.el=o;o.yer='el';Me.v=0;Snd.step?.(.3,false);if(o.st=='iyi'&&this.s?.as==5)this.s.as=6},
  birak(){const o=this.el;this.el=null;o.yer='yer';o.x=Me.pos.x+Math.sin(Me.a)*.62;o.z=Me.pos.z+Math.cos(Me.a)*.62;o.a=Me.a;Snd.thump(.4)},
  tak(s){this.el=null;s.tk=0;s.as=7;this.Y.m?.removeFromParent();this.Y.m=null;const g=s.g;g.removeFromParent();s.g=this.serbest(s.T,Vehs[0].kod,0);s.g.scale.setScalar(s.R);s.g.position.x=TX[s.T]*s.R;s.w.sp.add(s.g);s.w.pat=0;s.Yk=1;Snd.thump(.7);Snd.demir?.();if(s.ja)s.ja.visible=false},
  // bijonlar sıkıldı: teker artık sağlam; patlak teker yedek olur
  takildi(s){const F=s.F,Y=this.Y={st:'patlak',yer:'yer',m:F.m,x:F.x,z:F.z,a:F.a,don:F.don,R:1};F.m=null;s.F=null;this.soy2(s);this.kam=0;Snd.tone(620,930,.2,'sine',.1);G.msg('Teker takıldı! Patlağı al, dorsenin altına as. Lastikçide tamir ettirirsin','iyi');this.kalan=4200+Math.random()*3600;Bakim.of(Vehs[0]).lastik=Math.min(1,Bakim.of(Vehs[0]).lastik+.08);Save.now()},
  soy2(s){s.F={m:{removeFromParent(){}}};this.soy()},
  as(o){this.el=null;o.m?.removeFromParent();this.Y={st:o.st,yer:'tas'};this.ip=0;Snd.ratchet();Snd.thump(.4);G.msg(o.st=='iyi'?'Yedek teker yerinde, yola hazırsın':'Patlak teker taşıyıcıda. Bir lastikçiye uğra, tamir ettir','iyi');this.yedekM();Save.now()},
  mobil(f){const s=this.s;G.money-=f;Snd.cash();this.soy();this.kalan=3500+Math.random()*3000;Snd.ratchet();G.msg('Gezici lastikçi geldi, tekeri değiştirdi. '+(this.Y.st=='yok'?'Yedeğin yok':'Yedeğin hâlâ patlak')+', lastikçiye uğra','iyi');Save.now()},
  ver(u,o){const f=Math.min(TEKF.tamir,Math.max(0,G.money));G.money-=f;Snd.cash();this.el=null;this.Y=o;o.yer='usta';o.u=u;o.t=0;G.msg('Usta: Ver bakalım, iki dakikaya hazır');Save.now()},
  yeniAl(u){if(G.money<TEKF.yeni){G.msg(`Paran yetmiyor: ${UI.para(TEKF.yeni)} gerekiyor`,'kotu');return}G.money-=TEKF.yeni;Snd.cash();this.Y={st:'iyi',yer:'hazir',x:u.hz[0],z:u.hz[1],a:u.a+PI/2,don:0,yeni:1};this.yedekM();G.msg('Yeni lastik hazır. Al, dorsenin altına as','iyi');Save.now()},
  // değişim yarıda kalırsa (kayıt, çekici) baştan: patlak yerinde, yedek taşıyıcıda
  sifirla(){const s=this.s;if(this.el){this.el.m?.removeFromParent();this.el=null}if(!s){if(this.Y.yer!='tas'&&this.Y.st!='yok'){this.Y.m?.removeFromParent();this.Y={st:this.Y.st,yer:'tas'};this.yedekM()}return}const q={v:s.v,w:s.w,i:s.i},ta=s.as>=7;this.soy();this.Y.m?.removeFromParent();if(ta){this.Y={st:'patlak',yer:'tas'};this.kalan=4200}else{this.Y={st:this.Y.st,yer:'tas'};this.patlat(q,0)}this.yedekM()},
  // ================= yedek tekerin modeli =================
  yedekM(){const Y=this.Y,d=Vehs[1];if(!d||!this.P||!Vehs[0]?.kod||!window.JANT)return;const T=this.s?.T||'cift',yok=Y.st=='yok';if(Y.m&&(yok||Y.m.pat!=(Y.st=='patlak')||Y.m.T!=T||Y.mk!=Vehs[0].kod)){Y.m.removeFromParent();Y.m=null}if(yok)return;if(!Y.m){Y.m=this.serbest(T,Vehs[0].kod,Y.st=='patlak'?1:0);Y.m.pat=Y.st=='patlak';Y.mk=Vehs[0].kod}
    const m=Y.m;if(Y.yer=='tas'){if(m.parent!=d.root)d.root.add(m);const k=this.ip||0;m.rotation.set(0,0,-PI/2*(1-sstep(.55,1,k)));m.position.set(YTAS[0]-.75*sstep(.3,1,k),lerp(YTAS[1],.52,sstep(0,1,k))-.40*Math.sin(PI*sstep(0,.8,k)),YTAS[2]);m.ic.rotation.x=0}else if(m.parent!=G.scene)G.scene.add(m)},
  // teker dik durur, az yana yaslanır
  dik(o){const m=o.m;if(!m)return;const y=groundH(o.x,o.z)+(o.st=='patlak'?.50:.52);m.position.set(o.x,y,o.z);m.rotation.set(0,o.a,o.yer=='el'?0:.09,'YXZ');m.ic.rotation.x=o.don||0},
  // dorse ağındaki eski yedeği ayıkla (asıl yedek ayrı ağdır)
  ayikla(v){if(!v.dmg0||v.dmg0.ay)return;const g=v.dmg0.geometry.clone(),p=g.attributes.position,x=g.index.array,A=[];const ic=i=>{const X=p.getX(i),Y=p.getY(i),Z=p.getZ(i);return Y>.44&&Y<.765&&Math.hypot(X-YTAS[0],Z-YTAS[2])<.535};for(let i=0;i<x.length;i+=3)if(!(ic(x[i])&&ic(x[i+1])&&ic(x[i+2])))A.push(x[i],x[i+1],x[i+2]);g.setIndex(A);v.dmg0.geometry=g;v.dmg0.ay=(x.length-A.length)/3},
  // ================= her kare =================
  hiz(){return this.el?.55:1},
  adim(dt){if(!this.P||!(dt>0))return;const s=this.s,v=Vehs[0],Y=this.Y;this.ipucu='';this.kt-=dt;this.is=damp(this.is,this.kam?.75:0,4,dt);if(this.kt<=0){this.dolu=0;this.isAd=null;if(s){s.t=0;s.kg=0}if(!s||s.as!=6)this.ip=0;if(this.gs)this.gs.t=0;if(s&&s.as==2)s.kal=Math.max(s.kal,0);if(s)s.tk=0}
    if(this.kam&&(!s||G.veh||Math.hypot(Me.ix,Me.iz)>.35||s.as==5||s.as==6&&!(this.kt>0)||s.as>9)){this.kam=0;G.camB=1}
    this.sayac(dt,v);if(s)this.kare(s,dt);this.yedekM();const u=this.yakin(Me.pos,75);
    if(Y.yer=='yer'||Y.yer=='hazir')this.dik(Y);if(s?.F?.yer=='yer')this.dik(s.F);
    if(this.el){const o=this.el;if(G.veh)this.birak();else{o.x=Me.pos.x+Math.sin(Me.a)*.66;o.z=Me.pos.z+Math.cos(Me.a)*.66;o.a=Me.a;o.don=(o.don||0)+Me.v*dt/.52;if(s&&s.as==6&&s.tk>0){const c=this.merkez(s,_t9),q=this.disa(s)+TX[s.T],h=this.yon(s.v),u=s.w.s;o.m.position.set(c.x+Math.cos(h)*u*q,lerp(groundH(o.x,o.z)+.52,c.y,sstep(0,.5,s.tk)),c.z-Math.sin(h)*u*q);o.m.rotation.set(0,this.yon(s.v)+(s.w.s<0?PI:0),0)}else this.dik(o)}}
    if(Y.yer=='usta')this.usta(Y,dt);
    // yarı yolda bırakılan teker kaybolur
    if((Y.yer=='yer'||Y.yer=='hazir')&&Math.hypot(Y.x-v.pos.x,Y.z-v.pos.z)>160&&Math.hypot(Y.x-Me.pos.x,Y.z-Me.pos.z)>160){const p=Y.st;Y.m?.removeFromParent();this.Y={st:'yok',yer:'tas'};G.msg('Teker geride kaldı! Lastikçiden yenisini al','kotu');Save.now()}
    // parlayan teker: sıradaki iş
    this.parla(!!this.el||Y.yer=='yer'||Y.yer=='hazir'||Y.yer=='tas'&&(s?s.as==5&&Y.st=='iyi':Y.st=='patlak'&&u&&!G.veh)||s?.F&&s.as>=10);if(this.ml)this.ml.emissiveIntensity=lerp(.12,1.5,GU.uNight.value);
    if(!Yolda.ipucu&&!Devrik.ipucu)this.ipucu=this.ne(s,Y,u);
    const e=$('#eylem'),g=Y.yer=='usta'&&u?clamp(Y.t/9):Kurtar.dolu||this.dolu||0;if(this.bg!=g){this.bg=g;e.style.setProperty('--dl',(g*100).toFixed(1)+'%')}const k=!!this.kam;if(k!=this.kc){this.kc=k;$('#oyun').classList.toggle('yakin',k)}},
  ne(s,Y,u){const v=Vehs[0];if(s){if(G.veh==v)return v.v.length()>.6?'Lastik patladı: yavaşla, düz yerde dur':v.on?'Kontağı kapat {kontak}, in ve tekeri değiştir':'İn, '+this.ad()+' tekere git';if(G.veh)return'';const yk=Math.hypot(s.v.pos.x-Me.pos.x,s.v.pos.z-Me.pos.z)<18;if(!yk)return'';if(s.as==0)return Y.st=='iyi'?this.ad()+' teker: takoz ve krikoyu yerleştir':'Yedek yok: patlak tekerin yanından gezici lastikçi çağır';if(s.as<5||s.as>6)return this.kam?'{kullan|Düğmeyi} basılı tut':this.ad()+' tekerin yanına dön';if(this.el)return'Yedeği sökülen yere yuvarla';return Y.yer=='tas'?'Dorsenin sağ altına git, yedeği indir':'Yedeği al'}
    if(G.veh||G.yolcu){if(G.veh==v&&v.v.length()<1&&u&&Y.st!='iyi')return Y.st=='yok'?'Lastikçi burada: in, yeni yedek al':'Lastikçi burada: in, patlak yedeği indir, ustaya götür';return''}
    if(this.el)return this.el.st=='patlak'?(u?'Tekeri ustaya götür':'Tekeri dorsenin sağ altına as'):'Tekeri dorsenin sağ altına as';if(Y.yer=='yer')return Math.hypot(Y.x-Me.pos.x,Y.z-Me.pos.z)<30?(Y.st=='patlak'?'Parlayan patlak tekeri al':'Yedek tekeri al'):'';if(Y.yer=='hazir')return'Lastik hazır: al, dorsenin altına as';if(Y.yer=='usta')return'Usta lastiği yapıyor, bekle';if(Y.st=='patlak'&&u&&Math.hypot(v.pos.x-Me.pos.x,v.pos.z-Me.pos.z)<20)return'Dorsenin sağ altındaki parlayan tekeri indir';return''},
  // sıradaki patlamaya kalan yol
  sayac(dt,v){const sp=v.v.length();if(this.s){if(this.s.w.pat){const s=this.s;s.don=(s.don||0)+Math.abs(s.w.om)*dt;if(s.don>TAU){s.don-=TAU;if(sp>1)Snd.thump(clamp(.18+sp*.03,0,.6))}if(sp>7&&!(s.uy>G.t)){s.uy=G.t+12;if(s.uy2)G.msg('Yavaşla, patlak lastik jantı eziyor','kotu');s.uy2=1}}return}
    if(G.veh!=v||sp<4||!this.L.length||G.done<1||Ogret.i>=0||G.state!='oyun')return;const o=Bakim.of(v).lastik;this.kalan-=sp*dt*(1.6-.6*o);if(this.kalan>0||(this.dT=(this.dT||0)-dt)>0)return;this.dT=1.5;const p=v.pos;if(sp<5.5||v.bat||W.rivDist(p.x,p.z)<45||Math.abs(v.fwd.y)>.07||nearestRoad(p.x,p.z).d>5||suY(p.x,p.z)>macroH(p.x,p.z)-.2||Object.values(SITES).some(q=>Math.hypot(q.x-p.x,q.z-p.z)<q.r+35)||Trafik.sah&&Math.hypot(Trafik.sah.x-p.x,Trafik.sah.z-p.z)<70||Trafik.L.some(a=>Math.hypot(a.x-p.x,a.z-p.z)<60)||Devrik.U.some(t=>!t.d&&Math.hypot(t.x-p.x,t.z-p.z)<70)||(W.bat||[]).some(b=>Math.hypot(b.x-p.x,b.z-p.z)<60))return;
    const A=this.tekerler().filter(q=>q.w.contact&&q.w.sp);if(A.length)this.patlat(A[Math.random()*A.length|0]);this.kalan=5000},
  // patlak tekerin fiziği, kriko, aletler
  kare(s,dt){const w=s.w,v=s.v;w.kal=s.kal;w.dl=(w.pat&&!s.kal?w.dus:0)-s.kal;if(s.as>0){Vehs[0].park=true;Vehs[0].sleep=0;v.sleep=0;if(Vehs[0].v.length()>1.6)this.sifirla()}
    if(w.pat&&s.g.visible){const c=Math.cos(w.ang),k=Math.sin(w.ang)*(w.s<0?1:1);let a=w.s<0?-w.ang:w.ang;this.ez(s.g.ic.children[0].geometry,s.T,-Math.cos(a),Math.sin(a),s.as<5?clamp(w.dus*(1-s.kal/.09)+.012,.012,.085)*(s.T=='cift'?1.25:1):0)}
    if(!s.alet)return;const zo=this.zo(s),h=this.yon(v),jp=this.yan(s,.06,zo,_t8),up=.17*s.jh+.10;s.kr.position.copy(jp);s.kr.rotation.y=h+w.s*PI/2;s.kp.position.set(jp.x,jp.y+.235+up,jp.z);s.kk.position.set(jp.x,jp.y+.17,jp.z);s.kk.rotation.set(-.62-(s.as==2&&this.kt>0?.36*Math.sin(s.t*9):0),h+w.s*(PI/2+Math.sign(zo)*.46),0,'YXZ');
    const oz=v.wh.filter(q=>q.s==w.s).sort((a,b)=>Math.abs(b.z-w.z)-Math.abs(a.z-w.z))[0],tp=v.toW(_t9.set(oz.x,0,oz.z-oz.r*.86),_t9);s.tz.position.set(tp.x,groundH(tp.x,tp.z),tp.z);s.tz.rotation.y=h;
    s.yg.forEach((m,i)=>{if(!m.visible)return;const p=this.yan(s,.40+.055*(i%4)+.02*(i%3),-zo*.62+.06*(i/4|0)-.02*(i%2),_t9);m.position.set(p.x,p.y+.02+(i>7?.03:0),p.z);m.rotation.set(i*1.7,i*2.3,PI/2)});
    // anahtar: çalışılan bijonda
    const A=(s.as==1||s.as==3||s.as==7||s.as==9)&&this.kam,i=this.sira(s.n);s.bj.visible=A;if(A){const[x,y,z]=this.byer(i,s.T),m=s.b[i];w.mesh.updateWorldMatrix(true,true);const c=_t9.set((x+(m.ck||0)+.012)*s.R,y*s.R,z*s.R).applyMatrix4(w.sp.matrixWorld);s.bj.position.copy(c);const hz=s.as==1||s.as==9,k=s.kg||0,ac=hz?(s.as==1?1:-1)*lerp(-.42,.42,sstep(.1,.9,k)):.2+.2*Math.sin(s.t*17);s.bj.quaternion.setFromAxisAngle(_t10.set(0,1,0),h+(w.s<0?PI:0)).multiply(_tq.setFromAxisAngle(_t10.set(1,0,0),-Math.sign(zo)*w.s*(hz?.5:.62)+ac*(hz?1:-Math.sign(zo)*w.s)));s.bjA=1}},
  // usta: tekeri makineye koyar, çevirir, geri verir
  usta(Y,dt){const u=Y.u,b=u.b;Y.t+=dt;const T=9,k=Y.t/T,m=Y.m;if(!m)return;const p=_t8.set(1,1.03,1.9).applyMatrix4(u.g.matrixWorld);u.md.rotation.y+=dt*(k>.2&&k<.8?2.6:0);m.position.copy(p);m.rotation.set(0,u.md.rotation.y,PI/2,'YXZ');b?.play(k<.92?'work':'wave');if((Y.sT=(Y.sT||0)-dt)<0){Y.sT=.7+Math.random()*.6;Math.random()<.5?Snd.ratchet():Math.random()<.5?Snd.airHiss?.(.5,.35):Snd.demir?.()}
    if(k>.55&&Y.st=='patlak'){Y.st='iyi';Snd.airHiss?.(1.2,.5);this.yedekM()}if(k>=1){Y.yer='hazir';Y.x=u.hz[0];Y.z=u.hz[1];Y.a=u.a+PI/2;Y.don=0;b?.play('idle');Snd.tone(620,930,.2,'sine',.1);G.msg('Usta: Lastik sapasağlam, güle güle kullan. Parlayan tekeri al','iyi');Save.now()}},
  // ================= kamera: tekerin yakın görünümü =================
  kamera(cam,dt){const s=this.s,h=this.yon(s.v),w=s.w,c=this.merkez(s,_t8),zo=this.zo(s),f=s.v.fwd,L=[Math.cos(h)*w.s,-Math.sin(h)*w.s],kr=s.as==2||s.as==8||s.as==0,X=(o,d)=>[c.x+L[0]*o+Math.sin(h)*d,c.z+L[1]*o+Math.cos(h)*d],y=UI.H>UI.W?1.25:1,P=kr?X(1.9*y,zo+Math.sign(zo)*.62):X(1.28*y,Math.sign(zo)*.92),B=kr?X(.22,zo-Math.sign(zo)*.10):X(.18,-Math.sign(zo)*.03),Y=Math.max(kr?c.y+.62:c.y+.42,groundH(P[0],P[1])+.35);
    if(this.kam==1){this.kam=2;this.kp=cam.position.clone();this.kb=V3(c.x,c.y+.4,c.z)}this.kp.x=damp(this.kp.x,P[0],5,dt);this.kp.y=damp(this.kp.y,Y,5,dt);this.kp.z=damp(this.kp.z,P[1],5,dt);this.kb.x=damp(this.kb.x,B[0],7,dt);this.kb.y=damp(this.kb.y,c.y-(kr?.18:.02),7,dt);this.kb.z=damp(this.kb.z,B[1],7,dt);cam.position.copy(this.kp);cam.lookAt(this.kb);cam.near=.06;cam.fov=damp(cam.fov,48,6,dt);cam.updateProjectionMatrix();cam.updateMatrixWorld();Me.b.o.visible=true},
  // ================= adam: çömelme, eller =================
  // çalışılan yerde dur, tekere dön
  yerles(){const s=this.s;if(!this.kam||!s)return;const zo=this.zo(s),kr=s.as==2||s.as==8||s.as==0,ck=s.as==4||s.as==6,p=kr?this.yan(s,.99,zo-Math.sign(zo)*.60,_t8):this.yan(s,ck?.80+this.disa(s):.90,-Math.sign(zo)*(ck?0:.46),_t8);Me.pos.x=p.x;Me.pos.z=p.z;Me.pos.y=groundH(p.x,p.z);Me.v=0;Me.a=this.bak(s)+(ck?0:Math.sign(zo)*w1(s)*(kr?.46:.30));if(Me.b.cnt)Me.b.cnt.visible=false;Me.b.o.position.copy(Me.pos);Me.b.o.rotation.set(0,Me.a,0)},
  // sökülen / takılan tekerin milden uzaklığı
  disa:s=>s.as==4?s.g.position.x-TX[s.T]*s.R:lerp(.62,0,s.tk||0),
  // dizleri kır: gövdeyi d kadar indir, ayaklar yerde kalsın
  comel(b,d=.44,eg=.30){const E=b.el||El.hazir(b),B=E.B,o=b.o,m=o.matrixWorld;o.updateWorldMatrix(true,true);const F=['L','R'].map(q=>{const f=B[q+'_Foot'],p=f.getWorldPosition(V3()),r=f.getWorldQuaternion(new THREE.Quaternion());p.add(V3(q=='L'?.05:-.05,0,q=='L'?.17:-.20).transformDirection(m).multiplyScalar(q=='L'?.18:.21));return{f,p,r,U:B[q+'_Thigh'],A:B[q+'_Calf'],q}});o.position.y-=d;o.updateWorldMatrix(true,true);
    for(const{f,p,r,U,A,q}of F){const S=U.getWorldPosition(V3()),a=A.getWorldPosition(V3()).distanceTo(S),c=f.getWorldPosition(V3()).distanceTo(A.getWorldPosition(V3())),D=V3().subVectors(p,S),l=clamp(D.length(),.15,(a+c)*.995);D.normalize();const x=(a*a-c*c+l*l)/(2*l),y=Math.sqrt(Math.max(0,a*a-x*x)),K=V3(q=='L'?.35:-.35,.25,1).transformDirection(m);K.addScaledVector(D,-K.dot(D)).normalize();El.yon(U,A,S.clone().addScaledVector(D,x).addScaledVector(K,y));El.yon(A,f,S.clone().addScaledVector(D,l));f.quaternion.copy(f.parent.getWorldQuaternion(_tq).invert().multiply(r));f.updateMatrixWorld(true)}Yolda.egil(b,eg)},
  // iki avuç bir yüzeyde
  avuc(b,x,y,z,c=.18){const E=b.el||El.hazir(b),m=b.o.matrixWorld;for(const h of[E.h.L,E.h.R]){El.hedef(h,V3(h.sg*x,y,z).applyMatrix4(m),V3(0,.35,.95).transformDirection(m),V3(-h.sg*.2,.95,-.2).transformDirection(m),h.p,h.q);h.c=c;El.coz(h,V3(h.sg*.9,-.5,-.35).transformDirection(m))}},
  durum(){return this.el&&!(this.s?.tk>0)?10:this.kam?11:0},
  poz(b,k){if(k==10){b.o.updateWorldMatrix(true,true);Yolda.egil(b,.22);const E=b.el||El.hazir(b),m=b.o.matrixWorld;for(const h of[E.h.L,E.h.R]){El.hedef(h,V3(h.sg*.12,1.03,.50+(h.sg>0?.09:0)).applyMatrix4(m),V3(-h.sg*.1,-.35,.93).transformDirection(m),V3(-h.sg,0,0).transformDirection(m),h.p,h.q);h.c=.5;El.coz(h,V3(h.sg*.8,-.6,-.4).transformDirection(m))}}else{this.comel(b);this.avuc(b,.16,.62-.0,.52)}},
  eller(){for(const p of Ag.P.values())if(p.adam&&!Ag.bul(p.b)){if(p.el==10||p.el==11)this.poz(p.adam,p.el);this.uzTeker(p)}
    if(G.veh||G.yolcu)return;const s=this.s,b=Me.b;if(this.el&&!(s?.tk>0)){this.poz(b,10);return}if(!this.kam||!s)return;this.yerles();b.o.updateWorldMatrix(true,true);const E=b.el||El.hazir(b);
    if(s.as==4||s.as==6){this.comel(b,.50,.60);const c=this.merkez(s,_t8),o=this.disa(s),m=b.o.matrixWorld,q=this.yan(s,.0,0,_t9),out=(s.T=='tek'?.17:.29)+o;for(const h of[E.h.L,E.h.R]){const a=this.bak(s),r=.47,X=V3(Math.cos(a),0,-Math.sin(a)).multiplyScalar(h.sg*r),C=c.clone().add(X).add(V3(-Math.sin(a),0,-Math.cos(a)).multiplyScalar(out));C.y+=.16;El.hedef(h,C,V3(-h.sg*.55,.1,.8).transformDirection(m),V3(0,1,.1).transformDirection(m),h.p,h.q);h.c=.7;El.coz(h,V3(h.sg*.9,-.6,-.3).transformDirection(m))}}
    else if(s.kr&&(s.as==2||s.as==8)){this.comel(b,.46,.40);s.kk.updateWorldMatrix(true,true);const M=s.kk.matrixWorld,d=V3(0,0,1).transformDirection(M);Trafik.tut(b,E.h.R,V3(0,0,.62).applyMatrix4(M).toArray(),d);Trafik.tut(b,E.h.L,V3(0,0,.50).applyMatrix4(M).toArray(),d)}
    else if(s.bj?.visible){this.comel(b,.44,.32);s.bj.updateWorldMatrix(true,true);const M=s.bj.matrixWorld,d=V3(0,1,0).transformDirection(M);Trafik.tut(b,E.h.R,V3(.235,.62,0).applyMatrix4(M).toArray(),d);Trafik.tut(b,E.h.L,V3(.235,.44,0).applyMatrix4(M).toArray(),d)}
    else{this.comel(b,.46,.35);this.avuc(b,.18,.40,.55)}},
  // ================= kayıt, birlikte oynama =================
  kayit(){const s=this.s;return{y:s&&s.as>=7?'patlak':this.Y.st=='iyi'||this.Y.st=='patlak'?this.Y.st:'yok',k:Math.round(this.kalan),s:s&&s.as<7?[s.vi,s.i]:0}},
  yukleK(q){if(!q)return;this.Y={st:['iyi','patlak','yok'].includes(q.y)?q.y:'iyi',yer:'tas'};if(Number.isFinite(q.k))this.kalan=clamp(q.k,0,12000);if(Array.isArray(q.s))this.bek=q.s},
  // tır giydirildikten sonra bekleyen patlağı yerine koy
  basla(){const d=Vehs[1];if(!this.P)return;if(this.bek){const v=Vehs[this.bek[0]?1:0],w=v?.wh[this.bek[1]];if(w?.sp)this.patlat({v,w,i:this.bek[1]},0);this.bek=null}this.ayikla(d);this.yedekM()},
  paket(){const s=this.s;return s?[s.vi,s.i,s.as]:0},
  // arkadaşın patlak tekeri: sökülünce teker görünmez, göbek görünür
  gel(pr,D){pr.lt=Array.isArray(D)&&D.length==3&&D.every(Number.isInteger)?D:0},
  uzTeker(p){const t=p.lt,k=t?t.join():'';if(p.ltk!=k){p.ltk=k;for(const q of p.ltL||[])q[0].visible=q[1];p.ltG?.removeFromParent();p.ltL=null;p.ltG=null;if(t){const v=t[0]?p.dorse:p.tir,w=v?.wh?.[t[1]];if(w?.sp&&w.sp.children.length>1){p.ltW=w;w.dl=t[2]<2?.06:0;if(t[2]==5||t[2]==6){p.ltL=w.sp.children.slice(0,2).map(q=>[q,q.visible]);for(const q of p.ltL)q[0].visible=false;p.ltG=this.mesh('gb');p.ltG.position.x=FL[this.T(w)]-.02;w.sp.add(p.ltG)}}}else if(p.ltW)p.ltW.dl=0}
    const e=p.el==10&&p.adam.o.visible;if(e){if(!p.tkr){p.tkr=this.serbest('cift',p.kod||'emektar',0);G.scene.add(p.tkr)}const o=p.adam.o,a=o.rotation.y;p.tkr.visible=true;p.tkr.position.set(o.position.x+Math.sin(a)*.66,0,o.position.z+Math.cos(a)*.66);p.tkr.position.y=groundH(p.tkr.position.x,p.tkr.position.z)+.52;p.tkr.rotation.y=a}else if(p.tkr)p.tkr.visible=false},
  // ================= yol kenarında lastik değiştiren araba (Trafik sahnesi) =================
  sahne(T,S,q,e,ko,kn){S.lt=1;S.p=0;S.hl=6;const g=new THREE.Group();g.add(T.ag('ar',T.ma),T.ag('at',T.ma));ko(g,0,e*2.55,e>0?0:0);S.ar=g;const[ax,az]=T.yer(q,0,e*2.5);S.col.push(Col.add({x:ax,z:az,s:q.s,c:q.c,hw:.88,hl:2.15}));S.kutu.push({x:ax,z:az,s:q.s,c:q.c,hw:1.0,hl:2.6});const kr=this.mesh('kr');kr.scale.setScalar(.8);ko(kr,-.72,e*1.62,PI/2);S.bjn=ko(this.mesh('bj'),-1.35,e*1.66,0,.31);const lt=new THREE.Group(),l=new THREE.Mesh(Lastik.kur('tirL',.52,[[.32,0]]),this.lm2||(this.mat(),this.lm2));l.castShadow=true;l.scale.setScalar(.58);lt.add(l);ko(lt,-2.6,e*1.75,0,.3);lt.rotation.z=.16;S.ltk=lt;const a=T.adam(q,-1.38,e*.92,q.y-e*PI/2,'idle','isci8');a.com=1;S.A.push(a);const b=T.adam(q,2.8,e*1.3,q.y-e*.4,'konus','isci1');S.A.push(b);for(const s of[1,-1]){kn(s*8,e*1.5);kn(s*11,e*2.8)}},
  sahneKare(T,S,dt){const a=S.A[0],m=S.m;if(S.bit||a.kT>0||a.off>.05){S.bjn.visible=!S.bit;return}S.p+=dt*(S.yT>0?1:.06);S.yT=(S.yT||0)-dt;S.bjn.visible=true;S.bjn.rotation.set(0,S.y+(S.yan>0?PI/2:PI/2)+(S.yan>0?PI/2:-PI/2),0);S.bjn.rotateX(.55+Math.sin(S.t*2.4)*.38);S.ltk.rotation.x=0;if(S.p>9){S.bit=1;S.zon=0;S.ltk.visible=false;S.bjn.visible=false;for(const q of S.A)q.sev=G.t+7;if(S.yard>1.5){UI.kazan(900,'Lastiği değiştirdin','yolda kalan araç');G.msg('Adam: Allah razı olsun usta, yolda kalmıştık!','iyi')}}},
  sahneEl(T,a,S){const b=a.b,E=b.el||El.hazir(b);this.comel(b,.44,.30);a.cmd=.44;if(!S.bjn.visible)return;S.bjn.updateWorldMatrix(true,true);const M=S.bjn.matrixWorld,d=V3(0,1,0).transformDirection(M);T.tut(b,E.h.R,V3(.235,.62,0).applyMatrix4(M).toArray(),d);T.tut(b,E.h.L,V3(.235,.44,0).applyMatrix4(M).toArray(),d)},
  sahneAct(T,S){if(S.bit)return null;const a=S.A[0].b.o.position;if(Math.hypot(a.x-Me.pos.x,a.z-Me.pos.z)>2.4)return null;return{t:'Adama yardım et',hold:1,f:dt=>{S.yT=.25;S.yard=(S.yard||0)+(dt||0);}}}
};
const w1=s=>s.w.s;
