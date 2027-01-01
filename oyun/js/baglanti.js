'use strict';
// ---- Windows sürümünün bağlantısı: oda koduyla birlikte oynama (tarayıcı sayfası bunu kullanmaz, orada claude.ai'nin "room" yeteneği var) ----
// 1) Buluşma: oyuncular ücretsiz, herkese açık MQTT sunucularında oda kodundan türetilen gizli bir konuda selamlaşır. Birkaç sunucuya birden bağlanılır, biri çalışsa yeter.
// 2) Doğrudan: selamlaşan iki bilgisayar WebRTC ile birbirine bağlanır, oyun verisi artık sunucudan geçmez.
// 3) Aktarma: modem doğrudan bağlantıya izin vermiyorsa veri aynı sunuculardan, daha seyrek geçer.
// Sunuculardan geçen her şey oda kodundan türetilen anahtarla şifrelidir (AES-GCM). Oda nesnesi claude.ai'nin room nesnesiyle aynı işlevleri verir; js/ag.js ikisini de aynı biçimde kullanır.
const Mqtt=class{ // yalnız gereken kadar: bağlan, abone ol, yayınla, nabız (QoS 0)
  constructor(url,konu,al,hal){Object.assign(this,{url,konu,al,hal,acik:false,bit:false,bek:1500});this.ac()}
  ac(){if(this.bit)return;let w;try{w=this.w=new WebSocket(this.url,'mqtt')}catch(e){return this.yeniden()}w.binaryType='arraybuffer';this.b=new Uint8Array(0);this.sn=performance.now();
    const id='cy'+Array.from(crypto.getRandomValues(new Uint8Array(9)),x=>'abcdefghjkmnpqrstuvwxyz23456789'[x%31]).join('');w.onopen=()=>this.yaz(0x10,[...Mqtt.s('MQTT'),4,2,0,45,...Mqtt.s(id)]);
    w.onmessage=e=>{if(this.w!=w||!(e.data instanceof ArrayBuffer))return;this.sn=performance.now();const n=new Uint8Array(e.data),o=new Uint8Array(this.b.length+n.length);o.set(this.b);o.set(n,this.b.length);this.b=o;this.coz()};
    w.onclose=()=>{if(this.w==w)this.yeniden()};this.zt=setInterval(()=>{const g=performance.now()-this.sn;if(g>(this.acik?40e3:11e3)){const q=this.w;this.yeniden();try{q.close()}catch(e){}}else if(this.acik)this.yaz(0xc0,[])},12e3)}
  yeniden(){clearInterval(this.zt);this.w=null;if(this.acik){this.acik=false;this.hal()}if(this.bit)return;clearTimeout(this.yt);this.yt=setTimeout(()=>this.ac(),this.bek);this.bek=Math.min(3e4,this.bek*1.8)}
  static s(t){const b=new TextEncoder().encode(t);return[b.length>>8,b.length&255,...b]}
  yaz(tur,bas,veri){const w=this.w;if(!w||w.readyState!=1)return false;let n=bas.length+(veri?.length||0);const L=[];do{let d=n&127;n>>=7;if(n)d|=128;L.push(d)}while(n);const o=new Uint8Array(1+L.length+bas.length+(veri?.length||0));o[0]=tur;o.set(L,1);o.set(bas,1+L.length);if(veri)o.set(veri,1+L.length+bas.length);w.send(o);return true}
  coz(){for(;;){const b=this.b;if(b.length<2)return;let n=0,i=1,k=0,d;do{if(i>=b.length)return;if(i>4)return this.w?.close();d=b[i++];n|=(d&127)<<k;k+=7}while(d&128);if(n>2e5)return this.w?.close();if(b.length<i+n)return;const g=b.subarray(i,i+n),t=b[0]>>4;this.b=b.slice(i+n);
      if(t==2){if(g[1])return this.w?.close();this.yaz(0x82,[0,1,...Mqtt.s(this.konu),0])}else if(t==9){if(g[2]==128)return this.w?.close();this.acik=true;this.bek=1500;this.hal()}else if(t==3){const L=g[0]<<8|g[1],q=b[0]>>1&3;this.al(g.slice(2+L+(q?2:0)),this)}}}
  yayin(v){return this.acik&&this.yaz(0x30,Mqtt.s(this.konu),v)}
  kapat(){this.bit=true;clearTimeout(this.yt);clearInterval(this.zt);this.acik=false;try{this.yaz(0xe0,[]);this.w?.close()}catch(e){}this.w=null}};
