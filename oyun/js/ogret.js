'use strict';
// ---- Öğretici: usta şoför (oyuncunun kendisi) hem yazıyla hem sesle anlatır. İlk işte adım adım gider, sonra her konu yalnız ilk karşılaşınca BİR kez anlatılır ----
// yüz ve ses: assets/anlat.js (tools/anlat.py). Söylenen metinler tools/anlat.json içinde, yazılarla aynı sırada
const Ogret={i:-1,kap:0,ses:1,gor:new Set(),d:null,dt:0,mt:0,bk:4,at:0,B:{},sy:new Set(),
  // ilk iş: [kimlik, başlık, yazı, bitti mi, dokunmatik yazı, ekranda en çok kaç sn]
  A:[['bak','Hoş geldin kaptan','Bu işi sana baştan sona ben öğreteceğim. Önce fareyi oynat, etrafına bir bak.',s=>s.don>.8,'Bu işi sana baştan sona ben öğreteceğim. Önce ekranda parmağını sürükle, etrafına bir bak.'],
    ['yuru','Yürü','Tırın ileride duruyor. {ileri} {sol} {geri} {sag} ile yürü. Acelen varsa {kos} basılı tut, koşarsın.',s=>s.yol>3||s.v,'Tırın ileride duruyor. Soldaki kolla yürü, sonuna kadar itersen koşarsın.'],
    ['bin','Tırına bin','Tıra binmek için sürücü kapısına yaklaş, {kullan} tuşuna bas.',s=>s.tir||s.yuklu,'Sürücü kapısına yaklaş, çıkan düğmeye bas.'],
    ['kontak','Motoru çalıştır','Güzel. Şimdi {kontak} tuşuna bas, motoru çalıştır.',s=>s.tir&&s.v.on||s.yuklu,'Güzel. Şimdi kontak düğmesine bas, motoru çalıştır.'],
    ['is','İlk siparişini al','Şimdi bize iş lazım. {siparis} tuşuna bas, listeden bir TIR görevi seç ve siparişi al.',s=>!!G.job,'Şimdi bize iş lazım. Sağ üstteki tableti aç, bir TIR görevi seç ve siparişi al.'],
    ['el','El frenini indir','El freni çekili, tır yürümez. {el} tuşuna bas, indir. Durunca yine çekersin.',s=>s.tir&&!s.v.park||s.yuklu||s.yakin,'El freni çekili, tır yürümez. P düğmesine bas, indir. Durunca yine çekersin.'],
    ['sur','Tırı sür','{ileri} gaz, {geri} fren, {sol} {sag} direksiyon. Durunca {geri} basılı tut, geri vitese kendisi geçer.',s=>s.sur>30||s.yuklu,'Direksiyonu çevir, sağdaki pedallara bas. Geri gitmek için R seç.'],
    ['nav','Yolu haritadan izle','Sol alttaki haritada yolun çizili. Büyük haritayı açmak için {harita} tuşuna bas, aynı tuş kapatır.',s=>s.har||s.yakin||s.yuklu,'Köşedeki haritada yolun çizili. Dokunursan büyük harita açılır.',26],
    ['park','Yükleme alanına git','Çizili yolu izle, yükleme alanına git. Dorseyi paletlerin yanına çek, sonra el frenini çek {el}.',s=>s.yakin&&Vehs[0].park||s.yuklu||s.fk,'Çizili yolu izle, yükleme alanına git. Dorseyi paletlerin yanına çek, sonra el frenini çek.',18],
    ['fork','Forklifte bin','Geldik. Tırdan in, sahadaki forklifte yürü. {kullan} ile bin, {kontak} ile çalıştır.',s=>s.fk&&s.v.on||s.yuklu,'Geldik. Tırdan in, sahadaki forklifte yürü, bin ve kontağını çevir.'],
    ['al','Paleti kaldır','Palete düz yanaş. Yazı çıkınca {kullan} tuşuna bas, forklift paleti alır. Çatalı elle oynatmak istersen {kolY} yukarı, {kolA} aşağı.',s=>s.pal||s.on>0||s.yuklu,'Palete düz yanaş, çıkan düğmeye bas. Forklift paleti kendisi alır.'],
    ['koy','Dorseye yükle','Dorsenin yanına sür, yine {kullan} tuşuna bas, paleti yerine koyar. Hepsi bitene kadar böyle yükle.',s=>s.yuklu||s.bitti,'Dorsenin yanına sür, çıkan düğmeye bas. Hepsi bitene kadar böyle yükle.'],
    ['kayis','Yükü bağla','Yük tamam. Forkliftten in, dorsenin yanında {kullan} ile yükü bağla. Bağlamazsan virajda kayar, kırılır.',s=>G.strapped||s.bitti||s.vardi,'Yük tamam. Forkliftten in, dorsenin yanında yükü bağla. Bağlamazsan virajda kayar, kırılır.'],
    ['yola','Yola çıkıyoruz','Tırına dön, haritadaki yolu izle. Yüklüyken yavaş git, virajda devrilme. Yolda bir şey olursa ben yine anlatırım.',s=>s.vardi||s.bitti,0,16],
    ['coz','Kayışları çöz','Vardık, eline sağlık. Dur, el frenini çek, in ve dorsenin yanında {kullan} ile kayışları çöz.',s=>!G.strapped||s.bitti,'Vardık, eline sağlık. Dur, el frenini çek, in ve dorsenin yanında kayışları çöz.'],
    ['indir','Yükü indir','Buradaki forklifte bin, paletleri dorseden al, turuncu işaretli alana indir. Hepsi inince iş biter.',s=>s.bitti],
    ['son','İlk işini bitirdin!','Paran yattı. {siparis} tuşuna bas: istersen ağır yük görevi, istersen kamyon görevi alabilirsin. Nasıl yapıldığını o zaman anlatırım.',s=>s.sr>s.sn,'Paran yattı. Tabletten istersen ağır yük, istersen kamyon görevi alabilirsin. Nasıl yapıldığını o zaman anlatırım.']],
  // konular: [kimlik, başlık, yazı, ne zaman(s), bitti(s), dokunmatik yazı, acil]
  D:[['batak','Çamura saplandın','Gaza yüklenme! {awd} ile dört çekeri, {diff} ile kilidi, {dusuk} ile düşük vitesi aç. Olmazsa in, tampondaki halatı ağaca bağla, {cek} basılı tut, çeksin.',s=>s.trk&&(s.v.bat?.b.dur||YolCek.ac==2),s=>s.v?.v.length()>3,'Gaza yüklenme! Çekiş, Kilit ve düşük vitesi aç. Olmazsa in, tampondaki halatı ağaca bağla, ÇEK düğmesine basılı tut.',1],
    ['devril','Araç devrildi','{yolcek} tuşuna bas, 300 lira karşılığında aracı yola koyarlar. Virajlara yavaş gir, yükü mutlaka bağla.',s=>YolCek.ac==1,s=>!YolCek.ac,'Yola çek düğmesine bas, 300 lira karşılığında aracı yola koyarlar. Virajlara yavaş gir.',1],
    ['lastik','Lastik patladı','Yavaşla, düz bir yerde dur ve in. Krikoyu kur, bijonları sök, yedek tekeri tak. Sıradaki iş ekranda yazar.',s=>!!Teker.s&&s.v==Vehs[0],s=>!Teker.s,0,1],
    ['agac','Yola ağaç devrilmiş','Dur ve in. Ağacın yanında {kullan} ile testereyi çalıştır, gövdeyi kes, sonra parçaları kenara taşı.',s=>!!Devrik.ipucu,s=>0,'Dur ve in. Ağacın yanında çıkan düğmeyle gövdeyi kes, sonra parçaları kenara taşı.',1],
    ['kopru','Köprü hasarlı','Tabelada kaç ton taşıdığı yazar, ağırsan geçme, çöker. İn, köprünün başına git, malzemeyle tamir et. Yoksa haritadan başka yol seç.',s=>{const b=Kopru.yak;return!!b?.d&&Math.hypot(b.x-s.p.x,b.z-s.p.z)<75},s=>0,0,1],
    ['tel','Telefonun çalıyor','{tel1} ile aç, {tel2} ile reddet. Yolda kalanlara yardım edersen iyi para kazanırsın.',s=>Telefon.c?.d=='cal',s=>!Telefon.c,'Yeşile basıp aç, kırmızıyla reddet. Yolda kalanlara yardım edersen iyi para kazanırsın.',1],
    // kamyon
    ['kmgit','Kamyon görevi aldın','Bu işte yükü kendin kazıp dolduruyorsun. Kamyonuna git, {kullan} ile bin, haritadaki yükleme yerine sür.',s=>s.kj&&s.j.st=='yukle',s=>s.v==s.km&&s.v.on&&s.v.v.length()>2,'Bu işte yükü kendin kazıp dolduruyorsun. Kamyonuna git, bin, haritadaki yükleme yerine sür.'],
    ['kmyan','Ekskavatöre yanaş','Kamyonu ekskavatörün yanındaki çizgiye çek. El frenini çek {el}, sonra in ve ekskavatöre bin.',s=>s.kj&&s.j.st=='yukle'&&s.v==s.km&&s.kaz<70,s=>s.exc,'Kamyonu ekskavatörün yanındaki çizgiye çek. El frenini çek, sonra in ve ekskavatöre bin.'],
    ['kazi','Ekskavatör','{kontak} ile çalıştır. {kullan} tuşuna her bastığında bir kova alır, kasaya boşaltır. Kolu elle oynatmak istersen {kolY} {kolA} {kepY} {kepA}.',s=>s.kj&&s.exc,s=>s.j?.st=='yol','Kontağı çevir. Çıkan düğmeye her bastığında bir kova alır, kasaya boşaltır.'],
    ['kmyol','Kasa doldu','Kamyona dön, haritadaki yolu izle. Dolu kamyon ağırdır, frene erken bas.',s=>s.kj&&s.j.st=='yol'&&s.hd>=75,s=>s.v==s.km&&s.v.v.length()>5],
    ['kmdok','Yükü dök','İşaretli alana geri geri yanaş ve dur. {kolY} basılı tut, damper kalkar, yük dökülür. {kolA} ile indir.',s=>s.kj&&s.j.st=='yol'&&s.hd<75&&s.v==s.km,s=>!s.j,'İşaretli alana geri geri yanaş ve dur. Damperi kaldır, yük dökülsün, sonra indir.'],
    // ağır yük ve vinç
    ['agir','Ağır yük aldın','Bunu forklift kaldıramaz, vinç gerekir. Tırını yükün yanındaki çizgili şeride çek, in ve sahadaki vince yürü.',s=>s.aj&&!s.on&&!s.v?.vn,s=>s.v?.vn],
    ['vinc','Vinçtesin','{kontak} ile çalıştır. Yükün yanına gelince {kullan} tuşuna bas, kancaya bağlar. Bir daha bas, dorseye yerleştirir.',s=>!!s.v?.vn,s=>s.aj&&s.on>=s.j.n,'Kontağı çevir. Çıkan düğme yükü kancaya bağlar, bir daha basınca dorseye yerleştirir.'],
    ['agyol','Ağır yükle yol','Tır zorlanacak. Yokuşa düşük vitesle gir {dusuk}, köprülerin tonajına bak. Varınca yükü yine vinçle indir.',s=>s.aj&&s.on>=s.j.n&&s.tir&&s.v.v.length()>2,s=>0,'Tır zorlanacak. Yokuşa düşük vitesle gir, köprülerin tonajına bak. Varınca yükü yine vinçle indir.'],
    // araç
    ['hasar','Araç hasar aldı','Hasar yüzdesi göstergede yazar. {hedef} tuşuna bas, en yakın tamirciye yol tarifi al. Erken yaptırırsan ucuza çıkar.',s=>s.trk&&s.yz>=25,s=>0,'Hasar yüzdesi göstergede yazar. Haritadan en yakın tamirciye yol tarifi al. Erken yaptırırsan ucuza çıkar.'],
    ['hasar2','Hasar çok arttı','Tamir ettirmezsen yüzde elliden sonra motor yolda stop eder. Altmıştan sonra araç yavaşlar, sonunda sürünür. Bir an önce tamirciye git.',s=>s.trk&&s.yz>=45,s=>0],
    ['tamir','Tamir atölyesi','Aracı burnu önde içeri sok, sarı çizgilerin arasında dur, {kullan} tuşuna bas. Ustalar tamir eder. Boya ve geliştirme de burada.',s=>s.trk&&s.yz>=4&&SRV.some(q=>q.tip=='tamir'&&Math.hypot(q.ox-s.p.x,q.oz-s.p.z)<38),s=>Bakim.s,'Aracı burnu önde içeri sok, sarı çizgilerin arasında dur, çıkan düğmeye bas. Boya ve geliştirme de burada.'],
    ['yakit','Yakıt azaldı','Haritadan istasyon bul. Pompanın yanında dur, motoru kapat, in. {kullan} ile pompayı al, depoya tak. Yakıt biterse yolda kalırsın.',s=>s.trk&&s.v.fuel<s.v.d.tank*.28,s=>0,'Haritadan istasyon bul. Pompanın yanında dur, motoru kapat, in, pompayı alıp depoya tak. Yakıt biterse yolda kalırsın.'],
    ['kir','Araç çamur içinde','Yıkama istasyonuna gir, dur, yıkat. Temiz araçla teslim edersen fazla para alırsın.',s=>s.trk&&s.v.mud>.8&&s.j,s=>0],
    ['gece','Hava karardı','{far} tuşuna bas, farları yak. Gece yolda çukur ve taş zor görünür, yavaş git.',s=>s.trk&&Sky.day<.3&&!s.v.lights,s=>s.v?.lights,'Far düğmesine bas. Gece yolda çukur ve taş zor görünür, yavaş git.'],
    ['kantar','İleride kantar var','Yavaşla, tartının üstünde dur. Memur evraklara bakar, tamamsa bariyeri açar. Kaçarsan ceza yersin.',s=>s.trk&&!!Konak.yakin(s.p,Konak.K,130),s=>0],
    ['calisma','Yol çalışması','Yavaşla, bayraklı işçiye bak ve açık şeritten geç. İşçilere ve dubalara çarpma.',s=>s.trk&&Trafik.sah?.tur=='calisma'&&Math.hypot(Trafik.sah.x-s.p.x,Trafik.sah.z-s.p.z)<95,s=>0],
    // şoför
    ['ac','Karnın acıktı','Dinlenme tesisinde yemek ye. Çantanda yiyecek varsa {canta} ile aç, oradan ye. Aç kalırsan ağırlaşır, zor yürürsün.',s=>Ihtiyac.tok<.3,s=>Ihtiyac.tok>.45,'Dinlenme tesisinde yemek ye ya da çantandan atıştır. Aç kalırsan ağırlaşır, zor yürürsün.'],
    ['tuv','Tuvaletin geldi','Dinlenme tesislerinde tuvalet var. Yetişemezsen yoldan uzaklaş, bir ağaç arkası bul. Tutarsan yürüyemez hale gelirsin.',s=>Ihtiyac.tuv<.3,s=>Ihtiyac.tuv>.5],
    ['uyku','Uykun geldi','Tesiste ya da kampta uyu. Motoru kapatıp kabinde de kestirebilirsin. Uyumazsan gözlerin kapanır, direksiyon kendi kendine kayar.',s=>Ihtiyac.din<.34,s=>Ihtiyac.din>.5],
    ['para','Paran birikti','Artık daha güçlü bir tır ya da kamyon alabilirsin. Ana menüdeki galeriye bak. Güçlü araç daha ağır yük, daha çok para demek.',s=>G.done>1&&!s.j&&Object.entries(TIRLAR).some(([k,t])=>t.fiyat&&t.fiyat<=G.money&&t.lk<=Sirket.sv()&&!Tir.sahip[k]),s=>0]],
  IS:4,SUR:6,
  yukle(s){this.i=s?.ogv==2?s.ogr??-1:s?.done?-1:0;if(this.i>=this.A.length)this.i=-1;this.gor=new Set((s?.ogd||'').split(',').filter(Boolean));this.kap=s?.ogk?1:0;this.ses=s?.ogs===0?0:1},
  kayit(){return{ogv:2,ogr:this.i,ogd:[...this.gor].join(','),ogk:this.kap,ogs:this.ses}},
  bastan(){this.i=0;this.kap=0;this.gor.clear();this.sy.clear();this.d=null;this.mt=0;this.bk=4;this.at=0;this.sf();this.sus();if(Menu.ac)Menu.sur();Save.now();G.msg('Öğretici baştan başladı')},
  sf(){this.s={don:0,yol:0,sur:0,sr:0,sn:12,har:0,bitti:0,d0:G.done}},
  // bu adımı geç / hepsini kapat
  atla(){const c=this.goz;if(!c)return;Snd.click();this.sus();if(this.d){this.d=null;this.bk=3;return}if(this.i==this.IS&&!G.job)this.at=1;this.ileri()},
  kapat(){if(!this.goz)return;Snd.click();this.i=-1;this.d=null;this.kap=1;this.sus();this.goz=null;$('#ogr').hidden=true;Save.now();G.msg('Öğretici kapandı. Ayarlar > Oyun bölümünden yine açabilirsin')},
  // sıradaki yapılmamış adım
  ileri(){const s=this.s,N=this.A.length;this.ok=0;do this.i++;while(this.i<N-1&&this.A[this.i][3](s));s.sr=0;this.mt=0;if(this.i>=N){this.i=-1;this.bk=8}Save.now()},
  // --- ses: çözülmüş kayıt saklanır, konuşurken dünya kısılır
  async soyle(id,a){this.sus();this.s.sn=this.sure=4+(a.length*.068);const k=this.kn=id,D=window.ANLAT?.d?.[id];if(!this.ses||!Snd.on||!D||!this.tusT(a))return;try{let b=this.B[id];if(!b){const s=atob(D),u=new Uint8Array(s.length);for(let i=0;i<s.length;i++)u[i]=s.charCodeAt(i);b=this.B[id]=await new Promise((ok,no)=>{const p=Snd.x.decodeAudioData(u.buffer,ok,no);p?.catch?.(no)})}if(this.kn!=k)return;const X=Snd.x,q=X.createBufferSource(),g=X.createGain();g.gain.value=1.25;q.buffer=b;q.connect(g).connect(Snd.m);q.start();this.q={q,g};this.s.sn=this.sure=b.duration+3.5;Snd.set(Snd.w.gain,.42,.12);q.onended=()=>{if(this.q?.q==q)this.sus()}}catch(e){console.warn('anlatım',id,e)}},
  sus(){this.kn=null;const q=this.q;if(!q)return;this.q=null;Snd.set(q.g.gain,0,.05);try{q.q.stop(Snd.x.currentTime+.3)}catch(e){}if(!Snd.sk)Snd.set(Snd.w.gain,1,.3)},
  // seste söylenen tuşlar varsayılan tuşlar; değiştirildiyse ya da dokunmatikteyse yalnız yazı
  tusT(a){const T=[...a.matchAll(/\{(\w+)/g)].map(m=>m[1]);return UI.klv?T.every(t=>Tus.d[t]==Tus.v[t]):!T.length},
  adim(dt){if(G.state!='oyun'||Menu.ac||Galeri.ac){if(this.q)this.sus();this.dn=1;return}if(this.kap)return;const s=this.s||(this.sf(),this.s),v=G.veh,p=(v||Me).pos,j=G.job,T=Vehs[0],km=this.km||(this.km=Vehs.find(v=>v.id=='kamyon'));if(this.px!=null){const d=Math.hypot(p.x-this.px,p.z-this.pz);if(d<3){if(!v)s.yol+=d;else if(v.type=='tir')s.sur+=d}}this.px=p.x;this.pz=p.z;s.don+=Fare.don||0;Fare.don=0;if(G.lookT>2.5&&!UI.klv)s.don+=dt*1.4;s.sr+=dt;
    Object.assign(s,{v,p,j,km,tir:v?.type=='tir',trk:v?.d.kind=='truck',exc:v?.type=='exc',fk:!!v?.f,pal:!!v?.f?.pal,on:j?.on||0,yz:v?.yzd||0,kj:!!j&&!j.kg,aj:!!j?.agir});if(!$('#harB').hidden)s.har=1;
    if(G.done>s.d0){s.d0=G.done;if(s.nj&&this.i>=0)s.bitti=1}if(j)s.nj=!!j.kg&&!j.agir;
    if(s.nj&&j){const z=zoneOf(j.from,'pal');s.yakin=Math.hypot(T.pos.x-z.x,T.pos.z-z.z)<40;s.vardi=Math.hypot(T.pos.x-SITES[j.to].x,T.pos.z-SITES[j.to].z)<75;s.yuklu=s.on>=j.n||s.vardi}else s.yakin=s.vardi=s.yuklu=false;
    if(s.kj){const Y=kaziYer(j.from,j.t)||SITES[j.from];s.kaz=Math.hypot(p.x-Y.x,p.z-Y.z);s.hd=Math.hypot(km.pos.x-SITES[j.to].x,km.pos.z-SITES[j.to].z)}
    const mes=!!(Yika.s||Bakim.s||Kapi.b||Tesis.s||Tesis.kil||!$('#harB').hidden||!$('#panel').hidden);
    // --- ilk iş
    let ana=null;if(this.i>=0){if(j)this.at=0;else if(!s.bitti&&this.i>this.IS&&!this.at){this.i=this.IS;this.mt=0}
      const bek=this.at||j&&!s.nj&&!s.bitti&&this.i>=this.IS;   // kamyon ya da ağır yük seçildiyse ilk iş bekler, kendi konuları anlatılır
      if(!bek){const a=this.A[this.i];if(a[3](s)){this.ok=(this.ok||0)+dt;if(this.ok>.5){Snd.tone(740,990,.14,'sine',.09);this.ileri()}}else this.ok=0;if(!mes)this.mt+=dt;const b=this.A[this.i];if(b&&this.mt<Math.max(b[5]||45,this.kn==b[0]||this.sonk==b[0]?this.sure||0:0))ana=b}}
    // --- konular: ilk karşılaşınca bir kez
    if(this.d){const d=this.d;this.dt+=dt;if(d[4](s))this.dok=(this.dok||0)+dt;if(this.dok>.8||this.dt>Math.max(9,this.sure||0)+2){this.d=null;this.bk=5;Save.now()}}
    else if((this.bk-=dt)<0||this.bk<3){if((this.zt=(this.zt||0)-dt)<0){this.zt=.4;if(!mes&&(this.i<0||this.i>this.SUR||j&&!s.nj)){for(const d of this.D)if(!this.gor.has(d[0])&&(this.bk<0||d[6])&&d[3](s)&&!d[4](s)){if(ana&&!d[6]&&this.q)break;this.d=d;this.dt=this.dok=0;this.gor.add(d[0]);break}}}}
    const c=this.d||ana;if(c!=this.goz||this.dn){this.dn=0;this.goz=c;if(c&&c[0]!=this.sonk){this.sonk=c[0];if(this.sy.has(c[0]))this.sus();else{this.sy.add(c[0]);this.soyle(c[0],c[2])}}else if(!c)this.sus()}},
  hud(){const e=$('#ogr'),a=this.goz,ders=!!a&&a==this.d,g=!a||this.kap||Yika.s||Bakim.s||!ders&&(!!Yolda.ipucu||!!Devrik.ipucu);e.hidden=g;if(g){this.ci=null;return}const kn=!!this.q;if(this.kc!=kn){this.kc=kn;e.classList.toggle('kon',kn)}const ok=ders?this.dok>0:this.ok>0,k=a[0]+UI.klv+ok+Tus.d.atla+Tus.d.ogkap;if(this.ci==k)return;this.ci=k;const kl=UI.klv,t=kl?a[2]:a[ders?5:4]||a[2];
    e.innerHTML=`<i class="yz" style="background-image:url(${window.ANLAT?.y||''})"></i><div class="og"><header><b>${a[1]}</b>${ders?'':`<small>${this.i+1}/${this.A.length}</small>`}<s><i></i><i></i><i></i></s></header><p>${UI.yz(t)}</p><footer><button id="ogG">${Tus.kap('atla')}Bunu geç</button><button id="ogK">${Tus.kap('ogkap')}Öğreticiyi kapat</button></footer></div>`;e.classList.toggle('tmm',ok);e.classList.toggle('kon',kn);$('#ogG').onclick=()=>this.atla();$('#ogK').onclick=()=>this.kapat()}
};
