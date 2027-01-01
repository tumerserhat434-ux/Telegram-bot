'use strict';
// ---- Malzemeler, arazi LOD (displacement), bitki örtüsü (instancing), parçacıklar ----
const GU={uWet:{value:0},tDs:{value:null},uHr:{value:0},uNight:{value:0},uTime:{value:0},tAlb:{value:null},tNrm:{value:null},tH:{value:null},tDat:{value:null},tDt2:{value:null},tBl:{value:null},uGol:{value:[0,1,2,3].map(()=>new THREE.Vector4(0,0,-1,0))},tMN:{value:null},tNoi:{value:null},tDef:{value:null},uDefC:{value:new THREE.Vector2()},uCamP:{value:V3()},uRain:{value:0},uBat:{value:[V3(),V3(),V3()]},uYk:{value:new THREE.Vector4()},uYa:{value:0},uYer:{value:[0,0,0,0].map(()=>new THREE.Vector4())},uEz:{value:[0,0,0,0,0,0,0,0].map(()=>new THREE.Vector4(0,0,-1,0))}};
const pick=(...k)=>Object.fromEntries(k.map(n=>[n,GU[n]]));
const WGL=`
uniform highp sampler2D tH;uniform highp sampler2D tDat;uniform highp sampler2D tDt2;uniform highp sampler2D tBl;uniform sampler2D tDef;uniform vec2 uDefC;uniform float uWet;uniform vec3 uBat[3];
float mH(vec2 p){vec2 u=clamp((p+${WS/2}.)/${HC}.,1.5,${HN-2.5});vec2 b=floor(u+.5),f=u-b;ivec2 i=ivec2(b);vec2 a=.5*(.5-f)*(.5-f),c=.5*(.5+f)*(.5+f),m=1.-a-c;
 #define TH(X,Y) texelFetch(tH,i+ivec2(X,Y),0).r
 return a.y*(a.x*TH(-1,-1)+m.x*TH(0,-1)+c.x*TH(1,-1))+m.y*(a.x*TH(-1,0)+m.x*TH(0,0)+c.x*TH(1,0))+c.y*(a.x*TH(-1,1)+m.x*TH(0,1)+c.x*TH(1,1));}
float gW=3.;vec4 gT=vec4(0.);vec4 dat(vec2 p){gT=textureLod(tBl,((p+${WS/2}.)/${BC}.+.5)/${BN}.,0.);vec4 t=textureLod(tDt2,((p+${WS/2}.)/${NC}.+.5)/${NN}.,0.);gW=1.5+2.5*t.a;vec4 q=vec4(textureLod(tDat,((p+${WS/2}.)/${HC}.+.5)/${HN}.,0.).r,t.rgb);for(int i=0;i<3;i++)if(uBat[i].z>0.)q.y=max(q.y,1.-smoothstep(uBat[i].z*.6,uBat[i].z*1.2,distance(p,uBat[i].xy)));return q;}
float tas(vec2 p,float s){vec2 u=p/s,c=floor(u);uint h=uint(int(c.x))*374761393u+uint(int(c.y))*668265263u;h=(h^(h>>13u))*1274126177u;h=h^(h>>16u);float r=float((h>>16u)&255u)/255.,R=.14+.18*r;vec2 a=u-c-.32-.36*vec2(float(h&255u),float((h>>8u)&255u))/255.;float q=dot(a,a)/(R*R);return q>=1.?0.:(1.-q*q)*(.35+.65*r);}
float detH(vec2 p,vec4 D){float ky=max(gT.y,0.),as=max(gT.z,0.);float d=abs(D.x),s=D.x<0.?-1.:1.,w=gW,R=D.z,f=1.-D.w,on=1.-smoothstep(w+.2,w+1.3,d),m=clamp(D.y+uWet*.3,0.,1.);vec2 a=p+s*vec2(1.9,1.3);
 float w1=sin(a.x*.9+sin(a.y*.7)*1.3)*sin(a.y*.83+sin(a.x*.6)*1.1),w2=sin(p.x*2.3+p.y*.7)*sin(p.y*2.1-p.x*.9),w3=sin(p.x*.41+sin(p.y*.29)*1.7)*sin(p.y*.37+sin(p.x*.23)*1.9),w4=sin(a.x*.23+sin(a.y*.17)*2.1)*sin(a.y*.19+sin(a.x*.13)*1.7);
 float w5=sin(p.x*.17+sin(p.y*.11)*1.5)*sin(p.y*.15+sin(p.x*.12)*1.5),w6=sin(p.x*4.1+sin(p.y*3.3))*sin(p.y*4.7+sin(p.x*2.9)),t=abs(D.x+w5*.30);d+=w3*.28;
 float kb=ky>.02?ky*tas(p,3.7)*.62:0.;if(d>w+5.)return f*(w1*.07+w3*.26+w4*.42+kb)+D.w*w2*.012;
 float kn=(1.-smoothstep(.24,.64,abs(t-1.02)+w2*.08+w6*.04))*R*(.38+.13*w1+.06*w3),or=R*(.06+w6*.03)*(1.-smoothstep(.2,.55,t)),om=(.04+.24*R)*smoothstep(max(w-.45,1.5),w+.2,d)*(1.-smoothstep(w+.9,w+1.8,d)),e=(d-w-2.15)/.62,hn=exp(-e*e)*(.16+.34*smoothstep(-.35,.35,w4))*smoothstep(.02,.14,R);
 float yt=(ky>.02?ky*(tas(p,1.17)*.17+tas(p+vec2(7.3,2.9),.67)*.085):0.)-(as>.02?as*(max(0.,tas(p+vec2(3.1,9.7),5.3)-.42)*.24+max(0.,tas(p+vec2(1.7,5.3),2.3)-.62)*.12):0.);
 return f*(on*((or-kn-max(0.,w1-.35)*.2*m-smoothstep(.38,.8,w3)*.09+w2*.025*(1.+R)+w6*.022*(.4+R))*(1.-.82*as)+yt)+om*(1.+.35*w2)-hn+(1.-on)*(w1*.07+smoothstep(w+1.6,w+5.,d)*(w3*.26+w4*.42+kb)))+D.w*w2*.012;}
float suL(vec2 p,vec4 D){float d=abs(D.x);if(d>gW+3.||D.w>.6)return 9.;float q=smoothstep(-.35,.10,.62*sin(p.x*.19+sin(p.y*.13)*1.8)*sin(p.y*.17+sin(p.x*.15)*1.6)+.5*sin(p.x*.47+sin(p.y*.39)*1.5+2.1)*sin(p.y*.43+sin(p.x*.35)*1.7+.8)),b=.45-.33*clamp(D.y*.5+uWet*.6,0.,1.)+.09*sin(p.x*.21+sin(p.y*.16)*2.)*sin(p.y*.18+sin(p.x*.12)*1.6);
 return min(b,.42-q*(.424-.19*D.z))+.19*smoothstep(gW+.8,gW+1.6,d);}
float defH(vec2 p){vec2 q=abs(p/${Deform.R}-uDefC);float k=1.-smoothstep(${Deform.N/2-22}.,${Deform.N/2-4}.,max(q.x,q.y));return k<=0.?0.:k*(textureLod(tDef,p/${Deform.R*Deform.N},0.).r*255.-128.)/127.*${Deform.SC};}
`;
const MATS={};
// yumuşak gölge (yarı gölge genişliği engelin uzaklığına göre) + ışık geçirgenliği (yaprak, ot, ten)
{const C=THREE.ShaderChunk,a=C.shadowmap_pars_fragment,i=a.indexOf('float getShadow('),j=a.indexOf('vec2 cubeToUV(');
C.shadowmap_pars_fragment=a.slice(0,i)+`float getShadow(sampler2D m,vec2 S,float si,float b,float r,vec4 c){c.xyz/=c.w;c.z+=b;if(c.x<0.||c.x>1.||c.y<0.||c.y>1.||c.z>1.)return 1.;
 float g=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))*6.2831,s=0.,B=0.,n=0.;vec2 px=1./S;
 #if defined(SHADOWMAP_TYPE_PCF)
 for(int i=0;i<5;i++){float k=sqrt((float(i)+.5)/5.),t=float(i)*2.39996+g;float z=unpackRGBAToDepth(texture2D(m,c.xy+vec2(cos(t),sin(t))*k*px*7.));if(z<c.z){B+=z;n++;}}if(n<.5)return 1.;float w=clamp((c.z-B/n)*320.*.045/(px.x*70.),1.1,9.);
 for(int i=0;i<14;i++){float k=sqrt((float(i)+.5)/14.),t=float(i)*2.39996+g;s+=step(c.z,unpackRGBAToDepth(texture2D(m,c.xy+vec2(cos(t),sin(t))*k*px*w)));}s/=14.;
 #elif defined(SHADOWMAP_TYPE_PCF_SOFT)
 {vec2 u=vec2(cos(g),sin(g)),v=vec2(-u.y,u.x);s=(step(c.z,unpackRGBAToDepth(texture2D(m,c.xy+u*px*.75)))+step(c.z,unpackRGBAToDepth(texture2D(m,c.xy-u*px*1.95)))+step(c.z,unpackRGBAToDepth(texture2D(m,c.xy+v*px*1.45)))+step(c.z,unpackRGBAToDepth(texture2D(m,c.xy-v*px*1.7))))*.25;}
 #else
 for(int i=0;i<4;i++){float t=float(i)*1.5708+g;s+=step(c.z,unpackRGBAToDepth(texture2D(m,c.xy+vec2(cos(t),sin(t))*px*1.1)));}s/=4.;
 #endif
 vec2 e=smoothstep(vec2(0.),vec2(.06),c.xy)*smoothstep(vec2(0.),vec2(.06),1.-c.xy);return mix(1.,s,si*e.x*e.y);}
	`+a.slice(j);
C.lights_physical_pars_fragment=C.lights_physical_pars_fragment.replace('reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );',`reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
	#ifdef SSS_YAPRAK
	{float tr=saturate(dot(-directLight.direction,geometryViewDir));float bk=saturate(-dot(geometryNormal,directLight.direction));reflectedLight.directDiffuse+=directLight.color*RECIPROCAL_PI*material.diffuseColor*vec3(1.05,1.15,.55)*(SSS_YAPRAK*(bk*.5+pow(tr,5.)*1.5+.12));}
	#endif
	#ifdef SSS_TEN
	{float nl=dot(geometryNormal,directLight.direction);reflectedLight.directDiffuse+=directLight.color*RECIPROCAL_PI*material.diffuseColor*vec3(1.,.36,.2)*(smoothstep(-.4,.5,nl)-saturate(nl))*SSS_TEN;}
	#endif`)}
function noiseTex(){const N=256,r=rng(31),d=new Uint8Array(N*N*4),o=new Float32Array(N*N*4);for(let c=0;c<4;c++){let A=1;for(const F of[4,8,16,32,64]){const g=new Float32Array(F*F).map(()=>r());for(let y=0;y<N;y++)for(let x=0;x<N;x++){const u=x/N*F,v=y/N*F,i=u|0,j=v|0,f=u-i,h=v-j,a=f*f*(3-2*f),b=h*h*(3-2*h),q=(p,s)=>g[(s%F)*F+p%F];o[(y*N+x)*4+c]+=A*lerp(lerp(q(i,j),q(i+1,j),a),lerp(q(i,j+1),q(i+1,j+1),a),b)}A*=.55}let lo=9,hi=0;for(let i=c;i<o.length;i+=4){lo=Math.min(lo,o[i]);hi=Math.max(hi,o[i])}for(let i=c;i<o.length;i+=4)d[i]=(o[i]-lo)/(hi-lo)*255}const t=new THREE.DataTexture(d,N,N);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.minFilter=THREE.LinearMipmapLinearFilter;t.magFilter=THREE.LinearFilter;t.generateMipmaps=true;t.needsUpdate=true;return t}
// fotoğraf dokuları: albedo+pürüzlülük, normal+yükseklik (dizi dokusu)
async function loadLayers(sz){const n=TEX.a.length,c=document.createElement('canvas');c.width=c.height=sz;const g=c.getContext('2d',{willReadFrequently:true}),A=new Uint8Array(sz*sz*4*n),N=new Uint8Array(sz*sz*4*n);const px=async s=>{const i=new Image();i.src=s;await i.decode();g.drawImage(i,0,0,sz,sz);return g.getImageData(0,0,sz,sz).data};
  for(let k=0;k<n;k++){const o=k*sz*sz*4;A.set(await px(TEX.a[k]),o);N.set(await px(TEX.n[k]),o);const r=await px(TEX.r[k]);for(let i=0;i<r.length;i+=4)A[o+i+3]=r[i];TEX.a[k]=TEX.n[k]=TEX.r[k]=null}c.width=c.height=1;
  return[A,N].map((d,i)=>{const t=new THREE.DataArrayTexture(d,sz,sz,n);t.format=THREE.RGBAFormat;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.minFilter=THREE.LinearMipmapLinearFilter;t.magFilter=THREE.LinearFilter;t.generateMipmaps=true;t.anisotropy=sz>900?(i?2:4):1;if(!i)t.colorSpace=THREE.SRGBColorSpace;t.needsUpdate=true;return t})}
