'use strict';
// ---- Malzemeler, arazi LOD (displacement), bitki örtüsü (instancing), parçacıklar ----
const GU={uWet:{value:0},uNight:{value:0},uTime:{value:0},tAlb:{value:null},tNrm:{value:null},tH:{value:null},tDat:{value:null},tMN:{value:null},tDef:{value:null},uDefC:{value:new THREE.Vector2()},uCamP:{value:V3()},uRain:{value:0}};
const pick=(...k)=>Object.fromEntries(k.map(n=>[n,GU[n]]));
const WGL=`
uniform highp sampler2D tH;uniform highp sampler2D tDat;uniform sampler2D tDef;uniform vec2 uDefC;uniform float uWet;
float mH(vec2 p){vec2 u=clamp((p+${WS/2}.)/${HC}.,1.5,${HN-2.5});vec2 b=floor(u+.5),f=u-b;ivec2 i=ivec2(b);vec2 a=.5*(.5-f)*(.5-f),c=.5*(.5+f)*(.5+f),m=1.-a-c;
 #define TH(X,Y) texelFetch(tH,i+ivec2(X,Y),0).r
 return a.y*(a.x*TH(-1,-1)+m.x*TH(0,-1)+c.x*TH(1,-1))+m.y*(a.x*TH(-1,0)+m.x*TH(0,0)+c.x*TH(1,0))+c.y*(a.x*TH(-1,1)+m.x*TH(0,1)+c.x*TH(1,1));}
vec4 dat(vec2 p){return textureLod(tDat,((p+${WS/2}.)/${HC}.+.5)/${HN}.,0.);}
float detH(vec2 p,vec4 D){float d=abs(D.x),on=1.-smoothstep(2.9,4.6,d),m=clamp(D.y+uWet*.3,0.,1.)*(1.-D.w);
 float w1=sin(p.x*.9+sin(p.y*.7)*1.3)*sin(p.y*.83+sin(p.x*.6)*1.1),w2=sin(p.x*2.3+p.y*.7)*sin(p.y*2.1-p.x*.9);
 float r=(d-1.02)/.36,rut=exp(-r*r)*D.z;
 return on*(1.-D.w)*(-rut*(.15+.09*w1)*(.25+m)-max(0.,w1-.35)*.24*m+w2*.03)+(1.-on)*(1.-D.w)*(w1*.05+sin(p.x*.31+sin(p.y*.23)*2.)*sin(p.y*.27+sin(p.x*.19)*2.)*.14)+D.w*w2*.012;}
float defH(vec2 p){vec2 q=abs(p/${Deform.R}-uDefC);float k=1.-smoothstep(${Deform.N/2-22}.,${Deform.N/2-4}.,max(q.x,q.y));return k<=0.?0.:k*(textureLod(tDef,p/${Deform.R*Deform.N},0.).r*255.-128.)/127.*${Deform.SC};}
`;
const MATS={};
function loadArray(src,layers,srgb){return new Promise((ok,no)=>{const im=new Image();im.onload=()=>{const s=512,c=document.createElement('canvas');c.width=s;c.height=s*layers;const g=c.getContext('2d',{willReadFrequently:true});g.drawImage(im,0,0);const d=new Uint8Array(g.getImageData(0,0,s,s*layers).data.buffer);
  const t=new THREE.DataArrayTexture(d,s,s,layers);t.format=THREE.RGBAFormat;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.minFilter=THREE.LinearMipmapLinearFilter;t.magFilter=THREE.LinearFilter;t.generateMipmaps=true;t.anisotropy=4;if(srgb)t.colorSpace=THREE.SRGBColorSpace;t.needsUpdate=true;c.width=c.height=1;ok(t)};im.onerror=no;im.src=src})}
