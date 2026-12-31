'use strict';
// ---- Tuşlar ve fare: bütün eylemler Ayarlar > Tuşlar bölümünden değiştirilebilir ----
// [kimlik, ad, varsayılan tuş, küme, yer]  yer: g her yerde, a araçta, y yaya. Aynı tuş yalnız a ile y arasında paylaşılabilir
const EYLEM=[
  ['ileri','İleri / gaz','KeyW','Hareket','g'],['geri','Geri / fren','KeyS','Hareket','g'],['sol','Sola','KeyA','Hareket','g'],['sag','Sağa','KeyD','Hareket','g'],['kos','Koş','ShiftLeft','Hareket','y'],['kullan','Bin, al, kullan','KeyE','Hareket','g'],['in','Araçtan in','Enter','Hareket','a'],
  ['kontak','Kontak','KeyI','Araç','a'],['el','El freni','Space','Araç','a'],['vd','İleri vites (D)','Digit1','Araç','a'],['vn','Boş vites (N)','Digit2','Araç','a'],['vr','Geri vites (R)','Digit3','Araç','a'],['far','Far','KeyL','Araç','a'],['dort','Dörtlü','KeyK','Araç','a'],['korna','Korna','KeyH','Araç','a'],['awd','4x4 çekiş','KeyZ','Araç','a'],['diff','Diferansiyel kilidi','KeyX','Araç','a'],['dusuk','Düşük vites','Digit4','Araç','a'],
  ['kolY','Çatal, kol, damper yukarı','KeyR','İş makinesi','a'],['kolA','Çatal, kol, damper aşağı','KeyF','İş makinesi','a'],['kepY','Kepçe topla, çatal geri','KeyT','İş makinesi','a'],['kepA','Kepçe dök, çatal ileri','KeyG','İş makinesi','a'],['yuru','Ekskavatör: kol / yürüyüş','KeyY','İş makinesi','a'],
  ['cek','Vinç: çek (basılı tut)','KeyV','Vinç','g'],['sal','Vinç: sal (basılı tut)','KeyB','Vinç','g'],['topla','Halatı topla','KeyN','Vinç','g'],
  ['yolcek','Aracı yola çek (300 ₺)','Digit5','Genel','g'],['tel1','Telefon: cevapla, kabul et','Digit6','Genel','g'],['tel2','Telefon: reddet','Digit7','Genel','g'],['cam','Kamera değiştir','KeyC','Genel','g'],['ortala','Kamerayı aracın arkasına al','KeyU','Genel','a'],['harita','Harita','KeyM','Genel','g'],['siparis','Siparişler','Tab','Genel','g'],['canta','Çanta','KeyQ','Genel','y'],['hedef','Servise yol tarifi','KeyJ','Genel','g'],['hrY','Mini harita: yakınlaştır','PageUp','Genel','g'],['hrU','Mini harita: uzaklaştır','PageDown','Genel','g'],['ekip','Ekip','KeyP','Genel','g'],['konus','Arkadaşlarla konuş (basılı tut)','KeyO','Genel','g'],['atla','Öğretici: bunu geç','Digit8','Genel','g'],['ogkap','Öğretici: tamamen kapat','Digit9','Genel','g'],['ipucu','Tuş listesini aç / kapat','F1','Genel','g']];
const TUSAD={Space:'Boşluk',ShiftLeft:'Shift',ShiftRight:'Sağ Shift',ControlLeft:'Ctrl',ControlRight:'Sağ Ctrl',AltLeft:'Alt',AltRight:'AltGr',Tab:'Tab',Enter:'Enter',Backspace:'Geri sil',CapsLock:'Caps',Escape:'Esc',ArrowUp:'↑',ArrowDown:'↓',ArrowLeft:'←',ArrowRight:'→',Delete:'Delete',Insert:'Insert',Home:'Home',End:'End',PageUp:'PgUp',PageDown:'PgDn',
  Semicolon:'Ş',Quote:'İ',BracketLeft:'Ğ',BracketRight:'Ü',Comma:'Ö',Period:'Ç',Slash:'.',Backslash:',',Minus:'*',Equal:'-',Backquote:'"',IntlBackslash:'<',KeyI:'I'};
