'use strict';
// ---- Birlikte oynama: aynı sayfayı açan oyuncular, odalar, araçların ve yükün eşitlenmesi ----
// Taşıma: tarayıcıda claude.ai sayfasının "room" yeteneği, Windows sürümünde oda koduyla js/baglanti.js. Her oyuncu yalnız kendi durumunu (presence) yayar; mesajlar kaybolabilir,
// bu yüzden her pakette durumun tamamı bulunur. Sayaçlar toplam değer, olaylar sıra numaralıdır: kayıp ve tekrar zarar vermez.
// Yetki: her aracı ve paleti tek oyuncu hesaplar. Devralan "ep" sayısını artırır; büyük ep kazanır, eşitse küçük kimlik.
// Kişisel: tır + dorse + sipariş. Ortak: damperli kamyon, forkliftler, kepçe, ekskavatör.
const MAK=['kamyon','yardim','fork1','fork2','fork3','fork4','exc',...Array.from({length:12},(_,i)=>'exc'+(i+2)),'fork5','fork6','fork7','fork8','fork9','fork10','fork11','fork12','fork13','fork14','fork15','fork16','fork17','fork18','fork19',...Array.from({length:10},(_,i)=>'fork'+(i+20)),...Array.from({length:10},(_,i)=>'exc'+(i+14)),...VINCID],PTUR=Object.keys(YUK).filter(k=>YUK[k][1]),ANIM=['idle','walk','run','sit'];
const SOZ=['Yardım lazım','Geliyorum','Yükler misin?','Bekle','Saplandım!','Hadi gidelim','Teşekkürler','Tamamdır'];
const ADLAR=['Dursun Kaptan','Çamur Ali','Rampa Veli','Kara Murat','Dizel Cemal','Koca Yusuf','Tozlu Hasan','Uzun Yol','Vites Rıza','Dağ Keçisi','Kayış Kemal','Mazot Nuri'];
const RENK=['#ffb020','#38c6f4','#ff6b5e','#9be15d','#d58bff','#ffffff'];
const AZAMI=6,r3=x=>Math.round(x*1e3)/1e3,r4=x=>Math.round(x*1e4)/1e4,r2=x=>Math.round(x*100)/100,sayi=(x,a=-1e9,b=1e9)=>Number.isFinite(x)?clamp(x,a,b):clamp(0,a,b);
const temizAd=s=>String(s??'').replace(/[^\p{L}\p{N} ._-]/gu,'').replace(/\s+/g,' ').trim().slice(0,14);
const var_=(o,k)=>typeof k=='string'&&Object.hasOwn(o,k);
const _a1=V3(),_a2=V3(),_a3=V3(),_aq=new THREE.Quaternion(),_aq2=new THREE.Quaternion();
const Ag={ns:null,durum:'kapali',ben:'',ad:'',oda:null,kat:0,P:new Map(),lobi:[],yrd:new Set(),k:0,dk:{},E:[],es:0,Y:[],ys:0,ya:null,pn:0,gT:0,sT:0,son:'',korna:0,
  // --- bağlantı
  baglan(){return this.bk||(this.bk=(async()=>{this.durum='bekle';let r=null;try{r=window.MASA&&Bag.oda?Bag.oda:window.claude?.use?await window.claude.use('room'):null}catch(e){console.warn('oda',e)}if(!r){this.durum='yok';UI.ekipYenile?.();return false}
      this.ns=r;const kop=()=>{this.durum='yok';this.bagli=false;if(this.oda){this.ayril(true);G.msg('Bağlantı kapandı, tek başına devam ediyorsun','kotu')}UI.ekipYenile?.()};
      r.onPeers(c=>this.dinle(c.peers),kop);r.onConnection(c=>{this.bagli=c;UI.ekipYenile?.()},kop);this.durum='hazir';this.yay({ad:this.ad,oda:0,d:null});return true})())},
  yay(o){const p=this.ns?.presence(o);p&&p.catch&&p.catch(e=>{if(!this.uy){this.uy=1;console.warn('oda yayını',e?.code,e?.message)}})},
  dinle(peers){const L=[];for(const q of peers){if(q.sameTab){this.ben=q.peer;continue}if(q.kind!='viewer')continue;const s=q.presence||{},ad=temizAd(s.ad);if(!ad)continue;const oda=typeof s.oda=='string'&&/^[a-z0-9]{4,12}$/.test(s.oda)?s.oda:null;L.push({id:q.peer,ad,oda,kat:sayi(s.kat,0,1e14),n:q.updatedAt});
      if(this.oda&&oda==this.oda&&s.d&&typeof s.d=='object')this.isle(q.peer,ad,sayi(s.kat,0,1e14),s.d,s)}
    this.lobi=L;const now=performance.now();for(const pr of this.P.values())if(L.some(q=>q.id==pr.id&&q.oda==this.oda))pr.yok=0;else pr.yok=pr.yok||now;UI.ekipYenile?.()},
  odalar(){const m=new Map();for(const q of this.lobi)if(q.oda){if(!m.has(q.oda))m.set(q.oda,[]);m.get(q.oda).push(q)}return[...m].map(([kod,u])=>({kod,u:u.sort((a,b)=>a.kat-b.kat||(a.id<b.id?-1:1))}))},
  setAd(a){this.ad=temizAd(a)||this.rastAd();if(this.ns)this.yay({ad:this.ad});Save.now()},
  rastAd:()=>ADLAR[Math.random()*ADLAR.length|0],
  // Windows sürümü: koda bağlan, odadaki biri görünene kadar bekle, sonra gir. Sonuç boşsa girildi, değilse nedeni
  async katil(kod){if(this.oda||!this.ns?.gir)return'Önce bulunduğun odadan ayrıl.';const no=this.kt=(this.kt||0)+1,t0=performance.now();await this.ns.gir(kod);while(no==this.kt&&performance.now()-t0<3e4){if(this.lobi.some(q=>q.oda==kod)){if(this.gir(kod))return'';break}await new Promise(r=>setTimeout(r,200))}
    if(no!=this.kt)return null;const dolu=this.lobi.some(q=>q.oda==kod),net=this.ns.connected();this.ns.cik();return dolu?'Oda dolu.':net?'Bu kodla açık oda bulunamadı. Kodu kontrol et, arkadaşının odası açık olsun.':'Buluşma sunucularına ulaşılamadı. İnternetini ya da güvenlik duvarını kontrol et.'},
  katilma(){this.kt=(this.kt||0)+1;if(!this.oda)this.ns?.cik?.()},
  // --- oda
  gir(kod){if(this.oda)this.ayril(true);const yeni=!kod,dolu=kod&&this.lobi.filter(q=>q.oda==kod).length;if(!this.ns||!this.ben)return false;if(dolu>=AZAMI){G.msg('Oda dolu','kotu');return false}
    if(!yeni&&G.veh&&MAK.includes(G.veh.id))this.zorlaIn();this.oda=kod||Array.from({length:7},()=>'abcdefghjkmnpqrstuvwxyz23456789'[Math.random()*31|0]).join('');this.kat=yeni?Date.now():Math.max(Date.now(),...this.lobi.filter(q=>q.oda==kod).map(q=>q.kat+1));/* saati geri olan bilgisayar kurucu sanılmasın */this.ns.gir?.(this.oda);this.t0=performance.now();this.k=0;this.dk={};this.E=[];this.Y=[];this.ya=null;this.yrd.clear();this.yerT=yeni?0:1.6;this.son='';
    for(const id of MAK){const v=Vehs.find(q=>q.id==id);if(!yeni&&v.f&&v.f.pal){const p=v.f.pal;v.f.pal=null;p.st='yer';p.v=p.vc=null;p.pos.y=groundH(p.pos.x,p.pos.z)+.01}v.ep=yeni?1:0;v.tt=yeni?this.ben:'';v.uzak=!yeni;v.oks=0}
    for(const p of G.pallets)this.kimlik(p);G.paused=false;this.dinle(this.ns.peers());this.gonder(true);G.msg(yeni?'Oda kuruldu':'Odaya katıldın','iyi');Konus.gir(this.oda);return true},
  ayril(sessiz){if(!this.oda)return;this.oda=null;Konus.cik();if(G.yolcu)this.yolcuIn(true);for(const pr of[...this.P.values()])this.cikar(pr,true);for(const id of MAK){const v=Vehs.find(q=>q.id==id);v.uzak=false;v.tt='';v.sleep=0;v.occupied=G.veh==v;if(v!=G.veh){v.thr=0;v.park=true}}for(const p of[...G.pallets]){p.tt='';p.uz=false}if(G.winch?.av)G.winch=null;if(this.ns)this.yay({oda:0,d:null});this.ns?.cik?.();if(!sessiz)G.msg('Odadan ayrıldın');UI.ekipYenile?.()},
  uyeler(){return[this.ben,...this.P.keys()]},
  kurucu(){let b=this.ben,k=this.kat;for(const p of this.P.values())if(p.kat<k||p.kat==k&&p.id<b){b=p.id;k=p.kat}return b},
  // --- kimlik
  nid(v){return v.kisi?v.kisi+(v.type=='tir'?'/t':'/d'):v.type=='tir'?this.ben+'/t':v.type=='dorse'?this.ben+'/d':v.id},
  bul(n){if(typeof n!='string')return null;const i=n.indexOf('/');if(i<0)return MAK.includes(n)?Vehs.find(v=>v.id==n):null;const k=n.slice(0,i),t=n.slice(i+1);if(k==this.ben)return Vehs.find(v=>v.type==(t=='t'?'tir':'dorse')&&!v.kisi);const p=this.P.get(k);return p?(t=='t'?p.tir:p.dorse):null},
  kimlik(p){if(p.kisi)return;p.id=this.ben+'/'+(++this.pn);p.ep=1;p.tt=this.ben;p.uz=false},
  dolu(v){if(!this.oda)return null;const n=this.nid(v);for(const p of this.P.values())if(p.b==n&&!p.y)return p;return null},
  // --- devralma
  al(v){if(!this.oda||v.kisi||v.type=='tir'||v.type=='dorse'||v.tt==this.ben)return;v.ep++;v.tt=this.ben;v.uzak=false;v.v.set(0,0,0);v.w.set(0,0,0);v.sleep=0;v.thr=v.brk=0;for(const w of v.wh)w.om=0;if(v.b)for(const k of['va','vb','vs','v1','v2','v3','ia','ib','is','i1','i2','i3'])v.b[k]=0;if(v.f){v.f.vl=v.f.vt=v.f.il=v.f.it=0;for(const p of G.pallets)if(p.st=='catal'&&p.v==v){this.tut(p);v.f.pal=p}}if(v.vn){Object.assign(v.vn,{vs:0,vb:0,ve:0,vi:0,is:0,ib:0,ie:0,ii:0,tp:null});for(const p of G.pallets)if(p.st=='vinc'&&p.vc==v)this.tut(p)}if(v.bed)v.bed.v=v.bed.i=0;this.gT=0},
  kaptir(v,k,ep){if(G.veh==v){this.zorlaIn();G.msg((this.P.get(k)?.ad||'Arkadaşın')+' senden önce bindi','kotu')}v.ep=ep;v.tt=k;v.uzak=true;v.oks=0},
  tut(p){if(!this.oda||p.tt==this.ben)return;p.ep++;p.tt=this.ben;p.uz=false;p.vx=p.vz=0},
  zorlaIn(){Kapi.iptal();const v=G.veh;if(!v)return;v.v.set(0,0,0);exitV()},
  kayisli:v=>v.kisi?!!v.bag:G.strapped,
  // --- olaylar
  olay(...a){if(!this.oda)return;this.E.push({t:performance.now(),a:[++this.es,...a]});this.gT=0},
  soz(i){this.olay('soz',0,i);G.msg('Sen: '+SOZ[i])},
  olayGel(pr,[,t,k,a,b]){if(t=='soz'){const s=SOZ[a|0];if(!s)return;pr.soz=s;pr.sozT=5;G.msg(pr.ad+': '+s);Snd.tone(740,990,.16,'sine',.1)}
    else if(t=='kpr')Kopru.olay(pr,k,a);else if(t=='kpt')Kopru.tumuGel(pr,a);else if(k!==this.ben)return;else if(t=='odul'){const n=Math.round(sayi(a,0,9000));if(!n)return;G.money+=n;Snd.cash();G.msg(`Yardım payın geldi: ${UI.para(n)} (${pr.ad})`,'iyi');Save.now()}
    else if(t=='kes'||t=='dal')Devrik.olay(pr,t,a,b);else if(t=='kayis'){const o=!!a;if(o==G.strapped)return;const d=Vehs.find(v=>v.type=='dorse');if(o&&!(d.cargoM>0))return;G.strapped=o;Snd.ratchet();G.msg(pr.ad+(o?' yükünü bağladı':' kayışları çözdü'),o?'iyi':'')}},
  // sipariş bitince yardım edenlere pay
  odul(pay){const L=[...this.yrd].filter(k=>this.P.has(k));this.yrd.clear();if(!this.oda||!L.length)return;const n=Math.round(pay*(L.length>1?.3:.4)/10)*10;for(const k of L)this.olay('odul',k,n);G.msg('Yardım edenlere pay gitti: '+L.map(k=>this.P.get(k).ad).join(', '),'iyi')},
  // --- mıcır: ortak kasaya dökülen ve yığın değişimleri
  dokuldu(x,z,q){if(!this.oda)return;for(const s in ZONES)if(ZONES[s].grav){const Z=zoneOf(s,'grav');if(Math.hypot(x-Z.x,z-Z.z)<Z.r+3)this.dk[s]=(this.dk[s]||0)+q}},
  yigin(x,z,r,v,ma){if(!this.oda||!v)return;const a=this.ya;if(a&&a.r==r&&a.v*v>0&&Math.hypot(a.x-x,a.z-z)<.7){a.v+=v;return}this.yiginAt();this.ya={x,z,r,v,ma,t:performance.now()}},
  yiginAt(){const a=this.ya;if(!a)return;this.ya=null;if(Math.abs(a.v)<1e-3)return;this.Y.push([++this.ys,r2(a.x),r2(a.z),a.r,r3(a.v),Math.max(0,MNO.indexOf(a.ma))]);while(this.Y.length>12)this.Y.shift()},
  yiginGel(x,z,r,v,ma){let p=W.piles.find(p=>Math.abs(x-p.x)<p.S/2-.5&&Math.abs(z-p.z)<p.S/2-.5);if(!p&&v>0&&W.piles.length<60){p=new Pile(x,z,10,G.scene,MNO[ma]||'cakil');p.dk=1}if(p)p.mod(x,z,r,v)},
  // --- paketle
  kod(v,id){const e=v.b||v.bed||v.f,fl=(v.on||v.crank>0?1:0)|(v.park?2:0)|(v.brk>.05&&v.occupied?4:0)|((v.lights|0)&3)<<3|(v.haz?32:0)|(v.sel=='D'?64:v.sel=='R'?128:0)|(v.occupied?256:0)|(v.diff?512:0)|(v.awd?1024:0)|(v.low?4096:0)|(this.korna&&v==G.veh?2048:0);
    const a=[id,v.ep||0,r3(v.pos.x),r3(v.pos.y),r3(v.pos.z),r4(v.q.x),r4(v.q.y),r4(v.q.z),r4(v.q.w),r2(v.steer),r2(Math.min(12,v.avgSlip||0)),Math.round(v.rpm),r2(v.load),fl,r2(v.mud),Math.round(v.fuel),r2(v.dmg)];
    if(v.bed)a.push(r3(e.a),r2(e.fill),MNO.indexOf(e.t),Object.keys(KAMYONLAR).indexOf(v.kod),G.paint?.['kam_'+v.kod]?parseInt(G.paint['kam_'+v.kod].slice(1),16)+1:0);else if(v.f)a.push(r3(e.lift),r3(e.tilt));else if(v.type=='exc')a.push(r3(e.slew),r3(e.boom),r3(e.stick),r3(e.buck),r2(e.fill),MNO.indexOf(e.t));else if(v.vn){const c=v.vn;a.push(r3(c.slew),r3(c.boom),r3(c.ext),r3(c.ip),r2(c.sx),r2(c.sz))}return a},
  paket(){const tir=Vehs[0],d=Vehs[1],s=[this.kod(tir,'t'),this.kod(d,'d')],uyur=[];for(const id of MAK){const v=Vehs.find(q=>q.id==id);if(v.tt==this.ben){const c=this.kod(v,id);v==G.veh?s.splice(2,0,c):(!v.asleep&&s.length<11?s:uyur).push(c)}}for(let i=0;i<3&&i<uyur.length&&s.length<9;i++)s.push(uyur[((performance.now()/700|0)*3+i)%uyur.length])
    const now=performance.now();if(this.ya&&now-this.ya.t>220)this.yiginAt();this.E=this.E.filter(e=>now-e.t<15000).slice(-8);
    const p=[],o=[];for(const q of G.pallets){if(!q.kisi){if(!q.id||!q.id.startsWith(this.ben+'/'))this.kimlik(q);o.push(+q.id.split('/')[1])}if(q.tt==this.ben&&p.length<18){const r=q.st=='deck'||q.st=='catal';p.push([q.id,PTUR.indexOf(q.t),q.ep,q.st=='deck'?1:q.st=='catal'?2:q.st=='hava'?3:q.st=='vinc'?4:0,r?this.nid(q.v):q.st=='vinc'?this.nid(q.vc):0,...(r?[q.lx,q.ly,q.lz,q.la]:[q.pos.x,q.pos.y,q.pos.z,q.a]).map(r3),r2(q.dmg)])}}
    const b=G.veh||G.yolcu,j=G.job,w=G.winch,D={m:[r2(Me.pos.x),r2(Me.pos.y),r2(Me.pos.z),r2(Me.a),Math.max(0,ANIM.indexOf(Me.b.cur)),Yolda.durum()],b:b?this.nid(b):0,y:G.yolcu?1:0,tr:[tir.kod,G.paint?.['tir_'+tir.kod]||0,G.strapped?1:0,Gelis.kod(tir.kod)],s,p,o,e:this.E.map(e=>e.a),k:r3(this.k),dk:Object.fromEntries(Object.entries(this.dk).map(([k,v])=>[k,r3(v)])),g:this.Y,dv:Devrik.paket(),lt:Teker.paket(),is:j?[j.t,j.to,j.kg?j.on|0:r2(j.del),j.n]:0};
    if(w)D.w=w.av&&!w.av.npc?[this.nid(w.v),this.nid(w.av),...w.al.toArray().map(r2),r2(w.len),Math.round(w.f||0)]:[this.nid(w.v),0,r2(w.x),r2(w.y),r2(w.z),r2(w.len),w.el?1:0,Math.round(w.f||0)];const kz=Yolda.kz;if(kz)D.kz=[r2(kz.x),r2(kz.y),r2(kz.z),r2(kz.a),r2(kz.h)];if(Kapi.b)D.kp=[this.nid(Kapi.b.v),Kapi.b.s,Kapi.o.kapi?1:0];if(Yolda.kum&&G.tus&&!G.winch){const h=Yolda.hedefK();if(h&&h.n)D.km=[h.n,G.tus]}
    if(this.kurucu()==this.ben){D.hv=[r2(Sky.hour),r2(Sky.cloud),r2(W.rain),r3(W.wet),r2(Hava.sis),r2(Hava.yag),r2(Hava.kr)];if(Trafik.L.length)D.tf=Trafik.paket()}{const h=Hasar.paket(tir,d,Vehs.find(v=>v.id=='kamyon'&&v.tt==this.ben));if(h)D.hs=h}return D},
  gonder(z){if(!this.oda||!this.ns)return;const D=this.paket();let j=JSON.stringify(D);if(!z&&j==this.son&&this.sT<1)return;this.son=j;this.sT=0;if(j.length>3700){if(j.length>4300)delete D.hs;const uz=()=>JSON.stringify(D).length>3700;D.g=D.g.slice(-4);if(uz())delete D.hs;if(uz())delete D.tf;while(D.s.length>6&&uz())D.s.pop();while(D.p.length&&uz())D.p.pop();while(D.e.length>1&&uz())D.e.shift()}D.t=Date.now();this.yay({ad:this.ad,oda:this.oda,kat:this.kat,d:D})},
  // --- gelen paket
  isle(id,ad,kat,D,ham){let pr=this.P.get(id);if(pr&&pr.ham===ham)return;const t=sayi(D.t,0,1e14),yeniP=!pr;if(!pr){if(this.P.size>=AZAMI-1)return;pr={id,ad,kat,buf:[],off:null,jit:20,gec:160,renk:RENK[this.P.size%RENK.length],es:-1,ys:-1,k:0,dk:{},o:new Set(),adam:null};this.P.set(id,pr);const sonra=kat>this.kat;if(sonra)setTimeout(()=>{if(this.oda&&this.P.has(id)&&this.kurucu()==this.ben)Kopru.tumu()},3000);
        const L=a=>Array.isArray(a)&&a.length?sayi(a[a.length-1]?.[0]):0;pr.es=sonra?0:L(D.e);pr.ys=sonra?0:L(D.g);if(!sonra){pr.k=sayi(D.k);pr.dk={...(D.dk||{})}}if(sonra)G.msg(ad+' odaya katıldı','iyi');this.kurArac(pr)}
    pr.ham=ham;pr.ad=ad;pr.kat=kat;pr.yok=0;if(pr.buf.length&&t<=pr.buf[pr.buf.length-1].t)return;
    const lag=Date.now()-t;pr.off=pr.off==null?lag:Math.min(pr.off+.4,lag);pr.jit=Math.max(pr.jit*.96,lag-pr.off);pr.gel=performance.now();
    // araçlar
    const s=new Map();for(const a of Array.isArray(D.s)?D.s.slice(0,16):[]){if(!Array.isArray(a)||a.length<17||a.length>23||!a.slice(1).every(Number.isFinite)||Math.abs(a[2])>WS/2+99||Math.abs(a[4])>WS/2+99)continue;const q=Math.hypot(a[5],a[6],a[7],a[8]);if(q<.5)continue;const k=a[0];if(k!='t'&&k!='d'){if(!MAK.includes(k))continue;const v=Vehs.find(v=>v.id==k),ep=a[1];if(v.tt!=id&&(ep>v.ep||ep==v.ep&&(!v.tt||id<v.tt)))this.kaptir(v,id,ep);else if(v.tt==id)v.ep=ep}s.set(k,a)}
    pr.buf.push({t,s});if(pr.buf.length>24)pr.buf.shift();
    pr.m=Array.isArray(D.m)&&D.m.every(Number.isFinite)?D.m:pr.m;const b=typeof D.b=='string'?D.b:0;if(b!=pr.b){pr.b=b;const v=this.bul(b);}pr.y=!!D.y;pr.kp=Array.isArray(D.kp)&&typeof D.kp[0]=='string'&&D.kp[2]===1?[D.kp[0],D.kp[1]<0?-1:1]:0;
    if(Array.isArray(D.tr)){const k=var_(TIRLAR,D.tr[0])?D.tr[0]:'emektar',c=/^#[0-9a-f]{6}$/i.test(D.tr[1])?D.tr[1]:0;pr.dorse.bag=!!D.tr[2];{const g=D.tr[3]|0;if(pr.gls!==g){pr.gls=g;pr.tir.gls=Gelis.coz(g);if(pr.kod==k&&pr.tir.dis)Gelis.yenile(pr.tir)}}if(pr.kod!=k)this.tirGiy(pr,k,c);else if(pr.boya!==c){pr.boya=c;if(pr.tir.fm)Tir.renk(pr.tir,c)}}
    Devrik.gel(pr,D.dv);Trafik.gel(pr,D.tf);Teker.gel(pr,D.lt);Hasar.gel(pr,D.hs);pr.is=Array.isArray(D.is)&&var_(YUK,D.is[0])&&var_(SITES,D.is[1])?D.is:0;pr.w=Array.isArray(D.w)&&D.w.slice(2).every(Number.isFinite)?D.w:0;pr.wel=pr.w&&!pr.w[1]?pr.w[6]|0:0;pr.gf=pr.w?(pr.w[1]?pr.w[6]:pr.w[7])||0:0;pr.el=pr.m?pr.m[5]|0:0;pr.kz=Array.isArray(D.kz)&&D.kz.length==5&&D.kz.every(Number.isFinite)?{x:D.kz[0],y:D.kz[1],z:D.kz[2],a:D.kz[3],h:clamp(D.kz[4],0,1.2)}:0;pr.km=Array.isArray(D.km)&&typeof D.km[0]=='string'?[D.km[0],Math.sign(sayi(D.km[1]))]:0;pr.hv=Array.isArray(D.hv)&&(D.hv.length==4||D.hv.length==7)&&D.hv.every(Number.isFinite)?D.hv:0;
    this.paletGel(pr,D);
    for(const e of Array.isArray(D.e)?D.e:[])if(Array.isArray(e)&&e[0]>pr.es){pr.es=e[0];this.olayGel(pr,e)}
    for(const g of Array.isArray(D.g)?D.g:[])if(Array.isArray(g)&&(g.length==5||g.length==6)&&g.every(Number.isFinite)&&g[0]>pr.ys){pr.ys=g[0];this.yiginGel(g[1],g[2],clamp(g[3],.3,2),clamp(g[4],-4,4),g[5]|0)}
    const j=G.job,grav=j&&!j.kg,dk=sayi(D.k)-pr.k;pr.k=sayi(D.k);if(dk>0&&dk<20){const v=Vehs.find(v=>v.id=='kamyon');if(v.tt==this.ben)Kamyon.ekle(v,dk,v.d.ks.hz+v.d.ks.L*(.25+.5*Math.random()),this.bul(pr.b)?.b?.t||v.bed.t);if(grav)this.yrd.add(id)}
    for(const k in D.dk&&typeof D.dk=='object'?D.dk:{}){if(!var_(SITES,k))continue;const n=sayi(D.dk[k]),q=n-(pr.dk[k]||0);pr.dk[k]=n;if(q>0&&q<20&&grav&&j.to==k){j.st='yol';j.del+=q;this.yrd.add(id)}}
    if(yeniP)UI.ekipYenile?.()},
  paletGel(pr,D){if(Array.isArray(D.o))pr.o=new Set(D.o.slice(0,40).map(n=>pr.id+'/'+n));let deg=false;for(const p of[...G.pallets])if(p.kisi==pr.id&&!pr.o.has(p.id)){p.remove();deg=true}
    for(const a of Array.isArray(D.p)?D.p.slice(0,20):[]){if(!Array.isArray(a)||a.length!=10||typeof a[0]!='string'||![1,2,3,5,6,7,8,9].every(i=>Number.isFinite(a[i])))continue;const[id,ti,ep,st,vn,x,y,z,la,dm]=a,ow=id.split('/')[0];let p=G.pallets.find(q=>q.id==id);
      if(!p){if(ow==this.ben||!PTUR[ti]||st!=1&&st!=2&&Math.abs(x)>WS/2+99)continue;const op=ow==pr.id?pr:this.P.get(ow);if(!op||!op.o.has(id)||G.pallets.length>60)continue;p=new Pallet(PTUR[ti],0,0,0,null);p.id=id;p.kisi=ow;p.ep=0;p.tt='';p.uz=true;deg=true}
      if(!(ep>p.ep||ep==p.ep&&(p.tt==pr.id||!p.tt||pr.id<p.tt)))continue;if(p.tt!=pr.id){if(!p.kisi&&G.job&&p.job==G.job&&st==2)this.yrd.add(pr.id);if(p.tt==this.ben)for(const v of Vehs)if(v.f&&v.f.pal==p)v.f.pal=null}
      p.ep=ep;p.tt=pr.id;p.uz=true;p.dmg=clamp(dm);const S=['yer','deck','catal','hava','vinc'][st]||'yer',v=st==1||st==2?this.bul(vn):null;p.vc=st==4?this.bul(vn):null;
      if(st==1&&!v?.d.deck||st==2&&!v?.f)continue;if(S!=p.st||v!=p.v)deg=true;const kay=S!=p.st||v!=p.v;p.st=S;p.v=v;if(v){p.hd=[x,y,z,la];if(kay)[p.lx,p.ly,p.lz,p.la]=p.hd}else{p.hd=[x,y,z,la];if(kay||Math.hypot(p.pos.x-x,p.pos.z-z)>4){p.pos.set(x,y,z);p.a=la}}}
    if(deg)deckMass()},
  // --- uzak oyuncunun tırı
  kurArac(pr){const mk=t=>{const v=new Vehicle(pr.id+t,t,Tir.P,Tir.P,G.scene);v.uzak=true;v.kisi=pr.id;v.root.visible=false;v.pos.set(0,-500,0);return v};pr.tir=mk('tir');pr.dorse=mk('dorse');pr.tir.trailer=pr.dorse;pr.dorse.root.visible=false},
  async tirGiy(pr,k,c){pr.kod=k;pr.boya=c;const v=pr.tir;Tir.govde(v,k);if(v.icn&&!v.kb)Kabin.kur(v);try{await Tir.giydir(v,k,0,()=>v.sil||pr.kod!=k);if(!v.sil&&pr.kod==k){Tir.renk(v,pr.boya);Tir.temizle()}}catch(e){console.warn('uzak tır',e);if(k!='emektar'&&!v.sil)this.tirGiy(pr,'emektar',c)}},
  // ortak kamyon: kullananın modeli ve boyası
  kamGiy(v,i,c){const k=Object.keys(KAMYONLAR)[i];if(!k||v.gyT>G.t)return;if(v.kod!=k){v.gyT=G.t+4;Kamyon.giydir(v,k).then(()=>{v.kcR=null;if(Kabin.S)Kabin.degis(v,KAMYONLAR[k].kn)}).catch(e=>console.warn('kamyon',e))}else if(v.kcR!==c){v.kcR=c;Tir.renk(v,c?'#'+(c-1&0xffffff).toString(16).padStart(6,'0'):'')}},
  silArac(v){v.sil=1;const i=Vehs.indexOf(v);if(i>=0)Vehs.splice(i,1);G.scene.remove(v.root);for(const m of[v.mat,v.wmat,v.fm,v.fw])m?.dispose()},
  cikar(pr,ses){if(G.yolcu&&(G.yolcu.kisi==pr.id))this.yolcuIn(true);this.P.delete(pr.id);if(G.winch?.av?.kisi==pr.id)G.winch=null;
    for(const p of[...G.pallets]){if(p.kisi==pr.id){p.remove();continue}if(p.v?.kisi==pr.id||p.tt==pr.id&&(p.st=='hava'||p.st=='vinc')){p.sync();p.st='yer';p.v=p.vc=null;p.pos.y=groundH(p.pos.x,p.pos.z)+.01;if(!p.kisi)this.tut(p)}if(p.tt==pr.id){if(!p.kisi)this.tut(p);else p.tt=''}}
    this.silArac(pr.tir);this.silArac(pr.dorse);Tir.temizle();if(pr.adam)pr.adam.o.parent?.remove(pr.adam.o);if(pr.hat){G.scene.remove(pr.hat);pr.hat.geometry.dispose()}for(const m of[pr.kzm,pr.bal,pr.kmm])if(m)G.scene.remove(m);pr.et?.remove();Konus.sil(pr.id);Snd.kornaU(pr,false);deckMass();if(!ses)G.msg(pr.ad+' ayrıldı');UI.ekipYenile?.()},
  // --- her kare
  update(dt){const y=G.yolcu;if(!this.oda)return;this.gT-=dt;this.sT+=dt;const now=performance.now();
    for(const pr of[...this.P.values()]){if(pr.yok&&now-pr.yok>4500){this.cikar(pr);continue}this.oynat(pr,dt);this.kisi(pr,dt)}
    Konus.kare(dt);
    // sahipsiz ortak araç: en küçük kimlik üstlenir
    this.oT=(this.oT||0)-dt;if(this.oT<0){this.oT=.5;const L=this.uyeler().sort();for(const id of MAK){const v=Vehs.find(q=>q.id==id);if(L.includes(v.tt)){v.oks=0;continue}v.oks=(v.oks||0)+.5;if(v.oks>3&&L[0]==this.ben&&now-this.t0>3500)this.al(v)}for(const p of G.pallets)if(!L.includes(p.tt)){if(!p.kisi)this.tut(p);else if(p.kisi&&this.P.has(p.kisi)&&L[0]==this.ben&&p.st=='yer')this.tut(p)}}
    if(this.yerT>0&&(this.yerT-=dt)<=0)this.yerAyir();
    for(const v of Vehs)if(v.uzak&&v.f)v.f.pal=null;const d=Vehs[1];
    for(const p of G.pallets){if(!p.uz)continue;if(p.st=='catal'&&p.v?.f)p.v.f.pal=p;const h=p.hd;if(!h)continue;const k=1-Math.exp(-12*dt);if(p.v){p.lx+=(h[0]-p.lx)*k;p.ly+=(h[1]-p.ly)*k;p.lz+=(h[2]-p.lz)*k;p.la+=wrapA(h[3]-p.la)*k}else{p.pos.x+=(h[0]-p.pos.x)*k;p.pos.y+=(h[1]-p.pos.y)*k;p.pos.z+=(h[2]-p.pos.z)*k;p.a+=wrapA(h[3]-p.a)*k}
      if(p.st=='deck'&&p.v==d&&(G.strapped||Vehs[0].v.length()>.4))this.tut(p)}
    if(y){if(y.sil)this.yolcuIn(true);else Me.pos.set(y.pos.x,y.pos.y-1,y.pos.z)}
    const w=G.winch;if(w&&w.av&&(w.av.sil||w.av.root.visible===false))G.winch=null;
    if(this.gT<=0){this.gT=.075;this.gonder()}},
  oynat(pr,dt){const B=pr.buf,n=B.length;if(!n)return;pr.gec=damp(pr.gec,clamp(95+pr.jit*1.25,130,420),1.5,dt);const rt=Date.now()-pr.off-pr.gec;let i=n-1;while(i>0&&B[i-1].t>rt)i--;let a=B[Math.max(0,i-1)],b=B[i],T=b.t-a.t,u=T>0?(rt-a.t)/T:1;if(i==n-1&&u>1)u=T<450?Math.min(u,1+Math.min(260,rt-b.t)/T):1;u=Math.max(0,u);
    const git=(v,k)=>{const q=b.s.get(k),p=a.s.get(k)||q;if(q)this.uygula(v,p,q,u,T/1000,dt)};git(pr.tir,'t');git(pr.dorse,'d');for(const id of MAK){const v=Vehs.find(q=>q.id==id);if(v.uzak&&v.tt==pr.id)git(v,id)}},
  uygula(v,p,q,u,T,dt){const x=_a1.set(p[2],p[3],p[4]),y=_a2.set(q[2],q[3],q[4]),at=x.distanceTo(y)>12||T>2,L=(i)=>lerp(p[i],q[i],Math.min(1,at?1:u));if(at)x.copy(y);
    const ilk=!v.gordu;v.gordu=1;v.pos.copy(x).lerp(y,u);_aq.set(p[5],p[6],p[7],p[8]).normalize();_aq2.set(q[5],q[6],q[7],q[8]).normalize();if(at)_aq.copy(_aq2);v.q.copy(_aq).slerp(_aq2,Math.min(u,1.25)).normalize();v.R.setFromMatrix4(_m1.makeRotationFromQuaternion(v.q));
    if(T>.01&&T<.45&&!at)_a3.subVectors(y,x).divideScalar(T);else _a3.set(0,0,0);if(ilk)v.v.copy(_a3);else v.v.lerp(_a3,1-Math.exp(-14*dt));v.w.set(0,0,0);v.sleep=v.v.lengthSq()<.0025?2:0;
    v.steer=L(9);v.steerT=0;v.avgSlip=L(10);v.rpm=L(11);v.load=L(12);v.mud=clamp(q[14]);v.fuel=q[15];if(v.fuel<0)v.fuel=0;v.dmg=clamp(q[16]);const f=q[13]|0;v.on=!!(f&1);v.crank=0;v.park=!!(f&2);v.brk=f&4?1:0;v.lights=f>>3&3;v.haz=!!(f&32);v.sel=f&64?'D':f&128?'R':'N';v.occupied=!!(f&256);v.diff=!!(f&512);v.awd=!!(f&1024);v.low=!!(f&4096);v.kor=!!(f&2048);
    if(v.bed){v.bed.a=clamp(L(17),0,.9);v.bed.t=MNO[q[19]]||v.bed.t;v.bed.fill=clamp(q[18],0,20);Kamyon.kutle(v);if(v.id=='kamyon')this.kamGiy(v,q[20],q[21])}else if(v.f){v.f.lift=clamp(L(17),0,3);v.f.tilt=clamp(L(18),-.2,.2)}else if(v.type=='exc'){v.b.slew=L(17);v.b.boom=L(18);v.b.stick=L(19);v.b.buck=L(20);v.b.fill=clamp(q[21]||0,0,v.b.cap);v.b.t=MNO[q[22]]||v.b.t}else if(v.vn){const c=v.vn;c.slew=clamp(L(17),-PI,PI);c.boom=clamp(L(18),.05,1.4);c.ext=clamp(L(19));c.ip=clamp(L(20),1,26);c.sx=L(21)||0;c.sz=L(22)||0}
    if(v.kisi&&!v.root.visible&&(v.type=='dorse'||v.fm))v.root.visible=true;
    // tekerler: zemine oturt, dönüş ve kayma ize/çamura yansısın
    const e=v.R.elements,uz=v.pos.distanceToSquared(Me.pos)>22500,dir=v.sel=='R'?-1:1;for(const w of v.wh){const c=v.toW(_a3.set(w.x,w.r,w.z),_a3),vl=v.v.x*e[6]+v.v.y*e[7]+v.v.z*e[8];w.st=w.stF*v.steer*(v.d.steer||0);w.vl=vl;w.vt=0;const dr=w.drv||v.awd&&w.stF;w.slip=dr?v.avgSlip*dir:0;w.om=(vl+w.slip)/w.r;w.skid=0;if(uz){w.contact=false;w.comp=damp(w.comp,0,8,dt);continue}
      const g=ground(c.x,c.z),s=g.h+w.r-c.y;w.mud=g.mud;w.surf=g.surf;w.water=g.water;w.contact=s>-.2;w.comp=damp(w.comp,clamp(s,-.24,.26),20,dt);w.N=v.mass*G9/v.nW;w.cx=c.x;w.cy=g.h;w.cz=c.z}},
  kisi(pr,dt){const v=this.bul(pr.b),m=pr.m;if(!pr.adam&&m){pr.adam=Me.mk(Me.src.sofor?'sofor':'isci8');G.scene.add(pr.adam.o);pr.adam.o.position.set(m[0],m[1],m[2])}if(pr.kp){const q=this.bul(pr.kp[0]);if(q)Kapi.tut(q,pr.kp[1],.25)}const A=pr.adam;if(!A)return;const o=A.o,cam=Main.cam;
    if(v){const p=v.n.exc_house||v.root;if(o.parent!=p){p.add(o);o.position.set(...v.d.seat);if(pr.y)o.position.x*=-1;o.rotation.set(0,0,0);A.play('sit',0)}o.visible=!v.fm;pr.pos=(pr.pos||V3()).copy(v.pos)}
    else if(m){if(o.parent!=G.scene){G.scene.add(o);o.position.set(m[0],m[1],m[2]);o.rotation.set(0,m[3],0)}const h=Math.hypot(m[0]-o.position.x,m[2]-o.position.z),k=h>8?1:1-Math.exp(-9*dt);_a1.copy(o.position);o.position.lerp(_a2.set(m[0],m[1],m[2]),k);o.rotation.y+=wrapA(m[3]-o.rotation.y)*(1-Math.exp(-10*dt));A.play(ANIM[m[4]]||'idle');o.visible=true;pr.pos=(pr.pos||V3()).copy(o.position)}
    if(!pr.pos)return;const D=pr.pos.distanceTo(cam.position);if(D<120&&o.visible)A.mx.update(dt);
    Snd.kornaU(pr,!!(v&&v.kor&&!pr.y),v,D);
    // ad etiketi
    let t=pr.et;if(!t){t=pr.et=document.createElement('div');t.className='ad';t.append(document.createElement('b'),document.createElement('span'));$('#adlar').append(t);t.style.setProperty('--c',pr.renk)}
    if(pr.sozT>0)pr.sozT-=dt;const q=_a1.copy(pr.pos);q.y+=v?(v.fm?3.3:2.3):2.15;q.project(cam);const g=q.z<1&&Math.abs(q.x)<1.05&&Math.abs(q.y)<1.05&&D<700&&(!v||G.yolcu!==v);t.hidden=!g;if(g){t.style.transform=`translate(${(q.x*.5+.5)*UI.W}px,${(.5-q.y*.5)*UI.H}px) translate(-50%,-100%)`;const s=pr.ad,n=pr.sozT>0?pr.soz:D>45?(D>950?(D/1000).toFixed(1).replace('.',',')+' km':Math.round(D/10)*10+' m'):performance.now()-pr.gel>7000?'beklemede':'';if(t.firstChild.textContent!=s)t.firstChild.textContent=s;if(t.lastChild.textContent!=n)t.lastChild.textContent=n}
    // uzaktaki vinç halatı
    const w=pr.w,wv=w&&this.bul(w[0]);if(wv&&D<160){if(!pr.hat){pr.hat=new Halat();G.scene.add(pr.hat)}const p=vincN(wv,_a2),av=w[1]?this.bul(w[1]):null,k=av?av.toW(_a3.set(w[2],w[3],w[4]),_a3):_a3.set(w[2],w[3],w[4]);pr.hat.visible=true;pr.hx=k.x;pr.hz=k.z;pr.hat.ciz({px:p.x,py:p.y,pz:p.z,x:k.x,y:k.y,z:k.z,len:w[5],f:w[1]?w[6]:w[7]})}else if(pr.hat)pr.hat.visible=false;
    const z=pr.kz;if(z&&!pr.kzm){pr.kzm=Yolda.mesh('t_kazik');G.scene.add(pr.kzm)}if(pr.kzm){pr.kzm.visible=!!z;if(z){pr.kh2=damp(pr.kh2??z.h,z.h,8,dt);z.hz=pr.kh2;pr.kzm.position.set(z.x,z.y+pr.kh2,z.z);pr.kzm.rotation.set(-.12*Math.cos(z.a),0,.12*Math.sin(z.a),'YXZ')}}},
  // arkadaşın vinci benim aracıma bağlıysa halattaki gerçek gerilim (onun ölçtüğü) beni de çeker; süzgeç gecikme salınımını önler
  cekme(h){for(const pr of this.P.values()){const w=pr.w;if(!w||!w[1]){pr.ger=0;pr.hl=null;continue}const v=this.bul(w[1]),k=this.bul(w[0]);if(!v||!k||v.uzak)continue;const a=v.toW(_a1.set(w[2],w[3],w[4]),_a1),p=vincN(k,_a2),dx=p.x-a.x,dy=p.y-a.y,dz=p.z-a.z,d=Math.hypot(dx,dy,dz);
    // gerilim kendi taze konumumuzla hesaplanır: ağdan gecikmeli gelen kuvvet çekeni ileri geri sallıyordu
    pr.hl=damp(pr.hl??w[5],w[5],6,h);const s=d-pr.hl,g=s>0?clamp(s*65e3+((k.v.x-v.v.x)*dx+(k.v.z-v.v.z)*dz)/Math.max(d,.5)*26e3,0,110e3):0;pr.ger=damp(pr.ger||0,g,18,h);if(d<.5||pr.ger<200||v.asleep&&pr.ger<4000)continue;const f=pr.ger/d;v.sleep=0;v[v.bat?'yedT':'cekT']=.4;v.v.addScaledVector(_v1.set(dx,dy*.4,dz),f*h/v.mass);const r=_v2.set(a.x-v.pos.x,a.y-v.pos.y,a.z-v.pos.z);v.invI(_v3.crossVectors(r,_v1.multiplyScalar(f)),_v4);v.w.addScaledVector(_v4,h*.5)}},
  // hava ve saat oda kurucusundan
  hava(){if(!this.oda)return false;const k=this.kurucu();if(k==this.ben)return false;const h=this.P.get(k)?.hv;if(!h)return false;let d=(h[0]-Sky.hour+36)%24-12;if(Math.abs(d)>.03)Sky.hour=(Sky.hour+(Math.abs(d)>.5?d:d*.05)+24)%24;Sky.cloud=lerp(Sky.cloud,clamp(h[1]),.05);W.rain=lerp(W.rain,clamp(h[2]),.05);W.wet=lerp(W.wet,clamp(h[3]),.05);if(h.length>6){Hava.sis=lerp(Hava.sis,clamp(h[4]),.05);Hava.yag=lerp(Hava.yag,clamp(h[5]),.05);Hava.kr=lerp(Hava.kr,clamp(h[6]),.05)}return true},
  // --- yolcu
  yolcuBin(v){if(G.veh||G.yolcu)return;G.yolcu=v;const o=Me.b.o;v.root.add(o);o.position.set(-v.d.seat[0],v.d.seat[1],v.d.seat[2]);o.rotation.set(0,0,0);G.camB=1;G.lookT=0;Kam.al();UI.mode();G.msg('Yolcu koltuğundasın');this.gT=0},
  yolcuIn(z){const v=G.yolcu;if(!v)return;if(!z&&v.v.length()>1.5){G.msg('Tır durunca inebilirsin','kotu');return}G.yolcu=null;const d=v.d.door,p=v.toW(_t1.set(-d[0],.2,d[1]),_t1);Me.pos.set(p.x,groundH(p.x,p.z),p.z);const f=v.fwd;Me.a=Math.atan2(f.x,f.z)-PI/2;Me.v=0;G.yaw=Me.a+PI;G.scene.add(Me.b.o);G.camB=1;UI.mode();this.gT=0},
  koltukBos(v){const n=this.nid(v);for(const p of this.P.values())if(p.b==n&&p.y)return false;return true},
  // --- ışınlanma
  ayakta(){Kapi.iptal();if(G.yolcu)this.yolcuIn(true);if(G.veh){if(G.veh.v.length()>1.2){G.msg('Önce dur','kotu');return false}exitV()}return true},
  git(x,z,a){Me.pos.set(x,groundH(x,z),z);Me.a=a;Me.v=0;G.yaw=a+PI;G.camB=1;Me.b.o.position.copy(Me.pos)},
  yanina(id){const pr=this.P.get(id);if(!pr||!pr.pos||!this.ayakta())return;const v=this.bul(pr.b);if(v){const d=v.d.door,p=v.toW(_t1.set(-d[0]-.9,.2,d[1]),_t1),f=v.fwd;this.git(p.x,p.z,Math.atan2(f.x,f.z)+PI/2)}else this.git(pr.pos.x+1.6,pr.pos.z+.8,-PI/2)},
  tirima(){if(!this.ayakta())return;const v=Vehs[0],p=doorPos(v,_t1),f=v.fwd,a=Math.atan2(f.x,f.z);this.git(p.x+Math.cos(a)*.6,p.z-Math.sin(a)*.6,a-PI/2)},
  // aynı yerde doğan tırları ayır: sonradan gelen boş yere geçer
  yerUygun(x,z,a){const t=Vehs[0],d=Vehs[1],s=Math.sin(a),c=Math.cos(a),K=(b,o)=>({x:x+s*(b[1]+o)+c*b[0],z:z+c*(b[1]+o)-s*b[0],s,c,hw:b[2]+.5,hl:b[3]+.5}),L=[K(t.d.box[0],0),K(d.d.box[0],t.d.hitch[2]-d.d.pin[2])],o={};for(const b of L){for(const c of Col.near(b.x,b.z,Math.hypot(b.hw,b.hl)+1,[])){if(c.r){const u=(c.x-b.x)*b.c-(c.z-b.z)*b.s,w=(c.x-b.x)*b.s+(c.z-b.z)*b.c;if(Math.abs(u)<b.hw+c.r&&Math.abs(w)<b.hl+c.r)return false}else if(sat(b,c,o))return false}
      for(const v of Vehs)if(v!=t&&v!=d&&(!v.kisi||v.gordu)&&Math.hypot(v.pos.x-b.x,v.pos.z-b.z)<20)for(const q of v.d.box)if(sat(b,boxOf(v,q,{}),o))return false;for(const p of G.pallets)if(p.st=='yer'&&Math.hypot(p.pos.x-b.x,p.pos.z-b.z)<b.hl&&sat(b,{x:p.pos.x,z:p.pos.z,s:0,c:1,hw:.7,hl:.7},o))return false;for(const p of W.piles)if(Math.hypot(p.x-b.x,p.z-b.z)<p.S/2+b.hl)return false}return true},
  yerAyir(){const t=Vehs[0],d=Vehs[1],o={},cak=[t,d].some(v=>v.d.box.some(b=>{const A={...boxOf(v,b,{})};return Vehs.some(q=>q.kisi&&q.gordu&&Math.hypot(q.pos.x-v.pos.x,q.pos.z-v.pos.z)<20&&q.d.box.some(c=>sat(A,boxOf(q,c,{}),o)))}));if(!cak||G.veh==t&&t.v.length()>2)return;let S=null,b=1e9;for(const k in SITES){const s=SITES[k],q=Math.hypot(t.pos.x-s.x,t.pos.z-s.z);if(q<b){b=q;S=s}}
    const f=t.fwd,a0=Math.atan2(f.x,f.z);b=1e9;let N=null;for(let i=-9;i<=9;i++)for(let j=-9;j<=9;j++)for(let r=0;r<4;r++){const x=S.x+i*5,z=S.z+j*5,a=a0+r*PI/2;if(Math.hypot(i*5,j*5)>S.r-10||Math.hypot(x-Math.sin(a)*12-S.x,z-Math.cos(a)*12-S.z)>S.r-6)continue;const q=Math.hypot(x-t.pos.x,z-t.pos.z)+r*3;if(q<b&&this.yerUygun(x,z,a)){b=q;N=[x,z,a]}}
    if(!N)return;const yak=!G.veh&&!G.yolcu&&Me.pos.distanceTo(t.pos)<14;t.place(...N);const p=t.toW(_a1.set(0,0,t.d.hitch[2]-d.d.pin[2]),_a1);d.place(p.x,p.z,N[2]);t.sleep=d.sleep=0;if(yak)this.tirima();G.camB=1;G.msg('Tırın boş bir yere park edildi')}
};
