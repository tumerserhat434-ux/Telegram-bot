'use strict';
// ---- Nakliye şirketi: kuruluş, seviye, tonaj ve kazanç, sipariş üretimi ----
// JOBT: [nereden, nereye, yük, adet]
const UNVAN=['Çırak','Şoför','Yol eri','Usta şoför','Çamur ustası','Rampacı','Dağ kurdu','Ağır yükçü','Filo sahibi','Yol efsanesi'];
const SRENK=['#b35416','#8f231c','#34506b','#4c5f3a','#7a5c2b','#2b2d31','#3d6464','#5d3b4a'];
const SLOGO={teker:'<circle cx="24" cy="24" r="17"/><circle cx="24" cy="24" r="7"/><path d="M24 7v10M24 31v10M7 24h10M31 24h10M12 12l7 7M29 29l7 7M36 12l-7 7M19 29l-7 7"/>',dag:'<path d="M4 39 18 13l8 13 5-8 13 21z"/><path d="M13 23l5 4 5-5"/>',tir:'<path d="M4 13h23v20H4zM27 20h9l7 7v6H27z"/><circle cx="12" cy="35" r="4"/><circle cx="35" cy="35" r="4"/>',yildiz:'<path d="M24 5l5.600 12.200 13.400 1.500-10 9 2.800 13.300L24 34.300 12.200 41 15 27.700l-10-9 13.400-1.500z"/>',ok:'<path d="M6 12l15 12L6 36M23 12l15 12-15 12"/>',kalkan:'<path d="M24 5l16 5v13c0 10-7 16-16 20C15 39 8 33 8 23V10z"/><path d="M16 24l6 6 11-12"/>'};
const Sirket={d:null,xp:0,
  yeni:()=>({ad:'',renk:SRENK[0],logo:'teker',kaz:0,ton:0,km:0,agac:0,cik:0,gun:{},son:[]}),
  yukle(s,done){this.xp=s?.xp??(done|0)*240;const q=s?.sirket;if(q&&typeof q=='object'){this.d={...this.yeni(),...q};if(!SLOGO[this.d.logo])this.d.logo='teker';if(!/^#[0-9a-f]{6}$/i.test(this.d.renk))this.d.renk=SRENK[0];this.d.ad=this.temiz(this.d.ad)}else this.d=this.yeni()},
  temiz:s=>String(s||'').replace(/[<>&"'`\u0000-\u001f]/g,'').replace(/\s+/g,' ').trim().slice(0,22),
  // seviye eşiği: her seviye bir öncekinden biraz daha uzun sürer
  esik:n=>60*(n-1)*(n+2),
  sv(){let n=1;while(n<50&&this.xp>=this.esik(n+1))n++;return n},
  oran(){const n=this.sv(),a=this.esik(n);return(this.xp-a)/(this.esik(n+1)-a)},
  unvan(n=this.sv()){return UNVAN[Math.min(UNVAN.length-1,(n-1)/2|0)]},
  // tonajı tır belirler: bu yükü taşıyabilen en ucuz tır
  azami:(k=Tir.aktif)=>TIRLAR[k].tas,
  gereken(t){const K=Object.keys(TIRLAR);return K.find(k=>TIRLAR[k].tas>=t-.05)||K[K.length-1]},
  // kilit: null (alınabilir) | {k: gereken tır, var: garajda duruyor}
  kilit(o){if(!o.kg){if(o.n<=kasaSig(Kamyon.aktif,o.t)+.05)return null;const K=Object.keys(KAMYONLAR).filter(k=>kasaSig(k,o.t)>=o.n-.05),s=K.find(k=>Kamyon.sahip[k]);return{k:s||K[0]||'sarp',var:!!s,km:1}}if(o.ton<=this.azami()+.05)return null;const s=Object.keys(TIRLAR).find(k=>Tir.sahip[k]&&TIRLAR[k].tas>=o.ton-.05);return{k:s||this.gereken(o.ton),var:!!s}},
  // seviye primi: her seviye teslimat ücretine %3 ekler
  zam:n=>Math.min(45,(n-1)*3),
  gunNo:()=>Math.floor((Date.now()-new Date().getTimezoneOffset()*6e4)/864e5),
  hafta(){const g=this.gunNo(),r=[];for(let i=6;i>=0;i--)r.push(this.d.gun[g-i]||0);return r},
  logo(b=48,d=this.d){return`<svg viewBox="0 0 48 48" width="${b}" height="${b}" class="slogo" style="background:${d.renk}" fill="none" stroke="#fff" stroke-width="2.600" stroke-linejoin="round" stroke-linecap="round">${SLOGO[d.logo]}</svg>`},
  tonY:t=>(t<100?+t.toFixed(1):Math.round(t)).toLocaleString('tr-TR')+' ton',
  // tırın bu yükle rampadaki hali
  zor(o,k=o.kg?Tir.aktif:Kamyon.aktif){const r=o.ton/ARAC[k].cek;return r<.55?['Rahat çeker','iyi']:r<.95?['Çeker','iyi']:r<1.4?['Rampada zorlanır','orta']:['Rampada çok zorlanır','kotu']},
  teslim(r){const j=r.j,d=this.d,g=this.gunNo(),a=this.sv(),t=j.ton||j.n*1.05;let x=j.km*62+j.km*t*6+45;if(!r.late)x*=1.2;if(j.uz)x*=1.15;if(r.d<.05)x*=1.1;x=Math.round(x);this.xp+=x;d.kaz+=r.pay;d.ton=+(d.ton+t).toFixed(1);d.km=+(d.km+j.km).toFixed(1);d.gun[g]=(d.gun[g]||0)+r.pay;for(const k in d.gun)if(k<g-13)delete d.gun[k];d.son.unshift([j.from,j.to,j.t,+t.toFixed(1),r.pay]);d.son.length=Math.min(8,d.son.length);r.xp=x;const b=this.sv();if(b>a){r.sv=b;r.prim=0;for(let i=a+1;i<=b;i++)r.prim+=300+i*200;G.money+=r.prim}},
  ek(x,m){const a=this.sv();this.xp+=x;if(m)G.msg(m+' · +'+x+' puan','iyi');const b=this.sv();if(b>a){G.money+=300+b*200;setTimeout(()=>G.msg('Seviye '+b+': '+this.unvan(b)+'! '+UI.para(300+b*200)+' prim','iyi'),900)}}};
// --- siparişler: yakın işler, uzun yol seferleri ve ağır yükler (tırın taşıyamadığı kilitli görünür)
const UZUN=4.6;   // km: bundan uzunu uzun yol seferidir
function isKur([from,to,t,n],km,bos,ton){const b=YUK[t][1],uz=km>=UZUN?1:0;let kg=0;if(b){n=ton>16?6:ton>9?Math.max(5,n):n;kg=Math.round(ton*1000/n/10)*10;ton=kg*n/1000}else ton=n*yogun(t);
  const k=Math.min(km,3)+Math.max(0,km-3)*.45,pay=Math.round((k*1050+k*ton*165+Math.min(bos,4)*350+ton*130+n*(b?110:150)+250)*(uz?1.25:1)/50)*50;return{from,to,t,n,km,bos,kg,ton,uz,pay,dur:Math.round((km+bos)*(330+ton*5)+n*(b?55:38)+420),st:'yukle',del:0,time:0}}
function makeOffers(){const r=rng(G.done*7919+31),T=Vehs[0],b=T?enYakin(T.pos.x,T.pos.z):'depo',mx=Sirket.azami();
  const kur=L=>L.map(j=>({j,km:yolKm(j[0],j[1]),bos:j[0]==b?0:yolKm(b,j[0]),r:r()})),J=kur([...JOBT,...UZUNT]),S=[],ag=o=>YUK[o.j[2]][1]>0;
  // f: sıralama puanı (küçük iyi), ton: yük, k: koşul. Aynı güzergâh iki kez çıkmaz
  const al=(f,ton,k)=>{const o=J.filter(o=>!S.some(s=>s.j[0]==o.j[0]&&s.j[1]==o.j[1])&&(!k||k(o))).sort((a,b)=>f(a)-f(b))[0];if(o)S.push({...o,ton:Math.min(28,ton)})};
  if(!G.done){for(const[i,t]of[[1,2.4],[5,3.6],[7,4.8]])S.push({...J[i],ton:t})}
  else{al(o=>o.bos+o.r*.8,3+3*r());al(o=>o.bos*1.2+o.km*.5+o.r*2,mx*(.40+.2*r()));al(o=>o.bos*1.3+o.r*3,mx*(.62+.18*r()),ag);al(o=>o.bos+o.r*3,mx*(.88+.12*r()),ag);al(o=>o.bos*1.1+o.r*4,mx*(.25+.4*r()))}
  // uzun yol: üç sefer tırına göre, biri daha büyük tır ister
  const uz=o=>o.km>=UZUN&&ag(o);al(o=>o.bos*.7+o.r*5,mx*(.3+.2*r()),uz);al(o=>o.bos*.6+o.r*6,mx*(.5+.3*r()),uz);al(o=>-o.km*.5+o.bos*.5+o.r*5,mx*(.75+.25*r()),uz);
  // ağır yükler: bir üst tırlara göre
  for(const t of[15,18,20,24,28])if(t>mx)al(o=>o.bos*.5+o.r*7-(t>16?o.km*.4:0),t-(t>15?1.5*r():0),ag);
  if(mx>=28)al(o=>-o.km*.4+o.r*6,26+2*r(),ag);
  const TO=S.map(o=>isKur(o.j,o.km,o.bos,o.ton));AgirYuk.isler(TO,b,r);Ozel.isler(TO,b,r);
  // KAMYON görevleri: kamyonun olduğu yere göre, kasasını dolduracak kadar dökme yük
  const km=Kamyon.arac?.(),kb=km?enYakin(km.pos.x,km.pos.z):'depo',KJ=JOBK.map(j=>({j,km:yolKm(j[0],j[1]),bos:j[0]==kb?0:yolKm(kb,j[0]),r:r()})),KS=[],sg=t=>kasaSig(Kamyon.aktif,t);
  const ka=(f,n,k)=>{const o=KJ.filter(o=>!KS.some(s=>s.j[0]==o.j[0]&&(s.j[1]==o.j[1]||s.j[2]==o.j[2]&&KS.filter(q=>q.j[2]==o.j[2]).length>1))&&(!k||k(o))).sort((a,b)=>f(a)-f(b))[0];if(o)KS.push({...o,n:Math.max(4,Math.floor(n(o.j[2])))})};
  ka(o=>o.bos+o.km*.5+o.r*.6,t=>sg(t)*(G.done?.65:.5));ka(o=>o.bos+o.r*1.2,t=>sg(t)*.8);ka(o=>o.bos*1.2+o.r*2.5,t=>sg(t));ka(o=>o.bos*1.1+o.r*3.5,t=>sg(t)*.9);ka(o=>o.bos+o.r*4.5,t=>sg(t));ka(o=>o.bos*.8+o.r*5,t=>sg(t)*.75);
  ka(o=>o.bos*.6+o.r*5,t=>sg(t),o=>o.km>=UZUN);ka(o=>-o.km*.4+o.bos*.5+o.r*4,t=>sg(t)*.9,o=>o.km>=UZUN);ka(o=>o.bos*.5+o.r*6,t=>sg(t));
  // büyük kasa isteyenler: bir üst kamyonlara göre
  for(const k in KAMYONLAR)if(KAMYONLAR[k].hac>KAMYONLAR[Kamyon.aktif].hac+1&&KS.length<13)ka(o=>o.bos*.5+o.r*7,t=>kasaSig(k,t),o=>kasaSig(k,o.j[2])>=sg(o.j[2])+1);
  const KO=KS.map(o=>isKur([o.j[0],o.j[1],o.j[2],o.n],o.km,o.bos,0));
  {const H=[];Hikaye.teklif(H);G.offers=[...H,...Musteri.isle([...TO,...KO])]}G.offers.sort((a,b)=>!!b.hk-!!a.hk||!!Sirket.kilit(a)-!!Sirket.kilit(b)||(G.sonA=='kamyon'?!!a.kg-!!b.kg:!!b.kg-!!a.kg)||(G.done?a.bos+a.km-b.bos-b.km:0))}
