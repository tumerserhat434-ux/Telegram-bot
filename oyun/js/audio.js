'use strict';
// ---- Ses: gerçek kayıtlar (dizel motorlar, adımlar, çakıl, çamur, yağmur, kuş). Kaynaklar LISANS.md içinde ----
const Snd={on:false,vol:.9,muz:.7,B:{},last:{},
  init(){if(this.x){this.x.resume();return}try{if(navigator.audioSession)navigator.audioSession.type='playback'}catch(e){}
    const X=this.x=new(window.AudioContext||window.webkitAudioContext)();X.resume();const sr=X.sampleRate,G_=(v,to)=>{const g=X.createGain();g.gain.value=v;g.connect(to);return g};
    const lim=X.createDynamicsCompressor();lim.threshold.value=-10;lim.ratio.value=8;lim.attack.value=.003;lim.release.value=.2;lim.connect(X.destination);this.m=G_(this.vol,lim);this.mg=G_(0,lim);this.muzYuk();
    // arkadaş sesi kendi yolundan çıkar: oyun sesi kısılsa da kapansa da etkilenmez; kısık konuşan yükseltilir, bağıran taşmaz
    const ks=X.createDynamicsCompressor(),sn=X.createDynamicsCompressor();ks.threshold.value=-30;ks.knee.value=14;ks.ratio.value=5;ks.attack.value=.006;ks.release.value=.22;sn.threshold.value=-3;sn.knee.value=0;sn.ratio.value=20;sn.attack.value=.001;sn.release.value=.12;sn.connect(X.destination);this.kc=G_(Konus.vol,sn);ks.connect(this.kc);this.ks=G_(1,ks);
    // dış dünya kabin içinde boğuklaşır
    this.lp=X.createBiquadFilter();this.lp.type='lowpass';this.lp.frequency.value=16000;this.lp.Q.value=.3;this.lp.connect(this.m);this.w=G_(1,this.lp);
    // vadi yankısı
    const ir=X.createBuffer(2,sr*2.2|0,sr);for(let c=0;c<2;c++){const d=ir.getChannelData(c);let l=0;for(let i=0;i<d.length;i++){const t=i/sr;l+=((Math.random()*2-1)-l)*(.45*Math.exp(-t*1.8)+.04);d[i]=l*Math.exp(-t*2.9)*(t<.04?.15:1)}}this.rv=X.createConvolver();this.rv.buffer=ir;this.rv.connect(G_(.5,this.m));this.tg=G_(0,this.rv);this.w.connect(this.tg);
    const N=this.N=X.createBuffer(1,sr*2,sr),n=N.getChannelData(0);for(let i=0;i<n.length;i++)n[i]=Math.random()*2-1;
    this.load()},
  async load(){const X=this.x,D=SES.d;await Promise.all(Object.keys(D).map(async k=>{const s=atob(D[k][0]),a=new Uint8Array(s.length);for(let i=0;i<s.length;i++)a[i]=s.charCodeAt(i);const L=D[k][1];D[k]=null;try{this.B[k]={b:await new Promise((ok,no)=>{const p=X.decodeAudioData(a.buffer,ok,no);p&&p.catch&&p.catch(no)}),L}}catch(e){console.warn('ses',k,e)}}));
    const L=(k,to=this.w,o={})=>this.loop(k,to,o);this.gravel=L('d_cakil');this.mud=L('d_camur');this.slide=L('d_kay');this.water=L('d_su');this.creek=L('d_su',this.w,{f:2600});this.wind=L('ruzgar',this.m,{f:1400});this.rain=L('yagmur');this.rainC=L('yagmur_kabin',this.m);this.fis=L('fiskiye');this.gokT=9;this.birds=L('kuslar');this.birds2=L('kuslar2');this.hyd=L('hidrolik');this.pour=L('d_cakil',this.w,{f:5200});this.track=L('d_cakil',this.w,{f:1500,t:'bandpass'});
    this.eng=new EngineVoice(this);this.eng2=new EngineVoice(this);SesK.kur(this);this.on=true;this.beepT=0;this.tickT=0},
  // ana menü müziği (assets/muzik.js): 40 ölçü, dikişsiz döner
  async muzYuk(){const M=window.MUZIK;if(!M)return;const X=this.x,s=atob(M.d),a=new Uint8Array(s.length);for(let i=0;i<s.length;i++)a[i]=s.charCodeAt(i);window.MUZIK=null;try{const b=await new Promise((ok,no)=>{const p=X.decodeAudioData(a.buffer,ok,no);p?.catch?.(no)}),q=this.mz=X.createBufferSource(),d=b.duration-M.L;q.buffer=b;q.loop=true;q.loopStart=d>.03?.025:0;q.loopEnd=Math.min(b.duration,q.loopStart+M.L);q.connect(this.mg);q.start(0,q.loopStart);this.muzik()}catch(e){console.warn('müzik',e)}},
  muzik(){if(this.mg)this.set(this.mg.gain,Menu.ac?this.muz*this.vol*.62:0,Menu.ac?.7:.5)},
  loop(k,to,o={}){const X=this.x,q=this.B[k],s=X.createBufferSource(),g=X.createGain();g.gain.value=0;if(q){s.buffer=q.b;s.loop=true;s.loopStart=.05;s.loopEnd=.05+q.L;s.start(0,.05+Math.random()*q.L*.9)}let f=null;if(o.f){f=X.createBiquadFilter();f.type=o.t||'lowpass';f.frequency.value=o.f;f.Q.value=.5;s.connect(f);f.connect(g)}else s.connect(g);g.connect(to);return{s,g,f}},
  // tek atımlık kayıt; ad sonunda sayı varsa aynısı arka arkaya çalmaz
  play(k,v=1,r=1,o={}){if(!this.on)return;if(o.n){let i;do i=Math.random()*o.n|0;while(o.n>1&&i==this.last[k]);this.last[k]=i;k+=i+(k=='darbe'?1:0)}const q=this.B[k];if(!q)return;const X=this.x,s=X.createBufferSource(),g=X.createGain();s.buffer=q.b;s.playbackRate.value=r;g.gain.value=v;s.connect(g);let e=g;if(o.lp){e=X.createBiquadFilter();e.type='lowpass';e.frequency.value=o.lp;g.connect(e)}if(o.pan&&X.createStereoPanner){const p=X.createStereoPanner();p.pan.value=o.pan;e.connect(p);e=p}e.connect(o.to||this.w);if(o.rv)e.connect(this.rv);s.start(X.currentTime+(o.at||0));return s},
  noise(dur,type,f0,f1,q,vol,o={}){if(!this.on)return;const X=this.x,t=X.currentTime+(o.at||0),s=X.createBufferSource();s.buffer=this.N;s.loop=true;const f=X.createBiquadFilter();f.type=type;f.Q.value=q;f.frequency.setValueAtTime(f0,t);f.frequency.exponentialRampToValueAtTime(f1,t+dur);const g=X.createGain();g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(vol,t+(o.a||.004));g.gain.exponentialRampToValueAtTime(.0008,t+dur);s.connect(f);f.connect(g);g.connect(this.m);if(o.rv)g.connect(this.rv);s.start(t,Math.random());s.stop(t+dur+.02)},
  tone(f0,f1,dur,type,vol,o={}){if(!this.on)return;const X=this.x,t=X.currentTime+(o.at||0),s=X.createOscillator();s.type=type;s.frequency.setValueAtTime(f0,t);s.frequency.exponentialRampToValueAtTime(f1,t+dur);const g=X.createGain();g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(vol,t+(o.a||.003));g.gain.exponentialRampToValueAtTime(.0008,t+dur);s.connect(g);g.connect(this.m);s.start(t);s.stop(t+dur+.02)},
  // motorlu testere: rölanti ve yükte iki kayıt arasında geçer
  testere(o){if(!this.on)return;if(o&&!this.ts){const a=this.loop('testere_ral',this.w),b=this.loop('testere_kes',this.w);b.g.connect(this.rv);this.ts=[a,b];this.set(a.g.gain,.8,.05)}else if(!o&&this.ts){const T=this.ts;this.ts=null;for(const q of T){this.set(q.g.gain,0,.09);q.s.stop(this.x.currentTime+.7)}}},
  testereYuk(k){if(this.ts){this.set(this.ts[1].g.gain,k*1.1,k?.09:.16);this.set(this.ts[0].g.gain,k?.25:.8,.12);this.ts[1].s.playbackRate.setTargetAtTime(k?.93+.05*Math.sin(G.t*5):1.1,this.x.currentTime,.1)}},
  // ana menüde dünya susar
  sus(k){if(!this.on)return;this.sk=k;this.set(this.w.gain,k?0:1,.12);if(k){for(const q of[this.wind,this.rainC])q&&this.set(q.g.gain,0,.12);for(const e of[this.eng,this.eng2])this.set(e.g.gain,0,.12)}},
  tik(){this.play('flasor',.55,1.25,{to:this.m})},
  click(){this.play('flasor',1.6,.8+Math.random()*.1,{to:this.m})},
  // havalı fren gerçekte de saf hava tıslamasıdır
  airHiss(d=.7,v=.4){this.noise(d,'bandpass',4200,2300,.45,v*.55,{a:.012,rv:1});this.noise(d*.7,'highpass',2600,4600,.4,v*.22);if(d>.6)this.play('el_freni',.9,.8)},
  door(o){this.play(o?'kapi_ac':'kapi_kapat',o?1.1:1,.95+Math.random()*.08,{to:this.m,rv:!o})},
  patla(){this.thump(1);this.noise(.18,'lowpass',5200,420,1,.95);this.noise(1.5,'bandpass',2800,900,1.2,.28)},
  thump(k){this.play('darbe',Math.min(1,k*.75),.62+Math.random()*.16,{n:4,lp:700+k*1500})},
  // ahşap ya da çelik gıcırtısı: sürtünen lifin düzensiz tırlaması
  gicir(v=.5,ce=0){if(!this.on)return;const X=this.x,t=X.currentTime,d=.5+Math.random()*.9,o=X.createOscillator(),b=X.createBiquadFilter(),g=X.createGain(),f=(ce?150:58)*(.8+Math.random()*.5),q=[];o.type='sawtooth';for(let i=0;i<14;i++)q.push(f*(1+.35*Math.sin(i*.6+Math.random())+Math.random()*.25));o.frequency.setValueCurveAtTime(new Float32Array(q),t,d);b.type='bandpass';b.Q.value=ce?9:5;b.frequency.setValueAtTime(ce?1500:620,t);b.frequency.linearRampToValueAtTime(ce?1100:420+Math.random()*500,t+d);const e=[0];for(let i=0;i<12;i++)e.push(v*(.25+Math.random()*.75)*(ce?.10:.28)*Math.sin((i+1)/13*PI));e.push(0);g.gain.setValueCurveAtTime(new Float32Array(e),t,d);o.connect(b).connect(g).connect(this.m);o.start(t);o.stop(t+d+.02)},
  crash(k){this.play('darbe',.35+k*.9,.75+Math.random()*.25,{n:4,rv:1})},
  shift(v){if(!this.on||v!=G.veh)return;this.noise(.13,'bandpass',3600,2300,.6,.07,{at:.05});this.play('el_freni',.55,1.25,{at:.1,lp:3500})},
  starter(sm){this.play('mars',1.15,sm?1.12:.92,{rv:1})},
  stopEng(){this.airHiss(.5,.12);this.play('darbe',.25,.4,{n:1,lp:260})},
  horn(v){Ag.korna=1;if(!this.on||this.hn)return;const h=this.hn=this.loop(v.d.kind=='truck'?'korna':'korna_kucuk',this.w),t=this.x.currentTime;h.g.connect(this.rv);h.g.gain.setTargetAtTime(v.d.kind=='truck'?.6:.5,t,.02);h.s.playbackRate.setValueAtTime(.94,t);h.s.playbackRate.linearRampToValueAtTime(1,t+.07)},
  // arkadaşın kornası: uzaklıkla kısılır
  kornaU(pr,on,v,D){if(!this.on)return;if(on&&!pr.kh){const h=pr.kh=this.loop(v.d.kind=='truck'?'korna':'korna_kucuk',this.w);h.g.connect(this.rv)}const h=pr.kh;if(!h)return;if(on)this.set(h.g.gain,.6/(1+Math.max(0,D-10)*.045),.04);else{pr.kh=null;this.set(h.g.gain,0,.04);h.s.stop(this.x.currentTime+.5)}},
  hornOff(){Ag.korna=0;const h=this.hn;if(!h)return;this.hn=null;const t=this.x.currentTime;h.g.gain.setTargetAtTime(0,t,.035);h.s.stop(t+.5)},
  // adım: zemin türüne göre gerçek kayıt (toprak, ot, çakıl, çamur, ahşap)
  step(m,run,z='toprak'){const v=(run?1.55:1.1)*(.88+Math.random()*.24),r=(run?1.06:1)*(.92+Math.random()*.16),N={toprak:6,ot:5,cakil:8,camur:8,ahsap:3};this.side=-(this.side||1);const p=this.side*.14;if(m>.32){this.play('camur',v*(.6+m*.6),r,{n:8,pan:p});this.play('toprak',v*.4,r*.9,{n:6,pan:p});}else this.play(z,v*(z=='cakil'?.72:1),r,{n:N[z],pan:p})},
  demir(){this.play('darbe',.9,1.5+Math.random()*.15,{n:4,lp:5200,rv:1});for(const[f,v,d]of[[1870,.10,.5],[2960,.07,.34],[4310,.045,.22],[6120,.02,.12]])this.tone(f*(1+rnd(.006)),f*.997,d,'sine',v)},
  pompa(a){if(!this.on||!!a==!!this.pmp)return;const X=this.x;if(a){const g=X.createGain(),f=X.createBiquadFilter(),o=X.createOscillator(),n=X.createBufferSource(),h=X.createBiquadFilter(),k=X.createGain();g.gain.setValueAtTime(0,X.currentTime);g.gain.linearRampToValueAtTime(.16,X.currentTime+.35);o.type='sawtooth';o.frequency.value=98;f.type='lowpass';f.frequency.value=260;o.connect(f);f.connect(g);n.buffer=this.N;n.loop=true;h.type='bandpass';h.frequency.value=760;h.Q.value=.8;k.gain.value=.5;n.connect(h);h.connect(k);k.connect(g);g.connect(this.m);o.start();n.start();this.pmp={g,o,n}}else{const{g,o,n}=this.pmp,t=X.currentTime;g.gain.cancelScheduledValues(t);g.gain.setTargetAtTime(0,t,.08);o.stop(t+.5);n.stop(t+.5);this.pmp=null}},
  yika(a){this.yk=a?1:0;if(a)this.play('hidrolik',.5,1.2,{to:this.w})},
  // uzak gök gürültüsü: önce ufukta soluk ışık, birkaç saniye sonra ses
  gok(){const uz=.35+Math.random()*.65,k=Math.random()*5|0;G.sim={t:0,k:(1-uz)*.8+.25,p:Math.random()};const g=(1.15-uz*.62)*(G.cam=='ic'?.62:1);this.play('gok'+k,g,.88+Math.random()*.2,{at:1.1+uz*4.2,lp:420+(1-uz)*2600,pan:rnd(.6),to:this.m})},
  ratchet(){for(let i=0;i<9;i++)this.play('el_freni',.55,1.5+Math.random()*.1,{at:i*.085,to:this.m})},
  cash(){[659,880,1319].forEach((f,i)=>this.tone(f,f,.5,'sine',.13,{at:i*.09}))},
  set(p,v,k=.06){p.setTargetAtTime(v,this.x.currentTime,k)},
  update(dt,v,cab,cam){if(!this.on)return;const S=this,out=cab?.6:1;S.dk=(S.dk??1)+((Konus.kon?.5:1)-(S.dk??1))*Math.min(1,dt*(Konus.kon?9:2.5));S.set(S.m.gain,S.vol*S.dk*(G.paused?0:1),.03);/* arkadaş konuşurken oyun sesi kendiliğinden geri çekilir */S.set(S.lp.frequency,cab?1500:16000,.08);
    const e=v&&(v.on||v.crank>0||v.rpm>60)?v:Vehs.filter(q=>q.on).sort((a,b)=>a.pos.distanceToSquared(cam.position)-b.pos.distanceToSquared(cam.position))[0];S.eng.update(e,cab&&e==v,e?1/(1+Math.max(0,e.pos.distanceTo(cam.position)-9)*.09):0);
    {let u=null,d=140;for(const q of Vehs)if(q.uzak&&q.on&&q!=e){const D=q.pos.distanceTo(cam.position);if(D<d){d=D;u=q}}S.eng2.update(u,false,u?(cab?.55:1)*(1-d/140)/(1+Math.max(0,d-9)*.09):0)}
    let sp=0,mu=0,sk=0,wt=0,h=0,tk=0;if(v){const a=v.trailer;sp=v.v.length();mu=v.mudUnder||0;sk=v.skid||0;if(a)sk=Math.max(sk,(a.skid||0)*.7);wt=v.water;h=v.d.kind=='truck'?(v.bed?Math.abs(v.bed.v):0):v.f?Math.abs(v.f.vl)+Math.abs(v.f.vt)*.6:v.b?Math.min(1.2,Math.abs(v.b.va||0)+Math.abs(v.b.vb||0)+Math.abs(v.b.vs||0)+Math.abs(v.b.v1||0)+Math.abs(v.b.v2||0)+Math.abs(v.b.v3||0)):v.vn?Vinc.is_(v):0;if(!v.on)h=0;tk=v.d.kind=='track'?Math.max(...v.wh.map(w=>Math.abs(w.om*w.r))):0;}if(G.winchPull&&G.winch)h=Math.max(h,.85/(1+Math.max(0,G.winch.v.pos.distanceTo(cam.position)-8)*.05));
    const r=clamp(sp/9),sl=clamp(((v&&v.spin||0)-.6)/5),D=Sky.day,R=W.rain*(1-Dis.ic*.9)*(1-(Hava.B?.kar||0)*.95)*(1-.6*(Hava.B?.kum||0));
    SesK.adim(dt,v,cab,cam);const kr=GU.uKar.value;S.set(S.gravel.g.gain,Math.pow(r,.8)*(1-mu*.8)*(1-kr*.5)*1.25*out);S.set(S.gravel.s.playbackRate,.62+r*.6);
    S.set(S.mud.g.gain,clamp(mu*(Math.pow(r,.7)*.9+sl*.7))*1.7*out);S.set(S.mud.s.playbackRate,.6+r*.5+sl*.3);
    S.set(S.slide.g.gain,clamp(sk*.8+sl*.55)*(.3+mu*.7)*1.35*out,.1);S.set(S.slide.s.playbackRate,.72+sl*.45+sk*.2,.12);
    S.set(S.water.g.gain,wt>.05?clamp(.15+r*1.1)*1.5*out:0);S.set(S.water.s.playbackRate,.75+r*.4);
    S.set(S.wind.g.gain,(.24+.12*Math.sin(G.t*.23)*Math.sin(G.t*.11)+r*.55*out+R*.25)*(cab?.5:1),.4);S.set(S.wind.f.frequency,900+r*1500+350*Math.sin(G.t*.31),.5);S.set(S.wind.s.playbackRate,.9+r*.25,.4);
    S.set(S.rain.g.gain,R*(cab?.22:.9),.4);S.set(S.rainC.g.gain,cab?R*1.05:0,.3);S.set(S.rain.s.playbackRate,.97+.04*Math.sin(G.t*.13),.8);S.set(S.fis.g.gain,(S.yk||0)*1.1,.35);if(R>.55&&!G.paused&&(S.gokT-=dt)<0){S.gokT=26+Math.random()*36;S.gok()}S.set(S.creek.g.gain,.8*clamp(1-W.rivDist(cam.position.x,cam.position.z)/65),.3);S.set(S.creek.s.playbackRate,.7);
    const bz=sstep(.35,.7,D)*(1-R)*(1-kr*.8)*(cab?.25:1)*(v&&v.on?.45:1);S.set(S.birds.g.gain,bz*.34,.6);S.set(S.birds2.g.gain,bz*.18*(1+Math.sin(G.t*.07)),.6);Doga.adim(dt,cab,cam);
    S.set(S.track.g.gain,clamp(tk)*2.2);S.set(S.track.s.playbackRate,.35+tk*.35);S.set(S.pour.g.gain,(G.pouring||0)*3.2,.05);S.set(S.pour.s.playbackRate,.75);
    S.set(S.hyd.g.gain,clamp(h)*.55);S.set(S.hyd.s.playbackRate,1.15+clamp(h)*.55,.08);
    if(v){if(v.bump>.12){S.thump(v.bump*(cab?1.2:.8));v.bump=0}if(v.impact>.6){S.crash(clamp(v.impact/6,.12,1));v.impact=0}if(v.trailer&&v.trailer.bump>.2){S.thump(v.trailer.bump*.7);v.trailer.bump=0}
      S.beepT-=dt;if(v.sel=='R'&&v.on&&S.beepT<0){S.beepT=.95;S.tone(1180,1180,.4,'triangle',cab?.03:.07)}if(v.haz||v.sig&&Math.abs(v.steerT)>.5){S.tickT-=dt;if(S.tickT<0){S.tickT=1/3;S.tk=!S.tk;S.play('flasor',cab?1.8:.4,S.tk?1:.82,{to:S.m})}}}}
};
// Motor: devire göre perdelenen gerçek dizel kayıtları; rölanti, sürüş ve yük katmanları birbirine geçer
class EngineVoice{
  constructor(S){this.S=S;const X=S.x;this.g=X.createGain();this.g.gain.value=0;this.lp=X.createBiquadFilter();this.lp.type='lowpass';this.lp.frequency.value=9000;this.pk=X.createBiquadFilter();this.pk.type='peaking';this.pk.frequency.value=140;this.pk.Q.value=.7;this.pk.gain.value=0;this.g.connect(this.pk);this.pk.connect(this.lp);this.pn=X.createStereoPanner?X.createStereoPanner():X.createGain();this.lp.connect(this.pn);this.pn.connect(S.m);const rs=X.createGain();rs.gain.value=.1;this.lp.connect(rs);rs.connect(S.rv);
    this.V={};for(const k of Object.keys(SES.rpm))this.V[k]={...S.loop(k,this.g),r:SES.rpm[k]};this.wh=S.x.createOscillator();this.wh.type='sine';this.wg=X.createGain();this.wg.gain.value=0;this.wh.connect(this.wg);this.wg.connect(this.g);this.wh.start();const n=X.createBufferSource();n.buffer=S.N;n.loop=true;const f=X.createBiquadFilter();f.type='bandpass';f.frequency.value=2200;f.Q.value=.7;const g=X.createGain();g.gain.value=0;n.connect(f);f.connect(g);g.connect(this.g);n.start();this.air={f,g};this.sp=0;this.lo=0;this.l=0}
  update(v,cab,dist){const S=this.S,V=this.V;if(!v||v.rpm<40){S.set(this.g.gain,0,.09);return}const big=v.d.kind=='truck',l=this.l+=(v.load-this.l)*.14,r=v.rpm*(1+.005*Math.sin(G.t*8.3)*(1-l)),w={},d=sstep(big?820:1000,big?1450:1700,r);
    if(big){w.rolanti=.95*Math.sqrt(1-d);w.govde=.55*Math.sqrt(1-d)+.12;w.surus=Math.sqrt(d)*(.95-.5*l);w.yuk=(.25+.9*Math.sqrt(d))*Math.sqrt(l)*1.05;w.takir=.16+.3*l*(.4+.6*d)}
    else if(v.type=='fork'){w.forklift=.8+.35*l;w.takir=.12}else{w.ekskavator=.85+.3*l;w.yuk=.6*l*d;w.takir=.16}
    for(const k in V){const q=V[k],g=w[k]||0;S.set(q.g.gain,g,.05);if(g){S.set(q.s.playbackRate,clamp(r/q.r,.42,2.2),.035)}}
    S.set(this.g.gain,(.4+.2*l+.08*clamp(r/2100))*dist*(v.crank>0?.2:1)*(big?1.25:v.type=='fork'?.75:1.05)*(cab?.75:1),.06);S.set(this.lp.frequency,cab?1100+l*700:1800+10000*dist,.1);{const zor=big?l*sstep(1250,850,r):0;S.set(this.pk.gain,(cab?5:big?2:0)+zor*5);S.set(this.pk.frequency,140-zor*45);if(this.pn.pan){const e=Main.cam.matrixWorld.elements,c=Main.cam.position,dx=v.pos.x-c.x,dz=v.pos.z-c.z;S.set(this.pn.pan,cab?0:clamp((dx*e[0]+dz*e[2])/(Math.hypot(dx,dz)+6),-1,1)*.7,.1)}}
    const pr=l*clamp((r-700)/1100);this.sp+=(pr-this.sp)*.045;if(this.lo-pr>.12&&this.sp>.45&&big){S.noise(.38,'bandpass',4200,1400,.8,.1*dist);this.sp*=.55}this.lo=lerp(this.lo,pr,.12);
    S.set(this.wh.frequency,2400+this.sp*4200,.06);S.set(this.wg.gain,big?.009*this.sp*this.sp:0,.08);S.set(this.air.f.frequency,1000+this.sp*2200);S.set(this.air.g.gain,big?.05*this.sp*l*(cab?1.2:1):0,.06)}
}
