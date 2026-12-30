'use strict';
// ---- Yapı: çalışma anında parça modelleme (araç malzemesi: köşe rengi, pürüz/metal, doku katmanı, ışık/boya bayrağı) ----
// m: {c:[r,g,b] doğrusal, r: pürüz, m: metal, ly: doku katmanı (0 yok), fl: bayrak (1 boya)}
class Yapi{constructor(){this.p=[];this.n=[];this.c=[];this.u=[];this.v=[];this.golge=null}
  kose(p,n,m){const k=this.golge?this.golge(p,n):1;this.p.push(p.x,p.y,p.z);this.n.push(n.x,n.y,n.z);this.c.push(m.c[0]*k,m.c[1]*k,m.c[2]*k);this.u.push(m.r??.7,m.m??0);this.v.push((m.ly||0)/16,(m.fl||0)/16)}
  uc(a,b,c,m,na,nb,nc){if(!na){na=nb=nc=V3().subVectors(b,a).cross(V3().subVectors(c,a)).normalize()}this.kose(a,na,m);this.kose(b,nb,m);this.kose(c,nc,m)}
  dort(a,b,c,d,m,N){if(N){this.uc(a,b,c,m,N[0],N[1],N[2]);this.uc(a,c,d,m,N[0],N[2],N[3])}else{this.uc(a,b,c,m);this.uc(a,c,d,m)}}
  // pahlı kutu: merkez, boyut, pah, dönüş
  kutu(x,y,z,a,b,c,m,e=.008,rot){const M=new THREE.Matrix4();if(rot)M.makeRotationFromEuler(new THREE.Euler(...rot));M.setPosition(x,y,z);const h=[a/2,b/2,c/2];e=Math.min(e,...h.map(q=>q*.8));const P=(s,i)=>{const v=[0,0,0];for(let k=0;k<3;k++)v[k]=s[k]*(k==i?h[k]:h[k]-e);return V3(...v).applyMatrix4(M)},yon=(v)=>V3(...v).transformDirection(M);
    const dn=(L,n,mt)=>{const q=V3().subVectors(L[1],L[0]).cross(V3().subVectors(L[2],L[0]));if(q.dot(n)<0)L.reverse();for(let i=2;i<L.length;i++)this.uc(L[0],L[i-1],L[i],mt,n,n,n)};
    for(let i=0;i<3;i++)for(const s of[1,-1]){const j=(i+1)%3,k=(i+2)%3,o=(u,w)=>{const v=[0,0,0];v[i]=s;v[j]=u;v[k]=w;return P(v,i)},n=[0,0,0];n[i]=s;dn([o(1,1),o(-1,1),o(-1,-1),o(1,-1)],yon(n),m)}
    if(e>.001)for(let i=0;i<3;i++){const j=(i+1)%3,k=(i+2)%3;for(const s of[1,-1])for(const t of[1,-1]){const o=(f,w)=>{const v=[0,0,0];v[j]=s;v[k]=t;v[i]=w;return P(v,f)},n=[0,0,0];n[j]=s;n[k]=t;dn([o(j,1),o(j,-1),o(k,-1),o(k,1)],yon(n),m)}if(i==0)for(const a of[1,-1])for(const s of[1,-1])for(const t of[1,-1]){const v=[a,s,t];dn([P(v,0),P(v,1),P(v,2)],yon(v),m)}}return this}
  // yol boyunca boru; r sayı ya da t->r
  boru(P,r,m,k=10,kap=1){P=P.map(q=>q.isVector3?q:V3(...q));const n=P.length,R=[],T=i=>V3().subVectors(P[Math.min(n-1,i+1)],P[Math.max(0,i-1)]).normalize();let u=Math.abs(T(0).y)>.9?V3(1,0,0):V3(0,1,0);for(let i=0;i<n;i++){const t=T(i);u=u.clone().addScaledVector(t,-u.dot(t)).normalize();const w=V3().crossVectors(t,u),q=typeof r=='function'?r(i/(n-1)):r,L=[];for(let j=0;j<k;j++){const a=j/k*TAU,d=V3().addScaledVector(u,Math.cos(a)).addScaledVector(w,Math.sin(a));L.push([V3().copy(P[i]).addScaledVector(d,q),d])}R.push(L)}
    for(let i=0;i<n-1;i++)for(let j=0;j<k;j++){const l=(j+1)%k,a=R[i][j],b=R[i][l],c=R[i+1][l],d=R[i+1][j];this.dort(a[0],b[0],c[0],d[0],m,[a[1],b[1],c[1],d[1]])}if(kap)for(const[i,s]of[[0,-1],[n-1,1]]){const t=T(i).multiplyScalar(s);for(let j=0;j<k;j++){const a=R[i][j][0],b=R[i][(j+1)%k][0];s>0?this.uc(P[i],a,b,m,t,t,t):this.uc(P[i],b,a,m,t,t,t)}}return this}
  // yol: [[merkez,dışa,yana]] , kesit: kapalı [[a,b]]; kırık kenarlı
  supur(Y,K,m,kap=1){const n=K.length,R=Y.map(([p,a,b])=>K.map(([x,y])=>V3().copy(p).addScaledVector(a,x).addScaledVector(b,y)));for(let i=0;i<Y.length-1;i++)for(let j=0;j<n;j++){const l=(j+1)%n,a=R[i][j],b=R[i][l],c=R[i+1][l],d=R[i+1][j],nr=q=>{const e=[K[l][1]-K[j][1],-(K[l][0]-K[j][0])];return V3().addScaledVector(Y[q][1],e[0]).addScaledVector(Y[q][2],e[1]).normalize()},g=nr(i),h=nr(i+1),f=V3().subVectors(b,a).cross(V3().subVectors(c,a));if(f.dot(g)<0){g.negate();h.negate();}
      this.dort(a,b,c,d,m,[g,g,h,h])}if(kap)for(const i of[0,Y.length-1]){const L=THREE.ShapeUtils.triangulateShape(K.map(q=>new THREE.Vector2(...q)),[]),t=V3().subVectors(Y[i][0],Y[i?i-1:1][0]).normalize();for(const[a,b,c]of L){const A=R[i][a],B=R[i][b],C=R[i][c],q=V3().subVectors(B,A).cross(V3().subVectors(C,A));q.dot(t)<0?this.uc(A,C,B,m,t,t,t):this.uc(A,B,C,m,t,t,t)}}return this}
  // tornalanmış parça: profil [[yarıçap, boy]], eksen
  torna(L,m,x,y,z,ek='y',k=24){const E={x:[V3(0,1,0),V3(0,0,1),V3(1,0,0)],y:[V3(0,0,1),V3(1,0,0),V3(0,1,0)],z:[V3(1,0,0),V3(0,1,0),V3(0,0,1)]}[ek],o=V3(x,y,z),P=(q,a)=>V3().copy(o).addScaledVector(E[0],Math.cos(a)*q[0]).addScaledVector(E[1],Math.sin(a)*q[0]).addScaledVector(E[2],q[1]);
    for(let i=0;i<L.length-1;i++){const d=[L[i+1][1]-L[i][1],-(L[i+1][0]-L[i][0])],l=Math.hypot(...d)||1,N=a=>V3().addScaledVector(E[0],Math.cos(a)*d[0]/l).addScaledVector(E[1],Math.sin(a)*d[0]/l).addScaledVector(E[2],d[1]/l);for(let j=0;j<k;j++){const a=j/k*TAU,b=(j+1)/k*TAU,na=N(a),nb=N(b);this.dort(P(L[i],a),P(L[i],b),P(L[i+1],b),P(L[i+1],a),m,[na,nb,nb,na])}}return this}
  // x'i aynalayarak kopyala
  ayna(){const N=this.p.length/3;for(let i=0;i<N;i+=3)for(const j of[i,i+2,i+1]){this.p.push(-this.p[j*3],this.p[j*3+1],this.p[j*3+2]);this.n.push(-this.n[j*3],this.n[j*3+1],this.n[j*3+2]);this.c.push(this.c[j*3],this.c[j*3+1],this.c[j*3+2]);this.u.push(this.u[j*2],this.u[j*2+1]);const f=Math.round(this.v[j*2+1]*16);this.v.push(this.v[j*2],(f==4?5:f)/16)}return this}
  // hazır ağı düz üçgenlerle ekle; al(p0,p1,p2) yanlışsa atlanır, tasi(p) köşeyi yerinden oynatır
  ekle(g,al,tasi){const A=g.attributes,I=g.index?g.index.array:null,n=I?I.length:A.position.count,v=[V3(),V3(),V3()],q=(a,i,s)=>{const o=[];for(let j=0;j<s;j++)o.push(a?a.getComponent(i,j):0);return o};for(let i=0;i<n;i+=3){const t=[0,1,2].map(j=>I?I[i+j]:i+j);t.forEach((k,j)=>v[j].fromBufferAttribute(A.position,k));if(al&&!al(...v))continue;t.forEach((k,j)=>{tasi?.(v[j]);this.p.push(v[j].x,v[j].y,v[j].z);this.n.push(...q(A.normal,k,3));this.c.push(...q(A.color,k,3));this.u.push(...q(A.uv,k,2));this.v.push(...q(A.uv1,k,2))})}return this}
  ag(){const g=new THREE.BufferGeometry(),d=(n,a,s)=>g.setAttribute(n,new THREE.Float32BufferAttribute(a,s));d('position',this.p,3);d('normal',this.n,3);d('color',this.c,3);d('uv',this.u,2);d('uv1',this.v,2);g.setIndex([...Array(this.p.length/3).keys()]);return g}}
