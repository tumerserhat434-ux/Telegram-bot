'use strict';
// ---- Ekskavatör: tamamı modellenmiş 22 tonluk paletli makine (assets/ekskavator.js; tools/ekskavator.py üretir) ----
// Kinematik: kule (0,.95,0) > bom (0,.85,.15) > kol (0,0,5.4) > kova (0,0,2.8). Silindirler iki pim arasında gerilir, kova mafsalı iki çemberin kesişiminden çözülür.
const BOM=5.4,KOLU=2.8,DIS=1.42;   // DIS: kova piminden dişlerin ucuna
const _e2=(a,y,z,o)=>{const c=Math.cos(a),s=Math.sin(a);o[0]=y*c-z*s;o[1]=y*s+z*c;return o},_ea=[0,0],_eb=[0,0],_ec=[0,0],_em=new THREE.Matrix4(),_ek=new THREE.Matrix4();
const Exc={
  async yukle(){const D=window.EXCV;window.EXCV=null;const b=atob(D.g),a=new Uint8Array(b.length);for(let i=0;i<b.length;i++)a[i]=b.charCodeAt(i);
    const tx=async(s,c,n)=>{const im=(await loadImg(s)).image;let src=im;if(n<im.width){src=document.createElement('canvas');src.width=src.height=n;src.getContext('2d').drawImage(im,0,0,n,n)}const t=new THREE.Texture(src);t.flipY=false;t.colorSpace=c?THREE.SRGBColorSpace:THREE.NoColorSpace;t.anisotropy=c?6:2;t.needsUpdate=true;return t},n=G.q=='dusuk'?1024:2048;
    const[g,c,o,nr]=await Promise.all([new THREE.GLTFLoader().parseAsync(a.buffer,''),tx(D.c,1,n),tx(D.o,0,n/2),tx(D.n,0,G.q=='yuksek'||G.q=='ultra'?2048:1024)]);const m=this.m={};for(const q of g.scene.children)m[q.name]=q.geometry;this.foto=[c,o,nr];this.ref=D.ref;
    // lambalar: 2 far, 3 fren (hep yanık), 8 tepe lambası
    const R={l_far:[2,.86,.86,.8],l_farb:[2,.86,.86,.8],l_tepe:[8,.80,.26,.0],l_stop:[3,.30,.006,.004]};for(const k in R)if(m[k])m[k]=Kapi.renkli(m[k],R[k].slice(1),.18,0,R[k][0])},
  kur(v){if(!this.m)return;const n=v.n,m=this.m,M=v.dm=uberMat({foto:this.foto,paint:v.d.paint});M.u.uRef.value=this.ref;M.u.uPK.value=1;const bos=new THREE.BufferGeometry(),ek=(g,p,mt=M)=>{const q=new THREE.Mesh(g,mt);q.castShadow=q.receiveShadow=mt==M;p.add(q);return q};
    for(const[k,p]of[['exc_body',null],['exc_house',[0,.95,0]],['exc_boom',[0,.85,.15]],['exc_stick',[0,0,BOM]],['exc_bucket',[0,0,KOLU]]]){const q=n[k];q.geometry=bos;if(p)q.position.set(...p);q.quaternion.identity()}
    if(n.exc_glass){n.exc_glass.geometry=m.cam_ev;n.exc_glass.position.set(0,0,0);n.exc_house.add(n.exc_glass)}
    const X=v.ex={pb:null,o:[1e9,1e9],k:'',yol:[0,0]};ek(m.alt,v.root);ek(m.ev,n.exc_house);ek(m.bom,n.exc_boom);ek(m.arm,n.exc_stick);ek(m.kova,n.exc_bucket);ek(m.l_far,n.exc_house,v.mat);ek(m.l_tepe,n.exc_house,v.mat);ek(m.l_stop,n.exc_house,v.mat);ek(m.l_farb,n.exc_boom,v.mat);
    X.s1=[-1,1].map(s=>[ek(m.s1g,n.exc_house),ek(m.s1m,n.exc_house),s*.33]);X.s2=[ek(m.s2g,n.exc_boom),ek(m.s2m,n.exc_boom)];X.s3=[ek(m.s3g,n.exc_stick),ek(m.s3m,n.exc_stick)];X.mani=ek(m.mani,n.exc_stick);X.kol=ek(m.kol,n.exc_stick);
    X.pb=new THREE.InstancedMesh(m.pabuc,M,96);X.pb.castShadow=X.pb.receiveShadow=true;X.pb.frustumCulled=false;v.root.add(X.pb);this.palet(X)},
  // palet: 48 pabuç, düz alt ve üst, iki yarım tur
  palet(X){const ZL=1.62,RT=.40,YC=.46,X0=1.12,n=48,per=4*ZL+TAU*RT,ad=per/n;let i=0;for(const s of[0,1]){const f=((X.yol[s]%ad)+ad)%ad;for(let k=0;k<n;k++){const q=(k*ad+f)%per;let y,z,a;if(q<2*ZL){y=YC-RT;z=ZL-q;a=0}else if(q<2*ZL+PI*RT){a=(q-2*ZL)/RT;y=YC-Math.cos(a)*RT;z=-ZL-Math.sin(a)*RT}else if(q<4*ZL+PI*RT){y=YC+RT;z=-ZL+(q-2*ZL-PI*RT);a=PI}else{a=PI+(q-4*ZL-PI*RT)/RT;y=YC-Math.cos(a)*RT;z=ZL-Math.sin(a)*RT}
      X.pb.setMatrixAt(i++,_em.makeRotationX(a).setPosition(s?-X0:X0,y,z))}}X.pb.instanceMatrix.needsUpdate=true},
  yon(q,y,z,Y,Z,x=0){q.position.set(x,y,z);q.rotation.x=Math.atan2(-(Y-y),Z-z)},
  // her kare: silindirler, kova mafsalı, palet
  kare(v,dt){const X=v.ex,b=v.b;if(!X)return;const d=v.root.position.distanceToSquared(Main.cam.position);v.root.visible=v.pos.y>-400&&d<(G.q=='dusuk'?250:420)**2;if(!v.root.visible||d>16900)return;
    const w0=v.wh[0].om*v.wh[0].r*dt,w1=v.wh[1].om*v.wh[1].r*dt;X.yol[0]+=w0;X.yol[1]+=w1;if(Math.abs(X.yol[0]-X.o[0])+Math.abs(X.yol[1]-X.o[1])>.004){X.o[0]=X.yol[0];X.o[1]=X.yol[1];this.palet(X)}
    const k=b.boom.toFixed(4)+b.stick.toFixed(4)+b.buck.toFixed(4);if(k==X.k)return;X.k=k;
    let q=_e2(b.boom,1.10,2.12,_ea),y=q[0]+.85,z=q[1]+.15;for(const[g,m,x]of X.s1){this.yon(g,.24,1.02,y,z,x);this.yon(m,y,z,.24,1.02,x)}
    q=_e2(b.stick,.42,-.62,_ea);y=q[0];z=q[1]+BOM;this.yon(X.s2[0],1.86,2.42,y,z);this.yon(X.s2[1],y,z,1.86,2.42);
    // C: maniveladan ve bağlantı kolundan eşit uzak nokta, kolun üst yanında
    q=_e2(b.buck,.17,.40,_eb);const Qy=q[0],Qz=q[1]+KOLU,Ry=.045,Rz=KOLU-.48,dy=Qy-Ry,dz=Qz-Rz,D=Math.hypot(dy,dz)||1,h=Math.sqrt(Math.max(0,.2704-D*D/4));let ny=-dz/D,nz=dy/D;if(ny<0){ny=-ny;nz=-nz}const Cy=(Qy+Ry)/2+ny*h,Cz=(Qz+Rz)/2+nz*h;
    this.yon(X.mani,Ry,Rz,Cy,Cz);this.yon(X.kol,Cy,Cz,Qy,Qz);this.yon(X.s3[0],.70,.30,Cy,Cz);this.yon(X.s3[1],Cy,Cz,.70,.30)}
};
// --- dökme malzemeler: ad, yoğunluk (t/m³), yığın rengi
const MALZ={cakil:['Mıcır',1.45,[.46,.44,.40]],kum:['Kum',1.45,[.80,.60,.34]],tas:['Dolgu taşı',1.5,[.56,.54,.50]],toprak:['Hafriyat toprağı',1.25,[.34,.215,.125]],dkomur:['Dökme kömür',.9,[.050,.050,.056]],cevher:['Altın cevheri',1.75,[.60,.36,.15]],moloz:['Moloz',1.15,[.60,.53,.47]],kil:['Kil',1.35,[.64,.31,.17]],klinker:['Klinker',1.3,[.27,.28,.27]],talas:['Odun talaşı',.35,[.80,.58,.32]],gubre:['Gübre',.8,[.17,.115,.07]],tuz:['Yol tuzu',1.1,[.86,.88,.92]]};
const MNO=Object.keys(MALZ),yogun=t=>(MALZ[t]||MALZ.cakil)[1],mrenk=t=>(MALZ[t]||MALZ.cakil)[2];
// kovanın ya da kasanın içindeki malzemenin rengi
function boyaMalz(g,t){if(g.mt==t)return;g.mt=t;const c=g.attributes.color,r=mrenk(t),k=g.nz;for(let i=0;i<c.count;i++){const q=1+(k?k[i]:0);c.setXYZ(i,r[0]*q,r[1]*q,r[2]*q)}c.needsUpdate=true}
function malzAg(g){const n=g.attributes.position.count,u=new Float32Array(n*2),u1=new Float32Array(n*2),r=rng(n+7);g.nz=new Float32Array(n);for(let i=0;i<n;i++){u[i*2]=.95;u1[i*2]=4/16;g.nz[i]=(r()-.5)*.3}g.setAttribute('color',new THREE.BufferAttribute(new Float32Array(n*3),3));g.setAttribute('uv',new THREE.BufferAttribute(u,2));g.setAttribute('uv1',new THREE.BufferAttribute(u1,2));return g}
// kovadaki yük: ağza bakan tümsek yüzey + üstünde gerçek taneler; doldukça dişlere doğru yükselir
function kepceYuk(v,b,n){if(!v.heap){const g=malzAg(new THREE.PlaneGeometry(1.08,1.10,20,20)),ix=g.index.array;for(let i=0;i<ix.length;i+=3){const t=ix[i+1];ix[i+1]=ix[i+2];ix[i+2]=t}/* yüz ağza (-z) baksın */v.heap=new THREE.Mesh(g,Tane.mat('cakil'));v.heap.castShadow=v.heap.receiveShadow=true;v.heap.frustumCulled=false;v.heap.p0=g.attributes.position.array.slice();n.add(v.heap);v.htn=Tane.sac(260,'cakil');v.heap.add(v.htn);v.hk=-1}
  const f=b.fill/b.cap,h=v.heap,t0=b.t||'cakil';h.visible=f>.03;v.mass=v.mass0+b.fill*yogun(b.t)*1000;if(!h.visible){v.hk=-1;return}if(h.geometry.mt!=t0){boyaMalz(h.geometry,t0);h.material=Tane.mat(t0);v.hk=-1}if(Math.abs(f-v.hk)<.012)return;v.hk=f;const p=h.geometry.attributes.position,a=h.p0;
  const yz=(x,t)=>{const e=(1-(x/.56)**2*.42)*Math.sin(PI*clamp(t*.84+.10));return lerp(.32,-.20,f**.75)+(t-.5)*-.12-e*.40*f**.8+fbm(x*7+3,t*9+f*2,2)*.12*f};
  for(let i=0;i<p.count;i++){const x=a[i*3],t=a[i*3+1]/1.10+.5;/* 0 diş, 1 üst dudak */p.setXYZ(i,x*(1.0+.045*f),lerp(-1.30,-.16,t),yz(x,t)+h.geometry.nz[i]*.05)}p.needsUpdate=true;h.geometry.computeVertexNormals();
  Tane.yerles(v.htn,t0,(u,w,o)=>{const x=(u-.5)*1.0;o.set(x,lerp(-1.24,-.24,w),yz(x,w)-.004);return .55+.45*f})}
