'use strict';
// ---- Tır bakımı: yağ, su, fren, lastik, motor ve kaporta kullandıkça eskir, çarptıkça bozulur; tamirciler ve akaryakıt ----
const BETON=[];   // ot bitmeyen beton zeminler: {x,z,a,t: 0 yıkama 1 tamirci}
const SRV=[];   // hizmet noktaları: {tip:'tamir'|'yakit'|'yikama'|'lastik', s, x, z, a}
const BKM={yag:['Motor yağı','Azalınca motor ısınır, aşınır',900],su:['Radyatör suyu','Bitince motor hararet yapar',220],fren:['Fren balatası','İncelince geç durursun',1500],lastik:['Lastikler','Dişi bitince çamurda kayar',2600],motor:['Motor','Yıprandıkça güçten düşer',3800],kap:['Kaporta ve şasi','Çarptıkça ezilir',3000]};
const TIPAD={tamir:'Tır tamircisi',yakit:'Akaryakıt',yikama:'Yıkama',lastik:'Lastikçi'};
const TAMIRCI={depo:[49,16,3.927],kasaba:[33,-39,5.498],sanayi:[8,-55,5.89],maden:[-36,12,1.963],gumruk:[37,40,3.927],sehir:[56,-4,4.712],liman:[46,1,4.712],yayla:[-37,20,1.963],lojistik:[58,-17,5.105],petrol:[-38,37,2.749]},
  POMPA={gumruk:[55,-23,5.105],sehir:[-52,53,2.356],kasaba:[-69,6,1.571],maden:[-21,-54,.393],ciftlik:[-54,21,1.963],enerji:[-54,-21,1.178],liman:[43,-41,5.498],koy:[-45,-45,.785],depo:[28,-18,1.571],sanayi:[-25,20,1.571],lojistik:[-38,-34,1.571]};
// binalar, pompalar ve hizmet noktaları; saha kenarı süslerinden önce çağrılır
function servisler(st){const yer=(s,x,z,a,u,v)=>{const S=SITES[s],c=Math.cos(a),k=Math.sin(a);return[x+u*c+v*k,z-u*k+v*c,S]},ek=(tip,s,x,z,a)=>SRV.push({tip,s,x:SITES[s].x+x,z:SITES[s].z+z,a});
  for(const s in TAMIRCI){const[x,z,a]=TAMIRCI[s],L=(u,v)=>yer(s,x,z,a,u,v).slice(0,2);st('tamirci',s,x,z,a,{b:TAMIR_DUVAR});st('tamir_tabela',s,...L(-10.4,6.2),a,{r:.6});st('varil1',s,...L(9.6,3.2),1,{r:.32});st('varil1',s,...L(9.9,2.4),2,{r:.32});ek('tamir',s,...L(-2.4,9.6),a);const b=L(0,3);BETON.push({x:SITES[s].x+b[0],z:SITES[s].z+b[1],a,t:1})}
  for(const s in POMPA){const[x,z,a]=POMPA[s],L=(u,v)=>yer(s,x,z,a,u,v).slice(0,2);Pompa.koy(s,x,z,a);ek('yakit',s,...L(0,2.9),a)}
  Teker.dukkanlar();
  for(const q of YIKA){SRV.push({tip:'yikama',s:q.s,x:q.x,z:q.z,a:q.a});BETON.push({x:q.x,z:q.z,a:q.a,t:0})}}
