'use strict';
// ---- Tır bakımı: yağ, su, fren, lastik, motor ve kaporta kullandıkça eskir, çarptıkça bozulur; tamirciler ve akaryakıt ----
const BETON=[];   // ot bitmeyen beton zeminler: {x,z,a,t: 0 yıkama 1 tamirci}
const SRV=[];   // hizmet noktaları: {tip:'tamir'|'yakit'|'yikama'|'lastik', s, x, z, a}
const BKM={yag:['Motor yağı','Azalınca motor ısınır, aşınır',900],su:['Radyatör suyu','Bitince motor hararet yapar',220],fren:['Fren balatası','İncelince geç durursun',1500],lastik:['Lastikler','Dişi bitince çamurda kayar',2600],motor:['Motor','Yıprandıkça güçten düşer',3800],kap:['Kaporta ve şasi','Çarptıkça ezilir',3000]};
const TIPAD={tamir:'Tır tamircisi',yakit:'Akaryakıt',yikama:'Yıkama',lastik:'Lastikçi'};
const TAMIRCI={depo:[49,16,3.927],kasaba:[33,-39,5.498],sanayi:[8,-55,5.89],maden:[-36,12,1.963],gumruk:[37,40,3.927],sehir:[56,-4,4.712],liman:[46,1,4.712],yayla:[-37,20,1.963],lojistik:[58,-17,5.105],petrol:[-38,37,2.749]},
  POMPA={gumruk:[55,-23,5.105],sehir:[-52,53,2.356],kasaba:[-69,6,1.571],maden:[-21,-54,.393],ciftlik:[-54,21,1.963],enerji:[-54,-21,1.178],liman:[43,-41,5.498],koy:[-45,-45,.785],depo:[28,-18,1.571],sanayi:[-25,20,1.571],lojistik:[-38,-34,1.571]};
// binalar, pompalar ve hizmet noktaları; saha kenarı süslerinden önce çağrılır
function servisler(st){const yer=(s,x,z,a,u,v)=>{const S=SITES[s],c=Math.cos(a),k=Math.sin(a);return[x+u*c+v*k,z-u*k+v*c,S]},ek=(tip,s,x,z,a,o)=>SRV.push({tip,s,x:SITES[s].x+x,z:SITES[s].z+z,a,...o});
  for(const s in TAMIRCI)duzle(SITES[s].x+TAMIRCI[s][0],SITES[s].z+TAMIRCI[s][1],TAMIRCI[s][2]);
  for(const s in TAMIRCI){const[x,z,a]=TAMIRCI[s],L=(u,v)=>yer(s,x,z,a,u,v).slice(0,2);st('tamirci',s,x,z,a,{b:TAMIR_DUVAR});st('tamir_tabela',s,...L(-10.4,6.2),a,{r:.6});ek('tamir',s,...L(-5.1,10.5),a,{ox:SITES[s].x+x,oz:SITES[s].z+z});const b=L(0,1.6);BETON.push({x:SITES[s].x+b[0],z:SITES[s].z+b[1],a,t:1})}
  for(const s in POMPA){const[x,z,a]=POMPA[s],L=(u,v)=>yer(s,x,z,a,u,v).slice(0,2);Pompa.koy(s,x,z,a);ek('yakit',s,...L(0,2.9),a)}
  Teker.dukkanlar();
  for(const q of YIKA){SRV.push({tip:'yikama',s:q.s,x:q.x,z:q.z,a:q.a});BETON.push({x:q.x,z:q.z,a:q.a,t:0})}}
