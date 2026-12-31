'use strict';
// ---- Yolda kalma ve kurtarma: çamur bataklığı, kazık + halat + kumanda, arkadaş çekmesi ----
const _y1=V3(),_y2=V3(),_y3=V3(),_y4=V3(),_yq=new THREE.Quaternion(),_ym=new THREE.Matrix4();
// kalın çelik halat: 24 parçalı boru, zemine oturur
class Halat extends THREE.Mesh{constructor(){const N=24,K=6,g=new THREE.BufferGeometry(),ix=[];for(let i=0;i<N;i++)for(let k=0;k<K;k++){const a=i*K+k,b=i*K+(k+1)%K;ix.push(a,a+K,b,b,a+K,b+K)}g.setAttribute('position',new THREE.BufferAttribute(new Float32Array((N+1)*K*3),3).setUsage(THREE.DynamicDrawUsage));g.setAttribute('normal',new THREE.BufferAttribute(new Float32Array((N+1)*K*3),3).setUsage(THREE.DynamicDrawUsage));g.setIndex(ix);
    super(g,Halat.m||(Halat.m=new THREE.MeshStandardMaterial({color:0x8b8f92,roughness:.42,metalness:.75,envMapIntensity:1.3})));this.frustumCulled=false;this.castShadow=true;this.visible=false;this.P=Array.from({length:N+1},()=>V3())}
  ciz(w,r=.014){const P=this.P,N=24,K=6,ax=w.px,ay=w.py,az=w.pz,D=Math.hypot(w.x-ax,w.y-ay,w.z-az),sl=Math.max(0,w.len-D),sag=Math.min(3,Math.sqrt(sl*Math.max(D,1))*.42)+(w.f>4000?0:.03*D*.3);for(let i=0;i<=N;i++){const k=i/N,p=P[i].set(lerp(ax,w.x,k),lerp(ay,w.y,k)-4*k*(1-k)*sag,lerp(az,w.z,k));if(i&&i<N){const g=macroH(p.x,p.z)+Deform.get(p.x,p.z)+.02;if(p.y<g)p.y=g}}this.deri(r)}
  // P noktalarının çevresine boru ör
  deri(r){const P=this.P,N=24,K=6;const A=this.geometry.attributes.position,B=this.geometry.attributes.normal,q=A.array,n=B.array;for(let i=0;i<=N;i++){_y1.subVectors(P[Math.min(N,i+1)],P[Math.max(0,i-1)]).normalize();_y2.set(0,1,0).cross(_y1);if(_y2.lengthSq()<1e-4)_y2.set(1,0,0);_y2.normalize();_y3.crossVectors(_y1,_y2);for(let k=0;k<K;k++){const a=k/K*TAU,c=Math.cos(a),s=Math.sin(a),j=(i*K+k)*3;for(const[o,e]of[[0,'x'],[1,'y'],[2,'z']]){n[j+o]=_y2[e]*c+_y3[e]*s;q[j+o]=P[i][e]+n[j+o]*r}}}A.needsUpdate=B.needsUpdate=true}}