// --- "uber" PBR malzeme: köşe rengi (Blender'da pişmiş AO dahil) + doku katmanı + ışık bayrakları + çamur
function uberMat(o={}){
  const m=new THREE.MeshStandardMaterial({vertexColors:true,roughness:1,metalness:1,side:o.side??THREE.FrontSide});
  m.defines={...m.defines,USE_UV1:''};
  m.u={uPaint:{value:new THREE.Color(o.paint||'#c9402a')},uL:{value:new Float32Array(10)},uMud:{value:o.mud||0},uGY:{value:0},uStat:{value:o.stat?1:0}};
  m.onBeforeCompile=s=>{Object.assign(s.uniforms,m.u,pick('uWet','tAlb','tNrm','uNight'));
    s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec2 vRM;flat varying vec2 vLF;varying vec3 vOP,vON,vWP;')
      .replace('#include <begin_vertex>','#include <begin_vertex>\nvRM=uv;vLF=floor(uv1*16.+.5);vOP=position;vON=normal;vec4 wq=vec4(position,1.);\n#ifdef USE_SKINNING\nwq=vec4(0.);\n#endif\n#ifdef USE_INSTANCING\nwq=instanceMatrix*wq;\n#endif\nvWP=(modelMatrix*wq).xyz;');
    s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>
      varying vec2 vRM;flat varying vec2 vLF;varying vec3 vOP,vON,vWP;uniform vec3 uPaint;uniform float uL[10];uniform float uMud,uGY,uStat,uWet,uNight;uniform highp sampler2DArray tAlb,tNrm;float gM;vec3 gN;
      float hs(vec3 p){return fract(sin(dot(p,vec3(12.9,78.2,37.7)))*43758.5);}
      float n3(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(hs(i),hs(i+vec3(1,0,0)),f.x),mix(hs(i+vec3(0,1,0)),hs(i+vec3(1,1,0)),f.x),f.y),mix(mix(hs(i+vec3(0,0,1)),hs(i+vec3(1,0,1)),f.x),mix(hs(i+vec3(0,1,1)),hs(i+vec3(1,1,1)),f.x),f.y),f.z);}`)
     .replace('#include <color_fragment>',`#include <color_fragment>
      int fl=int(vLF.y+.5);int ly=int(vLF.x+.5)-1;if(fl==1)diffuseColor.rgb*=uPaint;gN=vec3(0.);
      if(ly>=0){vec3 a=abs(vON);vec2 q;vec3 T,B;float sc=ly==6?2.4:ly==7?1.4:ly==8?4.:ly==9?2.6:ly==10?4.:ly==11?1.3:ly==2?3.6:1.8;
        if(a.y>a.x&&a.y>a.z||(ly==9&&a.y>.3)){if(ly==9){q=vec2(vOP.z,abs(vOP.x));T=vec3(0,0,1);B=vec3(sign(vOP.x),0,0);}else{q=vOP.xz;T=vec3(1,0,0);B=vec3(0,0,1);}}
        else if(a.x>a.z){q=vec2(vOP.z,-vOP.y);T=vec3(0,0,1);B=vec3(0,-1,0);}else{q=vec2(vOP.x,-vOP.y);T=vec3(1,0,0);B=vec3(0,-1,0);}
        vec3 al=texture(tAlb,vec3(q/sc,float(ly))).rgb;vec3 nn=texture(tNrm,vec3(q/sc,float(ly))).rgb;diffuseColor.rgb*=ly==2||ly==3?al*2.4:al;gN=T*(nn.r*2.-1.)+B*(nn.g*2.-1.);}
      float hy=uStat>.5?vOP.y:vWP.y-uGY;float nz=n3(vOP*3.1)*.6+n3(vOP*11.)*.3+n3(vOP*31.)*.1;
      gM=clamp((uMud*1.55-hy*.34-.12+(nz-.5)*1.5*smoothstep(0.,.25,uMud))*2.4,0.,1.)*step(.001,uMud);if(fl==2||fl==7)gM*=.35;
      float du=clamp(uMud*.55*(.35+.65*nz),0.,.5)*(1.-uWet*.6);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.23,.165,.105),du*(1.-gM));
      diffuseColor.rgb=mix(diffuseColor.rgb,mix(vec3(.105,.066,.036),vec3(.2,.135,.08),nz),gM);`)
     .replace('#include <roughnessmap_fragment>','float roughnessFactor=mix(vRM.x,mix(.92,.45,uWet),max(gM,uMud*.3*(1.-uWet)));roughnessFactor=mix(roughnessFactor,min(roughnessFactor,.32),uWet*.7*(1.-gM));roughnessFactor=max(roughnessFactor,.06);')
     .replace('#include <metalnessmap_fragment>','float metalnessFactor=vRM.y*(1.-gM);diffuseColor.rgb*=1.-uWet*.28;')
     .replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
      {vec3 dx=dFdx(vOP),dy=dFdy(vOP),px=dFdx(-vViewPosition),py=dFdy(-vViewPosition);
       if(gN!=vec3(0.)){ // nesne uzayı -> görüş uzayı
         vec3 on=normalize(cross(dx,dy)),vn=normalize(cross(px,py));mat3 O=mat3(normalize(dx),normalize(cross(on,dx)),on),Vv=mat3(normalize(px),normalize(cross(vn,px)),vn);normal=normalize(normal+Vv*(transpose(O)*gN)*.9);}
       if(gM>.02){float e=nz+gM*.8;vec3 g=cross(py,normal)*dFdx(e)+cross(normal,px)*dFdy(e);float D=dot(px,cross(py,normal));normal=normalize(normal-clamp(sign(D)*g/max(abs(D),1e-6)*.018,-.8,.8));}}`)
     .replace('#include <emissivemap_fragment>',`if(fl>1){vec3 bc=vColor.rgb;float k=uL[fl];if(fl==9)k=uL[9]*step(.45,hs(floor(vWP*.31)));totalEmissiveRadiance+=(fl==9?vec3(1.,.62,.26):fl==7?vec3(.12,.9,.62):bc+.02)*k*(1.-gM*.7);}`)};
  m.customProgramCacheKey=()=>'uber';return m}
