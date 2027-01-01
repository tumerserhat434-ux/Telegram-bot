'use strict';
// ---- Dünya: yükseklik haritası, yollar, nehir, sahalar ----
const WS=12288, HN=4096, HC=WS/HN, NN=HN/2, NC=HC*2, MN=2304, MC=WS/MN, WL=8, BN=1024, BC=WS/BN, CNK=WS/8;      // boyut, yükseklik çözünürlüğü ve hücresi, yarım çözünürlüklü tablolar, harita resmi, su seviyesi, bölge örtüsü tablosu (12 m)
const SITES={
  depo:{ad:'Merkez Depo',x:0,z:640,h:17,r:62},
  koy:{ad:'Yayla Köyü',x:-620,z:-400,h:60,r:66},
  santiye:{ad:'Baraj Şantiyesi',x:560,z:-440,h:50,r:58},
  ocak:{ad:'Taş Ocağı',x:705,z:385,h:38,r:60},
  hizar:{ad:'Orman Hızarı',x:-650,z:330,h:30,r:54},
  kasaba:{ad:'Çınarlı Kasabası',x:-1400,z:800,h:34,r:72},
  sanayi:{ad:'Sanayi Sitesi',x:80,z:1440,h:46,r:64},
  cimento:{ad:'Çimento Fabrikası',x:1400,z:800,h:52,r:64},
  maden:{ad:'Kömür Madeni',x:1360,z:-900,h:74,r:60},
  gumruk:{ad:'Sınır Gümrüğü',x:60,z:-1450,h:82,r:62},
  ciftlik:{ad:'Yayla Çiftliği',x:-1420,z:-840,h:68,r:60},
  // dış halka: uzun, dik ve dönemeçli yolların ucundaki yerler
  sehir:{ad:'Akpınar Şehri',x:-3350,z:1150,h:40,r:76},
  kereste:{ad:'Kuzey Kereste',x:-3450,z:-900,h:78,r:60},
  yayla:{ad:'Kartal Yaylası',x:-2900,z:-2500,h:168,r:58},
  enerji:{ad:'Rüzgâr Santrali',x:300,z:-3350,h:182,r:60},
  altin:{ad:'Altın Madeni',x:3000,z:-2700,h:158,r:60},
  liman:{ad:'Nehir Limanı',x:3350,z:245,h:14,r:62},
  petrol:{ad:'Petrol Sahası',x:3250,z:2500,h:66,r:62},
  lojistik:{ad:'Lojistik Merkezi',x:900,z:3300,h:44,r:68},
  tugla:{ad:'Tuğla Fabrikası',x:-2000,z:2900,h:56,r:62}
};
const RIVER=[[-4650,-60],[-4400,-120],[-4150,-60],[-3900,60],[-3650,40],[-3400,-60],[-3150,-30],[-2900,90],[-2650,140],[-2400,60],[-2150,40],[-1920,110],[-1700,70],[-1480,20],[-1290,80],[-1100,130],[-900,90],[-720,60],[-500,95],[-300,30],[-120,60],[0,95],[160,70],[340,20],[540,-20],[755,-45],[930,-90],[1100,-60],[1290,20],[1470,50],[1680,-10],[1900,-60],[2150,-10],[2400,60],[2650,20],[2900,-80],[3150,-40],[3400,60],[3650,110],[3900,40],[4150,-50],[4400,0],[4650,60]];
// n: yolun bağladığı düğümler (J = kavşak)
const ROADS=[
  {n:['depo','J'],a:17,b:15,p:[[0,596],[-30,520],[-62,440],[20,350],[66,280],[20,200],[2,140],[0,95],[4,40],[26,-20],[20,-90]]},
  {n:['J','koy'],a:15,b:60,p:[[20,-90],[-60,-160],[-150,-150],[-230,-95],[-320,-140],[-350,-240],[-430,-300],[-500,-270],[-560,-330],[-585,-370]]},
  {n:['J','santiye'],a:15,b:50,p:[[20,-90],[95,-170],[190,-150],[260,-200],[270,-300],[360,-350],[430,-300],[500,-350],[528,-405]]},
  {n:['depo','ocak'],a:17,b:38,p:[[46,640],[150,650],[230,590],[290,500],[390,520],[470,560],[540,480],[600,400],[662,390]]},
  {n:['depo','hizar'],a:17,b:30,p:[[-46,640],[-150,655],[-240,600],[-280,500],[-380,470],[-460,510],[-540,450],[-570,370],[-610,340]]},
  {n:['ocak','santiye'],a:38,b:50,dar:1,kopru:1,p:[[740,350],[815,280],[830,180],[775,110],[758,30],[754,-45],[750,-120],[800,-210],[740,-290],[660,-330],[600,-410]]},
  {n:['hizar','koy'],a:30,b:60,dar:1,p:[[-685,300],[-770,250],[-800,170],[-735,110],[-722,60],[-730,-10],[-800,-80],[-790,-190],[-720,-230],[-740,-320],[-670,-370]]},
  {n:['hizar','kasaba'],a:30,b:34,p:[[-695,345],[-790,400],[-880,380],[-960,450],[-1000,560],[-1090,600],[-1170,560],[-1250,620],[-1290,720],[-1350,775]]},
  {n:['kasaba','sanayi'],a:34,b:46,p:[[-1370,848],[-1300,960],[-1180,1010],[-1090,1120],[-960,1130],[-860,1230],[-720,1210],[-600,1310],[-460,1290],[-340,1390],[-210,1370],[-100,1440],[34,1442]]},
  {n:['sanayi','depo'],a:46,b:17,p:[[72,1394],[40,1300],[110,1210],[190,1140],[160,1040],[70,980],[60,890],[-20,820],[20,740],[14,686]]},
  {n:['sanayi','cimento'],a:46,b:52,p:[[126,1436],[250,1400],[340,1300],[460,1290],[560,1180],[690,1190],[790,1090],[920,1110],[1020,1000],[1150,1010],[1230,900],[1352,822]]},
  {n:['ocak','cimento'],a:38,b:52,p:[[750,400],[860,440],[930,540],[1040,560],[1110,480],[1210,510],[1260,620],[1330,690],[1385,752]]},
  {n:['santiye','maden'],a:50,b:74,p:[[604,-455],[700,-500],[780,-590],[900,-590],[960,-690],[1070,-680],[1130,-790],[1230,-790],[1314,-880]]},
  {n:['maden','gumruk'],a:74,b:82,p:[[1330,-938],[1260,-1050],[1140,-1080],[1060,-1190],[920,-1180],[830,-1290],[690,-1270],[570,-1370],[430,-1340],[310,-1430],[200,-1410],[106,-1446]]},
  {n:['gumruk','ciftlik'],a:82,b:68,dar:1,p:[[14,-1456],[-110,-1430],[-230,-1330],[-370,-1360],[-480,-1260],[-620,-1290],[-740,-1190],[-880,-1200],[-980,-1090],[-1110,-1090],[-1200,-980],[-1300,-960],[-1382,-872]]},
  {n:['koy','ciftlik'],a:60,b:68,p:[[-666,-420],[-760,-480],[-860,-450],[-940,-540],[-1050,-560],[-1120,-680],[-1230,-690],[-1290,-790],[-1374,-826]]},
  {n:['kasaba','ciftlik'],a:34,b:68,dar:1,p:[[-1432,756],[-1500,650],[-1590,580],[-1580,460],[-1480,400],[-1460,290],[-1540,200],[-1510,110],[-1482,20],[-1470,-70],[-1540,-170],[-1500,-290],[-1590,-380],[-1560,-510],[-1460,-590],[-1480,-700],[-1430,-792]]},
  {n:['cimento','maden'],a:52,b:74,dar:1,kopru:1,p:[[1430,752],[1500,650],[1590,590],[1570,470],[1480,400],[1500,290],[1440,190],[1466,110],[1470,48],[1474,-20],[1550,-120],[1520,-240],[1600,-350],[1560,-470],[1450,-540],[1470,-660],[1390,-740],[1380,-852]]},
  {n:['J','gumruk'],a:15,b:82,p:[[20,-90],[40,-200],[-10,-300],[60,-400],[150,-470],[140,-590],[40,-660],[60,-780],[170,-850],[180,-970],[80,-1040],[10,-1140],[80,-1240],[70,-1340],[62,-1404]]},
  // g: kaba güzergâh (dönemeçler kivrim() ile üretilir), k: [savrulma, aralık], dik: rampalı dağ yolu, eng: engebe
  {n:['kasaba','sehir'],g:[[-1453,818],[-2100,960],[-2800,860],[-3296,1132]],k:[46,150]},
  {n:['sehir','kereste'],g:[[-3368,1096],[-3520,560],[-3600,220],[-3600,-170],[-3560,-520],[-3462,-856]],k:[34,130],kopru:1,eng:.6},
  {n:['ciftlik','kereste'],g:[[-1463,-841],[-2150,-640],[-2850,-980],[-3407,-906]],k:[58,150],eng:1},
  {n:['kereste','yayla'],g:[[-3438,-943],[-3330,-1650],[-2923,-2462]],k:[96,112],dik:1},
  {n:['ciftlik','yayla'],g:[[-1436,-882],[-1850,-1600],[-2350,-2150],[-2862,-2482]],k:[84,120],dik:1,eng:.7},
  {n:['yayla','enerji'],g:[[-2858,-2510],[-1900,-2900],[-800,-2780],[262,-3330]],k:[70,150],dik:1,eng:1,dar:1},
  {n:['gumruk','enerji'],g:[[70,-1494],[260,-2200],[90,-2800],[296,-3306]],k:[112,108],dik:1},
  {n:['maden','altin'],g:[[1396,-925],[1950,-1450],[2500,-2050],[2968,-2668]],k:[92,118],dik:1},
  {n:['enerji','altin'],g:[[342,-3360],[1250,-3080],[2150,-3200],[2958,-2712]],k:[74,140],dik:1,eng:.8,dar:1},
  {n:['altin','liman'],g:[[3014,-2658],[3480,-1850],[3180,-1000],[3420,-420],[3560,60],[3520,170],[3388,218]],k:[56,140],kopru:1,eng:.6},
  {n:['cimento','liman'],g:[[1446,796],[2150,690],[2750,480],[3305,250]],k:[52,150],eng:.5},
  {n:['liman','petrol'],g:[[3372,287],[3720,1000],[3340,1700],[3256,2456]],k:[60,130],eng:1},
  {n:['cimento','petrol'],g:[[1433,834],[2050,1450],[2600,1960],[3214,2476]],k:[88,118],dik:1,dar:1},
  {n:['sanayi','lojistik'],g:[[98,1482],[330,2150],[660,2700],[884,3254]],k:[50,150]},
  {n:['lojistik','petrol'],g:[[948,3306],[1700,3480],[2500,3080],[3208,2520]],k:[60,140],eng:.8},
  {n:['sanayi','tugla'],g:[[36,1461],[-620,1960],[-1300,2350],[-1962,2876]],k:[78,125],dik:1,eng:1},
  {n:['lojistik','tugla'],g:[[854,3314],[-100,3560],[-1000,3230],[-1956,2914]],k:[56,150]},
  {n:['tugla','sehir'],g:[[-2036,2874],[-2720,2480],[-3080,1800],[-3334,1200]],k:[66,135],eng:.7,dar:1}
];
// yol sınıfı: a = geniş toprak yol, b = orman yolu, c = dar ve ağır orman yolu
const YSN={0:'a',8:'a',9:'a',10:'a',19:'a',29:'a',32:'a',35:'a'};
// deneme yolu: 200 m içinde hafif, orta ve ağır çamur, dar viraj, yana eğim ve derin kanallar (Merkez Depo - Orman Hızarı arası)
const DENEME={ri:4,k0:96,k1:196};
// yolun k. örneğindeki kesit: w yarı genişlik (m), r kanal derinliği (0-1), m çamur, b yana eğim, cep: karşılaşma yeri mi
function kesit(ri,k,n,o={},p){const c=ROADS[ri].dar?'c':ROADS[ri].sn||YSN[ri]||'b',q=pn(k*.031+ri*5.7,ri*2.3),u=pn(k*.0115+ri*3.9,ri*1.7+9),v=pn(k*.055+ri*8.1,ri+4.4);
  // zorluk dalgası: yol boyunca hafif, orta ve ağır bölümler birbirini izler
  const z=clamp((c=='a'?.16:c=='b'?.56:.66)+u*(c=='a'?.45:.66)+q*.42);
  o.w=(c=='a'?2.75:c=='b'?2.08:1.86)+v*(c=='a'?.35:.32)-z*.12;o.r=(c=="a"?.16:.26)+z*(c=="a"?.45:.60);o.m=clamp(.14+z*.70+v*.14,.06,.88);o.b=u*.5+q*.6;o.b=clamp(o.b*(c=='a'?.05:c=='b'?.11:.15),-.10,.10);
  // karşılaşma cepleri: dar yolda iki tır burada rahat geçer
  const A=c=='c'?78:64,f=((k+ri*17)%A+A)%A,e=1-sstep(6,12,Math.abs(f-A/2));o.cep=0;if(c!='a'){o.w=lerp(o.w,3.15,e);o.r*=1-.6*e;o.b*=1-.8*e;o.cep=e}if(p&&ROADS[ri].yeni){const e=o.cep||0,w=o.w;Dunya.kesit(Dunya.tipAl(ROADS[ri],k/(n-1),p[0],p[1],_tip),o,v,q);if(e)o.w=Math.max(o.w,lerp(o.w,w,e))}
  if(ri==DENEME.ri){const t=(k-DENEME.k0)/(DENEME.k1-DENEME.k0);if(t>-.1&&t<1.1){const g=sstep(-.1,0,t)*(1-sstep(1,1.1,t)),D=[[0,2.2,.20,.20,0],[.22,2.1,.30,.34,.02],[.30,1.95,.58,.60,.03],[.50,1.9,.66,.66,.09],[.58,1.85,.70,.72,.10],[.66,1.85,1,1,.02],[.90,1.85,1,1,-.04],[1,2.1,.5,.5,0]];let i=0;while(i<D.length-2&&t>D[i+1][0])i++;const s=sstep(D[i][0],D[i+1][0],t),w=j=>lerp(D[i][j],D[i+1][j],s);o.w=lerp(o.w,w(1),g);o.r=lerp(o.r,w(2),g);o.m=lerp(o.m,w(3),g);o.b=lerp(o.b,w(4),g);o.cep*=1-g}}
  const uc=sstep(3,16,Math.min(k,n-1-k));o.w=lerp(3.2,o.w,uc);o.r*=uc;o.b*=uc;return o}
