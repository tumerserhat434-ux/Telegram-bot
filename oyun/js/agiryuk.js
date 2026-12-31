'use strict';
// ---- Ağır yükler: araba kafesi, iş makineleri, tank, trafo, kiriş (assets/agir.js; tools/agir_yuk.py üretir) ----
// Vinçle yüklenir. w,l,h: yarım en, yarım boy, yükseklik; k: bağlama noktaları [x,y,z]; cer: kaldırma çerçevesinin yüksekliği (yoksa sapanlar doğrudan bağlanır);
// ask: kancanın yük tabanından yüksekliği; lz: dorsedeki yeri; zn: gergi zinciri [dorse kenarında z, yükte x,y,z]
const AGY={
  araba:{ad:'Araba kafesi',kg:5800,w:1.18,l:2.47,h:4.0,k:[1.1,2.40,2.38],cer:4.35,ask:5.75,lz:0,zn:[[2.2,1.1,.5,1.5]]},
  silindir:{ad:'Yol silindiri',kg:12500,w:1.18,l:2.76,h:2.8,k:[1.20,.72,1.30],cer:3.15,ask:4.55,lz:.1,zn:[[2.9,1.05,.75,2.2],[1.6,.55,.85,.4]]},
  dozer:{ad:'Dozer',kg:18000,w:1.5,l:2.36,h:2.78,k:[1.16,.62,1.15],cer:3.15,ask:4.55,lz:.1,zn:[[2.6,1.0,.55,1.2]]},
  eks:{ad:'Ekskavatör',kg:22000,w:1.46,l:4.2,h:4.1,k:[1.50,.50,1.35],cer:4.45,ask:5.85,lz:-.2,zn:[[3.6,1.1,.6,2.6],[1.0,1.1,.6,0]]},
  tank:{ad:'Yakıt tankı',kg:16500,w:1.2,l:5.1,h:2.9,k:[.62,2.56,3.2],ask:5.3,lz:0,zn:[[4.2,1.0,.28,3.2],[2.2,1.0,.28,3.0]]},
  trafo:{ad:'Trafo',kg:26000,w:1.15,l:2.2,h:3.35,k:[.66,2.44,1.45],cer:3.7,ask:5.05,lz:0,zn:[[2.9,.66,2.3,1.5],[1.2,.66,2.3,.9]]},
  kiris:{ad:'Beton kiriş',kg:20500,w:.95,l:5.05,h:1.8,k:[.5,1.76,3.6],ask:4.9,lz:0,zn:[[4.4,.75,1.3,3.9],[1.8,.75,1.3,1.3]]}
};
const AGYUK=Object.fromEntries(Object.entries(AGY).map(([k,a])=>[k,[a.ad,a.kg]]));
// ağır yük işleri: iki ucunda da vinç olan sahalar arasında [nereden, nereye, yük, adet]
Object.assign(YUK,AGYUK);
const JOBA=[['liman','sehir','araba',2],['liman','lojistik','araba',2],['lojistik','sehir','araba',2],['gumruk','sehir','araba',2],['lojistik','depo','araba',2],['liman','petrol','araba',1],['depo','sehir','araba',1],['gumruk','santiye','araba',1],['depo','sanayi','araba',2],
  ['depo','santiye','silindir',1],['sanayi','santiye','silindir',1],['santiye','cimento','silindir',1],['santiye','sehir','silindir',1],['gumruk','maden','silindir',1],['lojistik','petrol','silindir',1],
  ['depo','maden','dozer',1],['santiye','maden','dozer',1],['maden','altin','dozer',1],['liman','altin','dozer',1],['sanayi','enerji','dozer',1],['gumruk','santiye','dozer',1],['cimento','santiye','dozer',1],
  ['depo','santiye','eks',1],['santiye','enerji','eks',1],['liman','maden','eks',1],['maden','altin','eks',1],['gumruk','sanayi','eks',1],['sanayi','sehir','eks',1],
  ['sanayi','petrol','tank',1],['petrol','lojistik','tank',1],['petrol','liman','tank',1],['depo','petrol','tank',1],['depo','cimento','tank',1],['sanayi','depo','tank',1],['petrol','maden','tank',1],
  ['sanayi','enerji','trafo',1],['liman','enerji','trafo',1],['gumruk','enerji','trafo',1],['depo','santiye','trafo',1],['enerji','sehir','trafo',1],
  ['cimento','santiye','kiris',1],['cimento','sehir','kiris',1],['cimento','depo','kiris',1],['sanayi','santiye','kiris',1],['cimento','liman','kiris',1],['santiye','enerji','kiris',1]];