// atölyenin altı ve kapı önü düzlenir: içeri giren aracın altında tümsek kalmasın, beton toprağa gömülmesin
function duzle(x,z,a){const c=Math.cos(a),k=Math.sin(a),H=W.H,G_=24,dis=(X,Z)=>{const dx=X-x,dz=Z-z,u=dx*c-dz*k,v=dx*k+dz*c;return Math.hypot(Math.max(0,Math.abs(u)-10),Math.max(0,v-12,-9-v))};let y=0,n=0;for(let u=-8;u<=8;u+=4)for(let v=-8;v<=8;v+=4){y+=macroH(x+u*c+v*k,z-u*k+v*c);n++}y/=n;
  const i0=Math.ceil((x-G_+WS/2)/HC),j0=Math.ceil((z-G_+WS/2)/HC),m=2*G_/HC;for(let j=j0;j<j0+m;j++)for(let i=i0;i<i0+m;i++){const X=i*HC-WS/2,Z=j*HC-WS/2,yd=Math.abs(HF[W.D[j*HN+i]]);H[j*HN+i]=lerp(H[j*HN+i],y,(1-sstep(3,9,dis(X,Z)))*sstep(3.5,7,yd))}
  for(let j=Math.ceil((z-G_+WS/2)/NC);j<=(z+G_+WS/2)/NC;j++)for(let i=Math.ceil((x-G_+WS/2)/NC);i<=(x+G_+WS/2)/NC;i++){const q=j*2*HN+i*2,nx=(H[q-1]-H[q+1])/(2*HC),nz=(H[q-HN]-H[q+HN])/(2*HC),l=1/Math.sqrt(nx*nx+1+nz*nz),e=(j*NN+i)*4,d=dis(i*NC-WS/2,j*NC-WS/2);W.N[e]=(nx*l*.5+.5)*255;W.N[e+1]=(nz*l*.5+.5)*255;W.X[e+2]=Math.max(W.X[e+2],255*(1-sstep(4,7,d)));if(d<5)W.X[e+1]*=sstep(3,5,d)}}