// --- Arazi: CDLOD dörtlü ağaç + köşe gölgelendiricide displacement
const Terrain={leaf:4,K:7,G:16,cap:1400,
  init(scene,lowq){this.leaf=lowq?8:4;const G=this.G,g=new THREE.InstancedBufferGeometry(),p=[],ix=[];for(let j=0;j<=G;j++)for(let i=0;i<=G;i++)p.push(i,0,j);
    for(let j=0;j<G;j++)for(let i=0;i<G;i++){const a=j*(G+1)+i,b=a+1,c=a+G+1,d=c+1;(i+j)&1?ix.push(a,c,b,b,c,d):ix.push(a,c,d,a,d,b)}
    g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(p.map((_,i)=>i%3==1?1:0),3));g.setIndex(ix);
    this.inst=new THREE.InstancedBufferAttribute(new Float32Array(this.cap*3),3);this.inst.setUsage(THREE.DynamicDrawUsage);g.setAttribute('inst',this.inst);
    const m=new THREE.MeshStandardMaterial({roughness:1,metalness:0});this.uL={value:this.leaf};
    m.onBeforeCompile=s=>{Object.assign(s.uniforms,pick('tH','tDat','tMN','tDef','uDefC','uWet','tAlb','tNrm','uCamP','uTime','uRain'),{uCH:Terrain.uCH});
      s.vertexShader=s.vertexShader.replace('#include <common>',`#include <common>\n${WGL}attribute vec3 inst;uniform vec3 uCamP;uniform float uCH;varying vec3 vWP;`)
       .replace('#include <beginnormal_vertex>','vec3 objectNormal=vec3(0.,1.,0.);')
       .replace('#include <begin_vertex>',`float cell=inst.z/${G}.;vec2 wp=inst.xy+position.xz*cell;float dd=length(vec3(wp-uCamP.xz,uCH));float RR=inst.z*${this.K}.;float mo=smoothstep(.7*RR,.98*RR,dd);
         wp-=fract(position.xz*.5)*2.*cell*mo;float hh=mH(wp);float df=1.-smoothstep(70.,150.,dd);if(df>0.)hh+=detH(wp,dat(wp))*df;hh+=defH(wp);vec3 transformed=vec3(wp.x,hh,wp.y);vWP=transformed;`);
      s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>\n${WGL}uniform highp sampler2DArray tAlb,tNrm;uniform sampler2D tMN;uniform vec3 uCamP;uniform float uTime,uRain;varying vec3 vWP;float gR;vec3 gN;
         vec3 sA(float l,vec2 q,vec2 a,vec2 b){return textureGrad(tAlb,vec3(q,l),a,b).rgb;}vec3 sN(float l,vec2 q,vec2 a,vec2 b){return textureGrad(tNrm,vec3(q,l),a,b).rgb;}
         void add(inout vec3 C,inout vec3 N,inout float H,inout float WW,float w,float l,vec2 q,vec2 a,vec2 b){if(w<.02)return;vec3 n=sN(l,q,a,b);float k=w*w*(.15+n.b*w*2.);C+=sA(l,q,a,b)*k;N+=n*k;WW+=k;}`)
       .replace('#include <map_fragment>',`vec2 P=vWP.xz;float cd=distance(vWP,uCamP);vec4 D=dat(P);vec4 mn=texture2D(tMN,((P+${WS/2}.)/${HC}.+.5)/${HN}.);vec2 nxz=mn.rg*2.-1.;
         vec3 N0=normalize(vec3(nxz.x,sqrt(max(.05,1.-dot(nxz,nxz))),nxz.y));float nf=1.-smoothstep(55.,120.,cd);float det=0.,dfm=0.;
         if(nf>0.){float e=.16;det=detH(P,D);float hx=detH(P+vec2(e,0.),dat(P+vec2(e,0.))),hz=detH(P+vec2(0.,e),dat(P+vec2(0.,e)));dfm=defH(P);float fx=defH(P+vec2(e,0.)),fz=defH(P+vec2(0.,e));
           N0=normalize(N0-vec3(hx-det+fx-dfm,0.,hz-det+fz-dfm)/e*nf);}
         float mac=texture(tAlb,vec3(P*.013,0.)).g,mac2=texture(tAlb,vec3(P*.047+.3,8.)).g;
         float on=1.-smoothstep(2.7,4.9,abs(D.x)+(mac-.25)*5.),sit=smoothstep(.25,.75,D.w+(mac-.25)*1.3);
         float slope=1.-normalize(vec3(nxz.x,sqrt(max(.05,1.-dot(nxz,nxz))),nxz.y)).y;float rk=smoothstep(.17,.33,slope+(mac-.25)*.35);
         float bed=1.-smoothstep(${WL}.+.1,${WL}.+1.3,vWP.y+(mac-.25)*2.);
         float mud=clamp(D.y+uWet*.3,0.,1.);float wM=on*smoothstep(.12,.5,mud)*(1.-sit),wD=max(on*(1.-smoothstep(.2,.6,mud)),.0)*(1.-sit);
         float tr=smoothstep(.02,.1,-dfm)+smoothstep(.03,.12,dfm);wM=max(wM,clamp(tr,0.,1.)*(1.-sit*.55));
         float nat=(1.-on)*(1.-sit)*(1.-clamp(tr,0.,1.));float wR=rk*(1.-on)*(1.-sit),wF=nat*mn.b*(1.-rk),wG=nat*(1.-mn.b)*(1.-rk);
         float wS=max(sit*(1.-.7*clamp(tr,0.,1.)),bed);wG*=1.-bed;wF*=1.-bed;wM*=1.-bed*.7;
         vec2 a=dFdx(P),b=dFdy(P);vec3 C=vec3(0.),NN=vec3(0.);float HH=0.,WW=1e-4;
         add(C,NN,HH,WW,wM,0.,P/2.7,a/2.7,b/2.7);add(C,NN,HH,WW,wG,1.,P/2.3,a/2.3,b/2.3);
         if(wR>.02){vec2 q=abs(nxz.x)>abs(nxz.y)?vec2(P.y,-vWP.y):vec2(P.x,-vWP.y);if(slope<.3)q=P;vec2 qa=dFdx(q),qb=dFdy(q);if(max(length(qa),length(qb))>4.*max(length(a),length(b))+.5){qa=a;qb=b;}add(C,NN,HH,WW,wR,2.,q/6.5,qa/6.5,qb/6.5);}
         add(C,NN,HH,WW,wS,3.,P/1.9,a/1.9,b/1.9);add(C,NN,HH,WW,wF,4.,P/2.5,a/2.5,b/2.5);add(C,NN,HH,WW,wD,5.,P/2.9,a/2.9,b/2.9);
         C/=WW;NN/=WW;C*=.72+mac2*.42;C*=mix(1.,.62,clamp(wR/max(wR+wG+wF+wM+wS+wD,.01),0.,1.));C*=mix(vec3(1.),vec3(1.1,1.02,.86),smoothstep(.2,.34,mac)*(wG+wF));C*=mix(1.,mn.a,.75);
         C*=1.-clamp(-dfm*1.6,0.,.45);
         float loP=clamp(-(det+dfm*.8)*5.5-.5+(NN.b-.5)*-.5,0.,1.);float wetB=clamp(mud*.75+uWet*.5,0.,1.)*max(wM,on*.6);
         float pud=smoothstep(.28,.62,loP*(.45+wetB)+uWet*.12*(1.-NN.b))*max(on,sit*uWet)*smoothstep(.2,.45,mud+uWet)*nf*(1.-rk);
         float under=smoothstep(${WL}.+.12,${WL}.-.05,vWP.y);
         C*=1.-.42*max(wetB,uWet*.6);C=mix(C,vec3(.085,.06,.04),pud*.82);C*=1.-under*.45;
         gR=mix(.94,.4,wetB*(.55+.45*(1.-NN.b)));gR=mix(gR,.5,uWet*.6);gR=mix(gR,.05,pud);
         vec2 tn=(NN.rg*2.-1.)*(1.-pud)*1.25;if(uRain>.02&&pud>.1){vec2 rp=P*5.;vec2 id=floor(rp);float hh=fract(sin(dot(id,vec2(12.98,78.23)))*43758.5),t=fract(uTime*1.6+hh);vec2 v=fract(rp)-.5;float l=length(v);tn+=normalize(v+1e-4)*sin((l-t*.5)*42.)*smoothstep(.12,0.,abs(l-t*.5))*(1.-t)*uRain*pud*.5;}
         gN=normalize(mix(N0,vec3(0.,1.,0.),pud*.93)+vec3(tn.x,0.,tn.y)*mix(1.,.55,smoothstep(20.,200.,cd)));diffuseColor.rgb=C;`)
       .replace('#include <roughnessmap_fragment>','float roughnessFactor=gR;').replace('#include <normal_fragment_maps>','normal=normalize((viewMatrix*vec4(gN,0.)).xyz);')};
    this.mesh=new THREE.Mesh(g,m);this.mesh.frustumCulled=false;this.mesh.receiveShadow=true;scene.add(this.mesh);this.geo=g;
    // düğüm yükseklik sınırları
    this.mm=[];let n=WS/8,s=4,H=W.H,a=new Float32Array(n*n*2);for(let j=0;j<n;j++)for(let i=0;i<n;i++){let lo=1e9,hi=-1e9;for(let y=0;y<=s;y++)for(let x=0;x<=s;x++){const h=H[Math.min(HN-1,j*s+y)*HN+Math.min(HN-1,i*s+x)];if(h<lo)lo=h;if(h>hi)hi=h}a[(j*n+i)*2]=lo-.8;a[(j*n+i)*2+1]=hi+.6}this.mm.push([n,a]);
    while(n>1){const m2=n/2,b=new Float32Array(m2*m2*2);for(let j=0;j<m2;j++)for(let i=0;i<m2;i++){let lo=1e9,hi=-1e9;for(const[x,y]of[[0,0],[1,0],[0,1],[1,1]]){const q=((j*2+y)*n+i*2+x)*2;lo=Math.min(lo,a[q]);hi=Math.max(hi,a[q+1])}b[(j*m2+i)*2]=lo;b[(j*m2+i)*2+1]=hi}a=b;n=m2;this.mm.push([n,a])}
    this.fr=new THREE.Frustum();this.bx=new THREE.Box3()},
  uCH:{value:10},
  update(cam){const A=this.inst.array;let n=0;const cx=cam.position.x,cz=cam.position.z,ch=Math.max(1,cam.position.y-macroH(cx,cz));this.uCH.value=ch;GU.uCamP.value.copy(cam.position);
    this.fr.setFromProjectionMatrix(_m1.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse));const bx=this.bx,K=this.K,L=this.leaf;
    const rec=(x,z,s)=>{const q=Math.max(0,Math.log2(s/8)),[N,a]=this.mm[q],c=WS/N,i=clamp((x+WS/2)/c|0,0,N-1),j=clamp((z+WS/2)/c|0,0,N-1),k=(j*N+i)*2;bx.min.set(x,a[k],z);bx.max.set(x+s,a[k+1],z+s);if(!this.fr.intersectsBox(bx))return;
      const dx=Math.max(x-cx,0,cx-x-s),dz=Math.max(z-cz,0,cz-z-s),r=s/2*K;
      if(s<=L||dx*dx+dz*dz+ch*ch>r*r){if(n<this.cap){A[n*3]=x;A[n*3+1]=z;A[n*3+2]=s;n++}return}
      const h=s/2;rec(x,z,h);rec(x+h,z,h);rec(x,z+h,h);rec(x+h,z+h,h)};
    rec(-WS/2,-WS/2,WS);this.geo.instanceCount=n;this.inst.needsUpdate=true;this.n=n}
};
// --- Su
function makeWater(scene){const g=new THREE.PlaneGeometry(WS,460,1,1);g.rotateX(-PI/2);const m=new THREE.MeshStandardMaterial({color:'#2c3a34',roughness:.06,metalness:0,transparent:true});
  m.onBeforeCompile=s=>{Object.assign(s.uniforms,pick('tH','tDat','tDef','uDefC','uWet','uTime','tNrm','uRain'));
    s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vWP;').replace('#include <begin_vertex>','#include <begin_vertex>\nvWP=(modelMatrix*vec4(position,1.)).xyz;');
    s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>\n${WGL}varying vec3 vWP;uniform float uTime,uRain;uniform highp sampler2DArray tNrm;`)
     .replace('#include <map_fragment>',`float dp=vWP.y-mH(vWP.xz);if(dp<-.6)discard;float fo=smoothstep(.22,.02,dp);diffuseColor.rgb=mix(vec3(.12,.115,.07),vec3(.022,.045,.04),smoothstep(.2,1.8,dp));diffuseColor.a=clamp(.42+dp*.55,0.,.96);`)
     .replace('#include <normal_fragment_maps>',`vec2 q=vWP.xz;vec2 n1=texture(tNrm,vec3(q*.11+vec2(uTime*.10,uTime*.012),10.)).rg*2.-1.+(texture(tNrm,vec3(q*.21+vec2(uTime*.16,-uTime*.03),0.)).rg*2.-1.)*.5;n1+=vec2(sin(q.x*2.1+uTime*2.2+sin(q.y*1.3)),cos(q.y*2.6-uTime*1.4+q.x*.7))*.05;n1*=.34+uRain*.4;
       normal=normalize((viewMatrix*vec4(n1.x,1.,n1.y,0.)).xyz);float fm=fo*smoothstep(.45,.7,texture(tNrm,vec3(q*.35+vec2(uTime*.12,0.),0.)).b);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.6),fm*.6);`)};
  const w=new THREE.Mesh(g,m);w.position.set(0,WL,40);w.receiveShadow=true;scene.add(w);return w}