// kaba güzergâhı dönemeçli yola çevirir: sırayla sağa sola savrulan ara noktalar
function kivrim(g,[am,ad],s){const P=spline(g,4),n=Math.max(3,Math.round(P.length*4/ad)),r=rng(s),o=[g[0]];
  for(let k=1;k<n;k++){const i=Math.round((k+(r()-.5)*.24)/n*(P.length-1)),a=P[Math.max(0,i-3)],b=P[Math.min(P.length-1,i+3)],l=Math.hypot(b[0]-a[0],b[1]-a[1]),q=am*(.55+.65*r())*Math.min(1,Math.min(k,n-k)/2)*(k&1?1:-1)*(Math.abs(P[i][1]-20)<190?.25:1);o.push([P[i][0]+(b[1]-a[1])/l*q,P[i][1]-(b[0]-a[0])/l*q])}
  o.push(g.at(-1));return o}
const _tip={};
const W={H:null,D:null,N:null,wet:0,plats:[],piles:[],pileOn:false,rain:0,bridges:[],roads:[],bat:[],gol:[]};
function spline(P,step){           // Catmull-Rom örnekleme
  const c=new THREE.CatmullRomCurve3(P.map(p=>V3(p[0],0,p[1])),false,'centripetal'),n=Math.ceil(c.getLength()/step);c.arcLengthDivisions=600;c.updateArcLengths();
  return c.getSpacedPoints(n).map(p=>[p.x,p.z])}
