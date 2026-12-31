'use strict';
// ---- Tır ve kamyon geliştirme: her araç kendi parçalarını taşır, takılan parça aracın üstünde görünür (assets/gelis.js; tools/gelis_parca.py) ----
// k: kademe fiyatları (Emektar için; pahalı araçta parça da pahalıdır), s: kademelerin ne yaptığı
const GLS={
  lastik:{ad:'Çamur lastiği',k:[2400,5200],s:['Derin dişli arazi lastiği: çamurda belirgin tutar','Geniş taban, en derin diş: balçıkta bile yürür']},
  motor:{ad:'Güçlü motor',k:[3200,6500,11500],s:['Büyük turbo ve dik egzoz: %16 güç','Çift egzoz, sert enjektör: %32 güç','Dövme piston, büyük soğutucu: %48 güç']},
  makas:{ad:'Makas ve şasi takviyesi',k:[2800,6200],s:['Kalın makas: %20 fazla yük taşır','Çift kat şasi: %40 fazla yük taşır']},
  depo:{ad:'Yedek yakıt deposu',k:[1600,3000],s:['Ek alüminyum depo','İkinci ek depo']},
  snorkel:{ad:'Şnorkel',k:[1900],s:['Motor havayı tavandan çeker: derin suda stop etmez, sudan daha rahat geçer']},
  vinc:{ad:'Güçlü vinç',k:[1500,3800],s:['Çelik koruma üstünde yeni tambur, 40 metre halat','12 tonluk vinç, 54 metre halat, daha hızlı sarar']},
  lamba:{ad:'Tepe lambası',k:[1100],s:['Tavanda beş projektör ve iki çakar: gece yolu iki kat uzağı gösterir']}
};
const Gelis={
  // kp -> yerler. on: [y, z] tampon yüzü; lam: [y, z, ölçek]; ar: [kabin arkası z, tavan y]; sn: şnorkel x; eg: [x, z, ölçek, üst y]; de: enine depo z (yoksa yalnız yan depo); db: yan depo z
  Y:{emektar:{on:[0,4.08],lam:[3.10,3.0,1],ar:[1.62,3.08],sn:.42,eg:[[.98,1.47,1,3.35],[-.55,1.47,1,3.35]],de:.90,db:.05},
    bozkir:{on:[.04,4.52],lam:[2.50,2.28,.86],ar:[1.77,2.5],sn:.36,eg:[[.86,1.60,1,2.95],[-.86,1.60,1,2.95]],de:1.0,db:.62},
    ayi:{on:[.27,5.37],lam:[3.05,2.86,.92],ar:[2.13,3.02],sn:.42,eg:[[1.0,1.89,1.3,3.3],[-1.0,1.89,1.3,3.3]],de:1.18,db:.35},
    dafar:{on:[0,3.52],lam:[3.03,2.36,.95],ar:[1.42,2.95],sn:.42,eg:[[.60,1.20,1.2,3.4],[-.60,1.20,1.2,3.4]],db:-.05},
    zilar:{on:[0,3.90],lam:[3.05,1.55,.85],ar:[.35,2.95],sn:.40,eg:[[.60,.18,1.2,3.5],[-.60,.18,1.2,3.5]],db:-.05},
    tatrak:{on:[0,3.75],lam:[3.48,2.35,.9],ar:[.88,3.28],sn:.42,eg:[[.75,.70,1.2,3.75],[-.75,.70,1.2,3.75]],db:-.05},
    karakurt:{on:[0,3.55],lam:[2.95,2.50,.85],ar:[.75,2.85],sn:.42,eg:[[.60,.28,1.2,3.5],[-.60,.28,1.2,3.5]],db:-.05},
    volgrad:{on:[0,3.82],lam:[3.66,1.90,.95],ar:[.88,3.58],sn:.42,eg:[[.90,.62,1.2,3.95],[-.90,.62,1.2,3.95]],db:-.05},
    riverland:{on:[0,4.34],lam:[2.90,2.0,.85],ar:[.45,3.05],sn:.40,eg:[[.95,.22,1.2,3.6],[-.95,.22,1.2,3.6]],db:-.05},
    maner:{on:[0,3.85],lam:[3.52,2.1,.95],ar:[.62,3.40],sn:.42,eg:[[.90,.42,1.2,3.85],[-.90,.42,1.2,3.85]],db:-.05},
    kuzey:{on:[0,4.30],lam:[3.68,1.95,.98],ar:[1.51,3.6],sn:.40,eg:[[1.0,1.31,1.3,3.95],[-1.0,1.31,1.3,3.95]],de:.62,db:.12},
    kral:{on:[-.04,5.66],lam:[2.74,2.92,.84],ar:[.93,3.13],sn:.40,eg:[[1.08,2.42,1.3,3.7],[-1.08,2.42,1.3,3.7]],db:-.05},
    karaca:{on:[0,4.06],lam:[3.08,2.95,1],ar:[1.62,3.06],sn:.36,eg:[[-.62,1.5,1.2,3.35],[.94,1.48,1,3.35]],db:.05},
    sarp:{on:[0,4.06],lam:[3.09,2.95,1],ar:[1.62,3.06],sn:.42,eg:[[.98,1.48,1,3.35],[-.55,1.48,1,3.35]],db:-.62},
    elmas:{on:[0,4.06],lam:[3.13,2.7,.98],ar:[1.62,3.08],sn:.36,eg:[[.95,1.5,1.3,3.6],[-.95,1.5,1.3,3.6]],db:.05}},
  L:{},_y:0,
  async yukle(){const D=window.GELISM;if(!D)return;window.GELISM=null;const b=atob(D.g),a=new Uint8Array(b.length);for(let i=0;i<b.length;i++)a[i]=b.charCodeAt(i);const tx=async(s,c,n)=>{const im=(await loadImg(s)).image;let src=im;if(n<im.width){src=document.createElement('canvas');src.width=src.height=n;src.getContext('2d').drawImage(im,0,0,n,n)}const t=new THREE.Texture(src);t.flipY=false;t.colorSpace=c?THREE.SRGBColorSpace:THREE.NoColorSpace;t.anisotropy=c?6:2;t.needsUpdate=true;return t},n=G.q=='dusuk'?1024:2048;
    const[g,c,o,nr]=await Promise.all([new THREE.GLTFLoader().parseAsync(a.buffer,''),tx(D.c,1,n),tx(D.o,0,n/2),tx(D.n,0,G.q=='yuksek'||G.q=='ultra'?2048:1024)]);const m=this.M={};for(const q of g.scene.children)m[q.name]=q.geometry;this.f=[c,o,nr];this.ref=D.ref;m.l_lam=Kapi.renkli(m.l_lam,[.80,.76,.66],.16,0,2);m.l_tep=Kapi.renkli(m.l_tep,[.78,.27,.01],.2,0,9);
    // aynı malzemedeki parçalar yerinde birleşir: araç başına tek çizim
    this.ata=q=>{const h=new THREE.BufferGeometry(),n=q.attributes.position.count;for(const[k,s]of[['position',3],['normal',3],['uv',2]]){const A=q.attributes[k],o=new Float32Array(n*s);for(let i=0;i<n;i++)for(let j=0;j<s;j++)o[i*s+j]=A.getComponent(i,j);h.setAttribute(k,new THREE.BufferAttribute(o,s))}h.setIndex(q.index);return h}},
  // --- kademeler
  kd(k,p){return this.L[k]?.[p]||0},
  // aracın taşıdığı kademeler: kendi araçlarında kayıt, ötekilerde aracın üstündeki kod
  of(v){return v.uzak||v.npc?v.gls||{}:this.L[v.kod]||{}},
  azami(k,p){return p=='depo'&&(kamyonMu(k)||!this.Y[ARAC[k].kp||k].de)?1:GLS[p].k.length},
  fiyat(k,p){const n=this.kd(k,p);return Math.round(GLS[p].k[n]*(1+ARAC[k].fiyat/55000)/50)*50},
  guc(k){return 1+.16*this.kd(k,'motor')},
  halat(k=(G.winch?.v||(G.veh?.d.kind=='truck'?G.veh:Vehs[0])).kod){return 26+14*this.kd(k,'vinc')},
  // çoğu yerde okunan sınırlar (taşıma, çekiş, hız, depo) takılı parçaya göre yeniden hesaplanır
  hesap(k){const T=ARAC[k],b=T.b0??={tas:T.tas,cek:T.cek,hiz:T.hiz,tank:T.tank,hac:T.hac},m=this.kd(k,'motor'),s=this.kd(k,'makas'),d=this.kd(k,'depo'),r=x=>Math.round(x*10)/10;T.cek=r(b.cek*(1+.17*m+.05*s));T.tas=r(b.tas*(1+.20*s+.06*m));T.hiz=Math.round(b.hiz*(1+.03*m));T.tank=b.tank+(d>0?(kamyonMu(k)||!this.Y[T.kp||k].de?240:300):0)+(d>1?240:0);if(b.hac)T.hac=Math.round(b.hac*(1+.08*s)*2)/2},
  uygula(){for(const k in ARAC)this.hesap(k);for(const v of Vehs)if(v.d.kind=='truck'&&v.kod&&v.type!='vinc'){const K=this.of(v);v.tyre=(K.lastik||0)*.75+(v.d.grip||0);v.boost=1+.16*(K.motor||0);v.snk=!!K.snorkel;if(!v.uzak&&!v.npc){const T=ARAC[v.kod];Object.assign(v.d,{tas:T.tas,hiz:T.hiz,tank:T.tank});if(v.bed&&T.hac){v.d.hac=T.hac;v.bed.cap=T.hac}v.fuel=Math.min(v.fuel,v.d.tank)}
      const y=this.Y[ARAC[v.kod].kp||v.kod];if(K.motor&&y&&!v._ex){v._ex=v.d.exh}if(y)v.d.exh=K.motor?y.eg.slice(0,K.motor>1?2:1).map(([x,z,s,h])=>[x,h+.05,z-.2]):v._ex&&v._exk==v.kod?v._ex:ARAC[v.kod].exh;v._exk=v.kod;v.d.vnc=K.vinc&&y?[0,y.on[0]+.66,y.on[1]+.24]:null}},
  al(v,p){const k=v.kod,n=this.kd(k,p);if(n>=this.azami(k,p))return false;const f=this.fiyat(k,p);if(G.money<f){G.msg('Paran yetmiyor','kotu');return false}G.money-=f;(this.L[k]??={})[p]=n+1;this.uygula();this.yenile(v);if(p=='depo')v.sleep=0;Snd.ratchet();setTimeout(()=>Snd.thump(.5),260);if(!G.job)makeOffers();Save.now();return true},
  // --- görünen parçalar. ek: Tir.giydir'in ekleyicisi (gövdeyle birlikte sökülür)
  // v: araç ya da vitrin kopyası, K: kademeler, lm: lamba malzemesi
  mat(v){const m=uberMat({foto:this.f});m.u.uRef.value=this.ref;m.u.uKz.value=1.2;for(const q of['uMud','uGY','uTm','uTz','uSu'])m.u[q]=v.fm.u[q];return m},
  tak(v,k,ek,K,lm=v.mat){this.sok(v);const y=this.Y[ARAC[k].kp||k];if(!this.M||!y)return;this.teker(v,K);const M=this.M,P=[],L=[],T=[],e=new THREE.Euler(),Q=new THREE.Quaternion(),km=kamyonMu(k),ko=(g,x,Y,z,o={})=>{Q.setFromEuler(e.set(0,o.a||0,0));P.push([M[g],new THREE.Matrix4().compose(V3(x,Y,z),Q,V3(o.s||1,o.h||o.s||1,o.s||1))])};
    if(K.vinc)ko('tmp',0,y.on[0],y.on[1]);
    if(K.lamba){const[Y,z,s]=y.lam;ko('lam',0,Y,z,{s});for(const g of['l_lam','l_tep']){const q=new THREE.Mesh(M[g],lm);q.position.set(0,Y,z);q.scale.setScalar(s);L.push(q)}for(let i=0;i<5;i++){const q=new THREE.Mesh(Tir.gd??=new THREE.CircleGeometry(1,20),Tir.lm||(Tir.lm=new THREE.MeshBasicMaterial({map:Tir.hale(),color:0xfff0d0,transparent:true,blending:THREE.AdditiveBlending,depthWrite:false,toneMapped:false})));q.position.set((-.62+i*.31)*s,Y+.175*s,z+.10);q.scale.setScalar(.24);q.visible=false;T.push(q);L.push(q)}}
    if(K.snorkel){const[z,Y]=y.ar,x=y.sn,z0=z-.155,b=km?1.42:1.36,h=Y+.10-b-.40;ko('snb',x,b,z0);ko('snp',x,b+.42,z0,{h});ko('snk',x,b+.42+h*.28,z0,{});ko('snk',x,b+.42+h*.80,z0,{});ko('snh',x,b+.42+h,z0)}
    if(K.motor)for(const[x,z,s,Y]of y.eg.slice(0,K.motor>1?2:1)){const b=Y>3.5?1.62:1.55,u=.42*s,h=Y-u-b;ko('egb',x,b,z,{s});ko('ega',x,b,z,{s,h:h+.04});ko('egk',x,b+.10*s,z,{s,h:Math.max(.6,(h-.18)/.79)});ko('egu',x,b+h,z,{s,a:x<0?-.5:.5})}
    if(K.depo){const yan=()=>ko('deb',-.58,.33,y.db,{a:PI});if(km||!y.de)yan();else{ko('dea',0,1.10,y.de);if(K.depo>1)yan()}}
    if(P.length){const m=v.gm??=this.mat(v),g=this.birles(P),q=new THREE.Mesh(g,m);q.castShadow=q.receiveShadow=true;L.push(q);v.gmG=g}
    for(const q of L)ek(q);v.gp=L;v.gpH=T},
  birles(P){const N=P.reduce((a,p)=>a+p[0].attributes.position.count,0),I=P.reduce((a,p)=>a+p[0].index.count,0),p=new Float32Array(N*3),n=new Float32Array(N*3),u=new Float32Array(N*2),ix=new Uint32Array(I),t=V3(),nm=new THREE.Matrix3();let b=0,k=0;for(const[g0,m]of P){const g=g0.userData.duz??=this.ata(g0),A=g.attributes,c=A.position.count;nm.getNormalMatrix(m);for(let i=0;i<c;i++){t.fromBufferAttribute(A.position,i).applyMatrix4(m);p.set([t.x,t.y,t.z],(b+i)*3);t.fromBufferAttribute(A.normal,i).applyMatrix3(nm).normalize();n.set([t.x,t.y,t.z],(b+i)*3);u[(b+i)*2]=A.uv.getX(i);u[(b+i)*2+1]=A.uv.getY(i)}const X=g.index;for(let i=0;i<X.count;i++)ix[k+i]=X.getX(i)+b;b+=c;k+=X.count}
    const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(p,3));g.setAttribute('normal',new THREE.BufferAttribute(n,3));g.setAttribute('uv',new THREE.BufferAttribute(u,2));g.setAttribute('uv1',new THREE.BufferAttribute(new Float32Array(N*2),2));g.setIndex(new THREE.BufferAttribute(ix,1));return g},
  // derin dişli lastik: aynı jant, yeni sırt
  teker(v,K){const n=K.lastik||0;for(const w of v.wh){const l=w.sp?.children[0];if(!l?.geometry||w.ltk==n&&w.ltS==w.sp)continue;if(!n&&!(w.ltk&&w.ltS==w.sp)){w.ltk=0;w.ltS=w.sp;continue}const T=w.stF>0||w.f?.includes?.('s')||w.tek?'tek':'cift',R=w.r/.52;l.geometry=n?Lastik.ag2(T,v.uzak):Lastik.ag(T,v.uzak);l.material=n?Lastik.mat2(v):Lastik.mat(v);l.scale.set(R*(n>1&&T=='tek'?1.16:n>1?1.04:1),R*(n>1?1.055:n?1.02:1),R*(n>1?1.055:n?1.02:1));w.ltk=n;w.ltS=w.sp}},
  sok(v){if(!v.gp)return;for(const q of v.gp){q.parent?.remove(q);const i=v.dis?.indexOf(q);if(i>=0)v.dis.splice(i,1)}v.gmG?.dispose();v.gp=v.gpH=v.gmG=null},
  yenile(v){if(!v.dis)return;this.tak(v,v.kod,q=>{v.root.add(q);v.dis.push(q);return q},this.of(v));Hasar.yeni?.(v)},
  // --- kare: lambalar, çakar ve derin suda motorun su yutması
  kare(dt){for(const v of Vehs){if(v.d.kind!='truck')continue;if(v.gpH){const ic=(v==G.veh||v==G.yolcu)&&G.cam=='ic',a=v.lights>1&&!ic;for(const q of v.gpH)q.visible=a;const L=v.mat.u.uL.value;L[9]=v.haz||v.bat||G.winch?.v==v&&!G.winch.el?(Math.sin(G.t*9+(v.id=='tir'?0:2))>.25?9:.4):0}
      if(v.uzak||v.npc||v.vn)continue;const s=v.water||0;if(!v.snk&&v.on&&s>.70){v.suT=(v.suT||0)+dt*(1+(s-.70)*4)*(v.thr>.3?1.4:1);if(v.suT>3.2){v.suT=0;Ariza.stop(v);v.dmg=Math.min(1,v.dmg+.03);G.msg('Motor su yuttu. Şnorkel takılı tır burada stop etmez','kotu')}else if(v==G.veh&&!(this._y>G.t)){this._y=G.t+8;G.msg('Su hava filtresine geliyor, geri çık ya da hızlı geç','kotu')}}else v.suT=Math.max(0,(v.suT||0)-dt*.5)}},
  // tepe lambası uzun farı güçlendirir
  far(v){return v.gpH&&v.lights>1&&this.of(v).lamba?1.9:1},
  // --- servis ekranı
  html(v){const k=v.kod;if(!ARAC[k])return'';return`<h3>Geliştirme · ${ARAC[k].ad}</h3>${Object.entries(GLS).map(([p,g])=>{const n=this.kd(k,p),a=this.azami(k,p),t=n>=a;return`<div class="glt"><i class="gkd">${Array.from({length:a},(_,i)=>`<u class="${i<n?'d':''}"></u>`).join('')}</i><div><b>${g.ad}</b><span>${g.s[Math.min(n,a-1)]}</span></div><button class="ana" data-u="${p}" ${t?'disabled':''}>${t?'Takılı':UI.para(this.fiyat(k,p))}</button></div>`}).join('')}<p class="acik">${ARAC[k].ad}: ${ARAC[k].tas} ton taşır, rampada ${ARAC[k].cek} ton çeker, ${ARAC[k].tank} L depo, ${Math.round(ARAC[k].bg*this.guc(k))} bg.</p>`},
  // --- kayıt; eski sürümün tek geliştirmesi eldeki bütün araçlara geçer
  kayit(){return this.L},
  yukle2(s,eski){this.L={yardim:{vinc:2,lamba:1,lastik:1,snorkel:1,motor:1}};if(s)for(const k in s)if(ARAC[k]&&k!='yardim'){const o=this.L[k]={};for(const p in GLS){const n=clamp(s[k]?.[p]|0,0,GLS[p].k.length);if(n)o[p]=n}}if(!s&&eski)for(const k of[...Object.keys(Tir.sahip),...Object.keys(Kamyon.sahip)])for(const p of['lastik','motor','vinc'])if(eski[p])(this.L[k]??={})[p]=1;for(const k in ARAC)this.hesap(k)},
  // çok oyuncu: kademeler tek sayıda (parça başına 2 bit)
  kod(k){let n=0;Object.keys(GLS).forEach((p,i)=>n|=(this.kd(k,p)&3)<<i*2);return n},
  coz(n){const o={};n=+n||0;Object.keys(GLS).forEach((p,i)=>{const q=n>>i*2&3;if(q)o[p]=Math.min(q,GLS[p].k.length)});return o}
};