const Tus={d:{},v:{},ok:{ileri:'ArrowUp',geri:'ArrowDown',sol:'ArrowLeft',sag:'ArrowRight'},yer:{},F:{},yakala:null,duzen:null,
  init(){for(const[i,,k,,y]of EYLEM){this.v[i]=this.d[i]=k;this.yer[i]=y}
    try{navigator.keyboard?.getLayoutMap?.().then(m=>{this.duzen=m}).catch(()=>{})}catch(e){}
    const K=In.key,tik=id=>()=>$(id).click(),C=()=>UI.sync();
    this.F={kontak:ignition,el:tik('#bEl'),vd:()=>UI.gear('D'),vn:()=>UI.gear('N'),vr:()=>UI.gear('R'),far:tik('#bFar'),dort:tik('#bDort'),awd:()=>G.veh?.d.kind=='truck'&&$('#bAwd').click(),diff:()=>G.veh?.d.kind=='truck'&&$('#bDiff').click(),dusuk:()=>{if(G.veh?.d.kind=='truck')$('#bDusuk').click()},korna:()=>Snd.horn(G.veh),yuru:()=>{if(!UI.klv)$('#bYuru').click()},cam:tik('#bCam'),ortala:()=>Kam.ortala(),
      kullan:()=>{if(G.act){if(!G.act.hold)G.act.f()}else if(G.veh||G.yolcu)Kapi.in()},in:()=>Kapi.in(),cek:()=>this.vinc(),topla:()=>{if(G.winch)Yolda.sok();else UI.toast('Halat zaten tamburda')},yolcek:()=>{if(YolCek.ac)YolCek.cek();else UI.toast('Araç devrilince ya da saplanınca kullanılır')},tel1:()=>Telefon.sec(0),tel2:()=>Telefon.sec(1),harita:()=>UI.harAc(),siparis:()=>UI.phone(),canta:()=>UI.canta(),ekip:()=>UI.ekip(),hedef:()=>UI.hedefSec(),hrY:()=>Nav.yakin(.72),hrU:()=>Nav.yakin(1.39),atla:()=>Ogret.atla(),ogkap:()=>Ogret.kapat(),ipucu:()=>UI.tusListe()};
    addEventListener('keydown',e=>{const k=e.code;if(this.yakala){e.preventDefault();e.stopPropagation();const f=this.yakala;this.yakala=null;f(k=='Escape'?null:k);return}
      if(UI.yaz(e.target)){if(k=='Enter'||k=='Escape')e.target.blur();return}if(!Main.hazir)return;const b=this.bul(k);if(b.length&&!e.ctrlKey&&!e.metaKey||/^(Arrow|Space|Tab|Alt|F1$)/.test(k))e.preventDefault();if(e.repeat)return;
      if(k=='Escape'){if(performance.now()-Fare.esc<350)return;UI.pc(1);if(!$('#harB').hidden)UI.harKapa();else if(!$('#panel').hidden){if($('#panel .kapat'))UI.close()}else if(Yika.s)Yika.bitir();else if(Bakim.s)Bakim.bitir();else Galeri.ac?Galeri.kapa():Menu.ac?Menu.sur():Menu.goster();return}
      if(Galeri.ac){UI.pc(1);if($('#panel').hidden)Galeri.tus(k);return}if(Menu.ac){if(!$('#harB').hidden){if(b.includes('harita'))UI.harKapa()}else if($('#panel').hidden){if(/^(Arrow|Space|Tab|F1|Enter)/.test(k))e.preventDefault();Menu.tus(k)}return}
      UI.pc(1);if(e.ctrlKey||e.metaKey)return;K[k]=1;if(!$('#harB').hidden){if(b.includes('harita'))UI.harKapa();return}
      if(!$('#panel').hidden){if(UI.pk&&b.includes(UI.pk))UI.close();return}
      if(G.state!='oyun'||Yika.s||Bakim.s)return;Fare.iste(1);for(const i of b)if(this.gecer(i)&&this.F[i]){this.F[i]();C();break}});
    addEventListener('keyup',e=>{K[e.code]=0;if(e.code==this.d.korna)Snd.hornOff()});addEventListener('blur',()=>{for(const k in K)K[k]=0})},
  yukle(s){for(const i in s||{})if(i in this.v&&typeof s[i]=='string'&&/^[A-Za-z0-9]{1,20}$/.test(s[i])&&s[i]!='Escape')this.d[i]=s[i]},
  kayit(){const o={};for(const i in this.d)if(this.d[i]!=this.v[i])o[i]=this.d[i];return o},
  bul(k){return Object.keys(this.d).filter(i=>this.d[i]==k)},
  gecer(i){const y=this.yer[i],a=!!G.veh;return y=='g'||(y=='a')==a},
  // eylem tuşu basılı mı (yön tuşları W A S D'nin eşi olarak hep çalışır)
  bas(i){const K=In.key,o=this.ok[i];return!!(K[this.d[i]]||o&&K[o]&&!this.bul(o).length)},
  // yeni tuş ata: aynı yerde kullanılan tuşla yer değiştirir
  ata(i,k){const y=this.yer[i],eski=this.d[i];let dg=null;for(const j of this.bul(k))if(j!=i){const q=this.yer[j];if(q==y||q=='g'||y=='g'){this.d[j]=eski;dg=j}}this.d[i]=k;Save.now();return dg},
  sifirla(){Object.assign(this.d,this.v);Save.now()},
  ad(k){if(TUSAD[k])return TUSAD[k];const m=this.duzen?.get(k);if(m)return m.toLocaleUpperCase('tr');return k.replace(/^Key|^Digit/,'').replace(/^Numpad/,'Num ')},
  // ekranda gösterilecek tuş kapağı; dokunmatikte düğmenin adı
  kap(i,d){if(!UI.klv)return d?`<b>${d}</b>`:'';return i.split(' ').map(q=>`<kbd>${q[0]=='='?q.slice(1):this.ad(this.d[q]??q)}</kbd>`).join('')},
  vinc(){const v=G.veh,w=G.winch;if(v){if(!w)winchToggle();else if(!w.el&&w.v==v&&!v.on)UI.toast('Vinç için motor çalışmalı')}else if(!Yolda.kum){if(Yolda.hedefK())Yolda.kumAl(1);else if(!w)UI.toast('Önce ön tampondaki tamburdan halatı al')}},
  // her kare: vinç tuşları
  kare(){const v=G.veh,w=G.winch,c=this.bas('cek')?1:this.bas('sal')?-1:0;if(c||this.vt){const ok=v?w&&!w.el&&w.v==v&&v.on:Yolda.kum;G.tus=ok?c:0;this.vt=c}}
};
// ---- Fare: oyundayken yalnız kamerayı döndürür. İmleç kilitlenemezse (gömülü sayfa) imleç gizlenir, kenara gelince dönmeye devam eder
const Fare={k:false,esc:-1e9,biz:0,hiz:1,ters:false,ex:0,ey:0,sn:-1e9,
  oyunda(){return UI.klv&&G.state=='oyun'&&!Menu.ac&&$('#panel').hidden&&$('#harB').hidden&&!Yika.s&&!Bakim.s},
  init(){const cv=$('#cv');document.addEventListener('pointerlockchange',()=>{const o=this.k;this.k=document.pointerLockElement==cv;if(o&&!this.k){if(!this.biz&&G.state=='oyun'&&!Menu.ac&&$('#panel').hidden&&$('#harB').hidden){this.esc=performance.now();Menu.goster()}this.biz=0}this.ex=this.ey=0});
    document.addEventListener('mousemove',e=>{if(!this.oyunda())return;const s=q=>clamp(q,-160,160);this.bak(s(e.movementX||0),s(e.movementY||0));if(!this.k){const w=innerWidth,h=innerHeight,m=6;this.ex=e.clientX<m?-1:e.clientX>w-m?1:0;this.ey=e.clientY<m?-1:e.clientY>h-m?1:0}});
    document.addEventListener('mouseleave',()=>{this.ex=this.ey=0});cv.addEventListener('mousedown',e=>{if(!this.oyunda())return;if(e.button==1){e.preventDefault();Kam.ortala()}this.iste()});
    cv.addEventListener('wheel',e=>{if(!this.oyunda())return;G.zum=clamp((G.zum||1)*Math.exp(e.deltaY*.0009),.62,1.7)},{passive:true})},
  bak(dx,dy){const k=.0023*this.hiz;dx*=k;dy*=k*(this.ters?-1:1);if(!dx&&!dy)return;Kam.don(dx,dy);G.lookT=3.2;this.don=(this.don||0)+Math.abs(dx)+Math.abs(dy)},
  kare(dt){if(!this.k&&(this.ex||this.ey)&&this.oyunda())this.bak(this.ex*dt*620/this.hiz,this.ey*dt*300/this.hiz)},
  iste(tus){if(this.k||!UI.klv||!this.oyunda()||performance.now()-this.sn<(tus?1300:200))return;this.sn=performance.now();try{const p=$('#cv').requestPointerLock?.();p?.catch?.(()=>{})}catch(e){}},
  birak(){if(this.k){this.biz=1;document.exitPointerLock()}}
};
