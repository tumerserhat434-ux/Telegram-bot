'use strict';
// ---- Şoförler ve müşteriler: boştaki araçların çalışması, yolda kalıp araması, müşterinin güveni ----
const SFR=[['Kemal Demirtaş',2],['Yusuf Karaca',3],['Hakan Aydın',4],['Bekir Uslu',1],['Şaban Koç',2],['Deniz Şen',3],['Veysel Tunç',5],['Osman Bulut',1],['Gültekin Er',4],['Cevat Yıldız',3]];
// boş araç başına: tutma ücreti ve kazançtan aldığı pay
const SFU=n=>450+n*350,SFP=n=>.30+n*.03;
const Sofor={L:[],y:0,cT:0,
  ad:q=>SFR[q.i][0],kisa:q=>SFR[q.i][0].split(' ')[0],yet:q=>SFR[q.i][1],
  bos(){return[...Object.keys(Tir.sahip).filter(k=>k!=Tir.aktif),...Object.keys(Kamyon.sahip).filter(k=>k!=Kamyon.aktif)].filter(k=>!this.L.some(q=>q.k==k))},
  kimde:k=>Sofor.L.find(q=>q.k==k),
  tut(i,k){const n=SFR[i][1],f=SFU(n);if(G.money<f){UI.toast('Paran yetmiyor','kotu');return false}G.money-=f;this.L.push({i,k,d:'bos',t:20,kaz:0,is:0,n:0});Snd.cash();UI.toast(`${SFR[i][0]} işe başladı, ${ARAC[k].ad} onda`,'iyi');Save.now();return true},
  birak(q){if(q.d=='batti')this.cek(q,1);this.L=this.L.filter(o=>o!=q);UI.toast(this.ad(q)+' işten ayrıldı');Save.now()},
  // yeni iş: aracın taşıyabileceği rastgele bir güzergâh
  isVer(q){const kg=!kamyonMu(q.k),L=kg?JOBT:JOBK,j=L[Math.random()*L.length|0],km=yolKm(j[0],j[1]);if(!(km>.1))return;const T=ARAC[q.k],n=kg?4:Math.floor(kasaSig(q.k,j[2])*.85),o=isKur([j[0],j[1],j[2],n],km,.4,T.tas*(.45+Math.random()*.35));q.d='yol';q.is=[j[0],j[1],j[2],o.pay];q.s=0;q.L=km*1000;q.hz=(7.5+this.yet(q)*.5+T.hiz*.02)*(.9+Math.random()*.2);const p=clamp(.26-this.yet(q)*.035-(Gelis.kd(q.k,'lastik')*.04)+(W.rain>.3?.08:0),.03,.4);q.bz=Math.random()<p?.25+Math.random()*.5:0;q.yl=null},
  // yolun üstündeki yeri
  yer(q){if(q.d=='batti'&&q.p)return{x:q.p[0],z:q.p[1]};if(q.d!='yol'||!q.is)return null;const P=(q.yl??=route(q.is[0],q.is[1]).pts);if(!P?.length)return null;const p=P[Math.min(P.length-1,q.s/q.L*P.length|0)];return{x:p[0],z:p[1]}},
  adim(dt){if(G.state!='oyun'||Menu.ac)return;for(const q of this.L){if(q.d=='bos'){if((q.t-=dt)<=0)this.isVer(q)}
      else if(q.d=='yol'){q.s+=q.hz*dt;if(q.bz&&q.s/q.L>q.bz){this.bat(q);continue}if(q.s>=q.L){const pay=Math.round(q.is[3]*(.62+this.yet(q)*.05)*(1-SFP(this.yet(q)))/10)*10;G.money+=pay;q.kaz+=pay;q.n++;q.d='bos';q.t=25+Math.random()*30;Sirket.d.kaz+=pay;Sirket.ek(Math.round(15+q.L/150));Snd.cash();G.msg(`${this.kisa(q)} teslim etti: ${YUK[q.is[2]][0].toLowerCase()} → ${SITES[q.is[1]].ad} · +${UI.para(pay)}`,'iyi');q.is=0}}
      else if(q.d=='batti'){q.t-=dt;if(q.t<=0&&Kurtar.s?.sf!=q)this.cek(q)}}
    // sıradaki tanıdık: yolda karşılaşılan kendi şoförün korna çalar
    },
  bat(q){const p=(G.veh||G.yolcu)?.pos||Me.pos,c=this.yer(q)||p,y=Kurtar.yer('batik',c,0,900,1);q.bz=0;if(!y||Kurtar.s){if(q.s/q.L<.8)q.bz=q.s/q.L+.08;return}q.d='batti';q.t=900;q.p=[y.x,y.z];q.y=y;const u=Math.hypot(y.x-p.x,y.z-p.z)/1000;
    Telefon.ara({ad:this.ad(q),alt:'Şoförün · '+ARAC[q.k].ad,on:1,L:[['Abi battım, gel çek!','Abi kusura bakma, yine battım.','Abi, çamura girdim, çıkamıyorum.'][q.n%3],`${SITES[enYakin(y.x,y.z)].ad} yolundayım. ${YUK[q.is[2]][0]} de bekliyor, müşteri arayıp duruyor.`,`Sana ${u.toFixed(1).replace('.',',')} kilometre. Gelir misin, yoksa çekici mi çağırayım?`],sec:[{t:'Geliyorum',f:()=>{if(Kurtar.s)return['Abi senin elinde iş var, ben çekici çağırayım.'];this.kurtar(q,y);return['Sağ ol abi, bekliyorum. Halatı unutma!']}},{t:'Çekici çağır (600 ₺)',f:()=>{this.cek(q);return['Tamam abi, çekici yolda. Bir daha dikkat ederim.']}}],kac:()=>{}})},
  cek(q,s){const f=Math.min(600,Math.max(0,G.money));G.money-=f;q.d='yol';q.p=q.y=null;if(!s)G.msg(`${this.kisa(q)} çekiciyle çıktı (−${UI.para(f)})`)},
  // batan tırı sahneye koy: gerçek ağırlığıyla çamurda durur
  async kurtar(q,y){Kurtar.basla('batik',y,this.kisa(q),0,q);q.t=1800},
  async govde(k){let v=Vehs.find(u=>u.id=='sfr'+(kamyonMu(k)?'k':''));if(!v){v=new Vehicle('sfr'+(kamyonMu(k)?'k':''),kamyonMu(k)?'kamyon':'tir',Tir.P,Tir.P,G.scene);v.npc={sf:1};v.pos.set(0,-500,0);v.uzak=true;v.sleep=2;v.root.visible=false}
    v.gls=Gelis.L[k]||{};if(v.kod!=k){if(kamyonMu(k))await Kamyon.giydir(v,k);else{Tir.govde(v,k);await Tir.giydir(v,k)}}Tir.renk(v,G.paint?.[(kamyonMu(k)?'kam_':'tir_')+k]||'');Gelis.uygula();if(v.bed){v.bed.fill=ARAC[k].hac*.4;Kamyon.kutle(v)}return v},
  geldi(q){q.d='yol';q.p=q.y=null;q.hz*=1.1;q.kur=(q.kur||0)+1;Sirket.ek(80);G.msg(`${this.kisa(q)}: Eyvallah abi, borcum olsun. Yola devam ediyorum`,'iyi')},
  kayit(){return this.L.map(q=>[q.i,q.k,q.kaz,q.n])},
  yukleK(a){this.L=[];for(const q of Array.isArray(a)?a:[])if(SFR[q[0]]&&ARAC[q[1]]&&(Tir.sahip[q[1]]||Kamyon.sahip[q[1]])&&!this.L.some(o=>o.i==q[0]||o.k==q[1])&&q[1]!=Tir.aktif&&q[1]!=Kamyon.aktif)this.L.push({i:q[0],k:q[1],d:'bos',t:10+Math.random()*40,kaz:+q[2]||0,n:q[3]|0,is:0})},
  // --- şirket ekranı bölümü
  html(){const D={bos:'Yük bekliyor',yol:q=>`${SITES[q.is[0]].ad} → ${SITES[q.is[1]].ad}, %${Math.round(q.s/q.L*100)}`,batti:'Çamura battı, yardım bekliyor'},B=this.bos(),A=SFR.map((s,i)=>i).filter(i=>!this.L.some(q=>q.i==i));
    return`<h3>Şoförlerin</h3>${this.L.map((q,i)=>`<div class="glt sfo"><i class="yld">${'★'.repeat(this.yet(q))}</i><div><b>${this.ad(q)}</b><span>${ARAC[q.k].ad} · ${typeof D[q.d]=='function'?D[q.d](q):D[q.d]}<br>${q.n} sefer, sana ${UI.para(q.kaz)} kazandırdı</span></div><button class="kir" data-sb="${i}">Çıkar</button></div>`).join('')||'<p class="acik">Boşta duran tırına ya da kamyonuna şoför al: sen sürerken o da iş yapar.</p>'}
      ${B.length&&A.length?`<h3>Şoför tut</h3><label class="kyd"><span>Araç</span><select id="sfK">${B.map(k=>`<option value="${k}">${ARAC[k].ad}</option>`).join('')}</select></label>${A.slice(0,4).map(i=>`<div class="glt sfo"><i class="yld">${'★'.repeat(SFR[i][1])}</i><div><b>${SFR[i][0]}</b><span>Kazançtan payı %${Math.round(SFP(SFR[i][1])*100)}</span></div><button class="ana" data-st="${i}">${UI.para(SFU(SFR[i][1]))}</button></div>`).join('')}`:this.L.length?'':'<p class="acik">Önce galeriden ikinci bir tır ya da kamyon al.</p>'}`},
  bagla(p,y){p.querySelectorAll('[data-st]').forEach(b=>b.onclick=()=>{if(this.tut(+b.dataset.st,p.querySelector('#sfK').value))y()});p.querySelectorAll('[data-sb]').forEach(b=>b.onclick=()=>{if(b.dataset.e){this.birak(this.L[+b.dataset.sb]);y()}else{b.dataset.e=1;b.textContent='Emin misin?'}})}
};
// ---- Müşteriler: her sahanın bir sorumlusu var. Güven 0-100; sağlam ve zamanında teslim artırır, hasar ve gecikme düşürür
const MUS={depo:'Nermin Hanım',koy:'Muhtar Sadık',santiye:'Şantiye şefi Levent',ocak:'Ocakçı Durmuş',hizar:'Hızarcı Tahir',kasaba:'Bakkal Feride',sanayi:'Usta Haydar',cimento:'Müdür Suna',maden:'Çavuş Rahmi',gumruk:'Gümrükçü Aslı',ciftlik:'Çiftçi Bedri',sehir:'Müteahhit Cihan',kereste:'Keresteci Zeki',yayla:'Yaylacı Emine',enerji:'Mühendis Ferda',altin:'Müdür Kenan',liman:'Liman şefi Nazlı',petrol:'Tesis amiri Vural',lojistik:'Planlamacı Deniz',tugla:'Tuğlacı Remzi'};
const Musteri={g:{},kus:{},
  al(k){return this.g[k]??50},ad:k=>MUS[k]||SITES[k].ad,
  durum(k){const g=this.al(k);return g<18?['Küstü','kotu']:g<40?['Güvenmiyor','orta']:g<62?['Tanıyor','']:g<82?['Güveniyor','iyi']:['Gözü kapalı verir','iyi']},
  // ücrete etkisi: −%15 ile +%25 arası
  carpan(k){return 1+(this.al(k)-50)*(this.al(k)<50?.003:.005)},
  // teslimden sonra: hasar oranı d, geç mi
  teslim(r){const k=r.j.to,g0=this.al(k),d=r.d>.35?-24:r.d>.15?-12:r.d>.06?-3:r.late?2:8,e=(r.late?-5:0)+(r.tmz?2:0),g=this.g[k]=clamp(g0+d+e,0,100);r.mus=[k,Math.round(g-g0),Math.round(g)];
    if(g<18&&g0>=18){Telefon.ara({ad:this.ad(k),alt:SITES[k].ad,L:['Bu nasıl iş? Mal parça parça geldi!','Kusura bakma, bir süre başka nakliyeciyle çalışacağım.'],sec:[{t:'Zararı karşılayayım (800 ₺)',f:()=>{if(G.money<800)return['Paran da yokmuş zaten. Hadi eyvallah.'];G.money-=800;Snd.cash();this.g[k]=34;Save.now();return['Neyse, bu seferlik kapatalım. Bir daha olmasın.']}},{t:'Olur böyle şeyler',f:()=>['Olmaz efendim, olmaz!']}]})}
    else if(g>=82&&g0<82){const p=600+Sirket.sv()*150;Telefon.ara({ad:this.ad(k),alt:SITES[k].ad,L:['Alo, ben '+this.ad(k)+'. Senden çok memnunuz, mallar hep sağlam geldi.','Bundan sonra en iyi işlerimiz senin. Sana bir de prim yolladım.'],sec:[{t:'Teşekkür ederim',f:()=>{G.money+=p;Snd.cash();G.msg('Müşteri primi: +'+UI.para(p),'iyi');Save.now()}}]})}},
  // teklifleri güvene göre düzenle: küsen iş vermez, güvenen özel iş ve yüksek ücret verir
  isle(L){if(!G.done)return L;const O=L.filter(o=>this.al(o.to)>=18||(o.r0=Math.random())<.12),S=O.length>5?O:L;for(const o of S){o.pay=Math.round(o.pay*this.carpan(o.to)/50)*50;if(this.al(o.to)>=82&&!o.oz){o.oz=1;o.pay=Math.round(o.pay*1.15/50)*50}}return S},
  kayit(){return this.g},yukleK(g){this.g={};for(const k in g||{})if(SITES[k]&&Number.isFinite(g[k]))this.g[k]=clamp(g[k],0,100)},
  html(){const K=Object.keys(SITES).filter(k=>MUS[k]&&(this.g[k]!=null)).sort((a,b)=>this.al(b)-this.al(a));return`<h3>Müşterilerin</h3>${K.map(k=>{const[t,c]=this.durum(k);return`<div class="mus"><b>${this.ad(k)}</b><span>${SITES[k].ad}</span><em class="${c}">${t}</em><u><i style="width:${Math.round(this.al(k))}%"></i></u></div>`}).join('')||'<p class="acik">Yük götürdükçe müşterilerin burada görünür. Sağlam ve zamanında teslim güveni artırır, iyi işler güvenenden gelir.</p>'}`}
};
