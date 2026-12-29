'use strict';
// ---- Dünya: yükseklik haritası, yollar, nehir, sahalar ----
const WS=2048, HN=1024, HC=WS/HN, WL=8;      // boyut, çözünürlük, hücre, su seviyesi
const SITES={
  depo:{ad:'Merkez Depo',x:0,z:640,h:17,r:62},
  koy:{ad:'Yayla Köyü',x:-620,z:-400,h:60,r:66},
  santiye:{ad:'Baraj Şantiyesi',x:560,z:-440,h:50,r:58},
  ocak:{ad:'Taş Ocağı',x:705,z:385,h:38,r:60},
  hizar:{ad:'Orman Hızarı',x:-650,z:330,h:30,r:54}
};
const RIVER=[[-1100,130],[-900,90],[-720,60],[-500,95],[-300,30],[-120,60],[0,95],[160,70],[340,20],[540,-20],[755,-45],[930,-90],[1100,-60]];
const ROADS=[
  {a:17,b:15,p:[[0,596],[-30,520],[-62,440],[20,350],[66,280],[20,200],[2,140],[0,95],[4,40],[26,-20],[20,-90]]},
  {a:15,b:60,p:[[20,-90],[-60,-160],[-150,-150],[-230,-95],[-320,-140],[-350,-240],[-430,-300],[-500,-270],[-560,-330],[-585,-370]]},
  {a:15,b:50,p:[[20,-90],[95,-170],[190,-150],[260,-200],[270,-300],[360,-350],[430,-300],[500,-350],[528,-405]]},
  {a:17,b:38,p:[[46,640],[150,650],[230,590],[290,500],[390,520],[470,560],[540,480],[600,400],[662,390]]},
  {a:17,b:30,p:[[-46,640],[-150,655],[-240,600],[-280,500],[-380,470],[-460,510],[-540,450],[-570,370],[-610,340]]},
  {a:38,b:50,kopru:1,p:[[740,350],[815,280],[830,180],[775,110],[758,30],[754,-45],[750,-120],[800,-210],[740,-290],[660,-330],[600,-410]]},
  {a:30,b:60,p:[[-685,300],[-770,250],[-800,170],[-735,110],[-722,60],[-730,-10],[-800,-80],[-790,-190],[-720,-230],[-740,-320],[-670,-370]]}
];
const W={H:null,D:null,N:null,wet:0,plats:[],piles:[],pileOn:false,rain:0,bridge:null,roads:[]};
function spline(P,step){           // Catmull-Rom örnekleme
  const c=new THREE.CatmullRomCurve3(P.map(p=>V3(p[0],0,p[1])),false,'centripetal'),n=Math.ceil(c.getLength()/step);c.arcLengthDivisions=600;c.updateArcLengths();
  return c.getSpacedPoints(n).map(p=>[p.x,p.z])}
function segDist(px,pz,P){let b=1e9,bi=0,bt=0;for(let i=0;i<P.length-1;i++){const ax=P[i][0],az=P[i][1],dx=P[i+1][0]-ax,dz=P[i+1][1]-az,t=clamp(((px-ax)*dx+(pz-az)*dz)/(dx*dx+dz*dz)),x=ax+dx*t-px,z=az+dz*t-pz,d=x*x+z*z;if(d<b){b=d;bi=i;bt=t}}return[Math.sqrt(b),bi,bt]}
function baseH(x,z){
  const e=sstep(620,1010,Math.max(Math.abs(x),Math.abs(z)));
  const m=ridged(x*.0021+3.1,z*.0021-1.7,5), hl=fbm(x*.0042,z*.0042,5);
  const mt=sstep(.38,.8,m+.25*e);
  return 24+hl*34+mt*(70+90*e)+e*46+m*18}