// ---- Uzun burunlu ve AI gövdeli çekicilerin eksik/kopuk parçaları: kabin altı, basamak, çamurluk, egzoz ----
const SMZ={sac:{c:[.030,.032,.035],r:.62,m:.35},kpl:{c:[.022,.023,.025],r:.55,m:0},galv:{c:[.36,.38,.39],r:.42,m:.85},alu:{c:[.50,.52,.54],r:.34,m:.9},krom:{c:[.78,.80,.82],r:.09,m:1},isi:{c:[.10,.095,.09],r:.5,m:.8},boya:{c:[.95,.95,.95],r:.36,m:.0,fl:1},last:{c:[.016,.016,.017],r:.88,m:0},beyaz:{c:[.62,.62,.6],r:.5,m:0},celik:{c:[.20,.21,.22],r:.4,m:.85}};
const Sasi={
  SIL:{ayi:[[.38,1.32,.45,1.42,2.24,3.02],[.88,1.13,1.45,3.4,1.84,2.14]],kuzey:[[.92,1.09,1.36,4.02,1.24,1.55]],kral:[[.90,1.25,1.05,3.75,2.35,2.675]]},
  // AI gövdesinden erimiş/boyası yanlış adaları at (tamamı kutunun içindeki üçgenler)
  sil(k,g){const K=this.SIL[k];if(!K)return g;const o=Kapi.ac_(g),p=o.A.indexOf('position'),of=o.S.slice(0,p).reduce((a,b)=>a+b,0),ic=(q,[x0,x1,y0,y1,z0,z1])=>{const x=Math.abs(o.M[q*o.st+of]),y=o.M[q*o.st+of+1],z=o.M[q*o.st+of+2];return x>x0&&x<x1&&y>y0&&y<y1&&z>z0&&z<z1},I=[];for(let i=0;i<o.ix.length;i+=3){const t=[o.ix[i],o.ix[i+1],o.ix[i+2]];if(!K.some(B=>t.every(q=>ic(q,B))))I.push(...t)}return Kapi.yap(o,[],I)},
  yay(z,y,r,a,b,n){const L=[];for(let i=0;i<=n;i++){const t=(a+(b-a)*i/n)*PI/180,d=V3(0,Math.sin(t),Math.cos(t));L.push([V3(0,y,z).addScaledVector(d,r),d,V3(1,0,0)])}return L},
  // yuvarlak arka çamurluk: içe kıvrık dudak, şasiye üç taşıyıcı
  camurluk(Y,z,r,a0=12,a1=168){const R=r+.085,L=this.yay(z,r,R,a0,a1,22);Y.supur(L,[[0,.61],[.012,.61],[.013,1.215],[.004,1.243],[-.034,1.245],[-.034,1.234],[-.002,1.231],[.001,1.21]],SMZ.kpl);for(const i of[2,11,20]){const[p,d]=L[i],q=V3().copy(p).addScaledVector(d,-.016);Y.boru([[.44,.99,z+(q.z-z)*.5],[.60,q.y,q.z],[1.20,q.y,q.z]],.014,SMZ.galv,7);for(const x of[.70,1.13])Y.torna([[0,.026],[.013,.026],[.013,.012]],SMZ.galv,x,q.y,q.z,'y',6)}return L},
  // şasi: eski köşeli çamurluklar çıkar, arka uç tekerin gerisine uzar
  duzelt(k,g){const t=TIRLAR[k],Y=new Yapi(),r=t.r,[a,b,c]=t.z,uz=Math.max(0,-c+r+.15-3.10),rd=v=>Math.min(...[b,c].map(z=>Math.abs(Math.hypot(v.y-.52,v.z-z)-.62))),cam=v=>Math.abs(v.x)>.59&&v.y>.5&&rd(v)<.05&&v.z>-3.09,flp=v=>Math.abs(v.x)>.5&&v.y<.82&&v.z<-3.09;
    Y.ekle(g,(p,q,s)=>!(r<.55&&cam(p)&&cam(q)&&cam(s))&&!(flp(p)&&flp(q)&&flp(s)),v=>{if(v.z<-2.95)v.z-=uz});const S=new Yapi(),ZT=-3.12-uz,ust=1.05;
    S.golge=(p,n)=>(n.y<-.3?.55:1)*lerp(.6,1,sstep(.3,1.1,p.y));
    for(const z of[b,c])this.camurluk(S,z,r);
    // paçalık: çamurluğun arka ucuna asılı, tekere değmez
    const zf=c-r-.115;S.kutu(.925,r+.17,zf-.005,.62,.05,.03,SMZ.sac,.006);S.kutu(.925,(r+.17+.26)/2,zf,.60,r-.09,.012,SMZ.last,.003);S.kutu(.925,.30,zf-.009,.44,.07,.004,SMZ.beyaz,.001);
    // şasi yanı: perçin sıraları ve köşebentler
    for(let z=ZT+.35;z<a-.7;z+=.62)for(const y of[.86,.98])S.torna([[0,.014],[.010,.013],[.014,.004],[.014,0]],SMZ.celik,.465,y,z,'x',6);
    // makas kulakları
    for(const z of[a,b,c])for(const d of[-.52,.52])S.kutu(.52,.78,z+d,.10,.20,.09,SMZ.sac,.012);
    S.ayna();S.golge=null;
    // beşinci tekerin kızakları
    S.kutu(0,1.075,-1.72,1.02,.05,.80,SMZ.sac,.01);for(const s of[1,-1])S.kutu(s*.34,1.14,-1.72,.10,.12,.34,SMZ.sac,.02);
    Y.p.push(...S.p);Y.n.push(...S.n);Y.c.push(...S.c);Y.u.push(...S.u);Y.v.push(...S.v);const h=Y.ag();h.name=g.name;return h},
  // kabin altı bağlantı parçaları: tırda ve kamyonda ortak
  ek(k){const f=this['ek_'+k];if(!f)return null;const Y=new Yapi();Y.golge=(p,n)=>(n.y<-.3?.5:1)*lerp(.62,1,sstep(.35,1.3,p.y));f.call(this,Y);return Y.ag()},
  // tel örgülü basamak: çerçeve + dişli sac
  basamak(Y,x,y,z,a,c){Y.kutu(x,y,z,a,.030,c,SMZ.sac,.006);Y.kutu(x,y+.017,z,a-.03,.008,c-.03,{...SMZ.alu,r:.55},.002);for(let i=0;i<7;i++)Y.kutu(x,y+.024,z-c/2+(i+.6)*c/7.2,a-.05,.007,.012,SMZ.galv,.002);Y.kutu(x+a/2-.004,y+.002,z,.014,.040,c,SMZ.galv,.004)},
  // dik egzoz: susturucu, delikli ısı siperi, kıvrık uç, kabine kelepçe
  egzoz(Y,x,z,y0,y1,zk,m=SMZ.krom){const h=y1-y0;Y.boru([[x-.28,y0-.02,z+.02],[x-.12,y0-.05,z+.01],[x-.03,y0+.0,z],[x,y0+.10,z],[x,y0+.2,z]],.05,SMZ.isi,14);Y.torna([[.05,0],[.085,.03],[.092,.06],[.092,h*.50],[.085,h*.50+.03],[.052,h*.50+.07]],m==SMZ.krom?SMZ.isi:SMZ.sac,x,y0+.14,z,'y',22);
    // ısı siperi (dış yarım)
    const R=.108;for(let i=0;i<14;i++){const a=(-1.35+i*2.7/14),b=a+2.7/14,ya=y0+.22,yb=y0+.10+h*.50,P=(t,y)=>V3(x+Math.cos(t)*R,y,z+Math.sin(t)*R),n=t=>V3(Math.cos(t),0,Math.sin(t));Y.dort(P(a,ya),P(a,yb),P(b,yb),P(b,ya),m,[n(a),n(a),n(b),n(b)]);Y.dort(P(b,ya),P(b,yb),P(a,yb),P(a,ya),SMZ.isi,[n(b).negate(),n(b).negate(),n(a).negate(),n(a).negate()])}
    for(let i=0;i<9;i++)for(const t of[-.55,0,.55]){const y=y0+.34+i*(h*.50-.36)/8;Y.kutu(x+Math.cos(t)*R,y,z+Math.sin(t)*R,.006,.055,.018,SMZ.last,.002,[0,-t,0])}
    const L=[];for(let i=0;i<=8;i++){const t=i/8;L.push([x,y1-.30+t*.30,z-(t*t)*.13])}Y.boru([[x,y0+.18+h*.5,z],[x,y1-.32,z],...L],.052,m,18,0);Y.boru([...L].reverse(),.044,SMZ.isi,14,1);
    for(const y of[y0+.32,y0+h*.44]){Y.torna([[.094,-.016],[.100,-.012],[.100,.012],[.094,.016]],SMZ.galv,x,y,z,'y',20);Y.kutu(x-.07,y,(z+zk)/2,.05,.04,Math.abs(zk-z)+.02,SMZ.sac,.006)}},
  // yan ayna: boru askı, yuvarlak köşeli gövde, büyük düz cam ve altında geniş açılı küçük cam. [x0,z0]: kabin direği, [x,z]: ayna ortası, y0..y1: askı
  ayna(Y,x0,z0,x,z,y0,y1,w,m,k=SMZ.sac){const h=y1-y0,a=h*.60,b=h*.24,cam={c:[.50,.55,.60],r:.05,m:1},r=.012;Y.boru([[x0-.03,y1-.02,z0],[x0+.05,y1+.01,z0+.02],[x-.05,y1+.015,z+.03],[x,y1-.005,z+.045],[x,y1-.05,z+.05],[x,y0+.05,z+.05],[x,y0+.005,z+.045],[x-.05,y0-.015,z+.03],[x0+.05,y0-.01,z0+.02],[x0-.03,y0+.02,z0]],r,k,9);
    for(const[c,q]of[[y1-.05-a/2,a],[y0+.04+b/2,b]]){Y.kutu(x,c,z,w,q,.085,m,.030);Y.kutu(x,c,z-.040,w-.012,q-.012,.012,SMZ.last,.004);Y.kutu(x,c,z-.045,w-.036,q-.036,.008,cam,.002);Y.kutu(x,c+q*.28,z+.045,.05,.03,.03,k,.006);Y.kutu(x,c-q*.28,z+.045,.05,.03,.03,k,.006)}for(const y of[y1-.02,y0+.02])Y.kutu(x0-.005,y,z0,.035,.06,.07,k,.01)},
  ek_ayi(Y){const B=SMZ.boya;this.ayna(Y,1.04,3.40,1.32,3.42,1.98,2.84,.20,SMZ.kpl);
    // kabin tabanı ve yalpalı bağlantı ayakları (şasi üstü 1,05 - kabin altı 1,46)
    Y.kutu(0,1.42,2.81,1.98,.12,1.34,SMZ.sac,.02);Y.kutu(.42,1.30,2.80,.12,.14,1.30,SMZ.sac,.015);for(const z of[2.30,3.28]){Y.kutu(.42,1.10,z,.16,.10,.18,SMZ.sac,.012);Y.torna([[.03,0],[.075,.01],[.055,.035],[.080,.06],[.055,.085],[.075,.11],[.03,.12]],SMZ.last,.42,1.135,z,'y',18)}
    // kabin eteği: kapı altından şasiye
    Y.kutu(1.005,1.30,2.80,.05,.30,1.30,B,.014);Y.kutu(.80,1.16,2.17,.44,.44,.04,SMZ.sac,.01);
    // takım dolabı ve merdiven
    Y.kutu(.72,.98,2.70,.50,.42,.62,SMZ.sac,.025);Y.kutu(.974,.98,2.70,.012,.34,.54,B,.01);Y.kutu(.984,.985,2.70,.014,.05,.12,SMZ.galv,.006);for(const z of[2.47,2.93])Y.kutu(.983,1.13,z,.016,.05,.05,SMZ.galv,.006);
    for(const z of[2.42,2.98]){Y.boru([[.98,1.24,z],[1.10,1.18,z],[1.14,1.08,z],[1.14,.46,z]],.018,SMZ.sac,10);Y.boru([[.90,.82,z],[1.14,.80,z]],.014,SMZ.sac,8)}for(const y of[.48,.78,1.08])this.basamak(Y,1.06,y,2.70,.20,.57);
    // çamurluk kuyruğu: şasiye iki kol, iç sıçrama sacı
    Y.boru([[.45,.98,3.22],[.80,.96,3.14],[1.02,.93,3.10]],.017,SMZ.galv,8);Y.boru([[.45,1.02,3.50],[.86,1.24,3.30],[1.05,1.24,3.26]],.017,SMZ.galv,8);Y.kutu(.76,.99,3.075,.50,.44,.012,SMZ.last,.003,[-.12,0,0]);Y.kutu(.875,.79,3.055,.62,.05,.03,SMZ.sac,.008);Y.kutu(.875,.62,3.045,.58,.30,.012,SMZ.last,.003);
    // yakıt deposunun taşıyıcıları
    for(const z of[1.18,1.80]){Y.kutu(.50,.86,z,.10,.36,.09,SMZ.sac,.012);Y.kutu(.80,.655,z,.56,.035,.08,SMZ.sac,.008);Y.torna([[.335,-.028],[.338,-.028],[.338,.028],[.335,.028]],SMZ.galv,.86,.98,z,'z',36)}
    // tutamak kabine bağlı
    Y.boru([[1.03,1.62,2.17],[1.09,1.64,2.17],[1.09,2.55,2.17],[1.03,2.57,2.17]],.013,SMZ.sac,8);
    Y.ayna();for(const s of[1,-1]){const Q=new Yapi();Q.golge=Y.golge;this.egzoz(Q,1.0,1.98,1.40,3.32,2.16,SMZ.sac);if(s<0){Q.ayna();const n=Q.p.length/2;for(const a of[Q.p,Q.n,Q.c,Q.u,Q.v])a.splice(0,a.length/2)}for(const a of['p','n','c','u','v'])for(const q of Q[a])Y[a].push(q)}
    // iki susturucuyu bağlayan taşıyıcı ve motor borusu
    Y.kutu(0,1.24,2.02,1.60,.08,.07,SMZ.sac,.01);for(const s of[1,-1])Y.kutu(s*.42,1.14,2.02,.09,.22,.09,SMZ.sac,.01)},
  ek_kral(Y){this.ayna(Y,.95,3.52,1.26,3.60,1.86,2.52,.18,SMZ.boya,SMZ.galv);
    // hava filtresi: delikli emiş başlığı, kelepçeler, kaportaya giren boru
    {const x=1.08,z=3.935,m={...SMZ.alu,r:.2};Y.torna([[0,1.15],[.10,1.152],[.132,1.175],[.140,1.20],[.140,1.70]],m,x,0,z,'y',30);Y.torna([[.136,1.70],[.136,1.835]],{...SMZ.isi,r:.6},x,0,z,'y',30);for(let i=0;i<36;i++)for(let j=0;j<4;j++){const a=(i+(j%2)*.5)/36*TAU;if(Math.cos(a)>-.6)Y.kutu(x+Math.cos(a)*.1365,1.72+j*.032,z+Math.sin(a)*.1365,.004,.017,.012,SMZ.galv,.001,[0,-a,0])}
      Y.torna([[.143,1.835],[.148,1.845],[.148,1.875],[.135,1.90],[.06,1.915],[0,1.918]],m,x,0,z,'y',30);for(const y of[1.24,1.42,1.695])Y.torna([[.140,y-.014],[.147,y-.010],[.147,y+.010],[.140,y+.014]],SMZ.galv,x,y*0,z,'y',30);Y.boru([[x-.10,1.50,z],[x-.22,1.50,z],[x-.34,1.52,z]],.055,SMZ.last,14);for(const y of[1.30,1.62])Y.kutu(x-.19,y,z,.14,.035,.05,SMZ.galv,.006)}
    // kabin ve yatak altı: kapalı taban, ayaklar, krom etek
    Y.kutu(0,1.05,3.24,1.84,.10,1.12,SMZ.sac,.02);Y.kutu(0,1.075,1.82,2.14,.09,1.74,SMZ.sac,.02);for(const z of[1.10,2.50,3.55]){Y.kutu(.44,1.03,z,.20,.09,.18,SMZ.sac,.012)}
    Y.kutu(1.035,1.045,3.22,.04,.11,.74,SMZ.krom,.012);Y.kutu(1.125,1.055,1.74,.035,.085,1.60,SMZ.krom,.012);
    // akü/basamak sandığı: iki basamak ve taşıyıcı
    for(const z of[3.02,3.44])Y.kutu(.50,.80,z,.12,.44,.08,SMZ.sac,.012);this.basamak(Y,1.03,.885,3.22,.26,.64);this.basamak(Y,1.06,.44,3.22,.24,.64);for(const z of[2.94,3.50])Y.kutu(1.12,.66,z,.02,.42,.03,SMZ.galv,.004);
    // sandık ile çamurluk arası sac
    Y.kutu(.80,.74,3.80,.60,.50,.014,SMZ.last,.003);Y.kutu(.80,1.0,3.80,.62,.05,.04,SMZ.sac,.01);
    // çamurluğun arka ucu şasiye bağlı
    Y.boru([[.45,.98,4.02],[.80,.80,4.10],[1.06,.72,4.16]],.018,SMZ.galv,8);Y.boru([[.45,1.0,4.24],[.84,1.10,4.32],[1.06,1.12,4.38]],.018,SMZ.galv,8);
    // krom deponun kayışları ve basamağı
    for(const z of[1.22,1.74,2.26]){Y.kutu(.50,.74,z,.10,.42,.09,SMZ.sac,.012);Y.torna([[.336,-.03],[.340,-.03],[.340,.03],[.336,.03]],SMZ.galv,.86,.69,z,'z',36)}this.basamak(Y,1.02,1.02,2.0,.20,.44);
    Y.ayna();for(const s of[1,-1]){const Q=new Yapi();Q.golge=Y.golge;this.egzoz(Q,1.10,2.52,1.14,3.78,2.62);if(s<0){Q.ayna();for(const a of[Q.p,Q.n,Q.c,Q.u,Q.v])a.splice(0,a.length/2)}for(const a of['p','n','c','u','v'])for(const q of Q[a])Y[a].push(q)}},
  ek_kuzey(Y){this.ayna(Y,1.12,3.78,1.33,3.84,1.98,2.78,.21,SMZ.kpl);Y.ayna();for(const s of[1,-1]){const Q=new Yapi();Q.golge=Y.golge;this.egzoz(Q,1.0,1.40,1.18,3.96,1.52);if(s<0){Q.ayna();for(const a of[Q.p,Q.n,Q.c,Q.u,Q.v])a.splice(0,a.length/2)}for(const a of['p','n','c','u','v'])for(const q of Q[a])Y[a].push(q)}for(const s of[1,-1])Y.kutu(s*.72,1.10,1.40,.62,.08,.08,SMZ.sac,.01)},
  ek_bozkir(Y){this.ayna(Y,1.0,2.84,1.29,2.90,1.80,2.30,.17,SMZ.kpl,SMZ.galv);Y.kutu(0,1.07,2.25,1.70,.10,1.0,SMZ.sac,.02);for(const z of[1.42,1.74])Y.kutu(.48,.82,z,.10,.30,.07,SMZ.sac,.01);for(const z of[2.05,2.62])Y.kutu(.80,.60,z,.62,.04,.06,SMZ.sac,.01);
    // çamurluk kuyruğu bağlantısı
    Y.boru([[.45,.96,2.98],[.80,.90,2.86],[1.02,.86,2.82]],.016,SMZ.galv,8);Y.kutu(.76,.80,2.80,.52,.46,.012,SMZ.last,.003);Y.ayna()}
};
