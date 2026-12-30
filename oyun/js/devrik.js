'use strict';
// ---- Yola devrilen ağaçlar: testereyle üçe böl, parçaları yol kenarına taşı ya da halatla kenara çek ----
// Ağaç ekseni dipten (z=0) tepeye (z=11,6). k: kesim yerleri, m/L: parçaların ortası ve boyu, r: yarıçap
const DV={k:[4.1,7.3],m:[2.05,5.7,9.45],L:[4.1,3.2,4.3],r:[.3,.19,.12],dip:5.6};
Col.sil=function(c){const r=c.r||Math.hypot(c.hw,c.hl);for(let i=Math.floor((c.x-r)/16);i<=Math.floor((c.x+r)/16);i++)for(let j=Math.floor((c.z-r)/16);j<=Math.floor((c.z+r)/16);j++){const L=this.cells.get(i*4096+j),q=L?L.indexOf(c):-1;if(q>=0)L.splice(q,1)}};
const Devrik={P:null,U:[],tas:null,ks:0,ipucu:'',ot:0,
  async yukle(){const D=window.DEVRIK;window.DEVRIK=null;const b=atob(D.g),a=new Uint8Array(b.length);for(let i=0;i<b.length;i++)a[i]=b.charCodeAt(i);const tx=async(s,c)=>{const t=await loadImg(s);t.flipY=false;t.colorSpace=c?THREE.SRGBColorSpace:THREE.NoColorSpace;t.anisotropy=4;t.needsUpdate=true;return t};
    const[g,c,n]=await Promise.all([new THREE.GLTFLoader().parseAsync(a.buffer,''),tx(D.c,1),tx(D.n,0)]);const m=this.mat=new THREE.MeshStandardMaterial({map:c,normalMap:n,normalScale:new THREE.Vector2(1.6,1.6),alphaTest:.42,side:THREE.DoubleSide,roughness:.86});
    m.onBeforeCompile=s=>{Object.assign(s.uniforms,pick('uWet'));s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nuniform float uWet;').replace('#include <map_fragment>','#include <map_fragment>\ndiffuseColor.rgb*=(vMapUv.y<.625?vec3(.62,.72,.6):vMapUv.x>.63?vec3(.95):vec3(1.25))*(1.-uWet*.22);').replace('#include <normal_fragment_maps>','#include <normal_fragment_maps>\nif(vMapUv.y<.625)normal=normalize(vNormal);').replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nif(vMapUv.y>.625)roughnessFactor=mix(roughnessFactor,.5,uWet*.6);')};
    this.P={};for(const q of g.scene.children)this.P[q.name]=q.geometry;
    this.ts=new THREE.Mesh(G.P.t_testere.geometry,MATS.stat);this.ts.castShadow=true;this.ts.visible=false;G.scene.add(this.ts)},
  // --- sipariş alınınca güzergâha ağaç yerleştir: çoğunlukla iki; bazıları tır yaklaşınca devrilir
  kur(j){const L=j.agac=[],R=route(j.from,j.to).pts,z=Math.random(),n=Math.min(R.length<380?1:3,G.done?z<.18?1:z<.8?2:3:1);for(let q=0;q<260&&L.length<n;q++){const i=45+Math.random()*(R.length-90)|0,p=R[i];if(!p)break;const[x,Z]=p,A=R[i-3],B=R[i+3];if(!A||!B)continue;
      if(Object.values(SITES).some(s=>Math.hypot(s.x-x,s.z-Z)<s.r+50)||W.rivDist(x,Z)<34||suY(x,Z)>macroH(x,Z)-.3||(j.bat||[]).some(b=>Math.hypot(b.x-x,b.z-Z)<70)||L.some(t=>Math.hypot(t.x-x,t.z-Z)<240)||YIKA.some(y=>Math.hypot(y.x-x,y.z-Z)<40))continue;
      const y=Math.atan2(B[0]-A[0],B[1]-A[1])+PI/2*(Math.random()<.5?1:-1)+(Math.random()-.5)*.5,s=Math.sin(y),c=Math.cos(y),h=d=>macroH(x+s*d,Z+c*d);if(Math.abs(h(-5.6)-h(6))>1.7||Math.abs(h(0)-(h(-5.6)+h(6))/2)>1.1||Math.abs(macroH(...A)-macroH(...B))>1.1)continue;
      if(Col.near(x,Z,8,[]).some(o=>{const u=o.x-x,w=o.z-Z;return Math.abs(u*c-w*s)<1.2+(o.r||Math.min(o.hw,3))}))continue;
      L.push({x:r2_(x),z:r2_(Z),a:+wrapA(y).toFixed(3),c:0,g:0,p:[0,0,0],f:L.length?Math.random()<.5?1:0:G.done&&Math.random()<.3?1:0,d:0})}this.boya()},
  boya(){this.temiz();for(const t of G.job?.agac||[])this.ekle(t)},
  ekle(t,o){if(!this.P)return;t._={m:[],k:[],t:0,o};for(const n of['dv_a','dv_b','dv_c']){const m=new THREE.Mesh(this.P[n],this.mat);m.castShadow=m.receiveShadow=true;m.rotation.order='YXZ';G.scene.add(m);t._.m.push(m)}Object.defineProperty(t,'_',{enumerable:false});this.U.push(t);this.yerles(t)},
  kaldir(t){if(!t._)return;for(const m of t._.m)G.scene.remove(m);for(const k of t._.k)k&&Col.sil(k);if(this.tas?.t==t)this.tas=null;if(G.winch?.dv?.t==t)G.winch=null;this.U=this.U.filter(q=>q!=t)},
  temiz(){for(const t of[...this.U])if(!t._.o&&t.kp==null)this.kaldir(t)},
  dip(t){return[t.x-Math.sin(t.a)*DV.dip,t.z-Math.cos(t.a)*DV.dip]},
  // ağacın z'sindeki noktanın dünya konumu (kesilmemiş hali)
  nokta(t,z){const[x,Z]=this.dip(t),y=t.a+t.g;return[x+Math.sin(y)*z,Z+Math.cos(y)*z]},
  zem:(x,z)=>macroH(x,z)+Math.max(-.12,detailH(x,z,dataAt(x,z))),
  // parçaları yere oturt, çarpışma kutularını yenile
  yerles(t){const _=t._;for(let i=0;i<3;i++){const m=_.m[i];if(_.k[i]){Col.sil(_.k[i]);_.k[i]=null}m.gz=t.p[i]==2;if(t.f||t.p[i]==1||t.p[i]==2)continue;let x,z,y;const L=DV.L[i],p=t.p[i];if(p)[x,z,y]=p;else{y=t.a+t.g;const s=(i<1&&t.c&1?-.06:0)+(i==1?(t.c&1?.05:0)-(t.c&2?.05:0):0)+(i>1&&t.c&2?.06:0);[x,z]=this.nokta(t,DV.m[i]+s)}
      const s=Math.sin(y),c=Math.cos(y),h=L/2*.86,a=this.zem(x-s*h,z-c*h)+DV.r[i]*(i?1.05:1.1),b=this.zem(x+s*h,z+c*h)+DV.r[i]*(i==2?.55:.9);m.position.set(x,(a+b)/2,z);m.rotation.set(-Math.atan2(b-a,h*2),y,p?(i*2.1)%1.2:0);
      _.k[i]=Col.add({x,z,s,c,hw:DV.r[i]+(i==2?.05:.02),hl:L/2-.1,dv:1})}},
  // --- her kare
  adim(dt){const p=G.veh?G.veh.pos:Me.pos;this.ipucu='';if(Ag.oda||this.uzN)this.uzak();if(this.ks>0){this.ks-=dt;if(this.ks<.9)Snd.testereYuk?.(0);if(Me.v>.6||G.veh)this.ks=0;if(this.ks<=0)this.sus()}
    for(const t of this.U){const D=Math.hypot(t.x-p.x,t.z-p.z),_=t._;for(const m of _.m)m.visible=D<650&&!m.gz;if(t.kp!=null)continue;if(t.f){if(!_.t){const v=G.veh;if(!_.o&&D<44&&v&&v.d.kind=='truck'){_.t=.001;t.f=2;Snd.play('dal_kir',1,.8,{});Snd.thump(.5);G.msg('Ağaç devriliyor, dur!','kotu');Ag.gT=0}else this.dik(t,PI/2)}
        if(_.t){_.t+=dt;const k=Math.min(1,_.t/1.75);this.dik(t,PI/2*(1-k**2.4));if(k>=1){t.f=0;_.t=0;this.yerles(t);Snd.thump(1.2);Snd.play('darbe',.9,.6,{n:4});if(D<60)Cam.sh=Math.max(Cam.sh,.5);for(let q=0;q<46;q++){const[x,z]=this.nokta(t,2+Math.random()*9),h=macroH(x,z);Particles.emit(q%3?1:0,x,h+.3,z,rnd(3),1+Math.random()*3,rnd(3),q%3?.03+Math.random()*.03:.5,q%3?1.3:1.1,q%3?[.1,.16,.05]:DUST,q%3?1:.35,q%3?0:1.2,q%3?1:.05,q%3?0:1.5)}}}continue}
      if(!t.d&&D<42&&!_.o){if(!t.s){t.s=1;if(G.veh)G.msg('Yola ağaç devrilmiş! Yol kapalı','kotu')}this.ipucu=this.ne(t,D)}else if(!t.d&&D<130)t.s=1}
    this.tasi(dt)},
  dik(t,a){const[x,z]=this.dip(t),y=macroH(x,z)+.05,c=Math.cos(a),s=Math.sin(a);t._.m.forEach((m,i)=>{const q=DV.m[i];m.position.set(x+Math.sin(t.a)*c*q,y+s*q+c*DV.r[i],z+Math.cos(t.a)*c*q);m.rotation.set(-a,t.a,0)})},
  ne(t){const w=G.winch;if(G.veh)return w?.dv?.t==t?'{cek|Çek} basılı tut ya da geri git: ağaç kenara döner':'Yol kapalı: in, ağacı testereyle kes ya da halatla çek';if(this.tas)return'Parçayı yolun dışına taşı';if(w?.el)return'Halatı ağacın tepesine bağla';if(w?.dv?.t==t)return'Kumandayla ağacı yol kenarına çek';if(this.ks>0)return'';return t.c==0?'Gövdenin ortasına yaklaş, testereyle iki yerden kes':t.c==3?'Kesilen parçaları yol kenarına taşı':'Bir yerden daha kes'},
  // --- yaya eylemleri
  uz(t,i,x,z){const k=t._.k[i];if(!k)return 1e9;const dx=x-k.x,dz=z-k.z,w=clamp(dx*k.s+dz*k.c,-k.hl,k.hl);return Math.hypot(dx-k.s*w,dz-k.c*w)},
  act(){if(this.tas)return{t:'Yere bırak',f:()=>this.birak()};const p=Me.pos;let b=null,bd=1.55;for(const t of this.U){if(t.f||Math.hypot(t.x-p.x,t.z-p.z)>17)continue;
      for(const i of[0,1])if(!(t.c>>i&1)&&Math.abs(t.g)<1.2){const[x,z]=this.nokta(t,DV.k[i]),d=Math.hypot(x-p.x,z-p.z);if(d<bd){bd=d;const o=t._.kp?.[i]||0;b={t:o?`Kesiliyor %${Math.round(o*100)}`:'Testereyle kes (basılı tut)',hold:1,f:dt=>this.kes(t,i,dt)}}}
      if(this.ks<=0)for(let i=0;i<3;i++){if((i==0?!(t.c&1):i==2?!(t.c&2):t.c!=3)||t.p[i]==2||t.p[i]&&t.kp==null&&this.disi(t.p[i]))continue;const d=this.uz(t,i,p.x,p.z)+.25;if(d<bd){bd=d;b={t:i==2?'Dallı parçayı sürükle':'Kütüğü omuzla',f:()=>this.al(t,i)}}}}return b},
  halat(p,bd){for(const t of this.U)if(!t.f&&!t.c&&!t.d&&!t._.o)for(const z of[10.4,8.6,6.5])/* tepeye yakın: kaldıraç */{const[x,Z]=this.nokta(t,z),d=Math.hypot(x-p.x,Z-p.z);if(d<Math.min(bd,1.7))return{d,t:'Halatı ağaca bağla',f:()=>{const q=this.nokta(t,z);Yolda.bagla({x:q[0],y:this.zem(...q)+.3,z:q[1],dv:{t,z}})}}}return null},
  kes(t,i,dt){if(!(t.c>>i&1)){const _=t._,kp=_.kp||(_.kp=[0,0]);if(this.ks<=0){Snd.testere?.(1);this.yan=0}this.ks=1;this.kt={t,i};const[x,z]=this.nokta(t,DV.k[i]),y=t.a+t.g,c=Math.cos(y),s=Math.sin(y);if(!this.yan)this.yan=(Me.pos.x-x)*c-(Me.pos.z-z)*s>0?1:-1;const u=this.yan*.93,k=1-Math.exp(-dt*7);
      Me.pos.x=lerp(Me.pos.x,x+c*u,k);Me.pos.z=lerp(Me.pos.z,z-s*u,k);Me.a+=wrapA(Math.atan2(-c*u,s*u)-Me.a)*k;Me.v=0;kp[i]=Math.min(1,kp[i]+dt/(i?3.6:4.8));Snd.testereYuk?.(1);const h=this.zem(x,z)+DV.r[i]*2*(1-kp[i]*.8);
      for(let q=0;q<3;q++)Particles.emit(1,x+rnd(.12),h,z+rnd(.12),c*u*(1.2+Math.random())+rnd(.7),.4+Math.random()*1.6,-s*u*(1.2+Math.random())+rnd(.7),.006+Math.random()*.011,.7,[.62,.46,.25],1);
      if(kp[i]>=1){t.c|=1<<i;kp[i]=0;this.ks=.05;Snd.play('dal_kir',.7,1.15);Snd.thump(.55);this.yerles(t);if(_.o){_.kl=G.t+1.6;Ag.olay('kes',_.o,_.i,i)}else{Ag.gT=0;Save.now()}if(t.c==3)G.msg(t.kp!=null?'Üç tomruk hazır, köprü başına taşı':'Ağaç üç parça oldu, kenara taşı','iyi')}}},
  sus(){this.kt=null;Snd.testere?.(0)},
  al(t,i){this.tas={t,i};if(t._.k[i]){Col.sil(t._.k[i]);t._.k[i]=null}t.p[i]=1;Snd.step(.4,false,'ahsap');if(t._.o){t._.kl=G.t+1.6;Ag.olay('dal',t._.o,t._.i,[i,1])}if(t.kp!=null)Kopru.canlan(Kopru.L[t.kp],'kur');else G.msg(i==2?'Sürüklüyorsun: yolun dışına bırak':'Omzunda: yolun dışına bırak')},
  disi:p=>Array.isArray(p)&&Math.abs(dataAt(p[0],p[1])[0])>4.5,
  birak(){const o=this.tas;if(!o)return;if(o.t.kp!=null&&Kopru.tomruk(o.t,o.i)){this.tas=null;this.yerles(o.t);return}const{t,i}=o,s=Math.sin(Me.a),c=Math.cos(Me.a);let x,z;if(i==2){x=Me.pos.x-s*2.1-c*.3;z=Me.pos.z-c*2.1+s*.3}else{x=Me.pos.x-c*.75;z=Me.pos.z+s*.75}t.p[i]=[r2_(x),r2_(z),+(Me.a+(i==2?PI:0)).toFixed(3)];this.tas=null;this.yerles(t);Snd.thump(.6);Snd.play('darbe',.45,.8,{n:4});for(let q=0;q<8;q++)Particles.emit(1,x+rnd(.6),Me.pos.y+.1,z+rnd(.6),rnd(1.5),1+Math.random(),rnd(1.5),.02,.8,MUDC,1);
    if(t._.o){t._.kl=G.t+1.6;Ag.olay('dal',t._.o,t._.i,[i,...t.p[i]]);if(this.disi(t.p[i]))Sirket.ek(12,'Arkadaşına yardım')}else if(t.kp!=null)Save.now();else{Ag.gT=0;this.bak(t);if(!t.d&&!this.disi(t.p[i]))G.msg('Yolun dışına kadar taşı','kotu');Save.now()}},
  // yol açıldı mı: orta parça ve komşularından biri yolun dışında ya da ağaç bütün halde kenara dönmüş
  bak(t){if(t.d||t.kp!=null)return;const e=t.p.map(q=>this.disi(q));if(e[1]&&(e[0]||e[2])||Math.abs(t.g)>1.18){t.d=1;Sirket.d.agac++;Sirket.ek(40,'Yol açıldı');Snd.tone(620,930,.22,'sine',.12);Save.now()}},
  // --- halatla çekme: ağaç dibinden döner
  uc(w,o){const{t,z}=w.dv,[x,Z]=this.nokta(t,z);return o.set(x,this.zem(x,Z)+.3,Z)},
  cek(w,f,h){const t=w.dv.t;if(f<8e3||!t._)return;const y=t.a+t.g,dx=(w.px-w.x),dz=(w.pz-w.z),l=Math.hypot(dx,dz)||1,n=(dx*Math.cos(y)-dz*Math.sin(y))/l,g=clamp(t.g+Math.sign(n)*Math.min(1,Math.abs(n)*1.6)*clamp((f-8e3)/3e4)*.17*h,-1.36,1.36);if(g==t.g)return;t.g=g;this.sr=(this.sr||0)+h;if(this.sr>.1){this.sr=0;this.yerles(t);const q=this.nokta(t,6+Math.random()*5);Particles.emit(1,q[0],macroH(...q)+.1,q[1],rnd(1.4),1+Math.random(),rnd(1.4),.03,.8,MUDC,1);if(Math.random()<.06)Snd.play('dal_kir',.25,.7+Math.random()*.4)}if(Math.abs(g)>1.18)this.bak(t)},
  // --- taşınan parça ve testere
  tasi(){const o=this.tas;if(!o)return;if(G.veh||G.yolcu){this.birak();return}this.tasK(o.t._.m[o.i],o.i,Me.b.o.position,Me.a,Me.v)},
  // parçayı taşıyanın omzuna ya da eline koy (oyuncu ve trafik şoförü)
  tasK(m,i,p,a,v){const s=Math.sin(a),c=Math.cos(a);m.visible=true;if(i==2){const x=p.x-c*.36,z=p.z+s*.36,L=4.3,bx=x-s*(L-.6),bz=z-c*(L-.6),y0=p.y+.72,y1=this.zem(bx,bz)+.1;m.position.set(x-s*(L/2-.5),(y0+y1)/2,z-c*(L/2-.5));m.rotation.set(-Math.atan2(y1-y0,L-.6),a+PI,0)}
    else{const w=v>.2?Math.sin(G.t*8)*.015:0;m.position.set(p.x-c*.31+s*.1,p.y+1.5+DV.r[i]*.86+w,p.z+s*.31+c*.1);m.rotation.set(.05+w,a,0)}},
  durum(){return Kopru.el?6:this.tas?this.tas.i==2?7:6:this.ks>0?5:0},
  hiz(){return Kopru.el?.8:this.tas?this.tas.i==2?.5:.62:1},
  // el pozu (kendi avatarım ve arkadaşlar): 5 kesme, 6 omuzda, 7 sürükleme
  poz(b,k,t,T,yer){const E=b.el||El.hazir(b),{L,R}=E.h,M=b.o.matrixWorld,P=(x,y,z)=>V3(x,y,z).applyMatrix4(M),Y=(x,y,z)=>V3(x,y,z).transformDirection(M);b.o.updateWorldMatrix(true,true);
    const tut=(h,c,d,e=0,ku)=>{const X=Y(1,0,0),a=d.clone().addScaledVector(V3().crossVectors(d,X),e).normalize(),f=V3().crossVectors(a,X.negate()).normalize();El.hedef(h,c.clone(),f,a.clone(),h.p,h.q);h.c=1.2;El.coz(h,ku||Y(h.sg*.9,-.7,-.3))};
    if(k==5){const gh=(yer??.45)+.04,h=clamp(gh,.44,1),v=Math.sin(t*61)*.004;Yolda.egil(b,clamp(1.72-h*1.05,.5,1.3));T.visible=true;const e=-lerp(.55,.2,clamp((gh-.15)/.5)),o=P(-.03+v,h+.07,.5+v),x=Y(1,0,0),z=Y(0,Math.sin(e),Math.cos(e)),y=V3().crossVectors(z,x);T.position.copy(o);T.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(x,y,z));T.updateMatrixWorld();const q=(a,b,c)=>V3(a,b,c).applyMatrix4(T.matrixWorld);
      tut(R,q(0,.035,-.285),y.clone().multiplyScalar(.8).addScaledVector(z,.45));{const f=Y(.25,-.75,.6).normalize(),a=x.clone().negate();El.hedef(L,q(.0,.128,.04),f,a,L.p,L.q);L.c=1.2;El.coz(L,Y(.9,-.3,-.3))}}
    else{T.visible=false;if(k==6){const a=Y(0,.05,1),c=P(-.4,1.52,.34);{const f=Y(.35,.93,.05).normalize();El.hedef(R,c,f,a.clone(),R.p,R.q);R.c=.7;El.coz(R,Y(-.7,-.6,.5))}}else if(k==7){Yolda.egil(b,.16);tut(R,P(-.36,.74,-.02),Y(0,.12,1),0)}}},
  eller(dt){const y=!G.veh&&!G.yolcu,k=y?this.durum():0;if(k){let h=null;if(k==5&&this.kt){const{t,i}=this.kt,q=this.nokta(t,DV.k[i]);h=this.zem(...q)+DV.r[i]*2.1*(1-(t._.kp?.[i]||0))-Me.b.o.position.y+.05}this.poz(Me.b,k,G.t,this.ts,h)}else this.ts.visible=false;
    for(const p of Ag.P.values()){const A=p.adam;if(!A)continue;const q=Ag.bul(p.b)?0:p.el|0;if(q>=5&&q<=7){if(!p.ts){p.ts=new THREE.Mesh(this.ts.geometry,MATS.stat);G.scene.add(p.ts)}this.poz(A,q,G.t,p.ts,.35)}else if(p.ts)p.ts.visible=false}},
  // --- birlikte oynama: herkesin ağacı kendi siparişine ait, arkadaşlar kesip taşıyabilir
  paket(){const p=(G.veh||G.yolcu)?.pos||Me.pos;return(G.job?.agac||[]).map((t,i)=>[t,i]).filter(([t])=>Math.hypot(t.x-p.x,t.z-p.z)<420&&t._).slice(0,2).map(([t,i])=>[i,t.x,t.z,t.a,t.c,r3(t.g),t.f?1:0,t.d,...t.p])},
  gel(pr,D){pr.dv=Array.isArray(D)?D.slice(0,2).filter(a=>Array.isArray(a)&&a.length==11&&a.slice(0,8).every(Number.isFinite)):[]},
  uzak(){const gor=new Set();for(const pr of Ag.P.values())for(const a of pr.dv||[]){const id=pr.id+'/'+a[0];gor.add(id);let t=this.U.find(q=>q._.id==id&&q.x==a[1]&&q.z==a[2]);const P=a.slice(8).map(q=>q===1?1:Array.isArray(q)&&q.length==3&&q.every(Number.isFinite)?q:0);if(!t){t={x:a[1],z:a[2],a:sayi(a[3],-9,9),c:a[4]&3,g:sayi(a[5],-1.4,1.4),p:P,f:a[6]?1:0,d:a[7]?1:0};this.ekle(t,pr.id);t._.id=id;t._.i=a[0];continue}
        const _=t._;_.o=pr.id;if((_.kl||0)>G.t||this.tas?.t==t)continue;if(t.f&&!_.t&&!a[6]){_.t=.001;t.f=2}t.d=a[7]?1:0;const k=JSON.stringify([a[4]&3,a[5],P]);if(!t.f&&k!=_.im){_.im=k;t.c=a[4]&3;t.g=sayi(a[5],-1.4,1.4);t.p=P;this.yerles(t)}}
    for(const pr of Ag.P.values())if(pr.adam&&(pr.el==6||pr.el==7))for(const t of this.U)if(t._.o==pr.id){const i=t.p.indexOf(1);if(i>=0){const m=t._.m[i],o=pr.adam.o,a=o.rotation.y,s=Math.sin(a),c=Math.cos(a);if(i==2){m.position.set(o.position.x-c*.36-s*1.65,o.position.y+.42,o.position.z+s*.36-c*1.65);m.rotation.set(.17,a+PI,0)}else{m.position.set(o.position.x-c*.31+s*.1,o.position.y+1.5+DV.r[i]*.86,o.position.z+s*.31+c*.1);m.rotation.set(.05,a,0)}}}
    for(const t of[...this.U])if(t._.o&&!gor.has(t._.id))this.kaldir(t);this.uzN=this.U.some(t=>t._.o)},
  olay(pr,t,a,b){const T=G.job?.agac?.[a|0];if(!T||!T._)return;if(t=='kes'){if((b|0)>1)return;T.c|=1<<(b|0);this.yerles(T);G.msg(pr.ad+' ağacı kesti','iyi')}else if(Array.isArray(b)){const i=b[0]|0;if(i<0||i>2)return;if(b[1]===1&&b.length==2)T.p[i]=1;else if(b.length==4&&b.slice(1).every(Number.isFinite)&&Math.hypot(b[1]-T.x,b[2]-T.z)<90)T.p[i]=b.slice(1);this.yerles(T);this.bak(T)}Ag.gT=0;Save.now()}
};
