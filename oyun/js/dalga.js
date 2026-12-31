'use strict';
// ---- Su yüzeyi: gerçek dalga denklemi (ekran kartında), yağmur halkaları, ıslanma ve kuruma ----
Object.assign(GU,{uIsl:{value:.4},uDal:{value:new THREE.Vector4(0,0,12.8,0)},tDal:{value:null},uStp:{value:[V3(),V3()]},uStd:{value:new THREE.Vector4(0,0,1,0)}});
// arazi, nehir ve ekran uzayı yansıması aynı yüzey eğimini kullanır: yansıma dalgayla birlikte kırılır
const SUG=`uniform sampler2D tDal,tSn;uniform vec4 uDal;uniform float uSz,uSy,uSr;
vec3 sH3(vec2 p){vec3 a=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));a+=dot(a,a.yxz+33.33);return fract((a.xxy+a.yzz)*a.zyx);}
// bir gözde bir damla: genişleyen, sönen halka katarı
vec2 halka(vec2 p,float N,float hz,float yg){vec2 g=p*N,id=floor(g);vec3 h=sH3(id+N);float t=uSz*hz+h.x*17.,n=floor(t),f=t-n;h=sH3(id+N+n*7.31);if(h.z>yg)return vec2(0.);vec2 v=g-id-(.27+.46*h.xy);float l=length(v),e=l-f*.27,a=exp(-e*e*900.)*cos(e*95.)+.45*exp(-(e+.055)*(e+.055)*1300.)*cos((e+.055)*95.);return v/(l+.012)*a*(1.-f)*(1.-f)*smoothstep(0.,.06,f);}
// yüzey eğimi (xy) ve çalkantı (z); d: göze uzaklık, ak: akarsu payı
vec3 suEg(vec2 p,float d,float ak){float yk=1.-smoothstep(9.,34.,d),t=uSz;vec2 r=vec2(.8,.6);
 vec4 a=texture2D(tSn,p*.047+t*vec2(.0062,.0041)*(1.+2.*uSr)+ak*vec2(-t*.055,0.)),b=texture2D(tSn,mat2(.8,.6,-.6,.8)*p*.131-t*vec2(.013,.0085)+ak*vec2(-t*.11,t*.06));
 float gc=.35+.65*uSr+.5*uSy;vec2 s=(a.rg-.5)*.055*gc*(1.-.45*ak)+(b.ba-.5)*.050*(gc+ak*.25);
 if(yk>.01){vec4 c=texture2D(tSn,p*.41+t*vec2(-.031,.024)*(1.+uSr)+ak*vec2(-t*.21,0.));s+=(c.gr-.5)*.040*(.25+.75*uSr+uSy+ak*1.5)*yk;}
 /* akarsu çırpıntısı: küçük, sık, akış yönünde kayar */if(ak>.01){float w=1.-smoothstep(30.,110.,d);vec4 f=texture2D(tSn,p*vec2(.23,.31)+vec2(-t*.16,t*.03)),g=texture2D(tSn,p.yx*.67+vec2(t*.05,-t*.24));s+=((f.rg-.5)*.075+(g.gb-.5)*.060*w)*ak;}
 float k=0.;
 if(uSy>.02&&d<26.){float w=min(1.,uSy*1.2)*(1.-smoothstep(12.,26.,d));vec2 h=halka(p,2.9,1.05,.55*uSy+.1)*.34+halka(p+7.7,4.7,1.5,.75*uSy+.1)*.30;if(d<13.)h+=halka(p+3.1,8.3,2.1,.8*uSy+.1)*.24*(1.-smoothstep(7.,13.,d));s+=h*w;k+=dot(h,h)*w;}
 if(uDal.w>.01){vec2 u=(p-uDal.xy)/(2.*uDal.z)+.5,e=smoothstep(vec2(0.),vec2(.07),u)*smoothstep(vec2(0.),vec2(.07),1.-u);float w=e.x*e.y*uDal.w;if(w>.01){vec4 q=texture2D(tDal,u);vec2 g=clamp(q.ba,-1.1,1.1)*w;s-=g;k+=dot(g,g)*2.5+max(q.r,0.)*w*3.;}}
 return vec3(s,k);}
`;
const Dalga={N:0,h:12.8,can:0,K:[],
  U:()=>({tDal:GU.tDal,tSn:GU.tNoi,uDal:GU.uDal,uSz:GU.uTime,uSy:GU.uRain,uSr:GU.uRuz}),
  // her ayarda ayrı ağ sıklığı; en düşükte dalga yerine hazır halka kullanılır
  boy(n){if(n==this.N)return;this.N=n;for(const k of['a','b','m'])this[k]?.dispose();this.a=null;if(!n)return;const o={type:THREE.HalfFloatType,depthBuffer:false,minFilter:THREE.LinearFilter,magFilter:THREE.LinearFilter,generateMipmaps:false};this.a=new THREE.WebGLRenderTarget(n,n,o);this.b=new THREE.WebGLRenderTarget(n,n,o);this.m=new THREE.WebGLRenderTarget(n,n,{depthBuffer:false,minFilter:THREE.NearestFilter,magFilter:THREE.NearestFilter});this.yeni=1;
    this.mD??=SM(`varying vec2 vUv;uniform sampler2D tD,tM;uniform vec2 uK,uM;uniform float uH,uC2,uPx,uSo;uniform vec4 uKy[12],uKs[12];
      void main(){vec2 u=vUv+uK;if(u.x<0.||u.y<0.||u.x>1.||u.y>1.||texture2D(tM,vUv).r<.5){gl_FragColor=vec4(0.);return;}
      vec2 dx=vec2(uPx,0.),dy=vec2(0.,uPx);vec4 q=texture2D(tD,u);float h=q.r;
      // kıyıda dalga geri yansır: su olmayan komşu yerine kendi yüksekliği
      float l=mix(h,texture2D(tD,u-dx).r,texture2D(tM,vUv-dx).r),r=mix(h,texture2D(tD,u+dx).r,texture2D(tM,vUv+dx).r),a=mix(h,texture2D(tD,u-dy).r,texture2D(tM,vUv-dy).r),b=mix(h,texture2D(tD,u+dy).r,texture2D(tM,vUv+dy).r);
      float n=h+(h-q.g)*uSo+uC2*(l+r+a+b-4.*h);n+=(l+r+a+b-4.*h)*.012;vec2 p=uM+(vUv-.5)*2.*uH;
      for(int i=0;i<12;i++){vec4 k=uKs[i];if(k.x==0.&&k.z==0.)continue;vec2 v=p-uKy[i].xy,w=p-uKy[i].zw;float R=1./(k.y*k.y);n+=k.x*(exp(-dot(v,v)*R)-exp(-dot(w,w)*R))+k.z*exp(-dot(v,v)*R*3.);}
      n=clamp(n*.9985,-.3,.3);float e=uPx*4.*uH;gl_FragColor=vec4(n,h,(r-l)/e,(b-a)/e);}`,{tD:{value:null},tM:{value:null},uK:{value:new THREE.Vector2()},uM:{value:new THREE.Vector2()},uH:{value:12.8},uC2:{value:.2},uPx:{value:1/256},uSo:{value:.99},uKy:{value:Array.from({length:12},()=>new THREE.Vector4())},uKs:{value:Array.from({length:12},()=>new THREE.Vector4())}});
    this.mM??=SM(`varying vec2 vUv;uniform vec2 uM;uniform float uH;uniform vec4 uGol[4];${WGL}void main(){vec2 p=uM+(vUv-.5)*2.*uH;vec4 D=dat(p);float y=mH(p),wl=gT.w;for(int i=0;i<4;i++)if(distance(p,uGol[i].xy)<uGol[i].z)wl=uGol[i].w;float s=detH(p,D)+defH(p);gl_FragColor=vec4(-s-suL(p,D)>-.01||y+s<wl?1.:0.);}`,{...pick('tH','tDat','tDt2','tBl','uBat','tDef','uDefC','uWet','uGol'),uM:this.mD.uniforms.uM,uH:this.mD.uniforms.uH})},
  // suyu oynatanlar: yakındaki tekerler ve ayaklar. Önünü yükseltip arkasını çukurlaştırır, boşa dönerse köpürtür
  topla(x,z,dt){const L=[],W2=this.h+1,ek=(o,k,X,Z,A,R,c)=>{const e=o[k]??={x:X,z:Z};if(Math.abs(X-x)<W2&&Math.abs(Z-z)<W2){const m=Math.hypot(X-e.x,Z-e.z);if(m<1.5&&(m>.0004||c))L.push([X,Z,e.x,e.z,A,R,c,(X-x)**2+(Z-z)**2])}e.x=X;e.z=Z};
    for(const v of Vehs){if(!v.wh||Math.abs(v.pos.x-x)>30||Math.abs(v.pos.z-z)>30)continue;for(const w of v.wh){if(v.uzak){v.toW(_v1.set(w.x,0,w.z),_v1);ek(w,'dlgK',_v1.x,_v1.z,.045,w.r*.55,0)}else if(w.contact){const d=clamp(Math.max(w.sb||0,w.water||0)/.14);if(d>.05||w.dlgK)ek(w,'dlgK',w.cx,w.cz,.022+.045*d,w.r*.55,d*Math.min(3,Math.abs(w.slip||0))*(Math.random()-.5)*.03)}}}
    if(!G.veh&&!G.yolcu)ek(this,'ben',Me.pos.x,Me.pos.z,.03,.16,0);{const y=Trafik.yur;if(y)ek(y,'dlgK',y.x,y.z,.05,.5,0)}
    return L.sort((a,b)=>a[7]-b[7]).slice(0,12)},
  adim(dt,foc){const n={dusuk:0,orta:192,yuksek:384,ultra:512}[G.q]??192;if(n!=this.N)this.boy(n);const D=GU.uDal.value;if(!n){D.w=0;return}
    const h=this.h,px=2*h/n,S=Math.max(px*16,1.6),X=Math.round(foc.x/S)*S,Z=Math.round(foc.z/S)*S,L=this.topla(X,Z,dt);if(L.length)this.can=7;if((this.can-=dt)<0){D.w=0;this.yeni=1;return}
    const r=Main.r,u=this.mD.uniforms,es=r.getRenderTarget();u.uPx.value=1/n;const kx=this.yeni?9:(X-D.x)/(2*h),kz=this.yeni?9:(Z-D.y)/(2*h);u.uM.value.set(X,Z);u.uH.value=h;
    if(this.yeni||kx||kz||(this.ms=(this.ms||0)+1)%24==0)pass(r,this.mM,this.m);
    // dalga hızı ~1,5 m/sn; ağ sıklığına göre kare içinde bölünür
    const c=1.5,m=clamp(Math.ceil(c*dt/px/.6),1,3),s=c*dt/m/px;for(let i=0;i<m;i++){u.uK.value.set(i?0:kx,i?0:kz);u.uC2.value=Math.min(.46,s*s);u.uSo.value=Math.exp(-dt/m*1.15);for(let q=0;q<12;q++){const o=L[q],a=u.uKs.value[q];if(!o){a.set(0,1,0,0);continue}const f0=i/m,f1=(i+1)/m,mx=o[0]-o[2],mz=o[1]-o[3];u.uKy.value[q].set(o[2]+mx*f1,o[3]+mz*f1,o[2]+mx*f0,o[3]+mz*f0);a.set(o[4],o[5],o[6]/m,0)}
      u.tD.value=this.a.texture;u.tM.value=this.m.texture;pass(r,this.mD,this.b);[this.a,this.b]=[this.b,this.a]}
    this.yeni=0;D.set(X,Z,h,Math.min(1,this.can*.5));GU.tDal.value=this.a.texture;r.setRenderTarget(es)},
  // yüzey yağmurda çabuk ıslanır, yağmur dinince saatlerce değil dakikalarca kurur; çukurdaki suyun seviyesi W.wet ile daha yavaş değişir
  islan(dt){const y=W.rain,t=GU.uIsl;t.value=y>.05?Math.min(1,t.value+dt/38*(.25+y)):toward(t.value,clamp((W.wet-.3)*1.05+.06*Hava.sis,.04,.62),dt/210*(1+.6*Hava.ruz)*(Hava.d=='acik'?1.7:1))},
  // stop lambaları ıslak zemine vurur
  stop(foc){const v=G.veh||Vehs.find(q=>q.lights&&q.pos.distanceTo(foc)<40),D=GU.uStd.value,a=v&&v.trailer||v,b=a&&a.d.box;if(!b||v.f||v.b||v.vn){D.w=0;return}const I0=(v.brk>.05&&v.occupied?1:0)+(v.lights?.22:0);const I=I0*(1-.62*GU.uNight.value);const z=b[0][1]-b[0][3];let zm=z;for(const q of a.d.box)zm=Math.min(zm,q[1]-q[3]);GU.uStp.value.forEach((p,i)=>a.toW(p.set(i?.78:-.78,.85,zm-.1),p));const e=a.R.elements;D.set(-e[6],-e[7],-e[8],I)}
};