// tırın dönemeyeceği kadar dar virajları açar
function yumusat(P,R0){for(let t=0;t<90;t++){const n=P.length,f=new Uint8Array(n);let v=0;for(let k=5;k<n-5;k++){const a=P[k-5],b=P[k],c=P[k+5],A=Math.abs((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))/2,l=Math.hypot(a[0]-b[0],a[1]-b[1])*Math.hypot(c[0]-b[0],c[1]-b[1])*Math.hypot(a[0]-c[0],a[1]-c[1]);if(l/(4*A+1e-9)<R0){v++;for(let i=Math.max(6,k-7);i<=Math.min(n-7,k+7);i++)f[i]=1}}if(!v)break;const Q=P.map(p=>p);for(let i=6;i<n-6;i++)if(f[i])P[i]=[(Q[i-6][0]+Q[i+6][0]+Q[i][0]*2)/4,(Q[i-6][1]+Q[i+6][1]+Q[i][1]*2)/4]}
  return spline(P.filter((_,i)=>i%5==0||i==P.length-1),2)}
function segDist(px,pz,P){let b=1e9,bi=0,bt=0;for(let i=0;i<P.length-1;i++){const ax=P[i][0],az=P[i][1],dx=P[i+1][0]-ax,dz=P[i+1][1]-az,t=clamp(((px-ax)*dx+(pz-az)*dz)/(dx*dx+dz*dz)),x=ax+dx*t-px,z=az+dz*t-pz,d=x*x+z*z;if(d<b){b=d;bi=i;bt=t}}return[Math.sqrt(b),bi,bt]}
function baseH(x,z){
  const e=sstep(5556,6076,Math.max(Math.abs(x),Math.abs(z))),y=sstep(1650,3500,Math.hypot(x*.5,Math.min(0,z)));      // y: kuzeydeki yüksek dağlar
  const m=ridged(x*.0021+3.1,z*.0021-1.7,5), hl=fbm(x*.0042,z*.0042,5);
  const mt=sstep(.38-.1*y,.8,m+.25*e);
  return Dunya.yuk(x,z,24+hl*(34+26*y)+mt*(70+90*e+44*y)+e*46+m*18+y*74,y)}
// doğal arazinin kaba ızgarası: ana iş parçacığı yolları kurarken yardımcı iş parçacıklarında hesaplanır (olmazsa burada)
const dogalK=(j0,j1)=>{const M=HN/2+2,B=new Float32Array(M*(j1-j0));for(let j=j0;j<j1;j++)for(let i=0;i<M;i++)B[(j-j0)*M+i]=baseH(-WS/2+(i-.5)*NC,-WS/2+(j-.5)*NC);return B};
let Dogal=null;
function dogalBasla(){try{const M=HN/2+2,n=clamp((navigator.hardwareConcurrency||2)-1,1,4)|0,K=n*4;   // küçük dilimler: boşta kalan sıradakini alır
  const kod=`const PI=Math.PI,TAU=PI*2,WS=${WS},HN=${HN},NC=${NC},WL=${WL};const clamp=${clamp},lerp=${lerp},sstep=${sstep};const PERM=new Uint8Array(${JSON.stringify([...PERM])});const GX=new Float32Array(256),GZ=new Float32Array(256);for(let i=0;i<256;i++){const a=i/256*TAU;GX[i]=Math.cos(a);GZ[i]=Math.sin(a)}${pn};${fbm};${ridged};const BOLGE=${JSON.stringify(BOLGE)};const Dunya={${Dunya.agirlik},${Dunya.yuk}};${baseH};const dogalK=${dogalK};onmessage=e=>{const B=dogalK(...e.data);postMessage([e.data[0],B],[B.buffer])}`;
  const u=URL.createObjectURL(new Blob([kod],{type:'text/javascript'})),A=new Float32Array(M*M);Dogal={s:new Promise(ok=>{let q=0,b=0;const L=[],son=v=>{for(const w of L)w.terminate();URL.revokeObjectURL(u);ok(v)};for(let i=0;i<n;i++){const w=new Worker(u),ver=()=>{if(q<K){const a=Math.floor(q*M/K),c=Math.floor(++q*M/K);w.postMessage([a,c])}};L.push(w);w.onerror=()=>son(null);w.onmessage=e=>{A.set(e.data[1],e.data[0]*M);if(++b==K)son(A);else ver()};ver()}})}}catch(e){Dogal=null}}
