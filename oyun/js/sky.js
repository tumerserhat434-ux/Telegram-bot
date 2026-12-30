'use strict';
// ---- Atmosferik saçılma (Rayleigh + Mie), gökyüzü, güneş, ortam ışığı ----
const ATMO=`
const float RG=6360e3,RT=6420e3; const vec3 bR=vec3(5.8e-6,13.5e-6,33.1e-6);
vec2 rs(vec3 o,vec3 d,float r){float b=dot(o,d),c=dot(o,o)-r*r,h=b*b-c;if(h<0.)return vec2(1e9,-1e9);h=sqrt(h);return vec2(-b-h,-b+h);}
vec3 scatter(vec3 d,vec3 sun,float I,float mie){
  vec3 o=vec3(0.,RG+400.,0.);float t1=rs(o,d,RT).y;vec2 g=rs(o,d,RG);if(g.x>0.)t1=min(t1,g.x);
  float mu=dot(d,sun),pR=3./(16.*3.14159)*(1.+mu*mu),G=.78,pM=3./(8.*3.14159)*((1.-G*G)*(1.+mu*mu))/((2.+G*G)*pow(1.+G*G-2.*G*mu,1.5));
  float bM=21e-6*mie,oR=0.,oM=0.;vec3 sR=vec3(0.),sM=vec3(0.);const int N=16;
  for(int i=0;i<N;i++){float a=float(i)/float(N),b=float(i+1)/float(N);a*=a;b*=b;float ds=(b-a)*t1;vec3 p=o+d*(a+b)*.5*t1;float h=length(p)-RG;
    float hr=exp(-h/8000.)*ds,hm=exp(-h/1200.)*ds;oR+=hr;oM+=hm;
    float tl=rs(p,sun,RT).y,lR=0.,lM=0.;vec2 gs=rs(p,sun,RG);float sh=gs.x>0.?0.:1.;
    for(int j=0;j<6;j++){vec3 q=p+sun*(float(j)+.5)/6.*tl;float hh=max(0.,length(q)-RG);lR+=exp(-hh/8000.)*tl/6.;lM+=exp(-hh/1200.)*tl/6.;}
    vec3 tau=bR*(oR+lR)+bM*1.1*(oM+lM);vec3 at=exp(-tau)*sh;sR+=at*hr;sM+=at*hm;}
  return I*(sR*bR*pR+sM*bM*pM);}
`;
const LUTF=`
uniform sampler2D tSky;
vec2 skyUV(vec3 d){float a=atan(d.x,d.z)/6.2831853+.5;float e=asin(clamp(d.y,-1.,1.))/1.5707963;return vec2(a,.5+.5*sign(e)*sqrt(abs(e)));}
vec3 skyL(vec3 d){return texture2D(tSky,skyUV(d)).rgb;}
`;
// HDRI gökyüzü: güneş yüksekliğine göre dikeyde esnetilip güneşin yönüne çevrilir (Poly Haven, CC0)
const HDG=`
uniform sampler2D tG,tA,tK;uniform vec3 uHE,uHV,uHW;uniform vec2 uSA;
vec3 hd1(sampler2D t,float az,float e,float te,float vs){float s=max(uSA.y,.05),q=e<s?e*te/s:te+(e-s)*(1.5707963-te)/(1.5707963-s);q=max(q,.004);vec3 c=textureLod(t,vec2(fract(.5+az/6.2831853),(1.-q/1.5707963)/vs),0.).rgb;return c*c*c*16.;}
vec3 hdri(vec3 d){float az=atan(d.x,d.z)-uSA.x,e=asin(clamp(d.y,-1.,1.));vec3 c=vec3(0.);if(uHW.x>.01)c+=(hd1(tG,az,e,uHE.x,uHV.x)*1.1+vec3(.05,.055,.055))*uHW.x;if(uHW.y>.01)c+=hd1(tA,az,e,uHE.y,uHV.y)*uHW.y;if(uHW.z>.01)c+=hd1(tK,az,e,uHE.z,uHV.z)*uHW.z;return c;}
`;
const FSV='varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}';
const FSQ=new THREE.Mesh(new THREE.PlaneGeometry(2,2),null);FSQ.frustumCulled=false;const FSC=new THREE.Scene();FSC.add(FSQ);const FCAM=new THREE.OrthographicCamera(-1,1,1,-1,0,1);
function pass(r,mat,rt){FSQ.material=mat;r.setRenderTarget(rt);r.render(FSC,FCAM)}
const SM=(fs,u,o={})=>new THREE.ShaderMaterial({vertexShader:FSV,fragmentShader:fs,uniforms:u,depthTest:false,depthWrite:false,toneMapped:false,...o});
const Sky={hour:8.6,sun:V3(),cloud:.45,col:new THREE.Color(),last:-9,lastP:-9,
  // kapalı gök: sıkıştırma kareleri görünmesin diye kayan noktada yumuşatılır
  yumusat(i){const w=1024,h=256,c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d',{willReadFrequently:true});g.drawImage(i,0,0,w,h);const d=g.getImageData(0,0,w,h).data,R=5,K=[];let t=0;for(let q=-R;q<=R;q++)t+=K[q+R]=Math.exp(-q*q/9);let a=new Float32Array(w*h*3),b=new Float32Array(w*h*3);for(let q=0;q<w*h;q++)for(let e=0;e<3;e++)a[q*3+e]=d[q*4+e]/255;
    for(let y=0;y<h;y++)for(let x=0;x<w;x++)for(let q=-R;q<=R;q++){const o=(y*w+(x+q+w)%w)*3,p=(y*w+x)*3,k=K[q+R]/t;b[p]+=a[o]*k;b[p+1]+=a[o+1]*k;b[p+2]+=a[o+2]*k}const o=new Uint16Array(w*h*4),H=THREE.DataUtils.toHalfFloat;for(let y=0;y<h;y++)for(let x=0;x<w;x++){const p=(y*w+x)*4;for(let e=0;e<3;e++){let v=0;for(let q=-R;q<=R;q++)v+=b[(clamp(y+q,0,h-1)*w+x)*3+e]*K[q+R]/t;o[p+e]=H(v)}o[p+3]=15360}return new THREE.DataTexture(o,w,h,THREE.RGBAFormat,THREE.HalfFloatType)},
  async tex(){const f=async k=>{const G=GOK[k],i=new Image();i.src=G.i;await i.decode();const t=k=='kapali'?this.yumusat(i):new THREE.Texture(i);t.flipY=false;t.wrapS=THREE.RepeatWrapping;t.minFilter=t.magFilter=THREE.LinearFilter;t.generateMipmaps=false;t.needsUpdate=true;return[t,G.el,G.v]};const[g,a,k]=await Promise.all(['gun','aksam','kapali'].map(f));window.GOK=null;
    this.hu={tG:{value:g[0]},tA:{value:a[0]},tK:{value:k[0]},uHE:{value:V3(g[1],a[1],k[1])},uHV:{value:V3(g[2],a[2],k[2])},uHW:{value:V3(1,0,0)},uSA:{value:new THREE.Vector2()}}},
  init(r){
    this.rt=new THREE.WebGLRenderTarget(256,128,{type:THREE.HalfFloatType,depthBuffer:false,wrapS:THREE.RepeatWrapping,minFilter:THREE.LinearFilter,generateMipmaps:false});
    this.mat=SM(`varying vec2 vUv;uniform vec3 uSun,uMoon;uniform float uCloud,uHM,uKp,uGk;${ATMO}${HDG}
      void main(){float a=(vUv.x-.5)*6.2831853,e=(vUv.y-.5)*2.;e=sign(e)*e*e*1.5707963;vec3 d=vec3(sin(a)*cos(e),sin(e),cos(a)*cos(e));
      vec3 q=d;q.y=max(q.y,.012);q=normalize(q);vec3 c=scatter(q,uSun,20.,1.+uCloud*2.);c+=scatter(q,uMoon,.42,1.);
      float l=dot(c,vec3(.3,.5,.2));c=mix(c,vec3(l)*vec3(.95,1.,1.06),uCloud*uCloud*.8);
      if(uHM>.01){vec3 h=vec3(0.);for(int j=-1;j<2;j++)for(int i=-1;i<2;i++)h+=min(hdri(normalize(vec3(sin(a+float(i)*.02)*cos(e),max(d.y,0.)+.012+float(j)*.012,cos(a+float(i)*.02)*cos(e)))),vec3(9.));c=mix(c,h/9.,uHM);}
      /* kapalı gök: ufukta açık bant, tepede arduvaz */if(uKp>.01){float y=max(d.y,0.);vec3 k=mix(vec3(.40,.44,.485),vec3(.135,.16,.20),pow(smoothstep(0.,.75,y),.62))*uGk;float az=max(dot(normalize(vec3(d.x,.05,d.z)),normalize(vec3(uSun.x,.05,uSun.z))),0.);k*=1.+.45*pow(az,5.)*(1.-smoothstep(0.,.5,y));c=mix(c,k,uKp);}
      if(d.y<0.)c=mix(c,c*vec3(.3,.27,.21),smoothstep(0.,-.12,d.y));
      gl_FragColor=vec4(c+vec3(.0012,.0018,.0032),1.);}`,{uSun:{value:this.sun},uMoon:{value:V3()},uCloud:{value:0},uHM:{value:1},uKp:{value:0},uGk:{value:1},...this.hu});
    this.pm=new THREE.PMREMGenerator(r);this.sc=new THREE.Scene();
    this.dome=new THREE.Mesh(new THREE.SphereGeometry(10,32,24),new THREE.ShaderMaterial({side:THREE.BackSide,depthWrite:false,uniforms:{tSky:{value:this.rt.texture}},vertexShader:'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:`varying vec3 d;${LUTF}void main(){gl_FragColor=vec4(min(skyL(normalize(d)),vec3(12.)),1.);}`}));this.sc.add(this.dome);
  },
  update(r,scene,force){
    const a=(this.hour-6)/12*PI,s=Math.sin(a),lat=.62;this.sun.set(Math.cos(a)*.92,s*Math.cos(lat)+.03,-s*Math.sin(lat)+.25).normalize();
    this.mat.uniforms.uMoon.value.set(-this.sun.x*.6,Math.max(.35,-this.sun.y),.4).normalize();this.mat.uniforms.uCloud.value=clamp(this.cloud*1.1-.1);
    // güneş rengi: atmosferden geçiş
    const y=Math.max(this.sun.y,-.05),m=1/(Math.max(y,0)+.15*Math.pow(93.885-Math.acos(clamp(y))*57.3+0.001,-1.253)),up=sstep(-.045,.05,this.sun.y),k=(1-clamp(this.cloud*1.15-.25)*.88);
    this.day=sstep(-.1,.12,this.sun.y);this.up=up;
    this.col.setRGB(Math.exp(-.046*m-.02*m),Math.exp(-.108*m-.02*m),Math.exp(-.265*m-.02*m));this.I=6.2*up*k;{const b=sstep(.6,.86,this.cloud);/* kapalı hava: güneş süzülür, sarılığı gider */if(b>0){const c=this.col,l=c.r*.4+c.g*.45+c.b*.15;c.r=lerp(c.r,l*.96,b*.85);c.g=lerp(c.g,l,b*.85);c.b=lerp(c.b,l*1.06,b*.85);this.I*=1-.4*b}}
    if(up<.02){this.dir=this.mat.uniforms.uMoon.value;this.col.setRGB(.55,.7,1);this.I=.42}else this.dir=this.sun;
    const el=Math.asin(this.sun.y),kp=sstep(.5,.82,this.cloud),ak=1-sstep(.1,.42,el),W_=this.hu.uHW.value;this.hm=sstep(-.13,.0,this.sun.y);const dim=lerp(.35,1,sstep(-.12,.16,this.sun.y));W_.set((1-kp)*(1-ak)*.95,(1-kp)*ak*.8*dim,kp*.6*dim);this.hu.uSA.value.set(Math.atan2(this.sun.x,this.sun.z),Math.max(el,.05));this.mat.uniforms.uHM.value=this.hm;this.kp=Hava.kp();this.gk=lerp(.02,1.05,sstep(-.14,.2,this.sun.y));this.mat.uniforms.uKp.value=this.kp;this.mat.uniforms.uGk.value=this.gk;
    if(Math.abs(this.cloud-(this.lc??9))>.03){this.lc=this.cloud;force=true}
    if(force||Math.abs(this.hour-this.last)>.02){this.last=this.hour;pass(r,this.mat,this.rt);r.setRenderTarget(null)}
    if(force||Math.abs(this.hour-this.lastP)>.16){this.lastP=this.hour;const o=this.env;this.env=this.pm.fromScene(this.sc,0,.1,50,{size:128});scene.environment=this.env.texture;if(o)o.dispose()}
  }};
