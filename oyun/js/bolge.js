'use strict';
// ---- Dış dünya: yeni bölgeler, yol türleri, dereler, baraj, şelale, tünel ve demiryolu hattı (arazi verisi) ----
// Bölge: h hedef yükseklik, s doğal engebenin payı; kar, batak, kaya, kum, cicek 0-1 örtü. Eski harita (merkezden 3900 m) hiç değişmez.
const BOLGE=[
  {id:'sazlik',ad:'Karagöl Sazlığı',x:-4950,z:2550,r:980,h:24.3,s:.03,batak:1,su:24},
  {id:'kar',ad:'Karlı Geçit',x:-1250,z:-5050,r:1250,h:212,s:1.2,kar:1},
  {id:'kanyon',ad:'Taşlı Kanyon',x:2500,z:-4950,r:900,h:128,s:1.35,kaya:1},
  {id:'kuzgun',ad:'Kuzgun Dağı',x:4900,z:-3300,r:900,h:132,s:1.2,kaya:.45},
  {id:'baraj',ad:'Karasu Barajı',x:5080,z:1050,r:900,h:80,s:.55},
  {id:'kumluk',ad:'Kızılkum',x:4900,z:3750,r:980,h:36,s:.16,kum:1},
  {id:'gar',ad:'Eski Gar Ovası',x:2650,z:5000,r:780,h:44,s:.30},
  {id:'kamp',ad:'Kuzgun Ormanı',x:-2450,z:5000,r:780,h:64,s:.8},
  {id:'mor',ad:'Mor Yayla',x:-4750,z:-4700,r:1050,h:172,s:.30,cicek:1},
  {id:'eski',ad:'Eskiköy Vadisi',x:-4950,z:-2250,r:700,h:74,s:.55}];
Object.assign(SITES,{
  sazlik:{ad:'Karagöl Sazlığı',x:-4900,z:2500,h:25.3,r:56},
  eskikoy:{ad:'Eskiköy (terk edilmiş)',x:-4950,z:-2250,h:74,r:66},
  moryayla:{ad:'Mor Yayla',x:-4700,z:-4600,h:172,r:60},
  gecit:{ad:'Karlı Geçit',x:-1250,z:-4980,h:214,r:56},
  kanyon:{ad:'Kanyon Taş Ocağı',x:2450,z:-4950,h:128,r:62},
  kuzgun:{ad:'Kuzgun Madeni',x:4900,z:-3300,h:134,r:60},
  baraj:{ad:'Karasu Barajı',x:4830,z:650,h:67,r:58},
  kumluk:{ad:'Kızılkum Ocağı',x:4850,z:3650,h:36,r:62},
  gar:{ad:'Eski Gar',x:2600,z:4980,h:44,r:66},
  kamp:{ad:'Kuzgun Kereste Kampı',x:-2400,z:4950,h:64,r:60}});
