'use strict';
// ---- Post: SSAO -> sis/saçılma + gökyüzü -> parçacık -> bloom + güneş huzmesi -> renk derecelendirme ----
const GRADES={
  dogal:{ad:'Doğal',lift:[0,0,0],gam:[1,1,1],gain:[1.02,1,.98],sat:1.05,con:1.04,vig:.11,tint:[1,1,1]},
  sinema:{ad:'Sinematik',lift:[-.006,.002,.012],gam:[1.03,1,.97],gain:[1.07,1,.9],sat:.94,con:1.1,vig:.14,tint:[1.02,1,.97]},
  altin:{ad:'Altın Saat',lift:[.008,.0,-.004],gam:[1.06,1,.93],gain:[1.13,1.01,.84],sat:1.12,con:1.06,vig:.14,tint:[1.06,1,.9]},
  soguk:{ad:'Soğuk Dağ',lift:[-.004,.002,.012],gam:[.96,1,1.05],gain:[.94,1,1.1],sat:.84,con:1.1,vig:.16,tint:[.95,1,1.07]}
};
// menü sahnesi: plaka ekrana değişmeden çıksın
Object.defineProperty(GRADES,'menu',{value:{lift:[0,0,0],gam:[1,1,1],gain:[1,1,1],sat:1,con:1,vig:0,tint:[1,1,1]}});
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
    this.mComp=SM(com+LUTF+HDG+SUG+`uniform sampler2D tC,tAO,tVol,tMN;uniform highp sampler2D tHg,tSs,tBl;uniform vec4 uYg;uniform mat4 uP;uniform float uSSR,uVol,uHM,uAd,uBu;uniform vec2 uPx;uniform mat4 uV;uniform vec3 uSun,uSunC,uCam;uniform float uHz,uVF,uFog,uT,uCloud,uAO,uDay,uHF,uLow,uKp,uSis,uSisY,uGk,uKr;uniform vec3 uHp,uHd;uniform float uHl;
      float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
      float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
      float fb(vec2 p){float s=0.,a=.5;for(int i=0;i<5;i++){s+=a*vn(p);p=mat2(1.6,1.2,-1.2,1.6)*p;a*=.5;}return s;}
      // kapalı gök: iki ölçekli, bükülmüş bulut tabakası; aralarda açık yarıklar
      vec3 kapG(vec3 d){vec3 b=skyL(d);if(d.y<.01)return b;vec2 q=d.xz/(d.y+.16);q+=uT*vec2(.006,.0035);vec2 w=vec2(vn(q*.55+3.1),vn(q*.55+9.7))-.5;float n=fb(q*.62+w*1.5),n2=uLow>.5?n:fb(q*1.9-w*.8+uT*.004);float m=n*.66+n2*.34,t=mix(.50,1.95,smoothstep(.30,.72,m));t+=.35*smoothstep(.62,.8,m);vec3 c=b*mix(1.08,t,smoothstep(.0,.2,d.y));return mix(c,c*vec3(.93,.985,1.07),.7);}
      // uzak sıradağlar: öndekiler koyu, arkadakiler sise karışır
      float sirt(float a,float s,float f){vec2 p=vec2(cos(a),sin(a))*f+s;float h=0.,k=.55;for(int i=0;i<4;i++){h+=k*(1.-abs(vn(p)*2.-1.));p=p*2.13+4.7;k*=.46;}return h;}
      vec3 daglar(vec3 d,vec3 s){if(d.y>.24||d.y<-.05)return s;float a=atan(d.x,d.z);vec3 u=skyL(normalize(vec3(d.x,.03,d.z)));for(int i=0;i<3;i++){float f=float(i),h=(.115-.036*f)*(.35+.95*sirt(a,f*7.3+1.,2.6+f*1.9))+.002*(2.-f)-.012;if(i==2)h+=.0035*vn(vec2(a*310.,1.));float e=smoothstep(-.0012,.0012,h-d.y);if(e>0.){vec3 r=u*mix(vec3(.80,.86,.93),vec3(.30,.36,.42),f*.5);float kr=smoothstep(.105,.15,d.y+.02*vn(d.xz*60.))*(.35+.4*uKr);r=mix(r,u*1.12,kr*(1.-f*.5));r=mix(r,u,clamp(uSis*1.1-.25+.55*smoothstep(h,h-.06,d.y),0.,1.));s=mix(s,r,e);}}return s;}
      // vadi sisi: haritadan çıkarılan vadi tabanına (tSs.r) oturur; altta dalgalı yoğun katman, yamaçta sürüklenen bantlar. uYg: yoğunluk, yer sisi, bant, ışık hüzmesi
      vec4 sst(vec2 p){return textureLod(tSs,(p+${WS/2}.)/${WS}.,0.);}
      float vsis(vec3 o,vec3 r,float L){if(uSis<.01)return 0.;float s=0.,M=min(L,1500.),pt=0.,N=uLow>.5?3.:6.;vec2 rz=uT*vec2(.62,.34);for(int i=0;i<6;i++){if(float(i)>=N)break;float t1=M*pow((float(i)+1.)/N,1.6),dt=t1-pt;vec3 p=o+r*(pt+dt*.5);pt=t1;vec4 m=sst(p.xz);float y=max(p.y-mix(m.r,m.b,.74),0.);if(y>110.)continue;vec2 q=p.xz-rz;
        float n=vn(q*.0105+vec2(0.,uT*.004))*.62+(uLow>.5?.19:vn(q*.034-uT*.011+y*.03)*.38);float b=exp(-y/(6.+17.*uSis+26.*uSis*uSis))*(.08+2.3*smoothstep(.30,.74,n)*n)*(.55+1.0*m.g),yb=(y-24.-22.*(vn(q*.0043+7.)-.5))/8.;
        b+=exp(-yb*yb)*smoothstep(.42,.70,vn(q*.0068+3.+uT*.002))*uYg.z*1.5;s+=b*dt;}return s;}
      // dere, birikinti ve çayır üstünde diz boyu ince sis
      float hT(vec2 p){vec2 u=clamp((p+${WS/2}.)/${HC}.,1.,${HN-3}.),b=floor(u),f=u-b;ivec2 i=ivec2(b);return mix(mix(texelFetch(tHg,i,0).r,texelFetch(tHg,i+ivec2(1,0),0).r,f.x),mix(texelFetch(tHg,i+ivec2(0,1),0).r,texelFetch(tHg,i+ivec2(1,1),0).r,f.x),f.y);}
      float ysis(vec3 P,vec3 d,float L){if(uYg.y<.02||L<5.||L>420.)return 0.;float g=sst(P.xz).g;if(g<.05)return 0.;float h=max(P.y-hT(P.xz),0.);if(h>7.)return 0.;vec2 q=P.xz-uT*vec2(.42,.22);float n=smoothstep(.34,.80,vn(q*.045)*.6+vn(q*.13-uT*.03)*.4);return uYg.y*g*g*(.18+1.3*n)*exp(-h/1.15)*min(1.2/(abs(d.y)+.05),L*.4)*.075*smoothstep(5.,38.,L)*(1.-smoothstep(260.,420.,L));}
      float farS(vec3 o,vec3 r,float L){if(uHl<.01)return 0.;float s=0.,M=min(L,46.);for(int i=0;i<10;i++){float t=M*(float(i)+h21(gl_FragCoord.xy+uT))/10.;vec3 v=o+r*t-uHp;float l=length(v)+.01,c=dot(v/l,uHd);s+=smoothstep(.90,.985,c)/(1.+l*l*.03);}return s*M*.1*uHl;}
      // ekranda bulunamayan yansıma: göğün o yönü, önünde suyun durduğu yere göre kayan ağaç sırası
      vec3 cev(vec3 wp,vec3 R,float ag){vec3 s=uKp>.01?kapG(R):skyL(R);if(uKp<.5&&uHM>.5)s=mix(hdri(R),s,uKp*2.);if(ag<.01)return s;vec2 y=normalize(R.xz+1e-4),q=wp.xz+y*13.;float o=smoothstep(.12,.5,texture2D(tMN,((q+y*8.+${WS/2}.)/${NC}.+.5)/${NN}.).b)*ag;if(o<.01)return s;float an=atan(y.x,y.y)/6.2831853,kay=dot(wp.xz-uCam.xz,vec2(y.y,-y.x)),a=an*82.+kay;
       // iki sıra sivri tepeli ağaç: ön sıra koyu, arka sıra puslu; aralarından gök görünür
       vec3 g=skyL(vec3(0.,1.,0.)),uz=skyL(normalize(vec3(R.x,.08,R.z)))*.55;for(int i=1;i>=0;i--){float f=float(i),N=mix(26.,38.,f),w=82./N,x=an*N+kay/w*mix(1.,.6,f)+f*7.3,c=floor(x),k=0.;for(int j=-1;j<2;j++){float id=c+float(j);vec3 r=sH3(vec2(mod(id,N),f*7.+3.));if(r.z>o*1.25)continue;float e=abs(x-id-.5-(r.x-.5)*.7),t=(.45+.75*r.y)*mix(1.,.72,f);k=max(k,smoothstep(.10,-.06,R.y-t*(1.-e/mix(.50,.78,r.x))-(vn(vec2(a*5.,R.y*26.))-.5)*.13));}
        s=mix(s,mix(g*vec3(.13,.165,.115),uz,f*.55)*(.75+.5*vn(vec2(a*2.3,R.y*15.))),k*.94);}
       return mix(s,g*vec3(.12,.135,.10),smoothstep(.16,.02,R.y)*o*.8);}
      void main(){float z=texture2D(tDepth,vUv).r;vec4 C4=texture2D(tC,vUv);vec3 c=C4.rgb;vec4 v4=uPI*vec4(vUv*2.-1.,1.,1.);vec3 v=v4.xyz/v4.w;vec3 d=normalize((vec4(normalize(v),0.)*uV).xyz);
      float mu=max(dot(d,uSun),0.);
      float L=1.;bool ke=false;if(C4.a<.96){vec4 q=vec4(texture2D(tDepth,vUv+vec2(uPx.x,0.)).r,texture2D(tDepth,vUv-vec2(uPx.x,0.)).r,texture2D(tDepth,vUv+vec2(0.,uPx.y)).r,texture2D(tDepth,vUv-vec2(0.,uPx.y)).r);ke=max(max(q.x,q.y),max(q.z,q.w))>=.9999998;}vec3 vb=vec3(0.);
      if(uVol>.5){L=0.;for(int i=0;i<9;i++)L+=texture2D(tVol,vUv+(vec2(mod(float(i),3.),float(i/3))-1.)*uPx*2.).r;L/=9.;}
      if(z>=.9999998){vec3 s=skyL(d);if(uKp<.99&&uHM>.01&&d.y>-.02)s=mix(s,hdri(d),uHM);s+=uSunC*smoothstep(.99982,.99994,mu)*30.*(1.-uCloud*.9)*step(.0,d.y);
        if(d.y>.0&&uHM<.99){vec3 s0=s;vec2 q=d.xz/(d.y+.09)*1.1+uT*.0035;float n=fb(q),n2=uLow>.5?n-.05:fb(q+uSun.xz*.22);float cv=mix(.68,.26,uCloud),a=smoothstep(cv,cv+.3,n);
          float lit=clamp(.62+(n-n2)*2.6,0.,1.);vec3 amb=skyL(normalize(vec3(d.x,.7,d.z)))*1.5;vec3 cc=amb*mix(1.,.55,uCloud)+uSunC*.13*lit*(1.+5.*pow(mu,14.));cc*=mix(1.,.55,a*uCloud);
          a*=smoothstep(.0,.16,d.y)*.96;s=mix(s,cc,a);
          float st=step(.9985,h21(floor(d.xz/(d.y+.3)*260.)));s+=st*(1.-uDay)*.22*(1.-a)*smoothstep(.05,.3,d.y);s=mix(s,s0,uHM);}
        if(uKp>.01)s=mix(s,kapG(d),uKp);s=daglar(d,s);{float o=vsis(uCam,d,900.)*(.0008+.0058*uSis*uSis)*uYg.x;s=mix(s,skyL(normalize(vec3(d.x,.05,d.z))),(1.-exp(-o))*(1.-smoothstep(.02,.34,d.y)));}s+=vec3(1.,.86,.62)*farS(uCam,d,60.);
        c=s*(1.-clamp(C4.a,0.,1.))+C4.rgb;
      }else{float dist=lin(z)*length(v)/-v.z;
        if(ke)c+=(uHM>.5&&uKp<.5?hdri(d):skyL(d))*(1.-C4.a);else if(C4.a<.95){ // ekran uzayı yansıma: su birikintisi, nehir ve ıslak çamur filmi
          float k=1.-C4.a,su=smoothstep(.55,.85,k);if(su>.01||uSSR>.5&&uLow<.5&&dist<45.){
          vec3 wp=uCam+d*dist,n=vec3(0.,1.,0.);float ak=1.-smoothstep(.25,.6,abs(wp.y-textureLod(tBl,((wp.xz+${WS/2}.)/${BC}.+.5)/${BN}.,0.).w));if(su>.01){vec3 e=suEg(wp.xz,dist,ak);n=normalize(vec3(e.x,1.,e.y));}
          if(su<.99){vec3 p0=vpos(vUv),a=vpos(vUv+vec2(uPx.x,0.))-p0,b=p0-vpos(vUv-vec2(uPx.x,0.)),e=vpos(vUv+vec2(0.,uPx.y))-p0,f=p0-vpos(vUv-vec2(0.,uPx.y));vec3 g=normalize((vec4(cross(abs(a.z)<abs(b.z)?a:b,abs(e.z)<abs(f.z)?e:f),0.)*uV).xyz);g+=vec3(vn(wp.xz*23.)-.5,0.,vn(wp.zx*21.+4.)-.5)*.30;n=normalize(mix(g,n,su));}
          vec3 R=reflect(d,n);R=normalize(vec3(R.x,max(abs(R.y),.015),R.z));float F=.07+.93*pow(1.-max(dot(n,-d),0.),3.3),e=0.,ac=1.;vec3 h=vec3(0.);
          if(uSSR>.5){vec3 rv=(uV*vec4(R,0.)).xyz,p=v/-v.z*lin(z);float st=.10+dist*.010,M=su>.5?uAd:uAd*.5;vec2 hu=vec2(0.);p+=rv*st*(.35+.65*fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))));
           for(int i=0;i<28;i++){if(float(i)>=M)break;vec3 o=p;p+=rv*st;st*=uBu;if(p.z>-.1)break;vec4 q=uP*vec4(p,1.);vec2 u=q.xy/q.w*.5+.5;if(u.x<0.||u.x>1.||u.y<0.||u.y>1.){ac=1.;break;}float zd=texture2D(tDepth,u).r,sd=lin(zd),df=-p.z-sd;ac=zd>=.9999998?0.:1.;
            if(df>0.&&df<st*2.2+.3){vec3 a=o,b=p;hu=u;for(int j=0;j<5;j++){vec3 m=(a+b)*.5;vec4 w=uP*vec4(m,1.);vec2 g=w.xy/w.w*.5+.5;if(-m.z>lin(texture2D(tDepth,g).r)){b=m;hu=g;}else a=m;}
             vec2 g=smoothstep(vec2(0.),vec2(.09),hu)*smoothstep(vec2(0.),vec2(.09),1.-hu);e=g.x*g.y;h=min(texture2D(tC,hu).rgb,vec3(9.));float hd=length(b-v/-v.z*lin(z));h=mix(h,skyL(normalize(vec3(R.x,.06,R.z)))*.62,1.-exp(-hd*(uFog*1.3+.0045*uSis*uSis)));break;}}}
          if(su>.01){vec3 s=e<.99?cev(wp,R,mix(ac,1.,uSSR>.5?0.:1.)):vec3(0.);vec3 y=mix(s,h,e);float w=F*k*su;c=c*(1.-w)+y*w;}
          if(su<.99&&e>.01){vec3 y=skyL(R)*.55;float w=(.03+.5*F)*k*(1.-su)*e;c=max(c*.45,c+(h-y)*w);}}}
        if(uAO>.5){float a=0.,w=1e-4,dz=lin(z);for(int i=0;i<9;i++){vec2 q=texture2D(tAO,vUv+(vec2(mod(float(i),3.),float(i/3))-1.)*uPx*2.).rg;float k=max(1e-3,1.-abs(q.g-dz)/(.12+dz*.03));a+=q.r*k;w+=k;}a=max(a/w,.5);c*=mix(1.,a,.9*(uAO>1.5?smoothstep(1.8,2.8,abs(dz)):1.));}
        float y0=uCam.y,y1=uCam.y+d.y*dist,k=.0065;float dy=(y1-y0)*k;float od=uFog*dist*exp(-max(y0-8.,0.)*k)*(abs(dy)>1e-3?(1.-exp(-dy))/dy:1.);
        od+=smoothstep(2350.,3100.,dist)*5.;/* çizim sınırındaki dağlar sise karışır */float od2=vsis(uCam,d,dist)*(.0014+.0130*uSis*uSis)*uYg.x*smoothstep(12.,130.,dist)+ysis(uCam+d*dist,d,dist);float t=exp(-od-od2);vec3 e=exp(-od*vec3(.75,1.,1.35)-od2);vec3 fd=normalize(vec3(d.x,max(d.y,.02)+.035,d.z));vec3 ins=skyL(fd);
        c=c*mix(vec3(t),e,.6)+ins*(1.-t)*mix(vec3(.60,.67,.70),vec3(1.),smoothstep(90.,900.,dist))*mix(1.,L,.25);vb=uSunC*(uHF*(pow(mu,6.)*.8+.12+pow(mu,40.)*1.6))*(1.-exp(-dist*uVF))*mix(.7,1.,L);c+=vb+vec3(1.,.86,.62)*farS(uCam,d,dist);}
      // kapalı havada ağaç tepelerindeki açıklıklardan süzülen yumuşak ışık: dünya uzayında sabit hüzmeler, sisle birlikte görünür
      if(uHz>.5&&z<.9999998&&uSis>.04&&uKr<.9){float ds=lin(z)*length(v)/-v.z;if(ds>9.){vec2 ey=uSun.xz/max(uSun.y,.5);float dm=min(ds,80.),j=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))),s=0.;
       for(int i=0;i<7;i++){if(float(i)>=uHz)break;float a=(float(i)+j)/uHz;vec3 p=uCam+d*mix(7.,dm,a);vec2 g=p.xz-ey*p.y;float n=texture2D(tSn,g*.0165).r*.62+texture2D(tSn,g.yx*.052+.3).g*.38;s+=smoothstep(.52,.70,n)*smoothstep(.10,.45,texture2D(tMN,((p.xz+${WS/2}.)/${NC}.+.5)/${NN}.).b);}
       float si=s/uHz*(1.-exp(-(dm-7.)*.022))*(.30+.70*pow(dot(d,uSun)*.5+.5,2.))*smoothstep(.02,.22,uSun.y)*min(1.,.35+uSis)*uYg.w;c+=(skyL(vec3(0.,1.,0.))*vec3(1.10,1.02,.88)+uSunC*.02)*si*1.05;}}
      if(z>=.9999998)c+=uSunC*uHF*(pow(mu,6.)*.8+.12+pow(mu,40.)*1.6)*mix(.7,1.,L)*(1.-exp(-uVF*160.))*(1.-smoothstep(.0,.5,d.y));
      gl_FragColor=vec4(min(c,vec3(60.)),1.);}`,{...U,tBl:GU.tBl,tC:{value:null},tAO:{value:null},tVol:{value:null},uP:{value:cam.projectionMatrix},uSSR:{value:1},uHz:{value:5},uAd:{value:26},uBu:{value:1.19},uVol:{value:1},uHM:{value:1},uVF:{value:.01},...Sky.hu,tSky:{value:Sky.rt.texture},uPx:V2(),uV:{value:cam.matrixWorldInverse},uSun:{value:Sky.sun},uSunC:{value:V3()},uCam:{value:cam.position},uFog:{value:.0011},uT:{value:0},uCloud:{value:.4},uAO:{value:1},uDay:{value:1},uHF:{value:.05},uLow:{value:0},uKp:{value:0},uSis:{value:.3},uSisY:GU.uSisY,...Dalga.U(),tMN:GU.tMN,tHg:GU.tH,tSs:GU.tSs,uYg:GU.uYg,uGk:{value:1},uKr:GU.uKar,uHp:{value:V3()},uHd:{value:V3(0,0,1)},uHl:{value:0}});
    // hacimsel ışık: gölge haritası boyunca ışın yürüyüşü
    this.mVol=SM(com+`\n#include <packing>
      uniform sampler2D tSh;uniform mat4 uSM,uCW;void main(){vec3 v=vpos(vUv);float d=min(length(v),62.);vec3 r=normalize(v);float j=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))),s=0.;
      for(int i=0;i<14;i++){float a=(float(i)+j)/14.;a*=a*.6+.4;vec4 q=uSM*(uCW*vec4(r*d*a,1.));vec3 p=q.xyz/q.w;s+=(p.x<0.||p.x>1.||p.y<0.||p.y>1.||p.z>1.)?.85:step(p.z-.0006,unpackRGBAToDepth(texture2D(tSh,p.xy)));}
      gl_FragColor=vec4(s/14.);}`,{...U,tSh:{value:null},uSM:{value:new THREE.Matrix4()},uCW:{value:cam.matrixWorld}});
    // hareket bulanıklığı: kamera hızından; sürülen araç kutuları net kalır
    this.mMB=SM(com+`uniform sampler2D tC;uniform mat4 uCW,uPV,uB[2];uniform vec3 uBH[2];uniform float uK,uCap;void main(){vec3 v=vpos(vUv);vec4 w=uCW*vec4(v,1.);vec3 c=texture2D(tC,vUv).rgb;for(int i=0;i<2;i++){vec3 q=abs((uB[i]*w).xyz);if(q.x<uBH[i].x&&q.y<uBH[i].y&&q.z<uBH[i].z){gl_FragColor=vec4(c,1.);return;}}
      vec4 q=uPV*w;vec2 d=(vUv-(q.xy/q.w*.5+.5))*uK;float l=length(d);if(q.w<=0.||l<.0008){gl_FragColor=vec4(c,1.);return;}d*=min(1.,uCap/l);float j=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))-.5;vec3 s=vec3(0.);float n=0.;for(int i=0;i<8;i++){vec2 u=vUv+d*((float(i)+.5+j)/8.-.5);float k=step(lin(texture2D(tDepth,vUv).r)*.5-1.,lin(texture2D(tDepth,u).r));s+=texture2D(tC,u).rgb*k;n+=k;}gl_FragColor=vec4(n>0.?s/n:c,1.);}`,{...U,tC:{value:null},uCW:{value:cam.matrixWorld},uPV:{value:new THREE.Matrix4()},uB:{value:[new THREE.Matrix4(),new THREE.Matrix4()]},uBH:{value:[V3(),V3()]},uK:{value:1},uCap:{value:.01}});this.pv=new THREE.Matrix4();
    this.mBr=SM(`varying vec2 vUv;uniform sampler2D tC;uniform vec2 uPx;uniform float uE;void main(){vec3 s=vec3(0.);for(int i=0;i<4;i++){vec3 c=min(texture2D(tC,vUv+(vec2(mod(float(i),2.),float(i/2))-.5)*uPx).rgb*uE,vec3(14.));s+=c*smoothstep(.85,2.2,max(c.r,max(c.g,c.b)));}gl_FragColor=vec4(s*.25,1.);}`,{tC:{value:null},uPx:V2(),uE:{value:1}});
    this.mBl=SM(`varying vec2 vUv;uniform sampler2D tC;uniform vec2 uD;void main(){vec3 s=texture2D(tC,vUv).rgb*.2;s+=(texture2D(tC,vUv+uD*1.4).rgb+texture2D(tC,vUv-uD*1.4).rgb)*.2;s+=(texture2D(tC,vUv+uD*3.3).rgb+texture2D(tC,vUv-uD*3.3).rgb)*.13;s+=(texture2D(tC,vUv+uD*6.).rgb+texture2D(tC,vUv-uD*6.).rgb)*.07;gl_FragColor=vec4(s,1.);}`,{tC:{value:null},uD:V2()});
    this.mRay=SM(`varying vec2 vUv;uniform sampler2D tC;uniform vec2 uS;uniform float uK;void main(){vec2 d=(uS-vUv)/16.;vec2 u=vUv;vec3 s=vec3(0.);float w=1.;for(int i=0;i<16;i++){s+=texture2D(tC,u).rgb*w;u+=d;w*=.93;}gl_FragColor=vec4(s*.05*uK,1.);}`,{tC:{value:null},uS:V2(),uK:{value:0}});
    this.mF=SM(`varying vec2 vUv;uniform sampler2D tC,tB,tR;uniform vec2 uPx;uniform float uE,uSh,uSat,uCon,uVig,uT,uB,uWet,uAs,uCam;uniform sampler2D tD;uniform vec2 uNF;uniform vec3 uLift,uGam,uGain,uTint;
      vec3 aces(vec3 x){const mat3 a=mat3(.59719,.076,.0284,.35458,.90834,.13383,.04823,.01566,.83777),b=mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602);x=a*x;x=(x*(x+.0245786)-.000090537)/(x*(.983729*x+.432951)+.238081);return clamp(b*x,0.,1.);}
      float L(vec3 c){return dot(c,vec3(.3,.59,.11));}vec3 S(vec2 u){vec3 c=texture2D(tC,u).rgb;return c/(1.+L(c));}
      // camda / mercekte biriken gerçek su damlaları: kendi içinde ters görüntü kırar, bazıları süzülüp iz bırakır
      vec3 h3(vec2 p){vec3 a=fract(vec3(p.xyx)*vec3(.1031,.11369,.13787));a+=dot(a,a.yzx+19.19);return fract((a.xxy+a.yzz)*a.zyx);}
      vec3 yk=vec3(0.);
      vec3 dam(vec2 p,float N,float yg,float hz){vec2 g=p*N,id=floor(g);vec3 h=h3(id+N);float t=uT*hz+h.z*7.,n=floor(t),f=fract(t);h=h3(id+N+n*3.7);if(h.z>yg)return vec3(0.);vec2 q=fract(g)-.5-(h.xy-.5)*.5;float R=mix(.09,.27,h.z/max(yg,.01))*smoothstep(0.,.06,f)*(1.-smoothstep(.55,1.,f)*.75);q.x*=1.+.25*sin(h.x*9.+q.y*9.);float d=length(q*vec2(1.,.86));return vec3(q/max(R,.01),1.)*smoothstep(R,R*.86,d);}
      vec3 suz(vec2 p,float N,float yg){float x=p.x*N,i=floor(x);vec3 h=h3(vec2(i,N));float t=uT*(.10+.12*h.x)+h.y*9.,n=floor(t),f=fract(t);h=h3(vec2(i,N+n));if(h.z>yg)return vec3(0.);float y=1.12-1.3*(f+.05*sin(f*31.+h.x*6.)),cx=.5+(h.x-.5)*.5+.07*sin(p.y*17.+h.y*6.);vec2 q=vec2(fract(x)-cx,(p.y-y)*N);float d=length(q*vec2(1.,q.y>0.?.55:.95)),R=.17+.09*h.y;vec3 o=vec3(q/R,1.)*smoothstep(R,R*.82,d);
        float iz=step(0.,q.y)*smoothstep(3.6,.2,q.y);vec2 k=vec2(fract(x)-cx,fract(p.y*N*2.2)-.5);float r2=.05+.07*h3(vec2(i,floor(p.y*N*2.2))).x;vec3 z=vec3(k/r2,1.)*smoothstep(r2,r2*.7,length(k))*iz;return o.z>z.z?o:z;}
      void main(){vec2 u=vUv;float sb=0.;if(uWet>.02){float ok=1.;if(uCam>.5){float z=texture2D(tD,u).r*2.-1.;ok=step(2.4,2.*uNF.x*uNF.y/(uNF.y+uNF.x-z*(uNF.y-uNF.x)));}if(ok>.5){vec2 p=vec2(u.x*uAs,u.y);vec3 a=dam(p,17.,.07*uWet,.16),b=dam(p+3.1,30.,.2*uWet,.22),e=suz(p,19.,.2*uWet);vec3 k=e.z>.05?e:a.z>b.z?a:b;if(k.z>.01){float r=length(k.xy);sb=k.z;u=clamp(mix(u,u-k.xy*vec2(1./uAs,1.)*mix(.05,.085,r)*(.5+r),k.z),.002,.998);sb*=1.;yk=k;}}}
      vec3 c=texture2D(tC,u).rgb;vec3 a=S(u+uPx*vec2(-.6,-.6)),b=S(u+uPx*vec2(.6,-.6)),e=S(u+uPx*vec2(-.6,.6)),f=S(u+uPx*vec2(.6,.6));vec3 m=c/(1.+L(c));float la=L(a),lb=L(b),le=L(e),lf=L(f),lm=L(m),mn=min(lm,min(min(la,lb),min(le,lf))),mx=max(lm,max(max(la,lb),max(le,lf)));
      if(mx-mn>max(.06,mx*.2)){vec2 d=vec2(-((la+lb)-(le+lf)),(la+le)-(lb+lf));float r=max((la+lb+le+lf)*.03,.004);d=clamp(d/(min(abs(d.x),abs(d.y))+r),-3.,3.)*uPx;vec3 A=.5*(S(u+d*(1./3.-.5))+S(u+d*(2./3.-.5))),B=A*.5+.25*(S(u-d*.5)+S(u+d*.5));float lB=L(B);m=lB<mn||lB>mx?A:B;}else m=max(m+(m-(a+b+e+f)*.25)*uSh,m*.6);
      c=m/max(1.-L(m),.004);c*=uE;if(sb>0.){float r=length(yk.xy);c*=mix(1.,1.12-.5*smoothstep(.55,1.,r)*step(yk.y,.35)-.2*smoothstep(.7,1.,r),sb);c+=sb*(.55*smoothstep(.3,.0,length(yk.xy-vec2(-.35,.42)))+.12*smoothstep(.6,1.,r)*step(yk.y,-.2))*dot(c,vec3(.4))+0.;}
      c+=texture2D(tB,u).rgb*uB+texture2D(tR,u).rgb;c*=uTint;c=aces(c*1.25);
      float l=dot(c,vec3(.2126,.7152,.0722));c=mix(vec3(l),c,uSat);c=c*uGain+uLift*(1.-c);c=pow(max(c,0.),1./uGam);
      c=pow(c,vec3(1./2.2));c=mix(vec3(.45),c,uCon);vec2 q=vUv-.5;c*=1.-uVig*smoothstep(.12,.62,dot(q,q)*1.35);
      c+=(fract(sin(dot(gl_FragCoord.xy+uT*61.,vec2(12.9898,78.233)))*43758.5453)-.5)*.004;gl_FragColor=vec4(c,1.);}`,
      {tC:{value:null},tB:{value:null},tR:{value:null},uPx:V2(),uE:{value:1},uSh:{value:.4},uSat:{value:1},uCon:{value:1},uVig:{value:.3},uT:{value:0},uB:{value:.09},uWet:{value:0},uAs:{value:2},uCam:{value:0},tD:this.tD,uNF:{value:this.nf},uLift:{value:V3()},uGam:{value:V3(1,1,1)},uGain:{value:V3(1,1,1)},uTint:{value:V3(1,1,1)}});
    // kenara duyarlı büyütme (AMD FSR 1 EASU yöntemi, MIT): düşük çözünürlükte çizilen kareyi ekran boyuna bulandırmadan çıkarır
    this.mUp=SM(`varying vec2 vUv;uniform sampler2D tC;uniform vec2 uR;vec2 di=vec2(0.);float le=0.;
      float lu(vec3 c){return c.b*.5+c.r*.5+c.g;}vec3 T(ivec2 p){return texelFetch(tC,clamp(p,ivec2(0),ivec2(uR)-1),0).rgb;}
      void yon(float w,float A,float B,float C,float D,float E){float x=D-B,l=clamp(abs(x)/max(max(abs(D-C),abs(C-B)),1e-5),0.,1.);di.x+=x*w;le+=l*l*w;float y=E-A;l=clamp(abs(y)/max(max(abs(E-C),abs(C-A)),1e-5),0.,1.);di.y+=y*w;le+=l*l*w;}
      vec4 tap(vec2 o,vec3 c,vec2 l2,float lob,float cl){vec2 v=vec2(o.x*di.x+o.y*di.y,o.y*di.x-o.x*di.y)*l2;float d=min(dot(v,v),cl),b=.4*d-1.,a=lob*d-1.;b*=b;a*=a;b=1.5625*b-.5625;float w=a*b;return vec4(c*w,w);}
      void main(){vec2 pp=vUv*uR-.5,f0=floor(pp);pp-=f0;ivec2 q=ivec2(f0);vec3 b=T(q+ivec2(0,-1)),c=T(q+ivec2(1,-1)),e=T(q+ivec2(-1,0)),f=T(q),g=T(q+ivec2(1,0)),h=T(q+ivec2(2,0)),i=T(q+ivec2(-1,1)),j=T(q+ivec2(0,1)),k=T(q+ivec2(1,1)),l=T(q+ivec2(2,1)),n=T(q+ivec2(0,2)),o=T(q+ivec2(1,2));
       float bL=lu(b),cL=lu(c),eL=lu(e),fL=lu(f),gL=lu(g),hL=lu(h),iL=lu(i),jL=lu(j),kL=lu(k),lL=lu(l),nL=lu(n),oL=lu(o);
       yon((1.-pp.x)*(1.-pp.y),bL,eL,fL,gL,jL);yon(pp.x*(1.-pp.y),cL,fL,gL,hL,kL);yon((1.-pp.x)*pp.y,fL,iL,jL,kL,nL);yon(pp.x*pp.y,gL,jL,kL,lL,oL);
       float dr=dot(di,di);if(dr<3.05e-5)di=vec2(1.,0.);else di*=inversesqrt(dr);le*=.5;le*=le;float sg=1./max(abs(di.x),abs(di.y));vec2 l2=vec2(1.+(sg-1.)*le,1.-.5*le);float lob=.5-.29*le,cl=1./lob;
       vec4 s=tap(vec2(0.,-1.)-pp,b,l2,lob,cl)+tap(vec2(1.,-1.)-pp,c,l2,lob,cl)+tap(vec2(-1.,1.)-pp,i,l2,lob,cl)+tap(vec2(0.,1.)-pp,j,l2,lob,cl)+tap(-pp,f,l2,lob,cl)+tap(vec2(-1.,0.)-pp,e,l2,lob,cl)+tap(vec2(1.,1.)-pp,k,l2,lob,cl)+tap(vec2(2.,1.)-pp,l,l2,lob,cl)+tap(vec2(2.,0.)-pp,h,l2,lob,cl)+tap(vec2(1.,0.)-pp,g,l2,lob,cl)+tap(vec2(1.,2.)-pp,o,l2,lob,cl)+tap(vec2(0.,2.)-pp,n,l2,lob,cl);
       gl_FragColor=vec4(clamp(s.rgb/s.w,min(min(f,g),min(j,k)),max(max(f,g),max(j,k))),1.);}`,{tC:{value:null},uR:{value:new THREE.Vector2()}});
    this.setGrade(this.grade)},
  bulan:'yok',setBulan(b){this.bulan=['yok','az','cok'].includes(b)?b:'yok';this.mb=this.bulan!='yok'},
  setGrade(g){this.grade=GRADES[g]?g:'dogal';const G=GRADES[this.grade],u=this.mF.uniforms;u.uLift.value.set(...G.lift);u.uGam.value.set(...G.gam);u.uGain.value.set(...G.gain);u.uTint.value.set(...G.tint);u.uSat.value=G.sat;u.uCon.value=G.con;u.uVig.value=G.vig},
  size(w,h,ms){for(const k of['a','b','c','o','q','p','s','v','f'])this[k]?.dispose();w=Math.max(16,w|0);h=Math.max(16,h|0);this.w=w;this.h=h;const HF=THREE.HalfFloatType,L=THREE.LinearFilter,o={type:HF,depthBuffer:false,minFilter:L,magFilter:L};
    this.a=new THREE.WebGLRenderTarget(w,h,{type:HF,samples:ms,minFilter:L,magFilter:L});this.a.depthTexture=new THREE.DepthTexture(w,h,THREE.UnsignedIntType);
    this.b=new THREE.WebGLRenderTarget(w,h,o);this.f=new THREE.WebGLRenderTarget(w,h,{depthBuffer:false,minFilter:L,magFilter:L,generateMipmaps:false});this.o=new THREE.WebGLRenderTarget(G.q=='ultra'?w:w>>1,G.q=='ultra'?h:h>>1,{type:HF,depthBuffer:false,minFilter:L});
    this.c=new THREE.WebGLRenderTarget(w,h,o);this.v=new THREE.WebGLRenderTarget(w>>1,h>>1,{depthBuffer:false,minFilter:L});const w4=w>>2,h4=h>>2;this.q=new THREE.WebGLRenderTarget(w4,h4,o);this.p=new THREE.WebGLRenderTarget(w4,h4,o);this.s=new THREE.WebGLRenderTarget(w4,h4,o);
    this.tD.value=this.a.depthTexture;Particles.mat.uniforms.tDepth.value=this.a.depthTexture},
  render(scene,fx,t){const r=this.r,c=this.cam;this.nf.set(c.near,c.far);r.setRenderTarget(this.a);r.setClearColor(0,0);r.clear();r.render(scene,c);
    if(this.ao){this.mAO.uniforms.uPx.value.set(2/this.w,2/this.h);this.mAO.uniforms.uAn.value=this.az?6:9;this.mAO.uniforms.uPr.value=.5*c.projectionMatrix.elements[5];pass(r,this.mAO,this.o)}
    const sh=this.sun?.shadow,vol=this.vol&&sh?.map&&Sky.up>.02;if(vol){const q=this.mVol.uniforms;q.tSh.value=sh.map.texture;q.uSM.value.copy(sh.matrix);pass(r,this.mVol,this.v)}
    let u=this.mComp.uniforms;u.uVol.value=vol?1:0;u.tVol.value=this.v.texture;u.uSSR.value=this.ssr?1:0;u.uHz.value=G.q=='dusuk'?0:G.q=='orta'?4:7;u.uAd.value=this.az?13:26;u.uBu.value=this.az?1.42:1.19;u.uHM.value=Sky.hm;u.uVF.value=.006+.014*sstep(.4,.05,Sky.sun.y)+.01*W.wet*(1-Sky.cloud);u.uHF.value=.05+.07*sstep(.45,.08,Sky.sun.y);u.tC.value=this.a.texture;u.tAO.value=this.o.texture;u.uPx.value.set(1/this.w,1/this.h);u.uAO.value=this.ao?((G.veh||G.yolcu)&&G.cam=='ic'?2:1):0;/* kabin içi: gölgesi modele pişmiş */u.uT.value=t;u.uCloud.value=Sky.cloud;u.uDay.value=Sky.day;u.uSunC.value.set(Sky.col.r,Sky.col.g,Sky.col.b).multiplyScalar(Sky.I);u.uFog.value=.00048+.00105*Sky.cloud*Sky.cloud+.0009*sstep(.35,.0,Sky.sun.y);u.uLow.value=this.az?1:0;u.uKp.value=Sky.kp;u.uSis.value=Hava.ek??Hava.sis;u.uGk.value=Sky.gk;{const h=Main.hl,k=h.intensity>0?h.intensity/1500*(.030*Hava.sis+.014*W.rain+.010*Hava.yag+.004*GU.uNight.value)*(1+GU.uNight.value*-.55)*(.25+.75*Math.max(GU.uNight.value,Hava.kp()*.5)):0;u.uHl.value=G.cam=='ic'?k*.4:k;u.uHp.value.copy(h.position);u.uHd.value.copy(h.target.position).sub(h.position).normalize()}pass(r,this.mComp,this.b);Hava.ton(this.mF.uniforms,GRADES[this.grade]);
    r.setRenderTarget(this.b);r.autoClear=false;r.render(fx,c);r.autoClear=true;
    let B=this.b;const vp=_m1.multiplyMatrices(c.projectionMatrix,c.matrixWorldInverse);if(this.mb&&this.pvOk&&this.speed>2.2&&!G.paused){const q=this.mMB.uniforms;q.tC.value=this.b.texture;q.uPV.value.copy(this.pv);q.uK.value=clamp((1/48)/Math.max(this.dt,.008),0,1.8)*(this.bulan=='cok'?1:.35);q.uCap.value=this.bulan=='cok'?.03:.01;pass(r,this.mMB,this.c);B=this.c}this.pv.copy(vp);this.pvOk=true;
    this.son(B,this.exp,t)},
  // ana menü: sis, hacim ve arazi etkisi olmadan salon
  salon(sc,c,t){const r=this.r;this.mG=this.mG||SM(`varying vec2 vUv;uniform sampler2D tC,tAO,tDepth;uniform vec2 uNF,uPx;void main(){vec4 c=texture2D(tC,vUv);float z=texture2D(tDepth,vUv).r*2.-1.,dz=2.*uNF.x*uNF.y/(uNF.y+uNF.x-z*(uNF.y-uNF.x)),a=0.,w=1e-4;for(int i=0;i<25;i++){vec2 q=texture2D(tAO,vUv+(vec2(mod(float(i),5.),float(i/5))-2.)*uPx*2.).rg;float k=max(1e-3,1.-abs(q.g-dz)/(.1+dz*.02));a+=q.r*k;w+=k;}gl_FragColor=vec4(c.rgb*mix(1.,a/w,.8),1.);}`,{tC:{value:null},tAO:{value:null},tDepth:this.tD,uNF:{value:this.nf},uPx:{value:new THREE.Vector2()}});this.nf.set(c.near,c.far);this.P.value=c.projectionMatrixInverse;r.setRenderTarget(this.a);r.setClearColor(0,0);r.clear();r.render(sc,c);let B=this.a;if(this.ao){this.mAO.uniforms.uPx.value.set(2/this.w,2/this.h);this.mAO.uniforms.uPr.value=.5*c.projectionMatrix.elements[5];pass(r,this.mAO,this.o);this.mG.uniforms.uPx.value.set(1/this.w,1/this.h);this.mG.uniforms.tC.value=this.a.texture;this.mG.uniforms.tAO.value=this.o.texture;pass(r,this.mG,this.b);B=this.b}
    const g=this.grade;this.setGrade('menu');const k=this.cam;this.cam=c;this.son(B,.9,t,1);this.cam=k;this.setGrade(g);this.P.value=k.projectionMatrixInverse},
  son(B,E,t,ic){const r=this.r,c=this.cam,f=this.mF.uniforms;
    if(this.bloom){this.mBr.uniforms.tC.value=B.texture;this.mBr.uniforms.uPx.value.set(2/this.w,2/this.h);this.mBr.uniforms.uE.value=E;pass(r,this.mBr,this.q);
      const s=_v1.copy(Sky.sun).multiplyScalar(1000).add(c.position).project(c),ok=s.z<1&&Math.abs(s.x)<1.4&&Math.abs(s.y)<1.4?1-sstep(.8,1.4,Math.max(Math.abs(s.x),Math.abs(s.y))):0;
      this.mRay.uniforms.tC.value=this.q.texture;this.mRay.uniforms.uS.value.set(s.x*.5+.5,s.y*.5+.5);this.mRay.uniforms.uK.value=ic?0:ok*.55*Sky.up;pass(r,this.mRay,this.s);
      const b=this.mBl.uniforms;for(let i=0;i<2;i++){const k=1+i*1.6;b.tC.value=this.q.texture;b.uD.value.set(4*k/this.w,0);pass(r,this.mBl,this.p);b.tC.value=this.p.texture;b.uD.value.set(0,4*k/this.h);pass(r,this.mBl,this.q)}
      f.tB.value=this.q.texture;f.tR.value=this.s.texture;f.uB.value=.1}
    else{f.uB.value=0;if(!this.zero){this.zero=new THREE.DataTexture(new Uint8Array(4),1,1);this.zero.needsUpdate=true}f.tB.value=f.tR.value=this.zero}
    f.tC.value=B.texture;f.uPx.value.set(1/this.w,1/this.h);f.uE.value=E;f.uT.value=t%997;f.uAs.value=this.w/this.h;f.uCam.value=(G.veh||G.yolcu)&&G.cam=='ic'?1:0;f.uWet.value=!ic&&G.state=='oyun'&&f.uCam.value?W.rain*(1-Dis.ic):0;f.uSh.value=(this.sharp||.4)*(this.keskin||1);const k=r.domElement;if(this.w>=k.width*.985)pass(r,this.mF,null);else{pass(r,this.mF,this.f);const q=this.mUp.uniforms;q.tC.value=this.f.texture;q.uR.value.set(this.w,this.h);pass(r,this.mUp,null)}}
};
