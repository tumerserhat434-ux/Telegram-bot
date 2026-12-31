'use strict';
// ---- Mobil vinç: 40 tonluk teleskopik (assets/vinc.js; tools/vinc.py üretir). Ağır yük sahalarında ayakları açık durur ----
// Kinematik: kule (0,1.55,0) > bom pimi (0,1.35,-1.6) > üç kademe > makara. Kanca halatla iner çıkar, asılı yük sarkaç gibi salınır.
// VINCY: [x, z, yön, yükün durduğu yan (1 sol, -1 sağ)]; tır karşı yandaki şeride çeker
const VINCY={depo:[-12,-27,1.047,1],santiye:[-17,-17,2.094,1],sanayi:[13,-20,1.047,1],liman:[21,-9,.524,1],gumruk:[18,15,5.76,1],lojistik:[-24,0,0,-1],maden:[20,2,.524,1],petrol:[21,-12,.524,1],enerji:[-13,20,.524,-1],altin:[17,17,2.094,-1],sehir:[-23,-8,5.76,-1],cimento:[22,-8,.524,1]};
const VINCID=Object.keys(VINCY).map((_,i)=>'vinc'+(i+1));
VDEF.vinc={ad:'Mobil vinç',node:'vinc_govde',mass:1e12,com:[0,0,0],I:[1e14,1e14,1e14],box:[],w:[],k:1,c:1,kind:'sabit',idle:700,max:1900,seat:[.87,.12,-.14],eye:[.87,3.17,.05],door:[2.2,.35],paint:'#d08a14',tank:300,cam:[21,8],engZ:-.6};
const VB={y0:1.55,py:1.35,pz:-1.6,L0:8.68,LU:12.4,MO:310,UST:14.4};
const _vn1=V3(),_vn2=V3(),_vn3=V3(),_vn4=V3(),_vnm=new THREE.Matrix4();
const Vinc={o:null,h:null,hT:0,L:[],
  async dok(s,c,n){const im=(await loadImg(s)).image;let src=im;if(n<im.width){src=document.createElement('canvas');src.width=src.height=n;src.getContext('2d').drawImage(im,0,0,n,n)}const t=new THREE.Texture(src);t.flipY=false;t.colorSpace=c?THREE.SRGBColorSpace:THREE.NoColorSpace;t.anisotropy=c?6:2;t.needsUpdate=true;return t},
  async yukle(){const D=window.VNC;window.VNC=null;const b=atob(D.g),a=new Uint8Array(b.length);for(let i=0;i<b.length;i++)a[i]=b.charCodeAt(i);const n=G.q=='dusuk'?1024:2048;
    const[g,c,o,nr]=await Promise.all([new THREE.GLTFLoader().parseAsync(a.buffer,''),this.dok(D.c,1,n),this.dok(D.o,0,n/2),this.dok(D.n,0,G.q=='yuksek'||G.q=='ultra'?2048:1024)]);const m=this.m={};for(const q of g.scene.children)m[q.name]=q.geometry;this.foto=[c,o,nr];this.ref=D.ref;
    const T=(x,y,z,d=0)=>new THREE.Matrix4().makeRotationY(d).setPosition(x,y,z),L=[[m.sasi,T(0,0,0)]];for(const z of[1.75,-3.95])for(const d of[0,PI])L.push([m.ayak,T(0,0,z,d)]);for(const z of[3.35,-1.45,-2.85])for(const s of[1,-1])L.push([m.teker,T(1.02*s,.56,z,s>0?0:PI)]);m.alt=this.birlestir(L);
    for(const[k,r]of Object.entries({l_far:[2,.86,.86,.8],l_stop:[3,.30,.006,.004],l_tepe:[8,.80,.26,0],l_isik:[2,.86,.86,.8]}))m[k]=Kapi.renkli(m[k],r.slice(1),.18,0,r[0]);
    this.hm=new THREE.MeshStandardMaterial({color:0x26282a,roughness:.5,metalness:.75});this.cm=new THREE.MeshStandardMaterial({color:0xc48a12,roughness:.6,metalness:.2});this.hg=new THREE.CylinderGeometry(1,1,1,7).translate(0,.5,0);this.kg=new THREE.BoxGeometry(1,1,1)},
  // aynı kaplamalı parçalar tek ağda: araç başına az çizim
  birlestir(L){const N=L.reduce((a,[g])=>a+(g.index?g.index.count:g.attributes.position.count),0),h=new THREE.BufferGeometry(),P=new Float32Array(N*3),Q=new Float32Array(N*3),U=new Float32Array(N*2);let k=0;const nm=new THREE.Matrix3(),v=V3();for(const[g,M]of L){nm.setFromMatrix4(M);const p=g.attributes.position,n=g.attributes.normal,u=g.attributes.uv,ix=g.index,C=ix?ix.count:p.count;for(let i=0;i<C;i++,k++){const j=ix?ix.getX(i):i;v.fromBufferAttribute(p,j).applyMatrix4(M).toArray(P,k*3);v.fromBufferAttribute(n,j).applyMatrix3(nm).normalize().toArray(Q,k*3);U[k*2]=u.getX(j);U[k*2+1]=u.getY(j)}}
    h.setAttribute('position',new THREE.BufferAttribute(P,3));h.setAttribute('normal',new THREE.BufferAttribute(Q,3));h.setAttribute('uv',new THREE.BufferAttribute(U,2));return h},
  // araç iskeleti: Vehicle kopyalar. Kule düğümünün adı ekskavatörünkiyle aynı: operatör kabini ortak
  iskelet(){const N=n=>{const o=new THREE.Group();o.name=n;return o},a=N('vinc_govde'),e=N('exc_house');e.position.y=VB.y0;a.add(e);const b1=N('vinc_b1'),b2=N('vinc_b2'),b3=N('vinc_b3');b1.position.set(0,VB.py,VB.pz);e.add(b1);b1.add(b2);b2.add(b3);return a},
  kur(v){const n=v.n,m=this.m,M=v.dm=uberMat({foto:this.foto,paint:v.d.paint});M.u.uRef.value=this.ref;M.u.uPK.value=1;const ek=(g,p,mt=M)=>{const q=new THREE.Mesh(g,mt);q.castShadow=q.receiveShadow=mt==M;p.add(q);return q},E=n.exc_house;
    ek(m.alt,v.root);ek(m.l_far,v.root,v.mat);ek(m.l_stop,v.root,v.mat);ek(m.ev,E);ek(m.l_tepe,E,v.mat);ek(m.l_isik,E,v.mat);{const c=ek(m.cam_ev,E,MATS.glass);c.castShadow=false;c.renderOrder=3}ek(m.b1,n.vinc_b1);ek(m.b2,n.vinc_b2);ek(m.b3,n.vinc_b3);
    const c=v.vn={slew:0,boom:.34,ext:0,ip:1.7,vs:0,vb:0,ve:0,vi:0,is:0,ib:0,ie:0,ii:0,sx:0,sz:0,wx:0,wz:0,sg:ek(m.sg,E),sm:ek(m.sm,E),tip:V3(),tp:null,H:V3(),otur:null,R:0};
    // dünya uzayında: halat, kanca, sapanlar, kaldırma çerçevesi
    const g=c.g=new THREE.Group();G.scene.add(g);c.kn=ek(m.kanca,g);c.hl=[0,1].map(()=>ek(this.hg,g,this.hm));c.sp=[0,1,2,3].map(()=>ek(this.hg,g,this.hm));c.zc=[0,1,2,3].map(()=>ek(this.hg,g,this.hm));c.cr=[0,1,2,3].map(()=>ek(this.kg,g,this.cm));for(const q of[...c.hl,...c.sp,...c.zc,...c.cr])q.castShadow=true;
    Object.defineProperty(v,'asleep',{get:()=>true});v.impulse=()=>{};v.hit=()=>{};this.L.push(v)},
  // sahadaki yerler: yük alanı ve tır şeridi
  _s:{},
  saha(s){const q=this._s[s];if(q)return q;const V=VINCY[s],S=SITES[s];if(!V)return null;const[x,z,a,y]=V,c=Math.cos(a),k=Math.sin(a),P=(u,v)=>[S.x+x+u*c+v*k,S.z+z-u*k+v*c],A=P(8.2*y,0),B=P(-7.6*y,0);
    return this._s[s]={s,x:S.x+x,z:S.z+z,a,y,P,yuk:{x:A[0],z:A[1],hw:3.1,hl:6.4,a,y:macroH(...A)},serit:{x:B[0],z:B[1],hw:1.9,hl:9.5,a,y:macroH(...B)}}},
  // yük alanındaki yerler: kısa yükler ikişer, uzunlar tek
  yerler(s,t){const q=this.saha(s),A=AGY[t];return(A.l<2.6?[2.9,-2.9]:[0]).map(v=>{const p=q.P(8.2*q.y,v);return{x:p[0],z:p[1],a:q.a}})},
  icinde(s,p){const q=this.saha(s);if(!q)return false;const z=q.yuk,c=Math.cos(z.a),k=Math.sin(z.a),dx=p.pos.x-z.x,dz=p.pos.z-z.z;return Math.abs(dx*c-dz*k)<z.hw&&Math.abs(dx*k+dz*c)<z.hl},
  // saha kurulumu: vincin gövdesi ve ayakları engeldir
  engel(){for(const s in VINCY){const q=this.saha(s),c=Math.cos(q.a),k=Math.sin(q.a),e=(u,v,o)=>{const p=q.P(u,v);Col.add({x:p[0],z:p[1],...o})};e(0,.75,{s:k,c,hw:1.3,hl:5.25});for(const z of[1.75,-3.95])for(const u of[2.87,-2.87])e(u,z,{r:.55});const S=SITES[s],D=Dis.dolu[s]??=Dis.bas(s);for(const v of[-9,0,9])D.push([q.serit.x-S.x+Math.sin(q.a)*v,q.serit.z-S.z+Math.cos(q.a)*v,4]);D.push([q.x-S.x,q.z-S.z,6.5],[q.yuk.x-S.x,q.yuk.z-S.z,6.5])}},
  yuk:v=>G.pallets.find(p=>p.st=='vinc'&&p.vc==v),
  sahasi:v=>Object.keys(VINCY)[VINCID.indexOf(v.id)],
  yon(v){const f=v.fwd;return Math.atan2(f.x,f.z)},
  // R: dönme ekseninden uzaklık, H: makaranın yerden yüksekliği -> [açı, uzama]
  ik(R,H){const y=H-VB.y0-VB.py,z=R-VB.pz,L=Math.sqrt(Math.max(1,z*z+y*y-.0676));return[Math.atan2(y,z)+Math.atan2(.26,L),(L-VB.L0)/VB.LU]},
  uc(v,o){const c=v.vn,L=VB.L0+VB.LU*c.ext,s=Math.sin(c.boom),k=Math.cos(c.boom),R=c.R=VB.pz+L*k+.26*s,A=this.yon(v)+c.slew;return o.set(v.pos.x+Math.sin(A)*R,v.pos.y+VB.y0+VB.py+L*s-.26*k,v.pos.z+Math.cos(A)*R)},
  // yükün altında ne var: zemin, dorse, başka yük, vincin kendisi
  zemin(v,p,x,z,a){const A=p.ag,S=Math.sin(a),C=Math.cos(a);let y=-1e9,on=null,ok=1,lx=0,lz=0;for(const[u,w]of[[0,0],[A.w,A.l],[-A.w,A.l],[A.w,-A.l],[-A.w,-A.l]])y=Math.max(y,macroH(x+u*C+w*S,z-u*S+w*C));
    const ort=(X,Z,b,hw,hl)=>{const s=Math.sin(b),c=Math.cos(b),dx=x-X,dz=z-Z,r=Math.abs(Math.sin(a-b)),t=Math.abs(Math.cos(a-b)),ex=t*A.w+r*A.l,ez=t*A.l+r*A.w;return Math.abs(dx*c-dz*s)<hw+ex-.06&&Math.abs(dx*s+dz*c)<hl+ez-.06};
    for(const d of Vehs){if(d.root.visible===false||d==v||d.vn)continue;if(d.d.deck){if(Math.hypot(d.pos.x-x,d.pos.z-z)>14)continue;const K=d.d.deck,f=d.fwd,b=Math.atan2(f.x,f.z),m=(K.z0+K.z1)/2,q=d.toW(_vn1.set(0,K.y,m),_vn1);if(!ort(q.x,q.z,b,K.hw,(K.z1-K.z0)/2))continue;const l=d.toL(_vn2.set(x,q.y,z),_vn3),h=d.toW(_vn2.set(0,K.y,clamp(l.z,K.z0,K.z1)),_vn2).y;on=d;lx=l.x;lz=l.z;y=Math.max(y,h);
          ok=Math.abs(l.x)<.42&&Math.abs(Math.sin(a-b))<.12&&l.z+A.l<K.z1+.25&&l.z-A.l>K.z0-.35;for(const u of G.pallets)if(u!=p&&u.st=='deck'&&u.v==d&&Math.abs(u.lz-l.z)<(u.ag?.l||.6)+A.l-.08){y=Math.max(y,h+u.H);ok=0}}
      else if(d.d.kind!='sabit'&&Math.hypot(d.pos.x-x,d.pos.z-z)<12)for(const b of d.d.box){const o=boxOf(d,b,{});if(ort(o.x,o.z,Math.atan2(o.s,o.c),o.hw,o.hl)){y=Math.max(y,d.root.position.y+(d.d.kind=='truck'?3.6:3));ok=0;on=null}}}
    for(const u of G.pallets)if(u!=p&&u.ag&&u.st=='yer'&&ort(u.pos.x,u.pos.z,u.a,u.ag.w,u.ag.l)){y=Math.max(y,u.pos.y+u.H);ok=0}
    {const h=this.yon(v);if(ort(v.pos.x+Math.sin(h)*.75,v.pos.z+Math.cos(h)*.75,h,1.35,5.3)){y=Math.max(y,v.pos.y+2.75);ok=0}}
    return{y,on,ok,lx,lz}},
  // --- her kare: hareket, sarkaç, yükün taşınması
  adim(v,dt){const c=v.vn,me=v==G.veh;if(v.uzak){this.uc(v,c.tip);c.H.set(c.tip.x,c.tip.y-c.ip,c.tip.z);return}
    v.fuel=v.d.tank;const p=this.yuk(v);if(me)this.oto(v,dt);else{c.is=c.ib=c.ie=c.ii=0;if(!p&&Math.abs(c.vs)+Math.abs(c.vb)+Math.abs(c.ve)+Math.abs(c.vi)+Math.abs(c.sx)+Math.abs(c.sz)+Math.abs(c.wx)+Math.abs(c.wz)<.002&&c.tp)return}
    const on=v.on&&me?1:0,yk=p?.75:1,hz=(k,i,mx,e)=>c[k]=damp(c[k],on*clamp(i||0,-1,1)*mx,e,dt);const o=[c.slew,c.boom,c.ext,c.ip],R0=c.R;
    hz('vs',c.is,.30*yk+.04,2.6);hz('vb',c.ib,.15*yk,4);hz('ve',c.ie,.13*yk,4);hz('vi',c.ii,p?1.15:2.1,5);
    if(p&&c.otur&&Math.abs(c.vs)+Math.abs(c.vb)+Math.abs(c.ve)>.01){if(Math.abs(c.is)+Math.abs(c.ib)+Math.abs(c.ie)>.3)this.de('Önce yükü kaldır');c.vs=c.vb=c.ve=0}
    c.slew=clamp(c.slew+c.vs*dt,-3.12,3.12);c.boom=clamp(c.boom+c.vb*dt,.10,1.34);c.ext=clamp(c.ext+c.ve*dt,0,1);c.ip=clamp(c.ip+c.vi*dt,1.35,24);
    this.uc(v,c.tip);const M=p?p.kg/1000:0;if(M&&c.R*M>VB.MO&&c.R>R0+1e-5){c.boom=o[1];c.ext=o[2];c.vb=c.ve=0;this.uc(v,c.tip);this.de('Aşırı moment: yük bu kadar uzağa uzatılamaz')}
    // sarkaç
    const T=c.tip,L=Math.max(1.6,c.ip+(p?p.ag.ask*.5:0));if(!c.tp)c.tp=T.clone();const h=Math.max(dt,.004),vx=(T.x-c.tp.x)/h,vz=(T.z-c.tp.z)/h,ax=(vx-(c.tx??vx))/h,az=(vz-(c.tz??vz))/h;c.tx=vx;c.tz=vz;c.tp.copy(T);
    if(p&&c.otur){c.wx=c.wz=0}else{const s=this.o?1.5:.55;c.wx+=(-G9/L*c.sx-c.wx*s-clamp(ax,-3,3)*.9)*dt;c.wz+=(-G9/L*c.sz-c.wz*s-clamp(az,-3,3)*.9)*dt;c.sx=clamp(c.sx+c.wx*dt,-1.2,1.2);c.sz=clamp(c.sz+c.wz*dt,-1.2,1.2)}
    const H=c.H.set(T.x+c.sx,T.y-Math.sqrt(Math.max(.5,c.ip*c.ip-c.sx*c.sx-c.sz*c.sz)),T.z+c.sz);
    if(!p){c.otur=null;const g=macroH(H.x,H.z)+.45;if(H.y<g){c.ip-=g-H.y;H.y=g;c.vi=Math.min(c.vi,0)}return}
    // yükün yönü: dorseye ya da alana göre kendiliğinden çevrilir (işçiler ip tutar)
    if(!c.otur){let b=this.yon(v),D=5.5;for(const d of Vehs)if(d.d.deck&&d.root.visible!==false){const e=Math.hypot(d.pos.x-H.x,d.pos.z-H.z);if(e<D+3&&Math.abs(d.toL(_vn1.set(H.x,d.pos.y,H.z),_vn2).x)<5){const f=d.fwd;b=Math.atan2(f.x,f.z);D=e}}let e=wrapA(b-p.a);if(Math.abs(e)>PI/2)e=wrapA(e+PI);p.a+=clamp(e*1.4,-.38,.38)*dt}
    const Z=this.zemin(v,p,H.x,H.z,p.a),alt=H.y-p.ag.ask;c.zm=Z;
    if(Z.y-alt>.14&&!c.otur&&!(c.kT>G.t)){/* yük yandan bir şeye çarptı */c.slew=o[0];c.boom=o[1];c.ext=o[2];c.vs*=-.2;c.vb=c.ve=0;this.uc(v,c.tip);c.tp.copy(c.tip);c.sx*=.5;c.sz*=.5;H.set(p.pos.x,Math.max(p.pos.y,alt)+p.ag.ask,p.pos.z);if(c.ii<0||c.vi<0)H.y=T.y-c.ip;p.pos.y=H.y-p.ag.ask;this.de('Yük takıldı: biraz kaldır');if(!(c.cT>G.t)){c.cT=G.t+1;Snd.thump(.6);p.dmg=Math.min(1,p.dmg+.02)}return}
    if(alt<=Z.y+.004){if(!c.otur){c.otur=1;Snd.thump(.8);if(v.pos.distanceTo(Main.cam.position)<60)G.sars=Math.max(G.sars||0,.18)}c.ip=Math.max(1.35,c.ip-(Z.y-alt));if(c.vi>0)c.vi=0;H.y=Z.y+p.ag.ask}else if(alt>Z.y+.02)c.otur=null;
    p.pos.set(H.x,H.y-p.ag.ask,H.z)},
  de(m){if(this.dT>G.t)return;this.dT=G.t+3;G.msg(m,'kotu')},
  // --- kancaya bağla / çöz
  yakin(v){const H=v.vn.H;let b=null,bd=1.1;for(const p of G.pallets)if(p.ag&&(p.st=='yer'||p.st=='deck')){const d=Math.hypot(p.pos.x-H.x,p.pos.z-H.z);if(d<bd&&Math.abs(p.pos.y+p.ag.ask-H.y)<1){bd=d;b=p}}return b},
  bagla(v,p){if(p.st=='deck'&&Ag.kayisli(p.v)){G.msg('Önce zincirleri çöz','kotu');return false}const c=v.vn;Ag.tut(p);const dk=p.st=='deck';p.sync();p.geri=p.st=='deck'?[1,p.lx,p.lz,p.la,p.ly]:[0,p.pos.x,p.pos.z,p.a];p.st='vinc';p.vc=v;p.v=null;p.dus=0;c.otur=1;c.kT=G.t+4;/* yükü alınan dorse yaylanıp kalkar */c.sx=p.pos.x-c.tip.x;c.sz=p.pos.z-c.tip.z;c.wx=c.wz=0;const e=Math.hypot(c.sx,c.sz);if(e>1.1){c.sx*=1.1/e;c.sz*=1.1/e}const dy=c.tip.y-p.pos.y-p.ag.ask;c.ip=Math.hypot(dy,c.sx,c.sz);if(dk)deckMass();Snd.ratchet();return true},
  coz(v){const c=v.vn,p=this.yuk(v),Z=c.zm;if(!p||!c.otur||!Z)return false;if((Z.on||!Z.ok)&&!(Z.on&&Z.ok)){G.msg('Yük tam oturmadı: kaldırıp ortala','kotu');return false}
    if(Z.on){const d=Z.on,f=d.fwd;p.st='deck';p.v=d;p.lx=Z.lx;p.lz=Z.lz;p.ly=d.d.deck.y;p.la=wrapA(p.a-Math.atan2(f.x,f.z));p.vx=p.vz=0}else{p.st='yer';p.v=null;p.pos.y=macroH(p.pos.x,p.pos.z)+.01}p.vc=null;c.otur=null;deckMass();Snd.ratchet();return true},
  // --- tek düğme: hedefleri bul
  // dorsede boş yer; vincin uzanabildiği
  dorse(v,p){let b=null,bd=1e9,ne='uzak';const n=G.pallets.filter(q=>q.ag&&q.job&&q.job==p.job).length;for(const d of Vehs){if(!d.d.deck||d.npc||d.root.visible===false||p.kisi&&d.kisi!=p.kisi||!p.kisi&&d.kisi)continue;const A=p.ag,K=d.d.deck;for(const z of A.l<2.6?(p.job?.n>1||n>1||p.kisi?[2.72,-2.72]:[0,2.72,-2.72]):[A.lz,0]){if(z+A.l>K.z1+.25||z-A.l<K.z0-.35)continue;const e=d.fwd;if(G.pallets.some(q=>q!=p&&q.st=='deck'&&q.v==d&&Math.abs(q.lz-z)<(q.ag?.l||.6)+A.l-.08))continue;const w=d.toW(_vn1.set(0,K.y,z),_vn1),R=Math.hypot(w.x-v.pos.x,w.z-v.pos.z);if(R>30||d.R.elements[4]<.9)continue;if(R<4.6||R*p.kg/1000>VB.MO-6||R>17||Math.abs(d.v.length())>.3){ne=R<4.6?'yakin':'uzak';continue}const s=(z>0?.5:z<0?1:0)*9+R*.1;if(s<bd){bd=s;b={d,z,x:w.x,Z:w.z,a:Math.atan2(e.x,e.z)}}}}return b||ne},
  bosYer(v,p){const s=this.sahasi(v);for(const q of this.yerler(s,p.t))if(!G.pallets.some(u=>u!=p&&u.ag&&u.st=='yer'&&Math.hypot(u.pos.x-q.x,u.pos.z-q.z)<u.ag.l+p.ag.l-.4))return q;return this.yerler(s,p.t)[0]},
  bak(v){const s=this.sahasi(v),j=G.job,h=this.h={s,yk:0,al:null,D:null,ne:''};const uz=p=>Math.hypot(p.pos.x-v.pos.x,p.pos.z-v.pos.z)<15;
    for(const p of G.pallets){if(!p.ag||p.st!='yer'&&p.st!='deck'||!uz(p))continue;const to=p.kisi?Ag.P.get(p.kisi)?.is?.[1]:j&&p.job==j?j.to:null;if(!to)continue;const var_=s==to;if(var_&&p.st=='deck'&&this.erisir(v,p)){h.al=p;h.yon='indir';break}if(!var_&&p.st=='yer'){const D=this.dorse(v,p);if(typeof D=='string'){h.ne=D;h.al??=null}else{h.al=p;h.D=D;h.yon='yukle';break}}else if(var_&&p.st=='deck')h.ne='uzak'}},
  erisir(v,p){const R=Math.hypot(p.pos.x-v.pos.x,p.pos.z-v.pos.z);return R>4.4&&R<17&&R*p.kg/1000<VB.MO-4&&!(p.v&&p.v.v.length()>.3)},
  act(v){if(this.o)return{t:'Durdur',f:()=>this.birak()};if(!v.on)return null;const c=v.vn,p=this.yuk(v),j=G.job;if(p){if(c.otur&&c.zm&&(c.zm.on?c.zm.ok:c.zm.ok))return{t:c.zm.on?'Yükü dorseye bırak, kancayı çöz':'Yükü bırak, kancayı çöz',f:()=>this.coz(v)};const s=this.sahasi(v),to=p.kisi?Ag.P.get(p.kisi)?.is?.[1]:j?.to,D=s==to?null:this.dorse(v,p);return D&&typeof D!='string'?{t:'Yükü dorseye yerleştir',f:()=>this.basla(v,{p,k:'yukle',D,f:'kaldir'})}:{t:'Yükü yere indir',f:()=>this.basla(v,{p,k:'indir',D:this.bosYer(v,p),f:'kaldir'})}}
    const h=this.h;if(h?.al&&G.pallets.includes(h.al)){const q=h.al,say=j&&q.job==j&&j.n>1?` (${h.yon=='indir'?j.inz||0:j.on||0}/${j.n})`:'';return h.yon=='indir'?{t:AGY[q.t].ad+' indir'+say,f:()=>{if(Ag.kayisli(q.v)){G.msg('Önce in, dorsenin yanında zincirleri çöz','kotu');return}this.basla(v,{p:q,k:'indir',D:this.bosYer(v,q),f:'kanca'})}}:{t:AGY[q.t].ad+' dorseye yükle'+say,f:()=>this.basla(v,{p:q,k:'yukle',D:h.D,f:'kanca'})}}
    const y=this.yakin(v);if(y)return{t:'Kancaya bağla',f:()=>this.bagla(v,y)};if(j?.agir&&(j.on>=j.n))return{t:'Yük tamam: in, zincirle bağla',f:()=>exitV()};return null},
  ipucu(v){const c=v.vn,h=this.h;if(this.o)return{kanca:'Kanca yükün üstüne gidiyor',in:'Kanca iniyor',kaldir:'Yük kaldırılıyor',don:'Yük taşınıyor',indir:'Yük yerine iniyor',bit:'Kanca kaldırılıyor'}[this.o.f]||'';if(!v.on)return'';const p=this.yuk(v);if(p)return`Kancada ${Sirket.tonY(p.kg/1000)} · uzaklık ${c.R.toFixed(1).replace('.',',')} m, bu yükle en çok ${(VB.MO/(p.kg/1000)).toFixed(0)} m`;if(!h||h.al)return'';return h.ne=='uzak'?'Tırı vincin yanındaki turuncu şeride çek: vinç dorseye uzanamıyor':h.ne=='yakin'?'Dorse vince çok yakın, biraz uzaklaştır':''},
  basla(v,o){this.o={v,t:0,...o};Snd.click()},
  birak(m){const o=this.o;if(!o)return;this.o=null;const c=o.v.vn;c.is=c.ib=c.ie=c.ii=0;if(m)G.msg(m,m.startsWith('Olmadı')?'kotu':'iyi')},
  // kumanda: elle dokununca otomatik iş durur
  oto(v,dt){const c=v.vn;let o=this.o;if((this.hT-=dt)<0){this.hT=.35;this.bak(v)}if(o&&(o.v!=v||!v.on)){this.birak();o=null}
    if(!o)return;if(c.el>.25){c.el=0;this.birak('Kumanda sende');return}
    o.t+=dt;const p=o.p;if(o.t>150||!G.pallets.includes(p)){this.birak('Olmadı, tekrar dene');return}c.is=c.ib=c.ie=c.ii=0;
    const g0=v.pos.y,git=(x,z,yv=1)=>{const dx=x-v.pos.x,dz=z-v.pos.z,R=Math.hypot(dx,dz),A=wrapA(Math.atan2(dx,dz)-this.yon(v)),[a,e]=this.ik(R,VB.UST);const s=A-c.slew,da=clamp(a,.1,1.34)-c.boom,de=clamp(e,0,1)-c.ext;if(yv){c.is=clamp(s*3.2,-1,1);c.ib=clamp(da*9,-1,1);c.ie=clamp(de*10,-1,1)}return Math.hypot(c.tip.x-x,c.tip.z-z)},
      yuk=Y=>{const e=c.H.y-Y;c.ii=clamp(e*1.6,-1,1);return Math.abs(e)};
    const sal=Math.hypot(c.sx,c.sz)+Math.hypot(c.wx,c.wz)*.6;
    if(o.f=='kanca'){const Y=Math.max(p.pos.y+p.ag.ask+.7,g0+6.3),e=yuk(Y),d=git(p.pos.x,p.pos.z);if(e<.6&&d<.12&&sal<.12)o.f='in'}
    else if(o.f=='in'){git(p.pos.x,p.pos.z);if(yuk(p.pos.y+p.ag.ask)<.05){if(!this.bagla(v,p)){this.birak();return}o.f='kaldir';o.b=.7;Ag.gT=0}}
    else if(o.f=='kaldir'){if((o.b=(o.b||0)-dt)>0)return;const Y=g0+this.tasi(v,p)+p.ag.ask;if(yuk(Y)<.12||c.H.y>Y)o.f='don'}
    else if(o.f=='don'){yuk(g0+this.tasi(v,p)+p.ag.ask);const H=this.hedef(v,o);if(!H){this.birak('Olmadı: dorse yerinden oynadı');return}const d=git(H.x,H.z);let e=wrapA(H.a-p.a);if(Math.abs(e)>PI/2)e=wrapA(e+PI);if(d<.07&&sal<.09&&Math.abs(e)<.04)o.f='indir'}
    else if(o.f=='indir'){const H=this.hedef(v,o);if(H)git(H.x,H.z);if(c.otur){c.is=c.ib=c.ie=0;if((o.b=(o.b||0)+dt)>.6){if(this.coz(v)){o.f='bit';o.h=c.H.y+1.6;Ag.gT=0}else{this.birak();return}}}else{o.b=0;const k=p.pos.y-(c.zm?.y??p.pos.y);c.ii=clamp(.14+k*.55,.1,1)}}
    else if(o.f=='bit'){if(yuk(o.h)<.1){const n=o.k;this.o=null;c.ii=0;G.msg(n=='yukle'?'Yük dorseye oturdu':'Yük yere indi','iyi')}}},
  // taşıma yüksekliği: çekicinin kabininin ve dorsedeki öbür yükün üstünden
  tasi(v,p){let h=4.3;for(const u of G.pallets)if(u!=p&&u.ag&&u.st!='vinc'&&Math.hypot(u.pos.x-v.pos.x,u.pos.z-v.pos.z)<16)h=Math.max(h,u.pos.y+u.H-v.pos.y+.45);return Math.min(h,VB.UST-p.ag.ask-1.6)},
  hedef(v,o){if(o.k=='indir')return o.D;const D=o.D,d=D.d;if(!Vehs.includes(d)||d.v.length()>.5)return null;const w=d.toW(_vn1.set(0,d.d.deck.y,D.z),_vn1),f=d.fwd;return{x:w.x,z:w.z,a:Math.atan2(f.x,f.z)}},
  // --- görüntü
  ciz(v){const c=v.vn,n=v.n,D=v.root.position.distanceToSquared(Main.cam.position),g=v.root.visible=D<(G.q=='dusuk'?300:480)**2;c.g.visible=g;if(!g)return;
    n.exc_house.rotation.y=c.slew;n.vinc_b1.rotation.x=-c.boom;n.vinc_b2.position.z=n.vinc_b3.position.z=.35+6.2*c.ext;const s=Math.sin(c.boom),k=Math.cos(c.boom),Y=VB.py+2.70*s-.46*k,Z=VB.pz+2.70*k+.46*s;Exc.yon(c.sg,.30,.35,Y,Z);Exc.yon(c.sm,Y,Z,.30,.35);
    const H=c.H,A=this.yon(v)+c.slew,cs=Math.cos(A),sn=Math.sin(A);c.kn.position.copy(H);const p=this.yuk(v);c.kn.rotation.y=p?p.a:A;c.hl.forEach((q,i)=>{const e=(i?-1:1)*.09,x=e*cs,z=-e*sn;AgirYuk.uzat(q,_vn1.set(H.x+x,H.y+1.0,H.z+z),_vn2.set(c.tip.x+x,c.tip.y,c.tip.z+z),.014)});
    const va=!!p,B=p?.ag;for(const q of c.sp)q.visible=va;for(const q of[...c.zc,...c.cr])q.visible=va&&!!B.cer;if(!va)return;const a=p.a,S=Math.sin(a),C=Math.cos(a),W=(o,x,y,z)=>o.set(p.pos.x+x*C+z*S,p.pos.y+y,p.pos.z-x*S+z*C),[kx,ky,kz]=B.k,U=B.cer||ky;
    [[1,1],[1,-1],[-1,1],[-1,-1]].forEach(([x,z],i)=>{AgirYuk.uzat(c.sp[i],W(_vn1,kx*x,U,kz*z),_vn2.set(H.x,H.y,H.z),.017);if(B.cer)AgirYuk.uzat(c.zc[i],W(_vn1,kx*x,ky,kz*z),W(_vn2,kx*x,U,kz*z),.017)});
    if(B.cer)[[1,0],[-1,0],[0,1],[0,-1]].forEach(([x,z],i)=>{const q=c.cr[i];W(q.position,kx*x,U,kz*z);q.rotation.y=a;x?q.scale.set(.11,.16,2*kz+.2):q.scale.set(2*kx,.14,.11)})},
  kare(v,dt){this.ciz(v);if(!v.root.visible)return;const c=v.vn;if(v.on&&Math.random()<dt*(5+Math.min(1,(Math.abs(c.vs)*3+Math.abs(c.vi)+Math.abs(c.vb)*5))*14)){const p=v.n.exc_house.localToWorld(_vn1.set(-.8,1.68,-1.62)),k=v.load;Particles.emit(0,p.x,p.y,p.z,rnd(.2),1.3+k*1.6,rnd(.2),.13,1.2+k*.6,[.14,.14,.145],.07+k*.14,.9,-.03,1.1)}},
  is_:v=>Math.min(1.2,Math.abs(v.vn.vs)*2.6+Math.abs(v.vn.vb)*5+Math.abs(v.vn.ve)*6+Math.abs(v.vn.vi)*.6),
  // --- görev adımları
  gorev(j,L,T,tr){const on=L.filter(p=>p.st=='deck').length,inz=L.filter(p=>p.st=='yer'&&this.icinde(j.to,p)).length;j.on=on;j.inz=inz;if(inz>=j.n&&!this.o){finishJob();return}
    const F=this.saha(j.from).serit,E=this.saha(j.to).serit,uz=(q,d)=>Math.hypot(tr.pos.x-q.x,tr.pos.z-q.z)<d,asi=L.some(p=>p.st=='vinc'),at=uz(E,34)||inz>0,yk=on>=j.n||at,A=AGY[j.t],ad=A.ad.toLowerCase();
    G.steps=[[uz(F,5)||on>0||yk||asi,'Tırla '+SITES[j.from].ad+': vincin yanındaki şeride çek'],[yk,`Vince bin, yükü kancayla dorseye koy: ${ad} (${on}/${j.n})`],[at||G.strapped,'Vinçten in, yükü zincirle bağla'],[at,'Yola çık, ağır ağır: '+SITES[j.to].ad],[uz(E,5)||inz>0||asi&&at,'Vincin yanındaki şeride çek'],[at&&!G.strapped,'Zincirleri çöz'],[inz>=j.n,`Vinçle yükü işaretli alana indir (${inz}/${j.n})`]];
    const s=G.steps.findIndex(q=>!q[0]);setZone(s==0?F:s==1?null:s==4?E:s>=5?this.saha(j.to).yuk:null);G.target=yk&&!at?E:at?E:F}
};