const Bag={SUNUCU:['wss://broker.emqx.io:8084/mqtt','wss://broker.hivemq.com:8884/mqtt','wss://test.mosquitto.org:8081/mqtt','wss://mqtt.eclipseprojects.io:443/mqtt'],STUN:['stun:stun.l.google.com:19302','stun:stun1.l.google.com:19302','stun:stun.cloudflare.com:3478'],
  DOGRU:8e3,ARA:150,KOPUK:16e3,EN:7,dogrudan:true, // doğrudan bağlantı için beklenen süre, aktarma aralığı, sessiz kalanın düşme süresi, en çok kişi
  ben:Array.from(crypto.getRandomValues(new Uint8Array(16)),x=>'abcdefghjkmnpqrstuvwxyz234567'[x%29]).join(''),kod:null,M:[],E:new Map(),N:new Map(),gor:new Map(),no:0,sira:Date.now(),surum:window.MASA?.surum||'',
  temiz:k=>String(k??'').toLowerCase().replace(/[^a-z0-9]/g,'').slice(0,12),yazi:k=>k?k.toUpperCase().replace(/^(.{3})(.{4})$/,'$1-$2'):'',
  // --- odaya gir / çık
  async gir(kod){if(this.kod==kod)return true;this.cik();this.kod=kod;const no=++this.no,ham=await crypto.subtle.importKey('raw',new TextEncoder().encode('camur-yolu-1/'+kod),'PBKDF2',false,['deriveBits']),b=new Uint8Array(await crypto.subtle.deriveBits({name:'PBKDF2',hash:'SHA-256',salt:new TextEncoder().encode('camur yolu oda'),iterations:3e5},ham,512));if(no!=this.no)return false;
    this.ak=await crypto.subtle.importKey('raw',b.slice(0,32),'AES-GCM',false,['encrypt','decrypt']);if(no!=this.no)return false;const konu='camuryolu/1/'+Array.from(b.slice(32,48),x=>x.toString(16).padStart(2,'0')).join('');
    this.t0=this.sh=performance.now();this.M=this.SUNUCU.map(u=>new Mqtt(u,konu,(v,m)=>this.gel(v,m,no),()=>{if(no!=this.no)return;this.selam();this.hal()}));this.zn=setInterval(()=>this.nabiz(),250);this.hal();return true},
  cik(){if(!this.kod)return;const M=this.M,no=++this.no;this.yolla({t:'b'},M).finally(()=>setTimeout(()=>M.forEach(m=>m.kapat()),250));for(const e of[...this.E.values()]){if(e.dc?.readyState=='open')try{e.dc.send('{"t":"b"}')}catch(x){}setTimeout(()=>this.kes(e),250)}this.E.clear();clearInterval(this.zn);this.M=[];this.kod=null;this.gor.clear();for(const[a]of this.N)if(a)this.N.delete(a);this.yenile();this.hal()},
  hal(){const n=this.M.filter(m=>m.acik).length;if(n!=this.sn){this.sn=n;this.bagH?.(n>0||[...this.E.values()].some(e=>e.acik))}if(typeof UI!='undefined')UI.ekipYenile?.()},
  // ekranda görünen bağlantı satırları
  ozet(){if(!this.kod)return'';const n=this.M.filter(m=>m.acik).length;return n?'':performance.now()-this.t0>12e3?'Buluşma sunucularına ulaşılamıyor. İnternetini ya da güvenlik duvarını kontrol et.':'Buluşma sunucularına bağlanıyor'},
  // doğrudan kanaldan son 5 saniyede ses geldi mi
  canli:e=>e.acik&&performance.now()-e.ds<5e3,
  yol(id){const e=this.E.get(id);return!e?'':this.canli(e)?'Doğrudan bağlı'+(e.ms?', '+Math.max(1,Math.round(e.ms))+' ms':''):'Sunucu üzerinden bağlı'},
  // --- şifreli mesaj (sıkıştır + AES-GCM); her mesajda gönderen, sıra ve tür bulunur
  async pak(o){const z=new Uint8Array(await new Response(new Blob([JSON.stringify(o)]).stream().pipeThrough(new CompressionStream('deflate-raw'))).arrayBuffer()),iv=crypto.getRandomValues(new Uint8Array(12)),c=new Uint8Array(await crypto.subtle.encrypt({name:'AES-GCM',iv},this.ak,z)),r=new Uint8Array(12+c.length);r.set(iv);r.set(c,12);return r},
  async ac_(v,ak){if(v.length<29||v.length>6e4)return null;const z=await crypto.subtle.decrypt({name:'AES-GCM',iv:v.subarray(0,12)},ak,v.subarray(12)),r=new Blob([z]).stream().pipeThrough(new DecompressionStream('deflate-raw')).getReader(),P=[];let n=0;for(;;){const{done,value}=await r.read();if(done)break;n+=value.length;if(n>6e4){r.cancel();return null}P.push(value)}return JSON.parse(await new Blob(P).text())},
  async yolla(o,M=this.M){if(!this.ak||!M.some(m=>m.acik))return;try{const v=await this.pak({...o,g:this.ben,i:++this.sira});for(const m of M)m.yayin(v)}catch(e){console.warn('bağlantı',e)}},
  selam(){if(performance.now()-(this.ss||0)<400){this.sb=true;return}this.ss=performance.now();this.sb=false;this.yolla({t:'h',v:this.surum})},
  async gel(v,m,no){let o;try{o=await this.ac_(v,this.ak)}catch(e){return}if(no!=this.no||!o||typeof o!='object'||typeof o.g!='string'||!/^[a-z2-9]{16}$/.test(o.g)||o.g==this.ben||!Number.isSafeInteger(o.i))return;
    // aynı mesaj birkaç sunucudan gelir: ilki işlenir (sıra karışabilir, son 64 sıra tutulur)
    let G=this.gor.get(o.g);if(!G){if(this.gor.size>40)this.gor.clear();this.gor.set(o.g,G=new Set())}if(G.has(o.i))return;G.add(o.i);if(G.size>64)G.delete(G.values().next().value);if(o.to&&o.to!=this.ben)return;
    if(o.t=='b')return this.dusur(o.g);let e=this.E.get(o.g);if(!e){if(this.E.size>=this.EN)return;e={id:o.g,t0:performance.now(),son:0,pc:null,dc:null,acik:false,n:0,dn:0,sr:{},P:{},ms:0};this.E.set(o.g,e);if(o.v!=null&&o.v!=this.surum&&!this.uy){this.uy=1;G.msg('Arkadaşının sürümü farklı'+(o.v?' ('+String(o.v).slice(0,10)+')':'')+'. İkiniz de aynı kurulumu kullanın','kotu')}this.selam();this.hal()}
    e.son=performance.now();e.m=m;if(o.t=='h'){if(this.ben<o.g&&!e.pc)this.teklif(e)}else if(o.t=='o')this.cevap(e,o);else if(o.t=='a'){if(e.pc&&o.n==e.n&&e.pc.signalingState=='have-local-offer')e.pc.setRemoteDescription({type:'answer',sdp:String(o.s)}).catch(()=>{})}
    else if(o.t=='y'&&o.D&&typeof o.D=='object')for(const a in o.D)this.durumGel(e,a,o.i,o.D[a])},
  // --- doğrudan bağlantı: kimliği küçük olan teklif eder, öteki cevaplar
  kur(e){this.kes(e);const pc=e.pc=new RTCPeerConnection({iceServers:[{urls:this.STUN}]}),d=e.dc=pc.createDataChannel('o',{negotiated:true,id:1,ordered:false,maxRetransmits:0});e.dn=performance.now();
    d.onopen=()=>{if(e.dc!=d)return;e.acik=true;e.son=e.ds=performance.now();for(const[a,n]of this.N)this.dg(e,a,n);this.hal()};d.onclose=()=>{if(e.dc==d){e.acik=false;this.hal()}};d.onmessage=q=>{if(e.dc!=d||typeof q.data!='string'||q.data.length>4e4)return;let o;try{o=JSON.parse(q.data)}catch(x){return}if(!o||typeof o!='object')return;e.son=e.ds=performance.now();
      if(o.t=='p')try{d.send(JSON.stringify({t:'q',x:o.x}))}catch(x){}else if(o.t=='q'){const m=performance.now()-o.x;if(m>=0&&m<9e3)e.ms=e.ms?e.ms*.7+m*.3:m}else if(o.t=='b')this.dusur(e.id);else if(typeof o.n=='string'&&Number.isSafeInteger(o.s))this.durumGel(e,o.n,o.s,o.p)};
    pc.onconnectionstatechange=()=>{if(e.pc==pc&&pc.connectionState=='failed'){e.acik=false;this.hal()}};return pc},
  // adaylar tek pakette gitsin diye toplama beklenir (en çok 2 sn)
  topla:pc=>new Promise(r=>{if(pc.iceGatheringState=='complete')return r();const f=()=>{if(pc.iceGatheringState=='complete')r()};pc.addEventListener('icegatheringstatechange',f);setTimeout(r,2e3)}),
  async teklif(e){if(!this.dogrudan)return;const pc=this.kur(e),n=e.n=Date.now();e.de=(e.de||0)+1;try{await pc.setLocalDescription(await pc.createOffer());await this.topla(pc);if(e.pc==pc)this.yolla({t:'o',to:e.id,n,s:pc.localDescription.sdp})}catch(x){console.warn('teklif',x)}},
  async cevap(e,o){if(!this.dogrudan||!Number.isSafeInteger(o.n)||o.n<=e.n||typeof o.s!='string')return;e.n=o.n;const pc=this.kur(e);try{await pc.setRemoteDescription({type:'offer',sdp:o.s});await pc.setLocalDescription(await pc.createAnswer());await this.topla(pc);if(e.pc==pc)this.yolla({t:'a',to:e.id,n:o.n,s:pc.localDescription.sdp})}catch(x){console.warn('cevap',x)}},
  kes(e){const p=e.pc;e.pc=e.dc=null;e.acik=false;try{p?.close()}catch(x){}},
  dusur(id){const e=this.E.get(id);if(!e)return;this.E.delete(id);this.kes(e);this.yenile();this.hal()},
  // --- durum (presence) alışverişi: ad '' oyun, 'ses-…' konuşma
  durumGel(e,a,s,p){if(a.length>24||s<=(e.sr[a]||0))return;e.sr[a]=s;if(p===null)delete e.P[a];else if(p&&typeof p=='object'&&!Array.isArray(p))e.P[a]=p;else return;if(Object.keys(e.P).length>4)e.P={'':e.P['']};this.yenile(a)},
  dg(e,a,n){if(e.acik&&e.dc?.readyState=='open'&&e.dc.bufferedAmount<65536)try{e.dc.send(n.j||(n.j=JSON.stringify({n:a,s:n.s,p:n.p})));return true}catch(x){}return false},
  ver(n,a){n.s=++this.sira;n.j='';n.kr=true;n.t=performance.now();for(const e of this.E.values())this.dg(e,a,n)},
  nabiz(){const t=performance.now();if(this.sb||t-this.sh>(t-this.t0<3e4?3e3:8e3)){this.sh=t;this.selam()}
    for(const e of[...this.E.values()]){if(t-(e.son||e.t0)>this.KOPUK){this.dusur(e.id);continue}if(e.acik){if(t-(e.pt||0)>2e3){e.pt=t;try{e.dc.send(JSON.stringify({t:'p',x:t}))}catch(x){}}if(this.canli(e))e.de=0}if(!this.canli(e)&&e.pc&&this.ben<e.id&&t-e.dn>(e.pc.connectionState=='failed'?2e3:9e3)*(1+Math.min(5,e.de||0)))this.teklif(e)}
    for(const[a,n]of this.N)if(n.p&&t-n.t>500)this.ver(n,a);if(t-this.hs>1e3||!this.hs){this.hs=t;if(this.E.size)this.hal()}this.akt()},
  // doğrudan bağlanamayanlara sunucudan: bütün durumlar tek pakette, seyrek
  akt(){const t=performance.now(),L=[...this.E.values()].filter(e=>!this.canli(e)&&(!this.dogrudan||!e.pc||e.de>1||t-e.t0>this.DOGRU||e.pc.connectionState=='failed'));if(!L.length||t-(this.at||0)<this.ARA-5)return;const D={};let v=0;for(const[a,n]of this.N)if(n.kr){n.kr=false;D[a]=n.p;v=1}if(!v)return;this.at=t;this.yolla({t:'y',D},[...new Set(L.map(e=>e.m?.acik?e.m:this.M.find(m=>m.acik)))].filter(Boolean))},
  yenile(a){for(const[k,n]of this.N)if(a==null||a==k){const L=[{peer:this.ben,isMe:true,sameTab:true,kind:'viewer',presence:n.p||{},updatedAt:Date.now()}];for(const e of this.E.values())if(e.P[k])L.push({peer:e.id,isMe:false,sameTab:false,kind:'viewer',presence:e.P[k],updatedAt:Date.now()});n.L=L;for(const h of n.H)try{h({peers:L})}catch(x){console.error(x)}}},
  // claude.ai'nin room nesnesiyle aynı işlevler
  nesne(a){const n={p:{},L:[],H:[],s:0,t:0,z:0,kr:false};this.N.set(a,n);const B=this;return{presence(o){if(B.N.get(a)!=n)return Promise.resolve();const y={...n.p};for(const k in o)if(o[k]===null)delete y[k];else y[k]=o[k];n.p=JSON.parse(JSON.stringify(y));if(!n.z)n.z=setTimeout(()=>{n.z=0;if(B.N.get(a)==n){B.ver(n,a);B.akt()}},30);return Promise.resolve()},
    peers:()=>n.L,onPeers(f){n.H.push(f);setTimeout(()=>B.yenile(a),5);return()=>{}},onConnection(f){B.bagH=f;return()=>{}},connected:()=>B.M.some(m=>m.acik),join:async k=>B.nesne(k),leave(){if(B.N.get(a)!=n)return;n.p=null;B.ver(n,a);const D={[a]:null};if([...B.E.values()].some(e=>!B.canli(e)))B.yolla({t:'y',D});B.N.delete(a)},gir:k=>B.gir(k),cik:()=>B.cik()}}};
if(window.MASA){Bag.oda=Bag.nesne('');
  // oyun kapanırken doğrudan bağlı arkadaşlara haber ver (öbürleri sessizlikten anlar)
  addEventListener('pagehide',()=>{for(const e of Bag.E.values())if(e.dc?.readyState=='open')try{e.dc.send('{"t":"b"}')}catch(x){}})}
