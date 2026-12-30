'use strict';
// ---- Yol hayatı: karşıdan gelen tırlar, daralan yol (çalışma), iple araba çeken adamlar, el arabalı köylü ----
// Tırlar yolu ve önündeki her şeyi görür: şeridinde gider, dar yerde bekler, yol verir, sıkışınca geri çıkar, saplanan tırı görünce durur.
// Birlikte oynarken tırları oda kurucusu hesaplar ve yayar; sahnelerin yeri saatten ve yoldan hesaplanır, herkeste aynıdır.
const _q8=new THREE.Quaternion(),_m8=new THREE.Matrix4(),_f1=V3(),_f2=V3(),_f3=V3();
const TR={boy:[17.2,8.2],sag:3.3,dur:9};
const Trafik={L:[],H:[],P:null,sah:null,yur:null,sT:3,dT:0,koni:[],mT:0,g0:0,
  acik:()=>G.state=='oyun'&&Ogret.i<0,
  async yukle(){const D=window.YOLE;window.YOLE=null;const oku=async s=>{const b=atob(s),a=new Uint8Array(b.length);for(let i=0;i<b.length;i++)a[i]=b.charCodeAt(i);return new THREE.GLTFLoader().parseAsync(a.buffer,'')},tx=async(s,c)=>{const t=await loadImg(s);t.flipY=false;t.colorSpace=c?THREE.SRGBColorSpace:THREE.NoColorSpace;t.anisotropy=4;t.needsUpdate=true;return t};
    const[g,a,c,n,ac,an]=await Promise.all([oku(D.g),oku(D.ag),tx(D.c,1),tx(D.n),tx(D.ac,1),tx(D.an)]);this.P={};for(const q of[...g.scene.children,...a.scene.children])this.P[q.name]=q.geometry;
    const isl=m=>{m.onBeforeCompile=s=>{Object.assign(s.uniforms,pick('uWet'));s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nuniform float uWet;').replace('#include <map_fragment>','#include <map_fragment>\ndiffuseColor.rgb*=1.-uWet*.2;').replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nroughnessFactor=mix(roughnessFactor,.4,uWet*.5);')};return m};
    this.m=isl(new THREE.MeshStandardMaterial({map:c,normalMap:n,roughness:.72}));this.ma=isl(new THREE.MeshStandardMaterial({map:ac,normalMap:an,roughness:.85}))},
  ag(n,m){const q=new THREE.Mesh(this.P[n],m||this.m);q.castShadow=q.receiveShadow=true;return q},
  // ================= yol geometrisi =================
  yolKur(ri,k,yon){const P=W.roads[ri].P,L=[];for(let i=k;i>=0&&i<P.length;i+=yon)L.push(P[i]);const a={P:[],S:[],ri,yon,J:[]};this.ekle(a,L,W.roads[ri].dar);return a},
  ekle(a,L,dar){for(const p of L){const n=a.P.length,q=a.P[n-1];if(q&&Math.hypot(p[0]-q[0],p[1]-q[1])<.4)continue;a.S.push(n?a.S[n-1]+Math.hypot(p[0]-q[0],p[1]-q[1]):0);a.P.push([p[0],p[1],dar?1:0])}},
  // yolun sonunda sıradaki yola bağlan: sahadan engelsiz bir yay çiz
  uzat(a){const r=W.roads[a.ri],nd=a.yon>0?r.n[1]:r.n[0],E=a.P[a.P.length-1],F=a.P[a.P.length-4],C=[];W.roads.forEach((q,i)=>{if(i==a.ri)return;if(q.n[0]==nd)C.push([i,1]);if(q.n[1]==nd)C.push([i,-1])});C.sort(()=>Math.random()-.5);
    for(const[i,y]of C){const Q=W.roads[i].P,B=y>0?Q[0]:Q[Q.length-1],D=y>0?Q[4]:Q[Q.length-5],d=Math.hypot(B[0]-E[0],B[1]-E[1])*.42+3,u=Math.hypot(E[0]-F[0],E[1]-F[1])||1,v=Math.hypot(D[0]-B[0],D[1]-B[1])||1,p1=[E[0]+(E[0]-F[0])/u*d,E[1]+(E[1]-F[1])/u*d],p2=[B[0]-(D[0]-B[0])/v*d,B[1]-(D[1]-B[1])/v*d],L=[];let ok=1,pa=null;
      for(let k=1;k<=30&&ok;k++){const t=k/30,s=1-t,x=s*s*s*E[0]+3*s*s*t*p1[0]+3*s*t*t*p2[0]+t*t*t*B[0],z=s*s*s*E[1]+3*s*s*t*p1[1]+3*s*t*t*p2[1]+t*t*t*B[1];L.push([x,z]);if(L.length>1){const o=L[L.length-2],an=Math.atan2(x-o[0],z-o[1]);if(pa!=null&&Math.abs(wrapA(an-pa))/Math.hypot(x-o[0],z-o[1])>.12)ok=0;pa=an}for(const c of Col.near(x,z,3,[]))if((c.r?Math.hypot(c.x-x,c.z-z)-c.r:Math.hypot(Math.max(0,Math.abs((c.x-x)*c.c-(c.z-z)*c.s)-c.hw),Math.max(0,Math.abs((c.x-x)*c.s+(c.z-z)*c.c)-c.hl)))<2.3)ok=0}
      if(!ok)continue;const M=[];for(let k=y>0?0:Q.length-1;k>=0&&k<Q.length;k+=y)M.push(Q[k]);this.ekle(a,L,0);this.ekle(a,M,W.roads[i].dar);a.ri=i;a.yon=y;return true}
    return false},
  // yol üstünde s uzaklığı + sağa kayma -> dünya
  nok(a,s,lat,o=[0,0,0]){const S=a.S;let i=a.i||0;while(i<S.length-2&&S[i+1]<s)i++;while(i>0&&S[i]>s)i--;if(Math.abs(s-a.s)<3)a.i=i;const p=a.P[i],q=a.P[i+1]||p,t=clamp((s-S[i])/((S[i+1]-S[i])||1)),y=Math.atan2(q[0]-p[0],q[1]-p[1]),r=a.P[Math.max(0,i-1)],y0=Math.atan2(q[0]-r[0],q[1]-r[1]);o[0]=lerp(p[0],q[0],t)-Math.cos(y0)*lat;o[1]=lerp(p[1],q[1],t)+Math.sin(y0)*lat;o[2]=y;return o},
  // dünya noktasını yola izdüşür: [ds, sağa kayma, yol yönü]
  iz(a,x,z,g=30,l=75){let b=1e9,k=-1;const i0=a.i||0;for(let i=Math.max(0,i0-g/1.6|0);i<Math.min(a.P.length-1,i0+l);i++){const p=a.P[i],d=(p[0]-x)**2+(p[1]-z)**2;if(d<b){b=d;k=i}}if(k<0||b>900)return null;const p=a.P[Math.max(0,k-1)],q=a.P[k+1],y=Math.atan2(q[0]-p[0],q[1]-p[1]),s=Math.sin(y),c=Math.cos(y),dx=x-a.P[k][0],dz=z-a.P[k][1];return[a.S[k]+dx*s+dz*c-a.s,-dx*c+dz*s,y]},
  // ================= tır havuzu =================
  sinir(){const t=!!UI.klv;return G.q=='dusuk'?1:G.q=='orta'?t?2:1:t?3:2},
  yuva(){for(const h of this.H)if(!h.a&&!h.is)return h;if(this.H.length>=this.sinir())return null;const n=this.H.length,h={n,tur:n==1?'kamyon':'tir',is:1};this.H.push(h);this.kurH(h).catch(e=>{console.warn('trafik',e);h.is=2});return null},
  async kurH(h){const mk=(id,t)=>{const v=new Vehicle(id,t,Tir.P,Tir.P,G.scene);v.uzak=true;v.kisi='~'+h.n;v.npc=h;v.root.visible=false;v.pos.set(0,-500,0);v.sleep=2;v.gordu=0;return v},R=['#2f6aa3','#b3ad9e','#2e6b45','#c98a1b','#6b7378','#7a2430'];
    if(h.tur=='kamyon'){const v=h.v=mk('nk'+h.n,'kamyon');h.D=[2.35,-2.15];await Tir.giydir(v,'emektar',-.395);Tir.renk(v,R[2]);v.bed.fill=9}
    else{const v=h.v=mk('nt'+h.n,'tir'),d=h.d=mk('nd'+h.n,'dorse');v.trailer=d;const ben=Tir.aktif,ayni=!UI.klv&&(G.q=='dusuk'||G.q=='orta'),K=Object.keys(TIRLAR).filter(k=>k!=ben&&k!='kral'),k=ayni?ben:K[((h.n>>1)+(Date.now()/864e5|0))%K.length];Tir.govde(v,k);await Tir.giydir(v,k);Tir.renk(v,R[(h.n*2+(Date.now()/36e5|0))%R.length]);const z=TIRLAR[k].z;h.D=[z[0],(z[1]+z[2])/2];
      if(h.n%4==0){for(const z of[-2.25,3.95-.9]){const c=new THREE.Mesh(G.P.konteyner.geometry,MATS.stat);c.position.set(0,1.375,z-.05);c.castShadow=c.receiveShadow=true;if(z>0)c.scale.z=.7;d.root.add(c)}}
      else for(let i=0;i<6;i++){const c=(G.T.yuk_cimento||G.P.pal_kereste).clone(true);c.position.set(0,1.375,-4.4+i*1.7);c.traverse(q=>{if(q.isMesh){q.castShadow=q.receiveShadow=true}});d.root.add(c)}}
    h.is=0},
  gizle(h){h.a=null;for(const v of[h.v,h.d])if(v){v.root.visible=false;v.pos.set(0,-500,0);v.gordu=0;v.on=false;v.v.set(0,0,0);v.sleep=2;v.pk=null;v.kor=false}Snd.kornaU(h,false)},
  dogur(h,ri,k,yon,x){const a=this.yolKur(ri,k,yon);if(a.P.length<20)return null;Object.assign(a,{id:++this.g0,h,s:0,i:0,v:0,hv:8,lat:a.P[0][2]?.7:1.75,hl:0,hiz:7.6+Math.random()*3.2,iz:[],f:null,dur:0,geri:0,fT:0,kT:0,kn:0,sl:0,yol:0,yT:0,yrd:0,ses:9});a.hl=a.lat;
    // arkasındaki iz: ilk karede dorse düz dursun
    const P=W.roads[ri].P;for(let j=14;j>=0;j--){const p=P[k-yon*j]||P[k],q=P[k-yon*j+yon]||p,y=Math.atan2(q[0]-p[0],q[1]-p[1]);a.iz.push([p[0]-Math.cos(y)*a.lat,p[1]+Math.sin(y)*a.lat,-j*2,a.lat])}
    a.v=a.hiz*.8;h.a=a;this.L.push(a);return a},
  sil(a){this.L=this.L.filter(q=>q!=a);this.gizle(a.h);if(this.sah?.sahip==a)this.sah.sahip=null},
  oyuncular(){const L=[(G.veh||G.yolcu)?.pos||Me.pos];for(const p of Ag.P.values())if(p.pos)L.push(p.pos);return L},
  // yeni tır: oyuncunun yolunda, görüş dışına yakın bir yerde; çoğu karşıdan gelir
  cagir(){const O=this.oyuncular();for(const p of O){if(this.L.some(a=>Math.hypot(a.x-p.x,a.z-p.z)<430))continue;const h=this.yuva();if(!h)return;const o=nearestRoad(p.x,p.z);if(o.d>40)continue;const ri=W.roads.indexOf(o.r),r=o.r,v=G.veh,f=v&&p==v.pos?v.fwd:null;let y=f?(Math.sin(o.a)*f.x+Math.cos(o.a)*f.z>0?1:-1):Math.random()<.5?1:-1;
      for(const u of[y,-y]){const m=125+Math.random()*35|0,k=o.i+u*m;if(k<16||k>r.P.length-16)continue;const kars=u==y?Math.random()<.8:true,q=r.P[k];if(O.some(e=>Math.hypot(e.x-q[0],e.z-q[1])<190)||W.rivDist(q[0],q[1])<30||Vehs.some(e=>!e.npc&&Math.hypot(e.pos.x-q[0],e.pos.z-q[1])<30))continue;this.dogur(h,ri,k,kars?-u:u);return}}},
  // ================= algı =================
  gor(a){const E=a.E=[],h=a.h,B=TR.boy[h.d?0:1],ek=(x,z,s,c,hw,hl,vx,vz,k)=>{const q=this.iz(a,x,z);if(!q)return;const dy=Math.atan2(s,c)-q[2],C=Math.abs(Math.cos(dy)),S=Math.abs(Math.sin(dy)),al=C*hl+S*hw,lh=S*hl+C*hw;if(q[0]+al<-B||Math.abs(q[1])>9)return;E.push({ds:q[0],g:q[0]-al-1.5,al,lat:q[1],hw:lh,vs:vx*Math.sin(q[2])+vz*Math.cos(q[2]),k})};
    for(const v of Vehs){if(v==h.v||v==h.d||v.npc&&!v.npc.a||v.kisi&&!v.gordu)continue;if((v.pos.x-a.x)**2+(v.pos.z-a.z)**2>14400)continue;for(const b of v.d.box){const o=boxOf(v,b,_ba);ek(o.x,o.z,o.s,o.c,o.hw,o.hl,v.v.x,v.v.z,v)}}
    if(!G.veh&&!G.yolcu)ek(Me.pos.x,Me.pos.z,0,1,.5,.5,0,0,Me);for(const p of Ag.P.values())if(p.pos&&!Ag.bul(p.b))ek(p.pos.x,p.pos.z,0,1,.5,.5,0,0,p);
    for(const t of Devrik.U)if(Math.hypot(t.x-a.x,t.z-a.z)<110)for(const c of t._?.k||[])if(c)ek(c.x,c.z,c.s,c.c,c.hw,c.hl,0,0,t);
    for(const p of G.pallets)if(p.st=='yer'&&Math.hypot(p.pos.x-a.x,p.pos.z-a.z)<60)ek(p.pos.x,p.pos.z,0,1,.7,.7,0,0,p);
    const s=this.sah;if(s)for(const b of s.kutu)ek(b.x,b.z,b.s,b.c,b.hw,b.hl,0,0,s);const y=this.yur;if(y)ek(y.x,y.z,0,1,.55,.9,0,0,y);return E},
  // ================= karar =================
  dusun(a,dt){const E=this.gor(a),B=TR.boy[a.h.d?0:1],dar=a.P[a.i]?.[2],mx=dar?2.0:TR.sag;let want=dar?.7:1.75;if(a.yol>0){a.yol-=dt;want=mx}
    const La=13+a.v*3.4,W1=1.25+.38;let best=null;
    for(let l=mx;l>=-mx-.01;l-=.33){let g=1e9,e0=null,yan=9;for(const e of E){const c=Math.abs(e.lat-l)-e.hw-W1;if(e.g<0&&e.ds+e.al>-B){if((e.k.d||e.ds+e.al>-6.5)&&c<.05&&Math.abs(l-a.lat)>.2&&Math.abs(e.lat-l)<Math.abs(e.lat-a.lat))g=Math.min(g,1.5);continue}const kars=e.vs<-.8,lim=kars?La+Math.min(70,-e.vs*4.5+18)+(l<.4?35:0):La+4;if(e.g>lim)continue;if(c<0){if(e.g<g){g=e.g;e0=e}}else yan=Math.min(yan,c)}
      const sk=Math.min(g,La+20)*.8-Math.abs(l-want)*1.6-(l<0?1.5:0)-Math.abs(l-a.hl)*.7+Math.min(yan,.8)*1.5;if(!best||sk>best.sk)best={l,g,e:e0,sk,yan}}
    a.hl=best.l;let hv=a.hiz*(dar?.75:1);if(a.yol>0)hv=Math.min(hv,3.6);const g=best.g,e=best.e;
    // dönemeç, yokuş, su
    {const p=this.nok(a,a.s+3,0,[0,0,0]),y0=p[2],q=this.nok(a,a.s+18,0,[0,0,0]),K=Math.abs(wrapA(q[2]-y0))/15,eg=(macroH(q[0],q[1])-macroH(p[0],p[1]))/15;if(K>.004)hv=Math.min(hv,Math.sqrt(1.5/K));hv*=1-clamp(eg*3.2,-.05,.5);if(suY(q[0],q[1])-macroH(q[0],q[1])>.12)hv=Math.min(hv,2.6)}
    if(best.yan<.75&&E.some(o=>o.g<14&&o.ds+o.al>-B))hv=Math.min(hv,best.yan<.35?2.4:4);
    let blok=0;if(e){const pay=e.vs<-.5?TR.dur+5:e.k==Me||e.k?.adam?6:e.k==this.sah?5:4.5;if(e.vs>.8)hv=Math.min(hv,Math.max(0,e.vs+(g-9)*.35));else{hv=Math.min(hv,Math.sqrt(Math.max(0,2*1.9*(g-pay))));if(g<pay+7)blok=1}}
    // daralan yer: aynı anda tek araç. Önce giren geçer
    const s=this.sah;a.bek=0;if(s&&s.zon){const q=this.iz(a,s.x,s.z);if(q&&Math.abs(q[1])<8){const gir=q[0]-s.hl-3,cik=q[0]+s.hl+B;if(cik<0){if(s.sahip==a)s.sahip=null}else if(s.sahip!=a){if(gir<55&&gir>-2){const rak=this.rakip(s,a,gir);if(rak)a.bek=1;else if(!s.sahip)s.sahip=a}if(a.bek||s.sahip&&gir>-2){a.bek=1;hv=Math.min(hv,Math.sqrt(Math.max(0,2*1.8*(gir-22))));a.hl=Math.min(mx,2.6);if(gir<30)blok=0}}}}
    // arkadan gelen hızlı araca yol ver
    if(!a.yol){const r=E.find(o=>o.k.d&&!o.k.npc&&o.ds<-B+3&&o.ds>-B-26&&o.vs>.5&&o.vs>a.v-1.2)||this.arka(a,B);a.yT=r?a.yT+dt:0;if(a.yT>3&&!dar){a.yT=0;a.yol=9;a.haz=5;if(!a.yS){a.yS=1;this.de('Öndeki tır sağa çekildi, sollayabilirsin')}}}
    // saplanmış oyuncu: yanında dur, halat ver
    {const v=G.veh||Vehs[0],w=G.winch,bag=w?.av&&(w.av==a.h.v||w.av==a.h.d);if(bag){const d=Math.hypot(v.pos.x-(this.yx??v.pos.x),v.pos.z-(this.yz??v.pos.z));if(!a.ced){a.ced=1;a.cT=2.2;this.yx=v.pos.x;this.yz=v.pos.z;this.de('Şoför: Halat tamam, asılıyorum. Sen de gaz ver!')}a.cT-=dt;if(a.cT>0)hv=0;else if(a.kars){hv=0;a.geri=a.iz.length>10&&a.s>5?1:0;if(!a.geri&&a.ced==1&&a.cT<-6){a.ced=2;this.de('Şoför: Benden bu kadar, biraz da sen zorla!')}}else hv=Math.min(a.hiz,1.7);if(d>22){hv=0;a.geri=0;if(a.ced==1){a.ced=2;this.de('Şoför: Çıktın kardeşim! Halatı sök, yolun açık olsun','iyi')}}a.yrd=5}
      else{if(a.ced){a.ced=0;a.yrd=0;a.yrdB=1}const sp=this.sapT>5,o=sp&&!a.yrdB&&!a.yrd?this.iz(a,v.pos.x,v.pos.z,45):null;
        // karşıdan geliyorsa burun buruna durup geri geri çeker, arkadan geliyorsa öne geçip çeker
        if(o&&Math.abs(o[1])<6){const kr=v.fwd.x*Math.sin(o[2])+v.fwd.z*Math.cos(o[2])<0,m=kr?o[0]-11.5:o[0]+B+10;if(m>-3.5&&m<60||!kr&&m>-12&&m<=-3.5){hv=Math.min(hv,Math.sqrt(Math.max(0,3.6*m)));if(m<1.2){hv=0;a.yrd=80;a.kars=kr;a.geri=0;this.de('Şoför: Saplandın mı kardeş? Ön halatını benim tıra bağla, çekeyim')}}}if(a.yrd>0){a.yrd-=dt;hv=0;a.haz=1;if(a.yrd<=0||!sp&&a.yrd<70&&v.v.length()>1.5){a.yrd=0;a.yrdB=1}}}}
    if(a.kaza>0){a.kaza-=dt;hv=0;a.haz=1}
    // sıkıştı: dörtlü, korna, sonra geri çık
    if(blok&&a.v<.25&&!a.yrd&&!a.kaza){a.dur+=dt;if(a.dur>2.5)a.haz=1;if(a.dur>3.2&&a.kT<=0){a.kT=7+Math.random()*6;a.kn=.55;a.fT=.5;if(!a.sB&&e.k&&(e.k==G.veh||e.k==Me||e.k.occupied)){a.sB=1;this.de('Şoför: Usta biraz kenara al da geçeyim')}}if(a.dur>8&&!a.gB&&e.k?.d&&!e.k.npc&&a.s>24&&!E.some(o=>o.ds<-B+2)){a.gB=1;a.geri=15;this.de('Karşıdaki tır sana yol vermek için geri çıkıyor')}}else if(a.v>1)a.dur=0;
    if(a.geri>0)hv=-1.7;a.hv=hv},
  // oyuncunun arkadan yaklaştığını gör
  arka(a,B){const v=G.veh;if(!v||v.v.length()<1.5)return null;const p=a.iz[0],dx=v.pos.x-a.x,dz=v.pos.z-a.z,f=[Math.sin(a.y||0),Math.cos(a.y||0)],l=dx*f[0]+dz*f[1];return l<-B&&l>-B-30&&Math.abs(-dx*f[1]+dz*f[0])<6&&v.v.x*f[0]+v.v.z*f[1]>1.5?v:null},
  // daralan yerde ya da ona benden yakın karşı araç var mı
  rakip(s,a,gir){if(s.sahip&&s.sahip!=a)return true;for(const v of Vehs){if(v==a.h.v||v==a.h.d||v.type=='dorse'||v.npc||v.kisi&&!v.gordu||!v.occupied&&v!=G.veh)continue;const dx=v.pos.x-s.x,dz=v.pos.z-s.z,D=Math.hypot(dx,dz);if(D>75)continue;const l=dx*s.s+dz*s.c,yak=-(v.v.x*dx+v.v.z*dz)/Math.max(D,1);if(Math.abs(l)<s.hl+7)return true;const A=(a.x-s.x)*s.s+(a.z-s.z)*s.c;if(l*A<0&&D<Math.max(gir+4,30)&&(yak>.6||D<26&&this.sabir(v)<5))return true}return false},
  sabir(v){return v.v.length()<.5?(G.t-(v.duT||(v.duT=G.t))):(v.duT=0,0)},
  de(t,c){if(this.mT>0&&!c)return;this.mT=4;G.msg(t,c)},
  // ================= hareket ve duruş =================
  yuru(a,dt){const h=a.h;a.v=a.hv<a.v?Math.max(a.hv,a.v-(a.hv<=0?4.2:2.6)*dt):Math.min(a.hv,a.v+(.55+.9*(a.v<3))*dt);if(Math.abs(a.v)<.02&&a.hv==0)a.v=0;const d=a.v*dt;a.haz=Math.max(0,(a.haz||0)-dt);a.fT-=dt;a.kT-=dt;a.kn-=dt;
    if(d>=0){a.lat+=clamp(a.hl-a.lat,-d*.2,d*.2);a.s+=d;const p=this.nok(a,a.s,a.lat,a.o||(a.o=[0,0,0]));a.x=p[0];a.z=p[1];a.y=p[2];const q=a.iz[a.iz.length-1];if(Math.hypot(p[0]-q[0],p[1]-q[1])>.4){a.iz.push([p[0],p[1],a.s,a.lat]);if(a.iz.length>80)a.iz.shift()}}
    else{a.s+=d;a.geri+=d;while(a.iz.length>8&&a.iz[a.iz.length-1][2]>a.s)a.iz.pop();const q=a.iz[a.iz.length-1];a.lat+=clamp(q[3]-a.lat,d*.3,-d*.3);const p=this.nok(a,a.s,a.lat,a.o);a.x=p[0];a.z=p[1];a.y=p[2];if(a.geri<=0||a.iz.length<=9||a.s<4)a.geri=0}
    if(a.s>a.S[a.S.length-1]-34&&!a.son&&!this.uzat(a))a.son=1;if(a.son&&a.s>a.S[a.S.length-1]-2){a.v=Math.min(a.v,0);a.hv=0}},
  geri(a,d,o){let x=a.x,z=a.z;for(let i=a.iz.length-1;i>=0;i--){const q=a.iz[i],l=Math.hypot(q[0]-x,q[1]-z);if(l>=d||!i){const t=l>1e-4?d/l:0;o[0]=lerp(x,q[0],Math.min(t,1));o[1]=lerp(z,q[1],Math.min(t,1));return o}d-=l;x=q[0];z=q[1]}return o},
  // gövdeyi iki dingilin altındaki zemine oturt
  oturt(v,ox,oz,sx,cx,zf,zr,yf,dt){const g=(x,z)=>ground(ox+cx*x+sx*z,oz-sx*x+cx*z).h,k=v.oY?1-Math.exp(-9*dt):1,Y=v.oY||(v.oY=[0,0,0,0]);const n=[yf??(g(1,zf)+g(-1,zf))/2,(g(1,zr)+g(-1,zr))/2,g(1,zf)-g(-1,zf),g(1,zr)-g(-1,zr)];for(let i=0;i<4;i++)Y[i]=yf!=null&&i==0?yf:lerp(Y[i],clamp(n[i],i>1?-.55:-1e4,i>1?.55:1e4),k);
    _f1.set(sx*(zf-zr),Y[0]-Y[1],cx*(zf-zr)).normalize();_f2.set(cx*2,(Y[2]+Y[3])/2,-sx*2);_f3.crossVectors(_f1,_f2).normalize();_f2.crossVectors(_f3,_f1);_m8.makeBasis(_f2,_f3,_f1);_q8.setFromRotationMatrix(_m8);const y0=Y[1]-zr*(Y[0]-Y[1])/(zf-zr);
    _f2.copy(v.com).applyQuaternion(_q8);return[ox+_f2.x,y0+_f2.y,oz+_f2.z]},
  ver(v,p,dt,st,fl,rpm,ld,fill){const A=[0,0,p[0],p[1],p[2],_q8.x,_q8.y,_q8.z,_q8.w,st,0,rpm,ld,fl,.5,200,0,0,fill||0];Ag.uygula(v,v.pk||A,A,1,Math.max(dt,.011),dt);v.pk=A;v.root.visible=true},
  poz(a,dt){const h=a.h,v=h.v,[z0,z1]=h.D,R=this.geri(a,z0-z1,[0,0]);let dx=a.x-R[0],dz=a.z-R[1],l=Math.hypot(dx,dz)||1,s=dx/l,c=dz/l;const ox=a.x-s*z0,oz=a.z-c*z0;a.y=Math.atan2(s,c);
    const V=Math.abs(a.v),K=[0,2.2,4.4,7,10,14,30];let k=1;while(V>K[k])k++;const rpm=V<.1?680:950+950*clamp((V-K[k-1])/(K[k]-K[k-1])),iv=(a.v-(a.pv||0))/Math.max(dt,1e-3);a.pv=a.v;a.ld=damp(a.ld||0,clamp(.22+iv*.35+(a.v>.3?(v.fwd.y||0)*4:0)),4,dt);a.st=damp(a.st||0,clamp(wrapA((a.o?a.o[2]:a.y)-a.y)*1.5/(v.d.steer||.6),-1,1),5,dt);
    const nt=Sky.day<.55||W.rain>.3||a.ri%2,fl=1|(iv<-.9||V<.05?4:0)|((a.fT>0&&(a.fT*5%1)>.5?2:nt?1:0)<<3)|(a.haz>0?32:0)|(a.v<-.1?128:64)|256|1024;v.kor=a.kn>0;
    const p=this.oturt(v,ox,oz,s,c,z0,z1,null,dt);this.ver(v,p,dt,a.st,fl,rpm,a.ld,h.d?0:9);
    if(h.d){const H=v.toW(_f1.set(...v.d.hitch),_f1),hx=H.x,hy=H.y,hz=H.z,Q=this.geri(a,z0-z1+8.15,[0,0]);dx=hx-Q[0];dz=hz-Q[1];l=Math.hypot(dx,dz)||1;s=dx/l;c=dz/l;const p2=this.oturt(h.d,hx-s*4.45,hz-c*4.45,s,c,4.45,-3.7,hy-1.24,dt);this.ver(h.d,p2,dt,0,fl,0,0)}},
  // çarpma: oyuncunun kutusu tıra değiyorsa şoför durur
  carpis(a){for(const v of[a.h.v,a.h.d]){if(!v)continue;for(const b of v.d.box){const A={...boxOf(v,b,_ba)};A.hw+=.06;A.hl+=.06;for(const u of Vehs){if(u.npc||u.uzak||u.asleep||Math.hypot(u.pos.x-A.x,u.pos.z-A.z)>16)continue;for(const q of u.d.box)if(sat(A,boxOf(u,q,_bb),_o)){if(a.v<.05&&a.v>-.05&&u.v.length()<.3)return;if(!(a.kaza>0)){a.v*=.2;a.kn=1.1;const s=u.v.length();if(s>1.2)this.de('Şoför: Ne yapıyorsun be kardeşim, tırın önüne bak!','kotu')}a.kaza=3;return}}}}},
  // selam: karşılaşınca far ve korna
  selam(a){const v=G.veh;if(!v)return;const d=Math.hypot(v.pos.x-a.x,v.pos.z-a.z);if(!a.sl&&d<34&&(v.v.x*Math.sin(a.y)+v.v.z*Math.cos(a.y))<-.5&&a.v>1){a.sl=1;a.fT=.8;if(Math.random()<.6){a.kn=.22;setTimeout(()=>{if(a.h.a==a)a.kn=.3},420)}if(Math.random()<.45)this.de('Karşıdan gelen şoför selam verdi')}if(Ag.korna&&d<60&&!(a.kcT>G.t)){a.kcT=G.t+5;setTimeout(()=>{if(a.h.a==a){a.kn=.4;a.fT=.6}},500)}},
  // ================= her kare =================
  adim(dt){if(!this.P||!(dt>0))return;this.mT-=dt;const ana=!Ag.oda||Ag.kurucu()==Ag.ben,O=this.oyuncular(),v=G.veh;
    {const t=v&&v.d.kind=='truck'?v:null,b=t&&t.on&&!t.park&&t.v.length()<.55&&(t.thr>.35||t.spin>1.2);this.sapT=b?(this.sapT||0)+dt:t&&t.v.length()>1.6?0:Math.max(0,(this.sapT||0)-dt*.05)}
    if(ana){if(this.uz){this.uz=0;for(const a of[...this.L])this.sil(a)}if(this.acik()&&(this.sT-=dt)<0){this.sT=9+Math.random()*16;if(this.L.length<this.sinir())this.cagir()}
      this.dT-=dt;const dz=this.dT<0;if(dz)this.dT=.12;
      for(const a of[...this.L]){if(a.x==null)this.yuru(a,1e-4);const d=Math.min(...O.map(p=>Math.hypot(p.x-a.x,p.z-a.z)));if(d>520||a.son&&d>150&&a.v<.1||a.dur>45&&d>150){this.sil(a);this.sT=Math.min(this.sT,6);continue}if(dz)this.dusun(a,.12);this.yuru(a,dt);if(d<360){this.poz(a,dt);if(dz)this.carpis(a)}else if(a.h.v.root.visible){a.h.v.root.visible=false;if(a.h.d)a.h.d.root.visible=false}this.selam(a);Snd.kornaU(a.h,a.kn>0&&d<170,a.h.v,d)}}
    else this.uzakTir(dt);
    this.sahneler(dt)},
  // ================= birlikte oynama =================
  paket(){return this.L.map(a=>[a.id,a.h.n,r2(a.x),r2(a.z),r2(a.v),r2(a.y),(a.haz>0?1:0)|(a.fT>0?2:0)|(a.kn>0?4:0)])},
  gel(pr,D){pr.tf=Array.isArray(D)?D.slice(0,3).filter(a=>Array.isArray(a)&&a.length==7&&a.every(Number.isFinite)&&Math.abs(a[2])<WS&&Math.abs(a[3])<WS):[];pr.tfT=performance.now()},
  uzakTir(dt){const pr=Ag.P.get(Ag.kurucu()),T=pr?.tf||[];if(!this.uz){this.uz=1;for(const a of[...this.L])this.sil(a)}const yas=Math.min(.6,(performance.now()-(pr?.tfT||0)+(pr?.gec||160)*.5)/1e3+.14);
    for(const a of[...this.L])if(!T.some(t=>t[0]==a.id))this.sil(a);
    for(const[id,n,x,z,v,y,f]of T){let a=this.L.find(q=>q.id==id);if(!a){const h=this.H.find(h=>h.n==n%Math.max(1,this.sinir())&&!h.a&&!h.is);if(!h){if(this.H.length<this.sinir())this.yuva();continue}a={id,h,x,z,y,v,iz:[],haz:0,fT:0,kn:0,ri:0,lat:0,o:[0,0,y]};for(let j=60;j>=0;j--)a.iz.push([x-Math.sin(y)*j*.4,z-Math.cos(y)*j*.4,0,0]);h.a=a;this.L.push(a)}
      const X=x+Math.sin(y)*v*yas,Z=z+Math.cos(y)*v*yas,k=1-Math.exp(-7*dt),far=Math.hypot(X-a.x,Z-a.z)>15;a.x=far?X:lerp(a.x,X,k);a.z=far?Z:lerp(a.z,Z,k);a.v=v;a.o[2]=y;a.haz=f&1?.3:a.haz-dt;a.fT=f&2?Math.max(a.fT-dt,.05)||.5:a.fT-dt;a.kn=f&4?.1:a.kn-dt;
      const q=a.iz[a.iz.length-1],l=Math.hypot(a.x-q[0],a.z-q[1]),on=(a.x-q[0])*Math.sin(y)+(a.z-q[1])*Math.cos(y);if(l>.4&&on>0){a.iz.push([a.x,a.z,0,0]);if(a.iz.length>80)a.iz.shift()}else if(on<-.2&&a.iz.length>9)a.iz.pop();
      const d=Main.cam.position.distanceTo(_f1.set(a.x,Main.cam.position.y,a.z));if(d<360)this.poz(a,dt);else a.h.v.root.visible=false,a.h.d&&(a.h.d.root.visible=false);Snd.kornaU(a.h,a.kn>0&&d<170,a.h.v,d)}},
  // ================= yol sahneleri =================
  zar:(a,b,c)=>{let h=Math.imul(a+17,2654435761)^Math.imul(b+5,1597334677)^Math.imul(c+3,3812015801);h^=h>>>15;h=Math.imul(h,2246822519);h^=h>>>13;return(h>>>0)/2**32},
  // yolun uygun (düz, kuru, açık) yerlerinden saatlik düzen
  yerler(ri,dl){const K=this.yB||(this.yB=new Map()),k=ri+'/'+dl;if(K.has(k))return K.get(k);if(K.size>60)K.clear();const r=W.roads[ri],P=r.P,L=[],n=P.length,N=Math.max(1,Math.round(n/420));
    if(!r.dar)for(let q=0;q<N;q++){const z=this.zar(ri,q,dl);if(z>.86)continue;const a=n*(q+.12)/N,b=n*(q+.88)/N;for(let t=0;t<60;t++){const i=lerp(a,b,this.zar(ri*31+q,t,dl))|0;if(i<42||i>n-42)continue;const A=P[i-9],B=P[i+9],C=P[i],y=Math.atan2(B[0]-A[0],B[1]-A[1]),y1=Math.atan2(C[0]-A[0],C[1]-A[1]);if(Math.abs(wrapA(y-y1))>.08||Math.abs(macroH(...A)-macroH(...B))>1.5)continue;
        if(Object.values(SITES).some(s=>Math.hypot(s.x-C[0],s.z-C[1])<s.r+42)||W.rivDist(C[0],C[1])<45||suY(C[0],C[1])>macroH(C[0],C[1])-.25||YIKA.some(s=>Math.hypot(s.x-C[0],s.z-C[1])<45))continue;L.push({ri,i,x:C[0],z:C[1],y,s:Math.sin(y),c:Math.cos(y),yan:this.zar(ri,q+9,dl)<.5?1:-1,tur:z<.46?'calisma':'cekme',id:k+'/'+q});break}}
    K.set(k,L);return L},
  bosMu(p){return!Devrik.U.some(t=>Math.hypot(t.x-p.x,t.z-p.z)<48)&&!(W.bat||[]).some(b=>Math.hypot(b.x-p.x,b.z-p.z)<34)&&!(G.job?.agac||[]).some(t=>Math.hypot(t.x-p.x,t.z-p.z)<48)&&!Vehs.some(v=>!v.npc&&Math.hypot(v.pos.x-p.x,v.pos.z-p.z)<34)},
  sahneler(dt){const p=(G.veh||G.yolcu)?.pos||Me.pos;this.yT=(this.yT||0)-dt;if(this.yT<0){this.yT=1.1;const dl=Date.now()/12e5|0,o=nearestRoad(p.x,p.z),ri=W.roads.indexOf(o.r);
      if(this.sah&&Math.hypot(this.sah.x-p.x,this.sah.z-p.z)>300)this.sahKaldir();
      if(!this.sah&&this.acik()&&G.done>0&&o.d<70){let b=null,bd=265;for(const q of this.yerler(ri,dl)){const d=Math.hypot(q.x-p.x,q.z-p.z);if(d<bd&&d>60&&q.id!=this.sonS&&this.bosMu(q)){bd=d;b=q}}if(b)this.sahKur(b)}
      if(this.yur&&Math.hypot(this.yur.x-p.x,this.yur.z-p.z)>210){G.scene.remove(this.yur.b.o,this.yur.ar);this.yur=null}
      if(!this.yur&&this.acik()&&o.d<60&&o.r.P.length>300)this.yurKur(ri,o,p,dl)}
    if(this.sah)this.sahKare(this.sah,dt);if(this.yur)this.yurKare(this.yur,dt);this.koniler(dt)},
  yer:(q,ds,lat)=>[q.x+q.s*ds-q.c*lat,q.z+q.c*ds+q.s*lat],
  adam(q,ds,lat,a,clip,n){const b=Me.mk(n);b.mx.update(Math.random()*3);G.scene.add(b.o);b.play(clip,0);const[x,z]=this.yer(q,ds,lat);b.o.position.set(x,groundH(x,z),z);b.o.rotation.y=a;return{b,ds,lat,a,clip,off:0,kT:0,esya:null,adam:1}},
  sahKur(q){const S=this.sah={...q,m:[],col:[],A:[],kutu:[],hl:q.tur=='calisma'?10:7,zon:1,sahip:null,t:0,ceza:0,gT:0};this.sonS=q.id;const e=q.yan,ko=(g,ds,lat,a=0,y=0,m)=>{const o=typeof g=='string'?this.ag(g):g,[x,z]=this.yer(q,ds,lat);o.position.set(x,groundH(x,z)+y,z);o.rotation.y=q.y+a;G.scene.add(o);S.m.push(o);return o},kn=(ds,lat,g='kn')=>{const o=ko(g,ds,lat,g=='br'?0:Math.random()*6);this.koni.push({o,g,x:o.position.x,z:o.position.z,v:null,S})};
    for(const s of[1,-1]){const u=new THREE.Mesh(G.P.uyari.geometry,MATS.stat);u.castShadow=true;ko(u,-s*38,s*4.9,s>0?PI:0)}
    if(q.tur=='calisma'){for(const s of[1,-1])kn(s*10,e*2.5,'br');for(let d=-7.8;d<8;d+=2.6)kn(d,e*.75);for(const s of[1,-1]){kn(s*12.5,e*1.7);kn(s*15.5,e*2.7);kn(s*18.5,e*3.8)}
      const h=this.ag('yk');h.scale.set(4.4,3.9,4);ko(h,2.6,e*3.5,.4,-.585*3.9-.12);S.col.push(Col.add({x:h.position.x,z:h.position.z,r:1.2}));const h2=this.ag('yk');h2.scale.set(2.9,2.4,2.7);ko(h2,-4.5,e*3.3,1.2,-.585*2.4-.08);
      const w=this.araba();ko(w.g,-1.4,e*2.55,.7);w.yk.visible=true;S.A.push(this.kurek(this.adam(q,.55,e*2.9,q.y-e*.25,'idle','isci7'),e),this.kurek(this.adam(q,-6.3,e*2.75,q.y-e*.35,'idle','isci8'),-e));
      const p=(G.veh?.pos||Me.pos),l=(p.x-q.x)*q.s+(p.z-q.z)*q.c>0?1:-1,f=this.adam(q,l*12.5,-e*4.55,q.y+(l>0?0:PI),'idle','isci7');f.dl=this.ag('dl');G.scene.add(f.dl);S.m.push(f.dl);S.A.push(f);S.bay=f;
      const[x,z]=this.yer(q,0,e*3.4);S.kutu.push({x,z,s:q.s,c:q.c,hw:2.75,hl:11})}
    else{const g=S.car=new THREE.Group();g.add(this.ag('ar',this.ma));S.tk=this.ag('at',this.ma);g.add(S.tk);ko(g,0,e*2.5,e*.10);S.ds=0;S.p=0;S.box=null;const y=q.y+.0;S.A.push(this.adam(q,5.0,e*2.35,y,'walk','isci7'),this.adam(q,6.5,e*2.75,y,'walk','isci8'),this.adam(q,-2.75,e*2.45,y,'walk','isci7'));for(const[i,a]of S.A.entries())a.cek=i<2?1:2;
      S.ip=new Halat();S.ip.material=this.im||(this.im=new THREE.MeshStandardMaterial({color:0x8a7650,roughness:.95}));S.ip.visible=true;G.scene.add(S.ip);S.m.push(S.ip);S.kutu.push({x:0,z:0,s:q.s,c:q.c,hw:1.25,hl:6.4});this.arabaKutu(S);for(const s of[1,-1]){kn(-s*13,e*2.2);kn(-s*16,e*3.3)}}},
  araba(){const g=new THREE.Group(),i=new THREE.Group();i.position.set(0,.2,.52);const G0=n=>{const m=this.ag(n);m.position.set(0,-.2,-.52);i.add(m);return m};G0('ea');const yk=G0('yk'),t=this.ag('et');i.add(t);g.add(i);return{g,i,t,yk}},
  kurek(a,y){a.ku=this.ag('ku');a.at=y;a.kz=Math.random()*3;G.scene.add(a.ku);return a},
  arabaKutu(S){if(S.box)Col.sil(S.box);const[x,z]=this.yer(S,S.ds,S.yan*2.5);S.box=Col.add({x,z,s:S.s,c:S.c,hw:.88,hl:2.15});S.bd=S.ds;S.kutu[0].x=x+S.s*1.9;S.kutu[0].z=z+S.c*1.9},
  sahKaldir(){const S=this.sah;if(!S)return;for(const m of S.m)G.scene.remove(m);if(S.ip)S.ip.geometry.dispose();for(const a of S.A){G.scene.remove(a.b.o);if(a.ku)G.scene.remove(a.ku)}for(const c of S.col)Col.sil(c);if(S.box)Col.sil(S.box);this.koni=this.koni.filter(k=>k.S!=S);this.sah=null},
  // yaklaşan araçtan kaçma payı: aracın 1,2 sn sonraki yeri adama değiyorsa
  tehlike(x,z,r=1.5){for(const v of Vehs){if(v.type=='dorse'&&v.uzak||v.npc&&!v.npc.a)continue;const sp=v.v.length();if(sp<.7||Math.hypot(v.pos.x-x,v.pos.z-z)>26)continue;for(const b of v.d.box){const o=boxOf(v,b,_bb);for(const t of[0,.6,1.2]){const dx=x-o.x-v.v.x*t,dz=z-o.z-v.v.z*t;if(Math.abs(dx*o.c-dz*o.s)<o.hw+r&&Math.abs(dx*o.s+dz*o.c)<o.hl+r)return v}}}return null},
  sahKare(S,dt){S.t+=dt;const cam=Main.cam.position,D=Math.hypot(S.x-cam.x,S.z-cam.z),gor=D<170,e=S.yan,y0=S.y;for(const m of S.m)m.visible=D<260;
    if(S.car){const yard=S.yT>0;S.yT=(S.yT||0)-dt;const N=12;let hz=0;if(S.p<N&&!S.A.some(a=>a.kT>0)){const w=(S.t%6.5)/6.5;hz=w<.55?Math.sin(w/.55*PI)*.62*(yard?2.4:.55):0;S.p+=hz*dt;S.ds=S.p}S.hz=damp(S.hz||0,hz,6,dt);
      const[x,z]=this.yer(S,S.ds,e*2.5),h=d=>{const q=this.yer(S,S.ds+d,e*2.5);return groundH(q[0],q[1])},a=h(1.3),b=h(-1.3);S.car.position.set(x,damp(S.car.position.y||0,(a+b)/2-.05,8,dt),z);S.car.rotation.set(-Math.atan2(a-b,2.6),y0+e*.05,Math.sin(S.t*7)*.012*Math.min(1,S.hz*4),'YXZ');if(Math.abs(S.ds-S.bd)>.5)this.arabaKutu(S);
      if(S.p>=N&&!S.bit){S.bit=1;if(S.yard>5){G.money+=150;Snd.cash();G.msg('Adamlar: Eyvallah usta, sayende çıktı! +150 ₺','iyi')}for(const a of S.A)a.sev=G.t+6}
      }
    const u=S.bay;if(u){const s=S.sahip||this.L.some(a=>{const l=Math.abs((a.x-S.x)*S.s+(a.z-S.z)*S.c);return l<52&&a.v>.5||l<12});u.gec=damp(u.gec??1,s?0:1,7,dt)}
    let kac=0;for(const a of S.A){const b=a.b;b.o.visible=gor;if(a.ku)a.ku.visible=gor;if(!gor)continue;let ds=a.ds+(S.car?S.ds:0),yr=Math.sign(a.lat)||1;const[tx,tz]=this.yer(S,ds,a.lat+a.off*yr),v=this.tehlike(tx,tz);if(v){a.kT=2.4;if(v==G.veh)kac=1}else a.kT-=dt;const o0=a.off;a.off=toward(a.off,a.kT>0?3.1:0,dt*(a.kT>0?3.6:1.5));const mv=Math.abs(a.off-o0)>1e-4;
      const[x,z]=this.yer(S,ds,a.lat+a.off*yr);b.o.position.set(x,damp(b.o.position.y,groundH(x,z),14,dt),z);let ya=a.a,cl=a.clip;if(mv){ya=y0+(a.off>o0?-yr:yr)*PI/2;cl=a.off>o0?'run':'walk'}else if(a.kT>0||a.off>.1){ya=y0+yr*PI/2;cl='idle'}else if(a.cek){if(a.sev>G.t){cl='wave';ya=y0+yr*PI/2}else if(S.bit)cl='konus';else cl=S.hz>.06?'walk':'idle'}
      if(a==S.bay&&!mv)cl='idle';b.play(cl);if(cl=='walk')b.A.walk.timeScale=a.cek&&!mv?.62:1;b.o.rotation.y+=wrapA(ya-b.o.rotation.y)*(1-Math.exp(-9*dt));b.mx.update(dt);a.is=!mv&&a.off<.1;
      if(D<70){if(a.cek&&a.is&&!S.bit)this.asil(a,S);else if(a==S.bay&&a.is)this.bayrak(a);if(a.ku)a.is?this.kaz(a,dt):this.kurekTas(a)}else if(a.dl)this.bayrak(a)}
    if(S.ip){const g=!S.bit&&gor;S.ip.visible=g;if(g&&D<90){const q=S.car,P=S.ip.P,n=P.length-1,B=_f1.set(0,.42,2.1).applyMatrix4(q.matrixWorld),L=[[B.x,B.y,B.z]];for(const a of[S.A[0],S.A[1]])if(a.is&&a.el)L.push(...a.el);else{const w=this.yer(S,a.ds+S.ds,a.lat);L.push([w[0],groundH(w[0],w[1])+.06,w[1]],[w[0]+S.s*.3,groundH(w[0],w[1])+.06,w[1]+S.c*.3])}const w=this.yer(S,S.ds+7.6,S.yan*2.8);L.push([w[0],groundH(w[0],w[1])+.04,w[1]]);const pay=[0,8,10,16,18,24];for(let i=0;i<=n;i++){let k=0;while(k<4&&i>pay[k+1])k++;const f=(i-pay[k])/(pay[k+1]-pay[k]),A=L[k],C=L[k+1];P[i].set(lerp(A[0],C[0],f),lerp(A[1],C[1],f)-(k==0?.16*(1-Math.min(1,S.hz*3))*4*f*(1-f):0),lerp(A[2],C[2],f))}S.ip.deri(.017)}}
    if(kac&&!(S.uT>G.t)){S.uT=G.t+9;G.msg('Yavaş! Adamlar kenara kaçtı','kotu')}
    // temiz geçiş ödülü
    const v=G.veh;if(v&&v.d.kind=='truck'){const l=(v.pos.x-S.x)*S.s+(v.pos.z-S.z)*S.c,w=Math.abs(-(v.pos.x-S.x)*S.c+(v.pos.z-S.z)*S.s);if(S.gir==null&&Math.abs(l)<S.hl+14&&Math.abs(l)>S.hl&&w<9){S.gir=Math.sign(l);S.ceza=0}else if(S.gir&&Math.sign(l)==-S.gir&&Math.abs(l)>S.hl+16){if(!S.odul&&w<9){S.odul=1;if(!S.ceza&&!S.uT){G.money+=120;Snd.cash();G.msg(S.car?'Adamların yanından temiz geçtin, bahşiş +120 ₺':'Daralan yoldan temiz geçtin +120 ₺','iyi')}}S.gir=null}else if(S.gir&&Math.sign(l)==S.gir&&Math.abs(l)>S.hl+22)S.gir=null}},
  // koniler ve bariyerler devrilir
  koniler(dt){for(const k of this.koni){const o=k.o;if(k.v){const v=k.v;if(v.d)continue;v.y-=9.8*dt;o.position.x+=v.x*dt;o.position.z+=v.z*dt;o.position.y+=v.y*dt;o.rotation.x+=v.rx*dt;const g=groundH(o.position.x,o.position.z)+(k.g=='br'?.12:.14);if(o.position.y<g){o.position.y=g;v.y=Math.abs(v.y)*.25;v.x*=.55;v.z*=.55;v.rx*=.4;if(Math.abs(v.x)+Math.abs(v.z)<.35){v.d=1;o.rotation.x=PI/2*Math.sign(v.rx||1);o.position.y=g}}continue}
      for(const v of Vehs){if(v.npc||v.type=='fork'&&v.asleep||(v.pos.x-k.x)**2+(v.pos.z-k.z)**2>200)continue;const sp=v.v.length();if(sp<.12)continue;const w=k.g=='br'?.75:.2;for(const b of v.d.box){const B=boxOf(v,b,_bb),dx=k.x-B.x,dz=k.z-B.z;if(Math.abs(dx*B.c-dz*B.s)<B.hw+w&&Math.abs(dx*B.s+dz*B.c)<B.hl+w*.6){k.v={x:v.v.x*1.1+rnd(.5),z:v.v.z*1.1+rnd(.5),y:1.2+Math.min(3,sp*.35),rx:(Math.random()<.5?-1:1)*(3+sp)};Snd.demir?.();k.S.ceza++;if(!v.uzak){const c=k.g=='br'?80:20;G.money=Math.max(0,G.money-c);G.msg((k.g=='br'?'Bariyeri devirdin −':'Koniyi devirdin −')+c+' ₺','kotu')}break}}if(k.v)break}}},
  // ================= eller =================
  // eli dünya noktasına koy: c avuç, y sap yönü
  tut(b,h,c,d,k=1.15){const E=b.el||El.hazir(b),m=b.o.matrixWorld,X=V3(h.sg,0,0).transformDirection(m),f=V3().crossVectors(d,X).normalize();if(f.dot(V3(0,-.5,.85).transformDirection(m))<0)f.negate();El.hedef(h,V3(...c),f,V3(...d.toArray()),h.p,h.q);h.c=k;El.coz(h,V3(h.sg*.75,-.8,-.4).transformDirection(m))},
  asil(a,S){const b=a.b,E=b.el||El.hazir(b),m=b.o.matrixWorld,P=(x,y,z)=>V3(x,y,z).applyMatrix4(m).toArray(),z=V3(0,0,1).transformDirection(m);b.o.updateWorldMatrix(true,true);const g=.35+.65*Math.min(1,(S.hz||0)*3);
    if(a.cek==1){Yolda.egil(b,.42*g);const s=a.lat>S.yan*2.5==S.yan>0?-1:1,y=1.0-.08*g;this.tut(b,E.h.R,P(-.17,y,.16),z);this.tut(b,E.h.L,P(-.13,y+.02,.44),z);a.el=[P(-.17,y,.16),P(-.13,y+.02,.44)]}
    else{Yolda.egil(b,.55*g);for(const h of[E.h.L,E.h.R]){const c=P(h.sg*.22,1.0,.56);El.hedef(h,V3(...c),V3(0,.75,.65).transformDirection(m),V3(-h.sg,0,0).transformDirection(m),h.p,h.q);h.c=.12;El.coz(h,V3(h.sg*.8,-.8,-.3).transformDirection(m))}}},
  bayrak(a){const b=a.b,E=b.el||El.hazir(b),m=b.o.matrixWorld;b.o.updateWorldMatrix(true,true);const c=V3(-.24,1.18,.36).applyMatrix4(m),d=V3(-.05,1,.06).transformDirection(m).normalize();this.tut(b,E.h.R,c.toArray(),d);a.dl.position.copy(c);a.dl.quaternion.setFromUnitVectors(_f1.set(0,1,0),d).multiply(_q8.setFromAxisAngle(_f2.set(0,1,0),b.o.rotation.y+PI*(a.gec??1)))},
  // kazma: küreği yığına daldır, kaldır, yana savur. G: üst tutamak, d: sap yönü (yerel)
  kaz(a,dt){const b=a.b,E=b.el||El.hazir(b),m=b.o.matrixWorld;b.o.updateWorldMatrix(true,true);a.kz+=dt;const u=(a.kz%3.1)/3.1,y=a.at||1,K=[[0,-.12,.98,.22,.08,.30],[.18,-.10,.86,.42,.04,.18],[.34,-.10,.90,.34,.05,.24],[.52,-.12,1.02,.16,.10,-.06],[.66,-.30*y,1.08,.10,.52*y,-.20],[.80,-.16*y,1.06,.14,.2*y,-.02],[1,-.12,.98,.22,.08,.30]];let i=0;while(u>K[i+1][0])i++;const t=sstep(0,1,(u-K[i][0])/(K[i+1][0]-K[i][0])),v=k=>lerp(K[i][k],K[i+1][k],t);
    const g=V3(v(1),v(2),v(3)),L=1.5,by=v(5)+.12,bx=v(4),dz=Math.sqrt(Math.max(.1,L*L-(g.y-by)**2-(g.x-bx)**2)),d=V3(g.x-bx,g.y-by,-dz).normalize();Yolda.egil(b,.28+.55*Math.exp(-(((u-.17)/.13)**2)));const D=d.clone().transformDirection(m),G0=g.clone().applyMatrix4(m),ta=(h,k)=>this.tut(b,h,G0.clone().addScaledVector(D,-k).toArray(),D);ta(E.h.R,.10);ta(E.h.L,.62);
    a.ku.position.copy(G0).addScaledVector(D,-.62);_f1.crossVectors(_f2.set(1,0,0).transformDirection(m),D).normalize();_f2.crossVectors(D,_f1);a.ku.quaternion.setFromRotationMatrix(_m8.makeBasis(_f2,D,_f1))},
  kurekTas(a){const m=a.b.o.matrixWorld;a.ku.position.set(-.34,.98,.1).applyMatrix4(m);a.ku.quaternion.copy(a.b.o.quaternion).multiply(_q8.setFromAxisAngle(_f1.set(1,0,0),.5))},
  // ================= el arabalı adam =================
  yurKur(ri,o,p,dl){const P=o.r.P,n=P.length,N=Math.max(1,n/300|0);let b=null,bd=150;for(let q=0;q<N;q++){if(this.zar(ri,q+40,dl)>.62)continue;const c=lerp(60,n-60,(q+.2+.6*this.zar(ri,q+60,dl))/N)|0,x=P[c];if(!x||W.rivDist(x[0],x[1])<50)continue;const d=Math.hypot(x[0]-p.x,x[1]-p.z);if(d<bd&&d>45){bd=d;b=[c,q]}}if(!b)return;const w=this.araba(),a=Me.mk(b[1]%2?'isci8':'isci1');G.scene.add(a.o,w.g);a.play('walk',0);this.yur={ri,P,dar:o.r.dar,k0:clamp(b[0]-32,24,n-90),b:a,w,ar:w.g,lat:3.75,hl:3.75,v:0,s:Math.random()*60,yon:Math.random()<.5?1:-1,x:P[b[0]][0],z:P[b[0]][1],y:null,kT:18+Math.random()*20,ad:1,adam:1};this.yurKare(this.yur,1e-3)},
  yurKare(q,dt){const p=q.P,v=G.veh,i=clamp(q.k0+q.s/2,1,p.length-3),k=i|0,f=i-k,A=p[k],B=p[k+1],C=p[k-1],y=Math.atan2(B[0]-C[0],B[1]-C[1]);const D=v?Math.hypot(v.pos.x-q.x,v.pos.z-q.z):99,Y=v&&D<48&&v.v.length()>1&&((q.x-v.pos.x)*v.v.x+(q.z-v.pos.z)*v.v.z)>-8*v.v.length(),T=this.tehlike(q.x,q.z,1.1),nd=this.L.some(a=>Math.hypot(a.x-q.x,a.z-q.z)<40);
    // araç gelince kenara çekil, dur, el salla
    const cek=Y||nd||T;q.dur=cek&&(D<24||T||nd)?1:q.dur&&D<26&&v&&v.v.length()>.5?1:0;q.kT-=dt;const s=Math.sign(q.hl);if(q.kT<0&&!cek&&(!v||D>70)&&!nd){q.kT=26+Math.random()*30;q.hl=-s*3.75}const hl=Math.abs(q.lat)>2.6&&cek?Math.sign(q.lat)*4.9:cek?(q.lat>0?4.9:-4.9):q.hl;const o=q.lat;q.lat=toward(q.lat,hl,dt*(T?2.4:.8));const vl=(q.lat-o)/Math.max(dt,1e-4);
    q.v=damp(q.v,q.dur&&Math.abs(vl)<.05?0:Math.abs(vl)>.5?.55:1.12,5,dt);q.s+=q.v*dt*q.yon;if(q.s>130)q.yon=-1;if(q.s<0)q.yon=1;q.x=lerp(A[0],B[0],f)-Math.cos(y)*q.lat;q.z=lerp(A[1],B[1],f)+Math.sin(y)*q.lat;
    const ya=Math.atan2(Math.sin(y)*q.v*q.yon-Math.cos(y)*vl,Math.cos(y)*q.v*q.yon+Math.sin(y)*vl);if(q.y==null)q.y=ya;const h=Math.hypot(q.v,vl);if(h>.15)q.y+=clamp(wrapA(ya-q.y),-dt*1.6,dt*1.6);const cd=Math.hypot(q.x-Main.cam.position.x,q.z-Main.cam.position.z),gor=cd<150;q.b.o.visible=q.ar.visible=gor;if(!gor)return;
    const S=Math.sin(q.y),K=Math.cos(q.y),b=q.b,gx=q.x+S*1.25,gz=q.z+K*1.25,g0=groundH(q.x,q.z),g1=groundH(q.x+S*1.77,q.z+K*1.77);b.o.position.set(q.x,damp(b.o.position.y||g0,g0,14,dt),q.z);b.o.rotation.y=q.y;q.kd=damp(q.kd??1,h>.12?1:0,4,dt);const w=q.w,park=q.kd<.35;w.g.position.set(gx,damp(w.g.position.y||g1,g1,16,dt),gz);w.g.rotation.y=q.y;w.i.rotation.x=.125*q.kd+clamp(Math.atan2(g0-g1,1.77),-.15,.15)+Math.sin(G.t*11)*.006*h;w.t.rotation.x+=h*dt/.2;
    b.play(h>.12?'walk':park&&v&&D<30?'wave':park?'idle':'walk');b.A.walk.timeScale=h/1.42;b.mx.update(dt);if(!park&&cd<60){b.o.updateWorldMatrix(true,true);w.g.updateWorldMatrix(true,true);const E=b.el||El.hazir(b),z=V3(0,0,1).transformDirection(w.i.matrixWorld);for(const u of[E.h.L,E.h.R])this.tut(b,u,V3(u.sg*.30,.450,-1.45).applyMatrix4(w.i.matrixWorld).toArray(),z)}
    if(v&&q.dur&&D<20&&!q.se){q.se=1;this.de('Adam arabasını kenara çekti, yol veriyor')}},
  // yerdeki eylem: iple çekenlere yardım
  act(){const S=this.sah;if(!S||!S.car||S.bit||G.veh)return null;const p=this.yer(S,S.ds+4,S.yan*2.5);if(Math.hypot(p[0]-Me.pos.x,p[1]-Me.pos.z)>3.4&&Math.hypot(S.car.position.x-Me.pos.x,S.car.position.z-Me.pos.z)>3.6)return null;return{t:'İpe asıl, yardım et',hold:1,f:dt=>{S.yT=.25;S.yard=(S.yard||0)+(dt||0)}}},
  // ipe asılan oyuncunun elleri
  eller(){const S=this.sah;if(!S||!S.car||!(S.yT>0)||G.veh||S.bit)return;const b=Me.b,E=b.el||El.hazir(b),m=b.o.matrixWorld;b.o.updateWorldMatrix(true,true);Yolda.egil(b,.4);const z=V3(0,0,1).transformDirection(m),P=(x,y,q)=>V3(x,y,q).applyMatrix4(m).toArray();this.tut(b,E.h.R,P(-.15,.98,.18),z);this.tut(b,E.h.L,P(-.11,1.0,.45),z)}
};
