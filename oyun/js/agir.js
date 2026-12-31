'use strict';
// ---- Ağır araç hissi: yükle kayan ağırlık merkezi, düşük vites, kabin yaylanması, şasi burulması ----
const DUSUK=1.75,DUSUK_HIZ=16;                 // dağıtıcı kutusu oranı ve bu viteste gidilebilecek en yüksek hız (km/s)
const Agir={
  // yük nerede: araç ekseninde kg ve merkez
  yuk(v,o){if(v.bed&&v.d.ks){const b=v.bed,m=v.mass-v.mass0,K=v.d.ks,a=b.a||0,h=.12+K.H*.5*clamp(b.fill/b.cap),l=K.L*.5;o.set(0,K.hy+h*Math.cos(a)+l*Math.sin(a),K.hz+l*Math.cos(a)-h*Math.sin(a));return m}
    if(v.d.deck){let m=0,x=0,z=0,y=0;for(const p of G.pallets||[])if(p.st=='deck'&&p.v==v){m+=p.kg;x+=p.lx*p.kg;z+=p.lz*p.kg;y+=((p.ly||0)+(p.ag?p.H*.32:.6))*p.kg}if(m>0)o.set(x/m,y/m,z/m);return m}return 0},
  // ağırlık merkezi yükün yerine ve yüksekliğine göre yer değiştirir; araç zıplamasın diye konum da birlikte kayar
  merkez(v,dt){if(!v.bed&&!v.d.deck||v.uzak)return;const c=v.d.com,m=this.yuk(v,_ag1),t=_ag2.set(c[0],c[1],c[2]);if(m>50)t.multiplyScalar(v.mass0).addScaledVector(_ag1,m).divideScalar(v.mass0+m);t.sub(v.com);if(t.lengthSq()<4e-6)return;t.multiplyScalar(1-Math.exp(-3*dt));v.com.add(t);v.pos.add(t.applyMatrix3(v.R))},
  // kabin takozları: ivmeye göre öne, arkaya ve yana yatar; şasi burulması ön ve arka dingilin farkından
  kabin(v,dt){const K=v.kg;if(!K)return;const s=v.kys??={a:0,b:0,va:0,vb:0,f:0,vx:0,vy:0,vz:0,y:0,yv:0};if(dt<=0)return;const e=v.R.elements,h=Math.min(dt,.033),dx=(v.v.x-s.vx)/dt,dy=(v.v.y-s.vy)/dt,dz=(v.v.z-s.vz)/dt;s.vx=v.v.x;s.vy=v.v.y;s.vz=v.v.z;
    const ax=clamp(dx*e[0]+dy*e[1]+dz*e[2],-9,9),ay=clamp(dx*e[3]+dy*e[4]+dz*e[5],-14,14),az=clamp(dx*e[6]+dy*e[7]+dz*e[8],-9,9);
    let on=0,ar=0,n=0,m=0;for(const w of v.wh){if(w.z>0){on+=w.comp*w.s;n++}else{ar+=w.comp*w.s;m++}}const bur=clamp((n?on/n:0)-(m?ar/m:0),-.2,.2);s.f=damp(s.f,bur*.20,6,h);
    s.va+=(-az*.55-s.a*95-s.va*5.5)*h;s.a=clamp(s.a+s.va*h,-.05,.05);s.vb+=(ax*.55-s.b*95-s.vb*5.5)*h;s.b=clamp(s.b+s.vb*h,-.05,.05);s.yv+=(-ay*.10-s.y*150-s.yv*7)*h;s.y=clamp(s.y+s.yv*h,-.035,.035);
    const ic=(v==G.veh||v==G.yolcu)&&G.cam=='ic',tr=v.on?.0011*(1+v.load*1.6)*clamp(900/Math.max(500,v.rpm),.4,1.5):0,p=K.pv,a=ic?0:s.a,b=ic?0:s.b+s.f*.55+Math.sin(G.t*53)*tr;
    K.rotation.set(a,0,b);_ag1.set(-p[0],-p[1],-p[2]).applyEuler(K.rotation);K.position.set(p[0]+_ag1.x,p[1]+_ag1.y+(ic?0:s.y+Math.sin(G.t*71)*tr*.6),p[2]+_ag1.z);
    const B=v.n.kamyon_bed;if(B&&v.bed)B.rotation.z=-s.f*.7},
  // dış kabin parçalarını yaylı takıma topla (şasiye bağlı olanlar yerinde kalır)
  topla(v,T,ek){const K=v.kg=new THREE.Group(),sb=new Set([T.sas,T.dep,T.ekp].filter(Boolean));K.pv=[0,1.05,(v.d.w[0]?.[1]??2.5)-.2];ek(K);for(const q of[...v.kab,...v.kpi.ark])if(q.parent==v.root&&!sb.has(q.geometry))K.add(q)},
  dusuk(v){if(!v||v.d.kind!='truck')return;v.low=!v.low;Snd.shift(v);Snd.airHiss(.15,.2);UI.toast(v.low?'Düşük vites: çekiş iki katına yakın, en çok '+DUSUK_HIZ+' km/sa':'Yüksek vites')}
};
const _ag1=V3(),_ag2=V3();