function buildWorld(){
  const H=W.H=new Float32Array(HN*HN),riv=spline(RIVER,14);W.riv=riv;
  const at=i=>-WS/2+i*HC;
  // kaba ızgara: nehir uzaklığı ve yol koridoru (8 m)
  const CN=256,CS=8,rd=new Float32Array(CN*CN),cd=new Float32Array(CN*CN),ch=new Float32Array(CN*CN);
  for(let j=0;j<CN;j++)for(let i=0;i<CN;i++)rd[j*CN+i]=segDist(-WS/2+i*CS,-WS/2+j*CS,riv)[0];
  const cs=(A,x,z)=>{let u=clamp((x+WS/2)/CS,0,CN-1.001),v=clamp((z+WS/2)/CS,0,CN-1.001),i=u|0,j=v|0;u-=i;v-=j;const k=j*CN+i;return(A[k]*(1-u)+A[k+1]*u)*(1-v)+(A[k+CN]*(1-u)+A[k+CN+1]*u)*v};
  W.rivDist=(x,z)=>cs(rd,x,z);
  const natural=(x,z)=>{const d=cs(rd,x,z);return lerp(WL+2.6+d*.02,baseH(x,z),sstep(20,190,d))};
  // yol profilleri
  for(const r of ROADS){
    const P=spline(r.p,2),n=P.length,h=new Float64Array(n),pin=new Uint8Array(n);
    for(let i=0;i<n;i++){h[i]=lerp(r.a,r.b,i/(n-1))*.45+natural(P[i][0],P[i][1])*.55;const d=W.rivDist(P[i][0],P[i][1]);
      if(r.kopru?d<23:d<13){h[i]=r.kopru?WL+3.4:WL-.42;pin[i]=1}if(i<7){h[i]=r.a;pin[i]=1}if(i>n-8){h[i]=r.b;pin[i]=1}}
    for(let k=0;k<900;k++){for(let i=1;i<n-1;i++)if(!pin[i])h[i]=.5*h[i]+.25*(h[i-1]+h[i+1])}
    const mx=.23;for(let k=0;k<40;k++){for(let i=1;i<n;i++)if(!pin[i])h[i]=clamp(h[i],h[i-1]-mx,h[i-1]+mx);for(let i=n-2;i>=0;i--)if(!pin[i])h[i]=clamp(h[i],h[i+1]-mx,h[i+1]+mx)}
    W.roads.push({P,h,pin,kopru:!!r.kopru})}
  const S=[];W.roads.forEach((r,ri)=>r.P.forEach((p,i)=>{if(i%4==0)S.push([p[0],p[1],r.h[i]])}));
  for(let j=0;j<CN;j++)for(let i=0;i<CN;i++){const x=-WS/2+i*CS,z=-WS/2+j*CS;let b=1e9,wS=0,hS=0;for(const s of S){const dx=s[0]-x,dz=s[1]-z,d=dx*dx+dz*dz;if(d<b)b=d;if(d<30000){const w=1/(d*d+4000);wS+=w;hS+=w*s[2]}}cd[j*CN+i]=Math.sqrt(b);ch[j*CN+i]=wS?hS/wS:0}
  for(let j=0;j<HN;j++)for(let i=0;i<HN;i++){const x=at(i),z=at(j);let h=natural(x,z);
    const d=cs(cd,x,z);if(d<130){const k=1-sstep(14,125,d);h=lerp(h,cs(ch,x,z)+(h-cs(ch,x,z))*.12,k*.93)}
    const r=cs(rd,x,z);if(r>14&&h<WL+1.2)h=lerp(h,WL+1.2,sstep(14,26,r));
    if(r<16){const b=WL-1.9+fbm(x*.05,z*.05,2)*.8;h=lerp(b,h,sstep(5,17,r))}
    H[j*HN+i]=h}
  for(const k in SITES){const s=SITES[k],R=s.r+46,i0=Math.max(0,(s.x-R+WS/2)/HC|0),i1=Math.min(HN-1,(s.x+R+WS/2)/HC|0),j0=Math.max(0,(s.z-R+WS/2)/HC|0),j1=Math.min(HN-1,(s.z+R+WS/2)/HC|0);
    for(let j=j0;j<=j1;j++)for(let i=i0;i<=i1;i++){const d=Math.hypot(at(i)-s.x,at(j)-s.z)+fbm(at(i)*.03,at(j)*.03,2)*14,q=j*HN+i;H[q]=lerp(s.h,H[q],sstep(s.r,s.r+42,d))}}
  // ince yol oyma + veri dokusu: R=işaretli yanal uzaklık, G=çamur, B=tekerlek izi gücü, A=saha
  const D=W.D=new Float32Array(HN*HN*4),best=new Float32Array(HN*HN).fill(1e9),ww=new Float32Array(HN*HN),hh=new Float32Array(HN*HN),own=new Int8Array(HN*HN).fill(-1);
  for(let q=0;q<HN*HN;q++)D[q*4]=16;
  W.roads.forEach((r,ri)=>{const R=22,n=r.P.length;for(let k=0;k<n-1;k++){const[ax,az]=r.P[k],[bx,bz]=r.P[k+1],dx=bx-ax,dz=bz-az,L=dx*dx+dz*dz,sl=Math.sqrt(L);
      if(r.kopru&&W.rivDist(ax,az)<20.5)continue;
      const i0=Math.max(0,Math.ceil((ax-R+WS/2)/HC)),i1=Math.min(HN-1,(ax+R+WS/2)/HC|0),j0=Math.max(0,Math.ceil((az-R+WS/2)/HC)),j1=Math.min(HN-1,(az+R+WS/2)/HC|0);
      const mud=clamp(.5+.75*pn(k*.021+ri*9.7,ri*3.3)+.35*pn(k*.07,ri)+.45*(1-sstep(15,70,W.rivDist(ax,az))),.06,1), fade=sstep(0,16,Math.min(k,n-1-k));
      for(let j=j0;j<=j1;j++)for(let i=i0;i<=i1;i++){const x=at(i),z=at(j),t=clamp(((x-ax)*dx+(z-az)*dz)/L),ex=ax+dx*t-x,ez=az+dz*t-z,d=Math.hypot(ex,ez);if(d>R)continue;const q=j*HN+i,w=1/(d*d*d*d+.5);
        ww[q]+=w;hh[q]+=w*lerp(r.h[k],r.h[k+1],t);
        if(d<best[q]){best[q]=d;own[q]=ri;D[q*4]=clamp(((x-ax)*dz-(z-az)*dx)/sl>0?d:-d,-16,16);D[q*4+1]=mud;D[q*4+2]=fade}}}});
  for(let q=0;q<HN*HN;q++)if(ww[q]){const d=best[q],h=hh[q]/ww[q],dh=Math.abs(H[q]-h);H[q]=lerp(h,H[q],sstep(4.4,clamp(5.4+dh*1.7,8,21.5),d));if(d>9)D[q*4+1]*=1-sstep(9,20,d)}
  for(const k in SITES){const s=SITES[k];for(let j=0;j<HN;j++){const z=at(j);if(Math.abs(z-s.z)>s.r+20)continue;for(let i=0;i<HN;i++){const x=at(i);if(Math.abs(x-s.x)>s.r+20)continue;const d=Math.hypot(x-s.x,z-s.z)+fbm(x*.05,z*.05,2)*12,a=1-sstep(s.r-10,s.r,d),q=(j*HN+i)*4;D[q+3]=Math.max(D[q+3],a);D[q+2]*=1-a}}}
  // makro normal + orman + eğrilik AO
  const N=W.N=new Uint8Array(HN*HN*4),g=(i,j)=>H[clamp(j,0,HN-1)*HN+clamp(i,0,HN-1)];
  for(let j=0;j<HN;j++)for(let i=0;i<HN;i++){const nx=(g(i-1,j)-g(i+1,j))/(2*HC),nz=(g(i,j-1)-g(i,j+1))/(2*HC),l=1/Math.hypot(nx,1,nz),q=(j*HN+i)*4,x=at(i),z=at(j);
    const cur=(g(i-4,j)+g(i+4,j)+g(i,j-4)+g(i,j+4))/4-g(i,j);
    N[q]=(nx*l*.5+.5)*255;N[q+1]=(nz*l*.5+.5)*255;N[q+2]=sstep(-.12,.3,fbm(x*.006+40,z*.006,3)+.12)*255;N[q+3]=clamp(1-cur*.09,.35,1)*255}
  W.D16=new Uint16Array(HN*HN*4);for(let q=0;q<HN*HN*4;q++)W.D16[q]=THREE.DataUtils.toHalfFloat(D[q]);
  // köprü
  const br=W.roads[5];let bi=0,bd=1e9;br.P.forEach((p,i)=>{const d=W.rivDist(p[0],p[1]);if(d<bd){bd=d;bi=i}});
  const p0=br.P[bi-6],p1=br.P[bi+6],an=Math.atan2(p1[0]-p0[0],p1[1]-p0[1]);
  W.bridge={x:br.P[bi][0],z:br.P[bi][1],a:an,y:WL+3.4};W.plats.push({x:W.bridge.x,z:W.bridge.z,s:Math.sin(an),c:Math.cos(an),hw:3.4,hl:20.2,y:WL+3.47});
}
// yumuşak (bikuadratik B-spline) yükseklik: GPU ile birebir aynı
function macroH(x,z){let u=(x+WS/2)/HC,v=(z+WS/2)/HC;u=clamp(u,1.5,HN-2.5);v=clamp(v,1.5,HN-2.5);const i=Math.floor(u+.5),j=Math.floor(v+.5),a=u-i,b=v-j,H=W.H;
  const x0=.5*(.5-a)*(.5-a),x2=.5*(.5+a)*(.5+a),x1=1-x0-x2,y0=.5*(.5-b)*(.5-b),y2=.5*(.5+b)*(.5+b),y1=1-y0-y2,k=j*HN+i;
  return y0*(x0*H[k-HN-1]+x1*H[k-HN]+x2*H[k-HN+1])+y1*(x0*H[k-1]+x1*H[k]+x2*H[k+1])+y2*(x0*H[k+HN-1]+x1*H[k+HN]+x2*H[k+HN+1])}