const TAMIR_DUVAR=[[-2.7,-8.9,6.2,.2],[-8.72,-2,.2,7],[6,.45,2.75,4.5],[3.3,-6.5,.2,2.6],[-8.36,4.9,.4,.2],[-1.85,4.9,.42,.2],[3.12,4.9,.2,.2],[-1.85,-4.4,.14,.16],[-1.85,0,.14,.16],[.75,-4.6,.9,2.1],[-8.2,-5.2,.35,1.8],[-5.3,-8.5,2.4,.35],[-8.15,1.2,.35,.8],[-8,3.4,.5,.5],[-8.05,-1.6,.3,.4],[.75,.9,.6,1.4],[2.7,-1.2,.35,1.4],[2.75,-7.2,.3,1.3],[-2.4,-7.1,.3,.7],[5.8,-6.6,2.2,1.4],[-9.35,3.3,.5,1.1]];
// çalışma bölmesi (yerel): eksen x, aracın burnunun en ileri ve en geri durabileceği z
const TBOL={x:-5.1,z0:-7.3,z1:-3.2,on:-6.4};
const Bakim={d:{},bidon:2,s:null,
  anah:v=>v.type=='tir'?v.kod||'emektar':v.type=='kamyon'?v.kod||'k_emektar':v.type,
  al(k){return this.d[k]??={yag:1,su:1,fren:1,lastik:1,motor:1,kap:1,isi:.35}},
  of(v){return this.al(this.anah(v))},
  yukle(s){if(s?.d?.kamyon&&!s.d.k_emektar)s.d.k_emektar=s.d.kamyon;for(const k in s?.d||{})if(ARAC[k]){const o=this.al(k);for(const q in BKM)if(Number.isFinite(s.d[k][q]))o[q]=clamp(s.d[k][q]);o.hs=Hasar.temiz(s.d[k].hs)}Hasar.dorse=Hasar.temiz(s?.dh);if(Number.isFinite(s?.b))this.bidon=clamp(s.b|0,0,2)},
  kayit(){const d={};for(const k in this.d){d[k]={};for(const q in BKM)d[k][q]=+this.d[k][q].toFixed(3);if(this.d[k].hs?.length)d[k].hs=Hasar.yuvarla(this.d[k].hs)}return{d,b:this.bidon,dh:Hasar.yuvarla(Hasar.dorse)}},
  // tamir yüzdesi: 0 = yeni gibi, 100 = dökülüyor
  yuzde(v){const o=this.of(v);return Math.round(100*clamp(Math.max((1-o.yag)*.14+(1-o.su)*.08+(1-o.fren)*.16+(1-o.lastik)*.16+(1-o.motor)*.24+(1-o.kap)*.34,(1-o.kap)*.95,(1-o.motor)*.85)))},
  // hasar büyüdükçe araç yavaşlar: %58'e kadar sorun yok, %60-70'te belirgin, %80-90'da neredeyse sürünür
  YAV:[[58,1],[62,.86],[70,.62],[80,.34],[90,.2],[100,.15]],
  yav(y){const T=this.YAV;if(y<=T[0][0])return 1;for(let i=1;i<T.length;i++)if(y<=T[i][0])return lerp(T[i-1][1],T[i][1],(y-T[i-1][0])/(T[i][0]-T[i-1][0]));return .15},
  kendi(){const v=G.veh;if(v&&(v.type=='tir'||v.type=='kamyon')&&!v.uzak)return v;const p=(G.veh||G.yolcu)?.pos||Me.pos;let b=Vehs[0],bd=1e12;for(const u of Vehs)if((u.type=='tir'||u.type=='kamyon')&&!u.uzak&&!u.kisi&&!u.npc){const d=u.pos.distanceToSquared(p);if(d<bd){bd=d;b=u}}return b},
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
      v.guc=this.guc(v)*AgirYuk.guc(v.trailer?AgirYuk.oran(v):0);v.tut=AgirYuk.tut(v);if(v.trailer)v.trailer.tut=v.tut;{const y=v.yzd=this.yuzde(v);v.yav=this.yav(y);/* ağır hasarda motordan duman */if(v.on&&y>70&&Math.random()<dt*(y>84?10:4)){const p=v.toW(_t1.set(rnd(.45),1.6,(v.d.on||3.1)-.3),_t1),g=y>84?.09:.30;Particles.emit(0,p.x,p.y,p.z,v.v.x*.5+rnd(.3),1.1,v.v.z*.5+rnd(.3),.26,1.7,[g,g,g*1.04],.22,1,-.05,.9)}}v.bkF=.5+.5*Math.sqrt(o.fren);v.bkL=(1-o.lastik)*.55;
      if(v==G.veh){Ariza.adim(v,dt);if(o.isi>.97&&v.on&&Math.random()<dt*11){const p=v.toW(_t1.set(rnd(.5),1.7,(v.d.on||3.1)+.1),_t1);Particles.emit(0,p.x,p.y,p.z,rnd(.4),1.2,rnd(.4),.24,1.3,[.40,.42,.44],.15,.8,-.05,.9)}this.uyar(o,v)}}
    Tamir.adim(dt)},
  // eşik altına ilk inişte bir kez söyle
  uyar(o,v){const U=o.u??={};const M={yag:['Motor yağı azaldı','Yağ bitmek üzere'],su:['Radyatör suyu azaldı','Su bitiyor, motor hararet yapacak'],fren:['Fren balataları inceldi','Frenler bitti sayılır'],lastik:['Lastik dişleri azaldı','Lastikler kabak'],motor:['Motor yorgun, güç düştü','Motor dökülüyor'],kap:['Tır epey ezildi','Tır hurdaya dönüyor']};
    for(const k in M){const l=o[k]<.12?2:o[k]<.32?1:0;if(l>(U[k]||0)&&G.t-(this.uT||-9)>4){this.uT=G.t;G.msg(M[k][l-1]+'. {hedef|Haritadan} tamirciye yol tarifi al','kotu');Snd.tone(520,390,.3,'square',.05);U[k]=l}else if(!l)U[k]=0}
    if(o.isi>.97&&G.t-(this.iT||-60)>25){this.iT=G.t;G.msg('Hararet! Dur, motoru dinlendir ya da su ekle','kotu')}
    if(v.fuel/v.d.tank<.15&&!U.yk){U.yk=1;G.msg('Yakıt azaldı','kotu')}else if(v.fuel/v.d.tank>.2)U.yk=0},
  // ekran uyarısı: %50'den sonra arada bir, %60'ta sık, %70'ten sonra sürekli
  uyariCiz(){const e=$('#uyari'),v=G.veh,y=v&&!v.uzak&&!v.npc&&(v.type=='tir'||v.type=='kamyon')?v.yzd||0:0;const ar=y>=50?Ariza.goster(v):0;let g=0;if(y>=50&&!Bakim.s&&!Yika.s&&!Kapi.b){if(y>=70||ar)g=1;else{const P=y>=60?20:55,S=y>=60?9:7;if(this.uyB==null||G.t-this.uyB>P||G.t<this.uyB){this.uyB=G.t;Snd.tone(520,430,.32,'sine',.07)}g=G.t-this.uyB<S}if(g){const t=this.uyT=this.uyT&&G.t-this.uyT.t<1&&G.t>=this.uyT.t&&this.uyT.v==v?this.uyT:{t:G.t,v,q:this.yakin('tamir',v.pos)};if(t.q&&t.q.d<26&&ar!=1)g=0}}
    if(e.hidden==!!g)e.hidden=!g;if(!g)return;const q=this.uyT.q,d=q?q.d<950?Math.round(q.d/10)*10+' m':(q.d/1000).toFixed(1).replace('.',',')+' km':'';const k=y>=80||ar?'acil':y>=60?'cok':'';if(e.className!=k)e.className=k;if(ar){UI.yazi(e.querySelector('b'),'Acil servise gitmelisiniz');UI.yazi(e.querySelector('span'),(ar==1?v.crank>0?'Marş basıyor…':v.arC?'Motor tutmadı  {kontak|Kontağı} Tekrar çevir':'Motor stop etti  {kontak|Kontağı} Çevir':`Hasar %${y}, motor yine durabilir`)+(q?` · ${SITES[q.s].ad} ${d}`:''));return}UI.yazi(e.querySelector('b'),'Lütfen en yakın tamir istasyonuna uğrayın');UI.yazi(e.querySelector('span'),`Hasar %${y}`+(y>=80?' · Araç güçlükle ilerliyor':y>=60?' · Araç yavaşlıyor':'')+(q?` · ${SITES[q.s].ad} ${d}`:'')+(UI.hedef?.tip=='tamir'?'':'  {hedef|Haritadan} Yol tarifi'))},
  fiyat(v,k){const o=this.of(v),e=1-o[k];return e<.015?0:Math.max(20,Math.round(BKM[k][2]*e*this.sinif(v)/10)*10)},
  toplam(v,yer){let t=0;for(const k in BKM)t+=this.fiyat(v,k,yer);return t},
  yap(v,L){const o=this.of(v);for(const k of L){o[k]=1;if(k=='kap'){v.dmg=v.bkD=0}}if(L.includes('su'))o.isi=Math.min(o.isi,.5);this.bidon=2;Save.now()},
  // tamir yalnız atölyede yapılır; başka yerden bakınca durum, yol tarifi ve ağır hasarda çekici görünür
  kart(v,yer){const o=this.of(v),t=this.toplam(v),y=this.yuzde(v),us=yer=='tamirci',q=us?null:this.yakin('tamir',v.pos),km=q?q.d<950?Math.round(q.d/10)*10+' m':(q.d/1000).toFixed(1).replace('.',',')+' km':'';return`<div class="tmr"><b class="${y>55?'kotu':y>25?'orta':''}">%${y}</b><div><strong>Hasar</strong><p>${y<4?'Araç yeni gibi.':us?'Ustalar hazır. İşi seç, liftle kaldırıp tamir etsinler.':`Tamir için aracı atölyeye götür. En yakın: ${SITES[q.s].ad}, ${km}.`}</p></div>${us&&t?`<button class="ana" data-bk="*">Hepsini tamir et · ${UI.para(t)}</button>`:!us&&y>=4?`<button class="ana" data-yt>Yol tarifi al</button>`:''}</div>${!us&&y>=70?`<div class="tmr"><div><strong>Çekici</strong><p>Araç zor yürüyor. Çekici en yakın atölyenin kapısına bırakır, içeri sen sokarsın.</p></div><button data-ck>Çekici çağır · ${UI.para(Tamir.cekU())}</button></div>`:''}<div class="bkm">${Object.entries(BKM).map(([k,[a,b]])=>{const p=Math.round(o[k]*100),f=this.fiyat(v,k);return`<div class="bks"><div><b>${a}</b><span>${b}</span></div><u class="${p<32?'kotu':p<60?'orta':''}"><i style="width:${p}%"></i></u><em>%${p}</em>${us&&f?`<button data-bk="${k}">${UI.para(f)}</button>`:`<small>${f?'Atölyede':'Tamam'}</small>`}</div>`}).join('')}${yer=='mobil'?(()=>{const p=Math.round(100*v.fuel/v.d.tank),l=this.mobL(v);return`<div class="bks"><div><b>Yakıt</b><span>Gezici ekip bidonla getirir, istasyonda daha ucuz</span></div><u class="${p<15?'kotu':p<35?'orta':''}"><i style="width:${p}%"></i></u><em>%${p}</em>${l>4?`<button data-ykt>${l} L · ${UI.para(this.mobF(l))}</button>`:'<small>Tamam</small>'}</div>`})():''}</div>`},
  // yolda kalana mobil yakıt: parası yetmeyene bile biraz getirir
  mobL:v=>Math.round(Math.min(60,v.d.tank-v.fuel)),mobF:l=>Math.min(Math.max(0,G.money),l*60),
  bagla(p,v,yer,yenile){const y=p.querySelector('[data-ykt]');if(y)y.onclick=()=>{const l=this.mobL(v);G.money-=this.mobF(l);v.fuel+=l;Snd.cash();Save.now();G.msg(l+' litre mazot depoya kondu','iyi');UI.close();yenile()};const cik=()=>{UI.close();if(Menu.ac)Menu.sur()};const yt=p.querySelector('[data-yt]');if(yt)yt.onclick=()=>{const q=this.yakin('tamir',v.pos);cik();if(q)UI.hedefKoy(Nav.srv(q.q))};const ck=p.querySelector('[data-ck]');if(ck)ck.onclick=()=>{cik();Tamir.cek(v)};
    p.querySelectorAll('[data-bk]').forEach(b=>b.onclick=()=>{const k=b.dataset.bk,L=k=='*'?Object.keys(BKM).filter(q=>this.fiyat(v,q)):[k],f=L.reduce((a,q)=>a+this.fiyat(v,q),0);if(G.money<f){G.msg('Paran yetmiyor: '+UI.para(f)+' gerekiyor','kotu');return}UI.close();if(!Tamir.basla(v,L)){G.msg('Önce aracı atölyenin içine park et','kotu');return}G.money-=f;Snd.cash()})},
  // tamir sahnesi js/tamir.js içindedir; s: süren tamir
  bitir(){const s=this.s;if(!s)return;Tamir.son();this.s=null;if(s.by){Tir.renk(s.v,s.boya);s.v.mud=Math.min(s.v.mud,.04);if(s.v.trailer)s.v.trailer.mud=Math.min(s.v.trailer.mud,.04)}else this.yap(s.v,s.L);$('#oyun').classList.remove('yik');$('#yikB').hidden=true;$('#yikB span').textContent='Araç yıkanıyor';G.camB=1;const y=this.yuzde(s.v);G.msg(s.by?'Boya bitti: '+Boya.ad(s.boya):y<4?'Tamir bitti, araç yola hazır':'İş bitti, kalan hasar %'+y,'iyi');Snd.tone(620,930,.22,'sine',.12)},
  kamera(cam,dt){Tamir.kamera(cam,dt)},
  // --- yerler
  yakin(tip,p){let b=null,bd=1e12;for(const q of SRV)if(!tip||q.tip==tip){const d=(q.x-p.x)**2+(q.z-p.z)**2;if(d<bd){bd=d;b=q}}return b&&{...b,d:Math.sqrt(bd),q:b}},
  act(v){if(this.s)return{t:'Ustalar çalışıyor',f(){}};const t=Tamir.act(v);if(t)return t;
    const y=this.yakin('yakit',v.pos);if(y&&y.d<8.5&&v.fuel<v.d.tank-5)return{t:'Yakıt için in, pompayı al',f(){if(v.on)ignition();Kapi.in();G.msg('Pompanın yanına git, tabancayı eline al')}};return null},
  // çantadaki yağ ve su bidonu
  bidonDok(){const v=Vehs[0],o=this.of(v);if(this.bidon<1)return;if(v.pos.distanceTo(Me.pos)>6.5){G.msg('Tırının önüne git','kotu');return}this.bidon--;o.su=clamp(o.su+.45);o.yag=clamp(o.yag+.35);o.isi=Math.min(o.isi,.6);Snd.noise(1.3,'bandpass',700,500,2,.16);G.msg('Yağ ve su eklendi','iyi');Save.now()}
};