const TAMIR_DUVAR=[[0,-4.9,8.6,.3],[-8.4,0,.3,5],[5.9,0,2.7,5],[-8.3,4.8,.3,.3],[-2.5,4.8,.3,.3],[-3.45,-2.4,.4,.5],[-7.35,-2.4,.4,.5],[-3.45,1.6,.4,.5],[-7.35,1.6,.4,.5]];
const Bakim={d:{},bidon:2,s:null,
  anah:v=>v.type=='tir'?v.kod||'emektar':v.type=='kamyon'?v.kod||'k_emektar':v.type,
  al(k){return this.d[k]??={yag:1,su:1,fren:1,lastik:1,motor:1,kap:1,isi:.35}},
  of(v){return this.al(this.anah(v))},
  yukle(s){if(s?.d?.kamyon&&!s.d.k_emektar)s.d.k_emektar=s.d.kamyon;for(const k in s?.d||{})if(ARAC[k]){const o=this.al(k);for(const q in BKM)if(Number.isFinite(s.d[k][q]))o[q]=clamp(s.d[k][q])}if(Number.isFinite(s?.b))this.bidon=clamp(s.b|0,0,2)},
  kayit(){const d={};for(const k in this.d){d[k]={};for(const q in BKM)d[k][q]=+this.d[k][q].toFixed(3)}return{d,b:this.bidon}},
  // tamir yüzdesi: 0 = yeni gibi, 100 = dökülüyor
  yuzde(v){const o=this.of(v);return Math.round(100*clamp((1-o.yag)*.14+(1-o.su)*.08+(1-o.fren)*.16+(1-o.lastik)*.16+(1-o.motor)*.24+(1-o.kap)*.34))},
  sinif:v=>.8+(ARAC[v.kod]?.lk||1)*.14,
  // hiç yolda bırakmaz: en kötü durumda bile gücün dörtte üçü kalır
  guc(v){const o=this.of(v);return Math.max(.72,1-.2*Math.pow(1-o.motor,1.5)-.08*sstep(.3,0,o.yag)-.14*sstep(.95,1.1,o.isi))},
  kare(dt){for(const v of Vehs)if(v.d.kind=='truck'&&!v.uzak&&!v.kisi){const k=this.anah(v),o=this.al(k);if(v.bkK!=k){v.bkK=k;v.dmg=1-o.kap;v.bkD=v.dmg}
      // çarpma: kaporta + rastgele parça
      const c=v.dmg-v.bkD;if(c>.004){o.motor=clamp(o.motor-c*.45);o.fren=clamp(o.fren-c*.2);if(c>.03)o.su=clamp(o.su-c*1.3)}v.bkD=v.dmg;o.kap=1-v.dmg;
      const sp=Math.abs(v.speed),km=sp*dt/1000,yk=clamp((v.mass+(v.trailer?.mass||0))/42000,.3,1.5);
      if(v.on||sp>.3){const y=v.on?v.load:0;o.yag=clamp(o.yag-km*.011*(.6+yk)-dt*y*4.5e-5);o.su=clamp(o.su-km*.008-dt*y*3.5e-5*(o.isi>.9?6:1));o.motor=clamp(o.motor-km*.0028*(.5+yk)-dt*y*(o.yag<.2?6e-4:0)-dt*(o.isi>1?1.6e-3:0));
        o.fren=clamp(o.fren-v.brk*sp*dt*yk*9e-5);o.lastik=clamp(o.lastik-km*.0058*(.6+yk*.6)-dt*Math.min(3,v.avgSlip||0)*1.5e-4)}
      const h=v.on?.52+.2*v.load*yk+(1-o.su)*(.16+.42*v.load)+(o.yag<.25?.12:0):.2;o.isi=toward(o.isi,h,dt*(h>o.isi?.022:.03));
      v.guc=this.guc(v);v.bkF=.5+.5*Math.sqrt(o.fren);v.bkL=(1-o.lastik)*.55;
      if(v==G.veh){if(o.isi>.97&&v.on&&Math.random()<dt*14){const p=v.toW(_t1.set(rnd(.5),1.7,(v.d.on||3.1)+.1),_t1);Particles.emit(0,p.x,p.y,p.z,rnd(.4),1.2,rnd(.4),.35,1.6,[.86,.88,.9],.28,1.1,-.05,.8)}this.uyar(o,v)}}
    if(this.s)this.adim(dt)},
  // eşik altına ilk inişte bir kez söyle
  uyar(o,v){const U=o.u??={};const M={yag:['Motor yağı azaldı','Yağ bitmek üzere'],su:['Radyatör suyu azaldı','Su bitiyor, motor hararet yapacak'],fren:['Fren balataları inceldi','Frenler bitti sayılır'],lastik:['Lastik dişleri azaldı','Lastikler kabak'],motor:['Motor yorgun, güç düştü','Motor dökülüyor'],kap:['Tır epey ezildi','Tır hurdaya dönüyor']};
    for(const k in M){const l=o[k]<.12?2:o[k]<.32?1:0;if(l>(U[k]||0)&&G.t-(this.uT||-9)>4){this.uT=G.t;G.msg(M[k][l-1]+'. {hedef|Haritadan} tamirciye yol tarifi al','kotu');Snd.tone(520,390,.3,'square',.05);U[k]=l}else if(!l)U[k]=0}
    if(o.isi>.97&&G.t-(this.iT||-60)>25){this.iT=G.t;G.msg('Hararet! Dur, motoru dinlendir ya da su ekle','kotu')}
    if(v.fuel/v.d.tank<.15&&!U.yk){U.yk=1;G.msg('Yakıt azaldı','kotu')}else if(v.fuel/v.d.tank>.2)U.yk=0},
  fiyat(v,k,yer){const o=this.of(v),e=1-o[k];return e<.015?0:Math.max(20,Math.round(BKM[k][2]*e*this.sinif(v)*(yer=='mobil'?1.4:1)/10)*10)},
  toplam(v,yer){let t=0;for(const k in BKM)t+=this.fiyat(v,k,yer);return t},
  yap(v,L){const o=this.of(v);for(const k of L){o[k]=1;if(k=='kap'){v.dmg=v.bkD=0}}if(L.includes('su'))o.isi=Math.min(o.isi,.5);this.bidon=2;Save.now()},
  kart(v,yer){const o=this.of(v),t=this.toplam(v,yer),y=this.yuzde(v);return`<div class="tmr"><b class="${y>55?'kotu':y>25?'orta':''}">%${y}</b><div><strong>Tamir ihtiyacı</strong><p>${y<4?'Araç yeni gibi.':yer=='mobil'?'Gezici ekip nerede olursan ol gelir, %40 pahalıdır. Tamircide daha ucuz.':'Ustalar hazır, bakım birkaç saniye sürer.'}</p></div>${t?`<button class="ana" data-bk="*">Hepsini yap · ${UI.para(t)}</button>`:''}</div><div class="bkm">${Object.entries(BKM).map(([k,[a,b]])=>{const p=Math.round(o[k]*100),f=this.fiyat(v,k,yer);return`<div class="bks"><div><b>${a}</b><span>${b}</span></div><u class="${p<32?'kotu':p<60?'orta':''}"><i style="width:${p}%"></i></u><em>%${p}</em>${f?`<button data-bk="${k}">${UI.para(f)}</button>`:'<small>Tamam</small>'}</div>`}).join('')}${yer=='mobil'?(()=>{const p=Math.round(100*v.fuel/v.d.tank),l=this.mobL(v);return`<div class="bks"><div><b>Yakıt</b><span>Gezici ekip bidonla getirir, istasyonda daha ucuz</span></div><u class="${p<15?'kotu':p<35?'orta':''}"><i style="width:${p}%"></i></u><em>%${p}</em>${l>4?`<button data-ykt>${l} L · ${UI.para(this.mobF(l))}</button>`:'<small>Tamam</small>'}</div>`})():''}</div>`},
  // yolda kalana mobil yakıt: parası yetmeyene bile biraz getirir
  mobL:v=>Math.round(Math.min(60,v.d.tank-v.fuel)),mobF:l=>Math.min(Math.max(0,G.money),l*60),
  bagla(p,v,yer,yenile){const y=p.querySelector('[data-ykt]');if(y)y.onclick=()=>{const l=this.mobL(v);G.money-=this.mobF(l);v.fuel+=l;Snd.cash();Save.now();G.msg(l+' litre mazot depoya kondu','iyi');UI.close();yenile()};p.querySelectorAll('[data-bk]').forEach(b=>b.onclick=()=>{const k=b.dataset.bk,L=k=='*'?Object.keys(BKM).filter(q=>this.fiyat(v,q,yer)):[k],f=L.reduce((a,q)=>a+this.fiyat(v,q,yer),0);if(G.money<f){G.msg('Paran yetmiyor: '+UI.para(f)+' gerekiyor','kotu');return}G.money-=f;Snd.cash();if(yer=='tamirci'&&!Ag.oda&&!Menu.ac){UI.close();this.basla(v,L)}else{this.yap(v,L);Snd.ratchet();UI.close();yenile()}})},
  // --- tamircide kısa bakım sahnesi
  basla(v,L){v.park=true;v.sel='N';v.thr=0;if(v.on){v.on=false;Snd.stopEng()}const q=this.yakin('tamir',v.pos);this.s={v,L,a:q.a,t:0,T:3.2+L.length*.75,n:0,cam:G.cam};G.act=null;$('#oyun').classList.add('yik');$('#yikB').hidden=false;$('#yikB span').textContent='Bakım yapılıyor';UI.free()},
  bitir(){const s=this.s;if(!s)return;this.s=null;this.yap(s.v,s.L);$('#oyun').classList.remove('yik');$('#yikB').hidden=true;$('#yikB span').textContent='Araç yıkanıyor';G.camB=1;G.msg('Bakım bitti, tır yola hazır','iyi');Snd.tone(620,930,.22,'sine',.12)},
  adim(dt){const s=this.s;s.t+=dt;s.v.park=true;s.v.thr=0;const n=Math.floor(s.t/.52);if(n>s.n){s.n=n;n%3==0?Snd.ratchet():n%3==1?Snd.click():Snd.noise(.22,'bandpass',2600,1800,3,.14);if(n%4==2){const v=s.v,p=v.toW(_t1.set((n&8?1:-1)*1.2,1.1,rnd(2.4)),_t1);for(let i=0;i<14;i++)Particles.emit(0,p.x,p.y,p.z,rnd(2.4),1+Math.random()*2,rnd(2.4),.02,.4,[1,.72,.3],.9,0,1)}}$('#yikB i').style.width=clamp(s.t/s.T)*100+'%';if(s.t>s.T)this.bitir()},
  // kamera hep açık tarafta (saha betonunda) kalır, yarısında öbür yana geçer
  kamera(cam,dt){const s=this.s,v=s.v,k=s.t/s.T,R=v.type=='tir'?8.8:8,c=v.toW(_t1.set(0,1.5,.8),_t1),h=s.a+(k<.5?-.95+k*.5:.55+k*.5);const x=c.x+Math.sin(h)*R,z=c.z+Math.cos(h)*R;cam.position.set(x,Math.max(c.y+.5+s.t*.12,groundH(x,z)+.6),z);cam.lookAt(c);if(cam.fov!=46||cam.near!=.25){cam.fov=46;cam.near=.25;cam.updateProjectionMatrix()}cam.updateMatrixWorld()},
  // --- yerler
  yakin(tip,p){let b=null,bd=1e12;for(const q of SRV)if(!tip||q.tip==tip){const d=(q.x-p.x)**2+(q.z-p.z)**2;if(d<bd){bd=d;b=q}}return b&&{...b,d:Math.sqrt(bd),q:b}},
  act(v){if(this.s)return{t:'Bakım yapılıyor',f(){}};const t=this.yakin('tamir',v.pos);if(t&&t.d<11)return{t:`Tamirci: bakım %${this.yuzde(v)}`,f:()=>UI.garage(v,'tamirci')};
    const y=this.yakin('yakit',v.pos);if(y&&y.d<8.5&&v.fuel<v.d.tank-5)return{t:'Yakıt için in, pompayı al',f(){if(v.on)ignition();Kapi.in();G.msg('Pompanın yanına git, tabancayı eline al')}};return null},
  // çantadaki yağ ve su bidonu
  bidonDok(){const v=Vehs[0],o=this.of(v);if(this.bidon<1)return;if(v.pos.distanceTo(Me.pos)>6.5){G.msg('Tırının önüne git','kotu');return}this.bidon--;o.su=clamp(o.su+.45);o.yag=clamp(o.yag+.35);o.isi=Math.min(o.isi,.6);Snd.noise(1.3,'bandpass',700,500,2,.16);G.msg('Yağ ve su eklendi','iyi');Save.now()}
};
