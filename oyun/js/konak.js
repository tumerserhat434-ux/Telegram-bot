'use strict';
// ---- Yol üstündeki yapılar: kantarlar (denetim noktası) ve dinlenme tesisleri. Yer seçimi, zemin düzleme, çarpışma, yazılı büyük tabelalar ----
// kantar: [yol, örnek, x, z, açı, ad]   tesis: [yol, örnek, x, z, yol açısı, yan (-1 sağ), ad]
const KNT=[[8,524,-538,1302.6,1.86,'Kasaba Kantarı'],[19,652,-2566.4,868.8,-2.354,'Söğütlü Kantarı'],[32,552,496.3,2382.7,1.198,'Lojistik Kantarı'],[35,660,-201.6,3541.8,-2.493,'Tuğlacı Kantarı']];
const TSS=[[10,580,1072.8,1028.6,1.337,-1,'Kardeşler'],[20,404,-3537,406.5,2.713,-1,'Çamlıbel'],[32,188,182.8,1842.2,.875,-1,'Usta Şoförler'],[29,928,2980.4,410.3,2.839,-1,'Körfez Yolu'],[18,512,211.1,-895.8,2.992,-1,'Yayla Kapısı'],[33,472,1708.1,3498.1,.767,-1,'Dört Mevsim']];
const Konak={K:[],T:[],TB:[],
  al:(q,u,v)=>({x:q.x+u*q.c+v*q.s,z:q.z-u*q.s+v*q.c}),
  yer(q,x,z,o={}){const dx=x-q.x,dz=z-q.z;o.u=dx*q.c-dz*q.s;o.v=dx*q.s+dz*q.c;return o},
  // dünya kurulurken: yerler ve düz zemin
  sec(){KNT.forEach(([ri,i,x,z,a,ad],n)=>{const r=W.roads[ri];const q={k:'kantar',id:'kantar'+n,ad,ri,i,x,z,a,s:Math.sin(a),c:Math.cos(a),y:r.h[i],yw:r.yw[i]};this.K.push(q);this.duzle(q,[-1,9.5],[0,17.5],7,26,0)});
    TSS.forEach(([ri,i,x,z,b,yan,ad],n)=>{const r=W.roads[ri],a=Math.atan2(-Math.cos(b)*yan,Math.sin(b)*yan),q={k:'tesis',id:'tesis'+n,ad:ad+' Dinlenme Tesisi',kisa:ad,ri,i,x,z,a,b,yan,s:Math.sin(a),c:Math.cos(a),yw:r.yw[i],y:r.h[i]+.06};this.T.push(q);this.duzle(q,[0,24],[3,20.5],9,9,1)})},
  // [orta, yarı en]: düz alan; dışına doğru ku, kv metrede doğal araziye karışır. yol: yolun kendisi olduğu gibi kalır
  duzle(q,[uc,hu],[vc,hv],ku,kv,yol){const H=W.H,X=W.X,N=W.N,R=Math.hypot(hu+ku,hv+kv)+Math.abs(uc)+Math.abs(vc)+4,o={},k=(x,z)=>{this.yer(q,x,z,o);return(1-sstep(0,ku,Math.abs(o.u-uc)-hu))*(1-sstep(0,kv,Math.abs(o.v-vc)-hv))},B=(v,s)=>[Math.ceil((v-R+WS/2)/s),Math.floor((v+R+WS/2)/s)];
    {const[i0,i1]=B(q.x,HC),[j0,j1]=B(q.z,HC);for(let j=j0;j<=j1;j++)for(let i=i0;i<=i1;i++){let w=k(i*HC-WS/2,j*HC-WS/2);if(w<=0)continue;const n=j*HN+i;if(yol)w*=sstep(q.yw+.6,q.yw+7.5,Math.abs(HF[W.D[n]]));H[n]=lerp(H[n],q.y,w)}}
    const[i0,i1]=B(q.x,NC),[j0,j1]=B(q.z,NC);for(let j=j0;j<=j1;j++)for(let i=i0;i<=i1;i++){const n=j*2*HN+i*2,nx=(H[n-1]-H[n+1])/(2*HC),nz=(H[n-HN]-H[n+HN])/(2*HC),l=1/Math.sqrt(nx*nx+1+nz*nz),e=(j*NN+i)*4,w=k(i*NC-WS/2,j*NC-WS/2);N[e]=(nx*l*.5+.5)*255;N[e+1]=(nz*l*.5+.5)*255;if(w>.02)N[e+2]=0;if(w>.35){X[e+2]=Math.max(X[e+2],255*sstep(.35,.8,w));if(!yol&&w>.6){X[e]=0;X[e+1]=0}}}},
  // yapı listesi
  ekle(){const K=Dis.K,C=(q,L,dv=0)=>{for(const[u,v,hw,hl]of L){const p=this.al(q,u,v+dv);Col.add(hl==null?{x:p.x,z:p.z,r:hw}:{x:p.x,z:p.z,s:q.s,c:q.c,hw,hl})}},pl=(q,u,v,hw,hl,y)=>{const p=this.al(q,u,v);W.plats.push({b:{},x:p.x,z:p.z,s:q.s,c:q.c,hw,hl,y})};
    for(const q of this.K){K.push({n:'s_kantar',x:q.x,z:q.z,a:q.a,y:q.y-.075});pl(q,0,0,2.68,9.6,q.y+.032);C(q,[...[-5.4,0,5.4].flatMap(z=>[[4.75,z,.34],[-4.75,z,.34]]),[-7,-1.2,1.65,2.15],[-4.75,11.6,.36],[4.75,-11.6,.36],[4.75,11.6,.12],[-4.75,-11.6,.12],[-4.7,3.2,.14],[-6.3,12.6,.16],[6.3,-12.6,.16],...[13.6,15.7].flatMap(z=>[[4.95,z,.28,1.02],[-4.95,z,.28,1.02],[4.95,-z,.28,1.02],[-4.95,-z,.28,1.02]])])}
    for(const q of this.T){const D=q.dv=-7,p=this.al(q,0,D);K.push({n:'s_tesis',x:p.x,z:p.z,a:q.a,y:q.y});pl(q,0,D-1.25,12.95,5.7,q.y+.15);pl(q,0,D+6.25,13.2,1.8,q.y+.14);
      C(q,TSS.DUV,D);const n=this.al(q,16.5,21.5);q.pl=n;K.push({n:'s_pilon',x:n.x,z:n.z,a:q.a+PI/2*0+.35,y:groundH(n.x,n.z)-.05});C(q,[[16.5-.95,21.5+.3,.3],[16.5+.95,21.5-.3,.3]])}},
  yakin(p,L,d){for(const q of L)if(Math.hypot(q.x-p.x,q.z-p.z)<d)return q;return null},
  dolu(x,z,r=0){return this.K.some(q=>Math.hypot(q.x-x,q.z-z)<27+r)||this.T.some(q=>Math.hypot(q.x-x,q.z-z)<30+r)}
};
// tesis duvarları ve eşyası: [x, z, yarı en, yarı boy]  (model ekseninde; kapı boşlukları açık)
TSS.DUV=[...[[-13,-9.25],[-7.75,.7],[2.1,9.47],[10.53,13]].map(([a,b])=>[(a+b)/2,4.4,(b-a)/2,.14]),[0,-6.9,13,.14],[-12.9,-1.25,.14,5.75],[12.9,-1.25,.14,5.75],[-4,-1.25,.1,5.75],[7,-2.7,.1,4.3],[7,3.5,.1,1],[1.5,-3.65,5.5,.1],[10,-2.55,3,.08],
  [-8.7,-.9,1.62,.46],[-8.7,-3.3,1.62,.46],[-12.44,-3.25,.38,2.05],[-9.2,-6.55,3.4,.26],[-4.3,-1.85,.24,3.4],[-5.75,2.75,.38,1.14],[-11.6,2.9,.76,.38],[-10.6,.95,.28],
  [-2.3,2.55,.62,.42],[-2.3,-.25,.62,.42],[5.1,2.55,.62,.42],[5.1,-.25,.62,.42],[1.45,-.55,.62,.42],[1,-3.05,3.45,.4],[.2,1,.4,.4],[-.55,1,.3,.25],
  [11.75,-6.1,.97,.46],[11.75,-3.75,.97,.46],[7.55,-6.4,.33,.3],[7.36,-.2,.26,1.45],...[1,2,3,4].map(i=>[12.05,-2.42+i*1.28,.78,.03]),...[0,2,3].map(i=>[11.28,-2.42+i*1.28+.64,.04,.62]),[12.5,-.5,.3,.22],[7.5,3.8,.2],
  [-12.2,5.05,.66,.33],[-6.13,5.25,.95,.42],...[-12.7,-10,-7,-3.9,-.6,3.4,6.4,8.7,12.7].map(x=>[x,7.4,.13])];