async function loadImg(src){const i=new Image();i.src=src;await i.decode();const t=new THREE.Texture(i);t.flipY=false;t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=4;t.needsUpdate=true;return t}
// --- "uber" PBR malzeme: köşe rengi (Blender'da pişmiş AO dahil) + doku katmanı + ışık bayrakları + çamur
function uberMat(o={}){
  const m=new THREE.MeshStandardMaterial({vertexColors:!o.foto,roughness:1,metalness:1,side:o.side??THREE.FrontSide});
  m.defines={...m.defines,USE_UV1:''};if(o.foto)m.defines.FOTO='';if(o.foto?.[2])m.defines.FOTON='';
  m.u={uPaint:{value:new THREE.Color(o.paint||'#c9402a')},uL:{value:new Float32Array(10)},uMud:{value:o.mud||0},uGY:{value:0},uTm:{value:new THREE.Matrix4()},uTz:{value:[0,1,2,3].map(()=>new THREE.Vector2())},uSu:{value:0},uStat:{value:o.stat?1:0},uHf:{value:new THREE.Vector2()}};if(o.foto)Object.assign(m.u,{tF:{value:o.foto[0]},tO:{value:o.foto[1]},uPK:{value:0},uRef:{value:.15},uKz:{value:1},uIs:{value:0},uDs:{value:new THREE.Vector4()},uDk:{value:new THREE.Vector4(0,0,1,1)},uDx:{value:1.2}});if(o.foto?.[2])m.u.tN={value:o.foto[2]};
  m.onBeforeCompile=s=>{Object.assign(s.uniforms,m.u,pick('uWet','uIsl','tAlb','tNrm','tNoi','uNight','uYk','uYa','uKar','tDs'));
    s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute float hsr;varying float vHs;varying vec2 vRM;flat varying vec2 vLF;varying vec3 vOP,vON,vWP;')
      .replace('#include <begin_vertex>','#include <begin_vertex>\nvHs=hsr;vRM=uv;vLF=floor(uv1*16.+.5);vOP=position;vON=normal;vec4 wq=vec4(position,1.);\n#ifdef USE_SKINNING\nwq=vec4(0.);\n#endif\n#ifdef USE_INSTANCING\nwq=instanceMatrix*wq;\n#endif\nvWP=(modelMatrix*wq).xyz;');
    s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>
      varying float vHs;uniform vec2 uHf;varying vec2 vRM;flat varying vec2 vLF;varying vec3 vOP,vON,vWP;uniform vec3 uPaint;uniform float uL[10];uniform float uMud,uGY,uStat,uWet,uNight,uIsl,uSu;uniform mat4 uTm;uniform vec2 uTz[4];uniform highp sampler2DArray tAlb,tNrm;uniform sampler2D tNoi;uniform vec4 uYk;uniform float uYa;${KARG}float gM,gRo,gGr,gMd,gKp,gIs;vec3 gN;vec2 gRM;
      #ifdef FOTO
      uniform sampler2D tF,tO,tDs;uniform float uPK,uRef,uKz,uIs,uDx;uniform vec4 uDs,uDk;
      // araç deseni: yan yüze serilir, burunda köşeden ortaya döner (js/boya.js)
      vec3 desen(){float u=1.-(uDk.x-vOP.z+max(uDx-abs(vOP.x),0.))/uDk.z,y=clamp((vOP.y-uDk.y)/uDk.w,.006,.994),n=uDs.x-1.;u=uDs.z>.5?abs(mod(u,2.)-1.):1.-clamp(u,0.,1.);u=1.-clamp(u,.003,.997);return texture2D(tDs,vec2((mod(n+.01,2.)>=1.?1.:0.)+u,floor(n*.5+.01)+1.-y)/vec2(2.,5.)).rgb;}
      #endif
      #ifdef FOTON
      uniform sampler2D tN;
      #endif
      float hs(vec3 p){return fract(sin(dot(p,vec3(12.9,78.2,37.7)))*43758.5);}
      #ifndef SHADOWMAP_TYPE_PCF
      // gürültü dokudan: iki okuma, onaltı sinüs yerine
      float n3(vec3 p){vec2 q=p.xz*.0625+p.y*vec2(.0371,.0193);return clamp((texture2D(tNoi,q).r+texture2D(tNoi,vec2(p.y*.0625+p.x*.021,p.z*.0625-p.x*.017)).g)*1.1-.6,0.,1.);}
      #else
      float n3(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(hs(i),hs(i+vec3(1,0,0)),f.x),mix(hs(i+vec3(0,1,0)),hs(i+vec3(1,1,0)),f.x),f.y),mix(mix(hs(i+vec3(0,0,1)),hs(i+vec3(1,0,1)),f.x),mix(hs(i+vec3(0,1,1)),hs(i+vec3(1,1,1)),f.x),f.y),f.z);}
      #endif
`)
     .replace('#include <color_fragment>',`#include <color_fragment>
      int fl=int(vLF.y+.5);int ly=int(vLF.x+.5)-1;if(fl==1)diffuseColor.rgb*=uPaint;gN=vec3(0.);gRo=1.;gGr=0.;gRM=vRM;
      #ifdef FOTO
      {vec3 f=min(texture2D(tF,vRM).rgb*uKz,vec3(.95)),q=texture2D(tO,vRM).rgb;float l=dot(f,vec3(.2126,.7152,.0722))/(uRef*uKz);vec3 bo=uPaint;if(uDs.x>.5&&q.b*uPK>.01)bo=mix(bo,desen(),uDs.y);f=mix(f,min(bo*l,vec3(1.))+max(l-1.6,0.)*.12,q.b*uPK);diffuseColor.rgb=f*.92;gRM=q.rg;}
      #else
      if(ly>=0){vec3 a=abs(vON);vec2 q;vec3 T,B;float sc=ly==6?2.4:ly==7?1.4:ly==8?4.:ly==9?2.6:ly==10?4.:ly==11?1.3:ly==2?3.6:1.8;
        if(a.y>a.x&&a.y>a.z||(ly==9&&a.y>.3)){if(ly==9){q=vec2(vOP.z,abs(vOP.x));T=vec3(0,0,1);B=vec3(sign(vOP.x),0,0);}else{q=vOP.xz;T=vec3(1,0,0);B=vec3(0,0,1);}}
        else if(a.x>a.z){q=vec2(vOP.z,-vOP.y);T=vec3(0,0,1);B=vec3(0,-1,0);}else{q=vec2(vOP.x,-vOP.y);T=vec3(1,0,0);B=vec3(0,-1,0);}
        vec4 a4=texture(tAlb,vec3(q/sc,float(ly)));vec3 al=a4.rgb;gRo=.55+a4.a*.55;vec3 nn=texture(tNrm,vec3(q/sc,float(ly))).rgb;diffuseColor.rgb*=ly==2||ly==3?al*3.4:al*1.12;gN=T*(nn.r*2.-1.)+B*(nn.g*2.-1.);}
      else if(fl<2||fl==8){vec3 a=abs(vON);vec2 q=a.y>a.x&&a.y>a.z?vOP.xz:a.x>a.z?vOP.zy:vOP.xy;vec3 g1=texture(tAlb,vec3(q/1.7,12.)).rgb,g2=texture(tAlb,vec3(q.yx/.53+.37,12.)).rgb;float ru=smoothstep(.2,.42,g1.r-g1.b)*smoothstep(.1,.4,g2.r-g2.b),sm=(g1.g+g2.g)*.5;gGr=sm;gRo=.72+sm*.95;diffuseColor.rgb*=.86+sm*.36;float ed=smoothstep(.55,.95,ru)*(fl==1?.45:.75*smoothstep(.25,.6,vRM.y))*(uStat>.5?.4:1.);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.16,.075,.035),ed);gRo=mix(gRo,1.6,ed);}
      #endif
      float hy=uStat>.5?vOP.y:vWP.y-uGY;
      #ifdef SHADOWMAP_TYPE_PCF
      float nz=n3(vOP*3.1)*.6+n3(vOP*11.)*.3+n3(vOP*31.)*.1;
      #else
      float nz=n3(vOP*3.1)*.62+n3(vOP*13.)*.38;
      #endif
      if(vHs>.01&&fl<2){ // çarpılan yer: boya kalkar, çizikten çıplak ve paslı sac görünür
        float c1=n3(vOP*vec3(9.,37.,9.)+7.),c2=n3(vOP*vec3(41.,13.,41.)+3.),q=c1*.55+c2*.45,s=smoothstep(.66-.26*vHs,.76-.18*vHs,q)*smoothstep(.05,.35,vHs);
        diffuseColor.rgb*=1.-.42*vHs*smoothstep(.25,.75,nz);diffuseColor.rgb=mix(diffuseColor.rgb,mix(vec3(.30,.29,.28),vec3(.12,.075,.05),smoothstep(.42,.66,nz)),s*.82);gRM=mix(gRM,vec2(.52,.7),s*.75);gRo=mix(gRo,1.,s);}
      float hf=fl==2?(vOP.x>0.?uHf.x:uHf.y):0.;if(hf>.5)diffuseColor.rgb*=.16;
      
      gMd=uMud;gKp=0.;if(uYa>.5&&uStat<.5){float ys=dot(vWP.xz,uYk.xy)+(nz-.5)*.5,yf=1.-smoothstep(uYk.z-.12,uYk.z+.12,ys),yc=smoothstep(uYk.w-.12,uYk.w+.12,ys);yf=uYk.z>9e4?1.:yf;yc=uYk.w>9e4?0.:yc;gKp=yf*(1.-yc);gMd*=mix(1.,.05,yc)*mix(1.,.6,gKp);}
      gIs=uStat>.5?uWet:uIsl;float du;
      if(uTz[0].y>.1&&gMd>.001){ // araç kiri: tekerlerin savurduğu yere yapışır. Çamurluk ve etek kalın, kasanın altı sıçramalı, üstü tozlu
        vec3 lp=(uTm*vec4(vWP,1.)).xyz;float kem=0.;for(int i=0;i<4;i++){vec2 t=uTz[i];if(t.y<.1)continue;float dz=lp.z-t.x,a=max(abs(dz+.18)-t.y*.95,0.),y=(lp.y-t.y*1.1)/(t.y*1.5);kem=max(kem,exp(-a*a*3.2)*(1.-smoothstep(.15,1.15,y)));/* arkasına savrulan */kem=max(kem,.8*smoothstep(-2.3,-.4,dz)*step(dz,0.)*(1.-smoothstep(.75,1.7,lp.y+dz*.12)));}
        float et=1.-smoothstep(.55,1.75+(nz-.5)*.7,lp.y),ar=smoothstep(-.55,-.95,vON.z)*(1.-smoothstep(1.2,2.7,lp.y)),B=max(max(kem,et*.92),ar*.55),k=clamp(gMd,0.,1.4);
        #ifdef SHADOWMAP_TYPE_PCF
        float ib=n3(vOP*vec3(27.,19.,27.)),ic=n3(vOP*vec3(61.,47.,61.)+3.);
        #else
        vec3 av=abs(vON);vec2 yz=av.y>av.x&&av.y>av.z?vOP.xz:av.x>av.z?vOP.zy:vOP.xy;float ib=texture2D(tNoi,yz*vec2(7.1,5.3)).r,ic=texture2D(tNoi,yz.yx*13.7+.4).g;
        #endif
        // kalın tabaka önce diplerde lekelenir, sonra birleşir
        float q=B*(.28+1.05*k)+(nz-.5)*.75+(ib-.5)*.22;gM=smoothstep(.62,.86,q)*smoothstep(.03,.16,k);
        // sıçrama benekleri: yukarı çıktıkça seyrek
        float se=clamp(B*.75+.30*(1.-smoothstep(1.2,3.1,lp.y)),0.,1.)*smoothstep(.08,.65,k)*(1.-smoothstep(1.15,1.5,lp.y)*smoothstep(.5,.8,vON.y));gM=max(gM,smoothstep(.76-.34*se,.92-.34*se,ib*.42+ic*.58)*step(.02,se)*.88);
        // ince çamur zarı ve yağmurun açtığı süzülme yolları
        float iz=texture2D(tNoi,vec2(vOP.x*1.7+vOP.z*2.3,vOP.y*.11)).b;du=clamp(k*(.24+.85*B)*(.45+.75*nz),0.,.80)*(1.-.55*gIs*smoothstep(.35,.7,iz)*(1.-B*.6));if(fl==2||fl==3||fl==7){gM*=.30;du*=.5;}
      }else{gM=clamp((gMd*1.55-hy*.34-.12+(nz-.5)*1.5*smoothstep(0.,.25,gMd))*2.4,0.,1.)*step(.001,gMd);if(fl==2||fl==7)gM*=.35;du=clamp(gMd*.55*(.35+.65*nz),0.,.5)*(1.-gIs*.6);}
      float cy=clamp(max(gIs*.85,uSu*(1.-smoothstep(.5,1.6,hy))),0.,1.);diffuseColor.rgb=mix(diffuseColor.rgb,mix(vec3(.215,.158,.104),vec3(.105,.072,.044),cy),du*(1.-gM));
      diffuseColor.rgb=mix(diffuseColor.rgb,mix(vec3(.205,.145,.092),vec3(.078,.051,.031),cy)*(.62+.76*nz),gM);gIs=max(gIs,cy*(1.-smoothstep(.5,1.6,hy)));if(gKp>.01){float kk=smoothstep(.3,.62,nz*.7+n3(vWP*4.+vec3(0.,uYk.z*.0,0.))*.4)*gKp;diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.9,.92,.94),kk*.9);gM*=1.-kk*.8;}if(uStat>.5&&uKar>.02)diffuseColor.rgb=karla(diffuseColor.rgb,vON.y,nz);`)
     .replace('#include <roughnessmap_fragment>','float roughnessFactor=mix(clamp(gRM.x*gRo,.05,1.),mix(.94,.36,gIs),max(gM,gMd*.3*(1.-gIs)));roughnessFactor=mix(roughnessFactor,min(roughnessFactor,.26),gIs*.75*(1.-gM));roughnessFactor=max(roughnessFactor,.06);')
     .replace('#include <metalnessmap_fragment>','float metalnessFactor=gRM.y*(1.-gM);diffuseColor.rgb*=1.-gIs*.24*(1.-gM);')
     .replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
      #ifdef FOTON
      {vec3 a=dFdx(-vViewPosition),b=dFdy(-vViewPosition),N=normal;vec2 s=dFdx(vRM),t=dFdy(vRM);vec3 bp=cross(b,N),ap=cross(N,a),T=bp*s.x+ap*t.x,B=bp*s.y+ap*t.y;float d=max(dot(T,T),dot(B,B));d=d==0.?0.:inversesqrt(d);vec3 m=texture2D(tN,vRM).xyz*2.-1.;m.xy*=vec2(1.,-1.)*(1.-gM);normal=normalize(T*(m.x*d)+B*(m.y*d)+N*max(m.z,.05));}
      #endif
      {vec3 dx=dFdx(vOP),dy=dFdy(vOP),px=dFdx(-vViewPosition),py=dFdy(-vViewPosition);
       if(gN!=vec3(0.)){ // nesne uzayı -> görüş uzayı
         vec3 on=normalize(cross(dx,dy)),vn=normalize(cross(px,py));mat3 O=mat3(normalize(dx),normalize(cross(on,dx)),on),Vv=mat3(normalize(px),normalize(cross(vn,px)),vn);normal=normalize(normal+Vv*(transpose(O)*gN)*.9);}
       if(gM>.02){float e=nz+gM*.8;vec3 g=cross(py,normal)*dFdx(e)+cross(normal,px)*dFdy(e);float D=dot(px,cross(py,normal));normal=normalize(normal-clamp(sign(D)*g/max(abs(D),1e-6)*.018,-.8,.8));}}`)
     .replace('#include <emissivemap_fragment>',`
      #ifndef FOTO
      if(fl>1){vec3 bc=vColor.rgb;float k=uL[fl]*(1.-hf*.96);if(fl==9)k=uL[9]*step(.45,hs(floor(vWP*.31)));totalEmissiveRadiance+=(fl==9?vec3(1.,.62,.26):fl==7?vec3(.12,.9,.62):bc+(fl==3?0.:.02))*k*(1.-gM*.6);}
      #else
      totalEmissiveRadiance+=diffuseColor.rgb*uIs;
      #endif`)};
  m.customProgramCacheKey=()=>o.foto?o.foto[2]?'uberFN':'uberF':'uber';return m}