const Yolda={kz:null,kum:false,is:null,uz:0,ipucu:'',
  R:()=>Gelis.halat(),
  mesh(n){const m=new THREE.Mesh(G.P[n].geometry,MATS.stat);m.castShadow=m.receiveShadow=true;return m},
  init(){const s=G.scene;this.kzm=this.mesh('t_kazik');this.bal=this.mesh('t_balyoz');this.kmm=this.mesh('t_kumanda');this.kan=this.mesh('t_kanca');for(const m of[this.kzm,this.bal,this.kmm,this.kan]){m.visible=false;s.add(m)}this.sar=new THREE.Mesh(new THREE.TorusGeometry(1,.02,6,28).rotateX(PI/2),Halat.m||new Halat().material);this.sar.visible=false;s.add(this.sar)},
  // sırt çantası omurgaya bağlı
canta(b){if(b.cnt)return;const k=b.o.getObjectByName('Bip01_Spine2')||b.o.getObjectByName('Bip01_Spine1');if(!k||b.cur!='idle'||(b.cnB=(b.cnB||0)+1)<25)return;b.o.updateWorldMatrix(true,true);const c=b.cnt=this.mesh('t_canta'),p=b.o.worldToLocal(k.getWorldPosition(V3()));_ym.copy(b.o.matrixWorld).multiply(new THREE.Matrix4().makeTranslation(p.x,p.y-.02,p.z-.2));c.matrixAutoUpdate=false;c.matrix.copy(k.matrixWorld).invert().multiply(_ym);k.add(c)},
  // --- sipariş alınınca yol üstüne batak yerleştir: %25 hiç, %35 bir, %25 iki, %15 üç
  // yol eşit parçalara bölünür, her parçaya bir batak düşer: hiçbir sefer batmadan bitmez
  kur(j){const P=route(j.from,j.to).pts,n=G.done?clamp(Math.round(P.length/430+Math.random()*1.3),1,6):1,L=j.bat=[],bo=(P.length-120)/n;for(let q=0;q<60*n&&L.length<n;q++){const i=60+bo*((q%n)+Math.random())|0,[x,Z]=P[i]||[];if(x==null)break;if(Object.values(SITES).some(s=>Math.hypot(s.x-x,s.z-Z)<s.r+55)||W.rivDist(x,Z)<28||L.some(b=>Math.hypot(b.x-x,b.z-Z)<230)||W.bridges.some(b=>Math.hypot(b.x-x,b.z-Z)<40))continue;const a=P[i-8],b=P[i+8];if(Math.abs(macroH(...a)-macroH(...b))>2.1)continue;
      L.push({x:r2_(x),z:r2_(Z),r:7,h:Math.random()<.3?1:0,d:0})}this.boya()},
  // zemin en çok üç batağı birden çizer: en yakın üçü
  boya(){const o=(G.veh||G.yolcu)?.pos||Me.pos,u=b=>Math.hypot(b.x-o.x,b.z-o.z),L=(G.job?.bat||[]).filter(b=>b.d<2).sort((a,b)=>(b.d==1)-(a.d==1)||u(a)-u(b)).slice(0,3);W.bat=L;GU.uBat.value.forEach((v,i)=>{const b=L[i];b?v.set(b.x,b.z,b.r):v.set(0,0,0)})},
  temiz(){for(const v of Vehs)if(!v.kisi)v.bat=null;W.bat=[];GU.uBat.value.forEach(v=>v.set(0,0,0))},
  cik(v,m){const b=v.bat;if(!b)return;b.b.d=2;v.bat=null;this.boya();v.sleep=0;if(m){G.msg(m,'iyi');Snd.tone(620,930,.2,'sine',.1)}},
  arac(){const j=G.job;return j?j.kg?Vehs[0]:Vehs.find(v=>v.bed):null},
  // --- her kare
  // uzun süre batmadan gidildiyse ileride yeni bir batak açılır
  yolda(dt){const j=G.job,v=G.veh;if((this.bT=(this.bT||0)-dt)<0){this.bT=1.5;if((j?.bat||[]).length>3)this.boya()}if(!j?.bat||G.done<1||!v||v!=this.arac()||v.bat||v.v.length()<2.5||!(j.kg?v.trailer?.cargoM>0:v.bed?.fill>2)){if(v?.bat)this.yT=170+Math.random()*90;return}this.yT=(this.yT??150)-dt;if(this.yT>0)return;this.yT=5;const L=j.bat,o=nearestRoad(v.pos.x,v.pos.z),P=o.r.P;if(L.length>11||o.d>5||L.some(b=>b.d<2&&Math.hypot(b.x-v.pos.x,b.z-v.pos.z)<300))return;const q=P[o.i+2]||P[o.i],e=P[o.i-2]||P[o.i],f=v.fwd,yn=(q[0]-e[0])*f.x+(q[1]-e[1])*f.z>0?1:-1;for(const u of[72,80,88,96]){const i=o.i+yn*u,C=P[i],A=P[i-8],B=P[i+8];if(!A||!B||i<30||i>P.length-30||Object.values(SITES).some(s=>Math.hypot(s.x-C[0],s.z-C[1])<s.r+55)||W.rivDist(C[0],C[1])<28||W.bridges.some(b=>Math.hypot(b.x-C[0],b.z-C[1])<44)||Math.abs(macroH(...A)-macroH(...B))>2.1||(j.agac||[]).some(t=>Math.hypot(t.x-C[0],t.z-C[1])<45)||Trafik.sah&&Math.hypot(Trafik.sah.x-C[0],Trafik.sah.z-C[1])<45)continue;L.push({x:r2_(C[0]),z:r2_(C[1]),r:7,h:Math.random()<.3?1:0,d:0});this.boya();this.yT=170+Math.random()*90;Save.now();return}},
  adim(dt){const w=G.winch,t=this.arac();this.ipucu='';this.yolda(dt);for(const v of Vehs){if(v.cekT>0)v.cekT-=dt;if(v.yedT>0)v.yedT-=dt}
    for(const v of Vehs)if(v.d.kind=='truck'&&(v.fm||v.type=='kamyon')){if(!v.mkr){v.mkr=this.mesh('t_makara');v.root.add(v.mkr)}v.mkr.position.set(0,.86,(v.d.on||3.5)+.02);v.mkr.visible=!KAPI[ARAC[v.kod]?.kp||v.kod]?.tam/* yeni tırların vinci tamponun içinde */&&!!v.fm}
    if(t&&!t.uzak){const j=G.job,b=t.bat,yuk=j.kg?t.trailer.cargoM>0:t.bed.fill>2;
      if(!b){if(yuk)for(const q of j.bat||[])if(q.d<2&&Math.hypot(q.x-t.pos.x,q.z-t.pos.z)<q.r*.8){q.d=1;t.bat={b:q,h:q.h,ax:t.pos.x,az:t.pos.z,t:0};t.sleep=0;Snd.thump(1);if(t==G.veh)G.camB=0;break}}
      else{b.t+=dt;const sp=t.v.length();if(!b.dur&&(sp<.35||b.t>6)){b.dur=1;b.x=t.pos.x;b.z=t.pos.z;G.msg(b.h?'Çamura gömüldün! 4x4 ve kilidi aç, gazı az ver':'Tekerler gömüldü, tır kıpırdamıyor!','kotu')}if(b.dur&&Math.hypot(t.pos.x-b.x,t.pos.z-b.z)>5.5)this.cik(t,'Kurtuldun!');else if(b.dur)this.ipucu=this.ne(t,w)}}
    // vinç isteği: kabin düğmesi, kumanda ya da arkadaşın kumandası
    let uz=0;if(Ag.oda&&w)for(const p of Ag.P.values())if(p.km&&p.km[0]==Ag.nid(w.v))uz=p.km[1];const c=w&&!w.el?(G.tus||uz||0):0;if(c!=G.winchPull&&w){if(c)Snd.ratchet();w.v.sleep=0}G.winchPull=c;for(const v of Vehs)v.kum=c&&w.v==v?1:0;if(c>0&&w.f>1.3e5&&(this.ses=(this.ses||0)-dt)<0){this.ses=2.4;Snd.play('el_freni',.5,.6)}
    if(w){if(w.v.sil||w.av&&w.av.sil)G.winch=null;else if(w.el){const h=this.el(Me.b,_y1);w.x=h.x;w.y=h.y;w.z=h.z;const p=vincN(w.v,_y2);w.px=p.x;w.py=p.y;w.pz=p.z;w.len=p.distanceTo(h)+.6;w.f=0}}
    // eşyaların yeri
    const k=this.kz;this.kzm.visible=!!k;if(k){this.kzm.position.set(k.x,k.y+k.h,k.z);this.kzm.rotation.set(-.12*Math.cos(k.a),0,.12*Math.sin(k.a),'YXZ')}
    this.kan.visible=!!w;if(w){this.kan.position.set(w.x,w.y,w.z);const d=_y1.set(w.px-w.x,w.py-w.y,w.pz-w.z).normalize();this.kan.quaternion.setFromUnitVectors(_y2.set(0,1,0),d)}
    this.sar.visible=!!(w&&w.ag);if(w&&w.ag){this.sar.position.set(w.ag.x,w.y,w.ag.z);this.sar.scale.set(w.ag.r+.04,1.6,w.ag.r+.04)}
    if(this.is)this.isle(dt);const yaya=!G.veh&&!G.yolcu;if(!yaya)this.kum=false;if(!this.kum&&yaya)G.tus=0;this.canta(Me.b);if(Me.b.cnt)Me.b.cnt.visible=yaya;for(const p of Ag.P.values())if(p.adam){this.canta(p.adam);if(p.adam.cnt)p.adam.cnt.visible=!Ag.bul(p.b)}},
  el(b,o){const h=b.o.getObjectByName('Bip01_R_Finger2')||b.o.getObjectByName('Bip01_R_Hand');return h.getWorldPosition(o)},
  // saplanınca sıradaki adımı söyle
  ne(t,w){if(G.veh==t){if(t.bat.h&&(!t.awd||!t.diff))return'Hafif batak: 4x4 {awd} ve diferansiyel kilidini {diff} aç, yavaş çık';if(w&&w.v==t&&!w.el)return'Halat bağlı: {cek|Çek} basılı tut ya da inip kumandayı kullan';return Ag.oda&&Ag.P.size?'Arkadaşından yardım iste ya da in, halatı al':'Saplandın: el frenini çek, in, ön tampondan halatı al'}
    if(G.veh||G.yolcu)return'';if(!w)return'Tırın ön tamponuna git, halatı tamburdan al';if(w.el)return'Halatı ileri götür: ağaca bağla ya da kazık çak';return this.kum?'{cek|ÇEK} basılı tut':'Kumandayı çantadan al, tırı çek'},
  on(v,o){return vincN(v,o).addScaledVector(v.fwd,.35)},
  // --- yerdeki eylemler
  act(){const w=G.winch,p=Me.pos;if(!this.is&&!w?.el){const d=Tesis.act()||Kurtar.act()||Kopru.act()||Devrik.act()||Yer.act();if(d)return d}if(this.is)return{t:this.is.k=='cak'?'Kazık çakılıyor':'Kazık sökülüyor',f(){}};const d=q=>Math.hypot(q.x-p.x,q.z-p.z),k=this.kz;
    if(w&&w.el){let b=null,bd=2.3;if(k&&!k.is&&d(k)<bd){bd=d(k)*.7;b={t:'Halatı kazığa bağla',f:()=>this.bagla({x:k.x,y:k.y+.5,z:k.z,kz:1})}}for(const pr of Ag.P.values())if(pr.kz&&d(pr.kz)<bd){bd=d(pr.kz)*.7;const q=pr.kz;b={t:'Halatı '+pr.ad+' kazığına bağla',f:()=>this.bagla({x:q.x,y:q.y+.5,z:q.z})}}
      for(const u of Vehs){if(u==w.v||u.d.kind!='truck'&&!u.b&&u.type!='otom'||(u.type=='otom'||u.npc?.sf)&&!u.root.visible||u.kisi&&!u.gordu)continue;if(u.type=='otom'||u.npc?.sf){for(const l of Kurtar.uc(u)){const q=u.toW(_y1.copy(l),_y1),D=d(q);if(D<bd){bd=D;b={t:'Halatı '+(u.npc?'tıra':'arabaya')+' bağla',f:()=>this.bagla({av:u,al:l})}}}continue}for(const z of[u.d.box[0][1]+u.d.box[0][3],u.d.box[0][1]-u.d.box[0][3]]){if(u.trailer&&z<0)continue;const q=u.toW(_y1.set(0,.85,z),_y1),D=d(q);if(D<bd){bd=D;b={t:'Halatı '+(u.npc?'duran tıra':u.kisi?(Ag.P.get(u.kisi)?.ad||'arkadaş')+' tırına':{tir:'tıra',kamyon:'kamyona',exc:'ekskavatöre',yardim:'yardım aracına'}[u.type])+' bağla',f:()=>this.bagla({av:u,al:V3(0,.85,z)})}}}}
      {const q=Kopru.halat(p,bd)||Devrik.halat(p,bd);if(q){bd=q.d;b=q}}
      if(!b)for(const c of Col.near(p.x,p.z,3,[])){if(!c.tree&&!c.rock)continue;const D=d(c)-c.r;if(D<1.5&&D<bd){bd=D;b={t:c.tree?'Halatı ağaca bağla':'Halatı kayaya bağla',f:()=>this.bagla({x:c.x,y:macroH(c.x,c.z)+(c.tree?.75:.6),z:c.z,ag:c})}}}
      if(b)return b;const D=d(this.on(w.v,_y1));if(D<1.9)return{t:'Halatı geri sar',f:()=>{G.winch=null;Snd.ratchet()}};if(D>8&&!k)return{t:'Buraya kazık çak',f:()=>this.cak()};return null}
    if(w){const yk=d(w)<2.6,o=w.v.bat;if(!this.kum&&(o||!yk||w.yeni)&&d(w.v.pos)<45)return{t:'Kumandayı eline al',f:()=>this.kumAl(1)};if(yk&&!(this.kum&&(o||G.tus)))return{t:'Halatı sök',f:()=>this.sok()};if(!this.kum&&d(this.on(w.v,_y1))<1.7)return{t:'Halatı sök',f:()=>this.sok()};return null}
    // arkadaşın halatı bağlıysa onun vincini de kumandayla çekebiliriz
    if(!this.kum)for(const pr of Ag.P.values())if(pr.w&&!pr.wel&&pr.tir.gordu&&d(pr.tir.pos)<16&&pr.tir.pos)if(!Ag.bul(pr.b)||pr.tir.v.length()<.5){const T=Ag.bul(pr.w[0]);if(T&&T.kisi)return{t:pr.ad+' tırını kumandayla çek',f:()=>this.kumAl(1)}}
    if(k&&d(k)<1.6)return{t:'Kazığı sök',f:()=>{this.don(k,.62);this.is={k:'sok',t:0}}};
    let b=null,bd=1.75;for(const v of Vehs)if(v.d.kind=='truck'&&!v.uzak&&!v.kisi){const D=d(this.on(v,_y1));if(D<bd){bd=D;b=v}}if(b)return{t:'Halatı tamburdan al',f:()=>this.al(b)};return null},
  al(v){G.winch={v,el:1,x:Me.pos.x,y:Me.pos.y+1,z:Me.pos.z,len:1,f:0};v.park=true;this.kum=false;Snd.ratchet();G.msg('Halat elinde. '+this.R()+' metreye kadar yürü')},
  bagla(h){const w=G.winch;if(!w)return;w.el=0;w.yeni=1;w.av=h.av||null;w.al=h.al||null;w.ag=h.ag&&h.ag.tree?h.ag:null;w.kz=h.kz||0;w.dv=h.dv||null;if(h.av){const q=h.av.toW(_y1.copy(h.al),_y1);w.x=q.x;w.y=q.y;w.z=q.z;h.av.sleep=0}else{w.x=h.x;w.y=h.y;w.z=h.z}const p=vincN(w.v,_y2);w.len=Math.hypot(w.x-p.x,w.y-p.y,w.z-p.z)+.5;w.px=p.x;w.py=p.y;w.pz=p.z;Snd.ratchet();G.msg('Halat bağlandı','iyi');Ag.gT=0},
  sok(){G.winch=null;G.tus=0;this.kum=false;Snd.ratchet();G.msg(this.kz?'Halat söküldü, tambura sarıldı. Kazığı da al':'Halat söküldü, tambura sarıldı');Ag.gT=0},
  kumAl(x){this.kum=!!x;if(G.winch)G.winch.yeni=0;Snd.click();if(!x)G.tus=0;UI.sync()},
  // kumandanın yönettiği tır: kendi halatım, yoksa yakındaki arkadaşınki
  hedefK(){const w=G.winch;if(w&&!w.el)return{v:w.v,f:w.f,len:Math.hypot(w.x-w.px,w.z-w.pz)};for(const pr of Ag.P.values())if(pr.w&&!pr.wel){const v=Ag.bul(pr.w[0]);if(v&&v.kisi&&v.pos.distanceTo(Me.pos)<45){const p=vincN(v,_y1);return{v,n:pr.w[0],f:pr.gf||0,len:Math.hypot(pr.hx-p.x,pr.hz-p.z)}}}return null},
  don(k,D=1){Me.a=Math.atan2(k.x-Me.pos.x,k.z-Me.pos.z);Me.v=0;Me.pos.x=k.x-Math.sin(Me.a)*D;Me.pos.z=k.z-Math.cos(Me.a)*D},
  cak(){if(this.is||this.kz)return;const s=Math.sin(Me.a),c=Math.cos(Me.a),x=Me.pos.x+s,z=Me.pos.z+c;if(ground(x,z).surf==3||GR.water>.05){G.msg('Buraya kazık çakılmaz','kotu');return}for(const q of Col.near(x,z,1,[]))if(q.r&&Math.hypot(q.x-x,q.z-z)<q.r+.3){G.msg('Biraz açığa çak','kotu');return}
    const v=G.winch?.v||Vehs[0];this.kz={x,z,y:macroH(x,z)+detailH(x,z,dataAt(x,z)),h:.75,a:Math.atan2(x-v.pos.x,z-v.pos.z),is:1};Me.v=0;this.is={k:'cak',t:0,n:0}},
  isle(dt){const s=this.is,k=this.kz;if(!k){this.is=null;return}s.t+=dt;if(s.k=='cak'){const u=s.t/.78,i=Math.floor(u+.2);if(i>s.n){s.n=i;k.hh=.75-i*.09;Snd.demir();for(let q=0;q<5;q++)Particles.emit(1.5,k.x+rnd(.1),k.y+.05,k.z+rnd(.1),rnd(1.2),1+Math.random(),rnd(1.2),.02+Math.random()*.02,.8,MUDC,1)}k.h=toward(k.h,k.hh??.75,dt*2.2);if(u>=5){this.is=null;k.is=0;k.h=.3;G.msg('Kazık sağlam','iyi');if(G.winch?.el)this.bagla({x:k.x,y:k.y+.5,z:k.z,kz:1})}}
    else{k.h=.3+.75*sstep(.35,1.3,s.t);if(s.t>1.45){this.is=null;this.kz=null;Snd.step(.6,false);G.msg('Kazık çantada')}}},
  // --- ellerin yaptığı iş (kendi avatarım ve arkadaşlar)
  durum(){return Teker.durum()||Pompa.durum()||Devrik.durum()||Kurtar.durum()||(this.is?this.is.k=='cak'?3:4:this.kum?2:G.winch?.el?1:0)},
  // beli öne eğ (rad): omurganın iki kemiğine paylaştır
  egil(b,r){const X=V3(1,0,0).transformDirection(b.o.matrixWorld),q=new THREE.Quaternion().setFromAxisAngle(X,r/2);for(const n of['Bip01_Spine1','Bip01_Spine2']){const k=b.o.getObjectByName(n);if(!k)continue;const w=k.getWorldQuaternion(new THREE.Quaternion()),p=k.parent.getWorldQuaternion(new THREE.Quaternion()).invert();k.quaternion.copy(p.multiply(q.clone().multiply(w)));k.updateMatrixWorld(true)}},
  poz(b,k,t,kz,B,M){if(k==10||k==11){if(b!=Me.b)B.visible=M.visible=false;return}const E=b.el||El.hazir(b),{L,R}=E.h,m=b.o.matrixWorld,P=(x,y,z)=>V3(x,y,z).applyMatrix4(m),Y=(x,y,z)=>V3(x,y,z).transformDirection(m);b.o.updateWorldMatrix(true,true);
    const tut=(h,c,d,e=0)=>{const X=Y(1,0,0),a=d.clone().addScaledVector(V3().crossVectors(d,X),e).normalize(),f=V3().crossVectors(a,X.negate()).normalize();El.hedef(h,c.clone(),f,a.clone(),h.p,h.q);h.c=1.22;El.coz(h,Y(h.sg*.9,-.7,-.3))};
    if(k==3||k==4){const top=(kz?kz.y+(kz.hz??kz.h)+.47:P(0,.6,1.05).y)-b.o.position.y,D=k==4?.62:1;if(k==4){const a=Y(0,1,0),u=clamp((1.35-top)/.9);this.egil(b,.1+1.35*u);for(const h of[L,R]){const c=P(0,clamp(top-.1-(h==R?0:.1),.46,1.3),D-.02);tut(h,c,a)}B.visible=M.visible=false;return}
      const u=(t/.78)%1,q=u<.6?sstep(0,.6,u):u<.8?1-((u-.6)/.2)**2:0,l=.88,ly=.98+Math.max(0,top-.47)*.35,dy=clamp(top+.03-ly,-.7,.7),dz=Math.sqrt(l*l-dy*dy),th=lerp(Math.atan2(dy,dz),2.05,q),lx=P(0,lerp(ly,1.5,q),lerp(D-dz,.2,q)),d=Y(0,Math.sin(th),Math.cos(th));
      this.egil(b,lerp(.42,-.08,q));tut(R,lx.clone().addScaledVector(d,.09),d,.38);tut(L,lx.clone().addScaledVector(d,lerp(.27,.36,q)),d,.3);B.visible=true;M.visible=false;B.position.copy(lx).addScaledVector(d,.42);const x=Y(1,0,0),z=V3().crossVectors(x,d);B.quaternion.setFromRotationMatrix(_ym.makeBasis(x,d,z))}
    else B.visible=false;
    if(k==2){const u=Y(.05,.86,.5),c=P(-.13,1.2,.33);tut(R,c.clone().addScaledVector(u,-.02),u);M.visible=true;const z=V3().crossVectors(Y(1,0,0),u).normalize(),x=V3().crossVectors(u,z);M.position.copy(c);M.quaternion.setFromRotationMatrix(_ym.makeBasis(x,u,z))}else M.visible=false;
    if(k==1){const a=Y(0,.1,1);tut(R,P(-.27,.98,.16),a)}if(k==8){const a=Y(.05,.2,1);tut(R,P(-.2,1.06,.34),a)}if(k==9&&b.pmp){const q=b.pmp;tut(R,q.c,q.d)}},
  eller(dt){const y=!G.veh&&!G.yolcu,k=y?this.durum():0;if(k)this.poz(Me.b,k,this.is?this.is.t:0,this.kz,this.bal,this.kmm);else this.bal.visible=this.kmm.visible=false;
    for(const p of Ag.P.values()){const A=p.adam;if(!A)continue;const q=Ag.bul(p.b)?0:p.el|0;if(!p.bal){p.bal=this.mesh('t_balyoz');p.kmm=this.mesh('t_kumanda');G.scene.add(p.bal,p.kmm)}if(q){p.elT=(p.elk==q?p.elT||0:0)+dt;p.elk=q;this.poz(A,q,p.elT,p.kz,p.bal,p.kmm)}else{p.elk=0;p.bal.visible=p.kmm.visible=false}}}
};
const r2_=x=>Math.round(x*100)/100;
