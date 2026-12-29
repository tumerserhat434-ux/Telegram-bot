'use strict';
// ---- Nakliye şirketi: kuruluş, seviye, tonaj ve kazanç, sipariş üretimi ----
// JOBT: [nereden, nereye, yük, adet]
const UNVAN=['Çırak','Şoför','Yol eri','Usta şoför','Çamur ustası','Rampacı','Dağ kurdu','Ağır yükçü','Filo sahibi','Yol efsanesi'];
const SRENK=['#1557b0','#c4281f','#0b6b3a','#e07b12','#6b2a6e','#17191b','#0f8a8a','#a8791c'];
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
  // bu seviyede alınabilecek en ağır yük (ton)
  azami(n=this.sv()){return Math.min(25,8+(n-1)*2.5)},
  gereken(t){let n=1;while(this.azami(n)<t-.05&&n<50)n++;return n},
  gunNo:()=>Math.floor((Date.now()-new Date().getTimezoneOffset()*6e4)/864e5),
  hafta(){const g=this.gunNo(),r=[];for(let i=6;i>=0;i--)r.push(this.d.gun[g-i]||0);return r},
  logo(b=48,d=this.d){return`<svg viewBox="0 0 48 48" width="${b}" height="${b}" class="slogo" style="background:${d.renk}" fill="none" stroke="#fff" stroke-width="2.600" stroke-linejoin="round" stroke-linecap="round">${SLOGO[d.logo]}</svg>`},
  tonY:t=>(t<100?+t.toFixed(1):Math.round(t)).toLocaleString('tr-TR')+' ton',
  // tırın bu yükle rampadaki hali
  zor(o,k=Tir.aktif){if(!o.kg)return null;const r=o.ton/TIRLAR[k].cek;return r<.55?['Rahat çeker','iyi']:r<.95?['Çeker','iyi']:r<1.4?['Rampada zorlanır','orta']:['Rampada çok zorlanır','kotu']},
  teslim(r){const j=r.j,d=this.d,g=this.gunNo(),a=this.sv(),t=j.ton||j.n*1.05;let x=j.km*62+j.km*t*6+45;if(!r.late)x*=1.2;if(r.d<.05)x*=1.1;x=Math.round(x);this.xp+=x;d.kaz+=r.pay;d.ton=+(d.ton+t).toFixed(1);d.km=+(d.km+j.km).toFixed(1);d.gun[g]=(d.gun[g]||0)+r.pay;for(const k in d.gun)if(k<g-13)delete d.gun[k];d.son.unshift([j.from,j.to,j.t,+t.toFixed(1),r.pay]);d.son.length=Math.min(8,d.son.length);r.xp=x;const b=this.sv();if(b>a){r.sv=b;r.prim=0;for(let i=a+1;i<=b;i++)r.prim+=300+i*200;G.money+=r.prim}},
  ek(x,m){const a=this.sv();this.xp+=x;if(m)G.msg(m+' · +'+x+' puan','iyi');const b=this.sv();if(b>a){G.money+=300+b*200;setTimeout(()=>G.msg('Seviye '+b+': '+this.unvan(b)+'! '+UI.para(300+b*200)+' prim','iyi'),900)}}};
// --- siparişler: yakın, uzak, ağır ve seviye isteyen işler
function isKur([from,to,t,n],km,bos,ton){const b=YUK[t][1];let kg=0;if(b){n=ton>16?6:ton>9?Math.max(5,n):n;kg=Math.round(ton*1000/n/10)*10;ton=kg*n/1000}else ton=n*1.05;
  const pay=Math.round((km*1050+km*ton*165+Math.min(bos,4)*350+ton*130+n*(b?110:130)+250)/50)*50;return{from,to,t,n,km,bos,kg,ton,sv:b?Sirket.gereken(ton):1,pay,dur:Math.round((km+bos)*(330+ton*5)+n*(b?55:38)+420),st:'yukle',del:0,time:0}}
function makeOffers(){const r=rng(G.done*7919+31),T=Vehs[0],b=T?enYakin(T.pos.x,T.pos.z):'depo',mx=Sirket.azami();
  const J=JOBT.map((j,i)=>({j,km:yolKm(j[0],j[1]),bos:j[0]==b?0:yolKm(b,j[0]),r:r(),q:r()})),S=[],al=(f,k)=>{const o=J.filter(o=>!S.some(s=>s.j==o.j)&&(!k||k(o))).sort((a,b)=>f(a)-f(b))[0];if(o)S.push({...o});return S[S.length-1]};
  const agr=o=>YUK[o.j[2]][1]>=800;
  if(!G.done){for(const[i,t]of[[1,2.4],[7,3.6],[9,4.8]])S.push({...J[i],ton:t})}
  else{al(o=>o.bos+o.r*.8).ton=Math.min(mx,3+3*r());al(o=>o.bos*1.2+o.km*.5+o.r*2).ton=Math.min(mx,mx*(.45+.3*r()));al(o=>o.bos*1.3+o.r*3,agr).ton=mx*(.88+.12*r());al(o=>-o.km+o.bos*.8+o.r*3).ton=Math.min(mx,mx*(.4+.5*r()));al(o=>-o.km*.7+o.bos+o.r*4,agr).ton=mx*(.75+.25*r());if(mx<25)al(o=>o.bos+o.r*5-o.km*.3,agr).ton=Math.min(25,mx+2+3*r())}
  G.offers=S.map(o=>isKur(o.j,o.km,o.bos,o.ton||4)).sort((a,b)=>(a.sv>Sirket.sv())-(b.sv>Sirket.sv())||a.pay-b.pay)}