const _gy1=V3(),_gy2=V3();
const AgirYuk={RENK:['#8f1f1a','#d8d5cc','#23405f','#4c5a3c','#b9862b','#1f2326','#7d8890','#5f2f22'],
  async yukle(){const D=window.AGR;window.AGR=null;const b=atob(D.g),a=new Uint8Array(b.length);for(let i=0;i<b.length;i++)a[i]=b.charCodeAt(i);const n=G.q=='dusuk'?1024:2048;
    const[g,c,o,nr]=await Promise.all([new THREE.GLTFLoader().parseAsync(a.buffer,''),Vinc.dok(D.c,1,n),Vinc.dok(D.o,0,n/2),Vinc.dok(D.n,0,n)]);const m=this.m={};for(const q of g.scene.children)m[q.name]=q.geometry;this.foto=[c,o,nr];this.ref=D.ref;
    this.zc=new THREE.MeshStandardMaterial({color:0x2e3133,roughness:.55,metalness:.7});this.zg=new THREE.CylinderGeometry(.021,.021,1,6).translate(0,.5,0)},
  mat(r){const M=uberMat({foto:this.foto,paint:r});M.u.uRef.value=this.ref;M.u.uPK.value=1;M.u.uMud.value=.16;return M},
  // yükün görüntüsü: köken tabanın ortası
  kur(p){const t=p.t,A=p.ag,g=p.m=new THREE.Group(),i=G.pallets.length+(G.done||0);p.mt=[];const mt=r=>{const M=this.mat(r);p.mt.push(M);return M},ek=(n,M,y=0,z=0,d=0,u=g)=>{const q=new THREE.Mesh(this.m[n],M);q.position.set(0,y,z);q.rotation.y=d;q.castShadow=q.receiveShadow=true;u.add(q);return q};
    if(t=='araba'){const R=this.RENK,n=R.length;ek('kafes',mt(R[0]));ek(i%2?'suv':'pik',mt(R[(i*3+1)%n]),.23,.02,0);ek(i%2?'pik':'suv',mt(R[(i*5+4)%n]),2.19,-.02,PI)}
    else if(t=='eks')this.eks(p,g,mt);else ek(t,mt(t=='trafo'?'#4d5f54':'#d0d0c8'));
    // gergi zincirleri: dorsenin kenarından yüke
    const s=p.s=new THREE.Group();for(const[z0,x1,y1,z1]of A.zn)for(const a of[1,-1])for(const b of[1,-1]){const q=new THREE.Mesh(this.zg,this.zc);this.uzat(q,_gy1.set(a*1.22,-.06,b*z0),_gy2.set(a*x1,y1,b*z1));s.add(q)}s.visible=false;g.add(s)},
  uzat(q,a,b,r=1){const d=_v4.subVectors(b,a),L=d.length()||1;q.position.copy(a);q.scale.set(r,L,r);q.quaternion.setFromUnitVectors(_v3.set(0,1,0),d.divideScalar(L))},
  // oyundaki ekskavatörün aynısı, bomu katlanmış
  eks(p,g,mt){const N=n=>{const o=new THREE.Mesh();o.name=n;return o},n={},R=new THREE.Group();for(const k of['exc_body','exc_house','exc_boom','exc_stick','exc_bucket'])n[k]=N(k);R.add(n.exc_body);n.exc_body.add(n.exc_house);n.exc_house.add(n.exc_boom);n.exc_boom.add(n.exc_stick);n.exc_stick.add(n.exc_bucket);
    const gl=n.exc_glass=N('exc_glass');gl.material=MATS.glass;const lm=uberMat({paint:'#d9820f'});p.mt.push(lm);const v={root:R,pos:Main.cam.position,n,d:{paint:'#d9820f'},mat:lm,wh:[{om:0,r:1},{om:0,r:1}],b:{slew:0,boom:-.36,stick:2.28,buck:.95}};Exc.kur(v);p.mt.push(v.dm);
    n.exc_boom.rotation.x=v.b.boom;n.exc_stick.rotation.x=v.b.stick;n.exc_bucket.rotation.x=v.b.buck;R.position.copy(Main.cam.position);Exc.kare(v,0);R.visible=true;R.position.set(0,0,-1.45);g.add(R)},
  sil(p){for(const m of p.mt||[])m.dispose();this.col(p,0)},
  // yerdeki yük engeldir: araç ve insan içinden geçemez
  col(p,v){if(p.cl){for(const L of Col.cells.values()){const i=L.indexOf(p.cl);if(i>=0)L.splice(i,1)}p.cl=null}if(v)p.cl=Col.add({x:p.pos.x,z:p.pos.z,s:Math.sin(p.a),c:Math.cos(p.a),hw:p.ag.w,hl:p.ag.l,y1:p.pos.y+p.H})},
  kare(p){const y=p.st=='yer';if(y?!p.cl||Math.hypot(p.cl.x-p.pos.x,p.cl.z-p.pos.z)>.06:p.cl)this.col(p,y);const g=p.st=='yer'?p.pos.y:p.pos.y-1.3;for(const m of p.mt)if(m.u)m.u.uGY.value=g;p.m.visible=p.pos.distanceToSquared(Main.cam.position)<(G.q=='dusuk'?260:430)**2},
  // --- siparişler
  isler(TO,b,r){const L=JOBA.map(j=>({j,km:yolKm(j[0],j[1]),bos:j[0]==b?0:yolKm(b,j[0]),r:r()})),S=[],tn=o=>AGY[o.j[2]].kg*o.j[3]/1000,al=(f,k)=>{const o=L.filter(o=>!S.includes(o)&&S.filter(q=>q.j[2]==o.j[2]).length<2&&!S.some(q=>q.j[0]==o.j[0]&&q.j[1]==o.j[1])&&(!k||k(o))).sort((a,b)=>f(a)-f(b))[0];if(o)S.push(o)},mx=Sirket.azami();
    al(o=>o.bos+o.r*1.5,o=>tn(o)<=mx+.1);al(o=>o.bos+o.r*1.5,o=>o.j[2]=='araba');al(o=>o.bos+o.r*3,o=>['silindir','dozer','eks'].includes(o.j[2]));al(o=>o.bos+o.r*4,o=>['dozer','eks'].includes(o.j[2]));al(o=>o.bos+o.r*4,o=>o.j[2]=='tank');al(o=>o.bos+o.r*5,o=>o.j[2]=='kiris'||o.j[2]=='trafo');al(o=>o.bos*.6+o.r*6);
    for(const o of S){const q=isKur([o.j[0],o.j[1],o.j[2],o.j[3]],o.km,o.bos,tn(o));q.n=o.j[3];q.kg=AGY[o.j[2]].kg;q.ton=tn(o);q.agir=1;q.pay=Math.round(q.pay*1.3/50)*50;q.dur=Math.round((q.km+q.bos)*(420+q.ton*9)+q.n*150+540);TO.push(q)}},
  // --- tırın gücünü aşan yük
  // q: yük / tırın taşıma sınırı. Sınıra kadar yorulur, aşınca çekişi hızla düşer
  oran:(v,ton)=>(ton??(v.trailer?.cargoM||0)/1000)/(v.d.tas||20),
  // rampada beklenen hız (km/s): çekiş gücü / ağırlık
  rampa(k,ton,eg=.12){const T=TIRLAR[k],M=T.m/1000+5.2+ton,q=ton/T.tas,P=T.bg*.7457*.8*(1+.18*G.upg.motor)*this.guc(q);return Math.min(T.hiz*.8,P/(M*9.81*(eg+.02))*3.6)},
  guc:q=>q<=.8?1:q<=1?1-(q-.8)*.6:Math.max(.2,.88-(q-1)*.62),
  // güçlü tırların çeker dingilleri ağır yükte daha iyi basar; sınır aşılınca bu üstünlük biter
  tut(v){const T=TIRLAR[v.kod],t=(v.trailer?.cargoM||0)/1000;return v.type=='tir'&&T&&t>6?1+clamp((T.tas-12)/16)*.7*clamp((t-6)/9)*clamp((1.25-t/T.tas)/.25):1},
  // onay sorusu: yük tırın sınırını aşıyor ya da rampada çok zorlanacak
  sor(o){return!!Sirket.kilit(o)||!!(o.agir&&this.rampa(Tir.aktif,o.ton)<9)},
  onay(i){const o=G.offers[i],kl=Sirket.kilit(o),km=!o.kg,T=km?KAMYONLAR[Kamyon.aktif]:TIRLAR[Tir.aktif],B=kl&&(km?KAMYONLAR:TIRLAR)[kl.k],r=km?0:this.rampa(Tir.aktif,o.ton),v=km?Kamyon.arac():Vehs[0],q=o.ton/T.tas,dz=km?0:Math.round(azamiHiz(v,o.ton)),bit=!km&&r<3.5;
    UI.pn='onay';const p=UI.open(`<header><h2>Emin misiniz?</h2><button class="kapat" aria-label="Kapat">✕</button></header><div class="ony"><p class="oB">Bu görevi almak istediğinize emin misiniz?</p>
      <p>${km?`Yük ${o.n} m³, ${T.ad} tek seferde ${Math.floor(kasaSig(Kamyon.aktif,o.t))} m³ alır. İşi birkaç seferde bitirirsiniz.`:`${YUK[o.t][0]}${o.n>1?' ('+o.n+' adet)':''} toplam <b>${Sirket.tonY(o.ton)}</b>. ${T.ad} en çok <b>${T.tas} ton</b> için yapıldı.`}</p>
      ${km?'':`<dl><dt>Düz yolda</dt><dd>en çok ${dz} km/s</dd><dt>Dik rampada</dt><dd class="${bit?'kotu':r<9?'orta':''}">${bit?'yürümeyebilir':'yaklaşık '+Math.max(3,Math.round(r))+' km/s'}</dd><dt>Ağırlık</dt><dd class="${q>1.5?'kotu':q>1?'orta':''}">%${Math.round(q*100)} (sınır %100)</dd></dl>`}
      <p class="oT">${B?`Daha güçlü, yeni bir ${km?'kamyon':'tır'} tercih edilir: <b>${B.ad}</b>, ${km?B.hac+' m³':B.tas+' ton'}${kl.var?' (garajında duruyor)':''}.`:'Yük tırının sınırına yakın. Düşük vites, 4x4 ve sabır gerekir.'}</p>
      <div class="oD"><button class="ana" id="onE">Evet, görevi al</button>${B?`<button class="mavi" id="onG">${kl.var?km?'Kamyonu seç':'Tırı seç':km?'Kamyona bak':'Tıra bak'}</button>`:''}<button id="onV">Vazgeç</button></div></div>`);
    p.querySelector('#onE').onclick=()=>{UI.close();acceptJob(o);if(Menu.ac)Menu.ust()};p.querySelector('#onV').onclick=()=>{UI.close();UI.phone()};const g=p.querySelector('#onG');if(g)g.onclick=()=>{UI.close();UI.galeri(kl.k)}}
};