const _t1=V3(),_t2=V3(),_t3=V3();
function kepceUygula(v){const b=v.b;v.n.exc_boom.rotation.x=b.boom;v.n.exc_stick.rotation.x=b.stick;v.n.exc_bucket.rotation.x=b.buck;v.n.exc_house.rotation.y=b.slew}
function diggers(v,dt){const b=v.b,n=v.n.exc_bucket;if(v.uzak){kepceYuk(v,b,n);return}const me=v==G.veh;if(!me&&v.asleep&&!b.fill&&Math.abs(b.vs)+Math.abs(b.v1)+Math.abs(b.v2)+Math.abs(b.v3)<.002)return;
  if(me)Kazi.adim(v,dt);const kl=b.walk&&!UI.klv;const hz=Kazi.o?.v==v?1.5:1;b.slew+=lerpV(b,'vs',kl?0:b.is,dt,v.on)*.6*hz;const o=[b.boom,b.stick,b.buck];b.boom=clamp(b.boom+lerpV(b,'v1',kl?0:b.i1,dt,v.on)*.42*hz,-.95,.5);b.stick=clamp(b.stick+lerpV(b,'v2',kl?0:b.i2,dt,v.on)*.6*hz,.55,2.35);b.buck=clamp(b.buck+lerpV(b,'v3',kl?0:b.i3,dt,v.on)*.95*hz,-1.35,1.15);
  if(Math.abs(b.slew)>PI)b.slew=wrapA(b.slew);kepceUygula(v);n.updateWorldMatrix(true,false);const tip=n.localToWorld(_t1.set(0,-DIS,-.05)),mo=_t2.set(0,-.05,-1).transformDirection(n.matrixWorld).y;
  // kova sert zemine giremez
  {const g=macroH(tip.x,tip.z),B=n.localToWorld(_t3.set(0,-.55,.42)),g2=macroH(B.x,B.z);if(tip.y<g-.35||B.y<g2-.12){b.boom=o[0]-.004;b.stick=o[1];b.buck=o[2];b.v1=Math.min(b.v1,0);b.yer=.2}else b.yer=Math.max(0,(b.yer||0)-dt)}
  const mv=Math.abs(b.v1)+Math.abs(b.v2)+Math.abs(b.v3)+Math.abs(b.vs)*.3;
  if(mo>-.55&&mv>.06&&b.fill<b.cap)for(const p of W.piles){if(Math.abs(tip.x-p.x)>p.S/2||Math.abs(tip.z-p.z)>p.S/2)continue;const d=p.gy+p.at(tip.x,tip.z)-tip.y;if(d>.06){const q=Math.min(b.cap-b.fill,Math.min(1,d*1.6)*Math.min(1.4,mv)*dt*6*hz);const s=-p.mod(tip.x,tip.z,.8,-q);if(s>0&&(b.fill<.05||!b.t))b.t=p.t;b.fill+=s;Ag.yigin(tip.x,tip.z,.8,-s,p.t);G.pourT=.12;break}}
  if(mo<.3&&b.fill>0){const kz=W.piles.some(p=>Math.abs(tip.x-p.x)<p.S/2&&Math.abs(tip.z-p.z)<p.S/2&&p.gy+p.at(tip.x,tip.z)>tip.y+.1);if(!kz||mo<-.1){const q=Math.min(b.fill,dt*(.6+(.3-mo)*1.9));b.fill-=q;pourAt(tip.x,tip.y+.1,tip.z,q,v,b.t)}}
  if(b.fill>b.cap*.55&&mv>.35&&Math.random()<dt*9){const q=n.localToWorld(_t3.set(rnd(.5),-1.2+Math.random()*.5,-.25)),r=mrenk(b.t);Particles.emit(3,q.x,q.y,q.z,rnd(.25),-.2,rnd(.25),.008+Math.random()*.02,1.6,r,1)}
  kepceYuk(v,b,n)}