// yarım duyarlıklı sayı tablosu: CPU ve GPU aynı 16 bit veriyi kullanır
const HF=new Float32Array(65536);for(let i=0;i<65536;i++)HF[i]=THREE.DataUtils.fromHalfFloat(i);
// a-b arasındaki yol dikliğini sınırlar (iğnelenmiş örnekler yerinde kalır)
function egimle(h,pin,mq,a,b,t){for(let k=0;k<t;k++){for(let i=a;i<b;i++)if(!pin[i])h[i]=clamp(h[i],h[i-1]-mq[i],h[i-1]+mq[i]);for(let i=b-1;i>=a;i--)if(!pin[i])h[i]=clamp(h[i],h[i+1]-mq[i],h[i+1]+mq[i])}for(let k=0;k<16;k++)for(let i=a;i<b;i++)if(!pin[i])h[i]=.5*h[i]+.25*(h[i-1]+h[i+1])}
async function buildWorld(){
  const H=W.H=new Float32Array(HN*HN),riv=spline(RIVER,14);W.riv=riv;
  const at=i=>-WS/2+i*HC,th=THREE.DataUtils.toHalfFloat;
  // kaba ızgara: nehir uzaklığı ve yol koridoru (8 m)
  const CS=8,CN=WS/CS,rd=new Float32Array(CN*CN),cd=new Float32Array(CN*CN).fill(400),ch=new Float32Array(CN*CN),cc=new Uint8Array(CN*CN),cu=new Float32Array(CN*CN);
  for(let i=0;i<CN;i++){const x=-WS/2+i*CS;let k0=0;while(k0<riv.length-2&&riv[k0+1][0]<x)k0++;for(let j=0;j<CN;j++){const z=-WS/2+j*CS;if(z>620||z<-620){rd[j*CN+i]=Math.abs(z)-160;continue}let b=1e18;
      for(const s of[1,-1])for(let k=s>0?k0:k0-1;k>=0&&k<riv.length-1;k+=s){const ax=riv[k][0],az=riv[k][1],dx=riv[k+1][0]-ax,dz=riv[k+1][1]-az,g=s>0?ax-x:x-riv[k+1][0];if(g>0&&g*g>Math.min(b,90000))break;const t=clamp(((x-ax)*dx+(z-az)*dz)/(dx*dx+dz*dz)),u=ax+dx*t-x,v=az+dz*t-z,d=u*u+v*v;if(d<b)b=d}rd[j*CN+i]=Math.sqrt(b)}}
  const cs=(A,x,z)=>{let u=clamp((x+WS/2)/CS,0,CN-1.001),v=clamp((z+WS/2)/CS,0,CN-1.001),i=u|0,j=v|0;u-=i;v-=j;const k=j*CN+i;return(A[k]*(1-u)+A[k+1]*u)*(1-v)+(A[k+CN]*(1-u)+A[k+CN+1]*u)*v};
  W.rivDist=(x,z)=>W.dereD?Math.min(cs(rd,x,z),cs(W.dereD,x,z)):cs(rd,x,z);W.yolDist=(x,z)=>cs(cd,x,z);
  const nat=(b,d)=>lerp(WL+2.6+d*.02,b,sstep(20,190,d)),natural=(x,z)=>nat(baseH(x,z),cs(rd,x,z));
  // yol profilleri
  for(const[ri,r]of ROADS.entries()){if(r.g){r.p=kivrim(r.g,r.k,ri*31+5);r.a=SITES[r.n[0]].h;r.b=SITES[r.n[1]].h}
    let P=spline(r.p,2);if(r.g)P=yumusat(P,r.dar?17:20);const n=P.length,h=new Float64Array(n),pin=new Uint8Array(n);if(!r.dag)W.yolE=ri+1;
    for(let i=0;i<n;i++){h[i]=lerp(lerp(r.a,r.b,i/(n-1)),natural(P[i][0],P[i][1]),r.dik?.8:.55);if(r.dag){/* dağ yolu: basamak basamak dik rampalarla tepeye çıkar, öbür yandan iner */const t=i/(n-1),b=u=>{u=clamp(u)*3;const k=Math.floor(u);return(k+sstep(.08,.80,u-k))/3};h[i]=lerp(lerp(r.a,r.b,t)+(r.tepe||66)*b((t-.05)/.27)*b((.95-t)/.27),natural(P[i][0],P[i][1]),.34*sstep(.03,.12,Math.min(t,1-t)))}const d=W.rivDist(P[i][0],P[i][1]);
      if(r.kopru?d<23:d<13){h[i]=r.kopru?WL+3.4:WL-.42;pin[i]=1}if(i<7){h[i]=r.a;pin[i]=1}if(i>n-8){h[i]=r.b;pin[i]=1}}
    // dağ yolu ana yolu kesiyorsa iki yol kesişmede aynı yükseklikte buluşur (yoksa yolun ortasında uçurum kalır)
    if(r.dag)for(const q of W.roads)for(let i=8;i<n-8;i++){let b=144,k=-1;for(let j=0;j<q.P.length;j++){const dx=q.P[j][0]-P[i][0],dz=q.P[j][1]-P[i][1],d=dx*dx+dz*dz;if(d<b){b=d;k=j}else if(d>1e4)j+=20}if(k>=0){h[i]=q.h[k];pin[i]=1}}
    if(r.baraj)for(let i=0;i<n;i++)if(Math.abs(P[i][0]-BARAJ.x)<BARAJ.hl+16&&Math.abs(P[i][1]-BARAJ.z)<8){h[i]=67;pin[i]=1}
    for(let k=0;k<(r.dik?420:900);k++){for(let i=1;i<n-1;i++)if(!pin[i])h[i]=.5*h[i]+.25*(h[i-1]+h[i+1])}
    const mx=r.dik?.3:.23,mq=new Float32Array(n).fill(mx);if(r.yeni)for(let i=0;i<n;i++)mq[i]=lerp(mx,.17,sstep(.1,.5,Dunya.agirlik(BOLGE[1],P[i][0],P[i][1])));for(let k=0;k<40;k++){for(let i=1;i<n;i++)if(!pin[i])h[i]=clamp(h[i],h[i-1]-mq[i],h[i-1]+mq[i]);for(let i=n-2;i>=0;i--)if(!pin[i])h[i]=clamp(h[i],h[i+1]-mq[i],h[i+1]+mq[i])}
    for(let k=0;k<30;k++)for(let i=1;i<n-1;i++)if(!pin[i])h[i]=.5*h[i]+.25*(h[i-1]+h[i+1]);
    // engebe: art arda tümsekler
    if(r.eng)for(let i=12;i<n-12;i++)if(!pin[i]&&W.rivDist(...P[i])>40)h[i]+=r.eng*sstep(12,40,Math.min(i,n-1-i))*sstep(-.25,.35,pn(i*.011+ri*3.1,ri))*(.2*Math.sin(i*.5+Math.sin(i*.13)*2)+.13*Math.sin(i*.93+ri));
    if(r.yeni){ // sazlıkta yol suyla bir düzeyde, bir girer bir çıkar; geçitte akıntılı sığlık
      for(let i=12;i<n-12;i++){const b=BOLGE[0],w=Dunya.agirlik(b,...P[i])*sstep(12,50,Math.min(i,n-1-i));if(w>0){h[i]=lerp(h[i],b.su+.06+pn(i*.023,ri)*.62,sstep(.3,.7,w));if(w>.62)pin[i]=1}}
      egimle(h,pin,mq,1,n-1,60)}
    // su basan yerler: yolun çukur noktaları (yağmur suyu burada birikir)
    {let son=-300;for(let i=70;i<n-70;i++){if(i-son<250||W.rivDist(...P[i])<75||r.yeni&&pin.subarray(i-60,i+61).some(q=>q))continue;let ok=true;for(let k=-34;k<=34&&ok;k+=2)if(h[i+k]<h[i]-(Math.abs(k)>20?.05:.12))ok=false;if(!ok||h[i-34]-h[i]<.35||h[i+34]-h[i]<.35)continue;
      let c=1e9;for(const s in SITES)c=Math.min(c,Math.hypot(P[i][0]-SITES[s].x,P[i][1]-SITES[s].z)-SITES[s].r);if(c<60||W.gol.some(q=>Math.hypot(q.x-P[i][0],q.z-P[i][1])<150))continue;
      const y0=h[i];for(let k=-15;k<=15;k++)h[i+k]=lerp(y0,h[i+k],sstep(8,15,Math.abs(k)));for(let k=-9;k<=9;k++)pin[i+k]=1;W.gol.push({x:P[i][0],z:P[i][1],r:11+(i*7%5),y:y0-.02,d:.36+(i*13%7)*.035});son=i}
      if(son>0)for(let k=0;k<30;k++){for(let i=1;i<n;i++)if(!pin[i])h[i]=clamp(h[i],h[i-1]-mx*1.25,h[i-1]+mx*1.25);for(let i=n-2;i>=0;i--)if(!pin[i])h[i]=clamp(h[i],h[i+1]-mx*1.25,h[i+1]+mx*1.25)}}
    W.roads.push({P,h,pin,mq,sn:r.dar?'c':r.sn||YSN[ri]||'b',n:r.n,dar:!!r.dar,dag:r.dag?r.ad:0,kopru:!!r.kopru,dik:!!r.dik,uc:r.uc,tunel:r.tunel})}
  // köprüler: önce nehrin üstündekiler (kayıtların sırası değişmesin), sonra dereler
  for(const[ri,br]of W.roads.entries()){if(!br.kopru)continue;let bi=0,bd=1e9;br.P.forEach((p,i)=>{const d=W.rivDist(p[0],p[1]);if(d<bd){bd=d;bi=i}});Dunya.koy(br,ri,bi,WL+3.4,WL)}
  {const n5=W.bridges.length,E=W.bridges.filter(b=>!ROADS[b.ri].yeni),Y=W.bridges.filter(b=>ROADS[b.ri].yeni);W.bridges.length=0;W.bridges.push(...E,...Y);Dunya.hazirla();Dunya.selale(natural);Dunya.baraj();Dunya.tunel();Dunya.ray(natural);Dunya.kopruler(natural);for(const b of W.bridges.slice(4)){const r=W.roads[b.ri],n=r.P.length;egimle(r.h,r.pin,r.mq.map(q=>q*1.12),Math.max(1,b.bi-340),Math.min(n-1,b.bi+340),110)}}
  W.roads.forEach((r,ri)=>{const{P,h,pin}=r,n=P.length;
    const yw=new Float32Array(n),yr=new Float32Array(n),ym=new Float32Array(n),yb=new Float32Array(n),cep=[],yg=W.gol.filter(g=>{for(let i=0;i<n;i+=8)if(Math.abs(P[i][0]-g.x)<45&&Math.abs(P[i][1]-g.z)<45)return true});{const o={};for(let i=0;i<n;i++){kesit(ri,i,n,o,P[i]);const kp=(r.br||[]).reduce((a,k)=>Math.min(a,Math.abs(k-i)*2),400),eg=Math.abs(h[Math.min(n-1,i+4)]-h[Math.max(0,i-4)])/16,rd=Math.min(W.rivDist(...P[i]),kp),nk=1-sstep(15,70,rd),gc=Math.max(1-sstep(14,26,rd),...yg.map(g=>.85*(1-sstep(2,12,Math.hypot(g.x-P[i][0],g.z-P[i][1])-g.r))))/* dere yatağı ve su basan yer: çamur yıkanmış, kanal sığ, zemin sıkı */;yw[i]=o.w;/* yokuşta su ve çamur aşağı akar: kanal sığlaşır */const ku=1-.5*sstep(.06,.15,eg);yr[i]=o.r*ku*(1-.7*gc);ym[i]=lerp(clamp(o.m*(1-.5*sstep(.05,.13,eg))+.22*nk,.06,1),.34,gc);yb[i]=pin[i]?0:o.b;if(o.cep>.98&&!(cep.length&&i-cep.at(-1)<20))cep.push(i+Math.min(5,n-1-i))}}
    Object.assign(r,{yw,yr,ym,yb,cep})});
  {const wS=new Float32Array(CN*CN),R=22;for(const r of W.roads)for(let q=0;q<r.P.length;q+=4){const[px,pz]=r.P[q],hq=r.h[q],ci=Math.round((px+WS/2)/CS),cj=Math.round((pz+WS/2)/CS);for(let j=Math.max(0,cj-R);j<=Math.min(CN-1,cj+R);j++)for(let i=Math.max(0,ci-R);i<=Math.min(CN-1,ci+R);i++){const dx=px+WS/2-i*CS,dz=pz+WS/2-j*CS,d=dx*dx+dz*dz;if(d>30000)continue;const k=j*CN+i,w=1/(d*d+4000);wS[k]+=w;ch[k]+=w*hq;if(d<cd[k]*cd[k]){cd[k]=Math.sqrt(d);cc[k]=r.sn=='a'?2:1;cu[k]=r.uc?sstep(r.uc[0],r.uc[0]+.05,q/r.P.length)*(1-sstep(r.uc[1]-.05,r.uc[1],q/r.P.length)):0}}}for(let k=0;k<CN*CN;k++)if(wS[k])ch[k]/=wS[k]}
  // doğal arazi iki hücrede bir hesaplanır, tam ızgaraya yumuşak (B-spline) büyütülür
  {const M=HN/2+2,B=await(Dogal||{}).s||dogalK(0,M);Dogal=null;
  const w=[[.5,.5,0],[.125,.75,.125]];   // çift: iki örneğin tam ortası, tek: örneğin üstü (bikuadratik)
  for(let j=0;j<HN;j++){const J=j>>1,wj=w[j&1],z=at(j);for(let i=0;i<HN;i++){const I=i>>1,wi=w[i&1],k=J*M+I,x=at(i);let b=0;for(let v=0;v<3;v++)if(wj[v])b+=wj[v]*(wi[0]*B[k+v*M]+wi[1]*B[k+v*M+1]+(wi[2]?wi[2]*B[k+v*M+2]:0));
    {const q=(j*HC/CS|0)*CN+(i*HC/CS|0);if(rd[q]>206&&cd[q]>146){H[j*HN+i]=b;continue}}
    const r=cs(rd,x,z);let h=nat(b,r);
    const d=cs(cd,x,z);if(d<130){const k=1-sstep(9,92,d),c=cs(ch,x,z),u=cs(cu,x,z);let g=c+clamp(h-c,-26,26)*.22;if(u>.01){/* uçurum yolu: yamaç yukarı dik duvar, aşağı boşluk */const f=h-c,v=f<0?-(2+Math.min(46,-f*1.5+9)*sstep(7,24,d)):Math.min(60,f*1.45+3)*sstep(6,18,d);g=lerp(g,c+v,u)}h=lerp(h,g,k*.93);/* yol çevresinde küçük tepe, sırt ve çukurlar */if(r>30)h+=sstep(5,15,d)*(1-sstep(95,130,d))*sstep(30,60,r)*(pn(x*.031+7,z*.031)*2.6+pn(x*.083,z*.083+3)*1.15)}
    if(r>14&&h<WL+1.2)h=lerp(h,WL+1.2,sstep(14,26,r));
    if(r<16){const b=WL-1.9+fbm(x*.05,z*.05,2)*.8;h=lerp(b,h,sstep(5,17,r))}
    H[j*HN+i]=h}}}
  Dunya.oyma(H,at);
  for(const k in SITES){const s=SITES[k],R=s.r+46,i0=Math.max(0,(s.x-R+WS/2)/HC|0),i1=Math.min(HN-1,(s.x+R+WS/2)/HC|0),j0=Math.max(0,(s.z-R+WS/2)/HC|0),j1=Math.min(HN-1,(s.z+R+WS/2)/HC|0);
    for(let j=j0;j<=j1;j++)for(let i=i0;i<=i1;i++){const d=Math.hypot(at(i)-s.x,at(j)-s.z)+fbm(at(i)*.03,at(j)*.03,2)*14,q=j*HN+i;H[q]=lerp(s.h,H[q],sstep(s.r,s.r+42,d))}}
  // ince yol oyma + veri dokuları. D: işaretli yanal uzaklık (tam ızgara); X (yarım ızgara): R=çamur, G=tekerlek izi gücü, B=saha. Yol hücreleri seyrek tutulur
  const D=W.D=new Uint16Array(HN*HN),X=W.X=new Uint8Array(NN*NN*4),slot=new Int32Array(HN*HN),RD=22;D.fill(th(16));let nS=0;
  const kutu=(ax,az)=>[Math.max(0,Math.ceil((ax-RD+WS/2)/HC)),Math.min(HN-1,(ax+RD+WS/2)/HC|0),Math.max(0,Math.ceil((az-RD+WS/2)/HC)),Math.min(HN-1,(az+RD+WS/2)/HC|0)];
  const cap=Math.ceil(W.roads.reduce((a,r)=>a+r.P.length*(4*RD/HC/HC*1.12)+1600/HC,0)),best=new Float32Array(cap).fill(1e9),ww=new Float32Array(cap),hh=new Float32Array(cap),dd=new Float32Array(cap*3),dw=new Float32Array(cap*2),dt=new Uint8Array(cap);
  W.roads.forEach((r,ri)=>{const n=r.P.length;for(let k=0;k<n-1;k++){const[ax,az]=r.P[k],[bx,bz]=r.P[k+1],dx=bx-ax,dz=bz-az,L=dx*dx+dz*dz,sl=Math.sqrt(L);
      if(r.br&&r.br.some(b=>{const p=r.P[b];return(p[0]-ax)**2+(p[1]-az)**2<420.25})||ROADS[ri].baraj&&Math.abs(ax-BARAJ.x)<BARAJ.hl-2&&Math.abs(az-BARAJ.z)<4)continue;const tn=r.tun&&r.tun.some(t=>k>=t[0]&&k<t[1]);const[i0,i1,j0,j1]=kutu(ax,az);
      const mud=r.ym[k],yw=r.yw[k],yr=r.yr[k],yb=r.yb[k];
      for(let j=j0;j<=j1;j++)for(let i=i0;i<=i1;i++){const x=at(i),z=at(j),t=clamp(((x-ax)*dx+(z-az)*dz)/L),ex=ax+dx*t-x,ez=az+dz*t-z,d=Math.hypot(ex,ez);if(d>RD)continue;const c=j*HN+i;let q=slot[c];if(!q){if(nS>=cap-1)continue;q=slot[c]=++nS}const w=1/(d*d*d*d+.5);
        ww[q]+=w;const sg=(x-ax)*dz-(z-az)*dx>0?1:-1;hh[q]+=w*(lerp(r.h[k],r.h[k+1],t)+yb*clamp(sg*d,-6,6));
        if(d<best[q]){best[q]=d;dd[q*3]=clamp(sg*d,-16,16);dd[q*3+1]=mud;dd[q*3+2]=yr;dw[q*2]=yw;dt[q]=tn?1:0}}}});
  for(const t of Dunya.tun){/* tünelin üstü: oyulmadan önceki yüzey */const R=t.hl+40,i0=Math.floor((t.x-R+WS/2)/HC),j0=Math.floor((t.z-R+WS/2)/HC),N=Math.ceil(2*R/HC)+2,A=new Float32Array(N*N);for(let j=0;j<N;j++)for(let i=0;i<N;i++)A[j*N+i]=H[(j0+j)*HN+i0+i];t.T={i0,j0,N,A}}
  if(nS>=cap-1)console.warn('yol hücresi taştı',nS,cap);
  for(let c=0;c<HN*HN;c++){const q=slot[c];if(!q)continue;const d=best[q],h=hh[q]/ww[q],dh=Math.abs(H[c]-h);{const yw=dw[q*2];H[c]=lerp(h,H[c],dt[q]?sstep(8.6,11.6,d):sstep(yw+1.7,clamp(yw+3+dh*1.5,yw+4.2,21.5),d))}D[c]=th(dd[q*3]);
    const i=c%HN,j=(c-i)/HN;if(!(i&1)&&!(j&1)){const k=((j>>1)*NN+(i>>1))*4;X[k]=dd[q*3+1]*(d>9?1-sstep(9,20,d):1)*255;X[k+1]=clamp(dd[q*3+2])*255;X[k+3]=clamp((dw[q*2]-1.5)/2.5)*255}}
  // su basan yerlerin çanağı: ortası çukur, kıyısı su üstünde
  for(const g of W.gol){const R=g.r+17,i0=Math.ceil((g.x-R+WS/2)/HC),i1=(g.x+R+WS/2)/HC|0,j0=Math.ceil((g.z-R+WS/2)/HC),j1=(g.z+R+WS/2)/HC|0;
    for(let j=j0;j<=j1;j++)for(let i=i0;i<=i1;i++){const x=at(i),z=at(j),d=Math.hypot(x-g.x,z-g.z)*(1+.22*pn(x*.07,z*.07)),q=j*HN+i,c=g.y-g.d+(g.d+.16)*sstep(g.r*.42,g.r+1.5,d);H[q]=lerp(d<g.r?c:Math.max(c,Math.min(H[q],c+(d-g.r)*.12)),H[q],sstep(g.r+2,g.r+16,d))}}
  W.dere=Dunya.dere;W.golI=new Map();W.gol.forEach(g=>{for(let i=Math.floor((g.x-g.r-6)/32);i<=Math.floor((g.x+g.r+6)/32);i++)for(let j=Math.floor((g.z-g.r-6)/32);j<=Math.floor((g.z+g.r+6)/32);j++)W.golI.set(i*4096+j,g)});
  for(const k in SITES){const s=SITES[k],R=s.r+20,i0=((s.x-R+WS/2)/NC|0),i1=((s.x+R+WS/2)/NC|0)+1,j0=((s.z-R+WS/2)/NC|0),j1=((s.z+R+WS/2)/NC|0)+1;for(let j=j0;j<=j1;j++)for(let i=i0;i<=i1;i++){const x=-WS/2+i*NC,z=-WS/2+j*NC,d=Math.hypot(x-s.x,z-s.z)+fbm(x*.05,z*.05,2)*12,a=1-sstep(s.r-10,s.r,d),q=(j*NN+i)*4;if(a>0){X[q+2]=Math.max(X[q+2],a*Dis.zemin(k,x-s.x,z-s.z)*255);X[q+1]*=1-a}}}
  Koy.yer(at,X);
  // makro normal + orman + eğrilik AO (yarım ızgara)
  const N=W.N=new Uint8Array(NN*NN*4),g=(i,j)=>H[clamp(j,0,HN-1)*HN+clamp(i,0,HN-1)],fo=new Float32Array(CN*CN);for(let j=0;j<CN;j++)for(let i=0;i<CN;i++){const x=-WS/2+i*CS,z=-WS/2+j*CS;fo[j*CN+i]=fbm(x*.006+40,z*.006,3);/* yollar ormanın içinden geçer: orman yolu boyunca ağaç sıklaşır */const yk=1-sstep(34,110,cd[j*CN+i]);fo[j*CN+i]+=yk*(cc[j*CN+i]==1?.42:.16)}
  Koy.cayir(fo,CN,CS);
  for(let J=0;J<NN;J++)for(let I=0;I<NN;I++){const i=I*2,j=J*2,ic=i>3&&j>3&&i<HN-4&&j<HN-4,k=j*HN+i,nx=(ic?H[k-1]-H[k+1]:g(i-1,j)-g(i+1,j))/(2*HC),nz=(ic?H[k-HN]-H[k+HN]:g(i,j-1)-g(i,j+1))/(2*HC),l=1/Math.sqrt(nx*nx+1+nz*nz),q=(J*NN+I)*4;
    const cur=(ic?H[k-3]+H[k+3]+H[k-3*HN]+H[k+3*HN]:g(i-3,j)+g(i+3,j)+g(i,j-3)+g(i,j+3))/4-H[k];
    N[q]=(nx*l*.5+.5)*255;N[q+1]=(nz*l*.5+.5)*255;N[q+2]=sstep(-.12,.3,cs(fo,at(i),at(j))+.12)*255;N[q+3]=clamp(1-cur*.08,.35,1)*255}
  for(const b of W.bridges){const{x,z,a:an}=b;W.plats.push({b,x,z,s:Math.sin(an),c:Math.cos(an),hw:3.4,hl:20.2,y:b.y+.07})
    // tabliyenin altında ot bitmesin: köprü başları yol sayılır (iz ve çamur yok)
    const[i0,i1,j0,j1]=kutu(x,z),sn=Math.sin(an),cn=Math.cos(an);for(let j=j0;j<=j1;j++)for(let i=i0;i<=i1;i++){const u=at(i)-x,v=at(j)-z,l=u*sn+v*cn,w=u*cn-v*sn;if(Math.abs(l)<22&&Math.abs(w)<8)D[j*HN+i]=th(w);if(Math.abs(l)<26&&Math.abs(w)<14&&!(i&1)&&!(j&1)){const k=((j>>1)*NN+(i>>1))*4;X[k+3]=180;if(Math.abs(l)<21)X[k+1]=0}if(Math.abs(l)<19&&Math.abs(w)<5)H[j*HN+i]=Math.min(H[j*HN+i],b.su+(Math.abs(l)<16.5?2.3:3.2))}}
  W.plats.push({b:{},x:BARAJ.x,z:BARAJ.z,s:1,c:0,hw:4.6,hl:BARAJ.hl,y:67});
  for(let i=0;i<RAY.P.length;i++){const[x,z]=RAY.P[i],a=Math.round((x+WS/2)/NC),b=Math.round((z+WS/2)/NC);for(const[u,v]of[[0,0],[1,0],[0,1],[-1,0],[0,-1]]){const q=((b+v)*NN+a+u)*4,d=Math.hypot(-WS/2+(a+u)*NC-x,-WS/2+(b+v)*NC-z);X[q+2]=Math.max(X[q+2],255*(1-sstep(2,5.5,d)))}}
  Dunya.ortu();Yer.sec();
}
// yumuşak (bikuadratik B-spline) yükseklik: GPU ile birebir aynı
function macroH(x,z){let u=(x+WS/2)/HC,v=(z+WS/2)/HC;u=clamp(u,1.5,HN-2.5);v=clamp(v,1.5,HN-2.5);const i=Math.floor(u+.5),j=Math.floor(v+.5),a=u-i,b=v-j,H=W.H;
  const x0=.5*(.5-a)*(.5-a),x2=.5*(.5+a)*(.5+a),x1=1-x0-x2,y0=.5*(.5-b)*(.5-b),y2=.5*(.5+b)*(.5+b),y1=1-y0-y2,k=j*HN+i;
  return y0*(x0*H[k-HN-1]+x1*H[k-HN]+x2*H[k-HN+1])+y1*(x0*H[k-1]+x1*H[k]+x2*H[k+1])+y2*(x0*H[k+HN-1]+x1*H[k+HN]+x2*H[k+HN+1])}