const _d=new Float32Array(4);
function dataAt(x,z,o=_d){let u=clamp((x+WS/2)/HC,0,HN-1.001),v=clamp((z+WS/2)/HC,0,HN-1.001);const i=u|0,j=v|0,D=W.D;u-=i;v-=j;const k=(j*HN+i)*4,a=(1-u)*(1-v),b=u*(1-v),c=(1-u)*v,d=u*v,n=HN*4;
  for(let q=0;q<4;q++)o[q]=D[k+q]*a+D[k+4+q]*b+D[k+n+q]*c+D[k+n+4+q]*d;return o}
function detailH(x,z,D){const d=Math.abs(D[0]),on=1-sstep(2.9,4.6,d),m=clamp(D[1]+W.wet*.3)*(1-D[3]);
  const w1=Math.sin(x*.9+Math.sin(z*.7)*1.3)*Math.sin(z*.83+Math.sin(x*.6)*1.1),w2=Math.sin(x*2.3+z*.7)*Math.sin(z*2.1-x*.9);
  const r=(d-1.02)/.36,rut=Math.exp(-r*r)*D[2];
  return on*(1-D[3])*(-rut*(.15+.09*w1)*(.25+m)-Math.max(0,w1-.35)*.24*m+w2*.03)+(1-on)*(1-D[3])*(w1*.05+Math.sin(x*.31+Math.sin(z*.23)*2)*Math.sin(z*.27+Math.sin(x*.19)*2)*.14)+D[3]*w2*.012}