// ---- Kazı yardımı: tek düğmeyle bir kova: yığından alır, kamyonun kasasına boşaltır. Kollara dokununca kumanda sürücüye geçer ----
const Kazi={o:null,h:null,t:0,sn:0,
  // v: makine; r: kule ekseninden uzaklık, y: palet altından yükseklik, th: kova açısı (0 dişler aşağı, PI/2 ağız yukarı) -> [bom, kol, kova]
  ik(r,y,th){const dx=r-.15,dy=y-1.8,D=clamp(Math.hypot(dx,dy),3.05,BOM+KOLU-.06),e=Math.atan2(dy,dx),A=Math.acos(clamp((BOM*BOM+D*D-KOLU*KOLU)/(2*BOM*D),-1,1)),be=Math.min(.95,e+A),es=Math.atan2(Math.sin(e)*D-BOM*Math.sin(be),Math.cos(e)*D-BOM*Math.cos(be));return[-be,be-es,th+es]},
  // dişlerin ucu (r,y) noktasında olsun
  uc(r,y,th){return this.ik(r+Math.sin(th)*DIS,y+Math.cos(th)*DIS,th)},
  yerel(v,x,y,z){const l=v.toL(_t3.set(x,y,z),_v4);return{r:Math.hypot(l.x,l.z),a:Math.atan2(l.x,l.z),y:l.y}},
  // en uygun kazı noktası: yüksek, kolun rahat uzandığı yer
  yer(v){let b=null,bs=.45;const j=G.job;for(const p of W.piles){const D=Math.hypot(p.x-v.pos.x,p.z-v.pos.z);if(D>p.S*.7+8.6)continue;for(let i=0;i<40;i++){const a=i/40*TAU,sx=Math.sin(a),sz=Math.cos(a);for(let r=4.6;r<8.6;r+=.55){const x=v.pos.x+sx*r,z=v.pos.z+sz*r;if(Math.abs(x-p.x)>p.S/2-.6||Math.abs(z-p.z)>p.S/2-.6)continue;const h=p.at(x,z);if(h<.35)continue;const l=this.yerel(v,x,p.gy+h,z);if(l.y>3.6)continue;const s=Math.min(h,2.2)-Math.abs(l.r-6.4)*.22-Math.abs(wrapA(l.a-v.b.slew))*.10+(j&&!j.kg&&p.t==j.t?1.2:0);if(s>bs&&!this.carpar(x,z)){bs=s;b={p,x,z,r:l.r,a:l.a,y:l.y}}}}}return b},
  carpar(x,z){for(const u of Vehs)if(u.d.kind=='truck'&&Math.hypot(u.pos.x-x,u.pos.z-z)<9){const l=u.toL(_t3.set(x,u.pos.y,z),_v4);const q=u.d.box[0];if(Math.abs(l.x)<q[2]+.9&&Math.abs(l.z-q[1])<q[3]+.9)return true}return false},
  // boşaltılacak kasa: üç noktadan sırayla
  kasa(v){let b=null,bd=1e9;for(const u of Vehs){if(!u.bed||u.npc||u.root.visible===false||u.bed.a>.05)continue;const k=u.d.ks,n=(u.bed.kv||0)%3;for(let i=0;i<3;i++){const z=k.hz+lerp(1.05,k.L-.95,((n+i)%3)/2*.98),p=u.toW(_t1.set(0,k.hy+k.H+.25,z),_t1),l=this.yerel(v,p.x,p.y,p.z);if(l.r<3.9||l.r>7.9)continue;const d=l.r+i*2;if(d<bd){bd=d;b={u,x:p.x,y:l.y,z:p.z,r:l.r,a:l.a}}}}return b},
  bak(v){this.h={y:this.yer(v),k:this.kasa(v)}},
  act(v){if(this.o)return{t:'Durdur',f:()=>this.birak()};if(!v.on||v.v.length()>.5)return null;const b=v.b,h=this.h;if(!h)return null;const u=h.k?.u,dol=u?` (${u.bed.fill.toFixed(1).replace('.',',')}/${(G.job&&!G.job.kg?Math.min(G.job.n,u.bed.cap):u.bed.cap).toFixed(0)} m³)`:'';
    if(b.fill>b.cap*.35){if(u)return u.bed.fill>=u.bed.cap-.05?{t:'Kasa dolu',f(){G.msg('Kasa doldu, kamyona geç')}}:{t:'Kamyona boşalt'+dol,f:()=>this.basla(v,'git')};return{t:'Kovayı yere boşalt',f:()=>this.basla(v,'yere')}}
    if(u&&G.job&&!G.job.kg&&u.bed.t==G.job.t&&u.bed.fill>=Math.min(G.job.n,u.bed.cap)-.35)return{t:'Yük tamam: in ve kamyona geç',f:()=>exitV()};
    if(!h.y)return null;return u&&u.bed.fill<u.bed.cap-.05?{t:'Kamyona bir kova yükle'+dol,f:()=>this.basla(v,'don')}:{t:'Kovayı doldur',f:()=>this.basla(v,'don')}},
  ipucu(v){const h=this.h;if(!h||this.o||!v.on)return'';if(!h.y&&v.b.fill<.2)return'Yığına yaklaş: kol 8 metre uzanır';if(!h.k&&G.job&&!G.job.kg)return'Kamyonu kepçenin yanına çek: kasa kolun altına gelsin';return''},
  basla(v,f){this.o={v,f,t:0,s:0,y:this.h?.y,k:this.h?.k};v.park=true;if(v.b.walk&&!UI.klv){v.b.walk=false;UI.mode()}UI.sync();Snd.click()},
  birak(m){const o=this.o;if(!o)return;this.o=null;const b=o.v.b;b.is=b.i1=b.i2=b.i3=0;if(m)G.msg(m,m.startsWith('Olmadı')?'kotu':'')},
  // eklemleri hedefe sür; hepsi varınca true
  git(b,T,a,e=.07){const k=(h,c,s)=>clamp((h-c)*s,-1,1),T0=clamp(T[0],-.95,.5),T1=clamp(T[1],.55,2.35),T2=clamp(T[2],-1.35,1.15);b.i1=k(T0,b.boom,5);b.i2=k(T1,b.stick,5);b.i3=k(T2,b.buck,4);let ok=Math.abs(T0-b.boom)<e&&Math.abs(T1-b.stick)<e&&Math.abs(T2-b.buck)<e*1.6;if(a!=null){const d=wrapA(a-b.slew);b.is=clamp(d*3.2,-1,1);ok=ok&&Math.abs(d)<.05}else b.is=0;return ok},
  adim(v,dt){const b=v.b,o=this.o;this.sn-=dt;if(o&&(v.surus>0)){this.birak('Sürüş sende');return}if(this.sn<0&&!o){this.sn=.35;v.on&&v.v.length()<.5?this.bak(v):this.h=null}if(!o)return;if(o.v!=v||!v.on){this.birak();return}
    if(Math.abs(b.is||0)+Math.abs(b.i1||0)+Math.abs(b.i2||0)+Math.abs(b.i3||0)>.1||In.gas>.05||In.brk>.05){this.birak('Kumanda sende');return}
    o.t+=dt;o.s+=dt;if(o.s>16){this.birak('Olmadı, makineyi biraz yaklaştırıp tekrar dene');return}const gec=f=>{o.f=f;o.s=0},y=o.y,k=o.k,tas=[-.72,1.55,.70]/* taşıma duruşu: kova yukarıda, ağzı üstte */;
    if(o.f=='don'){if(this.git(b,this.uc(y.r+.5,Math.max(y.y,1.2)+1.3,-.15),y.a,.16))gec('dal');else if(b.fill>b.cap*.5)gec('kaldir');return}
    if(o.f=='dal'){const s=Math.min(1,o.s/1.3);this.git(b,this.uc(y.r+.35,lerp(y.y+.6,y.y-.85,s),lerp(-.15,.12,s)),y.a);if(s>=1&&o.s>1.5||b.yer>.1)gec('cek');return}
    if(o.f=='cek'){const s=Math.min(1,o.s/2.2);this.git(b,this.uc(y.r+.35-1.7*s,y.y-.90+.35*s*s,.12+1.05*s),y.a);if(s>=1||b.fill>b.cap*.97)gec('topla');return}
    if(o.f=='topla'){const r=y.r-.9,T=this.ik(r+.6,y.y+1.5+o.s*.6,1.62);this.git(b,T,y.a);if(o.s>1.5||Math.abs(T[2]-b.buck)<.1){if(b.fill<b.cap*.3&&!o.iki){o.iki=1;const n=this.yer(v);if(n){o.y=n;gec('don');return}}gec('kaldir')}return}
    if(o.f=='kaldir'){if(this.git(b,tas,null,.14)){if(b.fill<.08){this.birak('Olmadı, yığına biraz daha yaklaş');return}if(k&&k.u.bed.a<.05&&k.u.bed.fill<k.u.bed.cap-.05)gec('git');else this.birak('Kova dolu')}return}
    if(o.f=='git'||o.f=='yere'){const u=o.f=='git'&&k.u;let r=6.6,yk=2.2,a=b.slew;if(u){const n=this.kasa(v);if(!n||n.u!=u){this.birak('Olmadı, kamyon uzaklaştı');return}if(!o.n)o.n=n;r=o.n.r;a=o.n.a;yk=o.n.y+.35}const T=this.uc(r,yk,1.45);T[0]=Math.min(T[0],-.45);const D=Math.abs(wrapA(a-b.slew));if(this.git(b,D>.35?tas:this.ik(r-1.0,yk+DIS,1.45),a,.12)){o.r=r;o.a=a;o.yk=yk+DIS;gec('dok')}return}
    if(o.f=='dok'){const s=Math.min(1,o.s/1.1),th=lerp(1.45,-.25,s);this.git(b,this.ik(o.r-Math.max(0,Math.sin(th))*1.0,o.yk,th),o.a);if(b.fill<.02||o.s>5){if(k?.u.bed)k.u.bed.kv=(k.u.bed.kv||0)+1;gec('bit')}return}
    if(o.f=='bit'){if(this.git(b,tas,null,.25)){const u=k?.u,j=G.job;this.birak();if(u){const h=j&&!j.kg?Math.min(j.n,u.bed.cap):u.bed.cap;if(u.bed.fill>=h-.3)G.msg('Kasa hazır: ekskavatörden in, kamyona geç','iyi')}this.sn=0}}}
};
// ---- kazı alanları: [saha, malzeme, yığın x, z, kenar, taban yarıçapı, yükseklik, ekskavatör x, z, kamyonun duracağı yan] ----
const KAZI=[['ocak','cakil',12,24,21,8.6,6.2,12,12,1],['ocak','tas',-15,30,17,6.8,5,-15,19.8,1],['ocak','kum',22,-32,14,5.6,3.9,22,-22.6,-1],['maden','dkomur',-3,4,14,5.6,3.9,6.5,4,1],['altin','cevher',-10,4,14,5.6,3.8,-.5,4,1],['liman','kum',-7.5,8,14,5.4,3.7,2,8,-1],['liman','tuz',11.5,8,13,5.2,3.4,2,8,-1],['santiye','toprak',1,28,14,5.6,3.8,1,18.6,1],['sehir','moloz',3,-10,14,5.6,3.6,3,-.6,-1],['tugla','kil',-5,-4,14,5.6,3.7,4.5,-4,-1],['kereste','talas',5,-10,14,5.6,4.2,5,-.6,1],['hizar','talas',2,-16,13,5.2,3.9,2,-6.8,-1],['ciftlik','gubre',26,-20,13,5.0,3.2,16.8,-20,1],['cimento','klinker',-3,-24,14,5.6,3.8,-3,-14.6,1]];
// kamyonun duracağı yer: kepçenin yanında, yığın yönüne paralel
const kaziYer=(s,t)=>{const k=KAZI.find(q=>q[0]==s&&q[1]==t);if(!k)return null;const S=SITES[s],dx=k[2]-k[7],dz=k[3]-k[8],y=Math.abs(dx)>Math.abs(dz),n=k[9]*6.1;return{x:S.x+k[7]+(y?0:n),z:S.z+k[8]+(y?n:0),hw:y?5.4:2.1,hl:y?2.1:5.4,y:S.h,ex:S.x+k[7],ez:S.z+k[8]}};
// oyuncu uzaktayken ocaklar yeniden dolar, teslim edilen dökümler kaldırılır
let _yT=0;function yiginTaze(dt,p){if((_yT-=dt)>0||Ag.oda)return;_yT=4;const j=G.job;for(let i=W.piles.length-1;i>=0;i--){const q=W.piles[i];if(Math.hypot(q.x-p.x,q.z-p.z)<260)continue;if(q.v0){if(q.vol()<q.v0*.8){q.fill(...q.kz);q.dirty=3}}else if(q.dk&&!(j&&Math.hypot(SITES[j.to].x-q.x,SITES[j.to].z-q.z)<90)){G.scene.remove(q.m);q.g.dispose();W.piles.splice(i,1)}}}