const _d=new Float32Array(8);      // yanal uzaklık, çamur, kanal gücü, saha, yarı genişlik; kar(+)/batak(-), kaya(+)/kum(-), asfalt(+)/çayır(-)
function dataAt(x,z,o=_d){let u=clamp((x+WS/2)/HC,0,HN-1.001),v=clamp((z+WS/2)/HC,0,HN-1.001);let i=u|0,j=v|0,k=j*HN+i;const D=W.D,X=W.X;u-=i;v-=j;o[0]=(HF[D[k]]*(1-u)+HF[D[k+1]]*u)*(1-v)+(HF[D[k+HN]]*(1-u)+HF[D[k+HN+1]]*u)*v;
  u=clamp((x+WS/2)/NC,0,NN-1.001);v=clamp((z+WS/2)/NC,0,NN-1.001);i=u|0;j=v|0;u-=i;v-=j;k=(j*NN+i)*4;const a=(1-u)*(1-v)/255,b=u*(1-v)/255,c=(1-u)*v/255,d=u*v/255,n=NN*4;
  for(let q=0;q<3;q++)o[q+1]=X[k+q]*a+X[k+4+q]*b+X[k+n+q]*c+X[k+n+4+q]*d;o[4]=1.5+2.5*(X[k+3]*a+X[k+7]*b+X[k+n+3]*c+X[k+n+7]*d);for(const g of W.bat){const e=Math.hypot(x-g.x,z-g.z);if(e<g.r*1.2)o[1]=Math.max(o[1],1-sstep(g.r*.6,g.r*1.2,e))}
  if(o.length>5){const F=Dunya.F,p=clamp((x+WS/2)/BC,0,BN-1.001),r=clamp((z+WS/2)/BC,0,BN-1.001),i=p|0,j=r|0,s=p-i,t=r-j,k=(j*BN+i)*3,m=BN*3;for(let q=0;q<3;q++)o[5+q]=(F[k+q]*(1-s)+F[k+3+q]*s)*(1-t)+(F[k+m+q]*(1-s)+F[k+m+3+q]*s)*t}return o}