// --- Bitki örtüsü
const Col={cells:new Map(),add(c){const k=(x,z)=>x*4096+z,r=c.r||Math.hypot(c.hw,c.hl);for(let i=Math.floor((c.x-r)/16);i<=Math.floor((c.x+r)/16);i++)for(let j=Math.floor((c.z-r)/16);j<=Math.floor((c.z+r)/16);j++){const q=k(i,j);if(!this.cells.has(q))this.cells.set(q,[]);this.cells.get(q).push(c)}return c},
  near(x,z,r,out){out.length=0;for(let i=Math.floor((x-r)/16);i<=Math.floor((x+r)/16);i++)for(let j=Math.floor((z-r)/16);j<=Math.floor((z+r)/16);j++){const a=this.cells.get(i*4096+j);if(a)for(const c of a)if(!out.includes(c))out.push(c)}return out}};
const Forest={list:[],near:{},far:{},lx:1e9,lz:1e9,NR:105,
  place(){const r=rng(77),L=this.list;const N=W.N;for(let z=-1000;z<1000;z+=8.2)for(let x=-1000;x<1000;x+=8.2){const X=x+r()*7,Z=z+r()*7,a=r(),b=r(),c=r();const D=dataAt(X,Z);if(Math.abs(D[0])<7.5||D[3]>.02)continue;const q=(((Z+WS/2)/HC|0)*HN+((X+WS/2)/HC|0))*4,f=N[q+2]/255,nx=N[q]/127.5-1,nz=N[q+1]/127.5-1,sl=nx*nx+nz*nz,h=macroH(X,Z);if(h<WL+1.6||sl>.34||h>205)continue;
      let sk=false;for(const k in SITES){const s=SITES[k];if(Math.hypot(X-s.x,Z-s.z)<s.r+4){sk=true;break}}if(sk)continue;
      const p=.07+f*.62;if(a>p)continue;const ty=f<.3?(b<.45?2:b<.8?3:1):b<.58?0:b<.9?1:b<.95?2:3;const s=(ty==3?.8+c*.7:.72+c*.65);L.push({x:X,z:Z,y:h-.15,t:ty,s,r:b*37%TAU});if(ty<3)Col.add({x:X,z:Z,r:ty==2?.3*s:.24*s,tree:1})}
    // kayalar
    this.rocks=[];for(let i=0;i<1500;i++){const X=(r()-.5)*1960,Z=(r()-.5)*1960,D=dataAt(X,Z),s=.35+r()**3*2.6;if(Math.abs(D[0])<5.6+s*1.4||D[3]>.02)continue;const h=macroH(X,Z);this.rocks.push({x:X,z:Z,y:h-.12*s,t:i%3,s,r:r()*TAU});if(s>.55)Col.add({x:X,z:Z,r:s*.95,rock:1})}},
  init(scene,r,P){const leafT=this.tex,wind=m=>{m.onBeforeCompile=s=>{Object.assign(s.uniforms,pick('uTime','uWet'));s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nuniform float uTime;').replace('#include <begin_vertex>','#include <begin_vertex>\nfloat wp=instanceMatrix[3].x*.13+instanceMatrix[3].z*.17;transformed+=vec3(sin(uTime*1.1+wp),0.,cos(uTime*.9+wp*1.3))*position.y*position.y*.0011+vec3(sin(uTime*3.1+position.y*2.+position.x*3.+wp))*.018*vec3(1.,.6,1.);').replace('#include <beginnormal_vertex>','vec3 objectNormal=normalize(vec3(position.x,abs(position.y)*.18+.9,position.z)+normal*.25);');s.fragmentShader=s.fragmentShader.replace('#include <normal_fragment_begin>','#include <normal_fragment_begin>\nnormal=normalize(vNormal);')};return m};
    const names=['cam0','cam1','mese','cali'],uber=uberMat({stat:1});const cap=[620,460,260,360],F=9000;
    this.kinds=names.map((n,i)=>{const lf=P[n+(i<2?'_yaprak':'_yaprak2')].geometry.clone(),uv=lf.attributes.uv,u=new Float32Array(uv.count*2);for(let k=0;k<uv.count;k++){u[k*2]=uv.getX(k)*.5+(i<2?0:.5);u[k*2+1]=uv.getY(k)}lf.setAttribute('uv',new THREE.BufferAttribute(u,2));
      const lm=wind(new THREE.MeshStandardMaterial({map:leafT,vertexColors:true,alphaTest:.42,side:THREE.DoubleSide,roughness:.82,color:i<2?'#c3cfb8':'#d8d8b8'}));
      const A=new THREE.InstancedMesh(P[n+'_govde'].geometry,uber,cap[i]),B=new THREE.InstancedMesh(lf,lm,cap[i]);for(const m of[A,B]){m.castShadow=true;m.receiveShadow=true;m.frustumCulled=false;m.count=0;scene.add(m)}B.receiveShadow=true;
      // uzak ağaç: modelden çekilmiş billboard
      lf.computeBoundingBox();const bb=lf.boundingBox,h=bb.max.y,w=Math.max(bb.max.x,bb.max.z,-bb.min.x)*1.02,rt=new THREE.WebGLRenderTarget(128,256,{generateMipmaps:true,minFilter:THREE.LinearMipmapLinearFilter});rt.texture.colorSpace=THREE.NoColorSpace;
      const sc=new THREE.Scene();sc.add(new THREE.Mesh(lf,new THREE.MeshBasicMaterial({map:leafT,vertexColors:true,alphaTest:.3,side:THREE.DoubleSide})),new THREE.Mesh(P[n+'_govde'].geometry,new THREE.MeshBasicMaterial({vertexColors:true})));const oc=new THREE.OrthographicCamera(-w,w,h,0,-20,20);const cc=r.getClearColor(new THREE.Color()),ca=r.getClearAlpha();r.setClearColor(i<2?0x0b1006:0x141806,0);r.setRenderTarget(rt);r.clear();r.render(sc,oc);r.setRenderTarget(null);r.setClearColor(cc,ca);
      const q=new THREE.PlaneGeometry(w*2,h);q.translate(0,h/2,0);const q2=q.clone().rotateY(PI/2),g=THREE.mergeGeometries([q,q2]);const nn=g.attributes.normal;for(let k=0;k<nn.count;k++)nn.setXYZ(k,0,1,0);
      const fm=new THREE.MeshStandardMaterial({map:rt.texture,alphaTest:.36,side:THREE.DoubleSide,roughness:.9,color:i<2?'#b4c0a8':'#cfcfae'});fm.onBeforeCompile=s=>{s.fragmentShader=s.fragmentShader.replace('#include <normal_fragment_begin>','#include <normal_fragment_begin>\nnormal=normalize(vNormal);')};
      const C=new THREE.InstancedMesh(g,fm,i==3?10:F);C.frustumCulled=false;C.count=0;scene.add(C);return{A,B,C}});
    this.rk=[0,1,2].map(i=>{const m=new THREE.InstancedMesh(P['rock'+i].geometry,uber,600);m.castShadow=m.receiveShadow=true;m.frustumCulled=false;scene.add(m);m.count=0;return m})},
  // yakın ağaç ve kayalar görüş konisine göre elenir; 48 m içindekiler gölge için hep kalır
  update(cam){const e=cam.matrixWorld.elements,x=e[12],z=e[14],l=Math.hypot(e[8],e[10])||1,fx=-e[8]/l,fz=-e[10]/l,mv=Math.hypot(x-this.lx,z-this.lz)>=9;if(!mv&&fx*this.fx+fz*this.fz>.978)return;this.fx=fx;this.fz=fz;
    if(!this.ms){this.ms=1;for(const o of this.list.concat(this.rocks)){o.m=new Float32Array(16);_m1.compose(_v1.set(o.x,o.y,o.z),_q1.setFromAxisAngle(_v2.set(0,1,0),o.r),_v3.setScalar(o.s)).toArray(o.m)}}
    const c=Math.cos(Math.min(PI,Math.atan(Math.tan(cam.fov*PI/360)*cam.aspect)+.42)),see=(o,d)=>d<2304||(o.x-x)*fx+(o.z-z)*fz>c*Math.sqrt(d)-12;
    const n=[0,0,0,0],m=[0,0,0,0],R=this.NR*this.NR;if(mv){this.lx=x;this.lz=z}const X=this.lx,Z=this.lz;for(const o of this.list){const d=(o.x-X)**2+(o.z-Z)**2,k=this.kinds[o.t];
      if(d<R&&n[o.t]<k.A.instanceMatrix.count){if(see(o,d)){const i=n[o.t]++*16;k.A.instanceMatrix.array.set(o.m,i);k.B.instanceMatrix.array.set(o.m,i)}}else if(mv&&o.t<3&&m[o.t]<9000&&d<1.1e6)k.C.instanceMatrix.array.set(o.m,m[o.t]++*16)}
    this.kinds.forEach((k,i)=>{k.A.count=k.B.count=n[i];if(mv){k.C.count=m[i];k.C.instanceMatrix.needsUpdate=true}for(const q of[k.A,k.B])q.instanceMatrix.needsUpdate=true});
    const w=[0,0,0];for(const o of this.rocks){const d=(o.x-X)**2+(o.z-Z)**2;if(d<(70+150*o.s)**2&&w[o.t]<600&&see(o,d))this.rk[o.t].instanceMatrix.array.set(o.m,w[o.t]++*16)}this.rk.forEach((q,i)=>{q.count=w[i];q.instanceMatrix.needsUpdate=true})}
};
// çim ve taş: konum/displacement tamamen GPU'da, kamera çevresinde sarılır
function scatter(scene,geo,mat,n,S,kind){const g=new THREE.InstancedBufferGeometry();g.index=geo.index;for(const k of['position','normal','color'])if(geo.attributes[k])g.setAttribute(k,geo.attributes[k]);const r=rng(n),a=new Float32Array(n*4);for(let i=0;i<n*4;i++)a[i]=r();g.setAttribute('rn',new THREE.InstancedBufferAttribute(a,4));g.instanceCount=n;
  mat.onBeforeCompile=s=>{Object.assign(s.uniforms,pick('tH','tDat','tMN','tDef','uDefC','uWet','uCamP','uTime'));
    s.vertexShader=s.vertexShader.replace('#include <common>',`#include <common>\n${WGL}attribute vec4 rn;uniform vec3 uCamP;uniform float uTime;uniform sampler2D tMN;`).replace('#include <begin_vertex>',`vec2 bs=uCamP.xz-${S/2}.;vec2 wp=bs+mod(rn.xy*${S}.-bs,${S}.);vec4 D=dat(wp);vec4 mn=textureLod(tMN,((wp+${WS/2}.)/${HC}.+.5)/${HN}.,0.);float dd=distance(wp,uCamP.xz);float fd=smoothstep(${S*.49},${S*.36},dd);
      float hh=mH(wp),df=defH(wp);float sl=length(mn.rg*2.-1.);
      ${kind=='cim'?`float k=smoothstep(3.6,5.2,abs(D.x)+rn.w)*(1.-smoothstep(.0,.25,D.w))*(1.-smoothstep(.42,.6,sl))*step(${WL+.5},hh)*fd*(1.-mn.b*.55)*(1.-smoothstep(.02,.08,-df));float an=rn.z*6.283;float c=cos(an),s2=sin(an);vec3 q=position*k*(.55+rn.w*.8);q.xz=mat2(c,s2,-s2,c)*q.xz;q.xz+=vec2(sin(uTime*1.7+wp.x*.4+wp.y*.3),cos(uTime*1.3+wp.y*.5))*q.y*q.y*.35;`
      :`float k=max((1.-smoothstep(4.,6.,abs(D.x))),D.w)*fd*step(${WL-.6},hh);float an=rn.z*6.283;float c=cos(an),s2=sin(an);vec3 q=position*k*(.02+rn.w*rn.w*rn.w*.13);q.xz=mat2(c,s2,-s2,c)*q.xz;`}
      vec3 transformed=vec3(wp.x,hh+detH(wp,D)+df,wp.y)+q;`);
    if(kind=='cim')s.vertexShader=s.vertexShader.replace('#include <beginnormal_vertex>','vec3 objectNormal=vec3(0.,1.,0.);').replace('#include <color_vertex>','#include <color_vertex>\nvColor.rgb*=mix(vec3(.9,1.,.8),vec3(1.45,1.25,.75),rn.w*rn.z);');
    else s.vertexShader=s.vertexShader};
  mat.customProgramCacheKey=()=>'sc'+kind+S;const m=new THREE.Mesh(g,mat);m.frustumCulled=false;m.receiveShadow=true;scene.add(m);return m}
function grassGeo(){const p=[],c=[],r=rng(4);for(let i=0;i<7;i++){const a=r()*TAU,x=(r()-.5)*.3,z=(r()-.5)*.3,h=.22+r()*.3,l=(r()-.5)*.35,w=.016+r()*.012,dx=Math.cos(a)*w,dz=Math.sin(a)*w;const mx=x+Math.sin(a)*l*.35,mz=z-Math.cos(a)*l*.35,tx=x+Math.sin(a)*l,tz=z-Math.cos(a)*l;p.push(x-dx,-.03,z-dz,x+dx,-.03,z+dz,mx+dx*.8,h*.55,mz+dz*.8,x-dx,-.03,z-dz,mx+dx*.8,h*.55,mz+dz*.8,mx-dx*.8,h*.55,mz-dz*.8,mx-dx*.8,h*.55,mz-dz*.8,mx+dx*.8,h*.55,mz+dz*.8,tx,h,tz);const lo=[.035,.045,.014],md=[.1,.125,.038],hi=[.2,.215,.075];c.push(...lo,...lo,...md,...lo,...md,...md,...md,...md,...hi)}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(p.map((_,i)=>i%3==1?1:0),3));g.setAttribute('color',new THREE.Float32BufferAttribute(c,3));return g}
// --- Parçacık sistemi: duman, çamur, su, çakıl, toz
const Particles={N:640,i:0,
  init(fx){const N=this.N,g=new THREE.InstancedBufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute([-1,-1,0,1,-1,0,1,1,0,-1,1,0],3));g.setIndex([0,1,2,0,2,3]);
    this.P=new THREE.InstancedBufferAttribute(new Float32Array(N*4),4);this.C=new THREE.InstancedBufferAttribute(new Float32Array(N*4),4);this.R=new THREE.InstancedBufferAttribute(new Float32Array(N*2),2);for(const a of[this.P,this.C,this.R])a.setUsage(THREE.DynamicDrawUsage);g.setAttribute('ip',this.P);g.setAttribute('ic',this.C);g.setAttribute('ir',this.R);g.instanceCount=0;
    this.mat=new THREE.ShaderMaterial({transparent:true,depthTest:false,depthWrite:false,blending:THREE.CustomBlending,blendSrc:THREE.SrcAlphaFactor,blendDst:THREE.OneMinusSrcAlphaFactor,uniforms:{tDepth:{value:null},uNF:{value:new THREE.Vector2(.1,3000)},uLit:{value:V3(1,1,1)}},
      vertexShader:`attribute vec4 ip,ic;attribute vec2 ir;varying vec2 q;varying vec4 c;varying float ty,vz;varying vec4 cp;void main(){q=position.xy;c=ic;ty=ir.y;vec4 v=viewMatrix*vec4(ip.xyz,1.);float a=ir.x;v.xy+=mat2(cos(a),sin(a),-sin(a),cos(a))*q*ip.w;vz=-v.z;gl_Position=cp=projectionMatrix*v;}`,
      fragmentShader:`varying vec2 q;varying vec4 c;varying float ty,vz;varying vec4 cp;uniform sampler2D tDepth;uniform vec2 uNF;uniform vec3 uLit;float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
       void main(){float z=texture2D(tDepth,cp.xy/cp.w*.5+.5).r*2.-1.,d=2.*uNF.x*uNF.y/(uNF.y+uNF.x-z*(uNF.y-uNF.x));if(vz>d+.02)discard;float r=length(q),a;vec3 col=c.rgb;
        if(ty<.5){float k=n(q*1.8+c.a*7.)*.6+n(q*4.5-c.a*5.)*.4;a=smoothstep(1.,.15,r+(k-.5)*.9)*c.a*clamp((d-vz)*1.4,0.,1.)*clamp(vz-.5,0.,1.);col*=.75+.5*k;}
        else{float e=r+(n(q*3.+ty*9.)-.5)*.55;a=smoothstep(.85,.68,e)*c.a;col*=.65+.5*(q.y*.5+.5);}
        if(a<.004)discard;gl_FragColor=vec4(col*uLit,a);}`});
    this.mesh=new THREE.Mesh(g,this.mat);this.mesh.frustumCulled=false;this.mesh.renderOrder=2;fx.add(this.mesh);this.g=g;this.L=[];
    // yağmur
    const M=2200,rg=new THREE.InstancedBufferGeometry();rg.setAttribute('position',new THREE.Float32BufferAttribute([-1,0,0,1,0,0,1,1,0,-1,1,0],3));rg.setIndex([0,1,2,0,2,3]);const r=rng(9),a=new Float32Array(M*4);for(let i=0;i<M*4;i++)a[i]=r();rg.setAttribute('rn',new THREE.InstancedBufferAttribute(a,4));rg.instanceCount=M;
    this.rain=new THREE.Mesh(rg,new THREE.ShaderMaterial({transparent:true,depthTest:false,depthWrite:false,uniforms:{tDepth:this.mat.uniforms.tDepth,uNF:this.mat.uniforms.uNF,uLit:this.mat.uniforms.uLit,uTime:GU.uTime,uR:GU.uRain,uC:GU.uCamP},
      vertexShader:`attribute vec4 rn;uniform float uTime;uniform vec3 uC;varying vec4 cp;varying float vz,a;void main(){vec3 S=vec3(26.,16.,26.),b=uC-S*.5;vec3 p=rn.xyz*S;p.y-=uTime*(13.+rn.w*4.);p.x+=uTime*1.6;p=b+mod(p-b,S);vec3 dv=normalize(vec3(-.11,1.,0.));vec3 to=normalize(p-uC),sd=normalize(cross(dv,to));vec3 w=p+dv*position.y*(.32+rn.w*.3)+sd*position.x*.0045;vec4 v=viewMatrix*vec4(w,1.);vz=-v.z;a=(1.-abs(position.y*2.-1.))*smoothstep(13.,5.,vz)*smoothstep(.4,1.4,vz);gl_Position=cp=projectionMatrix*v;}`,
      fragmentShader:`varying vec4 cp;varying float vz,a;uniform sampler2D tDepth;uniform vec2 uNF;uniform vec3 uLit;uniform float uR;void main(){float z=texture2D(tDepth,cp.xy/cp.w*.5+.5).r*2.-1.,d=2.*uNF.x*uNF.y/(uNF.y+uNF.x-z*(uNF.y-uNF.x));if(vz>d)discard;gl_FragColor=vec4(uLit*.9,a*.32*uR);}`}));this.rain.frustumCulled=false;fx.add(this.rain)},
  emit(ty,x,y,z,vx,vy,vz,size,life,col,al=1,grow=0,grav=1,drag=0){if(this.L.length>=this.N)this.L.splice(0,8);this.L.push({ty,x,y,z,vx,vy,vz,s:size,l:life,L:life,c:col,a:al,g:grow,gr:grav,d:drag,r:Math.random()*TAU,w:(Math.random()-.5)*(ty?9:.8),gy:null,cb:null});return this.L[this.L.length-1]},
  update(dt,cam){const L=this.L;for(let i=L.length-1;i>=0;i--){const p=L[i];p.l-=dt;if(p.l<=0){L[i]=L[L.length-1];L.pop();continue}p.vy-=9.81*p.gr*dt;const k=Math.exp(-p.d*dt);p.vx*=k;p.vy*=k;p.vz*=k;p.x+=p.vx*dt;p.y+=p.vy*dt;p.z+=p.vz*dt;p.r+=p.w*dt;p.s+=p.g*dt;
      if(p.ty&&p.vy<0){if(p.gy==null)p.gy=macroH(p.x,p.z);if(p.y<p.gy+.03){if(p.cb)p.cb(p);p.l=0}}}
    const c=cam.position;L.forEach(p=>p.q=(p.x-c.x)**2+(p.y-c.y)**2+(p.z-c.z)**2);L.sort((a,b)=>b.q-a.q);const P=this.P.array,C=this.C.array,R=this.R.array;L.forEach((p,i)=>{P[i*4]=p.x;P[i*4+1]=p.y;P[i*4+2]=p.z;P[i*4+3]=p.s;C[i*4]=p.c[0];C[i*4+1]=p.c[1];C[i*4+2]=p.c[2];C[i*4+3]=p.ty?p.a:p.a*Math.min(1,p.l/p.L*1.6)*Math.min(1,(p.L-p.l)*6+.15);R[i*2]=p.r;R[i*2+1]=p.ty});this.g.instanceCount=L.length;for(const a of[this.P,this.C,this.R])a.needsUpdate=true;
    this.mat.uniforms.uNF.value.set(cam.near,cam.far);const s=Sky.col,I=Sky.I*.17,d=.02+.34*Sky.day*(1-Sky.cloud*.3);this.mat.uniforms.uLit.value.set(s.r*I+d,s.g*I+d*1.02,s.b*I+d*1.08).multiplyScalar(1.9);this.rain.visible=GU.uRain.value>.02}
};
