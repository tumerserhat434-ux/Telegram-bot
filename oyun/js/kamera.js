'use strict';
// ---- Kamera ayarları ve ağırlık hissi: araç hızlanınca geride kalır, frende öne yığılır, virajda yana yatar, bozuk yolda titrer ----
const Kam={fov:0,uz:1,tit:1,
  // bakış açısı oyuncunun bıraktığı yerde kalır: her kamera kendi açısını hatırlar, kendiliğinden geri dönmez
  bk:{},al(){[G.yawR,G.pit]=this.bk[G.cam]||[0,.2]},
  don(dx,dy){if(G.veh||G.yolcu){G.yawR=wrapA(G.yawR-dx);if(G.cam=='ic')G.yawR=clamp(G.yawR,-2.5,2.5)}else G.yaw-=dx;G.pit=clamp(G.pit+dy,-.25,1.35);if(G.veh||G.yolcu)this.bk[G.cam]=[G.yawR,G.pit]},
  ortala(){if(!(G.veh||G.yolcu))return;delete this.bk[G.cam];this.al();G.lookT=.4},
  s:{x:0,y:0,z:0,vx:0,vy:0,vz:0,r:0,n:0,px:0,py:0,pz:0},
  kayit(){return[this.fov,this.uz,this.tit]},
  yukle(k){if(!Array.isArray(k))return;this.fov=clamp(+k[0]||0,-14,20);this.uz=clamp(+k[1]||1,.7,1.7);this.tit=clamp(k[2]==null?1:+k[2]||0,0,1.5)},
  sifir(){Object.assign(this.s,{x:0,y:0,z:0,vx:0,vy:0,vz:0,r:0,n:0})},
  uygula(cam,v,dt,ic){const s=this.s;if(!(dt>0)||!this.tit)return;const h=Math.min(dt,.033),e=v.R.elements,ax=clamp((v.v.x-s.px)/dt,-12,12),ay=clamp((v.v.y-s.py)/dt,-18,18),az=clamp((v.v.z-s.pz)/dt,-12,12);s.px=v.v.x;s.py=v.v.y;s.pz=v.v.z;if(G.camB){this.sifir();return}
    const yan=ax*e[0]+ay*e[1]+az*e[2],ile=ax*e[6]+ay*e[7]+az*e[8],yk=clamp((v.mass||9e3)/16e3,.7,1.6),K=ic?70:26,C=ic?9:6.2; // ağır araçta salınım ağır ve büyük
    s.vx+=(-yan*(ic?.35:.85)*yk-s.x*K-s.vx*C)*h;s.vz+=(-ile*(ic?.55:1.5)*yk-s.z*K-s.vz*C)*h;s.vy+=(-ay*(ic?.30:.42)-s.y*K*1.8-s.vy*C)*h;const M=ic?.055:.55;for(const a of['x','y','z']){s[a]=clamp(s[a]+s['v'+a]*h,-M,M);if(Math.abs(s[a])>=M)s['v'+a]=0}
    // yolun pürüzü: amortisör hızı ve tekerin zemini
    let c=0;for(const w of v.wh)c+=Math.abs((w.comp||0)-(w.kc??w.comp??0)),w.kc=w.comp;c/=(v.wh.length||1)*Math.max(dt,.008);const sp=v.v.length(),n=clamp(c*.55+(v.spin||0)*.02*(v.mudUnder||0)+v.impact*.05,0,1);s.n=damp(s.n,n,n>s.n?14:4,dt);
    const t=G.t,k=this.tit,A=s.n*(ic?.010:.020)*clamp(sp/3+.3)*k+(v.on?(ic?.0009:.0004)*(1+v.load*2.2)*k:0),q=(f,p)=>Math.sin(t*f+p)*.6+Math.sin(t*f*1.73+p*2.1)*.4;
    {const S=G.sars||0;if(S>.01)cam.position.y+=Math.sin(t*74)*S*S*.13,cam.rotateZ(Math.sin(t*61+1)*S*S*.028)}const X=_kmV.set(s.x*k+q(31,0)*A,s.y*k+q(37,1.7)*A*1.3,s.z*k).applyMatrix3(v.R);cam.position.add(X);
    if(ic){cam.rotateZ((s.x*.35+q(23,2.2)*A*.35)*k);cam.rotateX((s.z*.30+q(27,.6)*A*.45)*k)}else{s.r=damp(s.r,clamp(yan*-.0045*yk,-.03,.03),2.2,dt);cam.rotateZ(s.r*k+q(19,1.1)*A*.18);cam.rotateX(q(29,2.9)*A*.16)}}
};
const _kmV=V3();
// ---- Ses katmanları: süspansiyon ve şasi gıcırtısı, kabin tıkırtısı, tavan damlası, çamur şapırtısı, yönlü çevre ----
const SesK={gt:1,tt:.5,st:.2,dt:.1,ct:3,f0:0,
  kur(S){const X=S.x,pan=(L,to)=>{if(!X.createStereoPanner)return null;const p=X.createStereoPanner();L.g.disconnect();L.g.connect(p);p.connect(to);return p};this.pc=pan(S.creek,S.w);this.pb=pan(S.birds,S.w);this.pb2=pan(S.birds2,S.w);
    // yaprak hışırtısı: rüzgârla kabaran geniş bant
    const n=X.createBufferSource(),f=X.createBiquadFilter(),g=X.createGain();n.buffer=S.N;n.loop=true;n.playbackRate.value=.6;f.type='bandpass';f.frequency.value=2600;f.Q.value=.35;g.gain.value=0;n.connect(f);f.connect(g);g.connect(S.w);n.start();this.yp=g;this.ypf=f},
  yon(p,a,cam){if(!p)return;const e=cam.matrixWorld.elements;p.pan.setTargetAtTime(clamp(e[0]*a[0]+e[2]*a[1],-1,1)*.75,Snd.x.currentTime,.15)},
  adim(dt,v,cab,cam){const S=Snd,e=cam.matrixWorld.elements,R=W.rain,kar=GU.uKar.value;if(!this.yp)return;
    const cx=cam.position.x,cz=cam.position.z;if(this.pc){const L=W.rivDist(cx-e[0]*25,cz-e[2]*25),Q=W.rivDist(cx+e[0]*25,cz+e[2]*25);this.pc.pan.setTargetAtTime(clamp((L-Q)/45,-.9,.9),S.x.currentTime,.2)}this.yon(this.pb,[.8,.6],cam);this.yon(this.pb2,[-.7,.7],cam);
    const gu=GU.uRuz.value*(.45+1.1*sstep(-.1,1,Math.sin(G.t*.42-(cx*.021+cz*.013))));S.set(this.yp.gain,.055*gu*(1-kar*.6)*(cab?.45:1),.35);S.set(this.ypf.frequency,1900+gu*1500,.4);
    if(!v||G.paused)return;const sp=v.v.length(),k=v.kys,big=v.d.kind=='truck',mu=v.mudUnder||0,ses=cab?1:.55;
    if(big){ // şasi burulunca ve yaylar yüklenince gıcırdar
      let c=0;for(const w of v.wh){const d=(w.comp||0)-(w.sc??w.comp??0);w.sc=w.comp;c=Math.max(c,Math.abs(d)/Math.max(dt,.008))}const b=k?Math.abs(k.f-this.f0)/Math.max(dt,.008):0;this.f0=k?k.f:0;this.gt-=dt;const z=clamp(c*.5+b*2.4);if(this.gt<0&&z>.22&&sp>.3){this.gt=.7+Math.random()*2.2;S.gicir(clamp(.25+z*.6)*ses*(v.mass>16e3?1.2:.85),1)}
      if(cab){this.tt-=dt*(1+z*6);if(this.tt<0&&z>.12){this.tt=.25+Math.random()*.7;S.play('el_freni',.10+z*.22,1.5+Math.random()*.7,{lp:3800,to:S.m,pan:rnd(.6)})}}}
    // çamurda patinaj: lastikten kopan topaklar ve çekilen çamurun emilmesi
    const pt=mu*clamp((v.spin||0)/3+sp*.05);this.st-=dt;if(pt>.12&&this.st<0){this.st=.10+Math.random()*.32/(.4+pt);S.play('camur',(.35+pt*.7)*ses,.62+Math.random()*.4,{n:8,pan:rnd(.5),lp:cab?1700:7000})}
    // tavana ve cama düşen iri damlalar
    if(cab&&R>.1){this.dt-=dt;if(this.dt<0){this.dt=(.03+Math.random()*.16)/R;const u=Math.random()<.6;S.noise(.028+Math.random()*.03,'bandpass',u?900+Math.random()*700:2600+Math.random()*1500,u?500:1800,u?5:3,(.05+Math.random()*.11)*R)}}}
};