// zemin sorgusu
const GR={h:0,mud:0,surf:0,water:0,det:0};
function ground(x,z,o=GR){const D=dataAt(x,z),m=macroH(x,z),det=detailH(x,z,D);let h=m+det;const on=1-sstep(3.4,5.2,Math.abs(D[0]));
  o.det=det;o.mud=clamp(on*clamp(D[1]+W.wet*.3)*(1-D[3])+(1-on)*(1-D[3])*(.18+W.wet*.35)+D[3]*W.wet*.12);
  o.surf=D[3]>.5?1:on>.5?0:2;            // 0 yol, 1 saha (çakıl), 2 arazi
  o.base=h;h+=Deform.get(x,z);
  for(const p of W.plats){const dx=x-p.x,dz=z-p.z,l=dx*p.s+dz*p.c,w=dx*p.c-dz*p.s;if(Math.abs(l)<p.hl&&Math.abs(w)<p.hw&&p.y>h-1){h=p.y;o.mud=0;o.surf=3}}
  if(W.pileOn)for(const p of W.piles)if(Math.abs(x-p.x)<p.S/2&&Math.abs(z-p.z)<p.S/2)h=Math.max(h,o.base-.05+p.at(x,z));
  o.h=h;o.water=o.surf==3?0:Math.max(0,WL-h);return o}
