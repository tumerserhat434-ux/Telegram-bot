'use strict';
// ---- Çarpma hasarı: gövde çarpılan yerden, hıza göre ezilir; tampon sarkar, far söner, ön cam çatlar, parça ve kıvılcım saçılır ----
// Ezik: [x,y,z temas (araç uzayı), nx,nz içeri yön, derinlik, dikey yarıçap, tohum]. Oyuncunun ezikleri kayda girer, tamirde düzelir.
const Hasar={P:[],N:140,dorse:[],AZ:9,
  // --- ezik listesi: tır ve kamyonda bakım kaydında, dorsede ayrı, ötekilerde araçta
  L(v){return v.uzak||v.kisi?v.hs??=[]:v.d.kind=='truck'?Bakim.of(v).hs??=[]:v.type=='dorse'?this.dorse:v.hs??=[]},
  temiz(a){return Array.isArray(a)?a.slice(0,this.AZ).filter(q=>Array.isArray(q)&&q.length==8&&q.every(Number.isFinite)).map(q=>[clamp(q[0],-2,2),clamp(q[1],0,4),clamp(q[2],-9,9),clamp(q[3],-1,1),clamp(q[4],-1,1),clamp(q[5],0,.8),clamp(q[6],.3,2.4),clamp(q[7],0,99)]):[]},
  yuvarla:L=>L.map(q=>q.map(r3)),
  derin(s){return Math.min(.66,.03+Math.max(0,s-1.4)*.046)},
  // --- çarpma anı (fizik adımının içinden): X,Z temas, n aracı iten yön, s kapanma hızı (m/s)
  // iki aracın ya da araçla engelin çarpışması: ağır olan az ezilir
  carp(v,o,u,s){if(s<1.5)return;const k=(a,b)=>b?clamp(b.mass/(a.mass+b.mass)*1.7,.3,1):1;this.vur(v,o.x,o.z,o.nx,o.nz,s*k(v,u),{uz:o.uz});if(u&&!(u.uzak&&u.kisi&&!u.npc))this.vur(u,o.x,o.z,-o.nx,-o.nz,s*k(u,v),{})},
  // yan yatıp yere vuran gövde
  yat(v,x,y,z,s){if(v.R.elements[4]>.55||Math.abs(x)<.5)return;const p=v.toW(_hs1.set(x,y,z),_hs1),e=v.R.elements,k=-Math.sign(x);this.vur(v,p.x,p.z,e[0]*k,e[2]*k,Math.min(s,7),{l:[x,Math.max(y,1.1),z,k,0]})},
  vur(v,X,Z,nx,nz,s,o={}){if(s<1.5||v.root.visible===false)return;const l=v.toL(_hs1.set(X,v.pos.y,Z),_hs1),e=v.R.elements,x=nx*e[0]+nz*e[2],z=nx*e[6]+nz*e[8],h=Math.hypot(x,z)||1,L=this.L(v),D=this.derin(s)*(o.k||1),uz=o.uz?1.55:.72+D*.7,y=v.type=='dorse'?1.05:v.f?.7:o.uz?1.25:.86,q=[l.x,y,l.z,x/h,z/h,D,uz,Math.random()*60];if(o.l){q.splice(0,5,...o.l)}
    const t=performance.now(),E=L.find(a=>Math.hypot(a[0]-q[0],a[2]-q[2])<.75&&a[3]*q[3]+a[4]*q[4]>.6);
    if(E){const yeni=t-(v.hsT||0)<450;const d=yeni?Math.max(E[5],D):Math.min(.72,Math.hypot(E[5],D));if(d<=E[5]+.004)return;E[5]=d;E[6]=Math.max(E[6],uz)}else{L.push(q);if(L.length>this.AZ){let k=0;L.forEach((a,i)=>{if(a[5]<L[k][5])k=i});L.splice(k,1)}}
    v.hsK=1;v.hsT=t;this.sac(v,X,l.y,Z,nx,nz,s,q);if(v==G.veh||v==G.veh?.trailer)G.sars=Math.max(G.sars||0,clamp((s-1.5)/9))},
  // --- saçılan parçalar, kıvılcım, toz
  sac(v,X,_,Z,nx,nz,s,q){const p=v.toW(_hs2.set(q[0],q[1],q[2]),_hs2),k=clamp((s-1.5)/9),n=Math.round((4+k*26)*(G.q=='dusuk'?.6:1)),dl=Main.cam?p.distanceToSquared(Main.cam.position):0;if(dl>14400)return;
    for(let i=0;i<n;i++)Particles.emit(0,p.x+rnd(.5),p.y+rnd(.4),p.z+rnd(.5),nx*(1+k*4)*Math.random()+rnd(2.6)+v.v.x*.4,1+Math.random()*(1.5+k*3),nz*(1+k*4)*Math.random()+rnd(2.6)+v.v.z*.4,.018+Math.random()*.014,.35+Math.random()*.4,[1,.70,.30],.95,0,1);
    for(let i=0;i<4+k*8;i++)Particles.emit(0,p.x+rnd(.8),p.y-.3+rnd(.5),p.z+rnd(.8),nx*1.4+rnd(1.2),.5+Math.random(),nz*1.4+rnd(1.2),.22+k*.2,1.1+Math.random()*.8,[.33,.29,.24],.16+k*.14,1.0,.05,1.1);
    if(s>3){const c=v.fm?.u.uPaint.value||v.dm?.u.uPaint.value||v.mat.u.uPaint.value,m=Math.round((3+k*22)*(G.q=='dusuk'?.5:1)),on=Math.abs(q[4])>.7;for(let i=0;i<m;i++){const t=Math.random(),cam=on&&t<.34,pl=t<.68;this.parca(p.x+rnd(.7),p.y+rnd(.45),p.z+rnd(.7),nx*(.5+k*3)*Math.random()+rnd(1.6+k*2)+v.v.x*.45,.8+Math.random()*(1.4+k*2.6),nz*(.5+k*3)*Math.random()+rnd(1.6+k*2)+v.v.z*.45,cam?[.62,.70,.72]:pl?[.028,.029,.031]:[c.r*.8,c.g*.8,c.b*.8],cam?.02+Math.random()*.035:.04+Math.random()*(.07+k*.13))}}
    if(s>4.5&&Snd.on){const u=Math.sqrt(dl),w=clamp(1.2-u/90);if(w>.05){Snd.play('darbe',(.5+k*.8)*w,.5+Math.random()*.12,{n:4,rv:1});Snd.play('teneke',(.35+k*.75)*w,.55+Math.random()*.25,{rv:1});Snd.noise(.5+k*.7,'highpass',3800,6200,.8,(.10+k*.22)*w,{at:.05})}}},
  kurP(scene){const g=new THREE.BoxGeometry(1,.09,.72,2,1,1),p=g.attributes.position;for(let i=0;i<p.count;i++)p.setY(i,p.getY(i)+(Math.abs(p.getX(i))<.1?.16:0)+(p.getZ(i)>0?p.getX(i)*.12:0));g.computeVertexNormals();const m=this.pm=new THREE.InstancedMesh(g,new THREE.MeshStandardMaterial({roughness:.42,metalness:.35}),this.N);m.count=0;m.frustumCulled=false;m.castShadow=true;m.receiveShadow=true;m.setColorAt(0,new THREE.Color(1,1,1));scene.add(m)},
  parca(x,y,z,a,b,c,r,s){if(this.P.length>=this.N)this.P.shift();this.P.push({x,y,z,a,b,c,r,s,o:Math.random()*.7+.5,q:new THREE.Quaternion().random(),e:V3(rnd(9),rnd(9),rnd(9)),t:0,l:14+Math.random()*9,d:0})},
  // --- her kare
  adim(dt){if(G.sars)G.sars=Math.max(0,G.sars-dt*1.7);if(!this.pm&&G.scene)this.kurP(G.scene);let is=0;{const K=Kabin.ez.value;K.set(0,0,0,1e9);for(const v of Vehs)if(v.hsZ<90&&v.kpi?.mod==2){const n=v.root.localToWorld(_hs1.set(0,0,1)).sub(v.root.position),p=_hs2.set(0,0,v.hsZ).applyQuaternion(v.root.quaternion).add(v.root.position);K.set(n.x,n.y,n.z,n.dot(p));break}}
    for(const v of Vehs){if(v.root.visible===false)continue;const L=v.uzak||v.kisi||v.type=='dorse'||v.d.kind=='truck'?this.L(v):v.hs;if(!L)continue;if(!L.length&&!v.hsM)continue;if(v.hsQ){if(!is){is=1;this.kuyruk(v,6)}}const kb=v.kab||v.dm;if(v.hsK||v.hsB!==kb||v.hsL!==L){if(is)continue;is=1;this.ez(v,1);this.kuyruk(v,4)}
      if(!v.hsM)continue;/* ezik burundan buhar ve duman */if(v.on&&v.hsO>.28&&Math.random()<dt*(3+v.hsO*14)&&(!Main.cam||v.pos.distanceToSquared(Main.cam.position)<8100)){const p=v.toW(_hs1.set(v.hsX+rnd(.3),1.55,(v.d.on||2)-.25),_hs1),g=v.dmg>.72?.10:.46;Particles.emit(0,p.x,p.y,p.z,v.v.x*.6+rnd(.3),1.1+Math.random()*.6,v.v.z*.6+rnd(.3),.20+v.hsO*.14,1.5,[g,g,g*1.02],.10+v.hsO*.16,1.0,-.05,.9)}}
    const P=this.P,m=this.pm;if(!P.length){if(m?.count)m.count=0;return}for(let i=P.length-1;i>=0;i--){const p=P[i];p.t+=dt;if(p.t>p.l){P.splice(i,1);continue}if(p.d)continue;p.b-=9.81*dt;p.x+=p.a*dt;p.y+=p.b*dt;p.z+=p.c*dt;const w=p.e.length();if(w>.01)p.q.premultiply(_hsq.setFromAxisAngle(_hs1.copy(p.e).divideScalar(w),w*dt));const g=groundH(p.x,p.z)+p.s*.06;if(p.y<g){p.y=g;if(p.b<-1.4){p.b*=-.28;p.a*=.55;p.c*=.55;p.e.multiplyScalar(.5)}else{p.d=1;const f=Math.random()*TAU;p.q.setFromEuler(_hse.set(rnd(.16),f,rnd(.16)))}}}
    m.count=P.length;P.forEach((p,i)=>{const k=p.s*clamp((p.l-p.t)*.8);_m1.compose(_hs1.set(p.x,p.y,p.z),p.q,_hs2.set(k,k,k*p.o));m.setMatrixAt(i,_m1);m.setColorAt(i,_hsc.setRGB(...p.r))});m.instanceMatrix.needsUpdate=true;m.instanceColor.needsUpdate=true},
  // --- hangi ağlar ezilir: teker, kabin içi, yük, insan ve ışık halesi dışında dış gövde
  aglar(v){const o=[],no=new Set([v.icn,v.heap,Me.b?.o,Kabin.S?.g,v.hsC,...(v.npc?.yk||[]),...(v.isik||[]),...(v.gp||[]),...v.wh.map(w=>w.mesh),v.n[v.type+'_steer']]);const gez=q=>{if(no.has(q)||q.isSkinnedMesh||q.isBone||q.userData.hsz)return;if(q.isMesh&&!q.isInstancedMesh&&q.geometry.attributes.normal&&!q.material.isMeshBasicMaterial)o.push(q);for(const c of q.children)gez(c)};if(v.d.kind=='truck'||v.type=='dorse'||v.f)gez(v.root);else for(const q of v.root.children)if(q.isMesh||q.name)gez(q);return o},
  // ezilme alanı: p yerel nokta, sonuç o'ya eklenir; dönen değer yüzey hasarı (boya kalkması)
  alan(E,x,y,z,o){let hs=0;for(const e of E){const qx=x-e.x,qy=y-e.y,qz=z-e.z,a=qx*e.nx+qz*e.nz;if(a>e.B||a<-.9)continue;const t=qx*e.nz-qz*e.nx,ut=t/e.R,uh=qy/e.H;if(ut*ut>1||uh*uh>1)continue;let w=(1-ut*ut)*(1-uh*uh);w*=w;const k=a<0?1:1-a/e.B,s=e.s,D=e.D;
      // kırışma: iki yönde katlanmış sac
      const f1=1-Math.abs(Math.sin(x*4.3+y*2.1+z*3.1+s)),f2=Math.sin(x*9.1-y*7.3+z*8.7+s*1.7)*Math.sin(y*11.3+z*6.1+x*3.7+s*.6),d=D*w*k*(.70+.46*f1+.20*f2);
      o[0]+=e.nx*d+e.nz*D*w*k*.16*Math.sin(z*7.7+y*5.3+s);o[2]+=e.nz*d-e.nx*D*w*k*.16*Math.sin(x*7.1+y*6.1+s);o[1]+=D*w*k*(.22*f1-.13+.10*f2)*(y>e.y?1:-.5);
      // tampon: ön düzen vurulan yandan sarkar
      if(e.sg>0&&y<1.12&&a<.62){const c=Math.max(0,1-Math.abs(t)/(e.R*1.5)),v=e.sg*c*c*(3-2*c)*(1-sstep(.72,1.12,y));o[1]-=v;o[2]+=v*.34}
      hs=Math.max(hs,Math.min(1,w*k*(.35+D*2.6)+(D>.12?.18:0)*(1-ut*ut)*k))}return hs},
  hazir(L,m){return L.filter(q=>q[5]*m>.008).map(q=>{const D=q[5]*m,on=q[4]<-.72;return{x:q[0],y:q[1],z:q[2],nx:q[3],nz:q[4],D,R:.55+D*1.7,H:q[6]+D*.35,B:.55+D*2.3,s:q[7],sg:on&&D>.13?(D-.13)*.62:0}})},
  // --- gövdeyi ez. m: 1 tam hasar, 0 düzelmiş (tamirde ustalar kademe kademe düzeltir)
  ez(v,m=1,he=0){v.hsK=0;v.hsB=v.kab||v.dm;const L=v.hsL=this.L(v),E=this.hazir(L,m);
    if(!v.hsM&&!E.length)return;if(!v.hsM)v.hsM=new Map();const Z=v.hsM;for(const[q,k]of Z)if(q.geometry!==k.y){Z.delete(q);k.y.dispose()}
    const A=this.aglar(v);{const S=new Set(A);for(const[q,k]of Z)if(!S.has(q)){q.geometry=k.g;k.y.dispose();Z.delete(q)}}this.etki(v,E);/* ağır iş karelere bölünür: ağlar sırayla ezilir */v.hsQ=A.map(q=>()=>this.agEz(v,q,Z,E));if(he)this.kuyruk(v,1e9)},
  kuyruk(v,ms){const t=performance.now();v.root.updateMatrixWorld(true);_hsm.copy(v.root.matrixWorld).invert();while(v.hsQ?.length){v.hsQ.shift()();if(performance.now()-t>ms)return}v.hsQ=null;if(v.hsM&&!v.hsM.size&&!v.hsL.length)v.hsM=null},
  agEz(v,q,Z,E){const T=_hsm,o=[0,0,0],o1=[0,0,0],o2=[0,0,0];{let k=Z.get(q);const g=k?k.g:q.geometry;if(!g.boundingSphere)g.computeBoundingSphere();const M=_hsm2.multiplyMatrices(T,q.matrixWorld),c=_hs1.copy(g.boundingSphere.center).applyMatrix4(M),r=g.boundingSphere.radius;const F=E.filter(e=>Math.hypot(c.x-e.x,c.y-e.y,c.z-e.z)<r+Math.max(e.R*1.5,e.H,e.B));
      if(!F.length){if(k){q.geometry=k.g;k.y.dispose();Z.delete(q)}return}
      const p=g.attributes.position,n=g.attributes.normal,N=p.count;if(!k){const y=new THREE.BufferGeometry();for(const a in g.attributes)y.setAttribute(a,a=='position'||a=='normal'?new THREE.BufferAttribute(new Float32Array(N*3),3):g.attributes[a]);y.setAttribute('hsr',new THREE.BufferAttribute(new Float32Array(N),1));y.setIndex(g.index);y.boundingSphere=g.boundingSphere.clone();y.boundingSphere.radius+=.5;k={g,y};Z.set(q,k);q.geometry=y}
      const P=k.y.attributes.position.array,Q=k.y.attributes.normal.array,H=k.y.attributes.hsr.array,e=M.elements,I=_hsm3.copy(M).invert().elements;
      for(let i=0;i<N;i++){const lx=p.getX(i),ly=p.getY(i),lz=p.getZ(i),x=e[0]*lx+e[4]*ly+e[8]*lz+e[12],y=e[1]*lx+e[5]*ly+e[9]*lz+e[13],z=e[2]*lx+e[6]*ly+e[10]*lz+e[14];o[0]=o[1]=o[2]=0;const h=this.alan(F,x,y,z,o),j=i*3,nx=n.getX(i),ny=n.getY(i),nz=n.getZ(i);H[i]=h;
        if(!o[0]&&!o[1]&&!o[2]){P[j]=lx;P[j+1]=ly;P[j+2]=lz;Q[j]=nx;Q[j+1]=ny;Q[j+2]=nz;continue}
        P[j]=lx+I[0]*o[0]+I[4]*o[1]+I[8]*o[2];P[j+1]=ly+I[1]*o[0]+I[5]*o[1]+I[9]*o[2];P[j+2]=lz+I[2]*o[0]+I[6]*o[1]+I[10]*o[2];
        // normal: teğetlerin ezilmiş hâlinden (dikişlerde iz kalmaz)
        let X=e[0]*nx+e[4]*ny+e[8]*nz,Y=e[1]*nx+e[5]*ny+e[9]*nz,W=e[2]*nx+e[6]*ny+e[10]*nz,ax,ay,az;if(Math.abs(Y)<.8){ax=W;ay=0;az=-X}else{ax=0;ay=-W;az=Y}const al=Math.hypot(ax,ay,az)||1;ax/=al;ay/=al;az/=al;const bx=Y*az-W*ay,by=W*ax-X*az,bz=X*ay-Y*ax,s=.03;o1[0]=o1[1]=o1[2]=o2[0]=o2[1]=o2[2]=0;this.alan(F,x+ax*s,y+ay*s,z+az*s,o1);this.alan(F,x+bx*s,y+by*s,z+bz*s,o2);
        const ux=ax*s+o1[0]-o[0],uy=ay*s+o1[1]-o[1],uz=az*s+o1[2]-o[2],wx=bx*s+o2[0]-o[0],wy=by*s+o2[1]-o[1],wz=bz*s+o2[2]-o[2];X=uy*wz-uz*wy;Y=uz*wx-ux*wz;W=ux*wy-uy*wx;const nl=Math.hypot(X,Y,W)||1;Q[j]=(I[0]*X+I[4]*Y+I[8]*W)/nl;Q[j+1]=(I[1]*X+I[5]*Y+I[9]*W)/nl;Q[j+2]=(I[2]*X+I[6]*Y+I[10]*W)/nl}
      for(const a of['position','normal','hsr'])k.y.attributes[a].needsUpdate=true}},
  // --- far ve cam
  etki(v,E){v.hsF=[0,0];v.hsO=0;v.hsX=0;v.hsZ=99;let c=null;for(const e of E){if(e.nz>-.6||e.z<(v.d.on||2)-1.6)continue;v.hsO+=e.D;v.hsZ=Math.min(v.hsZ,e.z-e.D*1.12-.06);v.hsX=e.x*.6;if(e.D>.11)for(const s of[0,1])if(Math.abs(e.x-(s?-.8:.8))<.62+e.D)v.hsF[s]=1;if(e.D>.17&&(!c||e.D>c.D))c=e}
    if(v.d.kind=='truck')this.catlak(v,c)},
  // ön cam çatlağı: camın kendi yüzeyine oturan saydam katman
  catlak(v,e){if(v.hsC){v.hsC.removeFromParent();v.hsC.geometry.dispose();v.hsC=null}const g0=v.kpi?.T.cam?.[0];if(!e||!g0)return;const p=g0.attributes.position,n=g0.attributes.normal,b=[9,-9,9,-9];for(let i=0;i<p.count;i++){b[0]=Math.min(b[0],p.getX(i));b[1]=Math.max(b[1],p.getX(i));b[2]=Math.min(b[2],p.getY(i));b[3]=Math.max(b[3],p.getY(i))}
    const cx=clamp(e.x*.7,b[0]*.7,b[1]*.7),cy=lerp(b[2],b[3],.34+.3*(e.s%1)),R=.55+e.D*2.1,o=new THREE.BufferGeometry(),P=new Float32Array(p.count*3),U=new Float32Array(p.count*2);for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i);P[i*3]=x+n.getX(i)*.008;P[i*3+1]=y+n.getY(i)*.008;P[i*3+2]=p.getZ(i)+n.getZ(i)*.008;U[i*2]=(x-cx)/R/2+.5;U[i*2+1]=(y-cy)/R/2+.5}o.setAttribute('position',new THREE.BufferAttribute(P,3));o.setAttribute('normal',n);o.setAttribute('uv',new THREE.BufferAttribute(U,2));o.setIndex(g0.index);
    const m=v.hsC=new THREE.Mesh(o,this.cm??=new THREE.MeshStandardMaterial({map:this.cat(),transparent:true,depthWrite:false,side:THREE.DoubleSide,roughness:.35,metalness:0,color:0xd8e0e2,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2}));m.position.z=v.kpi.dz||0;m.renderOrder=4;m.userData.hsz=1;v.root.add(m)},
  cat(){const c=document.createElement('canvas');c.width=c.height=1024;const g=c.getContext('2d'),r=rng(77),L=[],n=19;for(let i=0;i<n;i++){let a=(i+r()*.7)/n*TAU,x=512,y=512,d=0;const p=[[x,y,0]],B=230+r()*250;while(d<B){const s=14+r()*22;d+=s;a+=(r()-.5)*.34;x+=Math.cos(a)*s;y+=Math.sin(a)*s;p.push([x,y,d]);if(r()<.09&&d>90){let q=a+(r()<.5?.6:-.6),u=x,w=y;g.beginPath();g.moveTo(u,w);for(let k=0;k<5;k++){u+=Math.cos(q)*20;w+=Math.sin(q)*20;q+=(r()-.5)*.4;g.lineTo(u,w)}g.strokeStyle='rgba(235,242,244,.45)';g.lineWidth=1.3;g.stroke()}}L.push(p);for(let k=1;k<p.length;k++){g.beginPath();g.moveTo(p[k-1][0],p[k-1][1]);g.lineTo(p[k][0],p[k][1]);const f=1-p[k][2]/B;g.lineWidth=1+f*2;g.strokeStyle=`rgba(238,244,246,${.25+.65*f})`;g.stroke()}}
    // halka çatlaklar ve ezilmiş orta
    for(const R of[38,74,122,186,262])for(let i=0;i<n;i++){const A=L[i],B=L[(i+1)%n],f=p=>p.find(q=>q[2]>=R),a=f(A),b=f(B);if(!a||!b||r()<.12+R/900)continue;g.beginPath();g.moveTo(a[0],a[1]);g.lineTo((a[0]+b[0])/2+(r()-.5)*9,(a[1]+b[1])/2+(r()-.5)*9);g.lineTo(b[0],b[1]);g.lineWidth=1.5;g.strokeStyle=`rgba(232,240,242,${.75-R/480})`;g.stroke()}
    const q=g.createRadialGradient(512,512,2,512,512,62);q.addColorStop(0,'rgba(240,246,248,.85)');q.addColorStop(.4,'rgba(225,234,238,.42)');q.addColorStop(1,'rgba(225,234,238,0)');g.fillStyle=q;g.fillRect(440,440,144,144);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t},
  // --- tamir bitti ya da araç yenilendi
  // çok oyunculu: en derin ezikler; karşı taraf aynı şekli kendi ağında üretir
  paket(...V){const L=V.map((v,i)=>v?[...this.L(v)].sort((a,b)=>b[5]-a[5]).slice(0,i==1?2:4).map(q=>q.map(r2)):0);return L.some(l=>l&&l.length)||V[2]?L:0},
  gel(pr,h){const k=JSON.stringify(h||0);if(pr.hsk==k||!pr.tir)return;pr.hsk=k;const L=Array.isArray(h)?h:[];const koy=(v,l)=>{if(!v)return;v.hs=this.temiz(l);v.hsK=1};koy(pr.tir,L[0]);koy(pr.dorse,L[1]);if(Array.isArray(L[2])){const v=Vehs.find(v=>v.id=='kamyon');if(v?.uzak&&v.tt==pr.id)koy(v,L[2])}},
  sil(v){const L=this.L(v);L.length=0;this.ez(v,0)},
  far(v){const F=v?.hsF;return F?1-.36*(F[0]+F[1]):1}
};
const _hs1=V3(),_hs2=V3(),_hsq=new THREE.Quaternion(),_hse=new THREE.Euler(),_hsc=new THREE.Color(),_hsm=new THREE.Matrix4(),_hsm2=new THREE.Matrix4(),_hsm3=new THREE.Matrix4();
