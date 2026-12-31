'use strict';
// Forklift yardımı: hedef paleti seçer, giriş yolunu gösterir, hizalar; "Paleti al / Dorseye yükle / Yere bırak" işini kendi yapar.
// Uzunluklar araç ekseninde: ayna 1.24, çatal ucu 2.29, şasi önü 1.19 m.
const Catal={o:null,h:null,m:null,
  // paletin hangi yüzünden, hangi yönle girilecek
  poz(v,p){const R=v.toW(_ct1.set(0,0,0),_ct1),x=p.pos.x-R.x,z=p.pos.z-R.z;let A,q;
    if(p.st=='deck'&&p.v){const e=p.v.fwd,t=Math.atan2(e.x,e.z);A=t+PI/2;if(Math.sin(A)*x+Math.cos(A)*z<0)A+=PI}
    else{const f=v.fwd,ya=Math.atan2(f.x,f.z),d=Math.atan2(x,z);let c=9;for(let i=0;i<4;i++){const a=p.a+i*PI/2,m=Math.abs(wrapA(a-d))+Math.abs(wrapA(a-ya))*.6;if(m<c){c=m;A=a}}}
    q=Math.abs(Math.sin(p.a-A))>.7?.6:.5;return this.olc(v,p.pos.x,p.pos.z,A,q,R)},
  // hedefe göre konum: uz = kalan boy, yan = yana kaçıklık (+ sol), ac = yön hatası
  olc(v,X,Z,A,q,R=v.toW(_ct1.set(0,0,0),_ct1)){const f=v.fwd,x=X-R.x,z=Z-R.z,s=Math.sin(A),c=Math.cos(A);return{A,q,X,Z,uz:x*s+z*c,yan:x*c-z*s,ac:wrapA(A-Math.atan2(f.x,f.z))}},
  // dorsedeki paletin merkezinden, girilen yandaki kenara uzaklık
  kenar(h){const p=h.p;if(!p||p.st!='deck')return 0;const e=p.v.R.elements;return p.v.d.deck.hw+p.lx*Math.sign(Math.sin(h.A)*e[0]+Math.cos(h.A)*e[2])},
  uzakta(v,p){const h=this.poz(v,p);h.p=p;return this.kenar(h)+1.21>2.2+h.q},
  bosalt(){const j=G.job;return!!(j&&j.kg&&G.zone.visible)},
  sec(v){const j=G.job,at=this.bosalt(),z=at&&zoneOf(j.to,'pal');let b=null,bs=1e9;for(const p of G.pallets){if(p.ag||p.st!='yer'&&p.st!='deck')continue;const D=Math.hypot(p.pos.x-v.pos.x,p.pos.z-v.pos.z);if(D>7.5)continue;
      if(p.job&&p.job==j){if(!at&&p.st=='deck')continue;if(at&&p.st=='yer'&&Math.abs(p.pos.x-z.x)<z.hw&&Math.abs(p.pos.z-z.z)<z.hl)continue}
      if(p.st=='deck'&&!p.v)continue;const h=this.poz(v,p);if(h.uz<1||Math.abs(h.ac)>1.1||Math.abs(h.yan)>2.6)continue;const s=h.uz+Math.abs(h.yan)*2.4+Math.abs(h.ac)*1.5+(p==this.h?.p?-.6:0);if(s<bs){bs=s;b=h;b.p=p}}return b},
  tip:v=>v.n.fork_carriage.localToWorld(_ct1.set(0,.03,.6)).y,
  dorse(v,p){let b=null,bs=11;for(const d of Vehs)if(d.d.deck&&d.root.visible!==false){const k=d.d.deck,l=d.toL(v.pos,_ct2);if(Math.abs(l.x)<1.6||Math.abs(l.x)>9)continue;const sg=Math.sign(l.x),e=d.fwd,A=Math.atan2(e.x,e.z)-sg*PI/2,f=v.fwd;if(Math.abs(wrapA(A-Math.atan2(f.x,f.z)))>1.25)continue;
      for(let z=k.z0+.95;z<k.z1-.9;z+=1.28){if(G.pallets.some(o=>o!=p&&o.st=='deck'&&o.v==d&&Math.abs(o.lz-z)<1.2+(o.ag?.l||0)))continue;const s=Math.abs(l.z-z)+Math.abs(l.x)*.5;if(s<bs&&Math.abs(l.z-z)<4){bs=s;b={d,z,sg,A}}}}return b},
  act(v){if(this.o)return{t:'Durdur',f:()=>this.birak()};if(!v.on||v.v.length()>2.5)return null;const p=v.f.pal;
    if(p){if(!(p.job&&p.job==G.job&&this.bosalt())){const y=this.dorse(v,p);if(y)return{t:'Dorseye yükle',f:()=>this.basla(v,{p,y,k:'yukle',f:'yaklas',y0:1})}}
      const s=supportUnder(p,p.pos.x,p.pos.y,p.pos.z);if(s.on)return{t:'Paleti dorseye bırak',f:()=>this.basla(v,{p,k:'yukle',f:'indir'})};
      const j=G.job,z=this.bosalt()&&zoneOf(j.to,'pal'),ic=z&&Math.abs(p.pos.x-z.x)<z.hw&&Math.abs(p.pos.z-z.z)<z.hl;return{t:ic?'Paleti buraya indir':'Paleti yere bırak',f:()=>this.basla(v,{p,k:'yer',f:'indir'})}}
    const h=this.h;if(!h)return null;return{t:'Paleti al',f:()=>{if(h.p.st=='deck'&&Ag.kayisli(h.p.v)){G.msg('Önce kayışları çöz','kotu');return}if(h.p.st=='deck'&&this.uzakta(v,h.p)){G.msg('Palet uzakta: dorsenin öbür yanından gir','kotu');return}this.basla(v,{p:h.p,k:'al',f:'yaklas'})}}},
  basla(v,o){this.o=o;o.v=v;o.t=o.dur=0;o.den=0;v.park=false;UI.sync();Snd.click()},
  birak(m){const o=this.o;if(!o)return;this.o=null;o.v.thr=0;o.v.f.il=0;o.v.v.x*=.2;o.v.v.z*=.2;o.v.w.y=0;o.v.sel='D';if(G.veh)UI.sync();if(m)G.msg(m,m.startsWith('Olmadı')?'kotu':'iyi')},
  // araca yavaş hız ve dönüş ver; tekerler buna uyar
  sur(v,h,sp,w){const f=v.fwd,x=f.x,z=f.z,n=Math.hypot(x,z)||1,o=this.o;o.sp=toward(o.sp||0,sp,h*2.2);v.v.x=x/n*o.sp;v.v.z=z/n*o.sp;v.w.y=w;v.sleep=0;v.sel=o.sp<-.02?'R':'D';v.thr=Math.abs(o.sp)*.3;v.brk=0;v.steer=toward(v.steer,clamp(w/(Math.abs(o.sp)+.25)*.9,-1,1)*(o.sp<0?-1:1),h*3);v.steerT=v.steer},
  adim(v,dt){const f=v.f;let o=this.o;if(o&&(o.v!=v||!v.on)){this.birak();o=null}
    if(!o){this.h=f.pal?null:this.sec(v);if(this.h)this.yardim(v,dt);return}
    if(In.brk>.05||In.gas>.05||UI.wheelId!=null||In.kol.a||["ileri","geri","sol","sag","kolY","kolA"].some(i=>Tus.bas(i))){this.birak('Kumanda sende');return}
    o.t+=dt;const p=o.p;if(o.t>45||!G.pallets.includes(p)){this.birak('Olmadı, biraz geriden tekrar dene');return}
    f.it=0;f.il=0;f.tilt=toward(f.tilt,0,dt*.1);const git=y=>{const e=y-this.tip(v);f.il=clamp(e*7,-1,1);return Math.abs(e)<.045||e<0&&f.lift<.01&&e>-.12};
    const R=v.toW(_ct1.set(0,0,0),_ct1),F=v.fwd,yol=o.lx==null?0:((R.x-o.lx)*F.x+(R.z-o.lz)*F.z)/dt;o.lx=R.x;o.lz=R.z;/* dayandı mı: ortalama ilerleme istenenin altında */o.or=lerp(o.or??0,yol,1-Math.exp(-7*dt));o.dur=Math.abs(o.sp||0)>.25&&o.or/o.sp<.4?o.dur+dt:0;
    let h;if(o.k=='al')h=o.f=='yaklas'||o.f=='kavra'?this.poz(v,p):null,h&&(h.p=p);else if(o.y){const y=o.y,w=y.d.toW(_ct2.set(y.sg*.68,y.d.d.deck.y,y.z),_ct2);h=this.olc(v,w.x,w.z,y.A,Math.abs(Math.sin(p.a-y.A))>.7?.6:.5)}this.h=null;
    if(o.f=='yaklas'){const yuk=o.k=='yukle',uc=yuk?1.24+h.q*2+.68:h.q+2.42,yer=yuk?h.uz-uc:h.uz-uc;// uç/palet hedefe değmeden kalan yol
      const T=yuk?o.y.d.toW(_ct3.set(o.y.sg,o.y.d.d.deck.y,o.y.z),_ct3).y+.24+(this.tip(v)-p.pos.y):p.pos.y+.035;const hz=git(T),y=Math.abs(h.yan),a=Math.abs(h.ac);
      const hiza=y<.13&&a<.13,ger=.35+y*1.7+a*.9;
      if(o.ge){const e=clamp(2*h.ac,-.6,.6);this.sur(v,dt,-1.1,e);if(yer>o.ge||o.dur>.5){o.ge=0;o.dur=0}return}
      if(yer>.0||hiza&&hz){if(yer<ger*.55&&!hiza&&o.den<4){o.den++;o.ge=ger+.5;return}
        const ist=clamp(Math.atan(1.7*h.yan),-.75,.75),e=wrapA(h.ac+ist);let sp=clamp(yer*.9+.3,.35,1.5)*Math.max(.35,Math.cos(e));if(yer<.12&&!(hiza&&hz))sp=0;if(yer<0)sp=.55;
        this.sur(v,dt,sp,clamp(3.2*e,-.9,.9)*(sp>0?1:0));const son=yuk?1.24+h.q:Math.max(1.27+h.q,this.kenar(h)+1.21);if(h.uz<son||o.dur>.35){if(yuk){o.f='indir'}else if(h.uz<2.2+h.q){o.f='kavra';o.yy=p.pos.y}else if(o.den++<4){o.ge=ger+.6}else this.birak('Olmadı, biraz geriden tekrar dene');o.dur=0}}
      else if(o.den<4){o.den++;o.ge=ger+.5}else this.birak('Olmadı, biraz geriden tekrar dene');return}
    if(o.f=='kavra'){this.sur(v,dt,0,0);f.il=.8;if(f.pal==p&&p.pos.y>o.yy+.2){o.f='cik';o.x=R.x;o.z=R.z;o.d=p.v0?1:0}else if(!f.pal&&this.tip(v)>o.yy+.35){o.f='yaklas';o.ge=1.6;if(o.den++>3)this.birak('Olmadı, biraz geriden tekrar dene')}return}
    if(o.f=='cik'){const d=Math.hypot(R.x-o.x,R.z-o.z),al=supportUnder(p,p.pos.x,p.pos.y,p.pos.z);if(o.bit==null)o.bit=al.on?2.9:0;if(d<o.bit&&o.dur<.6){this.sur(v,dt,-1.2,0);return}this.sur(v,dt,0,0);const g=groundH(p.pos.x,p.pos.z);if(p.pos.y>g+.42&&!al.on){f.il=-1;return}this.birak(this.bosalt()?'Palet çatalda. Yeşil alana götür':'Palet çatalda');return}
    if(o.f=='indir'){this.sur(v,dt,0,0);f.il=-.8;if(!f.pal){o.f='uzaklas';o.x=R.x;o.z=R.z;o.dur=0}return}
    if(o.f=='uzaklas'){const d=Math.hypot(R.x-o.x,R.z-o.z);git(p.pos.y+.04);if(d<1.9&&o.dur<.6){this.sur(v,dt,-1.2,0);return}this.birak(o.k=='yukle'?'Palet dorsede':'Palet yerinde')}},
  // elle kullanırken: çatal boyunu kendi ayarlar, palete yaklaşınca hafifçe hizaya çeker
  yardim(v,dt){const h=this.h,f=v.f,p=h.p,y=Math.abs(h.yan),a=Math.abs(h.ac);h.rel=this.tip(v)-p.pos.y;h.iyi=y<.2&&a<.2&&h.rel>-.1&&h.rel<.17;if(!v.on||v.sel!='D')return;const uc=h.uz-h.q-2.29;
    if(!f.il&&uc<3.6&&uc>-.05&&y<1.1&&a<.6)f.il=clamp((.035-h.rel)*7,-1,1);
    {const m=Math.max(0,(uc-.17)*(h.iyi?3:1.8))+(h.iyi?.9:0),n=v.speed;if(uc<2.2&&uc>-.25&&y<1&&n>m){const k=(m+(n-m)*Math.exp(-(m?20:60)*dt))/n;v.v.x*=k;v.v.z*=k;v.thr=Math.min(v.thr,.2)}}// hizasızken paleti itip devirmesin
    if(uc<1.7&&uc>-1&&y<.7&&a<.55&&v.speed>.12&&v.speed<2.4&&Math.abs(v.steerT)<.6){const e=wrapA(h.ac+clamp(Math.atan(1.7*h.yan),-.7,.7)),k=1-Math.exp(-9*dt);v.w.y+=(clamp(3*e,-1,1)*Math.min(1,v.speed*1.4)-v.w.y)*k;const t=clamp(h.yan,-.25,.25)*Math.min(1,v.speed)*.9,c=Math.cos(h.A),s=Math.sin(h.A),l=v.v.x*c-v.v.z*s;v.v.x+=c*(t-l)*k*.5;v.v.z-=s*(t-l)*k*.5}},
  // çataldaki palet aynaya oturur; dorseye bırakılan palet ortaya kayar ki iki yandan da alınabilsin
  yerles(dt){for(const p of G.pallets){if(p.uz)continue;if(p.st=='catal'&&p.v?.f){const n=Math.round(p.la/(PI/2))*PI/2,q=Math.abs(Math.sin(n))>.7?.6:.5;p.lx=toward(p.lx,0,dt*.4);p.lz=toward(p.lz,q+.06,dt*.75);p.la=toward(p.la,n,dt*.5)}
      else if(p.st=='deck'&&!p.ag&&p.v&&Math.abs(p.lx)>.1&&p.v.v.length()<.3&&!G.pallets.some(o=>o!=p&&o.st=='deck'&&o.v==p.v&&Math.abs(o.lz-p.lz)<1.02))p.lx=toward(p.lx,.1*Math.sign(p.lx),dt*.45)}},
  // --- gösterge ve yer çizgisi
  kur(){const g=new THREE.PlaneGeometry(1,1);g.rotateX(-PI/2);g.translate(0,0,-.5);this.m=new THREE.Mesh(g,new THREE.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{uC:{value:new THREE.Color()},uT:{value:0}},vertexShader:'varying vec2 k;void main(){k=vec2(position.x,-position.z);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
      fragmentShader:'uniform vec3 uC;uniform float uT;varying vec2 k;void main(){float x=abs(k.x),z=k.y*3.4;float e=smoothstep(.44,.46,x)*(1.-smoothstep(.485,.5,x));float r=(1.-smoothstep(.05,.062,abs(x-.24)))*.75;float o=fract(z*1.6+x*1.1+uT);float c=smoothstep(.0,.05,o)*(1.-smoothstep(.24,.3,o))*(1.-smoothstep(.13,.15,x));float a=max(max(e,r),c*.8)*(1.-smoothstep(.55,1.,k.y));gl_FragColor=vec4(uC,a*.85);}'}));this.m.renderOrder=5;this.m.frustumCulled=false;this.m.visible=false;G.scene.add(this.m);
    const b=new THREE.BoxGeometry(.17,.1,.012);this.c=[-.24,.24].map(x=>{const q=new THREE.Mesh(b,this.cm||(this.cm=new THREE.MeshBasicMaterial({transparent:true,opacity:.8,depthWrite:false})));q.position.x=x;return q});this.y=new THREE.Group();this.y.add(...this.c);this.y.visible=false;G.scene.add(this.y)},
  ciz(){if(!this.m)this.kur();const h=G.veh?.f&&this.h,g=!!h&&h.uz<8;this.m.visible=this.y.visible=g;if(!g)return;const s=Math.sin(h.A),c=Math.cos(h.A),p=h.p,u=this.m.material.uniforms,b=p.st=='deck'?this.kenar(h)+.04:h.q+.02;
    const x=p.pos.x-s*b,z=p.pos.z-c*b,L=3.4;const y0=groundH(x,z),y1=groundH(x-s*L,z-c*L);this.m.position.set(x,y0+.06,z);this.m.scale.set(1.15,1,L);this.m.rotation.set(Math.atan2(y1-y0,L),h.A,0,'YXZ');
    u.uT.value=-G.t*.8%1;const C=h.iyi?[.12,.9,.3]:Math.abs(h.yan)<.6&&Math.abs(h.ac)<.5?[1,.72,.1]:[1,.3,.16],n=.35+.9*Sky.day;u.uC.value.setRGB(C[0]*n,C[1]*n,C[2]*n);this.cm.color.copy(u.uC.value);
    this.y.position.set(p.pos.x-s*(h.q+.012),p.pos.y+.075,p.pos.z-c*(h.q+.012));this.y.rotation.y=h.A},
  hud(){const h=!this.o&&G.veh?.f&&!G.veh.f.pal&&this.h,e=$('#hiza'),g=!!h&&h.uz<5.5;if(e.hidden==g||e.hasAttribute('hidden')==g)e.toggleAttribute('hidden',!g);if(!g)return;e.classList.toggle('iyi',!!h.iyi);e.firstElementChild.lastElementChild.setAttribute('transform',`translate(${clamp(h.yan*92,-62,62).toFixed(1)} ${clamp(-(h.rel-.035)*95,-28,12).toFixed(1)}) rotate(${clamp(h.ac*25,-14,14).toFixed(1)} 75 31)`)}
};
const _ct1=V3(),_ct2=V3(),_ct3=V3();