const groundH=(x,z)=>ground(x,z).h;
// ---- Çamur deformasyon haritası (tekerlek izleri) ----
const Deform={N:512,R:.18,A:new Uint8Array(512*512).fill(128),cx:0,cz:0,dirty:true,SC:.5,
  recenter(x,z){const c=Math.round(x/this.R),d=Math.round(z/this.R),N=this.N,h=N/2,A=this.A;let dx=c-this.cx,dz=d-this.cz;if(!dx&&!dz)return;
    if(Math.abs(dx)>=N||Math.abs(dz)>=N)A.fill(128);else{
      for(let k=0;k<Math.abs(dx);k++){const col=((dx>0?this.cx+h+k:this.cx-h-1-k)%N+N)%N;for(let j=0;j<N;j++)A[j*N+col]=128}
      for(let k=0;k<Math.abs(dz);k++){const row=((dz>0?this.cz+h+k:this.cz-h-1-k)%N+N)%N;A.fill(128,row*N,row*N+N)}}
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
function nearestRoad(x,z){let b=1e9,o=null;for(const r of W.roads)for(let i=0;i<r.P.length;i++){const d=(r.P[i][0]-x)**2+(r.P[i][1]-z)**2;if(d<b){b=d;o={r,i,x:r.P[i][0],z:r.P[i][1]}}}const n=Math.min(o.r.P.length-1,o.i+1),p=Math.max(0,o.i-1);o.a=Math.atan2(o.r.P[n][0]-o.r.P[p][0],o.r.P[n][1]-o.r.P[p][1]);o.d=Math.sqrt(b);return o}
// yol ağında rota (Dijkstra, düğüm: sahalar + kavşak)
const RN=[['depo','J'],['J','koy'],['J','santiye'],['depo','ocak'],['depo','hizar'],['ocak','santiye'],['hizar','koy']];
function route(from,to){const D={[from]:0},prev={},Q=new Set(['depo','J','koy','santiye','ocak','hizar']);while(Q.size){let u=null;for(const n of Q)if(D[n]!=null&&(u==null||D[n]<D[u]))u=n;if(u==null)break;Q.delete(u);RN.forEach(([a,b],i)=>{const v=a==u?b:b==u?a:null;if(!v)return;const c=D[u]+W.roads[i].P.length*2;if(D[v]==null||c<D[v]){D[v]=c;prev[v]=[u,i]}})}
  const out=[];let n=to;while(prev[n]){const[u,i]=prev[n],P=W.roads[i].P;out.unshift(RN[i][0]==u?P:P.slice().reverse());n=u}return{pts:out.flat(),len:D[to]}}