// taş kubbesi: her karede en çok bir taş, yeri ve boyu tam sayı karmasından (GLSL'deki tas ile birebir aynı)
function tasH(x,z,s){const u=x/s,v=z/s,i=Math.floor(u),j=Math.floor(v);let h=(Math.imul(i,374761393)+Math.imul(j,668265263))>>>0;h=Math.imul(h^h>>>13,1274126177)>>>0;h=(h^h>>>16)>>>0;const r=(h>>>16&255)/255,R=.14+.18*r,a=u-i-.32-.36*((h&255)/255),b=v-j-.32-.36*((h>>>8&255)/255),q=(a*a+b*b)/(R*R);return q>=1?0:(1-q*q)*(.35+.65*r)}
// yolun gerçek kesiti: iki derin tekerlek kanalı, kabarık orta, yüksek omuz, hendek. GLSL'deki detH ile birebir aynı
const ss_=(a,b,x)=>{x=(x-a)/(b-a);x=x<0?0:x>1?1:x;return x*x*(3-2*x)},SN=Math.sin;
function detailH(x,z,D){let d=Math.abs(D[0]);const s=D[0]<0?-1:1,w=D[4],R=D[2],f=1-D[3],on=1-ss_(w+.2,w+1.3,d),m=clamp(D[1]+W.wet*.3),a=x+s*1.9,b=z+s*1.3;
  const w1=SN(a*.9+SN(b*.7)*1.3)*SN(b*.83+SN(a*.6)*1.1),w2=SN(x*2.3+z*.7)*SN(z*2.1-x*.9),w3=SN(x*.41+SN(z*.29)*1.7)*SN(z*.37+SN(x*.23)*1.9),w4=SN(a*.23+SN(b*.17)*2.1)*SN(b*.19+SN(a*.13)*1.7);   // w1: çukurlar (sağ ve sol iz ayrı), w3: yayvan çukur, w4: hendek ve tümsek
  const w5=SN(x*.17+SN(z*.11)*1.5)*SN(z*.15+SN(x*.12)*1.5),w6=SN(x*4.1+SN(z*3.3))*SN(z*4.7+SN(x*2.9)),t=Math.abs(D[0]+w5*.30),ky=Math.max(D[5+1],0),as=Math.max(D[5+2],0);d+=w3*.28;   // w5: izler yol içinde sağa sola gezinir, w6: keser keser çamur
  const kb=ky>.02?ky*tasH(x,z,3.7)*.62:0;if(d>w+5)return f*(w1*.07+w3*.26+w4*.42+kb)+D[3]*w2*.012;
  const kn=(1-ss_(.24,.64,Math.abs(t-1.02)+w2*.08+w6*.04))*R*(.38+.13*w1+.06*w3),or=R*(.06+w6*.03)*(1-ss_(.2,.55,t)),om=(.04+.24*R)*ss_(Math.max(w-.45,1.5),w+.2,d)*(1-ss_(w+.9,w+1.8,d)),e=(d-w-2.15)/.62,hn=Math.exp(-e*e)*(.16+.34*ss_(-.35,.35,w4))*ss_(.02,.14,R);
  const yt=(ky>.02?ky*(tasH(x,z,1.17)*.17+tasH(x+7.3,z+2.9,.67)*.085):0)-(as>.02?as*(Math.max(0,tasH(x+3.1,z+9.7,5.3)-.42)*.24+Math.max(0,tasH(x+1.7,z+5.3,2.3)-.62)*.12):0);
  return f*(on*((or-kn-Math.max(0,w1-.35)*.2*m-ss_(.38,.8,w3)*.09+w2*.025*(1+R)+w6*.022*(.4+R))*(1-.82*as)+yt)+om*(1+.35*w2)-hn+(1-on)*(w1*.07+ss_(w+1.6,w+5,d)*(w3*.26+w4*.42+kb)))+D[3]*w2*.012}
