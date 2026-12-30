'use strict';
// ---- Dökme malzeme: tane tane görünen kum, mıcır, toprak... Tane dokusu burada üretilir; tane boyu her uzaklıkta ekranda birkaç piksel kalır ----
const IRI={cakil:1,tas:1.7,moloz:1.5,cevher:1.1,klinker:.9,dkomur:1.1};     // iri taneli malzemeler ve tane oranı
const Tane={m:{},
  // hücre dokusu: rg eğim, b çukurluk, a tane tonu. n: kenardaki hücre sayısı, duz: tanelerin basıklığı
  doku(n,duz,tohum){const Z=512,r=rng(tohum),X=new Float32Array(n*n),Y=new Float32Array(n*n),S=new Float32Array(n*n),T=new Float32Array(n*n),D=new Uint8Array(Z*Z*4),H=new Float32Array(Z*Z);for(let i=0;i<n*n;i++){X[i]=r();Y[i]=r();S[i]=.55+r()*.75;T[i]=r()}
    for(let y=0;y<Z;y++)for(let x=0;x<Z;x++){const u=x/Z*n,v=y/Z*n,i=u|0,j=v|0;let a=9,b=9,k=0;for(let q=-1;q<2;q++)for(let p=-1;p<2;p++){const c=(i+p+n)%n+((j+q+n)%n)*n,d=Math.hypot(i+p+X[c]-u,j+q+Y[c]-v)/S[c];if(d<a){b=a;a=d;k=c}else if(d<b)b=d}
      const o=y*Z+x,e=clamp((b-a)*1.7);H[o]=Math.sqrt(clamp(1-a*a*duz))*.7*Math.min(1,e*1.6)+T[k]*.3*Math.min(1,e*2);D[o*4+2]=255*clamp(.25+.75*Math.min(1,e*2.2));D[o*4+3]=T[k]*255}
    for(let y=0;y<Z;y++)for(let x=0;x<Z;x++){const o=y*Z+x,gx=H[y*Z+(x+1)%Z]-H[y*Z+(x+Z-1)%Z],gy=H[((y+1)%Z)*Z+x]-H[((y+Z-1)%Z)*Z+x];D[o*4]=127.5+clamp(gx*1.5,-1,1)*127;D[o*4+1]=127.5+clamp(gy*1.5,-1,1)*127}
    const t=new THREE.DataTexture(D,Z,Z,THREE.RGBAFormat);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.minFilter=THREE.LinearMipmapLinearFilter;t.magFilter=THREE.LinearFilter;t.generateMipmaps=true;t.anisotropy=4;t.needsUpdate=true;return t},
  // malzemenin yüzeyi: nesneye yapışık üç yönlü tane dokusu, iki basamak arası yumuşak geçiş
  mat(t){return this.m[t]??=(()=>{const iri=IRI[t]||0;if(!this.t0){this.t0=this.doku(86,.55,41);this.t1=this.doku(26,.8,7)}const m=new THREE.MeshStandardMaterial({vertexColors:true,roughness:1,metalness:0});m.defines={...m.defines,TANE:iri?2:1};
    const u={tGr:{value:iri?this.t1:this.t0},uTb:{value:iri?.75*iri:.42},uTk:{value:t=='kum'||t=='tuz'?1:0}};
    m.onBeforeCompile=s=>{Object.assign(s.uniforms,u,pick('uWet','tNoi'));s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vOP,vON;').replace('#include <begin_vertex>','#include <begin_vertex>\nvOP=position;vON=normal;');
      s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>
        varying vec3 vOP,vON;uniform sampler2D tGr,tNoi;uniform float uTb,uTk,uWet;vec3 gT;float gRo;
        vec4 tnO(vec2 p,float sc){vec2 q=p/sc;return texture2D(tGr,q);}
        void tane(vec3 p,vec3 w,float sc,float k,inout vec3 G,inout vec2 A){vec4 a=tnO(p.zy,sc),b=tnO(p.xz,sc),c=tnO(p.xy,sc);vec2 x=a.rg*2.-1.,y=b.rg*2.-1.,z=c.rg*2.-1.;G+=k*(vec3(0.,x.y,x.x)*w.x+vec3(y.x,0.,y.y)*w.y+vec3(z.x,z.y,0.)*w.z);A+=k*(a.ba*w.x+b.ba*w.y+c.ba*w.z);}`)
       .replace('#include <color_fragment>',`#include <color_fragment>
        {vec3 w=pow(abs(normalize(vON)),vec3(4.));w/=w.x+w.y+w.z;float D=length(vViewPosition),l=clamp(log2(max(D,.5)*${iri?'.16':'.42'}),${iri?'-1.6':'0.'},${iri?'2.6':'4.4'}),f=fract(l),s0=uTb*exp2(floor(l));gT=vec3(0.);vec2 A=vec2(0.);tane(vOP,w,s0,1.-f,gT,A);tane(vOP+.31,w,s0*2.,f,gT,A);
         ${iri?'{vec2 A2=vec2(0.);vec3 g2=vec3(0.);tane(vOP+.17,w,s0*.19,1.,g2,A2);A.y+=(A2.y-.5)*.34;gT+=g2*.30;}':''}
         // daha iri topaklar ve akıntı izleri
         float n1=texture2D(tNoi,vOP.xz*.11+vOP.y*.07).r,n2=texture2D(tNoi,vOP.zx*.47+vOP.y*.21).g;float tp=smoothstep(.62,.9,n2);
         float ton=mix(${iri?'.42,1.50':'.60,1.34'},A.y)*mix(${iri?'.30':'.52'},1.08,A.x);diffuseColor.rgb*=ton*(.80+.42*n1)*${iri?'.62':'vec3(.60,.53,.44)'};diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*vec3(1.16,1.04,.86),(A.y-.5)*.6);
         gRo=.96-.12*A.y;if(uTk>.5)gRo-=.62*step(.965,A.y)*step(D,14.);
         gT+=vec3(texture2D(tNoi,vOP.xz*.6).r-.5,0.,texture2D(tNoi,vOP.xz*.6+.4).g-.5)*.7;
         diffuseColor.rgb*=1.-uWet*.42;gRo=mix(gRo,.42,uWet*.7);}`)
       .replace('#include <roughnessmap_fragment>','float roughnessFactor=clamp(gRo,.12,1.);')
       .replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
        #ifdef USE_INSTANCING
        normal=normalize(normal+(viewMatrix*vec4(0.,1.,0.,0.)).xyz*.85);
        #endif
        {vec3 dx=dFdx(vOP),dy=dFdy(vOP),px=dFdx(-vViewPosition),py=dFdy(-vViewPosition),on=normalize(cross(dx,dy)),vn=normalize(cross(px,py));mat3 O=mat3(normalize(dx),normalize(cross(on,dx)),on),Vv=mat3(normalize(px),normalize(cross(vn,px)),vn);normal=normalize(normal-Vv*(transpose(O)*gT)*${iri?'.95':'.62'});}`)};
    m.customProgramCacheKey=()=>'tane'+(iri?'I'+t:'K');return m})()},
  // yüzeye dağılan gerçek taneler: iri malzemede taş, incede topak
  ag(){return this.g??=(()=>{const g=G.T.kaya1_uzak.geometry.clone();g.computeBoundingSphere();const c=g.boundingSphere;g.translate(-c.center.x,-c.center.y,-c.center.z);g.scale(1/c.radius,1/c.radius,1/c.radius);for(const n of Object.keys(g.attributes))if(n!='position')g.deleteAttribute(n);const N=g.attributes.position.count;g.setAttribute('color',new THREE.BufferAttribute(new Float32Array(N*3).fill(1),3));g.computeVertexNormals();return g})()},
  sac(n,t){const q=new THREE.InstancedMesh(this.ag(),this.mat(t),n),r=rng(n+t.length*7);q.castShadow=false;q.receiveShadow=true;q.R=Float32Array.from({length:n*6},()=>r());q.frustumCulled=false;q.count=0;return q},
  // taneleri yerleştir: yer(a,b,o) -> o'ya konum yazar, boyut döndürür (0: gizle)
  yerles(q,t,yer){const M=_taM,o=_taP,R=q.R,iri=IRI[t]||0,c=mrenk(t);q.material=this.mat(t);let k=0;for(let i=0;i<q.instanceMatrix.count;i++){const b=i*6,s=yer(R[b],R[b+1],o);if(!s)continue;const u=(iri?(.030+.085*R[b+2]**3)*iri:.010+.030*R[b+2]**4)*s;M.makeRotationFromEuler(_taE.set(R[b+3]*6.3,R[b+4]*6.3,R[b+5]*6.3));M.scale(_taS.set(u*(1+R[b+4]*.4),u*(.65+R[b+3]*.35),u));M.setPosition(o);q.setMatrixAt(k,M);const e=1.05+.6*R[b+5];q.setColorAt(k,_taC.setRGB(c[0]*e,c[1]*e,c[2]*e));k++}q.count=k;q.instanceMatrix.needsUpdate=true;if(q.instanceColor)q.instanceColor.needsUpdate=true}
};
const _taM=new THREE.Matrix4(),_taP=V3(),_taE=new THREE.Euler(),_taS=V3(),_taC=new THREE.Color();
