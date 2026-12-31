'use strict';
// ---- Köprüler: ayrı tahta, kiriş, ayak ve korkuluk parçaları; sağlam / hasarlı / yıkık; tonaj, çökme ve malzemeyle parça parça onarım ----
// yerel eksen: z köprü boyunca (l), x enine (w). d: 0 sağlam, 1 hasarlı, 2 yıkık
const KPR={HL:20.2,HW:3.4,ST:.3,
  T:[{k:'ahsap',ad:'Ahşap köprü',c:[40,18],d:1},{k:'demir',ad:'Demir köprü',c:[56,30],d:1},{k:'kutuk',ad:'Kütük köprü',c:[36,14],d:2},{k:'beton',ad:'Beton köprü',c:[90,60],d:0}],
  // gereken malzeme: [hasarlı, yıkık] kütük, tahta, demir bağlantı
  G:{ahsap:[[3,9,2],[6,12,4]],demir:[[3,9,4],[6,12,8]],kutuk:[[3,6,2],[6,12,4]],beton:[[3,9,4],[6,12,8]]},ODUL:[1500,3800],MAL:['Tomruk','Ahşap tahta','Demir bağlantı'],AL:[1,3,2]};
// taşıma sınırı işe göre: köprünün payı (f) × o seferki toplam ağırlık. Küçük işte 12 tona iner, yük büyüdükçe köprüler de kalınlaşır
const KPF={kutuk:[.55,.95],ahsap:[.62,1.2],demir:[.85,1.45],beton:[1.7,2.2]},KPMIN=12;
const Kopru={L:[],tn:24,ipucu:'',el:null,g:{},t:0,
  // ================= parça kütüphanesi =================
  kutuphane(){const AH={c:[.42,.35,.275],r:.88,ly:8},A2={c:[.31,.245,.18],r:.9,ly:8},KB={c:[.60,.50,.40],r:.95,ly:12},KS={c:[.40,.28,.16],r:.9},PAS={c:[.95,.80,.70],r:.8,m:.25,ly:13},DM={c:[.075,.10,.085],r:.55,m:.45},BT={c:[.50,.49,.46],r:.95,ly:11},GV=SMZ.galv,ASF={c:[.075,.075,.078],r:.95,ly:4};
    const Y=(ad,f,o=[0,0,0])=>{const y=new Yapi();f(y,...o);const g=y.ag();g.of=V3(...o);this.g[ad]=g},kut=(y,P,r,m=KB,k=10)=>{const A=V3(...P[0]),B=V3(...P[1]),n=6,L=[];for(let i=0;i<=n;i++)L.push(A.clone().lerp(B,i/n));y.boru(L,t=>r*(1+.05*Math.sin(t*17+A.x*3)+.06*(.5-t)),m,k,0);const d=B.clone().sub(A).normalize();for(const[p,s]of[[A,-1],[B,1]]){const u=Math.abs(d.y)>.9?V3(1,0,0):V3(0,1,0),e=V3().crossVectors(u,d).normalize(),f=V3().crossVectors(d,e),R=r*(1+.06*(s<0?.5:-.5))*1.0;for(let i=0;i<k;i++){const q=a=>p.clone().addScaledVector(d,s*.006).addScaledVector(e,Math.cos(a)*R).addScaledVector(f,Math.sin(a)*R),a=q(i/k*TAU),b=q((i+1)/k*TAU),n=d.clone().multiplyScalar(s),c=p.clone().addScaledVector(d,s*.006);s>0?y.uc(c,a,b,KS,n,n,n):y.uc(c,b,a,KS,n,n,n)}}};
    for(let i=0;i<4;i++){Y('tahta'+i,(y,a,b,c)=>{y.kutu(a,b,c,6.92-(i%3)*.05,.085,.272,i%2?AH:A2,.012);for(const s of[-2.5,-1.3,0,1.3,2.5])for(const t of[-.07,.07])y.torna([[0,.047],[.012,.046],[.014,.042]],SMZ.celik,a+s,b,c+t,'y',6)},[i*2.3,i*1.7,i*1.13]);
      Y('yari'+i,(y,a,b,c)=>{const L=2.5+i*.25;y.kutu(a,b,c,L,.085,.272,i%2?AH:A2,.012);for(let q=0;q<5;q++)y.kutu(a+L/2+.05+q%3*.07,b-.02+q%2*.03,c-.11+q*.054,.34+q%2*.2,.03,.045,KS,.008,[0,(q-2)*.05,(q%2-.5)*.2])},[i*1.9,i*1.3,i*.77]);
      Y('kutuk'+i,(y,a,b,c)=>kut(y,[[a-3.5-(i%3)*.06,b,c],[a+3.5+(i%2)*.09,b,c]],.142+i*.004,KB,9),[i*1.7,i*.9,i*1.1])}
    Y('iz',(y,a,b,c)=>{for(const x of[-.23,0,.23])y.kutu(a+x,b,c,.215,.05,2.46,AH,.009)},[.6,.2,.4]);
    Y('kiris0',y=>kut(y,[[0,0,-5.25],[0,0,5.25]],.2));Y('kiris1',y=>kut(y,[[0,0,5.2],[0,0,-5.2]],.185));
    Y('kirisD',y=>{y.kutu(0,.15,0,.24,.022,10.1,PAS,.004);y.kutu(0,-.15,0,.24,.022,10.1,PAS,.004);y.kutu(0,0,0,.018,.28,10.1,PAS,.002)});
    // ayaklar: tepesi y=0, dibi nehir yatağında
    Y('ayakA',y=>{for(const x of[-2.7,-.95,.95,2.7])kut(y,[[x*1.12,-7.4,0],[x,-.1,0]],.2,KB,11);y.kutu(0,.0,0,6.9,.32,.36,AH,.02);for(const z of[-.24,.24]){y.kutu(0,-1.75,z,6.1,.2,.075,A2,.01,[0,0,.36]);y.kutu(0,-1.75,z*1.32,6.1,.2,.075,A2,.01,[0,0,-.36]);y.kutu(0,-3.1,z,6.4,.22,.08,AH,.01)}for(const x of[-2.7,-.95,.95,2.7])for(const s of[1,-1])y.torna([[0,.03],[.035,.03],[.04,0]],GV,x,-3.1,.24*s+.04*s,'z',8)});
    Y('ayakK',y=>{for(let k=0;k<13;k++){const h=-.16-k*.32,e=1+k*.028;if(k%2)for(const z of[-.85,.85])kut(y,[[-3.35*e,h,z*e],[3.35*e,h,z*e]],.165,KB,9);else for(const x of[-2.9,0,2.9])kut(y,[[x*e,h,-1.25*e],[x*e,h,1.25*e]],.165,KB,9)}for(const x of[-2.2,-1,.9,2])y.kutu(x,-3.6,0,1.1,1.5,1.3,{c:[.5,.48,.45],r:.95,ly:3},.22,[.2*x,.5*x,.1])});
    Y('ayakD',y=>{for(const x of[-2.3,2.3]){y.torna([[.24,-3.2],[.24,0]],DM,x,0,0,'y',18);y.torna([[0,-7.4],[.75,-7.4],[.7,-3.2],[.62,-3.05],[0,-3.05]],BT,x,0,0,'y',20);for(const h of[-.05,-3.0])y.torna([[.24,0],[.33,0],[.33,.05],[.24,.05]],DM,x,h,0,'y',18)}y.kutu(0,.0,0,6.9,.30,.34,PAS,.01);y.boru([[-2.2,-2.8,0],[2.2,-.4,0]],.055,DM,10);y.boru([[2.2,-2.8,0],[-2.2,-.4,0]],.055,DM,10)});
    Y('ayakB',y=>{for(const x of[-2.1,2.1])y.torna([[.52,-7.4],[.52,-.2]],BT,x,0,0,'y',24);y.kutu(0,-.05,0,6.9,.62,1.1,BT,.05)});
    // korkuluk parçası (2,525 m); dış kenarda x=0
    const PB=2.525;Y('korkA',y=>{y.kutu(0,.46,0,.15,1.5,.15,AH,.015);y.kutu(-.02,1.08,PB/2,.07,.16,PB+.08,A2,.012);y.kutu(-.02,.62,PB/2,.06,.14,PB+.08,AH,.012);y.kutu(-.12,.10,PB/2,.2,.2,PB,A2,.02);y.boru([[.02,.12,.05],[.33,-.28,.05]],.04,A2,8);for(const h of[.62,1.08])y.torna([[0,.03],[.022,.03],[.026,0]],GV,.05,h,0,'x',8)},[0,0,0]);
    Y('korkK',y=>{kut(y,[[0,-.4,0],[0,1.18,0]],.085,KB,8);kut(y,[[-.02,1.05,-.05],[-.02,1.08,PB+.05]],.062,KB,8);kut(y,[[.0,.6,-.05],[0,.57,PB+.05]],.052,KB,8);kut(y,[[-.14,.12,-.02],[-.14,.12,PB+.02]],.12,KB,9)});
    Y('korkD',y=>{const I=(a,b,g=.1)=>{const A=V3(...a),B=V3(...b),d=B.clone().sub(A),l=d.length(),r=Math.atan2(d.y,d.z);y.kutu((A.x+B.x)/2,(A.y+B.y)/2,(A.z+B.z)/2,g,.09,l,DM,.006,[-r,0,0])};I([0,1.62,0],[0,1.62,PB],.16);I([0,-.12,0],[0,-.12,PB],.16);I([0,-.1,0],[0,1.6,0]);I([0,-.05,.02],[0,1.58,PB-.02],.07);for(const[h,z]of[[1.52,.08],[.02,.08]]){y.kutu(-.05,h,z,.02,.30,.34,DM,.004);for(const a of[-.09,.09])for(const c of[-.1,.1])y.torna([[0,-.02],[.016,-.02],[.018,0]],GV,-.06,h+a,z+c,'x',6)}y.kutu(-.10,.62,PB/2,.03,.16,PB,GV,.004)});
    Y('korkB',y=>{y.kutu(0,.32,PB/2,.32,.72,PB,BT,.05);y.kutu(-.0,.86,.4,.07,.40,.07,GV,.005);y.boru([[0,1.05,0],[0,1.05,PB]],.045,GV,10,0)});
    Y('plak',y=>{y.kutu(0,-.12,0,7.1,.26,10.12,BT,.01);y.kutu(0,.022,0,6.5,.05,10.12,ASF,.004);for(const x of[-2.5,-.85,.85,2.5])y.kutu(x,-.55,0,.42,.62,10.05,BT,.02)});
    // kıyı ayağı: üst yüzü tabliye altında
    Y('kiyiA',y=>{for(let k=0;k<12;k++)kut(y,[[-3.9,-.62-k*.33,(k%2)*.05],[3.9,-.62-k*.33,(k%2)*.05]],.17,KB,9);for(const x of[-3.6,-1.2,1.2,3.6])kut(y,[[x,-5,.30],[x,-.2,.30]],.17,KB,9)});Y('kiyiB',y=>{y.kutu(0,-2.4,0,8.6,4.4,1.1,BT,.06);for(const s of[1,-1])y.kutu(s*4.3,-2.35,-1.6,.45,5.6,3.4,BT,.05,[0,s*.2,0])});
    Y('bag',y=>{y.kutu(0,0,0,.05,.42,.26,GV,.006);for(const a of[-.13,.13])for(const c of[-.08,.08])y.torna([[0,.05],[.022,.05],[.026,.025]],SMZ.celik,0,a,c,'x',6)});
    // malzeme ve uyarı
    Y('istif',y=>{for(const z of[-1.2,1.2])y.kutu(0,.06,z,1.6,.12,.14,A2,.01)});Y('paket',y=>{y.kutu(0,.0,0,.27,.07,3.1,AH,.01)},[.8,.1,.3]);Y('sandik',y=>{y.kutu(0,.2,0,.85,.36,.55,AH,.012);for(const z of[-.2,.2])y.kutu(0,.2,z,.89,.38,.05,A2,.008);y.kutu(0,.39,0,.72,.02,.42,SMZ.celik,.004)});Y('demirler',y=>{for(let i=0;i<2;i++){y.kutu(i*.16-.08,.03,0,.05,.05,.42,GV,.005);y.kutu(i*.16-.08,.08,.0,.12,.02,.30,GV,.004)}});
    Y('tomruk',y=>kut(y,[[0,0,-1.9],[0,0,1.9]],.2,KB,11));
    Y('bariyer',y=>{const K={c:[.55,.03,.02],r:.5},B={c:[.8,.8,.78],r:.5};for(const x of[-2.6,2.6]){y.kutu(x,.65,0,.1,1.3,.1,AH,.01);y.boru([[x,.9,0],[x,.04,-.7]],.035,A2,7);y.boru([[x,.9,0],[x,.04,.7]],.035,A2,7)}for(const h of[.62,1.08])for(let i=0;i<10;i++)y.kutu(-2.88+i*.64,h,.07,.64,.24,.03,i%2?K:B,.003,[0,0,0])});
    Y('lamba',y=>{y.kutu(0,.07,0,.16,.12,.11,{c:[.7,.45,.03],r:.5},.012);y.torna([[.085,-.03],[.09,0],[.085,.03]],SMZ.celik,0,.22,0,'z',18)});
    Y('direk',y=>{y.torna([[.035,-.3],[.035,2.35]],GV,0,0,0,'y',10)})},
  // ================= kurulum =================
  kur(scene){this.sc=scene;this.kutuphane();this.kan=new THREE.MeshBasicMaterial({color:0xffa52a,toneMapped:false});this.sec();W.bridges.forEach((b,i)=>{b.i=i;b.k=b.T.k;b.P=[];b.lam=[];b.lv=[];b.su??=WL;b.s=Math.sin(b.a);b.c=Math.cos(b.a);b.Y=b.y+.07;b.NP=Math.floor(KPR.HL*2/KPR.ST);b.o=new THREE.Group();b.o.position.set(b.x,b.Y,b.z);b.o.rotation.y=b.a;b.o.updateMatrixWorld(true);scene.add(b.o);b.col=[];b.an=new Set();b.eg=0;b.sal=0;b.kork=[];
      for(const s of[-1,1])for(let q=0;q<16;q++){const[x,z]=this.yer(b,-20.2+(q+.5)*2.525,3.62*s);b.kork.push(Col.add({x,z,s:b.s,c:b.c,hw:.16,hl:1.26,y1:b.Y+1.5}))}
      this.durum(b,null);this.L.push(b)})},
  // parçalar yalnız yaklaşınca kurulur (66 köprü birden belleği doldurmasın)
  ciz(b){this.parcala(b);this.levha(b);this.oturt(b)},
  // tür ve başlangıç hâli: tek erişimli yolda hep geçilir; başka yolu olan yerde hasarlı ya da yıkık çıkabilir
  sec(){const R=W.roads,r=rng(2911),bag=K=>{const E=new Map(),D=new Set();R.forEach((q,i)=>{for(const n of q.n)D.add(n);if(!K.has(i))for(const e of[0,1])(E.get(q.n[e])||E.set(q.n[e],[]).get(q.n[e])).push(q.n[1-e])});const S=[R[0].n[0]],V=new Set(S);while(S.length)for(const n of E.get(S.pop())||[])if(!V.has(n)){V.add(n);S.push(n)}return V.size==D.size},K=new Set();
    W.bridges.forEach((b,i)=>{if(i<4){b.T=KPR.T[i];b.d0=b.T.d;if(b.d0==2)K.add(b.ri)}});
    W.bridges.forEach((b,i)=>{if(i<4)return;const q=R[b.ri],v=r(),d=r(),ana=!q.dar;b.T=KPR.T[ana?(v<.42?1:v<.74?0:3):(v<.44?2:v<.84?0:1)];const tek=!bag(new Set([...K,b.ri]));b.d0=b.T.k=='beton'?0:tek?(d<.5?1:0):ana?(d<.40?0:d<.76?1:2):d<.22?0:d<.58?1:2;if(b.d0==2){if(K.size>15&&!K.has(b.ri))b.d0=1;else K.add(b.ri)}})},
  yer:(b,l,w)=>[b.x+b.s*l+b.c*w,b.z+b.c*l-b.s*w],
  ic(b,x,z,o){const dx=x-b.x,dz=z-b.z;o[0]=dx*b.s+dz*b.c;o[1]=dx*b.c-dz*b.s;return o},
  // başlangıçtaki hali ya da kayıttan
  durum(b,k){const r=rng(b.i*97+13);b.tk=new Uint8Array(b.NP);b.sk=[0,0,0,0];b.ky=new Uint8Array(32);b.hp=[1,1,1,1];b.cat=0;b.gor=0;b.is=null;b.d=b.d0;b.on=0;b.son=-9;
    if(k){b.on=k.o?1:0;b.son=Number.isFinite(k.n)?k.n:-9;b.d=k.d|0;b.gor=k.g|0;b.cat=k.c|0;for(const i of k.t||[])if(i<b.NP)b.tk[i]=1;for(const i of k.r||[])if(i<32)b.ky[i]=1;b.sk=(k.s||[0,0,0,0]).slice(0,4);b.hp=b.sk.map(q=>q?0:b.d?.7:1);if(k.i)b.is=k.i}
    else if(b.d==1){this.zedele(b,r)}else if(b.d==2){this.zedele(b,r);this.yik(b,1);this.yik(b,2)}
    this.hesap(b);if(b.M)this.oturt(b);this.saha(b)},
  zedele(b,r=Math.random){let i=8+r()*6|0;while(i<b.NP-8){const n=r()<.55?1:r()<.7?2:3;for(let q=0;q<n;q++)b.tk[i+q]=1;i+=n+5+r()*13|0}for(let q=0;q<32;q++)if(r()<.24)b.ky[q]=1;b.cat=1;b.hp=[.7,.7,.7,.7]},
  yik(b,s){b.sk[s]=1;b.hp[s]=0;const p=b.NP/4;for(let i=Math.ceil(s*p);i<Math.min(b.NP,(s+1)*p);i++)b.tk[i]=1;for(let q=0;q<4;q++){b.ky[s*4+q]=1;b.ky[16+s*4+q]=1}},
  // tabliye yüksekliği: dar boşlukta teker çöker, genişte düşer
  hesap(b){const d=b.dy=new Float32Array(b.NP);for(let i=0;i<b.NP;){if(!b.tk[i]){i++;continue}let j=i;while(j<b.NP&&b.tk[j])j++;const G=(j-i)*KPR.ST,v=G<.95?-(.52-Math.sqrt(.2704-G*G/4)):-99;for(;i<j;i++)d[i]=v}
    for(let q=0;q<32;q++){const c=b.kork[q],on=!b.ky[q];if(on&&c.kap){Col.add(c);c.kap=0}else if(!on&&!c.kap){Col.sil(c);c.kap=1}}
    const us=this.sinir(b),al=Math.max(KPMIN-2,Math.round(us*.68));b.kap=b.d==0?us:b.d==1?Math.round(lerp(al,us,b.is?this.oran(b)*.8:0)):0;this.levha(b)},
  // sağlam köprünün sınırı (ton); onarılan köprü o günkü işi rahat taşır
  sinir(b,on=b.on){const[a,c]=KPF[b.T.k],f=lerp(a,c,((b.i*37+11)%29)/28);return clamp(Math.round(this.tn*(on?Math.max(f,1.25):f)),KPMIN,Math.max(b.T.c[0],this.tn*1.3|0))},
  // sipariş alınınca: sınırlar o işin ağırlığına göre yenilenir, güzergâhtaki köprülerden biri çoğu zaman yıkılmış çıkar
  agir(j){const v=j.kg?Vehs[0]:Vehs.find(q=>q.id=='kamyon');return((j.kg?v.mass+(v.trailer?v.trailer.mass-(v.trailer.cargoM||0):0):v.mass0||v.mass)/1000)+(j.ton||0)},
  sefer(j){this.tn=clamp(this.agir(j),14,120);for(const b of this.L)this.hesap(b);if(j.hk||G.done<2||Ag.oda&&Ag.kurucu()!=Ag.ben)return;const P=route(j.from,j.to).pts,p=(G.veh||G.yolcu)?.pos||Me.pos,B=this.L.filter(b=>b.d<2&&!b.is&&b.T.k!='beton'&&G.done-b.son>2&&Math.hypot(b.x-p.x,b.z-p.z)>260&&P.some(q=>Math.abs(q[0]-b.x)<14&&Math.abs(q[1]-b.z)<14));if(P.some((q,i)=>i%6==0&&this.L.some(b=>b.d==2&&Math.hypot(q[0]-b.x,q[1]-b.z)<16))||!B.length||Math.random()>.85)return;const b=B[Math.random()*B.length|0];this.coksun(b)},
  coksun(b){this.zedele(b);this.yik(b,1);this.yik(b,2);b.d=2;b.is=null;b.on=0;b.gor=0;this.sahaSil(b);this.hesap(b);if(b.M)this.oturt(b);this.yolla(b)},
  yuk(b,l){const i=Math.floor((l+KPR.HL)/KPR.ST),d=b.dy[i<0?0:i>=b.NP?b.NP-1:i];return d<-9?-1e9:b.Y+d-b.eg*Math.sin(PI*(((l+KPR.HL)/10.1)%1))},
  // ================= parçalar =================
  parcala(b){const P=b.P=[],r=rng(b.i*31+5),T=b.k,ek=(g,x,y,z,o={},rx=0,ry=0,rz=0)=>{const p={g,p:V3(x,y,z),q:new THREE.Quaternion().setFromEuler(new THREE.Euler(rx,ry,rz)),r:[r(),r(),r(),r()],...o};P.push(p);return p};
    if(T!='beton'){const kt=T=='kutuk';for(let i=0;i<b.NP;i++){const z=-KPR.HL+(i+.5)*KPR.ST,v=r()*4|0;ek((kt?'kutuk':'tahta')+v,(r()-.5)*.12,kt?-.105:-.043,z,{t:'tahta',i,ton:.72+r()*.5},(r()-.5)*(kt?0:.02),(r()-.5)*.014,(r()-.5)*.006);ek('yari'+v,0,kt?-.13:-.05,z,{t:'yari',i,y:r()<.5?1:-1,ton:.7+r()*.4})}
      for(const s of[-1,1])for(let q=0;q<16;q++)ek('iz',s*1.02,.026,-KPR.HL+(q+.5)*2.525,{t:'iz',i:Math.floor((q+.5)*2.525/KPR.ST),ton:.7+r()*.45})}
    for(let s=0;s<4;s++){const z=-15.15+s*10.1;if(T=='beton')ek('plak',0,-.05,z,{t:'kiris',s});else if(T=='demir')for(const x of[-2.6,-1.3,0,1.3,2.6])ek('kirisD',x,-.26,z,{t:'kiris',s});else[-2.55,-1.3,0,1.3,2.55].forEach((x,q)=>ek('kiris'+q%2,x+(r()-.5)*.1,T=='kutuk'?-.47:-.29,z,{t:'kiris',s,no:q}));
      for(const y of[-1,1])for(let q=0;q<4;q++)ek('kork'+{ahsap:'A',kutuk:'K',demir:'D',beton:'B'}[T],y*3.52,T=='beton'?.0:-.02,-20.2+s*10.1+q*2.525,{t:'kork',s,i:(y>0?16:0)+s*4+q},0,0,0).y=y}
    const ay={ahsap:'A',kutuk:'K',demir:'D',beton:'B'}[T],ty=T=='kutuk'?-.68:T=='demir'?-.56:T=='beton'?-.86:-.66;for(const z of[-10.1,0,10.1])ek('ayak'+ay,0,ty,z,{t:'ayak',z});for(const s of[-1,1])ek(T=='beton'||T=='demir'?'kiyiB':'kiyiA',0,0,s*19.75,{t:'sabit'},0,s>0?0:PI,0);
    if(T!='beton')for(const z of[-10.1,0,10.1])for(const x of[-3.2,3.2])ek('bag',x+Math.sign(x)*.22,ty+.0,z,{t:'bag',z},0,0,0);
    // malzeme yığını, bekleyen tomruklar, bariyer ve levha (yerleri onarımla belirlenir)
    for(let i=0;i<12;i++)ek('paket',0,0,0,{t:'st1',i});for(let i=0;i<8;i++)ek('demirler',0,0,0,{t:'st2',i});ek('istif',0,0,0,{t:'st0'});ek('sandik',0,0,0,{t:'st0b'});for(let i=0;i<6;i++)ek('tomruk',0,0,0,{t:'tom',i});
    for(const s of[-1,1]){ek('bariyer',0,0,s*24.5,{t:'bar',s});ek('direk',4.5*s,0,s*25.5,{t:'sabit',yy:1})}
    // aynı ağın kopyaları tek çizimde
    const M=new Map();for(const p of P){const L=M.get(p.g)||M.set(p.g,[]).get(p.g);p.ix=L.length;L.push(p)}b.M=[];for(const[g,L]of M){const m=new THREE.InstancedMesh(this.g[g],MATS.stat,L.length);m.castShadow=!/bag|paket|demirler/.test(g);m.receiveShadow=true;m.frustumCulled=false;b.o.add(m);b.M.push(m);for(const p of L){p.m=m;p.cp=p.p.clone();p.cq=p.q.clone();p.cs=1;if(p.ton)m.setColorAt(p.ix,_kpC.setRGB(p.ton,p.ton*.985,p.ton*.96));else m.setColorAt(p.ix,_kpC.setRGB(1,1,1))}}
    b.lam=[-1,1].map(s=>{const m=new THREE.Mesh(this.g.lamba,MATS.stat),k=new THREE.Mesh(new THREE.CircleGeometry(.078,18),this.kan),k2=k.clone();m.add(k,k2);k.position.set(0,.22,.032);k2.position.set(0,.22,-.032);k2.rotation.y=PI;m.position.set(0,1.32,0);b.o.add(m);m.is_=[k,k2];return m});
    b.lv=[-1,1].map(s=>{const c=document.createElement('canvas');c.width=c.height=160;const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=4;const m=new THREE.Mesh(new THREE.CircleGeometry(.44,32),new THREE.MeshStandardMaterial({map:t,roughness:.45}));m.rotation.y=s>0?0:PI;m.castShadow=true;m.c=c;b.o.add(m);return m})},
  zem(b,l,w){const[x,z]=this.yer(b,l,w);return macroH(x,z)+Math.max(-.1,detailH(x,z,dataAt(x,z)))-b.Y},
  // parçanın şu anki durumuna göre olması gereken yer
  hedef(b,p){const o=_kpH;o.s=1;o.p.copy(p.p);o.q.copy(p.q);const st=b.sk,r=p.r,z=p.p.z,s=p.s??(p.i!=null&&(p.t=='tahta'||p.t=='yari'||p.t=='iz')?Math.min(3,Math.floor((z+KPR.HL)/10.1)):0);
    const cok=ad=>{/* yıkık açıklık: bir ucu ayakta, öteki suda */const ic=s==1?1:s==2?-1:s==0?1:-1,mz=(ic>0?-20.2+s*10.1:-10.1+s*10.1),a=ic*(.40+(ad||0)*.09);_kpV.set(0,-.35,mz);o.p.sub(_kpV);_kpQ.setFromAxisAngle(_kpX,a);o.p.applyQuaternion(_kpQ).add(_kpV);o.q.premultiply(_kpQ)};
    const su=()=>{o.p.set((r[0]-.5)*9,b.su+.03-b.Y+r[3]*.03,z+(r[1]-.5)*5);const g=this.zem(b,o.p.z,o.p.x)+.06;if(g>o.p.y)o.p.y=g;o.q.setFromEuler(_kpE.set((r[2]-.5)*.12,r[1]*3.1,(r[3]-.5)*.12))};
    switch(p.t){
      case'tahta':if(b.tk[p.i]){if(st[s]&&r[0]<.45){cok(r[1]);o.p.x+=(r[2]-.5)*.7;_kpQ.setFromEuler(_kpE.set((r[3]-.5)*.5,(r[1]-.5)*.7,(r[2]-.5)*.2));o.q.multiply(_kpQ)}else if(r[2]<.45)su();else o.s=0}break;
      case'yari':if(!b.tk[p.i]||st[s]||r[0]<.35)o.s=0;else{o.p.x=p.y*(3.4-1.4);o.q.setFromEuler(_kpE.set((r[1]-.5)*.12,p.y>0?PI:0,(p.y>0?1:-1)*(r[2]*.16)));o.p.y-=r[2]*.18}break;
      case'iz':{let n=0;for(let q=-4;q<=4;q++)n+=b.tk[p.i+q]?1:0;if(st[s]&&r[0]<.4)cok(r[1]);else if(n>=3)r[1]<.5?su():o.s=0;break}
      case'kiris':if(st[s]){if(r[3]<.25)su(),o.p.y-=.1;else cok(r[0]*1.6-.3)}else if(b.cat&&s==(b.i%2?2:1)&&p.no==2){o.p.y-=.16;_kpQ.setFromEuler(_kpE.set(.022,.03,0));o.q.multiply(_kpQ)}break;
      case'ayak':if(z==0&&st[1]&&st[2]||z<0&&st[0]&&st[1]||z>0&&st[2]&&st[3]){_kpQ.setFromEuler(_kpE.set(.20,0,.13));o.q.multiply(_kpQ);o.p.y-=.75}break;
      case'kork':if(b.ky[p.i]){if(st[s]){r[0]<.5?cok(r[1]):su()}else if(r[0]<.5){_kpQ.setFromEuler(_kpE.set(r[1]*.12,0,-p.y*(.5+r[2]*.9)));o.q.multiply(_kpQ);o.p.y-=.12}else o.s=0}break;
      case'bag':o.s=b.d==0?1:0;break;
      case'bar':if(b.d<2)o.s=0;else o.p.y=this.zem(b,z,0)+.0;break;
      case'sabit':if(p.yy)o.p.y=this.zem(b,z,o.p.x);break;
      default:{const I=b.is;if(!I||!I.y){o.s=0;break}const[l,w]=I.y,h=this.zem(b,l,w);if(p.t=='st0')o.p.set(w,h,l);else if(p.t=='st0b')o.p.set(w,h,l+Math.sign(l)*2.4);
          else if(p.t=='st1'){if(p.i>=I.g[1]-I.v[1]-(this.el?.b==b&&this.el.m==1?this.el.n:0))o.s=0;o.p.set(w-.42+(p.i%4)*.28,h+.17+(p.i/4|0)*.075,l+(r[0]-.5)*.1)}
          else if(p.t=='st2'){if(p.i>=I.g[2]-I.v[2]-(this.el?.b==b&&this.el.m==2?this.el.n:0))o.s=0;o.p.set(w-.18+(p.i%2)*.36,h+.41+(p.i>>2)*.07,l+Math.sign(l)*2.4+(p.i>>1)%2*.24-.12);o.q.setFromEuler(_kpE.set(0,PI/2,0))}
          else if(p.t=='tom'){const n=I.v[0]-I.p*3;if(p.i>=n)o.s=0;const e=Math.sign(l)*23,x=w>0?-4.3:4.3;o.p.set(x+(p.i%3-1)*.42,this.zem(b,e,x)+.2+(p.i/3|0)*.34,e);if(b.vt>0&&p.i<3){const k=b.vt,t=sstep(0,1,k),s1=this.sira(b);o.p.lerp(_kpV.set((p.i-1)*2.2,.6+Math.sin(k*PI)*1.6-t*.95,-15.15+s1*10.1),t)}}}}
    return o},
  yaz(b,p){const g=this.g[p.g].of;_kpV.copy(g).multiplyScalar(-p.cs).applyQuaternion(p.cq).add(p.cp);p.m.setMatrixAt(p.ix,_kpM.compose(_kpV,p.cq,_kpS.setScalar(p.cs||1e-5)));p.m.instanceMatrix.needsUpdate=true},
  // hepsini anında yerine koy
  oturt(b){b.an.clear();for(const p of b.P){const o=this.hedef(b,p);p.cp.copy(o.p);p.cq.copy(o.q);p.cs=o.s;this.yaz(b,p)}},
  // değişen parçaları canlandır: dus (yerçekimi, suya çarpma) ya da kur (elden yerine)
  canlan(b,nasil,ox,oz){if(!b.M)return;let n=0;for(const p of b.P){if(p.t=='sabit')continue;const o=this.hedef(b,p);if(p.cs==o.s&&p.cp.distanceToSquared(o.p)<1e-5&&Math.abs(p.cq.dot(o.q))>.99999)continue;p.hp=o.p.clone();p.hq=o.q.clone();p.hs=o.s;p.bp=p.cp.clone();p.bq=p.cq.clone();
      if(/^(st|tom|bar|bag)/.test(p.t)){p.cp.copy(o.p);p.cq.copy(o.q);p.cs=o.s;this.yaz(b,p);continue}
      if(nasil=='dus'){p.an=2;p.vy=0;p.dt=Math.hypot(p.cp.z-(oz||0),p.cp.x-(ox||0))*.045+p.r[1]*.3;p.w=V3(p.r[0]-.5,p.r[1]-.5,p.r[2]-.5).multiplyScalar(4);p.t0=0;if(!p.cs){p.cs=1;p.cp.copy(p.p);p.cq.copy(p.q)}if(!o.s&&p.t!='yari'){p.hs=1;p.gid=1}}
      else{p.an=1;p.t0=0;p.dt=n++*.09;if(p.hs&&!p.cs||p.t=='tahta'){p.bp.set(p.p.x+(ox??0)*.2,p.p.y+1.0,p.p.z+(oz>0?1:-1)*1.2);p.bq.copy(p.q);p.cs=p.hs}}b.an.add(p)}},
  hareket(b,dt){for(const p of b.an){if((p.dt-=dt)>0)continue;p.t0+=dt;if(p.an==1){const k=sstep(0,.42,p.t0);p.cp.lerpVectors(p.bp,p.hp,k);p.cp.y+=Math.sin(k*PI)*.25;p.cq.slerpQuaternions(p.bq,p.hq,k);p.cs=p.hs;if(k>=1){if(p.t=='tahta'||p.t=='iz')Snd.play('darbe',.35,1.2+p.r[0]*.4,{n:4});b.an.delete(p);p.an=0}}
      else{const sy=b.su-b.Y,suda=p.cp.y<sy;if(!suda)p.vy-=9.8*dt;else{if(!p.su){p.su=1;const[x,z]=this.yer(b,p.cp.z,p.cp.x);for(let q=0;q<5;q++)Particles.emit(2,x+rnd(.5),b.su+.05,z+rnd(.5),rnd(1.6),1.5+Math.random()*3,rnd(1.6),.03+Math.random()*.06,1.1,WATC,.55,.05,1,.2);if(Math.random()<.2)Snd.noise(.55,'lowpass',2200,500,.5,.35,{rv:1})}p.vy=p.vy*Math.exp(-5*dt)}
        p.cp.y+=p.vy*dt;const k=clamp(p.t0/1.5);p.cp.x=lerp(p.bp.x,p.hp.x,k*k);p.cp.z=lerp(p.bp.z,p.hp.z,k*k);p.cq.slerpQuaternions(p.bq,p.hq,sstep(0,1.3,p.t0));if(p.cp.y<=p.hp.y||p.t0>4){p.cp.copy(p.hp);p.cq.copy(p.hq);if(p.gid){p.cs=0;p.gid=0}p.su=0;p.an=0;b.an.delete(p);if(p.t=='kiris')Snd.thump(.8)}}
      this.yaz(b,p)}},
  levha(b){for(const m of b.lv){const g=m.c.getContext('2d'),t=b.d==2?'':b.kap+'t';g.fillStyle='#b3201a';g.fillRect(0,0,160,160);g.fillStyle='#ece9e0';g.beginPath();g.arc(80,80,57,0,TAU);g.fill();g.fillStyle='#15171a';g.textAlign='center';g.textBaseline='middle';if(b.d==2){g.fillStyle='#b3201a';g.fillRect(34,66,92,28)}else{g.font='700 64px Barlow Condensed,sans-serif';g.fillText(t,80,84)}m.material.map.needsUpdate=true;const s=b.lv.indexOf(m)?1:-1;m.position.set(4.5*s,this.zem(b,s*25.5,4.5*s)+2.05,s*25.5+s*.05)}
    for(const[i,m]of b.lam.entries()){const s=i?1:-1;m.visible=b.d==2;m.position.set(0,this.zem(b,s*24.5,0)+1.2,s*24.5)}
    if(b.d==2&&!b.bk){b.bk=[-1,1].map(s=>{const[x,z]=this.yer(b,s*24.5,0);return Col.add({x,z,s:b.s,c:b.c,hw:2.9,hl:.18})})}else if(b.d<2&&b.bk){b.bk.forEach(c=>Col.sil(c));b.bk=null}},
  // ================= yük, çatırtı, çökme =================
  agirlik(b){let t=0;const u=_kpL;for(const v of Vehs){if(v.npc||!v.root.visible||Math.abs(v.pos.x-b.x)>26||Math.abs(v.pos.z-b.z)>26)continue;this.ic(b,v.pos.x,v.pos.z,u);if(Math.abs(u[0])<21&&Math.abs(u[1])<4.4&&v.pos.y>b.Y-1){t+=v.mass/1000;b.hz=Math.max(b.hz||0,v.v.length())}}return t},
  kirT(b,i){if(b.tk[i]||b.k=='beton')return false;let n=1;for(let q=i-1;b.tk[q];q--)n++;for(let q=i+1;b.tk[q];q++)n++;if(n>3)return false;b.tk[i]=1;this.hesap(b);const z=-KPR.HL+(i+.5)*.3;this.canlan(b,'dus',0,z);const[x,Z]=this.yer(b,z,0);Snd.play('dal_kir',.9,.8+Math.random()*.4);for(let q=0;q<14;q++)Particles.emit(1,x+rnd(1.6),b.Y+.1,Z+rnd(1.6),rnd(2),1+Math.random()*2,rnd(2),.012+Math.random()*.02,1,[.42,.30,.18],1);return true},
  cok(b,s){const m=s==0?0:s==3?3:s;this.yik(b,m);if(m==1&&b.hp[2]<.75)this.yik(b,2);if(m==2&&b.hp[1]<.75)this.yik(b,1);const ilk=b.d<2;b.d=2;b.is=null;this.sahaSil(b);b.gor=1;this.hesap(b);this.canlan(b,'dus',0,-15.15+m*10.1);Snd.play('dal_kir',1,.45);Snd.play('dal_kir',.9,.7);Snd.crash?.(.7);Snd.thump(1.4);Cam.sh=Math.max(Cam.sh||0,1);if(ilk){G.msg('Köprü çöktü! Ağırlık dayanımını aştı','kotu');Save.now()}this.yolla(b)},
  // ================= her kare =================
  adim(dt){this.ipucu='';this.yak=null;const p=(G.veh||G.yolcu)?.pos||Me.pos;let yd=1e9;for(const b of this.L){const D=Math.hypot(b.x-p.x,b.z-p.z),v=D<620;if(v&&!b.M)this.ciz(b);if(b.o.visible!=v)b.o.visible=v;if(b.an.size)this.hareket(b,dt);if(D<yd){yd=D;this.yak=b}
      if(b.d==2){const y=(G.t*1.4+b.i*.3)%1<.5;for(const m of b.lam)for(const q of m.is_)q.visible=y}
      if(D>130)continue;if(!b.gor&&!b.d&&G.veh&&D<100&&(G.veh.mass+(G.veh.trailer?.mass||0))/1000>b.kap*1.08){b.gor=1;G.msg(`${b.T.ad} ${b.kap} ton taşır, sen ${Math.round((G.veh.mass+(G.veh.trailer?.mass||0))/1000)} tonsun`,'kotu');Nav.yenile?.()}
      if(!b.gor&&b.d&&D<115){b.gor=1;if(b.d==2&&G.veh)G.msg('İleride köprü yıkılmış, yol kapalı','kotu');else if(G.veh)G.msg(b.T.ad+' hasarlı: en çok '+b.kap+' ton','kotu');Nav.yenile?.()}
      if(D<34){b.hz=0;const t=this.agirlik(b),kp=b.d==2?KPMIN*.6:b.kap,R=t/kp,hz=b.hz;b.yk=t;b.eg=damp(b.eg,t?Math.min(.13,.035+.055*R):0,5,dt);const sl=t&&hz>.3?Math.min(1,R*.7)*(b.k=='beton'?.05:b.k=='demir'?.4:1):0;b.sal=damp(b.sal,sl,2,dt);b.o.rotation.z=Math.sin(G.t*3.1)*.0042*b.sal;b.o.rotation.x=Math.sin(G.t*2.3+1)*.0011*b.sal;b.o.position.y=b.Y-b.eg*.55+Math.sin(G.t*5.3)*.008*b.sal;
        if(t>2&&b.k!='beton'){this.gt=(this.gt||0)-dt*(.4+R)*(hz>.3?1:.15);if(this.gt<0){this.gt=.8+Math.random()*1.4;Snd.gicir?Snd.gicir(clamp(.2+R*.5),b.k=='demir'):Snd.play('dal_kir',.12+.1*R,.35+Math.random()*.2)}
          if(R>1||b.d==1&&R>.72&&hz>.5){const as=Math.max(0,R-1);if(Math.random()<dt*(as*2.6+(b.d==1?.16:0))){const w=G.veh?.wh.concat(G.veh.trailer?.wh||[])||[],q=w[Math.random()*w.length|0];if(q){this.ic(b,q.cx||0,q.cz||0,_kpL);const i=Math.floor((_kpL[0]+KPR.HL)/.3);if(i>2&&i<b.NP-2&&Math.abs(_kpL[1])<3.4&&this.kirT(b,i)&&b.d==0){b.d=1;b.cat=1;this.hesap(b);this.oturtSabit(b);Save.now()}}}
            if(as>0){this.ic(b,p.x,p.z,_kpL);const s=clamp(Math.floor((_kpL[0]+KPR.HL)/10.1),0,3),e=b.hp[s];b.hp[s]-=dt*as*(b.d==1?.95:.55);if(e>.45&&b.hp[s]<=.45){G.msg('Köprü çatırdıyor, dayanmıyor!','kotu');Snd.play('dal_kir',1,.5);Cam.sh=Math.max(Cam.sh||0,.4);if(b.d==0){b.d=1;b.cat=1;this.hesap(b)}}if(b.hp[s]<=0&&!b.sk[s])this.cok(b,s)}}}
        if(G.veh&&b.d<2&&t<1){const T=(G.veh.mass+(G.veh.trailer?.mass||0))/1000;if(T>b.kap*.95)this.ipucu=`${b.T.ad} ${b.kap} ton taşır, sen ${Math.round(T)} tonsun: ${T>b.kap*1.25?'çökebilir':'yavaş geç, tahtalar kırılabilir'}`;else if(b.d==1&&!b.is)this.ipucu='Köprü hasarlı: yavaş geç ya da inip onar'}
        else if(G.veh&&t&&R>1)this.ipucu='Aşırı yük! Köprü esniyor, durma, sarsmadan geç'}}
    const e=this.el;if(e){if(G.veh||G.yolcu||e.b.d==0){this.birak(1)}else{const m=this.elm||(this.elm=[new THREE.Group(),new THREE.Group()].map((g,i)=>{for(let q=0;q<(i?1:3);q++){const k=new THREE.Mesh(this.g[i?'demirler':'paket'],MATS.stat);k.castShadow=true;i?k.scale.setScalar(1.15):k.position.set(-.8+(q-1)*.02,-.1+q*.075,-.3+(q-1)*.08);g.add(k)}this.sc.add(g);return g}));m[0].visible=e.m==1;m[1].visible=e.m==2;const a=Me.a,s=Math.sin(a),c=Math.cos(a),o=Me.b.o.position,g=m[e.m-1];if(e.m==1){g.position.set(o.x-c*.31+s*.15,o.y+1.60,o.z+s*.31+c*.15);g.rotation.set(.05,a,0,'YXZ')}else{g.position.set(o.x-c*.30+s*.1,o.y+1.50,o.z+s*.30+c*.1);g.rotation.set(0,a,0)}}}
    else if(this.elm)for(const g of this.elm)g.visible=false;
    if(!this.cakiyor&&this.cp)this.cp=Math.max(0,this.cp-dt*.3);this.cakiyor=0;const b=this.yak;if(!G.veh&&!G.yolcu&&b&&b.d&&yd<75)this.ipucu=this.adimNe(b);this.kart(b&&b.d&&yd<75&&(b.is||!G.veh)?b:null)},
  oturtSabit(b){for(const p of b.P)if(p.t=='bag'||p.t=='bar'){const o=this.hedef(b,p);p.cs=o.s;p.cp.copy(o.p);this.yaz(b,p)}},
  // ================= onarım =================
  oran(b){const I=b.is;return I?(I.v[0]+I.v[1]+I.v[2]+I.p*2)/(I.g[0]+I.g[1]+I.g[2]+I.g[0]/3*2):0},
  sira(b){for(const s of[1,2,0,3])if(b.sk[s])return s;return b.i%2?2:1},
  bitti3:I=>I.p*3>=I.g[0],
  incele(b){const l=this.ic(b,Me.pos.x,Me.pos.z,_kpL)[0],yn=l>0?1:-1,g=KPR.G[b.k][b.d-1].slice();let y=null,bs=1e9;for(const w of[5.7,-5.7,6.6,-6.6])for(const a of[27,29.5,32,35]){const h=this.zem(b,yn*a,w),q=Math.abs(h-this.zem(b,yn*a,0))*3+Math.abs(this.zem(b,yn*a+2,w)-this.zem(b,yn*a-2,w))+a*.02+(Col.near(...this.yer(b,yn*a,w),2.4,[]).length?6:0);if(q<bs){bs=q;y=[yn*a,w]}}
    const L=[];for(let i=0;i<b.NP;i++)if(b.tk[i])L.push(i);if(yn>0)L.reverse();const K=[];for(let i=0;i<32;i++)if(b.ky[i])K.push(i);b.is={yn,g,v:[0,0,0],p:0,y,L,K,A:this.agacYer(b,yn,g[0]/3,y)};this.saha(b);this.hesap(b);this.canlan(b,'kur');Snd.cash?.();G.msg('Köprü onarım işi alındı. Malzemeleri getir','iyi');Save.now()},
  agacYer(b,yn,n,y){const A=[],P=[];for(let k=0;k<140&&A.length<n;k++){const l=yn*(33+k%28*1.6),w=(k*7%3-1||1)*(8.4+(k*13%7)*.7),a=b.a+((k*5%7)/7-.5)*1.1,[x,z]=this.yer(b,l,w),s=Math.sin(a),c=Math.cos(a),h=d=>macroH(x+s*d,z+c*d);if(Math.hypot(l-y[0],w-y[1])<9||Math.abs(h(-5.6)-h(6))>2.3||Math.abs(h(0)-(h(-5.6)+h(6))/2)>.9||h(0)<b.su+1||Math.abs(h(0)-b.y)>4||A.some(q=>Math.hypot(q[0]-x,q[1]-z)<7))continue;if(Col.near(x,z,7,[]).some(o=>{const u=o.x-x,v=o.z-z;return Math.abs(u*c-v*s)<.7+(o.r||1)&&Math.abs(u*s+v*c)<6.2}))continue;if(Math.abs(dataAt(x+s*5,z+c*5)[0])<4.2||Math.abs(dataAt(x-s*5,z-c*5)[0])<4.2)continue;A.push([r2_(x),r2_(z),+wrapA(a).toFixed(3),0,[0,0,0]])}
    for(let k=A.length;k<n;k++){const[x,z]=this.yer(b,yn*(34+k*14),k%2?-9:9);A.push([r2_(x),r2_(z),+b.a.toFixed(3),0,[0,0,0]])}return A},
  // onarım sahasındaki ağaçlar
  saha(b){this.sahaSil(b);if(!b.is||!Devrik.P)return;b.ag=b.is.A.map(q=>{const t={x:q[0],z:q[1],a:q[2],c:q[3],g:0,p:q[4],f:0,d:0,kp:b.i};Devrik.ekle(t);return t})},
  sahaSil(b){for(const t of b.ag||[])Devrik.kaldir(t);b.ag=null},
  // omuzdaki tomruk köprü başına bırakıldı
  tomruk(t,i){const b=this.L[t.kp],I=b?.is;if(!I)return false;const u=this.ic(b,Me.pos.x,Me.pos.z,_kpL);if(Math.abs(Math.abs(u[0])-22.5)>7||Math.abs(u[1])>8||Math.sign(u[0])!=I.yn)return false;t.p[i]=2;I.v[0]++;this.canlan(b,'kur');Snd.thump(.7);Snd.play('darbe',.5,.8,{n:4});const k=I.v[0]-I.p*3;G.msg(k>=3?'Tomruklar hazır: tırın halatını bağla, kirişleri vinçle çek':`Tomruk ${I.v[0]}/${I.g[0]}`,'iyi');Save.now();return true},
  yakin(b,l,w,r){this.ic(b,Me.pos.x,Me.pos.z,_kpL);return Math.hypot(_kpL[0]-l,_kpL[1]-w)<r},
  sonT(b){const I=b.is;const i=I.L.find(i=>b.tk[i]);return i==null?null:-KPR.HL+(i+.5)*.3},
  act(){const b=this.yak;if(!b||!b.d||Math.hypot(b.x-Me.pos.x,b.z-Me.pos.z)>50)return null;const I=b.is;this.ic(b,Me.pos.x,Me.pos.z,_kpL);const l=_kpL[0],w=_kpL[1];if(!I)return Math.abs(Math.abs(l)-22.5)<5.5&&Math.abs(w)<6?{t:b.d==2?'Hasarı incele, onarım işini al':'Köprüyü incele, onarım işini al',f:()=>this.incele(b)}:null;
    const e=this.el;if(e){if(e.b!=b)return{t:'Yere bırak',f:()=>this.birak()};if(e.m==1){if(!this.bitti3(I))return{t:'Geri bırak (önce kirişler)',f:()=>this.birak()};const z=this.sonT(b);if(z!=null&&Math.abs(l-z)<3.6&&Math.abs(w)<3.6)return{t:this.cp>0?`Çakılıyor %${Math.round(this.cp*100)}`:'Tahtaları çak (basılı tut)',hold:1,f:dt=>this.cakT(b,dt)}}
      else{const k=this.demirYer(b);if(I.v[1]<I.g[1])return{t:'Geri bırak (önce tahtalar)',f:()=>this.birak()};if(Math.abs(l-k)<4.5&&Math.abs(w)<3.7)return{t:this.cp>0?`Sıkılıyor %${Math.round(this.cp*100)}`:'Bağlantıları tak (basılı tut)',hold:1,f:dt=>this.cakT(b,dt)}}
      return this.yakin(b,...I.y,3)?{t:'Geri bırak',f:()=>this.birak()}:null}
    if(Devrik.tas||G.winch?.el)return null;const[y,x]=I.y;if(!this.bitti3(I))return null;if(I.v[1]<I.g[1]&&this.yakin(b,y,x,2.3))return{t:'Tahta al (3 adet)',f:()=>this.al(b,1)};if(I.v[1]>=I.g[1]&&I.v[2]<I.g[2]&&this.yakin(b,y+Math.sign(y)*2.4,x,1.9))return{t:'Demir bağlantı al (2 adet)',f:()=>this.al(b,2)};return null},
  demirYer(b){const I=b.is,i=I.K.find(i=>b.ky[i]);return i==null?I.yn*10:-20.2+((i%16)+.5)*2.525},
  al(b,m){const n=Math.min(KPR.AL[m],b.is.g[m]-b.is.v[m]);this.el={b,m,n};this.cp=0;Snd.step(.4,false,'ahsap');this.canlan(b,'kur')},
  birak(z){const e=this.el;this.el=null;this.cp=0;if(e){this.canlan(e.b,'kur');if(!z)Snd.thump(.3)}},
  cakT(b,dt){const e=this.el,I=b.is;if(!e)return;this.cakiyor=1;const o=this.cp||0;this.cp=o+dt/(e.m==1?1.9:1.6);Me.v=0;if(Math.floor(this.cp*4)!=Math.floor(o*4)){e.m==1?Snd.play('darbe',.7,1.3+Math.random()*.2,{n:4}):Snd.demir();const s=Math.sin(Me.a),c=Math.cos(Me.a);for(let q=0;q<4;q++)Particles.emit(1.5,Me.pos.x+s*.6,Me.pos.y+.15,Me.pos.z+c*.6,rnd(1),.8+Math.random(),rnd(1),.008,.5,e.m==1?[.55,.42,.26]:[.9,.7,.3],1)}
    if(this.cp<1)return;this.cp=0;const n=e.n,g=I.g[e.m],a=I.v[e.m],c=I.v[e.m]=Math.min(g,a+n);this.ic(b,Me.pos.x,Me.pos.z,_kpL);const ox=_kpL[1],oz=_kpL[0];
    if(e.m==1)for(let i=Math.floor(a/g*I.L.length);i<Math.floor(c/g*I.L.length);i++)b.tk[I.L[i]]=0;else for(let i=Math.floor(a/g*I.K.length);i<Math.floor(c/g*I.K.length);i++)b.ky[I.K[i]]=0;
    this.el=null;if(I.v.every((q,i)=>q>=I.g[i])&&this.bitti3(I)){this.bitir(b);return}this.hesap(b);this.canlan(b,'kur',ox,I.yn);G.msg(`${KPR.MAL[e.m]} ${c}/${g}`,'iyi');Save.now();this.yolla(b)},
  // --- vinç: halatın ucu tomruk yığınına takılır, tır çekince üçlü kiriş yerine oturur
  halat(p,bd){const b=this.yak,I=b?.is;if(!I||I.v[0]-I.p*3<3)return null;const e=I.yn*23,x=I.y[1]>0?-4.3:4.3,[X,Z]=this.yer(b,e,x),d=Math.hypot(X-p.x,Z-p.z);if(d>Math.min(bd,2.4))return null;return{d,t:'Kirişleri halata bağla',f:()=>{b.vt=0;Yolda.bagla({x:X,y:macroH(X,Z)+.5,z:Z});G.winch.kp=b.i}}},
  vinc(w,h){const b=this.L[w.kp],I=b?.is,p=vincN(w.v,_t1);w.px=p.x;w.py=p.y;w.pz=p.z;w.f=0;if(!I){G.winch=null;return}if(G.winchPull>0){w.f=42e3;b.vt=Math.min(1,(b.vt||0)+h*.17);this.vs=(this.vs||0)-h;if(this.vs<0){this.vs=.9;Snd.gicir?.(.5,0)}const q=b.P.find(q=>q.t=='tom'&&q.i==1);this.canlan(b,'kur');const[X,Z]=this.yer(b,q.cp.z,q.cp.x);w.x=X;w.z=Z;w.y=b.Y+q.cp.y+.2;
      if(b.vt>=1){b.vt=0;I.p++;const s=this.sira(b);if(b.sk[s]){b.sk[s]=0;b.hp[s]=1}else b.cat=0;if(this.bitti3(I)){b.sk=[0,0,0,0];b.cat=0}G.winch=null;G.tus=0;Yolda.kum=false;this.hesap(b);this.canlan(b,'kur');Snd.thump(1.1);Snd.play('darbe',.9,.6,{n:4});G.msg(this.bitti3(I)?'Taşıyıcı kirişler yerinde. Şimdi tahtaları çak':'İlk açıklık tamam, üç tomruk daha getir','iyi');Save.now();this.yolla(b)}}},
  bitir(b){const y=b.is.g[0]>3?1:0,pr=KPR.ODUL[y];b.d=0;b.on=1;b.son=G.done;b.is=null;b.cat=0;b.tk.fill(0);b.ky.fill(0);b.sk=[0,0,0,0];b.hp=[1,1,1,1];this.sahaSil(b);this.hesap(b);this.canlan(b,'kur');G.money+=pr;Snd.cash();Snd.tone(620,930,.25,'sine',.12);Sirket.ek(y?220:110,'Köprü onarıldı');G.msg(`Köprü sağlam, yol açıldı! +${pr.toLocaleString('tr')} ₺`,'iyi');Nav.yenile?.();Save.now();this.yolla(b)},
  // ================= gösterge =================
  asama(b){const I=b.is;return!I?0:I.v[0]<I.g[0]&&!this.el?1:!this.bitti3(I)?2:I.v[1]<I.g[1]||I.v[2]<I.g[2]?2:3},
  adimNe(b){const I=b.is,e=this.el;if(!I)return b.d==2?'Bariyere yaklaş, hasarı incele':'Köprü başına yaklaş, hasarı incele';if(Devrik.tas)return'Tomruğu köprü başına, yığının yanına bırak';if(e)return e.m==1?this.bitti3(I)?'Boşluğun kenarına yürü, tahtaları çak':'Önce taşıyıcı kirişler gerekli':I.v[1]<I.g[1]?'Önce tahtalar bitsin':'Kırık korkuluğa git, bağlantıyı tak';
    const k=I.v[0]-I.p*3;if(k>=3)return G.winch?.kp==b.i?'{cek|ÇEK} basılı tut: kiriş yerine otursun':G.winch?.el?'Halatı tomruk yığınına götür, kirişlere bağla':'Tırın ön tamburundan halatı al, tomruk yığınına bağla';if(I.v[0]<I.g[0])return'Yol kenarındaki devrik ağacı testereyle kes, tomrukları köprü başına taşı';if(I.v[1]<I.g[1])return'İstiften tahta al, boşluğun kenarında çak';return'Sandıktan demir bağlantı al, kırık korkuluklara tak'},
  kart(b){const e=this.kh||(this.kh=(()=>{const q=document.createElement('div');q.id='kpr';q.hidden=true;$('#oyun').appendChild(q);return q})());if(!b){e.hidden=true;this.ki=null;return}const I=b.is,g=I?I.g:KPR.G[b.k][b.d-1],v=I?I.v:[0,0,0],k=[b.i,b.d,v,I?.p,this.el?.m,b.kap].join();e.hidden=false;if(k==this.ki)return;this.ki=k;const as=!I?0:!(v[0]>=g[0])?1:!(this.bitti3(I)&&v[1]>=g[1]&&v[2]>=g[2])?2:3;
    e.innerHTML=`<h4>${b.T.ad}<b class="${b.d==2?'y':'h'}">${b.d==2?'YIKIK':'HASARLI'}</b></h4><p>${b.d==2?'Yol kapalı':'En çok '+b.kap+' ton'} · onarılınca ${this.sinir(b,1)} ton · ${KPR.ODUL[g[0]>3?1:0].toLocaleString('tr')} ₺</p><ul>${KPR.MAL.map((m,i)=>`<li class="${v[i]>=g[i]?'ok':''}"><span>${m}</span><i style="--p:${v[i]/g[i]}"></i><b>${v[i]}/${g[i]}</b></li>`).join('')}</ul><small>Gerekli ekipman: motorlu testere, vinç</small><ol>${['Hasarı incele','Malzeme topla','Köprüyü onar','Yolu aç, devam et'].map((t,i)=>`<li class="${i<as?'ok':i==as?'su':''}">${t}</li>`).join('')}</ol>`},
  // ================= yol ağı ve kayıt =================
  yolu(i){if(!this.yk){this.yk=new Map();for(const b of this.L)(this.yk.get(b.ri)||this.yk.set(b.ri,[]).get(b.ri)).push(b)}return this.yk.get(i)||[]},kapali(i){return this.yolu(i).some(b=>b.d==2)},
  ceza(i){let c=0;for(const b of this.yolu(i))c=Math.max(c,this.cz(b));return c},
  cz(b){if(!b.gor)return 0;if(b.d==2)return 1e5;const v=G.veh;return v&&v.d.kind=='truck'&&(v.mass+(v.trailer?.mass||0))/1000>b.kap*1.05?4e4:0},
  arada(ri,i,uc){let c=0;for(const b of this.yolu(ri))if(uc?i<b.bi:i>b.bi)c=Math.max(c,this.cz(b));return c},
  // çok oyunculu: köprünün hali değişince arkadaşlara yolla; gelen hal kendi köprümüze işlenir
  yolla(b){if(!Ag.oda)return;const k=this.kayit()[b.i];Ag.olay('kpr',b.i,{d:k.d,c:k.c,s:k.s,t:k.t,r:k.r})},
  olay(pr,i,a){const b=this.L[i|0];if(!b||!a||typeof a!='object')return;const dz=(q,n)=>Array.isArray(q)?q.slice(0,n).map(e=>e|0):[],d=clamp(a.d|0,0,2),e=b.d;b.d=d;b.cat=a.c?1:0;b.sk=[0,1,2,3].map(q=>dz(a.s,4)[q]?1:0);b.tk.fill(0);for(const q of dz(a.t,200))if(q>=0&&q<b.NP)b.tk[q]=1;b.ky.fill(0);for(const q of dz(a.r,32))if(q>=0&&q<32)b.ky[q]=1;b.hp=b.sk.map(q=>q?0:d?.7:1);if(!d||d==2&&e!=2){b.is=null;this.sahaSil(b)}this.hesap(b);this.canlan(b,d==2&&e!=2?'dus':'kur');if(d!=e)G.msg(d==0?pr.ad+' köprüyü onardı, yol açık':d==2?'Köprü çöktü!':'Köprü hasar gördü',d?'kotu':'iyi')},
  kayit(){return this.L.map(b=>{const t=[],r=[];b.tk.forEach((q,i)=>q&&t.push(i));b.ky.forEach((q,i)=>q&&r.push(i));if(b.is&&b.ag)b.is.A=b.ag.map(q=>[q.x,q.z,q.a,q.c,q.p.map(e=>e===1?0:e)]);return{o:b.on,n:b.son,tn:b.i?0:+this.tn.toFixed(1),d:b.d,g:b.gor,c:b.cat,s:b.sk,t,r,i:b.is||0}})},
  yukle(a){if(!Array.isArray(a)){for(const b of this.L)if(b.is)this.saha(b);return}this.tn=clamp(+a[0]?.tn||(G.job?this.agir(G.job):24),14,120);this.L.forEach((b,i)=>{if(a[i]&&typeof a[i]=='object')this.durum(b,a[i])})}
};
const _kpH={p:V3(),q:new THREE.Quaternion(),s:1},_kpV=V3(),_kpQ=new THREE.Quaternion(),_kpE=new THREE.Euler(),_kpX=V3(1,0,0),_kpM=new THREE.Matrix4(),_kpS=V3(),_kpC=new THREE.Color(),_kpL=[0,0];
