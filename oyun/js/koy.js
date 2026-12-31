'use strict';
// ---- Dağ evleri ve köy eşyaları: katmanlı dokulu tek malzeme, üç ayrıntı seviyesi, pencere içi, yosun, ıslanma ----
const EVISIK=`vec3 evIci(vec2 p,vec2 sz,vec3 d,float sd,float isk,out vec3 em){em=vec3(0.);vec2 a=vec2(-1.1,-.95),b=sz+vec2(1.1,.75);float dz=2.6;d.z=min(d.z,-.02);
 float tz=-dz/d.z,tx=(d.x>0.?(b.x-p.x):(a.x-p.x))/(d.x>0.?max(d.x,1e-3):min(d.x,-1e-3)),ty=(d.y>0.?(b.y-p.y):(a.y-p.y))/(d.y>0.?max(d.y,1e-3):min(d.y,-1e-3));float t=min(tz,min(tx,ty));vec3 h=vec3(p,0.)+d*t;
 vec3 c=t==tz?mix(vec3(.42,.33,.23),vec3(.34,.38,.33),step(.5,fract(sd*7.3))):t==ty?(d.y<0.?vec3(.20,.12,.07):vec3(.36,.30,.23)):vec3(.38,.30,.21);
 if(t==tz){vec2 q=h.xy;/* arka duvarda dolap, raf ve çerçeve */float w=fract(sd*3.7)*(sz.x-.4);if(abs(q.x-w)<.55&&q.y<sz.y*.42)c=vec3(.16,.09,.05);if(abs(q.x-w-1.1)<.28&&abs(q.y-sz.y*.62)<.2)c=vec3(.12,.14,.13);if(abs(q.y-sz.y*.80)<.03&&abs(q.x-w)<.6)c=vec3(.14,.08,.05);}
 else if(t==tx)c*=.8+.2*step(.5,fract(h.z*2.5));
 vec3 l=vec3((a.x+b.x)*.5,b.y-.35,-1.3)-h;float k=1./(.35+dot(l,l)*.55);em=c*vec3(1.,.58,.24)*k*isk*2.6;return c*(.10+.16*exp(-(-h.z)*1.1));}
`;
const Koy={M:{},EV:['kutuk','yayla','ikikat','kulube','terk','ciftlik','ahir','ormanci','yamac','kereste','serender','mavi'],
  U:{tKc:{value:null},tKn:{value:null}},
  // ikili blok -> geometriler
  geo(){this.ac(KOYM);for(const k of['KOYB','KOYS','KOYT','KOYR']){const D=window[k];if(!D)continue;this.ac(D);for(const t of['ev','es'])Object.assign(KOYM[t],D[t]);window[k]=null}},
  ac(D){const s=atob(D.b),b=new Uint8Array(s.length);for(let i=0;i<b.length;i++)b[i]=s.charCodeAt(i);D.b=null;const B=b.buffer;
    for(const t of['ev','es'])for(const n in D[t]){const e=D[t][n];this.M[n]={...e,g:e.L.map(([o,v,m])=>{const g=new THREE.BufferGeometry(),q=new Int16Array(B,o,v*4),p=new Float32Array(v*3);for(let i=0;i<v;i++){p[i*3]=q[i*4]/1000;p[i*3+1]=q[i*4+1]/1000;p[i*3+2]=q[i*4+2]/1000}o+=v*8;const A=(a,k,c)=>g.setAttribute(a,new THREE.BufferAttribute(k,c[0],c[1]));
      A('position',p,[3]);A('normal',new Int8Array(B,o,v*4),[4,true]);o+=v*4;A('kuv',new Uint16Array(B,o,v*2),[2]);o+=v*4;A('kk',new Uint8Array(B,o,v*4),[4]);o+=v*4;A('kc',new Uint8Array(B,o,v*4),[4,true]);o+=v*4;g.setIndex(new THREE.BufferAttribute(new Uint16Array(B,o,m),1));return g})}}},
  async doku(sz){const D=KOYD,n=D.c.length,c=document.createElement('canvas');c.width=c.height=sz;const g=c.getContext('2d',{willReadFrequently:true}),A=[0,1].map(()=>new Uint8Array(sz*sz*4*n));
    await Promise.all([D.c,D.n].flatMap((L,j)=>L.map(async(s,k)=>{const i=new Image();i.src=s;await i.decode();g.drawImage(i,0,0,sz,sz);A[j].set(g.getImageData(0,0,sz,sz).data,k*sz*sz*4);L[k]=null})));c.width=c.height=1;window.KOYD=null;
    A.forEach((d,i)=>{const t=new THREE.DataArrayTexture(d,sz,sz,n);t.format=THREE.RGBAFormat;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.minFilter=THREE.LinearMipmapLinearFilter;t.magFilter=THREE.LinearFilter;t.generateMipmaps=true;t.anisotropy=sz>900?(i?2:4):1;if(!i)t.colorSpace=THREE.SRGBColorSpace;t.needsUpdate=true;this.U[i?'tKn':'tKc'].value=t})},
  malzeme(){const m=new THREE.MeshStandardMaterial({roughness:.9,metalness:0});m.onBeforeCompile=s=>{Object.assign(s.uniforms,pick('uWet','uKar','tNoi','uNight','uTime','uRuz'),this.U);
      s.vertexShader=s.vertexShader.replace('#include <common>',`#include <common>
attribute vec2 kuv;attribute vec4 kk,kc;
#ifdef USE_INSTANCING
attribute vec4 iEv;
#endif
uniform float uTime,uRuz;varying vec2 vKu;varying vec3 vKt,vYp,vKs;varying vec4 vEv;varying float vYn,vLy;flat varying vec2 vKl;`).replace('#include <begin_vertex>',`#include <begin_vertex>
 vKu=kuv/2048.;vKt=kc.rgb*1.25;vKl=vec2(kk.x,kk.z);vKs=vec3(kk.y/255.,0.,0.);vLy=position.y;mat4 iM=modelMatrix;vEv=vec4(-.7,0.,.5,0.);
 #ifdef USE_INSTANCING
 iM=modelMatrix*instanceMatrix;vEv=iEv;
 #endif
 if(kk.w>0.){float w=kk.w/255.,f=iM[3].x+iM[3].z+position.x*1.7;transformed.z+=w*(uRuz*.34*(.6+.4*sin(uTime*1.1+f*.3))+(.04+.15*uRuz)*sin(uTime*(2.4+uRuz*2.)+f*1.9+position.y*2.2));transformed.y+=w*w*uRuz*.10;}
 vYp=(iM*vec4(transformed,1.)).xyz;vYn=normalize(mat3(iM)*normal).y;`);
      s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>
varying vec2 vKu;varying vec3 vKt,vYp,vKs;varying vec4 vEv;varying float vYn,vLy;flat varying vec2 vKl;uniform float uWet,uKar,uNight;uniform sampler2D tNoi;uniform highp sampler2DArray tKc,tKn;float kAo,kRo,kYs,kCm;vec3 kEm,kNr;
`+YOS+EVISIK).replace('#include <map_fragment>',`
 kAo=.24+.76*vKs.x;kEm=vec3(0.);kCm=step(17.5,vKl.x)*step(vKl.x,18.5);{vec4 kt=texture(tKc,vec3(vKu,vKl.x)),kn=texture(tKn,vec3(vKu,vKl.x));kNr=vec3(kn.rg*2.-1.,1.);kRo=kn.b;
 vec4 g1=texture2D(tNoi,vYp.xz*.043+vYp.y*.061),g2=texture2D(tNoi,vec2(vYp.x+vYp.z,vYp.y*.35)*.31);
 if(kCm>.5&&vKt.b>.7&&abs(vKt.b-1.)>.05){/* düz cam ve ayna: perdesiz, arkası görünmez */float ay=step(.95,vKt.b);vec3 c=mix(vec3(.060,.070,.070),vec3(.30,.34,.35),ay)*(.75+.5*g2.r);c=mix(c,vec3(.20,.18,.15),.45*smoothstep(.55,.85,g1.g));diffuseColor.rgb=c;kNr=vec3((g1.r-.5)*.02,(g2.r-.5)*.02,1.);kRo=.05+.3*smoothstep(.5,.9,g1.g);kYs=0.;}
 else if(kCm>.5){vec2 sz=vKt.rg*2.55,p=vKu;vec3 dx=dFdx(-vViewPosition),dy=dFdy(-vViewPosition),N=normalize(cross(dx,dy));vec2 ux=dFdx(p),uy=dFdy(p);vec3 T=normalize(dx*uy.y-dy*ux.y),B_=normalize(dy*ux.x-dx*uy.x);if(ux.x*uy.y-ux.y*uy.x<0.){T=-T;B_=-B_;}
  vec3 V=normalize(-vViewPosition);float id=fract(vKl.y*.137+vEv.x*17.31),ac=vEv.y*step(id,.78);vec3 e;vec3 c=evIci(p,sz,vec3(dot(V,T),dot(V,B_),dot(V,N)),id,ac,e);
  /* perde: iki yanda kıvrımlı kumaş, üstte kısa farbala */float x=min(p.x,sz.x-p.x)/sz.x,k1=.5+.5*sin(p.x*62.+sin(p.y*3.)*1.2),pw=(.16+.16*fract(id*5.1))*(1.-.35*smoothstep(.75,.2,p.y/sz.y));float pr=max(smoothstep(pw+.01,pw,x),smoothstep(.80,.81,p.y/sz.y+.012*sin(p.x*40.)))*step(vEv.z,.9);
  vec3 pc=mix(vec3(.62,.57,.47),vec3(.50,.30,.22),step(.62,fract(id*11.7)))*(.62+.38*k1);c=mix(c,pc*(.42+.3*(1.-uNight)),pr);e=mix(e,pc*vec3(1.,.60,.27)*ac*.95,pr);
  float tz=(1.-smoothstep(.0,.13,min(min(p.x,sz.x-p.x),min(p.y,sz.y-p.y))))*.5*g2.r;c=mix(c,vec3(.20,.18,.15),tz+vEv.w*.45*g2.g);diffuseColor.rgb=c;kEm=e*mix(.35,1.,uNight)*(1.-tz*.5);kNr=vec3((g1.r-.5)*.03,(g2.r-.5)*.03,1.);kRo=.07+.25*tz+vEv.w*.4*g2.g;kYs=0.;}
 else{float by=step(23.5,vKl.x)*step(vKl.x,25.5);/* boyalı sac: renk yalnız boyada, pas kendi renginde */vec3 c=kt.rgb*mix(vKt,vec3(.92),by*smoothstep(.10,.30,(kt.r-kt.b)/max(kt.r,.02)))*1.16;c*=.84+.32*g1.r;c*=1.-.22*smoothstep(.45,.8,g2.r)*(1.-abs(vYn));/* yağmur akıntısı */
  float ct=step(8.5,vKl.x)*step(vKl.x,12.5),ts=step(5.5,vKl.x)*step(vKl.x,8.5);
  c=mix(c,vec3(dot(c,vec3(.33)))*vec3(1.02,.99,.93),vEv.w*.45);
  float ck=smoothstep(.85,-.15,vLy+g2.g*.7-.2)*(.28+.42*g1.g)*(vEv.x<0.?.22:1.);c=mix(c,vec3(.115,.082,.055)*(.7+.6*g2.r),ck*(1.-step(20.5,vKl.x)*step(vKl.x,21.5)));
  kYs=yosun(vYp,vYn,(.30+.75*vEv.z)*(ct*.72+ts*.8+(1.-ct)*(1.-ts)*.55))*smoothstep(.25,.6,vYn+ts*.35)*step(.5,abs(vKl.x-20.))*(1.-step(20.5,vKl.x)*step(vKl.x,21.5))*(1.-by*.75)*step(vKl.x,28.5);kYs=max(kYs,ts*smoothstep(1.1,.0,vLy+g2.b*.9)*smoothstep(.35,.75,g1.b)*.8);
  c=mix(c,mix(vec3(.030,.050,.012),vec3(.110,.135,.032),g2.g)*(.55+dot(c,vec3(.33))*2.2),kYs);
  float wt=uWet*mix(.35,1.,smoothstep(.35,.8,kAo))*mix(.6,1.,step(.1,vYn));c*=1.-wt*.36;kRo=mix(kRo,mix(.28,.5,kYs),wt*.72);kRo=mix(kRo,.95,ck*.5);
  c=mix(c,vec3(.72,.76,.82),uKar*.85*smoothstep(.2,.6,vYn+g2.r*.2)*smoothstep(.3,.7,kAo));if(vKl.y>254.)kEm=vec3(1.,.52,.18)*(uNight*2.6+.12);diffuseColor.rgb=c;}}`)
      .replace('#include <roughnessmap_fragment>','float roughnessFactor=clamp(kRo,.05,1.);').replace('#include <normal_fragment_maps>',`{vec3 q0=dFdx(-vViewPosition),q1=dFdy(-vViewPosition);vec2 s0=dFdx(vKu),s1=dFdy(vKu);vec3 N=normal,a=cross(q1,N),b=cross(N,q0),T=a*s0.x+b*s1.x,B_=a*s0.y+b*s1.y;float dt=max(dot(T,T),dot(B_,B_)),sc=dt==0.?0.:faceDirection*inversesqrt(dt);normal=normalize(T*sc*kNr.x*1.25*(1.-kYs*.6)+B_*sc*kNr.y*1.25*(1.-kYs*.6)+N);}`)
      .replace('#include <emissivemap_fragment>','totalEmissiveRadiance+=kEm;').replace('#include <aomap_fragment>',`{float ao=kAo;reflectedLight.indirectDiffuse*=ao;reflectedLight.directDiffuse*=mix(1.,ao,.35);reflectedLight.indirectSpecular*=mix(ao*ao,1.,kCm);reflectedLight.directSpecular*=ao;}`)};
    m.customProgramCacheKey=()=>'koy';return m},
  // köyler ve mahalleler: [yol, ilk örnek (<0 ise sondan, <1 ise oran), uzunluk (2 m'lik örnek), ev sayısı, ad]
  MAH:[[15,34,250,15,'Sisliyayla Mahallesi'],[1,-190,160,7,'Dereağzı'],[0,.30,120,5,'Kuzulu'],[4,.70,90,4,'Çamdibi'],[2,.34,120,5,'Kestanelik'],[3,.45,110,5,'Fındıklı'],[7,.35,150,7,'Ardıçlı'],[8,.42,170,8,'Güneyce'],[9,.45,110,5,'Kavaklıdere'],[10,.40,150,6,'Ortaköy'],[12,.45,120,5,'Karaçam'],[13,.40,140,6,'Taşlıyayla'],[14,.45,130,5,'Yukarı Oba'],[16,.30,130,5,'Ilıcaköy'],[18,.42,150,6,'Boğazönü'],[18,.80,90,4,'Sınırüstü'],[19,.30,160,7,'Söğütlü'],[19,.72,160,7,'Akdere'],[20,.55,120,5,'Kayabaşı'],[21,.35,150,6,'Ahlatlı'],[21,.75,130,5,'Gürgenli'],[22,.40,120,5,'Kuşluca'],[23,.35,150,6,'Alacayayla'],[23,.75,120,5,'Yaylaönü'],[24,.50,130,4,'Karlık'],[25,.40,120,4,'Rüzgârlı'],[26,.35,140,5,'Sarıçam'],[28,.45,130,5,'Pınarbaşı'],[29,.40,160,7,'Irmakköy'],[30,.50,140,5,'Ovacık'],[31,.35,130,5,'Dikyamaç'],[32,.40,170,7,'Düzköy'],[33,.45,150,5,'Bozburun'],[34,.40,140,5,'Killik'],[35,.50,160,6,'Harmanlı'],[36,.40,140,5,'Meşeli']],
  E:[],S:[],L:[],sg:[],
  // sahalardaki eski köy evlerinin yerine yeni modeller
  SAHA:{ev0:['kutuk','ciftlik','yayla'],ev1:['mavi','ormanci','ikikat'],ev2:['ikikat','kulube','mavi'],ev3:['yayla','kutuk','kulube'],ahir:['ahir'],traktor:['traktor']},
  // saha yapıları: düz boyalı eski parçaların yerine ayrıntılı modeller (assets/sanayi.js); çarpışma kutuları çağıranda, taban ölçüleri aynı
  SAN:{tamirci:['s_tamir'],ambar:['s_ambar'],atolye:['s_atolye'],ofis:['s_ofis'],kulube:['s_kulube'],hangar:['s_hangar'],konteyner:['s_konteyner','s_kont1','s_kont2','s_kont3'],silo:['s_silo'],kirici:['s_kirici'],bant:['s_bant'],kuyu:['s_kuyu'],vagon:['s_vagon'],sukule:['s_sukule'],hizar:['s_hizar'],tank:['s_tank'],komur:['s_komur'],apart0:['s_apart0'],apart1:['s_apart1'],apart2:['s_apart2'],dukkan:['s_dukkan'],bina:['s_bina'],belediye:['s_bina1'],fabrika:['s_fabrika'],baca:['s_baca'],kule:['s_kule'],firin:['s_firin'],gumruk_kapi:['s_gumruk'],cami:['s_cami'],saat:['s_saat'],insaat:['s_insaat']},yapi:[],
  san(n,x,z,a,o){const L=this.SAN[n],k=L[Math.floor(Math.abs(x*7.3+z*3.1))%L.length],q={n:k,x,z,a,y:macroH(x,z)+(o.y||0),esya:1,c:0,sc:o.sc||1};this.sg.push(q);this.yapi.push(q)},
  saha(n,s,x,z,a){const L=this.SAHA[n],k=L[(this.sn=(this.sn||0)+1)%L.length];this.sg.push({n:k,x,z,a,saha:s,s:(this.sn*.618)%1,on:0,esya:!KOYM.ev[k]})},
  // dünya kurulurken: yer seçimi, zemin düzleme ve avlu (herkeste aynı sonuç: sabit tohum)
  yer(at,X){const H=W.H,r=rng(8123),evler=this.E,_=0;
    const uygun=(x,z,R)=>{if(Math.abs(x)>WS/2-140||Math.abs(z)>WS/2-140||W.rivDist(x,z)<R+20||W.yolDist(x,z)<R+3)return false;for(const s in SITES)if(Math.hypot(x-SITES[s].x,z-SITES[s].z)<SITES[s].r+R+9)return false;return!W.gol.some(g=>Math.hypot(g.x-x,g.z-z)<g.r+R+22)&&!evler.some(e=>Math.hypot(e.x-x,e.z-z)<R+e.R+4)};
    const egim=(x,z,R)=>{let a=1e9,b=-1e9,m=0,gx=0,gz=0;for(let i=0;i<8;i++){const t=i*PI/4,c=Math.cos(t),k=Math.sin(t),h=macroH(x+c*R,z+k*R);a=Math.min(a,h);b=Math.max(b,h);m+=h/8;gx+=h*c;gz+=h*k}return{d:b-a,m,a,b,i:Math.atan2(-gx,-gz)}};
    const koy=(n,x,z,a,m,e,uz)=>{const M=KOYM.ev[n],k=M.k,R=Math.max(Math.hypot(k[3],k[5]),Math.hypot(k[0],k[2]))*.86,o={n,x,z,a,m,R,uz,t:!!M.terk,s:r(),on:M.on};
      // teras: evin altı düz, çevresi doğal eğime yumuşakça bağlanır; yola dokunmaz
      const y=o.y=e.d>2.2?lerp(e.a,e.b,.42):e.m,c=Math.cos(a),q=Math.sin(a),P=R+13;for(let j=Math.ceil((z-P+WS/2)/HC);j<=(z+P+WS/2)/HC;j++)for(let i=Math.ceil((x-P+WS/2)/HC);i<=(x+P+WS/2)/HC;i++){const u=at(i)-x,v=at(j)-z,lx=u*c-v*q,lz=u*q+v*c,d=Math.hypot(Math.max(k[0]-lx,lx-k[3],0),Math.max(k[2]-lz,lz-k[5]-1.2,0)),K=j*HN+i,yd=Math.abs(HF[W.D[K]]);if(yd<5.4)continue;H[K]=lerp(H[K],y,(1-sstep(2.4,11,d))*sstep(5.4,9.5,yd));
        if(!(i&1)&&!(j&1)){const f=((j>>1)*NN+(i>>1))*4,w=(.58-.20*(o.t?1:0))*(1-sstep(1.5,uz?5:8.5,d+pn(at(i)*.2,at(j)*.2)*2.4));X[f+2]=Math.max(X[f+2],w*255)}}
      evler.push(o);return o};
    let son='';this.MAH.forEach(([ri,f,L,n,ad],mi)=>{const P=W.roads[ri].P,N=P.length,rd=W.roads[ri];let k0=f<0?N+f:f<1?Math.round(f*N-L/2):f;k0=clamp(k0,40,N-L-34);const hv=[],ilk=evler.length;let yan=r()<.5?1:-1;
      for(let j=0;j<n;j++){yan=r()<.72?-yan:yan;let iy=null,ic=1e9;for(let t=0;t<14;t++){const k=clamp(Math.round(k0+(j+.1+r()*.8)/n*L),6,N-8),s=t<9?yan:-yan,p=P[k],q=P[k+1],ra=Math.atan2(q[0]-p[0],q[1]-p[1]),nx=Math.cos(ra)*s,nz=-Math.sin(ra)*s,d=rd.yw[k]+11.5+r()**1.6*(t>6?26:15),x=p[0]+nx*d,z=p[1]+nz*d;if(!uygun(x,z,6.8))continue;const e=egim(x,z,6);const dy=Math.abs(e.m-rd.h[k]);if(e.d>5.4||dy>7||e.a<suB(x,z)+1.4)continue;const c=e.d+dy*.35+(d-rd.yw[k]-11.5)*.05+r()*.5;if(c<ic){ic=c;iy={x,z,e,ra,nx,nz,k,d}}}
        if(!iy)continue;let ad_;if(iy.e.d>2.7){do ad_=['yamac','serender','yayla','ormanci','kutuk','ciftlik'][r()*6|0];while(ad_==son)}else{do ad_=['kutuk','yayla','ikikat','kulube','terk','ciftlik','ahir','ormanci','yamac','kereste','serender','mavi'][mi==0&&j<12?(j*5+3)%12:r()*12|0];while(ad_==son||ad_=='yamac'&&iy.e.d<.8&&r()<.8||ad_=='terk'&&mi&&r()<.45||ad_=='kereste'&&r()<.5)}son=ad_;
        const dg=ad_=='yamac'||ad_=='serender'&&iy.e.d>2.7?iy.e.i:Math.atan2(-iy.nx,-iy.nz);const o=koy(ad_,iy.x,iy.z,dg+(r()-.5)*(iy.e.d>2.7?.3:.55),mi,iy.e);o.yol=[iy.k,ri];hv.push(o)}
      if(hv.length){let x=0,z=0;for(const o of hv){x+=o.x/hv.length;z+=o.z/hv.length}this.L.push({ad,x,z,ri,k0,k1:k0+L,ev:evler.slice(ilk)})}});
    // sırtlarda ve uzak yamaçlarda tek evler
    for(let i=0,g=0;i<900&&g<46;i++){const R_=W.roads[r()*W.yolE|0],p=R_.P[(20+r()*(R_.P.length-40))|0],a=r()*TAU,d=58+r()*210,x=p[0]+Math.cos(a)*d,z=p[1]+Math.sin(a)*d;if(W.yolDist(x,z)<44||!uygun(x,z,14))continue;const e=egim(x,z,6);if(e.d>4.4||e.m<suB(x,z)+3||e.m>262)continue;const n=['kutuk','kulube','yayla','terk','ormanci','serender','yamac','mavi'][e.d>2.4?4+(r()*3|0):r()*8|0];koy(n,x,z,e.d>1.2?e.i:Math.atan2(p[0]-x,p[1]-z)+(r()-.5)*.8,-1,e,1);g++}
    // meralar: çiftliklerin yanında otu kısa, eğimi az otlak
    let c=0;for(const o of evler){const cf=o.n=='ciftlik'||o.n=='ahir';if(o.saha||o.t||o.n=='kereste'||!cf&&r()>.16)continue;let iy=null,ic=2.6;for(let i=0;i<40;i++){const a=r()*TAU,d=o.R+13+r()*30,x=o.x+Math.sin(a)*d,z=o.z+Math.cos(a)*d;if(W.yolDist(x,z)<15||W.rivDist(x,z)<24||evler.some(e=>Math.hypot(e.x-x,e.z-z)<e.R+9)||W.gol.some(g=>Math.hypot(g.x-x,g.z-z)<g.r+14)||Object.values(SITES).some(s=>Math.hypot(s.x-x,s.z-z)<s.r+14))continue;const e=egim(x,z,9);if(e.d<ic*2&&e.a>suB(x,z)+2){ic=e.d/2;iy=[x,z]}}if(!iy)continue;const inek=cf&&c++%2==0,R=inek?12:10.5,[x,z]=iy;o.mera={x,z,r:R-1.5,n:inek?'inek':'koyun',k:inek?3+(r()*3|0):6+(r()*4|0)};
      for(let j=Math.ceil((z-R-6+WS/2)/NC);j<=(z+R+6+WS/2)/NC;j++)for(let i=Math.ceil((x-R-6+WS/2)/NC);i<=(x+R+6+WS/2)/NC;i++){const X0=i*NC-WS/2,Z0=j*NC-WS/2,f=(j*NN+i)*4,w=.30*(1-sstep(R-2,R+5,Math.hypot(X0-x,Z0-z)+pn(X0*.15,Z0*.15)*4));X[f+2]=Math.max(X[f+2],w*255)}}},
  // köylerin çevresi açık çayır: orman örtüsünü evlerin etrafında seyreltir
  cayir(fo,CN,CS){for(const o of[...this.E,...this.E.filter(e=>e.mera).map(e=>e.mera)]){const R=o.k?34:o.m<0?30:52,i0=Math.floor((o.x+WS/2)/CS),j0=Math.floor((o.z+WS/2)/CS),q=Math.ceil(R/CS);for(let j=-q;j<=q;j++)for(let i=-q;i<=q;i++){const I=i0+i,J=j0+j;if(I<0||J<0||I>=CN||J>=CN)continue;const x=I*CS-WS/2,z=J*CS-WS/2,d=Math.hypot(x-o.x,z-o.z)+pn(x*.05,z*.05)*14,k=J*CN+I;fo[k]=Math.min(fo[k],lerp(-.32,fo[k],sstep(R*.45,R,d)))}}},
  // örnek ekle: n model, dünya konumu, açı; ev: [tohum, ışık, yosun, yıpranma]
  ek(n,x,y,z,a,o={}){const M=this.M[n],k=M.k,q={n,x,y,z,a,e:o.e||0,sc:o.sc||1,v:[o.s??Math.abs(Math.sin(x*12.9+z*78.2)*43758.5)%1,0,o.y??.5,o.t??0],R:Math.hypot(Math.max(k[3],-k[0]),Math.max(k[5],-k[2]),k[4]*.5),ev:!!KOYM.ev[n]};this.S.push(q);const c=Math.cos(a),s=Math.sin(a);
    if(o.c!==0){for(const[u,v,w,l]of M.kutu||[])Col.add({x:x+u*c+v*s,z:z-u*s+v*c,s,c,hw:w,hl:l});if(M.r)Col.add({x,z,r:M.r})}return q},
  // ev + avlu eşyası
  kurEv(o,r){const M=this.M[o.n],k=M.k,c=Math.cos(o.a),s=Math.sin(o.a),w2=(u,v)=>[o.x+u*c+v*s,o.z-u*s+v*c];let y=-1e9;if(o.y==null){for(const[u,v]of[[k[0],k[2]],[k[3],k[2]],[k[0],k[5]],[k[3],k[5]],[0,0]]){const[X,Z]=w2(u*.8,v*.8);y=Math.max(y,groundH(X,Z))}}else y=Math.max(o.y+.02,groundH(o.x,o.z));
    const e=this.ek(o.n,o.x,y,o.z,o.a,{s:o.s,y:.25+r()*.75,t:o.t?1:r()*r()*.6});e.ana=o;o.Y=y;o.bc=(M.baca||[]).map(b=>{const[X,Z]=w2(b[0],b[2]);return[X,y+b[1],Z]});o.dum=o.t||!o.bc.length?0:r()<.72?.5+r()*.5:0;o.isik=o.t||['ahir','kereste','serender'].includes(o.n)?0:r()<.80?1:0;o.ac=17.1+r()*1.9;o.kap=22+r()*2.6;o.er=r()<.3?5+r()*.7:0;
    if(o.saha)return;const dolu=[],hw=k[3],on=o.on,arka=k[2],yp=r()<.5?1:-1;
    const kon=(n,u,v,a,R,q={})=>{const[X,Z]=w2(u,v),D=dataAt(X,Z);if(Math.abs(D[0])<D[4]+1.5+R*.8||dolu.some(d=>Math.hypot(d[0]-u,d[1]-v)<d[2]+R))return null;if(u>k[0]-R*.8&&u<k[3]+R*.8&&v>k[2]-R*.8&&v<on+R*.3&&!q.dip)return null;const h=[[0,0],[R,0],[-R,0],[0,R],[0,-R]].map(([i,j])=>groundH(X+i*.8,Z+j*.8)),lo=Math.min(...h),hi=Math.max(...h);if(hi-lo>(q.eg??.75))return null;if(Koy.S.some(p=>p.ev&&p!==e&&Math.hypot(p.x-X,p.z-Z)<R+p.R*.72))return null;dolu.push([u,v,R]);const p=Koy.ek(n,X,q.eg?h[0]-.03:lerp(lo,h[0],.6)-.02,Z,o.a+a,{y:.2+r()*.6,...q});return p};
    const T=o.n,ciftlik=T=='ciftlik'||T=='ahir',terk=o.t;
    if(!terk&&T!='kereste')kon('fener',(hw*.35+.7)*yp,on+1.6,yp>0?-PI/2:PI/2,.25);
    if(T!='serender'&&T!='kereste')kon('odunluk',(hw+1.5)*yp,lerp(arka,on,.3),PI/2*yp,1.35);
    if(r()<.7)kon('kutukbalta',(hw+2.2+r())*yp,on*.6+1.2,r()*TAU,.95);
    if(r()<(terk?.8:.42))kon('kuyu',-(hw+1.4+r()*2)*yp,on+1.4+r()*1.5,r()*.6,1.35);
    if(!terk&&r()<.62){const u=-(hw+2.2+r())*yp;kon('camasir',u,arka+2.8,PI/2+(r()-.5)*.3,2.5,{eg:1.1})}
    if(!terk&&(ciftlik||r()<.42)){const p=kon('bahce',-(hw+4.6)*yp,-.6-r()*2,r()<.5?0:PI/2,2.9,{eg:1.3});if(p){const u0=-(hw+4.6)*yp,v0=dolu.at(-1)[1];/* bahçe çiti: üç yanı kapalı, evin tarafı açık */for(const[f,g,q]of[[-1,0,PI/2],[0,-1,0],[0,1,0]])for(const t of[-1.2,1.2]){const U=u0+(f?f*yp*2.9:t),V=v0+(g?g*2.9:t),[X,Z]=w2(U,V);const A=o.a+q,C=Math.cos(A)*1.1,Q=-Math.sin(A)*1.1;if(Math.abs(dataAt(X,Z)[0])<dataAt(X,Z)[4]+1.8)continue;const z=Koy.ek('cit2',X,groundH(X,Z)-.05,Z,A,{y:.4,e:Math.atan2(groundH(X+C,Z+Q)-groundH(X-C,Z-Q),2.2)});Col.add({x:X,z:Z,s:Math.sin(A),c:Math.cos(A),hw:1.2,hl:.09})}}}
    if(!terk&&r()<.5)kon('kopekev',(hw*.7+1.2)*-yp,on+1.5,(r()-.5)*.8,.75);
    if(!terk&&(ciftlik||r()<.38)){const p=kon('kumes',(hw+3.6)*yp,arka+1,-yp*.8,1.3);if(p)o.kumes=[p.x,p.z]}
    if(r()<.45)kon('arabacik',(hw+2.6)*(r()<.5?1:-1),on+2.4,r()*TAU,1.25);
    if(!terk&&r()<.16)kon('bayrak',hw*.8*yp,on+2.6,0,.4);
    for(let i=0;i<2;i++)if(r()<.6)kon('fici',(hw+.62)*(i?1:-1),lerp(arka,on,.15+r()*.3),r()*TAU,.36);
    if(r()<.55)kon('bank',hw*.45*-yp,on+.9,0,.7);
    if(ciftlik||r()<.12)kon('traktor',(hw+2.4+r()*2)*-yp,on+3.4,r()*TAU,1.9,{eg:.9});
    if(T=='ahir'||T=='ciftlik'&&r()<.6)kon('romork',(hw+3)*yp,on+4,r()*TAU,2,{eg:.9});
    if(ciftlik||r()<.22){const u=(hw+3.2)*yp;for(let i=0;i<(ciftlik?4:1);i++)kon('balya',u+(i%2)*1.6*yp,arka-1.2-(i>>1)*1.7,r()*.4,.8)}
    if(ciftlik||r()<.26)kon('saman',-(hw+4+r()*2)*yp,arka-1.5,0,1.6,{eg:1});
    if(T=='ormanci'||T=='kereste'||r()<.14)kon('tomruk',(hw+3.4)*-yp,on-1,PI/2+r()*.3,2.2,{eg:.9});
    if(T!='kereste'&&r()<.22)kon('kovan',(hw+2)*-yp,arka-3,PI,1.2,{eg:.9})},
  // yol boyunca bahçe çiti: evlerin önünde, giriş boşluklu ve eğime uyan parçalar
  kurCit(m,r){const rd=W.roads[m.ri],P=rd.P;for(const o of m.ev){if(!o.yol||r()<.25)continue;const[k]=o.yol,p=P[k],q=P[k+1],a=Math.atan2(q[0]-p[0],q[1]-p[1]),nx=Math.cos(a),nz=-Math.sin(a),s=(o.x-p[0])*nx+(o.z-p[1])*nz>0?1:-1;
      for(let j=-4;j<=4;j++){if(Math.abs(j)<1||r()<.08)continue;const i=k+j*1.5,b=i|0,f=i-b,A=P[b],B=P[b+1];if(!A||!B)continue;const w=(rd.yw[b]+3.7)*s,X=lerp(A[0],B[0],f)+nx*w,Z=lerp(A[1],B[1],f)+nz*w,S=Math.sin(a)*1.5,C=Math.cos(a)*1.5,h1=groundH(X-S,Z-C),h2=groundH(X+S,Z+C);if(Math.abs(h1-h2)>1.6||this.S.some(e=>e.n!='cit'&&Math.hypot(e.x-X,e.z-Z)<e.R*.8+1.3))continue;
        this.ek('cit',X,(h1+h2)/2-.05,Z,a+PI/2,{y:.6,e:Math.atan2(h1-h2,3)});Col.add({x:X,z:Z,s:Math.cos(a),c:-Math.sin(a),hw:1.5,hl:.09})}}},
  async kur(scene,fx){this.geo();await this.doku({dusuk:512,orta:768}[G.q]||1024);const mt=this.mt=this.malzeme(),r=rng(5519);for(const o of this.E)this.kurEv(o,r);for(const m of this.L)this.kurCit(m,r);for(const o of this.sg)o.esya?this.ek(o.n,o.x,o.y??groundH(o.x,o.z)-.02,o.z,o.a,o.c===0?{c:0,sc:o.sc,y:.12,t:Math.abs(Math.sin(o.x*3.7+o.z))*.35}:{}):this.kurEv(o,r);Dis.yapi(scene);
    // tür ve ayrıntı seviyesi başına bir çizim
    this.T={};for(const q of this.S)(this.T[q.n]||=[]).push(q);this.K=Object.keys(this.T).map(n=>{const L=this.T[n],ev=!!KOYM.ev[n],m=this.M[n].g.map((g,l)=>{const c=Math.min(L.length,l==0?24:l==1?90:1e4);g=g.clone();g.setAttribute('iEv',new THREE.InstancedBufferAttribute(new Float32Array(c*4),4).setUsage(THREE.DynamicDrawUsage));const i=new THREE.InstancedMesh(g,mt,c);i.frustumCulled=false;i.count=0;i.castShadow=ev?l<2:l<1;i.receiveShadow=true;i.cap=c;scene.add(i);return i});return{n,L,ev,m}});
    for(const q of this.S){q.m=new Float32Array(16);_m1.compose(_v1.set(q.x,q.y,q.z),_q1.setFromEuler(new THREE.Euler(0,q.a,q.e,'YXZ')),_v3.setScalar(q.sc)).toArray(q.m)}this.lx=1e9;KOYM.b=null;this.efekt(fx)},
  update(cam){const e=cam.matrixWorld.elements,x=e[12],z=e[14],l=Math.hypot(e[8],e[10])||1,fx=-e[8]/l,fz=-e[10]/l;if(!this.kir&&Math.hypot(x-this.lx,z-this.lz)<3&&fx*this.fx+fz*this.fz>.985)return;this.kir=0;this.lx=x;this.lz=z;this.fx=fx;this.fz=fz;
    const kq={dusuk:.62,orta:.85,yuksek:1.1,ultra:1.7}[G.q]||1,c=Math.cos(Math.min(PI,Math.atan(Math.tan(cam.fov*PI/360)*cam.aspect)+.22));
    for(const k of this.K){const n=k.m.map(()=>0),N=k.m.length,d0=(k.ev?34:16)*kq,d1=(k.ev?105:46)*kq,d2=k.ev?1500*Math.min(1.4,kq+.3):0;for(const q of k.L){const dx=q.x-x,dz=q.z-z,d=Math.hypot(dx,dz),u=k.ev?d2:(70+q.R*46)*kq;if(d>u||!cam.tum&&d>46&&dx*fx+dz*fz<c*d-q.R*1.5)continue;let t=d<d0+q.R?0:d<d1||N<3?1:2;while(t<N&&n[t]>=k.m[t].cap)t++;if(t>=N)continue;const m=k.m[t],i=n[t]++;m.instanceMatrix.array.set(q.m,i*16);m.geometry.attributes.iEv.array.set(q.v,i*4)}
      k.m.forEach((m,i)=>{if(m.count||n[i]){m.count=n[i];m.visible=n[i]>0;m.instanceMatrix.needsUpdate=true;m.geometry.attributes.iEv.needsUpdate=true}})}},
  // akşam pencereler tek tek yanar, gece söner; sabaha karşı birkaç evde kısa süre ışık olur
  isik(){const h=Sky.hour;let d=0;for(const q of this.S){const o=q.ana;if(!o)continue;const g=h<12?h+24:h,a=o.isik&&(h>=o.ac&&h<24||g>=24&&g<o.kap||o.er&&h>o.er&&h<6.6)?1:0;if(q.v[1]!=a){q.v[1]=a;d=1}}if(d)this.kir=1},
  // baca dumanı ve fener ışığı: tek çizim, hareket tamamen GPU'da
  efekt(fx){const P=Particles,NB=this.NB=14,NP=26,g=new THREE.InstancedBufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute([-1,-1,0,1,-1,0,1,1,0,-1,1,0],3));g.setIndex([0,1,2,0,2,3]);g.instanceCount=NB*NP;this.uB={value:Array.from({length:NB},()=>new THREE.Vector4())};
    const ort=()=>({tDepth:P.mat.uniforms.tDepth,uNF:P.mat.uniforms.uNF,uLit:P.mat.uniforms.uLit,uTime:GU.uTime,uRuz:GU.uRuz});const dr=`uniform sampler2D tDepth;uniform vec2 uNF;float dz(vec4 cp){float z=texture2D(tDepth,cp.xy/cp.w*.5+.5).r*2.-1.;return 2.*uNF.x*uNF.y/(uNF.y+uNF.x-z*(uNF.y-uNF.x));}`;
    const d=this.dm=new THREE.Mesh(g,new THREE.ShaderMaterial({transparent:true,depthTest:false,depthWrite:false,uniforms:{...ort(),uB:this.uB,tNoi:GU.tNoi},vertexShader:`uniform vec4 uB[${NB}];uniform float uTime,uRuz;varying vec2 q,h;varying vec4 cp;varying float vz,a;void main(){int b=gl_InstanceID/${NP},i=gl_InstanceID-b*${NP};vec4 B=uB[b];float s=float(b)*3.7,L=11.,t=fract(uTime/L+float(i)/${NP}.+s*.31),T=t*L;h=vec2(float(i)*.37+s,s*.71+float(i)*.13);
        float w=.35+uRuz*1.9;vec3 p=B.xyz;p.y+=1.25*T*(1.-.045*T)/(1.+uRuz*.55);p.x+=w*(T*.32+T*T*.055)+sin(uTime*.5+T*.55+s)*T*.07;p.z+=w*(T*.13+T*T*.022)+cos(uTime*.37+T*.63+s*2.)*T*.07;
        float R=(.15+T*.17)*(.85+.3*fract(float(i)*.618));vec4 v=viewMatrix*vec4(p,1.);float an=float(i)*2.4+T*.25,c=cos(an),k=sin(an);v.xy+=mat2(c,k,-k,c)*position.xy*R;vz=-v.z;q=position.xy;a=B.w*smoothstep(0.,.05,t)*pow(1.-t,1.7)*smoothstep(.6,2.5,vz)*.42;if(B.w<=0.)v=vec4(9.,9.,9.,1.);gl_Position=cp=projectionMatrix*v;}`,
      fragmentShader:dr+`varying vec2 q,h;varying vec4 cp;varying float vz,a;uniform vec3 uLit;uniform sampler2D tNoi;void main(){float r=dot(q,q);if(r>1.)discard;float s=clamp((dz(cp)-vz)*1.6,0.,1.);if(s<=0.)discard;float n=texture2D(tNoi,q*.13+h).r*.6+texture2D(tNoi,q*.31-h).g*.4;float d=smoothstep(1.,.1,r)*smoothstep(.22,.72,n+.18*(1.-r));gl_FragColor=vec4(uLit*mix(.62,.95,n),a*d*s);}`}));d.frustumCulled=false;d.visible=false;d.renderOrder=2;fx.add(d);
    // fener halesi + yerde ışık lekesi
    const NF=this.NF=18,f=new THREE.InstancedBufferGeometry();f.setAttribute('position',g.attributes.position);f.setIndex(g.index);f.instanceCount=NF*2;this.uF={value:Array.from({length:NF},()=>new THREE.Vector4())};const m=this.fn=new THREE.Mesh(f,new THREE.ShaderMaterial({transparent:true,depthTest:false,depthWrite:false,blending:THREE.AdditiveBlending,uniforms:{...ort(),uF:this.uF,uN:GU.uNight},
      vertexShader:`uniform vec4 uF[${NF}];uniform float uTime;varying vec2 q;varying vec4 cp;varying float vz,a,yr;void main(){int b=gl_InstanceID/2;yr=float(gl_InstanceID-b*2);vec4 F=uF[b];a=F.w>0.?.9+.1*sin(uTime*9.+float(b)*3.)*sin(uTime*5.3+float(b)):0.;q=position.xy;vec4 v;if(yr>.5)v=viewMatrix*vec4(F.xyz+vec3(position.x*3.6,-F.w+.10,position.y*3.6),1.);else{v=viewMatrix*vec4(F.xyz,1.);v.xy+=position.xy*.85;}vz=-v.z;gl_Position=cp=a>0.?projectionMatrix*v:vec4(9.,9.,9.,1.);}`,
      fragmentShader:dr+`varying vec2 q;varying vec4 cp;varying float vz,a,yr;uniform float uN;void main(){float r=length(q);if(r>1.)discard;float D=dz(cp),k;if(yr>.5)k=pow(1.-r,2.)*.16*smoothstep(.9,.2,abs(D-vz));else k=(pow(1.-r,3.)*.30+pow(1.-r,14.)*.5)*step(vz-.5,D);gl_FragColor=vec4(vec3(1.,.52,.18)*k*a*uN,1.);}`}));m.frustumCulled=false;m.visible=false;m.renderOrder=3;fx.add(m);
    this.bacalar=[];for(const q of this.S)if(q.ana?.dum)for(const b of q.ana.bc.slice(0,1))this.bacalar.push([b,q.ana]);this.fener=this.S.filter(q=>q.n=='fener').map(q=>{const I=this.M.fener.isik,c=Math.cos(q.a),s=Math.sin(q.a);return[q.x+I[0]*c+I[2]*s,q.y+I[1],q.z-I[0]*s+I[2]*c,I[1]]})},
  adim(dt){if((this.ti=(this.ti||0)-dt)<0){this.ti=1.3;this.isik();const c=GU.uCamP.value,h=Sky.hour,yk=(h>5.5&&h<10||h>16.5&&h<23?1:.62)*(1-W.rain*.35)*(HV[Hava.d]?.[3]?1.15:1),A=this.bacalar.map(b=>[(b[0][0]-c.x)**2+(b[0][2]-c.z)**2,b]).filter(a=>a[0]<360000).sort((a,b)=>a[0]-b[0]);
      /* en yakın bacalar; listedekiler yerini korur, duman sıçramaz */const U=this.uB.value,var_=new Set(A.slice(0,this.NB).map(a=>a[1])),yr=this.yr||(this.yr=new Array(this.NB).fill(null));yr.forEach((b,i)=>{if(b&&!var_.has(b))yr[i]=null;else if(b)var_.delete(b)});for(const b of var_){const i=yr.indexOf(null);if(i<0)break;yr[i]=b}yr.forEach((b,i)=>b?U[i].set(b[0][0],b[0][1],b[0][2],b[1].dum*yk):U[i].w=0);this.dm.visible=yr.some(b=>b)&&G.q!='dusuk'||A.length&&A[0][0]<9e4;
      const n=GU.uNight.value,F=n>.05?this.fener.map(f=>[(f[0]-c.x)**2+(f[2]-c.z)**2,f]).filter(a=>a[0]<32400).sort((a,b)=>a[0]-b[0]):[];this.uF.value.forEach((u,i)=>F[i]?u.set(...F[i][1]):u.w=0);this.fn.visible=F.length>0}}
};
