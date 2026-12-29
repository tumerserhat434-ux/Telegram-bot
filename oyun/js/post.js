'use strict';
// ---- Post: SSAO -> sis/saçılma + gökyüzü -> parçacık -> bloom + güneş huzmesi -> renk derecelendirme ----
const GRADES={
  dogal:{ad:'Doğal',lift:[0,0,0],gam:[1,1,1],gain:[1.02,1,.98],sat:1.05,con:1.04,vig:.25,tint:[1,1,1]},
  sinema:{ad:'Sinematik',lift:[-.006,.002,.012],gam:[1.03,1,.97],gain:[1.07,1,.9],sat:.94,con:1.1,vig:.3,tint:[1.02,1,.97]},
  altin:{ad:'Altın Saat',lift:[.008,.0,-.004],gam:[1.06,1,.93],gain:[1.13,1.01,.84],sat:1.12,con:1.06,vig:.32,tint:[1.06,1,.9]},
  soguk:{ad:'Soğuk Dağ',lift:[-.004,.002,.012],gam:[.96,1,1.05],gain:[.94,1,1.1],sat:.84,con:1.1,vig:.36,tint:[.95,1,1.07]}
};
const Post={grade:'sinema',scale:1,ao:true,bloom:true,exp:1,
  init(r,cam){this.r=r;this.cam=cam;const V2=()=>({value:new THREE.Vector2()}),n={value:null},P={value:cam.projectionMatrixInverse};
    const com=`varying vec2 vUv;uniform sampler2D tDepth;uniform mat4 uPI;uniform vec2 uNF;
      float lin(float d){float z=d*2.-1.;return 2.*uNF.x*uNF.y/(uNF.y+uNF.x-z*(uNF.y-uNF.x));}
      vec3 vpos(vec2 uv){float d=lin(texture2D(tDepth,uv).r);vec4 p=uPI*vec4(uv*2.-1.,1.,1.);vec3 q=p.xyz/p.w;return q/-q.z*d;}`;
    this.nf=new THREE.Vector2(cam.near,cam.far);const U={tDepth:n,uPI:P,uNF:{value:this.nf}};this.tD=n;
    this.mAO=SM(com+`uniform vec2 uPx;uniform float uPr;
      void main(){vec3 p=vpos(vUv);float d=-p.z;if(d>90.){gl_FragColor=vec4(1.);return;}
      vec3 a=vpos(vUv+vec2(uPx.x,0.))-p,b=p-vpos(vUv-vec2(uPx.x,0.)),c=vpos(vUv+vec2(0.,uPx.y))-p,e=p-vpos(vUv-vec2(0.,uPx.y));
      vec3 dx=abs(a.z)<abs(b.z)?a:b,dy=abs(c.z)<abs(e.z)?c:e,n=normalize(cross(dx,dy));
      float R=.85,rot=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))*6.2831,o=0.;
      for(int i=0;i<9;i++){float k=(float(i)+.6)/9.,an=rot+float(i)*2.39996;vec2 s=vec2(cos(an),sin(an))*sqrt(k)*R*uPr/max(d,1.2);s.x*=uPx.x/uPx.y;s=clamp(s,-.12,.12);
        vec3 q=vpos(vUv+s)-p;float l=length(q);o+=max(0.,dot(q,n)-.02-d*.0012)/(l*l+.03)*smoothstep(R*1.6,R*.4,l);}
      gl_FragColor=vec4(mix(clamp(1.-o*.27,0.,1.),1.,smoothstep(28.,75.,d)));}`,{...U,uPx:V2(),uPr:{value:1}});
    this.mComp=SM(com+LUTF+`uniform sampler2D tC,tAO,tN;uniform vec2 uPx;uniform mat4 uV;uniform vec3 uSun,uSunC,uCam;uniform float uFog,uT,uCloud,uAO,uDay,uHF,uLow;
      float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
      float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
      float fb(vec2 p){float s=0.,a=.5;for(int i=0;i<5;i++){s+=a*vn(p);p=mat2(1.6,1.2,-1.2,1.6)*p;a*=.5;}return s;}
      void main(){float z=texture2D(tDepth,vUv).r;vec3 c=texture2D(tC,vUv).rgb;vec4 v4=uPI*vec4(vUv*2.-1.,1.,1.);vec3 v=v4.xyz/v4.w;vec3 d=normalize((vec4(normalize(v),0.)*uV).xyz);
      float mu=max(dot(d,uSun),0.);
      if(z>=.99999){vec3 s=skyL(d);
        if(d.y>.0){vec2 q=d.xz/(d.y+.09)*1.1+uT*.0035;float n=fb(q),n2=uLow>.5?n-.05:fb(q+uSun.xz*.22);float cv=mix(.68,.26,uCloud),a=smoothstep(cv,cv+.3,n);
          float lit=clamp(.62+(n-n2)*2.6,0.,1.);vec3 amb=skyL(normalize(vec3(d.x,.7,d.z)))*1.5;vec3 cc=amb*mix(1.,.55,uCloud)+uSunC*.13*lit*(1.+5.*pow(mu,14.));cc*=mix(1.,.55,a*uCloud);
          a*=smoothstep(.0,.16,d.y)*.96;s=mix(s,cc,a);s+=uSunC*smoothstep(.99985,.99993,mu)*26.*(1.-a);
          float st=step(.9985,h21(floor(d.xz/(d.y+.3)*260.)));s+=st*(1.-uDay)*.22*(1.-a)*smoothstep(.05,.3,d.y);}
        c=s;
      }else{float dist=lin(z)*length(v)/-v.z;
        if(uAO>.5){float a=0.;for(int i=0;i<4;i++)a+=texture2D(tAO,vUv+(vec2(mod(float(i),2.),float(i/2))-.5)*uPx*4.).r;a*=.25;c*=mix(1.,a,.9);}
        float y0=uCam.y,y1=uCam.y+d.y*dist,k=.012;float dy=(y1-y0)*k;float od=uFog*dist*exp(-max(y0-8.,0.)*k)*(abs(dy)>1e-3?(1.-exp(-dy))/dy:1.);
        float t=exp(-od);vec3 e=exp(-od*vec3(.75,1.,1.35));vec3 fd=normalize(vec3(d.x,max(d.y,.02)+.035,d.z));vec3 ins=skyL(fd);
        c=c*mix(vec3(t),e,.6)+ins*(1.-t)*1.02+uSunC*uHF*pow(mu,9.)*(1.-t);}
      gl_FragColor=vec4(min(c,vec3(60.)),1.);}`,{...U,tC:{value:null},tAO:{value:null},tN:{value:null},tSky:{value:Sky.rt.texture},uPx:V2(),uV:{value:cam.matrixWorldInverse},uSun:{value:Sky.sun},uSunC:{value:V3()},uCam:{value:cam.position},uFog:{value:.0011},uT:{value:0},uCloud:{value:.4},uAO:{value:1},uDay:{value:1},uHF:{value:.02},uLow:{value:0}});
    this.mBr=SM(`varying vec2 vUv;uniform sampler2D tC;uniform vec2 uPx;uniform float uE;void main(){vec3 s=vec3(0.);for(int i=0;i<4;i++){vec3 c=min(texture2D(tC,vUv+(vec2(mod(float(i),2.),float(i/2))-.5)*uPx).rgb*uE,vec3(14.));s+=c*smoothstep(.85,2.2,max(c.r,max(c.g,c.b)));}gl_FragColor=vec4(s*.25,1.);}`,{tC:{value:null},uPx:V2(),uE:{value:1}});
    this.mBl=SM(`varying vec2 vUv;uniform sampler2D tC;uniform vec2 uD;void main(){vec3 s=texture2D(tC,vUv).rgb*.2;s+=(texture2D(tC,vUv+uD*1.4).rgb+texture2D(tC,vUv-uD*1.4).rgb)*.2;s+=(texture2D(tC,vUv+uD*3.3).rgb+texture2D(tC,vUv-uD*3.3).rgb)*.13;s+=(texture2D(tC,vUv+uD*6.).rgb+texture2D(tC,vUv-uD*6.).rgb)*.07;gl_FragColor=vec4(s,1.);}`,{tC:{value:null},uD:V2()});
    this.mRay=SM(`varying vec2 vUv;uniform sampler2D tC;uniform vec2 uS;uniform float uK;void main(){vec2 d=(uS-vUv)/16.;vec2 u=vUv;vec3 s=vec3(0.);float w=1.;for(int i=0;i<16;i++){s+=texture2D(tC,u).rgb*w;u+=d;w*=.93;}gl_FragColor=vec4(s*.05*uK,1.);}`,{tC:{value:null},uS:V2(),uK:{value:0}});
    this.mF=SM(`varying vec2 vUv;uniform sampler2D tC,tB,tR;uniform vec2 uPx;uniform float uE,uSat,uCon,uVig,uT,uB,uWet;uniform vec3 uLift,uGam,uGain,uTint;
      vec3 aces(vec3 x){const mat3 a=mat3(.59719,.076,.0284,.35458,.90834,.13383,.04823,.01566,.83777),b=mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602);x=a*x;x=(x*(x+.0245786)-.000090537)/(x*(.983729*x+.432951)+.238081);return clamp(b*x,0.,1.);}
      float L(vec3 c){return dot(c,vec3(.3,.59,.11));}vec3 S(vec2 u){vec3 c=texture2D(tC,u).rgb;return c/(1.+L(c));}
      void main(){vec2 u=vUv;vec3 c=texture2D(tC,u).rgb;vec3 a=S(u+uPx*vec2(-.6,-.6)),b=S(u+uPx*vec2(.6,-.6)),e=S(u+uPx*vec2(-.6,.6)),f=S(u+uPx*vec2(.6,.6));vec3 m=c/(1.+L(c));float la=L(a),lb=L(b),le=L(e),lf=L(f),lm=L(m),mn=min(lm,min(min(la,lb),min(le,lf))),mx=max(lm,max(max(la,lb),max(le,lf)));
      if(mx-mn>max(.03,mx*.1)){vec2 d=vec2(-((la+lb)-(le+lf)),(la+le)-(lb+lf));float r=max((la+lb+le+lf)*.03,.004);d=clamp(d/(min(abs(d.x),abs(d.y))+r),-6.,6.)*uPx;vec3 A=.5*(S(u+d*(1./3.-.5))+S(u+d*(2./3.-.5))),B=A*.5+.25*(S(u-d*.5)+S(u+d*.5));float lB=L(B);m=lB<mn||lB>mx?A:B;}else m=max(m+(m-(a+b+e+f)*.25)*.3,m*.6);
      c=m/max(1.-L(m),.004);c*=uE;
      c+=texture2D(tB,u).rgb*uB+texture2D(tR,u).rgb;c*=uTint;c=aces(c*1.25);
      float l=dot(c,vec3(.2126,.7152,.0722));c=mix(vec3(l),c,uSat);c=c*uGain+uLift*(1.-c);c=pow(max(c,0.),1./uGam);
      c=pow(c,vec3(1./2.2));c=mix(vec3(.45),c,uCon);vec2 q=vUv-.5;c*=1.-uVig*smoothstep(.12,.62,dot(q,q)*1.35);
      c+=(fract(sin(dot(gl_FragCoord.xy+uT*61.,vec2(12.9898,78.233)))*43758.5453)-.5)*.022;gl_FragColor=vec4(c,1.);}`,
      {tC:{value:null},tB:{value:null},tR:{value:null},uPx:V2(),uE:{value:1},uSat:{value:1},uCon:{value:1},uVig:{value:.3},uT:{value:0},uB:{value:.09},uWet:{value:0},uLift:{value:V3()},uGam:{value:V3(1,1,1)},uGain:{value:V3(1,1,1)},uTint:{value:V3(1,1,1)}});
    this.setGrade(this.grade)},
  setGrade(g){this.grade=GRADES[g]?g:'dogal';const G=GRADES[this.grade],u=this.mF.uniforms;u.uLift.value.set(...G.lift);u.uGam.value.set(...G.gam);u.uGain.value.set(...G.gain);u.uTint.value.set(...G.tint);u.uSat.value=G.sat;u.uCon.value=G.con;u.uVig.value=G.vig},
  size(w,h,ms){for(const k of['a','b','o','q','p','s'])this[k]?.dispose();w=Math.max(16,w|0);h=Math.max(16,h|0);this.w=w;this.h=h;const HF=THREE.HalfFloatType,L=THREE.LinearFilter,o={type:HF,depthBuffer:false,minFilter:L,magFilter:L};
    this.a=new THREE.WebGLRenderTarget(w,h,{type:HF,samples:ms,minFilter:L,magFilter:L});this.a.depthTexture=new THREE.DepthTexture(w,h,THREE.UnsignedIntType);
    this.b=new THREE.WebGLRenderTarget(w,h,o);this.o=new THREE.WebGLRenderTarget(w>>1,h>>1,{depthBuffer:false,minFilter:L});
    const w4=w>>2,h4=h>>2;this.q=new THREE.WebGLRenderTarget(w4,h4,o);this.p=new THREE.WebGLRenderTarget(w4,h4,o);this.s=new THREE.WebGLRenderTarget(w4,h4,o);
    this.tD.value=this.a.depthTexture;Particles.mat.uniforms.tDepth.value=this.a.depthTexture},
  render(scene,fx,t){const r=this.r,c=this.cam;this.nf.set(c.near,c.far);r.setRenderTarget(this.a);r.clear();r.render(scene,c);
    if(this.ao){this.mAO.uniforms.uPx.value.set(2/this.w,2/this.h);this.mAO.uniforms.uPr.value=.5*c.projectionMatrix.elements[5];pass(r,this.mAO,this.o)}
    let u=this.mComp.uniforms;u.tC.value=this.a.texture;u.tAO.value=this.o.texture;u.uPx.value.set(1/this.w,1/this.h);u.uAO.value=this.ao?1:0;u.uT.value=t;u.uCloud.value=Sky.cloud;u.uDay.value=Sky.day;u.uSunC.value.set(Sky.col.r,Sky.col.g,Sky.col.b).multiplyScalar(Sky.I);u.uFog.value=.00075+.0021*Sky.cloud*Sky.cloud+.0016*sstep(.35,.0,Sky.sun.y);u.uLow.value=this.bloom?0:1;pass(r,this.mComp,this.b);
    r.setRenderTarget(this.b);r.autoClear=false;r.render(fx,c);r.autoClear=true;
    const E=this.exp,f=this.mF.uniforms;
    if(this.bloom){this.mBr.uniforms.tC.value=this.b.texture;this.mBr.uniforms.uPx.value.set(2/this.w,2/this.h);this.mBr.uniforms.uE.value=E;pass(r,this.mBr,this.q);
      const s=_v1.copy(Sky.sun).multiplyScalar(1000).add(c.position).project(c),ok=s.z<1&&Math.abs(s.x)<1.4&&Math.abs(s.y)<1.4?1-sstep(.8,1.4,Math.max(Math.abs(s.x),Math.abs(s.y))):0;
      this.mRay.uniforms.tC.value=this.q.texture;this.mRay.uniforms.uS.value.set(s.x*.5+.5,s.y*.5+.5);this.mRay.uniforms.uK.value=ok*.55*Sky.up;pass(r,this.mRay,this.s);
      const b=this.mBl.uniforms;for(let i=0;i<2;i++){const k=1+i*1.6;b.tC.value=this.q.texture;b.uD.value.set(4*k/this.w,0);pass(r,this.mBl,this.p);b.tC.value=this.p.texture;b.uD.value.set(0,4*k/this.h);pass(r,this.mBl,this.q)}
      f.tB.value=this.q.texture;f.tR.value=this.s.texture;f.uB.value=.16}
    else{f.uB.value=0;if(!this.zero){this.zero=new THREE.DataTexture(new Uint8Array(4),1,1);this.zero.needsUpdate=true}f.tB.value=f.tR.value=this.zero}
    f.tC.value=this.b.texture;f.uPx.value.set(1/this.w,1/this.h);f.uE.value=E;f.uT.value=t%10;pass(r,this.mF,null)}
};