// birikinti: çukurda toplanan suyun yüzeyi, zeminin genel seviyesinden bu kadar aşağıdadır (yol dışında yok). GLSL'deki suL ile birebir aynı
// b: yağmurla yükselen su; q: yağmur olmasa da kurumayan gölcükler (yol boyunca öbek öbek; izler derinse yüzey de biraz alçalır)
function suL(x,z,D){const d=Math.abs(D[0]);if(d>D[4]+3||D[3]>.6)return 9;const q=ss_(-.35,.10,.62*SN(x*.19+SN(z*.13)*1.8)*SN(z*.17+SN(x*.15)*1.6)+.5*SN(x*.47+SN(z*.39)*1.5+2.1)*SN(z*.43+SN(x*.35)*1.7+.8)),b=.45-.33*clamp(D[1]*.5+W.wet*.6)+.09*SN(x*.21+SN(z*.16)*2)*SN(z*.18+SN(x*.12)*1.6);
  return Math.min(b,.42-q*(.424-.19*D[2]))+.19*ss_(D[4]+.8,D[4]+1.6,d)}
// su yüzeyinin yüksekliği: nehir ya da yolu basan su
function suY(x,z){const g=W.golI&&W.golI.get(Math.floor(x/32)*4096+Math.floor(z/32));return g&&(x-g.x)**2+(z-g.z)**2<(g.r+5)**2?g.y:suB(x,z)}
function suB(x,z){if(!W.su)return WL;const u=clamp((x+WS/2)/BC,0,BN-1.001),v=clamp((z+WS/2)/BC,0,BN-1.001),i=u|0,j=v|0,a=u-i,b=v-j,k=j*BN+i,S=W.su;return(S[k]*(1-a)+S[k+1]*a)*(1-b)+(S[k+BN]*(1-a)+S[k+BN+1]*a)*b}
// zemin sorgusu
const GR={h:0,mud:0,surf:0,water:0,det:0,sb:0};
function ground(x,z,o=GR){const D=dataAt(x,z),m=macroH(x,z),det=detailH(x,z,D);let h=m+det;const on=1-ss_(D[4]+1,D[4]+2.2,Math.abs(D[0])),sl=suL(x,z,D);
  o.det=det;o.mud=clamp(on*clamp(D[1]+W.wet*.3)*(1-D[3])+(1-on)*(1-D[3])*(.18+W.wet*.35)+D[3]*W.wet*.12);
  o.surf=D[3]>.5?1:on>.5?0:2;            // 0 yol, 1 saha (çakıl), 2 arazi
  o.base=h;h+=Deform.get(x,z);
  for(const p of W.plats){const dx=x-p.x,dz=z-p.z,l=dx*p.s+dz*p.c,w=dx*p.c-dz*p.s;if(Math.abs(l)<p.hl&&Math.abs(w)<p.hw&&p.y>h-1){const y=p.b.dy?Kopru.yuk(p.b,l):p.y;if(y>h-1){h=y;o.mud=0;o.surf=3}}}
  if(W.pileOn)for(const p of W.piles)if(Math.abs(x-p.x)<p.S/2&&Math.abs(z-p.z)<p.S/2)h=Math.max(h,o.base-.05+p.at(x,z));
  o.sb=o.surf==3?0:clamp(m-sl-h,0,.8);o.h=h;o.water=o.surf==3?0:Math.max(0,suY(x,z)-h);return o}
