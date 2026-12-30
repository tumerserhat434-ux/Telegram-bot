'use strict';
// ---- Öğretici: ilk işte adım adım hangi tuşun ne yaptığını gösterir; ilerleme oyunun gerçek durumundan okunur ----
const Ogret={i:-1,t:0,ba:null,
  // [kimlik, başlık, açıklama, tuşlar, bitti mi]  tuşlar: 'eylem eylem' ya da '=Yazı'
  A:[['bak','Etrafına bak','Fareyi oynat, kamera döner. Tekerlek yaklaştırır.','=Fare',s=>s.don>.8,'Ekranın boş yerinde parmağını sürükle.'],
    ['yuru','Yürü','Tırına doğru yürü. Koşmak için {kos} basılı tut.','ileri sol geri sag',s=>s.yol>3,'Soldaki kolla yürü.'],
    ['is','İlk siparişini al','Sipariş ekranını aç, listeden bir TIR görevi seç ve "Siparişi al" de.','siparis',s=>!!G.job,'Sağ üstteki tableti aç, bir sipariş al.'],
    ['bin','Tırına bin','Sürücü kapısına yaklaş, yazı çıkınca bas.','kullan',s=>s.tir||s.yuklu],
    ['kontak','Kontağı çevir','Marş basar, motor çalışır.','kontak',s=>s.v?.on||s.yuklu],
    ['el','El frenini indir','Göstergedeki kırmızı P sönünce tır yürür. Durunca yine çek.','el',s=>s.v&&!s.v.park||s.yuklu],
    ['sur','Sür','Gaz, fren ve direksiyon. Durunca geri tuşunu basılı tut: geri vitese kendisi geçer.','ileri geri sol sag',s=>s.sur>30||s.yuklu,'Direksiyonu çevir, sağdaki pedallara bas. Geri gitmek için R seç.'],
    ['nav','Navigasyonu izle','Sol alttaki yuvarlak haritada mavi yol yükleme alanına götürür, yoldaki oklar da onu izler. Büyük harita için bas, kapatmak için yine bas.','harita',s=>s.har||s.yakin||s.yuklu,'Navigasyondaki mavi yolu izle. Dokununca büyük harita açılır.'],
    ['park','Yükleme alanına git','Turuncu yolu izle, paletlerin yanına dorseyle yanaş, el frenini çek.','el',s=>s.yakin&&s.v?.park||s.yuklu||s.fk],
    ['fork','Tırdan in, forklifte bin','İn, sahadaki sarı forklifte yürü ve bin. Kontağını çevirmeyi unutma.','in kullan kontak',s=>s.fk&&s.v?.on||s.yuklu,'İn, forklifte yürü ve bin. Kontağını çevir.'],
    ['al','Paleti kaldır','Palete düz yanaş; yazı çıkınca {kullan|düğmeye} bas, forklift paleti kendisi alır. Elle: {kolA} indir, {kolY} kaldır.','kullan',s=>s.pal||s.on>0||s.yuklu,'Palete düz yanaş, çıkan düğmeye bas.'],
    ['koy','Dorseye yükle','Dorsenin yanına sür, yine bas. Forklift paleti yerine koyar. Hepsini yükle.','kullan',s=>s.yuklu||s.bitti,'Dorsenin yanına sür, çıkan düğmeye bas. Hepsini yükle.'],
    ['kayis','Yükü bağla','Forkliftten in, dorsenin yanında kayışları bağla. Bağlamazsan yük virajda kayar.','in kullan',s=>G.strapped||s.bitti||s.vardi,'Forkliftten in, dorsenin yanında yükü bağla.'],
    ['yola','Yola çık','Tırına dön ve navigasyonu izle. Çamurda 4x4 {awd}, saplanırsan kilit {diff}.','awd diff',s=>s.vardi||s.bitti,'Tırına dön, navigasyonu izle. Çamurda Çekiş ve Kilit düğmelerini aç.'],
    ['coz','Kayışları çöz','Vardın. El frenini çek, in, dorsenin yanında kayışları çöz.','in kullan',s=>!G.strapped||s.bitti],
    ['indir','Yükü indir','Forkliftle paletleri dorseden al, turuncu işaretli alana bırak.','kullan',s=>s.bitti,'Forkliftle paletleri turuncu işaretli alana indir.'],
    ['son','Bu kadar!','Artık şoförsün. Tır eskidikçe tamirciye uğra: {hedef} en yakın servise yol tarifi verir. Bütün tuşlar {ipucu} ve Ayarlar > Tuşlar içinde.','hedef',s=>s.sr>14,'Artık şoförsün. Tır eskidikçe haritadan tamirciye yol tarifi al.']],
  yukle(s){this.i=s?.ogr??(s?.done?-1:0);if(this.i>=this.A.length)this.i=-1},
  bastan(){this.i=0;this.ba=null;this.sf();if(Menu.ac)Menu.sur();G.msg('Öğretici başladı')},
  sf(){this.s={don:0,yol:0,sur:0,sr:0,har:0,bitti:0,d0:G.done}},
  gec(){this.i=-1;$('#ogr').hidden=true;Save.now();G.msg('Öğretici kapandı. Ayarlar > Oyun bölümünden yine açabilirsin')},
  adim(dt){if(this.i<0||G.state!='oyun'||Menu.ac)return;const s=this.s||(this.sf(),this.s),p=(G.veh||Me).pos,j=G.job,v=G.veh,T=Vehs[0];if(this.px!=null){const d=Math.hypot(p.x-this.px,p.z-this.pz);if(d<3){if(!v)s.yol+=d;else if(v.type=='tir')s.sur+=d}}this.px=p.x;this.pz=p.z;s.don+=Fare.don||0;Fare.don=0;if(G.lookT>2.5&&!UI.klv)s.don+=dt*1.4;s.sr+=dt;s.v=v;s.tir=v?.type=='tir';s.fk=!!v?.f;s.pal=!!v?.f?.pal;s.on=j?.on||0;if(!$('#harB').hidden)s.har=1;if(G.done>s.d0)s.bitti=1;
    if(j?.kg){const z=zoneOf(j.from,'pal');s.yakin=Math.hypot(T.pos.x-z.x,T.pos.z-z.z)<40;s.vardi=Math.hypot(T.pos.x-SITES[j.to].x,T.pos.z-SITES[j.to].z)<75;s.yuklu=s.on>=j.n||s.vardi}else s.yakin=s.vardi=s.yuklu=false;
    // sipariş iptal edildiyse iş adımına dön
    if(!j&&!s.bitti&&this.i>3){this.i=2;return}
    const a=this.A[this.i];if(j&&!j.kg&&this.i>2&&this.i<this.A.length-1){s.dmp=1;return}s.dmp=0;if(a[4](s)){this.ok=(this.ok||0)+dt;if(this.ok>.45){this.ok=0;this.i++;s.sr=0;Snd.tone(740,990,.14,'sine',.09);if(this.i>=this.A.length){this.i=-1;$('#ogr').hidden=true;Ogret.bitti=1}Save.now()}}else this.ok=0},
  hud(){const e=$('#ogr'),a=this.A[this.i];const g=!a||Yika.s||Bakim.s||!!Yolda.ipucu||!!Devrik.ipucu;e.hidden=g;if(g){this.ci=null;return}const k=this.i+'|'+UI.klv+'|'+(this.s?.dmp||0)+'|'+(this.ok>0?1:0);if(this.ci==k)return;this.ci=k;const kl=UI.klv,dm=this.s?.dmp;e.innerHTML=dm?`<u><i style="width:${this.i/this.A.length*100}%"></i></u><div class="ob"><b>KAMYON görevi seçtin</b><button id="ogG">Öğreticiyi kapat</button></div><p>Kamyonu ekskavatörün yanındaki çizgiye çek, in, ekskavatöre bin. ${UI.yz('{kullan|Çıkan düğme}')} her basışta bir kova alıp kasaya boşaltır. Dolunca kamyona dön, varınca damperi kaldır.</p>`:`<u><i style="width:${this.i/this.A.length*100}%"></i></u><div class="ob"><small>${this.i+1}/${this.A.length}</small><b>${a[1]}</b><button id="ogG">Atla</button></div>${kl?`<div class="ok">${Tus.kap(a[3])}</div>`:''}<p>${UI.yz(kl?a[2]:a[5]||a[2])}</p>`;e.classList.toggle('tmm',this.ok>0);$('#ogG').onclick=()=>this.gec()}
};
