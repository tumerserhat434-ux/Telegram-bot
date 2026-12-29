'use strict';
// ---- Yıkama istasyonu: gezen köprü, dönen fırçalar, köpük, izlenen yıkama sahnesi ----
const KPK=[.93,.95,.97],DML=[.72,.78,.82];
const Yika={s:null,
  ucret:v=>Math.round((120+Math.max(v.mud,v.trailer?.mud||0)*260)/10)*10,
  yer(v){return YIKA.find(q=>{const dx=v.pos.x-q.x,dz=v.pos.z-q.z,c=Math.cos(q.a),k=Math.sin(q.a),u=dx*c-dz*k,l=dx*k+dz*c;return Math.abs(u)<2.6&&Math.abs(l)<15})},
  act(v){if(this.s)return{t:'Yıkanıyor',f(){}};const q=this.yer(v);if(!q)return null;const u=this.ucret(v),m=Math.max(v.mud,v.trailer?.mud||0);if(m<.12)return{t:'Araç zaten temiz',f(){}};return{t:`Şimdi yıka (${u} ₺)`,f:()=>this.basla(v,q,u)}},
  basla(v,q,u){if(this.s)return;if(G.money<u){G.msg('Paran yetmiyor','kotu');return}G.money-=u;Snd.cash();v.park=true;v.sel='N';v.thr=0;const f=v.fwd,n=[Math.sin(q.a),Math.cos(q.a)],yon=f.x*n[0]+f.z*n[1]>0?1:-1,L=v.trailer?[-12.4,4.4]:[-4.2,4],o=(v.pos.x-q.x)*n[0]+(v.pos.z-q.z)*n[1];
    // aracın istasyondaki başı ve sonu
    const a=o+(yon>0?L[0]:-L[1])-1.6,b=o+(yon>0?L[1]:-L[0])+1.6;this.s={v,q,t:0,a:clamp(a,-14,14),b:clamp(b,-14,14),n,m0:[v.mud,v.trailer?.mud||0],T1:6.5,T2:6,cam:G.cam,on:v.on};G.act=null;$('#oyun').classList.add('yik');$('#yikB').hidden=false;UI.free();Snd.yika(1)},
  bitir(){const s=this.s;if(!s)return;const v=s.v;v.mud=.02;if(v.trailer)v.trailer.mud=.02;GU.uYa.value=0;this.s=null;$('#oyun').classList.remove('yik');$('#yikB').hidden=true;G.camB=1;Snd.yika(0);G.msg('Pırıl pırıl oldu','iyi');Save.now()},
  // köprünün konumu: gidişte köpük + fırça, dönüşte durulama
  adim(dt){for(const q of YIKA){const s=this.s&&this.s.q==q?this.s:null;q.w=damp(q.w||0,s&&s.t<s.T1+s.T2+.6?1:0,2.5,dt);if(!s){const h=12.4;if(Math.abs(q.kp.position.z-h)>.01)q.kp.position.z=toward(q.kp.position.z,h,dt*4)}if(q.w>.01){q.r=(q.r||0)+dt*q.w*9;q.fD[0].rotation.y=q.r;q.fD[1].rotation.y=-q.r;q.fY.rotation.x=q.r}}
    const s=this.s;if(!s)return;const{v,q}=s;s.t+=dt;v.thr=0;v.park=true;const t=s.t-1.2,p=t<0?s.b:t<s.T1?lerp(s.b,s.a,t/s.T1):t<s.T1+s.T2?lerp(s.a,s.b,(t-s.T1)/s.T2):s.b;q.kp.position.z=t<0?lerp(12.4,s.b,sstep(0,1.2,s.t)):p;
    // -n yönünde: köpük köprünün geçtiği yerde, temizlik dönüşte köprünün gerisinde
    const o=q.x*s.n[0]+q.z*s.n[1],g1=t<s.T1;GU.uYa.value=1;GU.uYk.value.set(-s.n[0],-s.n[1],t<0?-1e5:g1?-(o+p):1e5,g1?1e5:t>s.T1+s.T2?-1e5:-(o+p));
    // fırça yüksekliği araca göre
    const P=q.g.localToWorld(_y1.set(0,0,q.kp.position.z)),l=v.toL(P,_y2),T=v.trailer,tl=T?T.toL(P,_y3):null;let H=2.1;if(Math.abs(l.z)<(v.d.on||3.6)+.4)H=v.type=='tir'?(l.z>v.d.seat[2]+1.3?2.6:3.6):3.1;if(tl&&Math.abs(tl.z)<5.7)H=T.cargoM>0?2.75:1.9;q.fY.position.y=damp(q.fY.position.y,g1?H+.5:4.0,3,dt);const ac=g1&&t>0?1.68:2.1;q.fD.forEach((m,i)=>m.position.x=damp(m.position.x,(i?-1:1)*ac,3,dt));
    if(t>0&&t<s.T1+s.T2+.5){const f=(n)=>{for(let i=0;i<n;i++){const y=Math.random()*3.4+.4,sd=Math.random()<.5?1:-1,ust=Math.random()<.45,L=q.g.localToWorld(_y1.set(ust?rnd(1.9):sd*2.35,ust?4.2:y,q.kp.position.z+rnd(.5)));const X=Math.cos(q.a),Z=-Math.sin(q.a),k=ust?0:-sd*(2.4+Math.random()*1.4);Particles.emit(g1&&Math.random()<.5?2.2:2,L.x,L.y,L.z,X*k+rnd(.5),ust?-3.4:-.4+rnd(.5),Z*k+rnd(.5),g1?.03+Math.random()*.06:.018+Math.random()*.03,.75,g1?KPK:DML,.75,0,1,.3)}if(Math.random()<dt*26){const L=q.g.localToWorld(_y1.set(rnd(2.6),.5+Math.random()*2.6,q.kp.position.z+rnd(.8)));Particles.emit(0,L.x,L.y,L.z,rnd(.7),.5,rnd(.7),.5,1.5,[.85,.88,.9],.16,.9,.02,.8)}};f(Math.min(7,Math.max(1,Math.round(dt*(G.q=='dusuk'?120:240)))))}
    v.mud=s.m0[0];if(v.trailer)v.trailer.mud=s.m0[1];$('#yikB i').style.width=clamp(s.t/(s.T1+s.T2+3.6))*100+'%';if(s.t>s.T1+s.T2+3.8)this.bitir()},
  // sahne kamerası: beş plan
  kamera(cam,dt){const s=this.s,q=s.q,t=s.t,z=q.kp.position.z,L=(x,y,w,o)=>q.g.localToWorld(o.set(x,y,w)),T=s.T1+s.T2+3.8;let p,h,f=46;const orta=(s.a+s.b)/2;
    if(t<3.2){p=L(-8.5,1.5,15.5-t*.7,_y1);h=L(0,1.9,6,_y2)}else if(t<6.4){p=L(-5.8,1.7,z-4.2,_y1);h=L(0,1.9,z+.6,_y2);f=54}else if(t<s.T1+1.4){p=L(-6.8,5.6,z-7,_y1);h=L(0,1.6,z,_y2);f=48}else if(t<s.T1+5){p=L(-7.2,1.1,orta-2+(t-s.T1)*.8,_y1);h=L(0,2,z,_y2);f=52}else{const a=(t-T)*.16-.9;p=L(Math.sin(a)*11.5,2.3,orta+Math.cos(a)*15,_y1);h=L(0,1.6,orta+1,_y2);f=44}
    p.y=Math.max(p.y,groundH(p.x,p.z)+.6);cam.position.copy(p);cam.lookAt(h);if(cam.fov!=f||cam.near!=.25){cam.fov=f;cam.near=.25;cam.updateProjectionMatrix()}cam.updateMatrixWorld()}
};