// Yol türleri: tip = [[yolun yüzdesi, tür, pay], ...]; aradaki pay yumuşak geçer. uc: uçurum kenarı, sn: genişlik sınıfı
{const Y=(a,b,g,k,o={})=>{const A=SITES[a],B=SITES[b],u=(s,q)=>{const l=Math.hypot(q[0]-s.x,q[1]-s.z);return[s.x+(q[0]-s.x)/l*s.r*.76,s.z+(q[1]-s.z)/l*s.r*.76]};ROADS.push({n:[a,b],g:[u(A,g[0]),...g,u(B,g.at(-1))],k,sn:'b',yeni:1,...o})};
  const AS=[[0,'asf',1],[1,'asf',1]];
  Y('sehir','sazlik',[[-3900,1480],[-4350,2050]],[52,130]);
  Y('sazlik','kamp',[[-4750,3450],[-4150,4400],[-3200,4850]],[70,140],{sn:'c'});
  Y('tugla','kamp',[[-2180,3600],[-2050,4350]],[58,150],{tip:AS});
  Y('kamp','gar',[[-1250,5150],[150,4650],[1400,5150]],[84,150],{eng:.6});
  Y('lojistik','gar',[[1200,3435],[1270,3950],[1850,4450]],[54,160],{tip:AS,sn:'a'});
  Y('gar','kumluk',[[3450,5200],[4350,4550]],[64,150],{tip:[[0,'kaya',.3],[.3,'kaya',.5],[.5,'kum',1],[1,'kum',1]]});
  Y('petrol','kumluk',[[3850,2700],[4450,3150]],[62,130],{tip:[[0,'kaya',.8],[.55,'kaya',.8],[.75,'kum',1],[1,'kum',1]]});
  Y('kumluk','baraj',[[5350,2900],[5450,2050],[4800,1500]],[70,130],{dik:1,eng:.8,tip:[[0,'kum',1],[.18,'kum',1],[.3,'kaya',1],[1,'kaya',.8]]});
  Y('liman','baraj',[[3950,430],[4400,640]],[46,140],{tip:AS,sn:'a'});
  ROADS.push({n:['baraj','kuzgun'],a:67,b:134,sn:'b',yeni:1,kopru:1,dik:1,uc:[.42,.92],baraj:1,tip:[[0,'asf',1],[.12,'asf',1],[.2,'kaya',.5],[1,'kaya',.9]],
    p:[[4872,636],[4940,612],[5010,602],[5060,600],[5150,600],[5240,600],[5290,600],[5350,585],[5420,520],[5445,430],[5500,330],[5560,220],[5575,110],[5570,20],[5560,-80],[5590,-190],[5520,-300],[5420,-380],[5330,-470],[5370,-590],[5480,-660],[5530,-770],[5450,-880],[5330,-930],[5290,-1040],[5360,-1150],[5460,-1230],[5440,-1360],[5310,-1410],[5210,-1500],[5250,-1620],[5370,-1690],[5400,-1810],[5300,-1900],[5160,-1930],[5080,-2030],[5130,-2150],[5240,-2230],[5230,-2360],[5110,-2430],[5010,-2510],[5030,-2640],[5110,-2740],[5080,-2870],[4980,-2940],[4950,-3060],[4930,-3160],[4915,-3255]]});
  Y('altin','kuzgun',[[3650,-2880],[4320,-3080]],[44,170],{dik:1,tunel:[.52,190,34],tip:[[0,'kaya',.5],[1,'kaya',.6]]});
  Y('kuzgun','kanyon',[[4750,-4150],[3850,-4850],[3150,-4700]],[84,120],{dik:1,uc:[.08,.9],dar:1,tunel:[.45,90,24],tip:[[0,'kaya',.8],[1,'kaya',1]]});
  Y('enerji','kanyon',[[570,-3475],[900,-3950],[1650,-4550]],[84,125],{dik:1,eng:.8,tip:[[0,'kaya',.2],[.5,'kaya',.9],[1,'kaya',1]]});
  Y('enerji','gecit',[[-60,-3950],[-620,-4450]],[104,105],{dik:1,uc:[.25,.85]});
  Y('gecit','kanyon',[[-300,-5180],[700,-5050],[1600,-5230]],[82,130],{dik:1,uc:[.15,.8],dar:1});
  Y('yayla','gecit',[[-2550,-3250],[-2050,-4200]],[92,115],{dik:1,uc:[.3,.8]});
  Y('gecit','moryayla',[[-2250,-5150],[-3450,-4800]],[74,150],{eng:.5});
  Y('yayla','moryayla',[[-3500,-3050],[-4150,-3750]],[88,118],{dik:1});
  Y('moryayla','eskikoy',[[-5180,-3950],[-5030,-3150]],[70,130],{dik:1,uc:[.3,.8],dar:1,selale:1});
  Y('kereste','eskikoy',[[-3950,-1250],[-4450,-1950]],[56,150],{tip:AS});
  Y('eskikoy','sazlik',[[-5250,-1300],[-5120,-350],[-5060,150],[-5200,1100]],[64,135],{eng:.5,gecit:1});
  // dağ yolları: kantarın olduğu ana yolların etrafından dolaşan dik, taşlı kaçış yolları (dag: kantarsız)
  const DG=[[0,'kaya',.2],[.18,'kaya',.5],[1,'kaya',.45]];
  Y('kasaba','sehir',[[-1450,1100],[-1800,1300],[-2100,1500],[-2450,1750],[-2750,1600],[-3050,1250]],[62,118],{dik:1,dag:1,ad:'Karaçam Rampası',uc:[.3,.7],tip:DG});
  Y('sanayi','lojistik',[[-50,1800],[0,2200],[-150,2550],[-100,2950],[150,3150],[550,3150]],[62,118],{dik:1,dag:1,ad:'Deveboynu Rampası',uc:[.2,.6],tip:DG});
  Y('kasaba','sanayi',[[-1050,800],[-700,650],[-350,950],[-50,1150]],[50,115],{dik:1,dag:1,ad:'Kartalkaya Rampası',uc:[.45,.8],tip:DG});
  Y('lojistik','tugla',[[600,3550],[300,3850],[-50,3800],[-400,3950],[-800,3850],[-1150,3800],[-1400,3500],[-1750,3250]],[62,118],{dik:1,dag:1,ad:'Akyokuş Rampası',uc:[.25,.7],tip:DG});}
{const S=[[-6300,-120],[-6000,-40],[-5700,70],[-5400,60],[-5100,-30],[-4880,-90]],E=[[4900,30],[5150,-50],[5400,-30],[5650,60],[5950,20],[6300,-60]];RIVER.unshift(...S);RIVER.push(...E)}
// eski demiryolu hattı: Eski Gar'ın içinden geçer, iki yolu keser
const RAY={g:[[1500,4120],[1750,4560],[2140,4900],[2560,5022],[3020,5060],[3420,4930],[3820,4640],[4020,4300]],P:null,h:null};
const BARAJ={x:5150,z:600,hl:128,su:64,ust:66.6,taban:36,gx:5150,gz:960,rx:320,rz:330};
const Dunya={dere:[],oz:[],tun:[],
  // örtünün (kar, kum, çiçek) kenarı: bölge yuvarlağını girintili çıkıntılı kırar, kar yükseğe tırmanıp vadilerde çekilir
  ortW(b,x,z){if(b.batak)return this.agirlik(b,x,z);const dx=x-b.x,dz=z-b.z,q=dx*dx+dz*dz;if(q>b.r*b.r*2.3)return 0;let d=Math.sqrt(q)/b.r;const n=pn(x*.0011+b.z,z*.0011-b.x)*.62+pn(x*.0037+b.x,z*.0037)*.34+pn(x*.013,z*.013+b.z)*.13;d+=n*sstep(.30,.75,d);if(b.kar&&W.H)d-=clamp((macroH(x,z)-172)/110,-.8,1)*.30*sstep(.42,.8,Math.sqrt(q)/b.r);return 1-sstep(.72,1,d)},
  agirlik(b,x,z){const dx=x-b.x,dz=z-b.z,q=dx*dx+dz*dz;return q>b.r*b.r*1.5?0:1-sstep(.60,1,Math.sqrt(q)/b.r*(1+.20*pn(x*.0027+b.x,z*.0027+b.z)))},
  // doğal yüksekliğe bölgelerin payı
  yuk(x,z,b,y){if(Math.max(Math.abs(x),Math.abs(z))<3700)return b;const im=sstep(3700,4050,Math.max(Math.abs(x),Math.abs(z)));
    for(const q of BOLGE){let w=this.agirlik(q,x,z)*im;if(w<=0)continue;const m=59+y*104;let h=q.h+clamp(b-m,-60,90)*q.s;
      if(q.batak)h=q.su+.05+pn(x*.021,z*.021)*.75+pn(x*.055+9,z*.055)*.35-sstep(.1,.45,pn(x*.0052+3,z*.0052))*1.5+(1-w)*3;
      else if(q.kum)h+=Math.abs(pn(x*.0065+z*.003,z*.0095))*7+pn(x*.03,z*.05)*.8;
      else if(q.kaya>.9)h+=(sstep(-.1,.1,pn(x*.0045,z*.0045+7))-.5)*30+(sstep(-.05,.05,pn(x*.009+4,z*.009))-.5)*12;
      b=lerp(b,h,w);if(q.batak&&w<.75)b=Math.max(b,q.su+1.6*(1-sstep(.35,.75,w)))}
    return b},
  // yolun k. örneğindeki yüzey türü: elle verilen liste ve içinden geçtiği bölge
  tipAl(r,t,x,z,o){o.asf=o.kaya=o.kum=o.kar=o.batak=0;if(!r.yeni)return o;const L=r.tip;if(L){let i=0;while(i<L.length-2&&t>L[i+1][0])i++;const A=L[i],B=L[i+1],s=sstep(A[0],B[0],t);o[A[1]]+=A[2]*(A[1]==B[1]?1-s:1-sstep(.4,.6,s));o[B[1]]+=B[2]*(A[1]==B[1]?s:sstep(.4,.6,s))}
    for(const b of BOLGE){const w=this.ortW(b,x,z);if(w>0)for(const k of['kaya','kum','kar','batak'])if(b[k])o[k]=Math.max(o[k],b[k]*sstep(.15,.6,w))}const q=1-Math.max(o.kar,o.batak);o.asf*=1-o.kum;o.kaya*=q*(1-o.kum)*(1-o.asf);o.asf*=q;return o},
  kesit(T,o,v,q){const L=(k,w,r,m,b)=>{const a=T[k];if(a>0){o.w=lerp(o.w,w,a);o.r=lerp(o.r,r,a);o.m=lerp(o.m,m,a);o.b*=1-a*(1-b)}};L('asf',3.05+v*.35,.03,.05,.3);L('kaya',2.35+v*.75,.10,.09,.9);L('kum',2.75+v*.4,.42,.09,.8);L('kar',2.45+v*.4,.34,.14,.8);L('batak',2.25+v*.3,.86,.97,.6)},
  // ---- dereler ----
  hazirla(){const M=this.M=new Map();W.roads.forEach((r,ri)=>r.dag||r.P.forEach((p,i)=>{if(i%3)return;const k=Math.floor(p[0]/32)*4096+Math.floor(p[1]/32);(M.get(k)||M.set(k,[]).get(k)).push([p[0],p[1],ri,i])}))},
  yolUz(x,z,ri,i0,ps=45){const I=Math.floor(x/32),J=Math.floor(z/32);let b=80,o=null;for(let i=I-2;i<=I+2;i++)for(let j=J-2;j<=J+2;j++)for(const p of this.M.get(i*4096+j)||[]){if(p[2]==ri&&Math.abs(p[3]-i0)<ps)continue;const d=Math.hypot(p[0]-x,p[1]-z);if(d<b){b=d;o=p}}this.yp=o;return b},
  iz(ri,i,yon,nat,alt){const r=W.roads[ri],P=r.P,a=Math.atan2(P[i+4][0]-P[i-4][0],P[i+4][1]-P[i-4][1])+PI/2*yon,h0=r.h[i],L=[];let x=P[i][0],z=P[i][1],A=a,y=h0-3.4,s=0;
    const zem=(X,Z)=>{const d=this.yolUz(X,Z,-1,0),k=d<80?(1-sstep(9,92,d))*.93:0,n=nat(X,Z);if(!k)return n;const c=W.roads[this.yp[2]].h[this.yp[3]];return lerp(n,c+clamp(n-c,-26,26)*.22,k)};
    let son='';for(;s<390;){let e=0;if(s>=24){let b=1e9;for(const q of[-.42,-.21,0,.21,.42]){const X=x+Math.sin(A+q)*30,Z=z+Math.cos(A+q)*30,h=zem(X,Z),c=alt?Math.max(h-y-2.4,-9):Math.abs(h-y-3.2),m=c+Math.abs(q)*3+Math.abs(wrapA(A+q-a))*2.4+(this.yolUz(X,Z,ri,i)<44?14:0);if(m<b){b=m;e=q}}A+=clamp(e,-.21,.21)*.8+pn(s*.021+ri*7,i*.13)*.13}
      x+=Math.sin(A)*6;z+=Math.cos(A)*6;s+=6;const t=zem(x,z);y=alt?Math.min(y,Math.max(y-.30,t-2.4)):Math.max(y,Math.min(y+.27,t-2.4));
      if(t-y>10){son='yar';break}if(this.yolUz(x,z,ri,i)<34){son='yol';break}if(Math.max(Math.abs(x),Math.abs(z))>5450){son='kenar';break}let k=0;for(const n in SITES)if(Math.hypot(SITES[n].x-x,SITES[n].z-z)<SITES[n].r+62)k=1;if(k||W.gol.some(g=>Math.hypot(g.x-x,g.z-z)<g.r+26)){son='saha';break}
      const rv=W.rivDist(x,z);if(rv<70){if(alt&&rv<34){son='nehir';L.push([x,z,WL,t]);break}if(!alt){son='kenar';break}if(alt)y=lerp(y,WL,.35)}{const I=Math.floor(x/50),J=Math.floor(z/50);let v=0;for(let i=I-1;i<=I+1&&!v;i++)for(let j=J-1;j<=J+1&&!v;j++)for(const p of this.dG?.get(i*4096+j)||[])if((p[0]-x)**2+(p[1]-z)**2<2500){v=1;break}if(v){son='dere';break}}
      L.push([x,z,y,t])}
    return{L,son,s}},
  // iki yandaki iğneli noktaya (su, saha, köprü) makul eğimle varılabiliyor mu
  dikMi(r,i){for(const s of[1,-1])for(let k=13;k<150;k++){const j=i+s*k;if(j<0||j>=r.h.length)break;if(r.pin[j]){if(Math.abs(r.h[j]-r.h[i])>(k-13)*.23)return false;break}}return true},
  // köprü yerleri: düz ve eğimsiz yol parçası, iki yanında derenin akabileceği arazi
  kopruler(nat){for(const D of this.dere)this.gz(D.P);const bul=(ri,i)=>{const r=W.roads[ri],P=r.P,h=r.h,a=P[i-13],b=P[i+13],l=Math.hypot(b[0]-a[0],b[1]-a[1]),ux=(b[0]-a[0])/l,uz=(b[1]-a[1])/l;let e=0;for(let k=-13;k<=13;k++)e=Math.max(e,Math.abs((P[i+k][0]-a[0])*uz-(P[i+k][1]-a[1])*ux));const g=Math.abs(h[i+12]-h[i-12]);if(e>1.25||g>3.2)return null;for(let k=-20;k<=20;k++)if(r.pin[i+k])return null;if(!this.dikMi(r,i))return null;
      const x=P[i][0],z=P[i][1];if(W.rivDist(x,z)<130||W.gol.some(q=>Math.hypot(q.x-x,q.z-z)<75)||r.dik&&r.uc&&i/P.length>r.uc[0]&&i/P.length<r.uc[1])return null;for(const n in SITES)if(Math.hypot(SITES[n].x-x,SITES[n].z-z)<SITES[n].r+120)return null;for(const q of BOLGE)if((q.batak||q.kum)&&this.agirlik(q,x,z)>.02)return null;if(r.tunel&&Math.abs(i/P.length-r.tunel[0])*P.length*2<r.tunel[1]/2+90)return null;
      if(ri==DENEME.ri&&i>DENEME.k0-40&&i<DENEME.k1+40||W.bridges.some(q=>Math.hypot(q.x-x,q.z-z)<480))return null;const nx=uz,nz=-ux,s=nat(x+nx*60,z+nz*60)<nat(x-nx*60,z-nz*60)?1:-1;return{ri,i,s,e,g,x,z}};
    W.roads.forEach((r,ri)=>{if(r.dag)return;const n=r.P.length,N=Math.max(1,Math.round(n*2/1350)),w=(n-140)/N;if(n<260)return;for(let q=0;q<N;q++){let E=null,bs=-1e9;for(let i=Math.round(70+q*w);i<70+(q+1)*w;i+=6){const c=bul(ri,i);if(!c)continue;const D=this.iz(ri,i,c.s,nat,1),U=this.iz(ri,i,-c.s,nat,0);if(D.L.length<11||U.L.length<8)continue;const m=Math.min(D.s,260)+Math.min(U.s,200)+(D.son=='nehir'?90:0)-c.e*50-c.g*14;if(m>bs){bs=m;E={...c,D,U}}}
        if(!E)continue;const i=E.i,h=r.h,h0=h[i],ho=h.slice(i-46,i+47);for(let k=-46;k<=46;k++)if(!r.pin[i+k])h[i+k]=lerp(h0,ho[k+46],sstep(13,46,Math.abs(k)));for(let k=-12;k<=12;k++)r.pin[i+k]=1;
        const P=[...E.D.L.reverse(),[E.x,E.z,h0-3.4,h0],...E.U.L],o=E.D.L.length;this.dere.push({P,o});this.gz(P);this.koy(r,ri,i,h0,h0-3.4)}})},
  gz(P){this.dG??=new Map();for(const p of P){const k=Math.floor(p[0]/50)*4096+Math.floor(p[1]/50);(this.dG.get(k)||this.dG.set(k,[]).get(k)).push(p)}},
  koy(r,ri,i,y,su,ek={}){const P=r.P,a=Math.atan2(P[i+6][0]-P[i-6][0],P[i+6][1]-P[i-6][1]);(r.br??=[]).push(i);W.bridges.push({x:P[i][0],z:P[i][1],a,y,su,ri,bi:i,...ek})},
  // elle çizilen akarsular: kestiği yola köprü kurar, düzeyi oradan alır. dus: [kaçıncı nokta, düşü]
  ozelDere(g,o){const S=spline(g,6),L=[];let c=null;if(o.yol!=null){const r=W.roads[o.yol];let b=1e9;S.forEach((p,i)=>r.P.forEach((q,k)=>{const d=Math.hypot(p[0]-q[0],p[1]-q[1]);if(d<b&&k>40&&k<r.P.length-40){b=d;c=[i,k]}}))}return{S,c}},
  selale(nat){const ri=ROADS.findIndex(r=>r.selale),r=W.roads[ri];if(!r)return;const n=r.P.length;let E=null,bs=1e9;
    // yolun en düz yeri: batısında uçurum, önünde havuz
    for(let i=Math.round(n*.25);i<n*.8;i+=3){const P=r.P,a=P[i-13],b=P[i+13],l=Math.hypot(b[0]-a[0],b[1]-a[1]),ux=(b[0]-a[0])/l,uz=(b[1]-a[1])/l;let e=0;for(let k=-13;k<=13;k++)e=Math.max(e,Math.abs((P[i+k][0]-a[0])*uz-(P[i+k][1]-a[1])*ux));const g=Math.abs(r.h[i+13]-r.h[i-13]);let y=this.dikMi(r,i)?0:60;const s=uz<0?1:-1;for(let q=40;q<230;q+=12)if(this.yolUz(P[i][0]+uz*s*q,P[i][1]-ux*s*q,ri,i,60)<48)y+=3;const m=e*6+g*1.5+y;if(m<bs){bs=m;E={i,ux,uz,s}}}
    const i=E.i,h=r.h,h0=h[i],ho=h.slice(i-60,i+61);for(let k=-60;k<=60;k++)h[i+k]=lerp(h0,ho[k+60],sstep(13,60,Math.abs(k)));for(let k=-12;k<=12;k++)r.pin[i+k]=1;const[x,z]=r.P[i],nx=E.uz*E.s,nz=-E.ux*E.s,su=h0-3.4,D=[],F=74,Q=40;
    for(let s=-190;s<=230;s+=6){const m=pn(s*.017,3.3)*16*sstep(20,70,Math.abs(s))*(s>0?.5:1);let y=s<0?Math.max(su+s*.05,su-9):s<F?su+Math.min(s,30)*.01:su+.3+Q+Math.max(0,s-F-6)*.03;D.push([x+nx*s-nz*m,z+nz*s+nx*m,y,y+3,s>F-26&&s<F-2?9:0])}
    this.dere.push({P:D,o:32,sel:1});this.koy(r,ri,i,h0,su);const c=[x+nx*F,z+nz*F];this.sel={x:c[0],z:c[1],nx,nz,ust:su+.3+Q,alt:su+.2,w:9};this.oz.push({x:c[0],z:c[1],R:260,f:(X,Z,H)=>{const u=(X-c[0])*nx+(Z-c[1])*nz,v=-(X-c[0])*nz+(Z-c[1])*nx,d=Math.hypot(u,v),w=1-sstep(110,250,d);if(w<=0)return H;const e=u+pn(v*.03,7)*16*sstep(8,30,Math.abs(v))+pn(v*.11,2)*4*sstep(6,14,Math.abs(v))+v*v*.0016,k=sstep(-2.5,3.5,e),t=h0+1.5+pn(X*.03,Z*.03)*3+Math.max(0,Math.abs(v)-20)*.05,T=su+Q+3.2+pn(X*.02,Z*.02)*3+Math.max(0,u-20)*.06;const on=u<0?sstep(-60,-22,u):1;return lerp(H,lerp(lerp(H,t,on),T,k),w)}})},
  baraj(){const b=BARAJ,f=(x,z)=>{const dx=(x-b.gx)/b.rx,dz=(z-b.gz)/b.rz;return Math.hypot(dx,dz)*(1+.16*pn(x*.006,z*.006)+.07*pn(x*.02,z*.02))};this.golD=f;
    this.oz.push({x:5150,z:700,R:820,f:(x,z,H)=>{const d=f(x,z);if(z>598){if(d<1.28)H=lerp(Math.max(H,b.ust+1.2+(d-1)*22),H,sstep(1.12,1.28,d));if(d<1.04){const a=b.su-15*(1-sstep(.35,1,d))-.2;H=Math.min(H,lerp(a,H,sstep(.90,1.04,d)));if(z<640)H=Math.min(H,lerp(52,H,sstep(95,125,Math.abs(x-b.x))))}}
      else if(z>40){const xc=b.x-(600-z)*.05+Math.sin((600-z)*.012)*14,k=Math.abs(x-xc),t=sstep(90,600,z),fl=lerp(WL+1.2,b.taban+1.6,t);H=Math.min(H,fl+Math.max(0,k-26)*.62+pn(x*.04,z*.04)*1.2*sstep(26,40,k));if(z>560&&k>70)H=Math.max(H,lerp(H,b.ust-.4,sstep(80,100,k)*sstep(560,596,z)*(1-sstep(170,230,k))))}{/* santralin düzlüğü */const u=Math.max(Math.abs(x-b.x-33)-10,Math.abs(z-556)-6.5,0);if(u<9)H=lerp(b.taban+2,H,sstep(0,9,u))}{const ax=Math.abs(x-b.x),az=Math.abs(z-600);if(ax<190&&az<46)H=Math.min(H,b.ust-.7+.9*sstep(117,129,ax)+Math.max(0,ax-128)*.05+Math.max(0,az-8)*.9)}return H}});
    const P=[];for(let z=576;z>=50;z-=6){const xc=b.x-(600-z)*.05+Math.sin((600-z)*.012)*14;P.push([xc,z,Math.max(WL,lerp(WL,b.taban,sstep(90,600,z)*1.0)),0,z>545?10:0])}P.reverse();this.dere.push({P,o:-1,baraj:1})},
  // tünel: yolun üstüne sırt yükseltir; yol oyulurken dar tutulur, üstü ayrı ağla kapanır
  tunel(){W.roads.forEach((r,ri)=>{const T=ROADS[ri].tunel;if(!T)return;const n=r.P.length,L=Math.round(T[1]/4);let m=Math.round(n*T[0]),b=1e9;for(let i=Math.round(n*(T[0]-.14));i<n*(T[0]+.14);i+=2){const a=r.P[i-L],c=r.P[i+L],l=Math.hypot(c[0]-a[0],c[1]-a[1]),q=L*4-l+Math.abs(r.h[i+L]-r.h[i-L])*1.2;if(q<b){b=q;m=i}}
      const i0=m-L,i1=m+L,[x,z]=r.P[m],a=Math.atan2(r.P[i1][0]-r.P[i0][0],r.P[i1][1]-r.P[i0][1]),s=Math.sin(a),c=Math.cos(a),yy=r.h[m],ha=r.h[i0],hb=r.h[i1],hl=T[1]/2;for(let k=i0-8;k<=i1+8;k++)r.pin[k]=1;this.tun.push({ri,i0,i1,x,z,s,c,hl,y:yy});(r.tun??=[]).push([i0,i1]);
      this.oz.push({x,z,R:330,f:(X,Z,H)=>{const l=(X-x)*s+(Z-z)*c,w=(X-x)*c-(Z-z)*s,e=hl+6-Math.abs(l)+pn(w*.045,5)*9*sstep(9,24,Math.abs(w)),k=sstep(-9,2,e)*(1-sstep(170,320,Math.abs(w))),y=lerp(ha,hb,clamp(l/hl*.5+.5)),up=y+8.5+(T[2]-8.5)*sstep(0,hl*.8,e)+pn(X*.02,Z*.02)*5*sstep(4,30,e)-Math.abs(w)*.03;return lerp(H,Math.max(H,up),k)}})})},
  ray(nat){const P=RAY.P=spline(RAY.g,2),n=P.length,h=RAY.h=new Float64Array(n),pin=new Uint8Array(n);RAY.gec=[];for(let i=0;i<n;i++)h[i]=nat(P[i][0],P[i][1]);W.roads.forEach((r,ri)=>{let b=1e9,o=null;r.P.forEach((q,k)=>{if(k<22||k>r.P.length-22)return;for(let i=30;i<n-30;i+=2){const d=(q[0]-P[i][0])**2+(q[1]-P[i][1])**2;if(d<b){b=d;o=[k,i]}}});if(b<30){const[k,i]=o;RAY.gec.push({ri,k,i});for(let q=-6;q<=6;q++){h[i+q]=r.h[k];pin[i+q]=1}}});
    const S=SITES.gar;for(let i=0;i<n;i++)if(Math.hypot(P[i][0]-S.x,P[i][1]-S.z)<S.r+14){h[i]=S.h;pin[i]=1}for(let k=0;k<1500;k++)for(let i=1;i<n-1;i++)if(!pin[i])h[i]=.5*h[i]+.25*(h[i-1]+h[i+1])},
  // akıntı: nehirde ve derelerde suyun yönü (aşağıya) ve gücü
  akinti(x,z,o){if(Math.abs(z)<700){const R=W.riv;let b=1e9,k=-1;let i=0,j=R.length-1;while(j-i>1){const m=i+j>>1;R[m][0]<x?i=m:j=m}for(let q=Math.max(0,i-14);q<Math.min(R.length-1,i+14);q++){const d=(R[q][0]-x)**2+(R[q][1]-z)**2;if(d<b){b=d;k=q}}if(k>=0&&b<900){const a=R[k+1],c=R[k],l=Math.hypot(a[0]-c[0],a[1]-c[1])||1;o[0]=(c[0]-a[0])/l;o[1]=(c[1]-a[1])/l;o[2]=1-sstep(8,28,Math.sqrt(b))*.7;return true}}
    if(!this.dI){this.dI=new Map();for(const D of this.dere)D.P.forEach((p,i)=>{if(!i)return;const q=D.P[i-1],l=Math.hypot(q[0]-p[0],q[1]-p[1])||1,k=Math.floor(p[0]/40)*4096+Math.floor(p[1]/40);(this.dI.get(k)||this.dI.set(k,[]).get(k)).push([p[0],p[1],(q[0]-p[0])/l,(q[1]-p[1])/l])})}
    const I=Math.floor(x/40),J=Math.floor(z/40);let b=196,e=null;for(let i=I-1;i<=I+1;i++)for(let j=J-1;j<=J+1;j++)for(const p of this.dI.get(i*4096+j)||[]){const d=(p[0]-x)**2+(p[1]-z)**2;if(d<b){b=d;e=p}}if(!e)return false;o[0]=e[2];o[1]=e[3];o[2]=.6;return true},
  // ---- H tablosuna işle ----
  oyma(H,at){const kz=(x,z,R,f)=>{const i0=Math.max(0,Math.ceil((x-R+WS/2)/HC)),i1=Math.min(HN-1,(x+R+WS/2)/HC|0),j0=Math.max(0,Math.ceil((z-R+WS/2)/HC)),j1=Math.min(HN-1,(z+R+WS/2)/HC|0);for(let j=j0;j<=j1;j++)for(let i=i0;i<=i1;i++)f(at(i),at(j),j*HN+i)};
    for(const o of this.oz)kz(o.x,o.z,o.R,(X,Z,q)=>{H[q]=o.f(X,Z,H[q])});
    // demiryolu dolgusu
    {const M=new Map();RAY.P.forEach((p,k)=>{if(k%2)return;kz(p[0],p[1],15,(X,Z,q)=>{const d=Math.hypot(X-p[0],Z-p[1]),e=M.get(q);if(!e||d<e[0])M.set(q,[d,RAY.h[k]])})});for(const[q,[d,y]]of M)H[q]=lerp(y,H[q],sstep(3.4,14,d))}
    // dereler
    const M=new Map(),su=W.su=new Float32Array(BN*BN).fill(WL),sd=new Float32Array(BN*BN).fill(1e9);W.dereD=new Float32Array(CNK*CNK).fill(400);
    for(const D of this.dere){const P=D.P,n=P.length;D.w=new Float32Array(n);D.y=P.map(p=>p[2]);for(let i=0;i<n;i++){const s=D.o<0?99:Math.abs(i-D.o)*6,u=Math.min(i,n-1-i)*6,uc=D.baraj||D.sel?1:sstep(-6,30,u);D.w[i]=(lerp(5,2.5+pn(i*.23,D.o)*.7,sstep(12,52,s))+(P[i][4]||0))*uc}
      for(let i=0;i<n-1;i++){const[ax,az]=P[i],[bx,bz]=P[i+1],dx=bx-ax,dz=bz-az,L=dx*dx+dz*dz||1,s=D.o<0?99:Math.abs(i-D.o)*6;kz(ax,az,42,(X,Z,q)=>{const t=clamp(((X-ax)*dx+(Z-az)*dz)/L),d=Math.hypot(ax+dx*t-X,az+dz*t-Z),e=M.get(q);if(!e||d<e[0])M.set(q,[d,D.sel&&Math.abs(P[i+1][2]-P[i][2])>3?(t<.5?P[i][2]:P[i+1][2]):lerp(P[i][2],P[i+1][2],t),lerp(D.w[i],D.w[i+1],t),s,D])});
        for(let j=Math.floor((az-30+WS/2)/BC);j<=(az+30+WS/2)/BC;j++)for(let k=Math.floor((ax-30+WS/2)/BC);k<=(ax+30+WS/2)/BC;k++){if(j<0||k<0||j>=BN||k>=BN)continue;const d=(k*BC-WS/2-ax)**2+(j*BC-WS/2-az)**2,q=j*BN+k;if(d<sd[q]&&d<900){sd[q]=d;su[q]=P[i][2]}}
        for(let j=Math.floor((az-140+WS/2)/8);j<=(az+140+WS/2)/8;j+=1)for(let k=Math.floor((ax-140+WS/2)/8);k<=(ax+140+WS/2)/8;k++){if(j<0||k<0||j>=CNK||k>=CNK||i%3)continue;const q=j*CNK+k,d=Math.hypot(k*8-WS/2-ax,j*8-WS/2-az);if(d<W.dereD[q])W.dereD[q]=d}}}
    for(const[q,[d,y,w,s,D]]of M){if(w<.3)continue;const kp=1-sstep(14,46,s),bd=lerp(.75,1.9,kp)*sstep(0,2.4,w)+(w>8?.9:0),cut=Math.max(0,H[q]-y),E=Math.max(w+lerp(5+cut*.85,12,kp),w+3);let h=lerp(y-bd,H[q],sstep(w*.75,E,d));if(d>w*.6&&d<w+22)h=Math.max(h,lerp(y-bd,y+.55,sstep(w*.7,w+3.2,d)));H[q]=h}
    // baraj gölü ve sazlık su düzeyi
    for(let j=0;j<BN;j++)for(let i=0;i<BN;i++){const x=i*BC-WS/2,z=j*BC-WS/2,q=j*BN+i;if(z>602&&z<1420&&x>4700&&x<5600&&this.golD(x,z)<1.12)su[q]=BARAJ.su;const b=BOLGE[0];if(this.agirlik(b,x,z)>.35)su[q]=b.su}},
  // ---- örtü dokusu: x kar(+)/batak(-), y kaya(+)/kum(-), z asfalt(+)/çiçekli çayır(-), w su düzeyi ----
  ortu(){const B=W.B=new Uint16Array(BN*BN*4),F=new Float32Array(BN*BN*3),th=THREE.DataUtils.toHalfFloat;for(let j=0;j<BN;j++)for(let i=0;i<BN;i++){const x=i*BC-WS/2,z=j*BC-WS/2,q=(j*BN+i)*3;if(Math.max(Math.abs(x),Math.abs(z))<3700)continue;for(const b of BOLGE){const w=this.ortW(b,x,z);if(w<=0)continue;if(b.kar)F[q]=Math.max(F[q],w);if(b.batak)F[q]=Math.min(F[q],-w);if(b.kaya)F[q+1]=Math.max(F[q+1],w*b.kaya);if(b.kum)F[q+1]=Math.min(F[q+1],-w);if(b.cicek)F[q+2]=Math.min(F[q+2],-w)}}
    const T={};W.roads.forEach((r,ri)=>{if(!ROADS[ri].yeni)return;const n=r.P.length;for(let k=0;k<n;k+=3){const[x,z]=r.P[k];this.tipAl(ROADS[ri],k/(n-1),x,z,T);for(let j=Math.floor((z-30+WS/2)/BC);j<=(z+30+WS/2)/BC;j++)for(let i=Math.floor((x-30+WS/2)/BC);i<=(x+30+WS/2)/BC;i++){if(i<0||j<0||i>=BN||j>=BN)continue;const d=Math.hypot(i*BC-WS/2-x,j*BC-WS/2-z),w=1-sstep(15,29,d),q=(j*BN+i)*3;if(w<=0)continue;if(T.asf)F[q+2]=Math.max(F[q+2]<0?F[q+2]*(1-w):F[q+2],T.asf*w);if(T.kaya)F[q+1]=Math.max(F[q+1],T.kaya*w);if(T.kum&&F[q+1]<=0)F[q+1]=Math.min(F[q+1],-T.kum*w)}}});
    for(let q=0;q<BN*BN;q++){for(let c=0;c<3;c++)B[q*4+c]=th(F[q*3+c]);B[q*4+3]=th(W.su[q])}this.F=F;
    // bölge bitki örtüsü: kumda ve çayırda ağaç yok, sazlıkta ve taşlıkta seyrek; su altında hiç
    const N=W.N;for(let j=0;j<NN;j++){const z=j*NC-WS/2,J=Math.min(BN-1,Math.round(j/2));for(let i=0;i<NN;i++){const x=i*NC-WS/2,I=Math.min(BN-1,Math.round(i/2)),q=J*BN+I,k=(j*NN+i)*4+2;if(!N[k])continue;if(Math.abs(x-BARAJ.x)<150&&z>562&&z<613||Math.abs(x-BARAJ.x)<75&&z>535&&z<570){N[k]=0;continue}const a=F[q*3],b=F[q*3+1],c=F[q*3+2];let f=1;if(a<0)f*=1+a*.80;if(b>0)f*=1-b*.45;else if(b<0)f*=1+b*.97;if(c<0)f*=1+c*.95;if(W.su[q]>WL+.01&&W.H[(j*2)*HN+i*2]<W.su[q]+.5)f=0;if(f<1)N[k]*=f}}}
};
// ---- Su yüzeyleri: dereler şerit, göl ve sazlık karo karo; hepsi tek ağ ----
Dunya.sular=function(scene,m){const p=[],ix=[],q=(a,b,c,d)=>{const o=p.length/3;p.push(...a,...b,...c,...d);ix.push(o,o+1,o+2,o,o+2,o+3)};
  for(const D of this.dere){const P=D.P,n=P.length,E=P.map((e,i)=>{const a=P[Math.max(0,i-1)],b=P[Math.min(n-1,i+1)],l=Math.hypot(b[0]-a[0],b[1]-a[1])||1,g=D.w[i]+5;return[(b[1]-a[1])/l*g,-(b[0]-a[0])/l*g]});
    for(let i=0;i<n-1;i++){if(D.w[i]<.4&&D.w[i+1]<.4)continue;let y0=P[i][2],y1=P[i+1][2];if(Math.abs(y1-y0)>3){if(D.sel&&y1>y0)y1=y0;else y0=y1}const v=(k,s,y)=>[P[k][0]+E[k][0]*s,y,P[k][1]+E[k][1]*s];q(v(i,-1,y0),v(i,1,y0),v(i+1,1,y1),v(i+1,-1,y1))}}
  const kr=(x0,z0,x1,z1,y,f)=>{const s=BC*2;for(let x=x0;x<x1;x+=s)for(let z=z0;z<z1;z+=s)if(f(x+s/2,z+s/2))q([x,y,z],[x,y,z+s],[x+s,y,z+s],[x+s,y,z])};
  kr(4680,602,5640,1420,BARAJ.su,(x,z)=>this.golD(x,z)<1.14);const b=BOLGE[0];kr(b.x-b.r*1.2,b.z-b.r*1.2,b.x+b.r*1.2,b.z+b.r*1.2,b.su,(x,z)=>this.agirlik(b,x,z)>.4);
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(p.map((_,i)=>i%3==1?1:0),3));g.setIndex(ix);
  {const a=g.index.array,v=p;for(let i=0;i<a.length;i+=3){const A=a[i]*3,B=a[i+1]*3,C=a[i+2]*3;if((v[B+2]-v[A+2])*(v[C]-v[A])-(v[B]-v[A])*(v[C+2]-v[A+2])<0){const t=a[i+1];a[i+1]=a[i+2];a[i+2]=t}}}
  const k=this.su=new THREE.Mesh(g,m);k.frustumCulled=false;k.receiveShadow=true;scene.add(k)};
dogalBasla();
