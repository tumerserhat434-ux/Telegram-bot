'use strict';
// ---- Post: SSAO -> sis/saçılma + gökyüzü -> parçacık -> bloom + güneş huzmesi -> renk derecelendirme ----
const GRADES={
  dogal:{ad:'Doğal',lift:[0,0,0],gam:[1,1,1],gain:[1.02,1,.98],sat:1.05,con:1.04,vig:.11,tint:[1,1,1]},
  sinema:{ad:'Sinematik',lift:[-.006,.002,.012],gam:[1.03,1,.97],gain:[1.07,1,.9],sat:.94,con:1.1,vig:.14,tint:[1.02,1,.97]},
  altin:{ad:'Altın Saat',lift:[.008,.0,-.004],gam:[1.06,1,.93],gain:[1.13,1.01,.84],sat:1.12,con:1.06,vig:.14,tint:[1.06,1,.9]},
  soguk:{ad:'Soğuk Dağ',lift:[-.004,.002,.012],gam:[.96,1,1.05],gain:[.94,1,1.1],sat:.84,con:1.1,vig:.16,tint:[.95,1,1.07]}
};
const Post={grade:'sinema',scale:1,ao:true,bloom:true,exp:1,
  init(r,cam){this.r=r;this.cam=cam;const V2=()=>({value:new THREE.Vector2()}),n={value:null},P={value:cam.projectionMatrixInverse};
    const com=`varying vec2 vUv;uniform sampler2D tDepth;uniform mat4 uPI;uniform vec2 uNF;
      float lin(float d){float z=d*2.-1.;return 2.*uNF.x*uNF.y/(uNF.y+uNF.x-z*(uNF.y-uNF.x));}
      vec3 vpos(vec2 uv){float d=lin(texture2D(tDepth,uv).r);vec4 p=uPI*vec4(uv*2.-1.,1.,1.);vec3 q=p.xyz/p.w;return q/-q.z*d;}`;
    this.P=P;this.nf=new THREE.Vector2(cam.near,cam.far);const U={tDepth:n,uPI:P,uNF:{value:this.nf}};this.tD=n;
    this.mAO=SM(com+`uniform vec2 uPx;uniform float uPr,uAn;
      // yarım çözünürlük pikselinin ortası tam çözünürlükte iki dokunun sınırına düşer: tek dokuya sabitle (yoksa dikey çizgiler çıkar)
      vec3 vp(vec2 uv){vec2 z=vec2(textureSize(tDepth,0));return vpos((floor(uv*z-.25)+.5)/z);}
      void main(){vec3 p=vp(vUv);float d=-p.z;if(d>90.){gl_FragColor=vec4(1.,d,0.,1.);return;}
      vec3 a=vp(vUv+vec2(uPx.x,0.))-p,b=p-vp(vUv-vec2(uPx.x,0.)),c=vp(vUv+vec2(0.,uPx.y))-p,e=p-vp(vUv-vec2(0.,uPx.y));
      vec3 dx=abs(a.z)<abs(b.z)?a:b,dy=abs(c.z)<abs(e.z)?c:e,n=normalize(cross(dx,dy));
      float R=1.05,rot=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))*6.2831,o=0.;
      for(int i=0;i<9;i++){if(float(i)>=uAn)break;float k=(float(i)+.6)/uAn,an=rot+float(i)*2.39996;vec2 s=vec2(cos(an),sin(an))*k*R*uPr/max(d,1.2);s.x*=uPx.x/uPx.y;s=clamp(s,-.12,.12);
        vec3 q=vp(vUv+s)-p;float l=length(q);o+=max(0.,dot(q,n)-.02-d*.0012)/(l*l+.03)*smoothstep(R*1.6,R*.4,l);}
      gl_FragColor=vec4(mix(clamp(1.-o*.33*9./uAn,0.,1.),1.,smoothstep(28.,75.,d)),d,0.,1.);}`,{...U,uPx:V2(),uPr:{value:1},uAn:{value:9}});
    this.mComp=SM(com+LUTF+HDG+`uniform sampler2D tC,tAO,tVol;uniform mat4 uP;uniform float uSSR,uVol,uHM,uAd,uBu;uniform vec2 uPx;uniform mat4 uV;uniform vec3 uSun,uSunC,uCam;uniform float uVF,uFog,uT,uCloud,uAO,uDay,uHF,uLow;
      float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
      float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
      float fb(vec2 p){float s=0.,a=.5;for(int i=0;i<5;i++){s+=a*vn(p);p=mat2(1.6,1.2,-1.2,1.6)*p;a*=.5;}return s;}
      void main(){float z=texture2D(tDepth,vUv).r;vec4 C4=texture2D(tC,vUv);vec3 c=C4.rgb;vec4 v4=uPI*vec4(vUv*2.-1.,1.,1.);vec3 v=v4.xyz/v4.w;vec3 d=normalize((vec4(normalize(v),0.)*uV).xyz);
      float mu=max(dot(d,uSun),0.);
      float L=1.;bool ke=false;if(C4.a<.96){vec4 q=vec4(texture2D(tDepth,vUv+vec2(uPx.x,0.)).r,texture2D(tDepth,vUv-vec2(uPx.x,0.)).r,texture2D(tDepth,vUv+vec2(0.,uPx.y)).r,texture2D(tDepth,vUv-vec2(0.,uPx.y)).r);ke=max(max(q.x,q.y),max(q.z,q.w))>=.99999;}vec3 vb=vec3(0.);
      if(uVol>.5){L=0.;for(int i=0;i<9;i++)L+=texture2D(tVol,vUv+(vec2(mod(float(i),3.),float(i/3))-1.)*uPx*2.).r;L/=9.;}
      if(z>=.99999){vec3 s=skyL(d);if(uHM>.01&&d.y>-.02)s=mix(s,hdri(d),uHM);s+=uSunC*smoothstep(.99982,.99994,mu)*30.*(1.-uCloud*.9)*step(.0,d.y);
        if(d.y>.0&&uHM<.99){vec3 s0=s;vec2 q=d.xz/(d.y+.09)*1.1+uT*.0035;float n=fb(q),n2=uLow>.5?n-.05:fb(q+uSun.xz*.22);float cv=mix(.68,.26,uCloud),a=smoothstep(cv,cv+.3,n);
          float lit=clamp(.62+(n-n2)*2.6,0.,1.);vec3 amb=skyL(normalize(vec3(d.x,.7,d.z)))*1.5;vec3 cc=amb*mix(1.,.55,uCloud)+uSunC*.13*lit*(1.+5.*pow(mu,14.));cc*=mix(1.,.55,a*uCloud);
          a*=smoothstep(.0,.16,d.y)*.96;s=mix(s,cc,a);
          float st=step(.9985,h21(floor(d.xz/(d.y+.3)*260.)));s+=st*(1.-uDay)*.22*(1.-a)*smoothstep(.05,.3,d.y);s=mix(s,s0,uHM);}
        c=s*(1.-clamp(C4.a,0.,1.))+C4.rgb;
      }else{float dist=lin(z)*length(v)/-v.z;
        if(ke)c+=(uHM>.5?hdri(d):skyL(d))*(1.-C4.a);else if(uSSR>.5&&C4.a<.96){ // ekran uzayı yansıma: su birikintisi ve nehir düzlemi
          vec3 wp=uCam+d*dist;float k=1.-C4.a;vec3 n=normalize(vec3((vn(wp.xz*3.1+uT*.7)-.5)*.05+(vn(wp.xz*11.-uT)-.5)*.03,1.,(vn(wp.zx*3.3-uT*.6)-.5)*.05+(vn(wp.zx*12.+uT)-.5)*.03));vec3 R=reflect(d,n);R.y=abs(R.y);vec3 rv=(uV*vec4(R,0.)).xyz,p=v/-v.z*lin(z);float st=.12+dist*.012,hit=0.;vec2 hu=vec2(0.);p+=rv*st*h21(gl_FragCoord.xy+fract(uT)*7.);
          for(int i=0;i<26;i++){if(float(i)>=uAd)break;p+=rv*st;st*=uBu;if(p.z>-.1)break;vec4 q=uP*vec4(p,1.);vec2 u=q.xy/q.w*.5+.5;if(u.x<0.||u.x>1.||u.y<0.||u.y>1.)break;float sd=lin(texture2D(tDepth,u).r),df=-p.z-sd;if(df>0.&&df<st*2.2+.3){vec3 a=p-rv*st/uBu,b=p;for(int j=0;j<4;j++){vec3 m=(a+b)*.5;vec4 w=uP*vec4(m,1.);vec2 e=w.xy/w.w*.5+.5;if(-m.z>lin(texture2D(tDepth,e).r)){b=m;hu=e;}else a=m;}if(hu==vec2(0.))hu=u;hit=1.;break;}}
          float F=.03+.97*pow(1.-max(dot(n,-d),0.),5.);if(hit>.5){vec2 e=smoothstep(vec2(0.),vec2(.08),hu)*smoothstep(vec2(0.),vec2(.08),1.-hu);vec3 h=min(texture2D(tC,hu).rgb,vec3(8.));float g=F*k*e.x*e.y;c=max(c*(1.-.62*k*e.x*e.y)+h*g,c+(h-skyL(R)*1.1)*g);}}
        if(uAO>.5){float a=0.,w=1e-4,dz=lin(z);for(int i=0;i<9;i++){vec2 q=texture2D(tAO,vUv+(vec2(mod(float(i),3.),float(i/3))-1.)*uPx*2.).rg;float k=max(1e-3,1.-abs(q.g-dz)/(.12+dz*.03));a+=q.r*k;w+=k;}a/=w;c*=mix(1.,a,.9*(uAO>1.5?smoothstep(1.8,2.8,abs(dz)):1.));}
        float y0=uCam.y,y1=uCam.y+d.y*dist,k=.012;float dy=(y1-y0)*k;float od=uFog*dist*exp(-max(y0-8.,0.)*k)*(abs(dy)>1e-3?(1.-exp(-dy))/dy:1.);
        float t=exp(-od);vec3 e=exp(-od*vec3(.75,1.,1.35));vec3 fd=normalize(vec3(d.x,max(d.y,.02)+.035,d.z));vec3 ins=skyL(fd);
        c=c*mix(vec3(t),e,.6)+ins*(1.-t)*1.02*mix(1.,L,.25);vb=uSunC*(uHF*(pow(mu,6.)*.8+.12+pow(mu,40.)*1.6))*(1.-exp(-dist*uVF))*mix(.7,1.,L);c+=vb;}
      if(z>=.99999)c+=uSunC*uHF*(pow(mu,6.)*.8+.12+pow(mu,40.)*1.6)*mix(.7,1.,L)*(1.-exp(-uVF*160.))*(1.-smoothstep(.0,.5,d.y));
      gl_FragColor=vec4(min(c,vec3(60.)),0.);}`,{...U,tC:{value:null},tAO:{value:null},tVol:{value:null},uP:{value:cam.projectionMatrix},uSSR:{value:1},uAd:{value:26},uBu:{value:1.19},uVol:{value:1},uHM:{value:1},uVF:{value:.01},...Sky.hu,tSky:{value:Sky.rt.texture},uPx:V2(),uV:{value:cam.matrixWorldInverse},uSun:{value:Sky.sun},uSunC:{value:V3()},uCam:{value:cam.position},uFog:{value:.0011},uT:{value:0},uCloud:{value:.4},uAO:{value:1},uDay:{value:1},uHF:{value:.05},uLow:{value:0}});
    // hacimsel ışık: gölge haritası boyunca ışın yürüyüşü
    this.mVol=SM(com+`\n#include <packing>
      uniform sampler2D tSh;uniform mat4 uSM,uCW;void main(){vec3 v=vpos(vUv);float d=min(length(v),62.);vec3 r=normalize(v);float j=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))),s=0.;
      for(int i=0;i<14;i++){float a=(float(i)+j)/14.;a*=a*.6+.4;vec4 q=uSM*(uCW*vec4(r*d*a,1.));vec3 p=q.xyz/q.w;s+=(p.x<0.||p.x>1.||p.y<0.||p.y>1.||p.z>1.)?.85:step(p.z-.0006,unpackRGBAToDepth(texture2D(tSh,p.xy)));}
      gl_FragColor=vec4(s/14.);}`,{...U,tSh:{value:null},uSM:{value:new THREE.Matrix4()},uCW:{value:cam.matrixWorld}});
    // hareket bulanıklığı: kamera hızından; sürülen araç kutuları net kalır
    this.mMB=SM(com+`uniform sampler2D tC;uniform mat4 uCW,uPV,uB[2];uniform vec3 uBH[2];uniform float uK,uCap;void main(){vec3 v=vpos(vUv);vec4 w=uCW*vec4(v,1.);vec4 C0=texture2D(tC,vUv);vec3 c=C0.rgb;for(int i=0;i<2;i++){vec3 q=abs((uB[i]*w).xyz);if(q.x<uBH[i].x&&q.y<uBH[i].y&&q.z<uBH[i].z){gl_FragColor=C0;return;}}
      vec4 q=uPV*w;vec2 d=(vUv-(q.xy/q.w*.5+.5))*uK;float l=length(d);if(q.w<=0.||l<.0008){gl_FragColor=C0;return;}d*=min(1.,uCap/l);float j=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))-.5;vec3 s=vec3(0.);float n=0.;for(int i=0;i<8;i++){vec2 u=vUv+d*((float(i)+.5+j)/8.-.5);float k=step(lin(texture2D(tDepth,vUv).r)*.5-1.,lin(texture2D(tDepth,u).r));s+=texture2D(tC,u).rgb*k;n+=k;}gl_FragColor=vec4(n>0.?s/n:c,C0.a);}`,{...U,tC:{value:null},uCW:{value:cam.matrixWorld},uPV:{value:new THREE.Matrix4()},uB:{value:[new THREE.Matrix4(),new THREE.Matrix4()]},uBH:{value:[V3(),V3()]},uK:{value:1},uCap:{value:.01}});this.pv=new THREE.Matrix4();
    this.mBr=SM(`varying vec2 vUv;uniform sampler2D tC;uniform vec2 uPx;uniform float uE;void main(){vec3 s=vec3(0.);for(int i=0;i<4;i++){vec3 c=min(texture2D(tC,vUv+(vec2(mod(float(i),2.),float(i/2))-.5)*uPx).rgb*uE,vec3(14.));s+=c*smoothstep(.85,2.2,max(c.r,max(c.g,c.b)));}gl_FragColor=vec4(s*.25,1.);}`,{tC:{value:null},uPx:V2(),uE:{value:1}});
    this.mBl=SM(`varying vec2 vUv;uniform sampler2D tC;uniform vec2 uD;void main(){vec3 s=texture2D(tC,vUv).rgb*.2;s+=(texture2D(tC,vUv+uD*1.4).rgb+texture2D(tC,vUv-uD*1.4).rgb)*.2;s+=(texture2D(tC,vUv+uD*3.3).rgb+texture2D(tC,vUv-uD*3.3).rgb)*.13;s+=(texture2D(tC,vUv+uD*6.).rgb+texture2D(tC,vUv-uD*6.).rgb)*.07;gl_FragColor=vec4(s,1.);}`,{tC:{value:null},uD:V2()});
    this.mRay=SM(`varying vec2 vUv;uniform sampler2D tC;uniform vec2 uS;uniform float uK;void main(){vec2 d=(uS-vUv)/16.;vec2 u=vUv;vec3 s=vec3(0.);float w=1.;for(int i=0;i<16;i++){s+=texture2D(tC,u).rgb*w;u+=d;w*=.93;}gl_FragColor=vec4(s*.05*uK,1.);}`,{tC:{value:null},uS:V2(),uK:{value:0}});
    this.mF=SM(`varying vec2 vUv;uniform sampler2D tC,tB,tR;uniform vec2 uPx;uniform float uE,uSh,uSat,uCon,uVig,uT,uB,uWet,uAs,uCam;uniform sampler2D tD;uniform vec2 uNF;uniform vec3 uLift,uGam,uGain,uTint;
      vec3 aces(vec3 x){const mat3 a=mat3(.59719,.076,.0284,.35458,.90834,.13383,.04823,.01566,.83777),b=mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602);x=a*x;x=(x*(x+.0245786)-.000090537)/(x*(.983729*x+.432951)+.238081);return clamp(b*x,0.,1.);}
      float L(vec3 c){return dot(c,vec3(.3,.59,.11));}vec3 S(vec2 u){return texture2D(tC,u).rgb;}
      // camda / mercekte biriken gerçek su damlaları: kendi içinde ters görüntü kırar, bazıları süzülüp iz bırakır
      vec3 h3(vec2 p){vec3 a=fract(vec3(p.xyx)*vec3(.1031,.11369,.13787));a+=dot(a,a.yzx+19.19);return fract((a.xxy+a.yzz)*a.zyx);}
      vec3 yk=vec3(0.);
      vec3 dam(vec2 p,float N,float yg,float hz){vec2 g=p*N,id=floor(g);vec3 h=h3(id+N);float t=uT*hz+h.z*7.,n=floor(t),f=fract(t);h=h3(id+N+n*3.7);if(h.z>yg)return vec3(0.);vec2 q=fract(g)-.5-(h.xy-.5)*.5;float R=mix(.09,.27,h.z/max(yg,.01))*smoothstep(0.,.06,f)*(1.-smoothstep(.55,1.,f)*.75);q.x*=1.+.25*sin(h.x*9.+q.y*9.);float d=length(q*vec2(1.,.86));return vec3(q/max(R,.01),1.)*smoothstep(R,R*.86,d);}
      vec3 suz(vec2 p,float N,float yg){float x=p.x*N,i=floor(x);vec3 h=h3(vec2(i,N));float t=uT*(.10+.12*h.x)+h.y*9.,n=floor(t),f=fract(t);h=h3(vec2(i,N+n));if(h.z>yg)return vec3(0.);float y=1.12-1.3*(f+.05*sin(f*31.+h.x*6.)),cx=.5+(h.x-.5)*.5+.07*sin(p.y*17.+h.y*6.);vec2 q=vec2(fract(x)-cx,(p.y-y)*N);float d=length(q*vec2(1.,q.y>0.?.55:.95)),R=.17+.09*h.y;vec3 o=vec3(q/R,1.)*smoothstep(R,R*.82,d);
        float iz=step(0.,q.y)*smoothstep(3.6,.2,q.y);vec2 k=vec2(fract(x)-cx,fract(p.y*N*2.2)-.5);float r2=.05+.07*h3(vec2(i,floor(p.y*N*2.2))).x;vec3 z=vec3(k/r2,1.)*smoothstep(r2,r2*.7,length(k))*iz;return o.z>z.z?o:z;}
      void main(){vec2 u=vUv;float sb=0.;if(uWet>.02){float ok=1.;if(uCam>.5){float z=texture2D(tD,u).r*2.-1.;ok=step(2.4,2.*uNF.x*uNF.y/(uNF.y+uNF.x-z*(uNF.y-uNF.x)));}if(ok>.5){vec2 p=vec2(u.x*uAs,u.y);vec3 a=dam(p,17.,.07*uWet,.16),b=dam(p+3.1,30.,.2*uWet,.22),e=suz(p,19.,.2*uWet);vec3 k=e.z>.05?e:a.z>b.z?a:b;if(k.z>.01){float r=length(k.xy);sb=k.z;u=clamp(mix(u,u-k.xy*vec2(1./uAs,1.)*mix(.05,.085,r)*(.5+r),k.z),.002,.998);sb*=1.;yk=k;}}}
      // ölçülü keskinlik: sonuç komşu renklerin dışına taşamaz, kenarda beyaz çizgi (hale) oluşmaz
      vec3 m=S(u),a=S(u-vec2(uPx.x,0.)),b=S(u+vec2(uPx.x,0.)),e=S(u-vec2(0.,uPx.y)),f=S(u+vec2(0.,uPx.y));m=clamp(m+(m-(a+b+e+f)*.25)*uSh,min(m,min(min(a,b),min(e,f))),max(m,max(max(a,b),max(e,f))));vec3 c;
      c=m/max(1.-L(m),.004);c*=uE;if(sb>0.){float r=length(yk.xy);c*=mix(1.,1.12-.5*smoothstep(.55,1.,r)*step(yk.y,.35)-.2*smoothstep(.7,1.,r),sb);c+=sb*(.55*smoothstep(.3,.0,length(yk.xy-vec2(-.35,.42)))+.12*smoothstep(.6,1.,r)*step(yk.y,-.2))*dot(c,vec3(.4))+0.;}
      c+=texture2D(tB,u).rgb*uB+texture2D(tR,u).rgb;c*=uTint;c=aces(c*1.25);
      float l=dot(c,vec3(.2126,.7152,.0722));c=mix(vec3(l),c,uSat);c=c*uGain+uLift*(1.-c);c=pow(max(c,0.),1./uGam);
      c=pow(c,vec3(1./2.2));c=mix(vec3(.45),c,uCon);vec2 q=vUv-.5;c*=1.-uVig*smoothstep(.12,.62,dot(q,q)*1.35);
      c+=(fract(sin(dot(gl_FragCoord.xy+uT*61.,vec2(12.9898,78.233)))*43758.5453)-.5)*.004;gl_FragColor=vec4(c,1.);}`,
      {tC:{value:null},tB:{value:null},tR:{value:null},uPx:V2(),uE:{value:1},uSh:{value:.4},uSat:{value:1},uCon:{value:1},uVig:{value:.3},uT:{value:0},uB:{value:.09},uWet:{value:0},uAs:{value:2},uCam:{value:0},tD:this.tD,uNF:{value:this.nf},uLift:{value:V3()},uGam:{value:V3(1,1,1)},uGain:{value:V3(1,1,1)},uTint:{value:V3(1,1,1)}});
    // zamansal kenar yumuşatma + büyütme: her kare piksel altı kaydırılarak çizilir, önceki kareler yeniden konumlanıp tam çözünürlükte birikir
    this.mT=SM(com+`uniform sampler2D tC,tH;uniform vec2 uR,uS,uJ;uniform mat4 uM[4],uL[3];uniform vec3 uA[3],uZ[3];uniform float uIlk;
      float L(vec3 c){return dot(c,vec3(.3,.59,.11));}vec3 Y(vec3 c){return vec3(dot(c,vec3(.25,.5,.25)),(c.r-c.b)*.5,dot(c,vec3(-.25,.5,-.25)));}vec3 G(vec3 c){float t=c.x-c.z;return vec3(t+c.y,c.x+c.z,t-c.y);}
      vec4 ge(vec2 u){vec2 p=u*uS,q=floor(p-.5)+.5,f=p-q,w0=f*(-.5+f*(1.-.5*f)),w1=1.+f*f*(-2.5+1.5*f),w2=f*(.5+f*(2.-1.5*f)),w3=f*f*(-.5+.5*f),wm=w1+w2,a=(q-1.)/uS,b=(q+w2/wm)/uS,c=(q+2.)/uS;
        vec4 s=texture2D(tH,b)*(wm.x*wm.y)+texture2D(tH,vec2(b.x,a.y))*(wm.x*w0.y)+texture2D(tH,vec2(a.x,b.y))*(w0.x*wm.y)+texture2D(tH,vec2(c.x,b.y))*(w3.x*wm.y)+texture2D(tH,vec2(b.x,c.y))*(wm.x*w3.y);return s/(wm.x*wm.y+wm.x*w0.y+w0.x*wm.y+w3.x*wm.y+wm.x*w3.y);}
      void main(){vec2 sp=vUv*uR+uJ,ct=floor(sp);ivec2 mk=ivec2(uR)-1;float k2=uS.x/uR.x;k2*=k2;vec3 c1=vec3(0.),c2=vec3(0.),mn=vec3(9.),mx=vec3(-9.),m1=vec3(0.),m2=vec3(0.);float w1=1e-5,w2=1e-5,z=1.,re=0.;
        for(int i=0;i<9;i++){vec2 o=vec2(mod(float(i),3.),float(i/3))-1.;ivec2 q=clamp(ivec2(ct+o),ivec2(0),mk);vec4 s=texelFetch(tC,q,0);vec3 c=max(s.rgb,0.);c=Y(c/(1.+L(c)));vec2 d=ct+o+.5-sp;float D=dot(d,d),a=exp(-2.29*D*k2),b=exp(-2.29*D);c1+=c*a;w1+=a;c2+=c*b;w2+=b;mn=min(mn,c);mx=max(mx,c);m1+=c;m2+=c*c;z=min(z,texelFetch(tDepth,q,0).r);re=max(re,s.a);}
        c1/=w1;c2/=w2;m1/=9.;vec3 sg=sqrt(max(m2/9.-m1*m1,0.));
        float dz=lin(z);vec4 v=uPI*vec4(sp/uR*2.-1.,1.,1.);v.xyz/=v.w;v=vec4(v.xyz/-v.z*dz,1.);vec4 h=uM[3]*v;for(int i=0;i<3;i++){vec3 q=(uL[i]*v).xyz;if(all(greaterThan(q,uA[i]))&&all(lessThan(q,uZ[i]))){h=uM[i]*v;break;}}
        vec2 u=h.xy/h.w*.5+.5;if(uIlk>.5||h.w<=0.||u.x<0.||u.y<0.||u.x>1.||u.y>1.){vec3 c=G(c2);gl_FragColor=vec4(max(c,0.),1.);return;}
        vec4 H=ge(u);vec3 y=Y(max(H.rgb,0.));float hz=length((u-vUv)*uS),n=clamp(H.a,1.,24.),g=mix(1.9,1.05,smoothstep(.05,2.5,hz));vec3 lo=max(mn,m1-sg*g),hi=min(mx,m1+sg*g),ce=(lo+hi)*.5,ex=(hi-lo)*.5+1e-4,dv=y-ce,t=abs(dv/ex);float tm=max(t.x,max(t.y,t.z));vec3 yk=tm>1.?ce+dv/tm:y;
        n=mix(n,min(n,3.),smoothstep(.06,.3,abs(yk.x-y.x)));n=mix(n,min(n,2.),clamp(re*1.6,0.,1.));
        float al=max(clamp(w1,.12,1.)*mix(.07,.12,smoothstep(.5,12.,hz)),1./(n+1.));vec3 c=mix(yk,mix(c1,c2,clamp(3.4/n-.15,0.,1.)),al);gl_FragColor=vec4(max(G(c),0.),min(n+1.,24.));}`,
      {...U,tC:{value:null},tH:{value:null},uR:V2(),uS:V2(),uJ:V2(),uM:{value:[0,0,0,0].map(()=>new THREE.Matrix4())},uL:{value:[0,0,0].map(()=>new THREE.Matrix4())},uA:{value:[V3(),V3(),V3()]},uZ:{value:[V3(),V3(),V3()]},uIlk:{value:1}});
    this.setGrade(this.grade)},
  bulan:'yok',setBulan(b){this.bulan=['yok','az','cok'].includes(b)?b:'yok';this.mb=this.bulan!='yok'},
  setGrade(g){this.grade=GRADES[g]?g:'dogal';const G=GRADES[this.grade],u=this.mF.uniforms;u.uLift.value.set(...G.lift);u.uGam.value.set(...G.gam);u.uGain.value.set(...G.gain);u.uTint.value.set(...G.tint);u.uSat.value=G.sat;u.uCon.value=G.con;u.uVig.value=G.vig},
  size(w,h,ms,W=w,H=h){for(const k of['a','b','c','o','q','p','s','v','h0','h1'])this[k]?.dispose();w=Math.max(16,w|0);h=Math.max(16,h|0);this.w=w;this.h=h;this.W=W;this.H=H;const HF=THREE.HalfFloatType,L=THREE.LinearFilter,o={type:HF,depthBuffer:false,minFilter:L,magFilter:L};
    this.a=new THREE.WebGLRenderTarget(w,h,{type:HF,samples:ms,minFilter:L,magFilter:L});this.a.depthTexture=new THREE.DepthTexture(w,h,THREE.UnsignedIntType);
    this.b=new THREE.WebGLRenderTarget(w,h,o);this.h0=new THREE.WebGLRenderTarget(W,H,o);this.h1=new THREE.WebGLRenderTarget(W,H,o);this.o=new THREE.WebGLRenderTarget(G.q=='ultra'?w:w>>1,G.q=='ultra'?h:h>>1,{type:HF,depthBuffer:false,minFilter:L});
    this.c=new THREE.WebGLRenderTarget(w,h,o);this.v=new THREE.WebGLRenderTarget(w>>1,h>>1,{depthBuffer:false,minFilter:L});const w4=w>>2,h4=h>>2;this.q=new THREE.WebGLRenderTarget(w4,h4,o);this.p=new THREE.WebGLRenderTarget(w4,h4,o);this.s=new THREE.WebGLRenderTarget(w4,h4,o);
    this.tD.value=this.a.depthTexture;Particles.mat.uniforms.tDepth.value=this.a.depthTexture},
  // kareyi piksel altı kaydır (Halton 2,3)
  jit(c){const n=Math.ceil(8*(this.W/this.w)**2),i=this.ji=((this.ji||0)+1)%Math.max(8,Math.min(32,n)),hl=(i,b)=>{let f=1,r=0;for(i++;i>0;i=i/b|0){f/=b;r+=f*(i%b)}return r-.5};this.P0=(this.P0||new THREE.Matrix4()).copy(c.projectionMatrix);this.jx=hl(i,2);this.jy=hl(i,3);const e=c.projectionMatrix.elements;e[8]-=2*this.jx/this.w;e[9]-=2*this.jy/this.h;c.projectionMatrixInverse.copy(c.projectionMatrix).invert()},
  // kut: birlikte hareket eden cisimler [Object3D, kutunun alt köşesi, üst köşesi]
  taa(B,c,kut){const r=this.r,u=this.mT.uniforms,ilk=!this.pvOk||this.pvC!=c;u.uIlk.value=ilk?1:0;u.tC.value=B.texture;u.tH.value=this.h1.texture;u.uR.value.set(this.w,this.h);u.uS.value.set(this.W,this.H);u.uJ.value.set(this.jx,this.jy);u.uM.value[3].multiplyMatrices(this.pv,c.matrixWorld);
    for(let i=0;i<3;i++){const k=kut&&kut[i];if(!k){u.uA.value[i].setScalar(1);u.uZ.value[i].setScalar(-1);continue}const o=k[0],d=o.userData;o.updateMatrixWorld();_m1.copy(o.matrixWorld).invert().multiply(c.matrixWorld);u.uL.value[i].copy(_m1);u.uM.value[i].multiplyMatrices(this.pv,d.pm&&d.pk==this.kn?d.pm:o.matrixWorld).multiply(_m1);(d.pm=d.pm||new THREE.Matrix4()).copy(o.matrixWorld);d.pk=(this.kn||0)+1;u.uA.value[i].copy(k[1]);u.uZ.value[i].copy(k[2])}
    this.kn=(this.kn||0)+1;pass(r,this.mT,this.h0);[this.h0,this.h1]=[this.h1,this.h0];c.projectionMatrix.copy(this.P0);c.projectionMatrixInverse.copy(this.P0).invert();this.pv.multiplyMatrices(this.P0,c.matrixWorldInverse);this.pvC=c;this.pvOk=true;return this.h1},
  render(scene,fx,t){const r=this.r,c=this.cam;this.jit(c);this.nf.set(c.near,c.far);r.setRenderTarget(this.a);r.setClearColor(0,0);r.clear();r.render(scene,c);
    if(this.ao){this.mAO.uniforms.uPx.value.set(2/this.w,2/this.h);this.mAO.uniforms.uAn.value=this.az?6:9;this.mAO.uniforms.uPr.value=.5*c.projectionMatrix.elements[5];pass(r,this.mAO,this.o)}
    const sh=this.sun?.shadow,vol=this.vol&&sh?.map&&Sky.up>.02;if(vol){const q=this.mVol.uniforms;q.tSh.value=sh.map.texture;q.uSM.value.copy(sh.matrix);pass(r,this.mVol,this.v)}
    let u=this.mComp.uniforms;u.uVol.value=vol?1:0;u.tVol.value=this.v.texture;u.uSSR.value=this.ssr?1:0;u.uAd.value=this.az?13:26;u.uBu.value=this.az?1.42:1.19;u.uHM.value=Sky.hm;u.uVF.value=.006+.014*sstep(.4,.05,Sky.sun.y)+.01*W.wet*(1-Sky.cloud);u.uHF.value=.05+.07*sstep(.45,.08,Sky.sun.y);u.tC.value=this.a.texture;u.tAO.value=this.o.texture;u.uPx.value.set(1/this.w,1/this.h);u.uAO.value=this.ao?((G.veh||G.yolcu)&&G.cam=='ic'?2:1):0;/* kabin içi: gölgesi modele pişmiş */u.uT.value=t;u.uCloud.value=Sky.cloud;u.uDay.value=Sky.day;u.uSunC.value.set(Sky.col.r,Sky.col.g,Sky.col.b).multiplyScalar(Sky.I);u.uFog.value=.00048+.00105*Sky.cloud*Sky.cloud+.0009*sstep(.35,.0,Sky.sun.y);u.uLow.value=this.bloom?0:1;pass(r,this.mComp,this.b);
    r.setRenderTarget(this.b);r.autoClear=false;r.render(fx,c);r.autoClear=true;
    let B=this.b;if(this.mb&&this.pvOk&&this.speed>2.2&&!G.paused){const q=this.mMB.uniforms;q.tC.value=this.b.texture;q.uPV.value.copy(this.pv);q.uK.value=clamp((1/48)/Math.max(this.dt,.008),0,1.8)*(this.bulan=='cok'?1:.35);q.uCap.value=this.bulan=='cok'?.03:.01;pass(r,this.mMB,this.c);B=this.c}
    this.son(this.taa(B,c,this.kut),this.exp,t,0,B)},
  // ana menü: sis, hacim ve arazi etkisi olmadan salon
  salon(sc,c,t){const r=this.r;this.mG=this.mG||SM(`varying vec2 vUv;uniform sampler2D tC,tAO,tDepth;uniform vec2 uNF,uPx;void main(){vec4 c=texture2D(tC,vUv);float z=texture2D(tDepth,vUv).r*2.-1.,dz=2.*uNF.x*uNF.y/(uNF.y+uNF.x-z*(uNF.y-uNF.x)),a=0.,w=1e-4;for(int i=0;i<25;i++){vec2 q=texture2D(tAO,vUv+(vec2(mod(float(i),5.),float(i/5))-2.)*uPx*2.).rg;float k=max(1e-3,1.-abs(q.g-dz)/(.1+dz*.02));a+=q.r*k;w+=k;}gl_FragColor=vec4(c.rgb*mix(1.,a/w,.8),1.);}`,{tC:{value:null},tAO:{value:null},tDepth:this.tD,uNF:{value:this.nf},uPx:{value:new THREE.Vector2()}});this.nf.set(c.near,c.far);this.P.value=c.projectionMatrixInverse;this.jit(c);r.setRenderTarget(this.a);r.setClearColor(0,0);r.clear();r.render(sc,c);let B=this.a;if(this.ao){this.mAO.uniforms.uPx.value.set(2/this.w,2/this.h);this.mAO.uniforms.uPr.value=.5*c.projectionMatrix.elements[5];pass(r,this.mAO,this.o);this.mG.uniforms.uPx.value.set(1/this.w,1/this.h);this.mG.uniforms.tC.value=this.a.texture;this.mG.uniforms.tAO.value=this.o.texture;pass(r,this.mG,this.b);B=this.b}
    const g=this.grade;this.setGrade('dogal');const k=this.cam;this.cam=c;this.son(this.taa(B,c,this.kutS),.9,t,1,B);this.cam=k;this.setGrade(g);this.P.value=k.projectionMatrixInverse},
  son(T,E,t,ic,B){const r=this.r,c=this.cam,f=this.mF.uniforms;
    if(this.bloom){this.mBr.uniforms.tC.value=B.texture;this.mBr.uniforms.uPx.value.set(2/this.w,2/this.h);this.mBr.uniforms.uE.value=E;pass(r,this.mBr,this.q);
      const s=_v1.copy(Sky.sun).multiplyScalar(1000).add(c.position).project(c),ok=s.z<1&&Math.abs(s.x)<1.4&&Math.abs(s.y)<1.4?1-sstep(.8,1.4,Math.max(Math.abs(s.x),Math.abs(s.y))):0;
      this.mRay.uniforms.tC.value=this.q.texture;this.mRay.uniforms.uS.value.set(s.x*.5+.5,s.y*.5+.5);this.mRay.uniforms.uK.value=ic?0:ok*.55*Sky.up;pass(r,this.mRay,this.s);
      const b=this.mBl.uniforms;for(let i=0;i<2;i++){const k=1+i*1.6;b.tC.value=this.q.texture;b.uD.value.set(4*k/this.w,0);pass(r,this.mBl,this.p);b.tC.value=this.p.texture;b.uD.value.set(0,4*k/this.h);pass(r,this.mBl,this.q)}
      f.tB.value=this.q.texture;f.tR.value=this.s.texture;f.uB.value=.1}
    else{f.uB.value=0;if(!this.zero){this.zero=new THREE.DataTexture(new Uint8Array(4),1,1);this.zero.needsUpdate=true}f.tB.value=f.tR.value=this.zero}
    f.tC.value=T.texture;f.uPx.value.set(1/this.W,1/this.H);f.uE.value=E;f.uT.value=t%997;f.uAs.value=this.w/this.h;f.uCam.value=(G.veh||G.yolcu)&&G.cam=='ic'?1:0;f.uWet.value=!ic&&G.state=='oyun'&&f.uCam.value?W.rain:0;f.uSh.value=this.sharp||.4;pass(r,this.mF,null)}
};