const groundH=(x,z)=>ground(x,z).h;
// ---- Çamur deformasyon haritası (tekerlek izleri) ----
const Deform={N:512,R:.18,A:new Uint8Array(512*512).fill(128),cx:0,cz:0,dirty:true,SC:.7,
  // haritadan çıkan izler kaybolmaz: 16x16'lık karolarda saklanır, geri dönünce aynen yerine konur
  K:new Map(),kk:null,kt:null,
  karo(i,j,y){const k=((i>>4)+4096)*8192+(j>>4)+4096;if(k!==this.kk){this.kk=k;this.kt=this.K.get(k)||null}if(!this.kt&&y){this.kt=new Uint8Array(256).fill(128);this.K.set(k,this.kt);if(this.K.size>16000)this.K.delete(this.K.keys().next().value)}return this.kt},
  sakla(i,j,a){const t=this.karo(i,j,a!=128);if(t)t[(j&15)*16+(i&15)]=a},oku(i,j){const t=this.karo(i,j);return t?t[(j&15)*16+(i&15)]:128},
  recenter(x,z){const c=Math.round(x/this.R),d=Math.round(z/this.R),N=this.N,h=N/2,A=this.A,M=N-1;let dx=c-this.cx,dz=d-this.cz;if(!dx&&!dz)return;const X=this.cx-h,Z=this.cz-h;
    if(Math.abs(dx)>=N||Math.abs(dz)>=N){for(let j=0;j<N;j++)for(let i=0;i<N;i++){const q=((Z+j)&M)*N+((X+i)&M);if(A[q]!=128)this.sakla(X+i,Z+j,A[q])}for(let j=0;j<N;j++)for(let i=0;i<N;i++){const u=c-h+i,v=d-h+j;A[(v&M)*N+(u&M)]=this.oku(u,v)}}
    else{for(let k=0;k<Math.abs(dx);k++){const y=dx>0?X+N+k:X-1-k,e=dx>0?y-N:y+N,s=y&M;for(let j=0;j<N;j++){const w=Z+j,q=(w&M)*N+s;this.sakla(e,w,A[q])}for(let j=0;j<N;j++){const w=Z+j;A[(w&M)*N+s]=this.oku(y,w)}}
      const X2=c-h;for(let k=0;k<Math.abs(dz);k++){const y=dz>0?Z+N+k:Z-1-k,e=dz>0?y-N:y+N,s=(y&M)*N;for(let i=0;i<N;i++){const w=X2+i,q=s+(w&M);this.sakla(w,e,A[q])}for(let i=0;i<N;i++){const w=X2+i;A[s+(w&M)]=this.oku(w,y)}}}
    this.cx=c;this.cz=d;this.dirty=true},
  in(x,z){return Math.abs(x/this.R-this.cx)<this.N/2-3&&Math.abs(z/this.R-this.cz)<this.N/2-3},
  get(x,z){if(!this.in(x,z))return 0;const N=this.N,u=x/this.R-.5,v=z/this.R-.5,i=Math.floor(u),j=Math.floor(v),a=u-i,b=v-j,i0=(i%N+N)%N,j0=(j%N+N)%N,i1=(i0+1)%N,j1=(j0+1)%N,A=this.A;
    return((A[j0*N+i0]*(1-a)+A[j0*N+i1]*a)*(1-b)+(A[j1*N+i0]*(1-a)+A[j1*N+i1]*a)*b-128)/127*this.SC},
  // tekerlek basması: merkezi çökert, kenara çamur yığ
  press(x,z,r,depth,rate,berm){if(!this.in(x,z))return;const N=this.N,R=this.R,A=this.A,e=r+.34,t=128-depth/this.SC*127,i0=Math.floor((x-e)/R),i1=Math.ceil((x+e)/R),j0=Math.floor((z-e)/R),j1=Math.ceil((z+e)/R);
    for(let j=j0;j<=j1;j++)for(let i=i0;i<=i1;i++){const d=Math.hypot((i+.5)*R-x,(j+.5)*R-z),q=((j%N+N)%N)*N+((i%N+N)%N),v=A[q];
      if(d<r+.1){const k=clamp((r+.1-d)/.16);const tt=128+(t-128)*k;if(v>tt)A[q]=Math.max(tt,v-rate*(v-tt)-.6)}
      else if(d<e&&berm>0){const k=1-(d-r-.1)/.24,b=128+berm*k/this.SC*127;if(v<b&&v>112)A[q]=Math.min(b,v+rate*30*k)}}
    this.dirty=true}
};
// yol örnekleri 96 m'lik gözlerde: en yakın yol bütün ağı taramadan bulunur
function yolGoz(){const G=W.yG={R:W.roads.length,M:new Map()};W.roads.forEach((r,ri)=>r.P.forEach((p,i)=>{const k=Math.floor(p[0]/96)*4096+Math.floor(p[1]/96);(G.M.get(k)||G.M.set(k,[]).get(k)).push(ri,i)}));return G}
function nearestRoad(x,z){const M=(W.yG||yolGoz()).M,I=Math.floor(x/96),J=Math.floor(z/96);let b=1e18,R=-1,q=0;for(let h=0;h<140;h++){if(R>=0&&((h-1)*96)**2>b)break;for(let i=-h;i<=h;i++)for(let j=-h;j<=h;j+=Math.abs(i)==h||!h?1:2*h){const L=M.get((I+i)*4096+J+j);if(L)for(let k=0;k<L.length;k+=2){const p=W.roads[L[k]].P[L[k+1]],d=(p[0]-x)**2+(p[1]-z)**2;if(d<b){b=d;R=L[k];q=L[k+1]}}}}const r=W.roads[R],o={r,i:q,x:r.P[q][0],z:r.P[q][1]};const n=Math.min(o.r.P.length-1,o.i+1),p=Math.max(0,o.i-1);o.a=Math.atan2(o.r.P[n][0]-o.r.P[p][0],o.r.P[n][1]-o.r.P[p][1]);o.d=Math.sqrt(b);return o}
// yol ağında rota (Dijkstra, düğüm: sahalar + kavşak)
function route(from,to){const D={[from]:0},prev={},Q=new Set(W.roads.flatMap(r=>r.n));while(Q.size){let u=null;for(const n of Q)if(D[n]!=null&&(u==null||D[n]<D[u]))u=n;if(u==null)break;Q.delete(u);W.roads.forEach(({n:[a,b],P},i)=>{const v=a==u?b:b==u?a:null;if(!v)return;const c=D[u]+P.length*(W.roads[i].dag&&Nav.cz&&!Nav.kz?3.2:2)+Kopru.ceza(i)+(Nav.cz?Teh.ceza(i):0)+(Nav.kz&&Konak.K.some(k=>k.ri==i)?2e4:0);if(D[v]==null||c<D[v]){D[v]=c;prev[v]=[u,i]}})}
  if(D[to]==null)return{pts:[],len:0};const out=[];let n=to;while(prev[n]){const[u,i]=prev[n],P=W.roads[i].P;out.unshift(W.roads[i].n[0]==u?P:P.slice().reverse());n=u}const F=out.flat();return{pts:F,len:F.length*2,ceza:D[to]-F.length*2}}
// bulunduğun yerden bir sahaya: en yakın yola çık, kısa ucundan devam et
function rotaBul(x,z,to){const S=SITES[to];if(Math.hypot(x-S.x,z-S.z)<S.r)return{pts:[],len:0};for(const k in SITES){const s=SITES[k];if(Math.hypot(x-s.x,z-s.z)<s.r)return route(k,to)}
  const o=nearestRoad(x,z),P=o.r.P;let b=null;for(const e of[0,1]){const n=o.r.n[e],q=n==to?{pts:[],len:0}:route(n,to);if(n!=to&&!q.pts.length)continue;const len=(e?P.length-1-o.i:o.i)*2+q.len,cz=len+(q.ceza||0)+Kopru.arada(W.roads.indexOf(o.r),o.i,e);if(!b||cz<b.cz)b={len,cz,pts:[[x,z],...(e?P.slice(o.i):P.slice(0,o.i+1).reverse()),...q.pts]}}
  return b||{pts:[],len:0}}
