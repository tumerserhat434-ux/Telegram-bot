'use strict';
// ---- Hava: kapalı gök, çise, sağanak, vadi sisi, kar ve rüzgâr. Hedef değerler yumuşakça izlenir, gölgelendiriciler GU üzerinden okur ----
Object.assign(GU,{uKar:{value:0},uRuz:{value:.4},uSisY:{value:0}});
const HV={ // bulut, yağmur, sis, kar yağışı, rüzgâr
  acik:[.18,0,.05,0,.35],kapali:[.88,0,.32,0,.55],cise:[.92,.42,.5,0,.6],yagmur:[.98,1,.6,0,1],sis:[.86,0,1,0,.12],kar:[.92,0,.55,1,.6]},
 HVM={kapali:'Hava kapalı, yollar hâlâ çamur',cise:'Hafif yağmur çiseliyor',yagmur:'Yağmur bastırıyor, yollar çamurlaşacak',sis:'Vadiye sis çöküyor, farları yak',kar:'Kar başladı, zemin kayganlaşacak'};
const Hava={d:'kapali',sis:.3,yag:0,ruz:.5,sy:null,
  sira(){const r=Math.random(),o=this.d;let n=o=='yagmur'?(r<.5?'kapali':r<.8?'sis':'cise'):o=='kapali'?(r<.34?'cise':r<.62?'yagmur':r<.84?'sis':'kar'):o=='cise'?(r<.45?'yagmur':'kapali'):r<.55?'kapali':r<.8?'cise':'yagmur';return n},
  adim(dt){const uz=Ag.hava();if(!uz){{const o=Sky.hour;Sky.hour=(o+dt/75)%24;if(Sky.hour<o)G.gun=(G.gun||1)+1}if(G.weather=='oto'){G.wT-=dt;if(!(G.wT>0)){this.d=this.sira();G.wT={kapali:110+Math.random()*110,kar:240+Math.random()*120}[this.d]||100+Math.random()*90;G.msg(HVM[this.d])}}else this.d=HV[G.weather]?G.weather:'kapali';
      const H=HV[this.d];Sky.cloud=damp(Sky.cloud,H[0],.12,dt);W.rain=damp(W.rain,Sky.cloud>.65?H[1]:0,.25,dt);this.sis=damp(this.sis,H[2],.07,dt);this.yag=damp(this.yag,H[3],.2,dt);
      GU.uKar.value=this.yag>.3?Math.min(1,GU.uKar.value+dt/85*this.yag):Math.max(0,GU.uKar.value-dt/(W.rain>.3?60:150)*(this.d=='acik'?2:1));
      W.wet=W.rain>.2?Math.min(1,W.wet+dt/80*W.rain):toward(W.wet,this.d=='acik'?.3:.64,dt/(this.d=='acik'?240:420))}
    G.wR=W.rain>.2?W.rain:0;this.ruz=damp(this.ruz,HV[this.d]?.[4]??.5,.15,dt);GU.uRuz.value=this.ruz;GU.uRain.value=W.rain;GU.uWet.value=W.wet;
    // sisin oturduğu taban: çevredeki alçak yerlerin yüksekliği
    if((this.t=(this.t||0)-dt)<0){this.t=.5;const c=GU.uCamP.value,L=[];for(let i=0;i<14;i++){const a=i*2.4,r=40+i*22;L.push(macroH(c.x+Math.cos(a)*r,c.z+Math.sin(a)*r))}L.sort((a,b)=>a-b);this.syH=Math.max(WL,L[3])}this.sy=this.sy==null||Math.abs(this.sy-this.syH)>60?this.syH:damp(this.sy,this.syH,.6,dt);GU.uSisY.value=this.sy;
    if(this.kar){this.kar.visible=this.yag>.03;this.kar.material.uniforms.uM.value=this.yag}},
  // kapalı havada yer gölgesiz ama aydınlık kalsın diye ortam ışığı ve ton
  kp(){return sstep(.55,.85,Sky.cloud)},
  ton(u,T,s){const k=this.kp()*(T.hv??1),n=GU.uKar.value*.5*k;u.uTint.value.set(T.tint[0]*lerp(1,.945,k),T.tint[1]*lerp(1,.99,k),T.tint[2]*lerp(1,1.075,k));u.uSat.value=T.sat*lerp(1,.90,k)*(1-n*.2);u.uCon.value=T.con*lerp(1,1.05,k)},
  kur(fx){const M=5200,g=new THREE.InstancedBufferGeometry(),r=rng(77),a=new Float32Array(M*4);for(let i=0;i<M*4;i++)a[i]=r();g.setAttribute('position',new THREE.Float32BufferAttribute([-1,-1,0,1,-1,0,1,1,0,-1,1,0],3));g.setIndex([0,1,2,0,2,3]);g.setAttribute('rn',new THREE.InstancedBufferAttribute(a,4));g.instanceCount=M;const P=Particles.mat.uniforms;
    const m=this.kar=new THREE.Mesh(g,new THREE.ShaderMaterial({transparent:true,depthTest:false,depthWrite:false,uniforms:{tDepth:P.tDepth,uNF:P.uNF,uLit:P.uLit,uTime:GU.uTime,uC:GU.uCamP,uRuz:GU.uRuz,uKb:Particles.uKb,uM:{value:0}},
      vertexShader:`attribute vec4 rn;uniform float uTime,uKb,uRuz,uM;uniform vec3 uC;varying vec2 q;varying vec4 cp;varying float vz,a;void main(){float L=rn.w<.4?11.:rn.w<.75?24.:46.;vec3 S=vec3(L,L*.6,L),b=uC-S*.5,p=rn.xyz*S;p.y-=uTime*(.95+rn.w*.7);p.x+=uTime*(.5+uRuz*1.6);p.z+=uTime*.4;p=b+mod(p-b,S);p.xz+=vec2(sin(uTime*1.3+rn.x*40.),cos(uTime*1.1+rn.y*50.))*.22;
        float D=distance(p,uC),R=max(mix(.006,.014,fract(rn.x*17.)),D*.0011);vec4 v=viewMatrix*vec4(p,1.);v.xy+=position.xy*R;vz=-v.z;q=position.xy;a=smoothstep(L*.5,L*.32,D)*smoothstep(.4+uKb*1.8,1.2+uKb*1.8,vz)*step(rn.y,uM);gl_Position=cp=projectionMatrix*v;}`,
      fragmentShader:`varying vec2 q;varying vec4 cp;varying float vz,a;uniform sampler2D tDepth;uniform vec2 uNF;uniform vec3 uLit;void main(){float z=texture2D(tDepth,cp.xy/cp.w*.5+.5).r*2.-1.,d=2.*uNF.x*uNF.y/(uNF.y+uNF.x-z*(uNF.y-uNF.x));if(vz>d)discard;float r=length(q);gl_FragColor=vec4(uLit*1.25+.04,smoothstep(1.,.35,r)*a*.85);}`}));m.frustumCulled=false;m.visible=false;m.renderOrder=3;fx.add(m)}
};
// kar örtüsü: dünyada yukarı bakan yüzeyleri beyazlatır (GLSL)
const KARG=`uniform float uKar;vec3 karla(vec3 c,float yu,float nz){float k=smoothstep(.95-uKar*.85,1.25-uKar*.7,yu*.75+nz*.5)*step(.02,uKar);return mix(c,vec3(.74,.78,.84),k*.92);}`;