// --- Arazi: CDLOD dörtlü ağaç + köşe gölgelendiricide displacement
// R: küçük parçaların görüneceği uzaklık. Yakında 12,5 cm'lik ağ: tekerlek kanalları gerçek geometri olarak çizilir
const Terrain={leaf:2,K:7,G:16,cap:4200,R:{2:24,4:52,8:90,16:140},rad(s){return Math.max(this.R[s]||0,s/2*this.K)},
  init(scene,lowq){const G=this.G,g=new THREE.InstancedBufferGeometry(),p=[],ix=[];for(let j=0;j<=G;j++)for(let i=0;i<=G;i++)p.push(i,0,j);
    for(let j=0;j<G;j++)for(let i=0;i<G;i++){const a=j*(G+1)+i,b=a+1,c=a+G+1,d=c+1;(i+j)&1?ix.push(a,c,b,b,c,d):ix.push(a,c,d,a,d,b)}
    /* etek: farklı sıklıktaki parçaların birleştiği yerde dik yamaçta aralık görünmesin */for(let e=0;e<4;e++)for(let q=0;q<=G;q++){const i=e==0||e==1?q:e==2?0:G,j=e==0?0:e==1?G:q,o=p.length/3;p.push(i,1,j);if(q<G){const A=j*(G+1)+i,B=e<2?A+1:A+G+1;e==0||e==3?ix.push(A,B,o,B,o+1,o):ix.push(A,o,B,B,o,o+1)}}
    g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(p.map((_,i)=>i%3==1?1:0),3));g.setIndex(ix);
    this.inst=new THREE.InstancedBufferAttribute(new Float32Array(this.cap*4),4);this.inst.setUsage(THREE.DynamicDrawUsage);g.setAttribute('inst',this.inst);
    const m=new THREE.MeshStandardMaterial({roughness:1,metalness:0});this.uL={value:this.leaf};
    m.onBeforeCompile=s=>{Object.assign(s.uniforms,Dalga.U(),pick('uIsl','uStp','uStd','uHr','uGol','uEz','tH','tDat','tDt2','tBl','uBat','tMN','tNoi','tDef','uDefC','uWet','tAlb','tNrm','uCamP','uTime','uRain','uKh'),{uCH:Terrain.uCH});
      s.vertexShader=s.vertexShader.replace('#include <common>',`#include <common>\n${WGL}attribute vec4 inst;uniform vec3 uCamP;uniform float uCH;varying vec3 vWP;`)
       .replace('#include <beginnormal_vertex>','vec3 objectNormal=vec3(0.,1.,0.);')
       .replace('#include <begin_vertex>',`float cell=inst.z/${G}.;vec2 wp=inst.xy+position.xz*cell;float dd=length(vec3(wp-uCamP.xz,uCH));float RR=inst.w;float mo=smoothstep(.7*RR,.98*RR,dd);
         wp-=fract(position.xz*.5)*2.*cell*mo;float hh=mH(wp);float df=1.-smoothstep(70.,150.,dd);float ma=hh;if(df>0.){vec4 D=dat(wp);hh+=detH(wp,D)*df+defH(wp);if(df>.35)hh=max(hh,ma-suL(wp,D));}vec3 transformed=vec3(wp.x,hh,wp.y);vWP=transformed;transformed.y-=position.y*cell*2.2;`);
      s.fragmentShader=s.fragmentShader.replace('#include <opaque_fragment>','#include <opaque_fragment>\ngl_FragColor.a=1.-gRef;').replace('#include <common>',`#include <common>\n${WGL}uniform highp sampler2DArray tAlb,tNrm;uniform sampler2D tMN;uniform vec3 uCamP;uniform float uTime,uRain,uKh;uniform vec4 uGol[4],uEz[8],uStd;uniform vec3 uStp[2];uniform float uIsl;uniform sampler2D tNoi;varying vec3 vWP;float gR,gRef,gRg,gFa,gNk,gPud,gFl;vec3 gN;${SUG}
         
         #ifdef SHADOWMAP_TYPE_PCF
         #define OKU(T,q,l,a,b) textureGrad(T,vec3(q,l),a,b)
         #else
         // yönlü süzme yerine tek okuma: ayrıntı seviyesi uzun ve kısa kenarın ortasından seçilir, zemin yatık açıda da keskin kalır
         float sev(vec2 a,vec2 b){float A=dot(a,a),B=dot(b,b),M=max(A,B),z=float(textureSize(tAlb,0).x);return max(.25*log2(max(A*B,1e-16)),.5*log2(max(M,1e-12))-1.1)+log2(z);}
         #define OKU(T,q,l,a,b) textureLod(T,vec3(q,l),sev(a,b))
         #endif
         vec3 sN(float l,vec2 q,vec2 a,vec2 b){return OKU(tNrm,q,l,a,b).rgb;}
         
         #ifdef SHADOWMAP_TYPE_PCF
         #define ESIK .05
         #else
         #define ESIK .18
         #endif
         // katman: zayıf olanlar hiç okunmaz. Uzakta normal okunmaz, tekrar deseni yalnız geçiş kuşağında iki örnekle kırılır
         uniform float uHr;
         void add(inout vec3 C,inout vec3 N,inout float H,inout float WW,float w,float l,vec2 q,vec2 a,vec2 b){w-=ESIK;if(w<=0.)return;w/=1.-ESIK;vec3 n=vec3(.5,.5,.5);if(gNk>.01)n=mix(n,sN(l,q,a,b),gNk);float k=w*w*(.15+n.b*w*2.);mat2 r=mat2(.8,.6,-.6,.8)*.29;vec4 c;
          if(gFa<.02)c=OKU(tAlb,q,l,a,b);else if(gFa>.98)c=OKU(tAlb,r*q+.37,l,r*a*(1.+8.*uHr),r*b*(1.+8.*uHr));else c=mix(OKU(tAlb,q,l,a,b),OKU(tAlb,r*q+.37,l,r*a*(1.+8.*uHr),r*b*(1.+8.*uHr)),gFa);C+=c.rgb*k;gRg+=c.a*k;N+=n*k;WW+=k;}`)
       .replace('#include <map_fragment>',`vec2 P=vWP.xz;float cd=distance(vWP,uCamP);vec4 D=dat(P);vec4 mn=texture2D(tMN,((P+${WS/2}.)/${NC}.+.5)/${NN}.);vec2 nxz=mn.rg*2.-1.;
         vec3 N0=normalize(vec3(nxz.x,sqrt(max(.05,1.-dot(nxz,nxz))),nxz.y));
         #ifdef SHADOWMAP_TYPE_PCF
         float nf=1.-smoothstep(55.,120.,cd);
         #else
         float nf=1.-smoothstep(34.,70.,cd);
         #endif
         float det=0.,dfm=0.;
         if(nf>0.){float e=.16;det=detH(P,D);dfm=defH(P);
         #ifdef SHADOWMAP_TYPE_PCF
         float hx=detH(P+vec2(e,0.),dat(P+vec2(e,0.))),hz=detH(P+vec2(0.,e),dat(P+vec2(0.,e)));
         #else
         // eğim ekran türevinden: ağır dalga işlevi üç yerine bir kez hesaplanır
         vec2 jx=dFdx(P),jy=dFdy(P);float dx=dFdx(det),dy=dFdy(det),J=jx.x*jy.y-jx.y*jy.x;vec2 gd=clamp(vec2(dx*jy.y-dy*jx.y,dy*jx.x-dx*jy.x)/(abs(J)<1e-9?1e-9:J),-1.8,1.8)*e;float hx=det+gd.x,hz=det+gd.y;
         #endif
         float fx=defH(P+vec2(e,0.)),fz=defH(P+vec2(0.,e));
           N0=normalize(N0-vec3(hx-det+fx-dfm,0.,hz-det+fz-dfm)/e*nf);}
         vec4 no=texture(tNoi,P*.0043),no2=texture(tNoi,P*.021+.3);gRg=0.;
         #ifdef SHADOWMAP_TYPE_PCF
         gFa=smoothstep(10.,60.,cd);gNk=1.-smoothstep(90.,150.,cd);
         #else
         gFa=smoothstep(26.,36.,cd);gNk=1.-smoothstep(20.,36.,cd);
         #endif
         float mac=.05+(no.r*.6+no2.r*.4-.5)*.3,mac2=.78+(no2.g-.5)*.55;vec4 no3=texture(tNoi,P*(.083-.0717*uHr)+.6*uHr);float ln=no.a*.4+no2.a*.4+no3.a*.2;
         dat(P);float uKar=max(uKh,smoothstep(.12,.62,gT.x)),bBt=max(-gT.x,0.),bKy=max(gT.y,0.),bKm=max(-gT.y,0.),bAs=max(gT.z,0.),bCy=max(-gT.z,0.);float on=1.-smoothstep(gW,gW+1.5,abs(D.x)+(mac-.05)*3.4),kan=(1.-smoothstep(.45,.8,abs(abs(D.x)-1.02)))*smoothstep(.12,.4,D.z)*(1.-D.w),sit=smoothstep(.25,.75,D.w+(mac-.25)*1.3);
         float slope=1.-normalize(vec3(nxz.x,sqrt(max(.05,1.-dot(nxz,nxz))),nxz.y)).y;float rk=smoothstep(.17,.33,slope+(mac-.25)*.35);
         float yl=gT.w,wl=yl;bool gl=false;for(int i=0;i<4;i++)if(distance(P,uGol[i].xy)<uGol[i].z){wl=uGol[i].w;gl=true;}float bed=gl?0.:(1.-smoothstep(yl+.1,yl+1.3,vWP.y+(mac-.25)*2.))*(1.-bBt*.85);
         float mud=clamp(D.y+uWet*.3,0.,1.),mg=mud+uWet*.3;float wM=on*smoothstep(.12,.5,mg)*(1.-sit),wD=max(on*(1.-smoothstep(.2,.6,mg)),.0)*(1.-sit);
         float tr=smoothstep(.02,.1,-dfm)+smoothstep(.03,.12,dfm);wM=max(wM,max(kan,clamp(tr,0.,1.))*(1.-sit*.55));
         float sm=sit*smoothstep(.5,.62,ln);wM=max(wM,sm*.85);float nat=(1.-on)*(1.-sit)*(1.-clamp(tr,0.,1.));float wR=rk*(1.-on)*(1.-sit),wF=nat*mn.b*(1.-rk),wG=nat*(1.-mn.b)*(1.-rk);
         float wS=max(sit*(1.-.7*clamp(tr,0.,1.)),bed);wG*=1.-bed;wF*=1.-bed;wM*=1.-bed*.7;float bp=nat*(1.-rk)*(1.-bed)*smoothstep(.55,.66,no2.r*.5+no3.r*.3+no.g*.2);bp*=1.-.75*mn.b;wG*=1.-bp;wF*=1.-bp;wD+=bp*.8;
         /* yol türleri: taşlı yol, çatlak asfalt, kum; bölge zemini */float wA=on*bAs*(1.-sit)*smoothstep(-.02,.05,.045-max(0.,tas(P+vec2(3.1,9.7),5.3)-.42)*.24*bAs+(mac2-.78)*.06)*(1.-smoothstep(gW-.9,gW+.25,abs(D.x)+(no3.r-.5)*1.7)),wK=clamp(bKm*1.15,0.,1.)*(1.-sit)*(1.-bed);{float k=1.-max(wA,wK);wM*=k*(1.-bKy*on*.75);wG*=k*(1.-bKy*.55);wF*=k*(1.-bKy*.5);wD*=k*(1.-bKy*on*.5);wR*=1.-wA;wS=max(wS*k,bKy*on*.9*k);wG+=bCy*nat*.4*(1.-rk);wM+=bBt*nat*(1.-rk)*smoothstep(.42,.58,no2.r*.6+no.b*.4)*.8;}
         vec2 a=dFdx(P)*.8,b=dFdy(P)*.8;vec3 C=vec3(0.),NN=vec3(0.);float HH=0.,WW=1e-4;
         #ifndef SHADOWMAP_TYPE_PCF
         // üçüncü güçlü katmanın ağırlığı hepsinden düşülür: her noktada en çok iki katman okunur, geçişler sürekli kalır
         {float A=0.,B=0.,T=0.,w[8];w[0]=wM;w[1]=wG;w[2]=wR;w[3]=wS;w[4]=wF;w[5]=wD;w[6]=wA;w[7]=wK;for(int i=0;i<8;i++){float x=w[i];if(x>A){T=B;B=A;A=x;}else if(x>B){T=B;B=x;}else T=max(T,x);}T=min(T,A*.62);
          wM=max(wM-T,0.);wG=max(wG-T,0.);wR=max(wR-T,0.);wS=max(wS-T,0.);wF=max(wF-T,0.);wD=max(wD-T,0.);wA=max(wA-T,0.);wK=max(wK-T,0.);}
         #endif
         // ağırlıkların toplamı hep 1: hiçbir nokta dokusuz kalmaz
         {float t=wM+wG+wR+wS+wF+wD+wA+wK;t=1./max(t,.02);wM*=t;wG*=t;wR*=t;wS*=t;wF*=t;wD*=t;wA*=t;wK*=t;}
         // çamur: dik yüzde yandan izdüşüm (doku uzamaz), yakında kabartma ve ikinci ölçek
         vec3 Vd=normalize(uCamP-vWP);vec2 Pm=P,ma=a,mb=b;vec4 mk=vec4(.5);float yk1=(1.-smoothstep(9.,17.,cd))*smoothstep(.12,.4,wM);
         {float dik=1.-N0.y+(no3.g-.5)*.10;/* yatay eksen dört yönden yamaca en yakın olanı: çapraz yamaçta da doku uzamaz */vec2 av=abs(N0.xz);float cap=min(av.x,av.y)/max(max(av.x,av.y),1e-4);vec2 yt=cap>.414?vec2(.7071,N0.x*N0.z>0.?-.7071:.7071):av.x>av.y?vec2(0.,1.):vec2(1.,0.);vec2 q=vec2(dot(P,yt)+(cap>.414?.83:0.),vWP.y*1.22),qa=vec2(dot(dFdx(P),yt),dFdx(vWP.y)*1.22)*.8,qb=vec2(dot(dFdy(P),yt),dFdy(vWP.y)*1.22)*.8;
          if(dik>.22&&max(length(qa),length(qb))<5.*max(length(a),length(b))+.02){Pm=q;ma=qa;mb=qb;}
          else if(yk1>.01){
          #ifdef SHADOWMAP_TYPE_PCF
          // kabartmalı izdüşüm: göz ışını yükseklik haritasında yürütülür, kesekler birbirini örter
          vec2 ad=Vd.xz*N0.y/max(dot(Vd,N0),.30)*.042*yk1/6.;float y=1.,hs=0.,ho=0.,yo=1.;vec2 q0=P+ad*3.,o0=q0;for(int i=0;i<6;i++){hs=OKU(tNrm,q0/2.7,0.,a/2.7,b/2.7).b;if(hs>=y)break;ho=hs;yo=y;o0=q0;y-=1./6.;q0-=ad;}float f0=clamp((yo-ho)/max((yo-ho)+(hs-y),1e-3),0.,1.);Pm=mix(o0,q0,f0);
          #else
          Pm+=Vd.xz*N0.y/max(dot(Vd,N0),.38)*(OKU(tNrm,P/2.7,0.,a/2.7,b/2.7).b-.5)*.036*yk1;
          #endif
          }
          if(yk1>.01){mat2 mr=mat2(.8,.6,-.6,.8);mk=OKU(tNrm,mr*Pm/1.13+.31,0.,mr*ma/1.13,mr*mb/1.13);}}
         add(C,NN,HH,WW,wM,0.,Pm/2.7,ma/2.7,mb/2.7);add(C,NN,HH,WW,wG,1.,P/2.3,a/2.3,b/2.3);
         if(wR>.02){vec2 q=abs(nxz.x)>abs(nxz.y)?vec2(P.y,-vWP.y):vec2(P.x,-vWP.y);if(slope<.3)q=P;vec2 qa=dFdx(q)*.8,qb=dFdy(q)*.8;if(max(length(qa),length(qb))>4.*max(length(a),length(b))+.5){qa=a;qb=b;}add(C,NN,HH,WW,wR,2.,q/6.5,qa/6.5,qb/6.5);}
         add(C,NN,HH,WW,wS,3.,P/1.9,a/1.9,b/1.9);add(C,NN,HH,WW,wF,4.,P/2.5,a/2.5,b/2.5);add(C,NN,HH,WW,wD,5.,Pm/2.9,ma/2.9,mb/2.9);if(wA>.05)add(C,NN,HH,WW,wA,13.,P/4.6,a/4.6,b/4.6);if(wK>.05)add(C,NN,HH,WW,wK,14.,P/3.1,a/3.1,b/3.1);
         C/=WW;NN/=WW;gRg/=WW;{float f=wF*(1.-bp);C*=mix(vec3(1.),mix(vec3(1.5,1.52,1.2),vec3(1.12,1.55,.84),smoothstep(.38,.62,no2.a*.5+no3.g*.3+no.b*.2)),clamp(f,0.,1.));C*=mix(1.,clamp(.3+.7*dot(C,vec3(.333))/.046,.45,2.1),clamp(f,0.,1.));C*=1.+(no3.a-.5)*.5*smoothstep(16.,50.,cd);}C*=.72+mac2*.42;{float fv=smoothstep(15.,90.,cd);
         #ifdef SHADOWMAP_TYPE_PCF
         float n4=texture(tNoi,mat2(.8,.6,-.6,.8)*P*.0317+.17).g;
         #else
         float n4=no3.b;
         #endif
         C*=mix(1.,.5+no3.g*.24+n4*.48+no2.r*.35,fv*.8+.2);C*=mix(vec3(1.),mix(vec3(.92,.80,.655),vec3(.80,.735,.645),uIsl),clamp(wM,0.,1.));C*=mix(vec3(1.),vec3(.70,.67,.62),clamp(wD,0.,1.)*smoothstep(gW+2.6,gW+.6,abs(D.x)));}C*=mix(1.,.8,clamp(wR/max(wR+wG+wF+wM+wS+wD,.01),0.,1.));C*=mix(vec3(1.),mix(vec3(.72,.86,.6),vec3(1.28,1.08,.74),smoothstep(.25,.75,no.b*.65+no2.b*.35)),clamp(wG+wF*.6,0.,1.));C*=mix(1.,mn.a,.75);
         C*=1.-clamp(-dfm*1.6,0.,.45);
         float yuk=mix(NN.b,mk.b,.42*yk1),sd=-(det+dfm)-suL(P,D)-(yuk-.5)*.035;
         float pud=smoothstep(-.012,.016,sd)*nf*(1.-rk),su=max(sd,0.),sah=sit*smoothstep(.645-max(uWet,.5)*.06,.68-max(uWet,.5)*.06,ln+(NN.b-.5)*-.05)*nf;if(sah>pud){pud=sah;su=.02;}
         float under=smoothstep(wl+.12,wl-.05,vWP.y);if(gl||wl>${WL}.5)pud*=1.-under;
         // ıslaklık: yağmur (uIsl) + suya yakınlık + çamurun kendi nemi; çukurda kalır, sırtta kurur
         float cmr=clamp(max(wM,on*.6*(1.-max(max(wA,wK),bKy*.8))),0.,1.),yakin=smoothstep(-.20,-.01,sd),cuk=clamp(.5+(.5-yuk)*1.9+(no3.b-.5)*.5,0.,1.);
         float isl=clamp(max(yakin,max(cmr*mud*(.30+.55*cuk),uIsl*(.42+.75*cuk))),0.,1.);
         // su filmi: ıslaklık arttıkça çukurlardan taşar; dik yüzden akar
         float egm=smoothstep(.72,.93,N0.y),film=cmr*smoothstep(1.13-isl*.60,1.33-isl*.48,cuk+yakin*.20+(mk.b-.5)*-.5*yk1)*(.12+.88*egm)*smoothstep(.25,.7,isl)*nf;
         C*=mix(vec3(1.),vec3(1.10,1.07,1.02),(1.-isl)*cmr*.8);C*=1.-mix(.42,.50,cmr)*isl;C*=mix(1.,.66+.68*yuk,cmr*(.35+.65*yk1));{/* gerçek çamur koyu ve az doygun: parlak benekler bastırılır */float lu=dot(C,vec3(.3,.55,.15));lu=lu/(1.+max(lu-.030,0.)*13.);C=mix(C,lu*mix(vec3(1.26,.96,.70),vec3(1.20,.97,.75),isl),cmr*.85);}
         // bulanık su: ışık derinlikte soğrulur, asılı çamur kahverengi saçar; sığ yerde dip görünür
         if(pud>.002){float yol=su*(1.+1./max(Vd.y,.22));vec3 T=exp(-yol*vec3(7.5,10.5,17.)),bul=mix(vec3(.150,.104,.064),vec3(.088,.060,.037),smoothstep(.05,.34,su))*(.84+.32*texture2D(tNoi,P*.19+uTime*.004).g);C=mix(C,mix(bul,C*.72,T),pud);}
         C*=1.-under*.45;gPud=pud;gFl=film+cmr*isl*.35;
         // pürüzlülük: kuru çamur mat, nemli toprak yarı mat, film ayna gibi
         float nem=mix(clamp(.62+gRg*.42,.62,1.),.40+.24*yuk,smoothstep(.12,.75,isl));gR=mix(clamp(gRg*1.12+.06,.3,1.),nem,max(cmr,uIsl*.75));gR=mix(gR,.24+.16*yuk,film);gR=mix(gR,.07,pud);gRef=clamp(max(pud,film*.40),0.,1.);
         vec2 tn=(NN.rg*2.-1.)*(1.-pud)*mix(1.25,.85,clamp(wM,0.,1.));tn+=(mk.rg*2.-1.)*yk1*1.1*(1.-pud);tn*=1.-film*.72;/* uzakta ince doku ışıkta tel tel parlamasın */tn*=1.-.45*cmr*smoothstep(4.,15.,cd);gR=mix(gR,max(gR,.52),cmr*smoothstep(5.,18.,cd)*(1.-egm)*(1.-pud));tn+=(no3.rb-.5)*vec2(1.6)*smoothstep(20.,120.,cd)*(1.-pud);
         if(pud>.02||film>.2){vec3 e3=suEg(P,cd,0.);tn+=e3.xy*max(pud,film*.35);C=mix(C,vec3(.20,.145,.095),clamp(e3.z*1.6-.12,0.,.55)*pud);
          if(uDal.w<.01&&pud>.1&&cd<30.)for(int i=0;i<8;i++){float er=uEz[i].z,l=distance(P,uEz[i].xy);if(er>1.&&l<7.&&uEz[i].w>.02)tn+=(P-uEz[i].xy)/(l+.01)*(sin(l*7.5-uTime*13.)+.5*sin(l*13.-uTime*19.))*smoothstep(7.,1.2,l)*uEz[i].w*pud*.13;}}
         /* kar: düz yerde birikir, teker izinde ve su birikintisinde açılır */float ks=0.;if(uKar>.01){float iz=clamp(tr,0.,1.),nk=no3.r*.35+no2.b*.3+NN.b*.35;ks=smoothstep(.98-uKar*.95,1.22-uKar*.78,nk*.8+N0.y*.42)*(1.-smoothstep(.12,.42,slope))*(1.-iz*.92)*(1.-on*mix(.85,.55,uKar))*(1.-under)*(1.-pud*.7*(1.-uKar*.6));C=mix(C,vec3(.70,.745,.81)*(.86+.2*no3.g),ks);gR=mix(gR,.62,ks);gRef*=1.-ks;tn*=1.-ks*.7;
          /* çıplak buz: karlı bölgede yolun donmuş yerleri (tutunma hesabındaki buzY ile aynı) */{float bz=smoothstep(.25,.6,sin(P.x*.13+sin(P.y*.11)*2.)*sin(P.y*.12+sin(P.x*.09)*2.))*smoothstep(.12,.62,gT.x)*on*(1.-under);C=mix(C,mix(vec3(.20,.26,.31),vec3(.46,.53,.60),no3.r*.6+no2.b*.4),bz*.82);gR=mix(gR,.11,bz*.9);gRef=max(gRef,bz*.55);tn*=1.-bz*.6;}}
         gN=normalize(mix(N0,vec3(0.,1.,0.),max(pud,film*.25))+vec3(tn.x,0.,tn.y)*mix(1.,.55,smoothstep(20.,200.,cd)));diffuseColor.rgb=C;`)
       .replace('#include <roughnessmap_fragment>','float roughnessFactor=gR;').replace('#include <lights_fragment_end>',`#include <lights_fragment_end>
/* ormanda yatık bakışta su göğü değil karşı ağaçları yansıtır */{float ye=normalize(uCamP-vWP).y,or=smoothstep(.25,.6,texture2D(tMN,((vWP.xz+${WS/2}.)/${NC}.+.5)/${NN}.).b)*(1.-smoothstep(.16,.62,ye));reflectedLight.indirectSpecular*=mix(vec3(1.),vec3(.40,.43,.40),or)*(1.-gPud)*(.80+.40*gFl);/* suyun yansımasını ekran uzayı geçişi verir */}
// stop lambasının kızıllığı: ıslak zeminde uzayan parıltı
if(uStd.w>.01){vec3 V=normalize(uCamP-vWP);for(int i=0;i<2;i++){vec3 L=uStp[i]-vWP;float d2=dot(L,L);if(d2>90.)continue;vec3 l=L*inversesqrt(d2+1e-4);float ar=smoothstep(-.25,.55,dot(-l,uStd.xyz)),nl=max(dot(gN,l),0.),a=max(gR*gR,.07);vec3 h=normalize(l+V);float nh=max(dot(gN,h),0.),q=nh*nh*(a*a-1.)+1.,gD=a*a/(3.1416*q*q),F=.03+.97*pow(1.-max(dot(h,V),0.),5.);vec3 k=vec3(1.,.035,.012)*uStd.w*ar/(.25+d2);reflectedLight.directDiffuse+=k*nl*min(diffuseColor.rgb,vec3(.22))*.5;reflectedLight.directSpecular+=k*min(gD*F*nl,2.5)*(1.-gPud*.75)*1.05;}}`).replace('#include <normal_fragment_maps>','normal=normalize((viewMatrix*vec4(gN,0.)).xyz);')};
    this.mesh=new THREE.Mesh(g,m);this.mesh.frustumCulled=false;this.mesh.receiveShadow=true;this.mesh.renderOrder=2;scene.add(this.mesh);this.geo=g;
    // düğüm yükseklik sınırları
    this.mm=[];let n=WS/8,H=W.H,a=new Float32Array(n*n*2);for(let j=0;j<n;j++)for(let i=0;i<n;i++){let lo=1e9,hi=-1e9;const x0=i*8/HC|0,x1=Math.min(HN-1,Math.ceil((i+1)*8/HC)),y0=j*8/HC|0,y1=Math.min(HN-1,Math.ceil((j+1)*8/HC));for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++){const h=H[y*HN+x];if(h<lo)lo=h;if(h>hi)hi=h}a[(j*n+i)*2]=lo-1.4;a[(j*n+i)*2+1]=hi+1}this.mm.push([n,a]);
    while(n>WS/1024){const m2=n/2,b=new Float32Array(m2*m2*2);for(let j=0;j<m2;j++)for(let i=0;i<m2;i++){let lo=1e9,hi=-1e9;for(const[x,y]of[[0,0],[1,0],[0,1],[1,1]]){const q=((j*2+y)*n+i*2+x)*2;lo=Math.min(lo,a[q]);hi=Math.max(hi,a[q+1])}b[(j*m2+i)*2]=lo;b[(j*m2+i)*2+1]=hi}a=b;n=m2;this.mm.push([n,a])}
    this.fr=new THREE.Frustum();this.bx=new THREE.Box3()},
  uCH:{value:10},
  update(cam){const A=this.inst.array;let n=0;const cx=cam.position.x,cz=cam.position.z,ch=Math.max(1,cam.position.y-macroH(cx,cz));this.uCH.value=ch;GU.uCamP.value.copy(cam.position);
    this.fr.setFromProjectionMatrix(_m1.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse));const bx=this.bx,L=this.leaf;
    const rec=(x,z,s)=>{const q=Math.max(0,Math.log2(s/8)),[N,a]=this.mm[q],c=WS/N,i=clamp((x+WS/2)/c|0,0,N-1),j=clamp((z+WS/2)/c|0,0,N-1),k=(j*N+i)*2;bx.min.set(x,a[k],z);bx.max.set(x+s,a[k+1],z+s);if(!this.fr.intersectsBox(bx))return;
      const dx=Math.max(x-cx,0,cx-x-s),dz=Math.max(z-cz,0,cz-z-s),r=this.rad(s/2),R0=this.rad(s);
      if(s<=L||dx*dx+dz*dz+ch*ch>r*r){if(n<this.cap){A[n*4]=x;A[n*4+1]=z;A[n*4+2]=s;A[n*4+3]=R0;n++}return}
      const h=s/2;rec(x,z,h);rec(x+h,z,h);rec(x,z+h,h);rec(x+h,z+h,h)};
    for(let i=0;i<WS;i+=1024)for(let j=0;j<WS;j+=1024)rec(-WS/2+i,-WS/2+j,1024);
    if(W.gol.length){const L=W.gol,d=g=>(g.x-cx)**2+(g.z-cz)**2,u=GU.uGol.value;if((this.gt=(this.gt||0)+1)%30==1)L.sort((a,b)=>d(a)-d(b)).slice(0,4).forEach((g,i)=>u[i].set(g.x,g.z,g.r+5,g.y))}
    this.geo.instanceCount=n;this.inst.needsUpdate=true;this.n=n}
};
// --- Su
function makeWater(scene){const g=new THREE.PlaneGeometry(WS,460,1,1);g.rotateX(-PI/2);const m=new THREE.MeshStandardMaterial({color:'#2c3a34',roughness:.06,metalness:0,transparent:true,blending:THREE.CustomBlending,blendSrc:THREE.SrcAlphaFactor,blendDst:THREE.OneMinusSrcAlphaFactor,blendSrcAlpha:THREE.ZeroFactor,blendDstAlpha:THREE.ZeroFactor});
  m.onBeforeCompile=s=>{Object.assign(s.uniforms,Dalga.U(),pick('tH','tDat','tDt2','tBl','uBat','tDef','uDefC','uWet','uTime','tNrm','uRain','tNoi','uCamP'));
    s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vWP;').replace('#include <begin_vertex>','#include <begin_vertex>\nvWP=(modelMatrix*vec4(position,1.)).xyz;');
    s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>\n${WGL}varying vec3 vWP;uniform float uTime,uRain;uniform vec3 uCamP;uniform sampler2D tNoi;uniform highp sampler2DArray tNrm;${SUG}`)
     .replace('#include <map_fragment>',`float dp=vWP.y-mH(vWP.xz);if(dp<-.6)discard;float yl=textureLod(tBl,((vWP.xz+${WS/2}.)/${BC}.+.5)/${BN}.,0.).w,ak=1.-smoothstep(.25,.6,abs(vWP.y-yl)),fo=smoothstep(.20,.02,dp),yol=dp*(1.+1./max(normalize(uCamP-vWP).y,.2));
       // akarsu yeşile çalar, yolu basan su çamur taşır; saydamlık ışığın su içinde aldığı yola bağlı
       vec3 sg=mix(vec3(.105,.095,.060),vec3(.036,.052,.043),smoothstep(.15,1.6,dp)),cm=mix(vec3(.150,.104,.064),vec3(.088,.060,.037),smoothstep(.05,.4,dp))*(.84+.32*texture2D(tNoi,vWP.xz*.19+uTime*.004).g);diffuseColor.rgb=mix(cm,sg,ak);diffuseColor.a=clamp(1.-exp(-yol*mix(6.5,2.1,ak)),0.,.985);`)
     .replace('#include <lights_fragment_end>','#include <lights_fragment_end>\nreflectedLight.indirectSpecular*=0.;')
     .replace('#include <normal_fragment_maps>',`vec2 q=vWP.xz;vec3 e3=suEg(q,distance(vWP,uCamP),ak);normal=normalize((viewMatrix*vec4(e3.x,1.,e3.y,0.)).xyz);
       float kp=fo*smoothstep(.45,.7,texture(tNrm,vec3(q*.35+vec2(uTime*.12*ak,0.),0.)).b)*mix(.35,1.,ak)+clamp(e3.z*1.6-.12,0.,.5);diffuseColor.rgb=mix(diffuseColor.rgb,mix(vec3(.30,.24,.17),vec3(.58),ak),clamp(kp*.6,0.,1.));`)};
  const w=new THREE.Mesh(g,m);w.position.set(0,WL,40);w.receiveShadow=true;scene.add(w);Dunya.sular(scene,m);
  // yolu basan sular: tek ağda bütün gölcükler
  if(W.gol.length){const G=W.gol.map(g=>new THREE.CircleGeometry(g.r+4,20).rotateX(-PI/2).translate(g.x,g.y,g.z)),k=new THREE.Mesh(THREE.mergeGeometries(G),m);k.frustumCulled=false;k.receiveShadow=true;scene.add(k)}return w}
// --- Bitki örtüsü
const Col={cells:new Map(),add(c){const k=(x,z)=>x*4096+z,r=c.r||Math.hypot(c.hw,c.hl);for(let i=Math.floor((c.x-r)/16);i<=Math.floor((c.x+r)/16);i++)for(let j=Math.floor((c.z-r)/16);j<=Math.floor((c.z+r)/16);j++){const q=k(i,j);if(!this.cells.has(q))this.cells.set(q,[]);this.cells.get(q).push(c)}return c},
  near(x,z,r,out){out.length=0;/* bozuk konum gelirse arama sonsuza gitmesin */if(!(Math.abs(x)<2e4&&Math.abs(z)<2e4))return out;r=Math.min(r,64);for(let i=Math.floor((x-r)/16);i<=Math.floor((x+r)/16);i++)for(let j=Math.floor((z-r)/16);j<=Math.floor((z+r)/16);j++){const a=this.cells.get(i*4096+j);if(a)for(const c of a)if(!out.includes(c))out.push(c)}return out}};
const Forest={list:[],near:{},far:{},lx:1e9,lz:1e9,NR:105,kat:1,N:['cam0','cam1','mese','cali','cam2'],SC:[1.12,1.45,1.75,.8,1.55],
  // ağaçlar 128 m'lik bölgelerde tutulur: çarpışma kutuları ve çizim yalnız yakın bölgelerden
  // bölge ilk gerektiğinde sabit tohumla kurulur; uzaktakiler bellekten atılır
  B:new Map(),
  al(I,J){const k=I*4096+J;let b=this.B.get(k);if(b)return b;b={x:(I+.5)*128,z:(J+.5)*128,I,J,a:[],k:[],col:false};this.B.set(k,b);const E=WS/2-48,N=W.N,r=rng((I+512)*2053+(J+512)*7+77),x0=I*128,z0=J*128;if(Math.abs(b.x)>E+64||Math.abs(b.z)>E+64)return b;
    const S=Object.values(SITES).filter(s=>Math.abs(b.x-s.x)<s.r+80&&Math.abs(b.z-s.z)<s.r+80);
    for(let j=0;j<16;j++)for(let i=0;i<16;i++){const X=x0+(i+r()*.86)*8,Z=z0+(j+r()*.86)*8,a=r(),v=r(),c=r();if(Math.abs(X)>E||Math.abs(Z)>E)continue;const q=(((Z+WS/2)/NC|0)*NN+((X+WS/2)/NC|0))*4,f=N[q+2]/255,uz=W.yolDist(X,Z)>330?.62:1;const ck=a>(.07+f*.62)*uz;if(ck&&(uz<1||a>.80))continue;const nx=N[q]/127.5-1,nz=N[q+1]/127.5-1,sl=nx*nx+nz*nz;if(sl>.34)continue;const D=dataAt(X,Z);if(Math.abs(D[0])<D[4]+3.4||D[3]>.02)continue;/* yol boyunca küme küme çalı */if(ck&&(Math.abs(D[0])>24||pn(X*.045+31,Z*.045)<.02+Math.abs(D[0])*.006))continue;const h=macroH(X,Z);if(h<WL+1.6||h>262||h<suB(X,Z)+.7)continue;
      if(S.some(s=>Math.hypot(X-s.x,Z-s.z)<s.r+4))continue;
      const ty=ck?3:f<.3?(v<.45?2:v<.8?3:1):v<.58?0:v<.9?1:v<.95?2:3;const t5=ty==1&&a*97%1<.5?4:ty,s=(ty==3?.8+c*.7:.72+c*.65)*this.SC[t5];b.a.push({x:X,z:Z,y:h+detailH(X,Z,D)-.15,t:t5,s,r:v*37%TAU})}
    const dik=(X,Z)=>{const q=(((Z+WS/2)/NC|0)*NN+((X+WS/2)/NC|0))*4,a=N[q]/127.5-1,c=N[q+1]/127.5-1;return a*a+c*c>.36};for(let i=0;i<5;i++){const X=x0+r()*128,Z=z0+r()*128,s=.35+r()**3*2.6,rr=r()*TAU,D=dataAt(X,Z);if(dik(X,Z)||Math.abs(X)>E||Math.abs(Z)>E||Math.abs(D[0])<D[4]+2.3+s*1.4||D[3]>.02)continue;const h=macroH(X,Z);b.k.push({x:X,z:Z,y:h+detailH(X,Z,D)-.12*s,t:(I*3+J+i&1023)%3,s,r:rr})}{const D=dataAt(b.x,b.z),n=D[6]>.1?D[6]*24|0:0;for(let i=0;i<n;i++){const X=x0+r()*128,Z=z0+r()*128,s=.5+r()**2.2*3.4,rr=r()*TAU,D=dataAt(X,Z);if(dik(X,Z)||Math.abs(X)>E||Math.abs(Z)>E||Math.abs(D[0])<D[4]+2.6+s*1.5||D[3]>.02||W.bridges.some(k=>Math.hypot(X-k.x,Z-k.z)<34))continue;b.k.push({x:X,z:Z,y:macroH(X,Z)+detailH(X,Z,D)-.2*s,t:i%3,s,r:rr})}}Taban.bolge(b,S);if(Dunya.sel&&Math.hypot(b.x-Dunya.sel.x,b.z-Dunya.sel.z)<140)for(const n in b)if(Array.isArray(b[n]))b[n]=b[n].filter(o=>!(o&&Math.hypot(o.x-Dunya.sel.x,o.z-Dunya.sel.z)<13));/* baraj gövdesinin üstünde bitki ve kaya olmaz */if(Math.abs(b.x-BARAJ.x)<240&&Math.abs(b.z-BARAJ.z)<110)for(const n in b)if(Array.isArray(b[n]))b[n]=b[n].filter(o=>!(o&&Math.abs(o.x-BARAJ.x)<BARAJ.hl+16&&Math.abs(o.z-BARAJ.z)<10));return b},
  place(){},
  carp(x,z){for(let i=-1;i<2;i++)for(let j=-1;j<2;j++){const b=this.al(Math.floor(x/128)+i,Math.floor(z/128)+j);if(b.col)continue;b.col=true;Taban.carp(b);for(const o of b.a)if(o.t!=3&&o.s>.62)Col.add({x:o.x,z:o.z,r:o.t==2?.17*o.s:.16*o.s,tree:1});for(const o of b.k)if(o.s>.55)Col.add({x:o.x,z:o.z,r:o.s*.95,rock:1})}},
  init(scene,r,P,K){const names=this.N,cap=(this.cap=[620,460,320,360,420]).map(q=>q*3),F=16000,A=this.tex,uber=uberMat({stat:1});
    const patch=(m,far,gv=0)=>{m.defines={...m.defines,SSS_YAPRAK:far?'.22':'.34',GV:gv.toFixed(2)};m.onBeforeCompile=s=>{Object.assign(s.uniforms,pick('uTime','uWet','uKh','uRuz','tBl'));
      s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nuniform float uTime,uRuz,uKh;uniform highp sampler2D tBl;varying float vTn,vAo,vYl,vNy;varying float uKar;').replace('#include <begin_vertex>',`#include <begin_vertex>
vYl=position.y;        float wp=instanceMatrix[3].x*.13+instanceMatrix[3].z*.17;vAo=mix(.42,1.12,clamp(length(normal.xz)*.45+position.y*.045,0.,1.));vTn=fract(sin(dot(instanceMatrix[3].xz,vec2(12.98,78.23)))*43758.5);${far?'':'float gu=uRuz*(.45+1.1*smoothstep(-.1,1.,sin(uTime*.42-dot(instanceMatrix[3].xz,vec2(.021,.013)))));transformed+=vec3(sin(uTime*1.1+wp)+gu*.9,0.,cos(uTime*.9+wp*1.3)+gu*.5)*position.y*position.y*(.0006+.0016*gu)+vec3(sin(uTime*3.1+position.y*2.+position.x*3.+wp))*(.012+.03*gu)*smoothstep(1.,3.,position.y)*vec3(1.,.5,1.);'}vNy=normal.y;uKar=max(uKh,smoothstep(.12,.62,textureLod(tBl,((instanceMatrix[3].xz+${WS/2}.)/${BC}.+.5)/${BN}.,0.).x));`);
      s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying float vTn,vAo,vYl,vNy,uKar;uniform float uWet;').replace('#include <map_fragment>',`#include <map_fragment>
        {vec3 fn=normalize(cross(dFdx(vViewPosition),dFdy(vViewPosition)));float ed=abs(dot(normalize(vViewPosition),fn));${far?'':'diffuseColor.a*=smoothstep(1.2,4.2,length(vViewPosition)+fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584))))*1.6-.8);'}diffuseColor.a*=smoothstep(${far?'.02,.2':'.03,.24'},ed);
        float gr=smoothstep(.0,.06,diffuseColor.g-diffuseColor.r*.92);if(vYl<GV&&gr<.3)diffuseColor.a=0.;/* gövdesi ayrı silindir: karttaki kopya gövde ve kök gizlenir */diffuseColor.rgb*=mix(vec3(1.),mix(vec3(.44,.58,.46),vec3(.8,.78,.52),vTn)*${far?'.8':'1.'},gr)*(1.-uWet*.25)*vAo;if(uKar>.02)diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.72,.76,.82),uKar*.62*smoothstep(.05,.7,vNy+diffuseColor.g*1.6-.1));}`)
       .replace('#include <normal_fragment_begin>','#include <normal_fragment_begin>\nnormal=normalize(vNormal);')};return m};
    this.kinds=names.map((n,i)=>{const k=K.k[n],h=k.h,R=k.R,p=[],u=[],nn=[],ix=[],q=(a,b,c,d,uv)=>{const o=p.length/3;for(const[v,t]of[[a,uv[0]],[b,uv[1]],[c,uv[2]],[d,uv[3]]]){p.push(...v);u.push(...t);const l=V3(v[0]/R*.9,(v[1]/h-.45)*1.1+.35,v[2]/R*.9).normalize();nn.push(l.x,l.y,l.z)}ix.push(o,o+1,o+2,o,o+2,o+3)};
      for(let c=0;c<4;c++){const t=c*PI/4,x=Math.cos(t)*R,z=-Math.sin(t)*R,S=4;for(let j=0;j<S;j++)for(let e=0;e<2;e++){const y0=h*j/S,y1=h*(j+1)/S,a=e-1,b=e,v0=.75*(1-j/S),v1=.75*(1-(j+1)/S),u0=(c+e*.5)/4,u1=(c+e*.5+.5)/4;q([x*a,y0,z*a],[x*b,y0,z*b],[x*b,y1,z*b],[x*a,y1,z*a],[[u0,v0],[u1,v0],[u1,v1],[u0,v1]])}}
      k.z.forEach((y,c)=>{const d=R*.16;for(const[a,b]of[[-1,-1],[0,-1],[-1,0],[0,0]]){const V=(x,z)=>[x*R,y+d*(1-Math.hypot(x,z)),z*R],T=(x,z)=>[(c+(x+1)/2)/4,.75+(z+1)/8];q(V(a,b+1),V(a+1,b+1),V(a+1,b),V(a,b),[T(a,b+1),T(a+1,b+1),T(a+1,b),T(a,b)])}});
      const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(nn,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(u,2));g.setIndex(ix);
      const B=new THREE.InstancedMesh(g,patch(new THREE.MeshStandardMaterial({map:A.near[i],alphaTest:.45,side:THREE.DoubleSide,roughness:.78}),0,i==2||i==3?0:k.z[0]*(i==0?1:.8)),cap[i]);B.castShadow=B.receiveShadow=true;let T=null;
      const tr=[.19,.085,0,0,.08][i];if(tr){const H=h*[.62,.8,0,0,.8][i],c=new THREE.CylinderGeometry(tr*.28,tr,H,9,3,true).translate(0,H/2,0),N=c.attributes.position.count,col=new Float32Array(N*3),rm=new Float32Array(N*2),lf=new Float32Array(N*2);for(let e=0;e<N;e++){const d=.62+.3*c.attributes.position.getY(e)/H;col.set([.36*d,.27*d,.2*d],e*3);rm[e*2]=.95;lf[e*2]=12/16}c.setAttribute('color',new THREE.BufferAttribute(col,3));c.setAttribute('uv',new THREE.BufferAttribute(rm,2));c.setAttribute('uv1',new THREE.BufferAttribute(lf,2));T=new THREE.InstancedMesh(c,uber,cap[i]);T.receiveShadow=true;T.castShadow=true;T.instanceMatrix=B.instanceMatrix}
      const w=k.uw/2,uu=i<4?i:4,col=[0,1,3,4,2][i],q0=new THREE.PlaneGeometry(w*2,h);q0.translate(0,h/2,0);const uv=q0.attributes.uv;for(let e=0;e<uv.count;e++)uv.setXY(e,(col+.004+uv.getX(e)*.992)/5,1-uv.getY(e));const gf=THREE.mergeGeometries([q0,q0.clone().rotateY(PI/2)]),pn=gf.attributes.normal,pp=gf.attributes.position;for(let e=0;e<pn.count;e++){const l=V3(pp.getX(e)/R*.9,(pp.getY(e)/h-.45)*1.1+.35,pp.getZ(e)/R*.9).normalize();pn.setXYZ(e,l.x,l.y,l.z)}
      const C=new THREE.InstancedMesh(gf,patch(new THREE.MeshStandardMaterial({map:A.far,alphaTest:.4,side:THREE.DoubleSide,roughness:.85}),1),F);for(const m of[B,C,T])if(m){m.frustumCulled=false;m.count=0;m.renderOrder=m==C?3:1;scene.add(m)}return{A:B,B:T,C}});
    // taranmış kayalar: yakın ve uzak LOD
    const rm=G.T.kaya0.material;rm.roughness=1;rm.defines={...rm.defines};rm.onBeforeCompile=s=>{Object.assign(s.uniforms,pick('uWet','uKar','tNoi'));s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying float vNy;varying vec3 vYp;').replace('#include <begin_vertex>','#include <begin_vertex>\nvNy=normal.y;vYp=position;\n#ifdef USE_INSTANCING\nvYp=(instanceMatrix*vec4(position,1.)).xyz;\n#endif');s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nuniform float uWet;varying float vNy;varying vec3 vYp;uniform sampler2D tNoi;'+YOS+KARG).replace('#include <map_fragment>','#include <map_fragment>\n{vec3 kc=mix(vec3(dot(diffuseColor.rgb,vec3(.33))),diffuseColor.rgb,.75)*(1.-uWet*.35);float yn=texture2D(tNoi,vYp.xz*2.7).r;kc=mix(kc,mix(vec3(.034,.054,.014),vec3(.12,.15,.034),yn)*(.6+dot(kc,vec3(.33))*2.),yosun(vYp,vNy,.9));diffuseColor.rgb=karla(kc,vNy,.55);}').replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nroughnessFactor=mix(roughnessFactor,.35,uWet*.7);')};
    this.rm=rm;this.rk=[];for(let i=0;i<6;i++){const m=new THREE.InstancedMesh(G.T['kaya'+i%3+(i>2?'_uzak':'')].geometry,rm,600);m.castShadow=i<3;m.receiveShadow=true;m.frustumCulled=false;scene.add(m);m.count=0;this.rk.push(m)}},
  // yakın ağaç ve kayalar görüş konisine göre elenir; 48 m içindekiler gölge için hep kalır
  update(cam){const e=cam.matrixWorld.elements,x=e[12],z=e[14];if(this.Q?.length){const q=this.Q.pop();this.al(q[0],q[1]);if(!this.Q.length)this.lx=1e9}if(Math.hypot(x-this.lx,z-this.lz)>300&&this.lx<1e8)this.ilk=false;const l=Math.hypot(e[8],e[10])||1,fx=-e[8]/l,fz=-e[10]/l,mv=Math.hypot(x-this.lx,z-this.lz)>=9;if(!mv&&fx*this.fx+fz*this.fz>.978)return;this.fx=fx;this.fz=fz;
    const M=o=>{if(!o.m){o.m=new Float32Array(16);_m1.compose(_v1.set(o.x,o.y,o.z),_q1.setFromAxisAngle(_v2.set(0,1,0),o.r),_v3.setScalar(o.s)).toArray(o.m)}return o.m};
    const c=Math.cos(Math.min(PI,Math.atan(Math.tan(cam.fov*PI/360)*cam.aspect)+.42)),see=(o,d)=>cam.tum||d<2304||(o.x-x)*fx+(o.z-z)*fz>c*Math.sqrt(d)-12;
    const n=[0,0,0,0,0],m=[0,0,0,0,0],R=this.NR*this.NR;if(mv){this.lx=x;this.lz=z}const X=this.lx,Z=this.lz;if(mv){const L=[],Q=[],I=Math.floor(X/128),J=Math.floor(Z/128);for(let i=-9;i<=9;i++)for(let j=-9;j<=9;j++)if(((I+i+.5)*128-X)**2+((J+j+.5)*128-Z)**2<1.32e6){/* uzak bölgeler sıraya girer, kare başına bir tane hazırlanır: sürerken takılma olmaz */const h=this.B.has((I+i)*4096+J+j);if(!h&&this.ilk&&i*i+j*j>16)Q.push([I+i,J+j,i*i+j*j]);else L.push(this.al(I+i,J+j))}Q.sort((a,b)=>b[2]-a[2]);this.Q=Q;this.ilk=true;this.L=L;if(this.B.size>900)for(const[k,b]of this.B)if(!b.col&&(b.x-X)**2+(b.z-Z)**2>3e6)this.B.delete(k)}const L=this.L,Y=L.filter(b=>(b.x-X)**2+(b.z-Z)**2<4.9e5);const near=(this.NR+92)**2;for(const b of L){if(!mv&&(b.x-X)**2+(b.z-Z)**2>near)continue;for(const o of b.a){const d=(o.x-X)**2+(o.z-Z)**2,k=this.kinds[o.t];
      if(d<R&&n[o.t]<this.cap[o.t]*this.kat){if(see(o,d))k.A.instanceMatrix.array.set(M(o),n[o.t]++*16)}else if(mv&&(o.t!=3||d<9e4)&&m[o.t]<16000&&d<1.1e6)k.C.instanceMatrix.array.set(M(o),m[o.t]++*16)}}
    this.kinds.forEach((k,i)=>{k.A.count=n[i];if(k.B)k.B.count=n[i];if(mv){k.C.count=m[i];k.C.instanceMatrix.needsUpdate=true}k.A.instanceMatrix.needsUpdate=true});
    const w=[0,0,0,0,0,0];for(const b of Y)for(const o of b.k){const d=(o.x-X)**2+(o.z-Z)**2,t=o.t+(d>(26+22*o.s)**2?3:0);if(d<(70+150*o.s)**2&&w[t]<600&&see(o,d))this.rk[t].instanceMatrix.array.set(M(o),w[t]++*16)}this.rk.forEach((q,i)=>{q.count=w[i];q.instanceMatrix.needsUpdate=true});Taban.ciz(Y,X,Z,see)}
};
// çim ve taş: konum/displacement tamamen GPU'da, kamera çevresinde sarılır
// araç ve adam geçerken bitki yana yatar, geçince doğrulur
const EZ=`for(int i=0;i<8;i++){vec2 y=wp-uEz[i].xy;float l=length(y),r=uEz[i].z;if(r>0.&&l<r*1.7){float w=1.-smoothstep(r*.7,r*1.7,l);q.xz+=normalize(y+.001)*w*min(q.y,1.)*.85+sin(uTime*21.+wp.x*5.+wp.y*3.)*w*q.y*q.y*.10*uEz[i].w;q.y*=1.-.78*w;q.xz*=1.-.45*w;}}`;
function scatter(scene,geo,mat,n,S,kind){const g=new THREE.InstancedBufferGeometry();g.index=geo.index;for(const k of['position','normal','color','uv'])if(geo.attributes[k])g.setAttribute(k,geo.attributes[k]);const r=rng(n),a=new Float32Array(n*4);for(let i=0;i<n*4;i++)a[i]=r();const uS={value:S};g.setAttribute('rn',new THREE.InstancedBufferAttribute(a,4));g.instanceCount=n;
  mat.onBeforeCompile=s=>{Object.assign(s.uniforms,pick('tH','tDat','tDt2','tBl','uBat','tMN','tNoi','tDef','uDefC','uWet','uCamP','uTime','uYer','uEz','uRuz','uKar'),{uS});
    s.vertexShader=s.vertexShader.replace('#include <common>',`#include <common>\n${WGL}uniform vec4 uYer[4],uEz[8];uniform float uS;attribute vec4 rn;uniform vec3 uCamP;uniform float uTime,uRuz,uKar;uniform sampler2D tMN,tNoi;`).replace('#include <begin_vertex>',`vec2 bs=uCamP.xz-uS*.5;vec2 wp=bs+mod(rn.xy*uS-bs,uS);vec4 D=dat(wp);vec4 mn=textureLod(tMN,((wp+${WS/2}.)/${NC}.+.5)/${NN}.,0.);float dd=distance(wp,uCamP.xz);float fd=smoothstep(uS*.49,uS*.36,dd);
      float hh=mH(wp),df=defH(wp);float sl=length(mn.rg*2.-1.);
      ${kind=='cim'?`float k=smoothstep(gW+.35,gW+1.7,abs(D.x)+rn.w)*max(1.-smoothstep(.0,.25,D.w),.75*smoothstep(.62,.7,textureLod(tNoi,wp*.031,0.).b))*(1.-smoothstep(.6,.84,sl))*step(gT.w+.3,hh)*(1.-.94*max(max(-gT.y,0.),gT.y*.6))*(1.-.8*smoothstep(.1,.6,gT.x))*fd*(1.-mn.b*.35)*(1.-smoothstep(.02,.08,-df))*(.35+.95*smoothstep(.3,.62,textureLod(tNoi,wp*.031,0.).b));float an=rn.z*6.283;float c=cos(an),s2=sin(an);vec3 q=position*k*(.62+rn.w*.8)*vec3(1.15,1.1,1.15);vUvO=vec2(floor(fract(rn.z*7.)*2.),floor(fract(rn.w*13.)*2.))*vec2(.5,.5);vGT=vec3(rn.w,rn.z,length(uCamP.xz-wp));q.xz=mat2(c,s2,-s2,c)*q.xz;q.y=q.y*(1.-uKar*.35)-.05*k;{float gu=uRuz*(.4+1.2*smoothstep(-.1,1.,sin(uTime*.9-dot(wp,vec2(.07,.045)))));q.xz+=(vec2(sin(uTime*2.1+wp.x*.4+wp.y*.3),cos(uTime*1.6+wp.y*.5))*(.12+.3*gu)+vec2(.55,.3)*gu)*max(q.y,0.)*q.y;}${EZ}`
      :kind=='ky'?`float ay=abs(D.x)-gW+3.1;vec4 n1=textureLod(tNoi,wp*.0137,0.),n2=textureLod(tNoi,wp*.061+.37,0.);float bt=ay+(n2.r-.5)*3.+(rn.w-.5)*1.4;float orm=mn.b;
        /* bant: banket boyu çiçek ve kısa ot, arkada uzun ot ve ısırgan, ağaç altında eğrelti */float u1=fract(n1.g*5.3+rn.z*.22),sp=bt<6.1?floor(u1*3.):bt<8.6?(u1<.45?3.:u1<.7?7.:u1<.85?4.:6.):(orm>.32?(u1<.6?5.:4.):(u1<.55?3.:u1<.8?6.:floor(rn.x*97.-3.*floor(rn.x*32.333))));
        {/* mor yayla çiçekleri öbek öbek açar; orman altını eğrelti ve seyrek mantar kaplar */vec4 n3=textureLod(tNoi,wp*.0091+.61,0.);float u2=fract(rn.x*53.7),cp=smoothstep(.47,.62,n3.r*.6+n2.g*.4);if(orm<.5&&u2<max(cp,smoothstep(.05,.5,-gT.z)*1.35)*(bt<6.1?.62:.5))sp=fract(rn.z*41.3)<.55?8.:9.;else if(orm>.30&&bt>6.4&&u2<.30+.62*smoothstep(.40,.58,n3.b))sp=fract(rn.w*61.7)<.045?11.:10.;}
        float kum=smoothstep(.36,.53,n2.g*.6+n2.b*.4+.10*smoothstep(9.,5.,ay)),yk=smoothstep(4.0,4.9,bt)*(1.-(sp>7.5?.30:.62)*smoothstep(12.,20.,ay)*(1.-max(-gT.z,0.)));
        float k=yk*step(1.-max(kum,.30*smoothstep(8.6,7.,ay))*1.05,fract(rn.w*31.7))*(1.-smoothstep(.0,.2,D.w))*(1.-smoothstep(.7,.88,sl))*step(gT.w+.2,hh)*(1.-.96*max(max(-gT.y,0.),gT.y*.7))*(1.-.9*smoothstep(.1,.6,gT.x))*fd*(1.-smoothstep(.03,.1,-df));
        float by=sp<2.5?.66:sp<3.5?.95:sp<4.5?1.0:sp<5.5?.95:sp<6.5?1.5:sp<7.5?1.15:sp<8.5?1.12:sp<9.5?.86:sp<10.5?1.30:.85;float an=rn.z*6.283,c=cos(an),s2=sin(an);vec3 q=position*k*by*(.72+rn.w*.5);if(rn.x*7.-floor(rn.x*7.)>.5)q.x=-q.x;q.xz=mat2(c,s2,-s2,c)*q.xz;vUvO=vec2(mod(sp,4.)*.25,floor(sp*.25+.01)/3.);vGT=vec3(rn.w,rn.z,sp);
        {float gu=uRuz*(.4+1.2*smoothstep(-.1,1.,sin(uTime*.9-dot(wp,vec2(.07,.045)))));q.xz+=(vec2(sin(uTime*1.9+wp.x*.4+wp.y*.3),cos(uTime*1.5+wp.y*.5))*(.04+.10*gu)+vec2(.17,.09)*gu)*q.y*q.y;}q.y*=1.-uKar*.2;${EZ}`
      :`float k=max((1.-smoothstep(gW+.8,gW+2.4,abs(D.x))),D.w)*fd*(1.-.8*max(gT.z,0.));float an=rn.z*6.283;float c=cos(an),s2=sin(an);vec3 q=position*k*(.018+rn.w*rn.w*rn.w*rn.w*.13);q.xz=mat2(c,s2,-s2,c)*q.xz;`}
      for(int i=0;i<4;i++){vec2 y=wp-uYer[i].xy;float yc=cos(uYer[i].z),ys=sin(uYer[i].z);if(abs(y.x*yc-y.y*ys)<mix(4.1,9.1,uYer[i].w)&&abs(y.x*ys+y.y*yc)<mix(15.6,10.8,uYer[i].w))q*=0.;}
      vec3 transformed=vec3(wp.x,hh+detH(wp,D)+df,wp.y)+q;`);
    if(kind!='tas'){s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec2 vUvO;varying vec3 vGT;').replace('#include <beginnormal_vertex>','vec3 objectNormal=vec3(0.,1.,0.);');
      s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec2 vUvO;varying vec3 vGT;uniform float uWet,uKar;').replace('#include <map_fragment>',(kind=='ky'?'vec4 gt=texture2D(map,vMapUv+vUvO);float gy=1.-vMapUv.y*3.,ck=vGT.z<2.5||vGT.z>7.5&&vGT.z<9.5?1.:0.;vec3 gr=mix(vec3(.72,.80,.62),vec3(1.02,.96,.78),vGT.x*.55+vGT.y*.45);if(vGT.z>9.5&&vGT.z<10.5)gr*=vec3(1.05,.84,.72);if(ck>.5)gr=mix(gr,vec3(1.),smoothstep(.02,.16,gt.b-gt.g*.8));diffuseColor.rgb*=gt.rgb*gr*(.46+.66*smoothstep(0.,.42,gy))*(1.-uWet*.18)*(1.+.45*ck*smoothstep(.25,.7,gy));diffuseColor.a*=gt.a;':'vec4 gt=texture2D(map,vMapUv+vUvO);diffuseColor.rgb*=gt.rgb*mix(vec3(.42,.52,.33),vec3(.9,.78,.5),vGT.x*.6+vGT.y*.4)*(.72+.50*smoothstep(0.,.5,1.-vMapUv.y*2.))*(1.-uWet*.25);diffuseColor.a*=gt.a;')+'diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.72,.76,.82),uKar*.72*smoothstep(.1,.5,1.-vMapUv.y*'+(kind=='ky'?'3.':'2.')+'+.2));').replace('#include <normal_fragment_begin>','#include <normal_fragment_begin>\nnormal=normalize(vNormal);')}
    else s.fragmentShader=s.fragmentShader.replace('#include <map_fragment>','#include <map_fragment>\ndiffuseColor.rgb=mix(vec3(.20,.17,.14),diffuseColor.rgb*2.1,.55);')};
  mat.customProgramCacheKey=()=>'sc'+kind+S;const m=new THREE.Mesh(g,mat);m.uS=uS;m.renderOrder=1;m.frustumCulled=false;m.receiveShadow=true;scene.add(m);return m}
// yol kenarı bitki kartı: hafif açık üç çapraz yüz; karede 4x3 tür
function bitkiGeo(){const p=[],u=[],ix=[];for(let k=0;k<3;k++){const a=k*PI/3+.2,c=Math.cos(a)*.5,d=Math.sin(a)*.5,o=p.length/3,nx=-d*.36,nz=c*.36,lx=nx+nx*.5,lz=nz+nz*.5,e=.0025;p.push(nx-c,-.03,nz-d,c+nx,-.03,d+nz,c+lx,.95,d+lz,lx-c,.95,lz-d);u.push(e,1/3-e*2,.25-e,1/3-e*2,.25-e,e*2,e,e*2);ix.push(o,o+1,o+2,o,o+2,o+3)}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(p.map((_,i)=>i%3==1?1:0),3));g.setAttribute('uv',new THREE.Float32BufferAttribute(u,2));g.setIndex(ix);return g}
// bu karede bitkileri ezen daireler: x,z,yarıçap,hız
function ezenler(cam){const L=[],p=cam.position,ek=(x,z,r,s)=>{const d=(x-p.x)**2+(z-p.z)**2;if(d<1600)L.push([d,x,z,r,Math.min(1,s*.18)])};if(!G.veh&&!G.yolcu)ek(Me.pos.x,Me.pos.z,.42,Me.hiz||0);for(const v of Vehs){if(Math.abs(v.pos.x-p.x)>45||Math.abs(v.pos.z-p.z)>45)continue;const s=Math.abs(v.speed||0),q=v.type=='dorse'?[-4.2,-1.4,1.6]:v.d.kind=='truck'?[-1.7,1.6]:[0];for(const z of q){v.toW(_v1.set(0,.5,z),_v1);ek(_v1.x,_v1.z,v.d.kind=='truck'||v.type=='dorse'?1.75:v.type=='fork'?.95:1.7,s)}}{const y=Trafik.yur;if(y)ek(y.x,y.z,.5,y.v)}for(const a of Trafik.sah?.A||[]){const o=a.b.o.position;ek(o.x,o.z,.45,0)}L.sort((a,b)=>a[0]-b[0]);GU.uEz.value.forEach((e,i)=>{const o=L[i];o?e.set(o[1],o[2],o[3],o[4]):e.set(0,0,-1,0)})}
function grassGeo(){const p=[],u=[],ix=[];for(let k=0;k<3;k++){const a=k*PI/3,c=Math.cos(a)*.52,d=Math.sin(a)*.52,o=p.length/3,nx=-d*.34,nz=c*.34,lx=nx*1.5,lz=nz*1.5;p.push(nx-c,-.02,nz-d,c+nx,-.02,d+nz,c+lx,.64,d+lz,lx-c,.64,lz-d);u.push(.004,.496,.496,.496,.496,.004,.004,.004);ix.push(o,o+1,o+2,o,o+2,o+3)}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(p.map((_,i)=>i%3==1?1:0),3));g.setAttribute('uv',new THREE.Float32BufferAttribute(u,2));g.setIndex(ix);return g}
// --- Parçacık sistemi: duman, çamur, su, çakıl, toz
const G_YAG=9000;
const Particles={N:1500,i:0,
  init(fx){const N=this.N,g=new THREE.InstancedBufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute([-1,-1,0,1,-1,0,1,1,0,-1,1,0],3));g.setIndex([0,1,2,0,2,3]);
    this.P=new THREE.InstancedBufferAttribute(new Float32Array(N*4),4);this.C=new THREE.InstancedBufferAttribute(new Float32Array(N*4),4);this.R=new THREE.InstancedBufferAttribute(new Float32Array(N*2),2);this.V=new THREE.InstancedBufferAttribute(new Float32Array(N*3),3);for(const a of[this.P,this.C,this.R,this.V])a.setUsage(THREE.DynamicDrawUsage);g.setAttribute('iv',this.V);g.setAttribute('ip',this.P);g.setAttribute('ic',this.C);g.setAttribute('ir',this.R);g.instanceCount=0;
    this.mat=new THREE.ShaderMaterial({transparent:true,depthTest:false,depthWrite:false,blending:THREE.CustomBlending,blendSrc:THREE.SrcAlphaFactor,blendDst:THREE.OneMinusSrcAlphaFactor,uniforms:{tDepth:{value:null},uNF:{value:new THREE.Vector2(.1,3000)},uLit:{value:V3(1,1,1)}},
      vertexShader:`attribute vec4 ip,ic;attribute vec2 ir;attribute vec3 iv;varying vec2 q;varying vec4 c;varying float ty,vz,sd;varying vec4 cp;void main(){q=position.xy;c=ic;ty=ir.y;sd=ir.x;vec4 v=viewMatrix*vec4(ip.xyz,1.);float a=ir.x;if(ty<.5)v.xy+=mat2(cos(a),sin(a),-sin(a),cos(a))*q*ip.w;else{/* savrulan damla ve çamur hız yönünde uzar */vec2 w=(mat3(viewMatrix)*iv).xy;float l=length(w);w=l>.05?w/l:vec2(0.,1.);float u=min(l*.011,ip.w*(ty>1.75?3.2:1.3));if(ty>2.5)v.xy+=(w*q.y*1.3+vec2(w.y,-w.x)*q.x)*ip.w;else v.xy+=w*q.y*(ip.w+u)+vec2(w.y,-w.x)*q.x*ip.w*(ty>1.75?.55:.8);}vz=-v.z;gl_Position=cp=projectionMatrix*v;}`,
      fragmentShader:`varying vec2 q;varying vec4 c;varying float ty,vz,sd;varying vec4 cp;uniform sampler2D tDepth;uniform vec2 uNF;uniform vec3 uLit;float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
       void main(){float z=texture2D(tDepth,cp.xy/cp.w*.5+.5).r*2.-1.,d=2.*uNF.x*uNF.y/(uNF.y+uNF.x-z*(uNF.y-uNF.x));if(vz>d+.02)discard;float r=length(q),a;vec3 col=c.rgb;
        if(ty<.5){float k=n(q*1.8+c.a*7.)*.6+n(q*4.5-c.a*5.)*.4;a=smoothstep(1.,.15,r+(k-.5)*.9)*c.a*clamp((d-vz)*1.4,0.,1.)*clamp(vz-.5,0.,1.);col*=.75+.5*k;}
        else if(ty>2.5){/* savrulan çamur perdesi: uçuş yönünde saçaklanır, ömrü ilerledikçe damlalara parçalanır */vec2 p=vec2(q.x*(5.2+2.2*q.y),q.y*2.1)+sd*9.,o=vec2(.10,-.13);float f=n(p)*.36+n(p*vec2(2.1,2.5)+3.1)*.28+n(p*vec2(4.6,5.6)+7.7)*.21+n(p*vec2(10.,12.)+1.3)*.15,t=.32+.36*(1.-c.a)+.34*r*r;a=smoothstep(t,t+.045,f)*smoothstep(1.,.86,r)*clamp((d-vz)*5.+.25,0.,1.)*clamp(vz-.4,0.,1.);
          float kb=f-(n(p+o)*.36+n((p+o)*vec2(2.1,2.5)+3.1)*.28+n((p+o)*vec2(4.6,5.6)+7.7)*.21+n((p+o)*vec2(10.,12.)+1.3)*.15);/* kalın yeri koyu, üst kenarı ıslak parlar */col*=.70+.45*smoothstep(-.09,.10,kb)-.55*(f-t);col+=.032*smoothstep(.07,.17,kb);a*=.94;}
        else if(ty>1.75){a=smoothstep(1.,.45,r)*c.a*.7;col*=.55+.6*smoothstep(-.6,.7,q.y);}else{float e=r+(n(q*3.+ty*9.)-.5)*.55;a=smoothstep(.85,.68,e)*c.a;col*=.65+.5*(q.y*.5+.5);}
        if(a<.004)discard;gl_FragColor=vec4(col*uLit,a);}`});
    this.mesh=new THREE.Mesh(g,this.mat);this.mesh.frustumCulled=false;this.mesh.renderOrder=2;fx.add(this.mesh);this.g=g;this.L=[];
    // yağmur: her biri ışığı kıran küçük su damlası (üstte gök ters döner, altta parlak kenar); hız izi çok kısa tutulur
    const M=G_YAG,rg=new THREE.InstancedBufferGeometry();rg.setAttribute('position',new THREE.Float32BufferAttribute([-1,-1,0,1,-1,0,1,1,0,-1,1,0],3));rg.setIndex([0,1,2,0,2,3]);const r=rng(9),a=new Float32Array(M*4);for(let i=0;i<M*4;i++)a[i]=r();rg.setAttribute('rn',new THREE.InstancedBufferAttribute(a,4));rg.instanceCount=M;
    this.rain=new THREE.Mesh(rg,new THREE.ShaderMaterial({side:THREE.DoubleSide,transparent:true,depthTest:false,depthWrite:false,blending:THREE.CustomBlending,blendSrc:THREE.OneFactor,blendDst:THREE.OneMinusSrcAlphaFactor,uniforms:{tDepth:this.mat.uniforms.tDepth,uNF:this.mat.uniforms.uNF,uLit:this.mat.uniforms.uLit,uTime:GU.uTime,uR:GU.uRain,uC:GU.uCamP,uKb:this.uKb={value:0}},
      vertexShader:`attribute vec4 rn;uniform float uTime,uKb,uR;uniform vec3 uC;varying vec4 cp;varying vec2 q;varying float vz,a,yk;void main(){float L=rn.w<.34?9.:rn.w<.7?20.:40.;vec3 S=vec3(L,L*.62,L),b=uC-S*.5;vec3 p=rn.xyz*S;float V=7.6+rn.w*2.2;p.y-=uTime*V;p.x+=uTime*1.5;p=b+mod(p-b,S);p.xz+=.03*sin(uTime*vec2(5.,6.3)+rn.xy*40.);
        float D=distance(p,uC),R=mix(.0019,.0038,fract(rn.x*17.))*(L<10.?1.:1.5);R=max(R,D*.00062);vec3 dv=normalize(vec3(-.17,1.,0.)),to=normalize(p-uC),sd=normalize(cross(dv,to)),up=normalize(cross(to,sd));up=abs(dot(up,dv))<.2?up:up*sign(dot(up,dv));float u=(L<10.?30.:L<30.?40.:34.)*(.7+.6*fract(rn.z*7.));yk=u;
        vec3 w=p+up*position.y*R*u+sd*position.x*R;vec4 v=viewMatrix*vec4(w,1.);vz=-v.z;q=position.xy;a=smoothstep(L*.5,L*.3,D)*smoothstep(.45+uKb*1.7,1.1+uKb*1.7,vz)*step(rn.y,.35+.65*uR);gl_Position=cp=projectionMatrix*v;}`,
      fragmentShader:`varying vec4 cp;varying vec2 q;varying float vz,a,yk;uniform sampler2D tDepth;uniform vec2 uNF;uniform vec3 uLit;uniform float uR;void main(){float z=texture2D(tDepth,cp.xy/cp.w*.5+.5).r*2.-1.,d=2.*uNF.x*uNF.y/(uNF.y+uNF.x-z*(uNF.y-uNF.x));if(vz>d)discard;
        vec2 p=q;p.x*=1.+.42*smoothstep(-.2,1.,p.y);float r=length(p),m=(1.-smoothstep(.2,1.,abs(q.x)))*smoothstep(1.,.35,abs(q.y))*a;if(m<.01)discard;
        float k=sqrt(max(0.,1.-r*r));vec3 L=uLit*1.1+.03;float ters=smoothstep(.55,-.75,p.y),ke=smoothstep(.62,.98,r);vec3 c=L*(.95+.35*ters);
        float al=m*.36*min(1.,uR*2.);gl_FragColor=vec4(c*al,al);}`}));this.rain.frustumCulled=false;fx.add(this.rain);
    // yere vuran damla sıçramaları: kamera çevresinde kısa ömürlü taçlar
    const Q=1500,sg=new THREE.InstancedBufferGeometry();sg.setAttribute('position',new THREE.Float32BufferAttribute([-1,0,0,1,0,0,1,1,0,-1,1,0],3));sg.setIndex([0,1,2,0,2,3]);sg.setAttribute('rn',new THREE.InstancedBufferAttribute(a.slice(0,Q*4),4));sg.instanceCount=Q;
    this.sic=new THREE.Mesh(sg,new THREE.ShaderMaterial({transparent:true,depthTest:false,depthWrite:false,uniforms:{...pick('tH','tDat','tDt2','tBl','uBat','tDef','uDefC','uWet','tNoi','uTime'),tDepth:this.mat.uniforms.tDepth,uNF:this.mat.uniforms.uNF,uLit:this.mat.uniforms.uLit,uR:GU.uRain,uC:GU.uCamP},
      vertexShader:WGL+`attribute vec4 rn;uniform float uTime;uniform vec3 uC;varying vec4 cp;varying vec2 q;varying float vz,k;void main(){float t=uTime*(3.6+rn.w*1.4)+rn.z*31.,n=floor(t);k=fract(t);vec2 S=vec2(20.),h=fract(rn.xy*vec2(1.,1.)+vec2(n*.7548777,n*.5698403)),b=uC.xz-S*.5,p=b+mod(h*S-b,S);float r=length(p-uC.xz),y=mH(p)+detH(p,dat(p))+defH(p);vec3 to=normalize(vec3(p.x-uC.x,0.,p.y-uC.z)+1e-4),sd=vec3(-to.z,0.,to.x);float e=.02+.05*k*(.6+rn.w*.8);q=position.xy;vec3 w=vec3(p.x,y+.004,p.y)+sd*position.x*e+vec3(0.,position.y*(.03+.055*k),0.);vec4 v=viewMatrix*vec4(w,1.);vz=-v.z;k=(1.-k)*smoothstep(10.,5.,r)*step(.8,r);gl_Position=cp=projectionMatrix*v;}`,
      fragmentShader:`varying vec4 cp;varying vec2 q;varying float vz,k;uniform sampler2D tDepth;uniform vec2 uNF;uniform vec3 uLit;uniform float uR;void main(){float z=texture2D(tDepth,cp.xy/cp.w*.5+.5).r*2.-1.,d=2.*uNF.x*uNF.y/(uNF.y+uNF.x-z*(uNF.y-uNF.x));if(vz>d+.04)discard;float x=abs(q.x),c=smoothstep(.16,.0,abs(x-(.35+.6*q.y)))*(1.-q.y)+smoothstep(.14,0.,q.y)*smoothstep(1.,.5,x)*.7;gl_FragColor=vec4(uLit*1.05+.03,c*k*.62*uR);}`}));this.sic.frustumCulled=false;fx.add(this.sic)},
  emit(ty,x,y,z,vx,vy,vz,size,life,col,al=1,grow=0,grav=1,drag=0){if(this.L.length>=this.N)this.L.splice(0,8);this.L.push({ty,x,y,z,vx,vy,vz,s:size,l:life,L:life,c:col,a:al,g:grow,gr:grav,d:drag,r:Math.random()*TAU,w:ty>2.5?0:(Math.random()-.5)*(ty?9:.8),gy:null,cb:null});return this.L[this.L.length-1]},
  update(dt,cam){const L=this.L;for(let i=L.length-1;i>=0;i--){const p=L[i];p.l-=dt;if(p.l<=0){L[i]=L[L.length-1];L.pop();continue}p.vy-=9.81*p.gr*dt;const k=Math.exp(-p.d*dt);p.vx*=k;p.vy*=k;p.vz*=k;p.x+=p.vx*dt;p.y+=p.vy*dt;p.z+=p.vz*dt;p.r+=p.w*dt;p.s+=p.g*dt;
      if(p.ty&&p.vy<0){if(p.gy==null)p.gy=macroH(p.x,p.z);if(p.y<p.gy+.03){if(p.cb)p.cb(p);p.l=0}}}
    const c=cam.position;L.forEach(p=>p.q=(p.x-c.x)**2+(p.y-c.y)**2+(p.z-c.z)**2);L.sort((a,b)=>b.q-a.q);const P=this.P.array,C=this.C.array,R=this.R.array;L.forEach((p,i)=>{P[i*4]=p.x;P[i*4+1]=p.y;P[i*4+2]=p.z;P[i*4+3]=p.s;C[i*4]=p.c[0];C[i*4+1]=p.c[1];C[i*4+2]=p.c[2];C[i*4+3]=p.ty>2.5?p.a*Math.min(1,p.l/p.L*1.35):p.ty?p.a:p.a*Math.min(1,p.l/p.L*1.6)*Math.min(1,(p.L-p.l)*6+.15);R[i*2]=p.r;R[i*2+1]=p.ty;const V=this.V.array;V[i*3]=p.vx;V[i*3+1]=p.vy;V[i*3+2]=p.vz});this.g.instanceCount=L.length;for(const a of[this.P,this.C,this.R,this.V])a.needsUpdate=true;
    this.mat.uniforms.uNF.value.set(cam.near,cam.far);const s=Sky.col,I=Sky.I*.17,d=.02+.34*Sky.day*(1-Sky.cloud*.3);this.mat.uniforms.uLit.value.set(s.r*I+d,s.g*I+d*1.02,s.b*I+d*1.08).multiplyScalar(1.9);this.rain.visible=this.sic.visible=GU.uRain.value>.02}
};
