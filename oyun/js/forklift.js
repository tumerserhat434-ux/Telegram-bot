'use strict';
// ---- Forklift: tamamı modellenmiş gövde + pişmiş doku (assets/forklift.js; tools/forklift.py üretir) ----
// Hareketli parçalar eski düğümlere oturur: fork_mast (eğim), fork_inner (iç ray), fork_carriage (çatal). Zincir boyu yüksekliğe göre uzar.
const Fork={
  async yukle(){const D=window.FORKV;window.FORKV=null;const b=atob(D.g),a=new Uint8Array(b.length);for(let i=0;i<b.length;i++)a[i]=b.charCodeAt(i);
    const tx=async(s,c,n)=>{const im=(await loadImg(s)).image;let src=im;if(n<im.width){src=document.createElement('canvas');src.width=src.height=n;src.getContext('2d').drawImage(im,0,0,n,n)}const t=new THREE.Texture(src);t.flipY=false;t.colorSpace=c?THREE.SRGBColorSpace:THREE.NoColorSpace;t.anisotropy=c?6:2;t.needsUpdate=true;return t},n=G.q=='dusuk'?1024:2048;
    const[g,c,o,nr]=await Promise.all([new THREE.GLTFLoader().parseAsync(a.buffer,''),tx(D.c,1,n),tx(D.o,0,n/2),tx(D.n,0,G.q=='yuksek'||G.q=='ultra'?2048:1024)]);const m={};for(const q of g.scene.children)m[q.name]=q.geometry;this.foto=[c,o,nr];this.ref=D.ref;
    const iki=k=>Dorse.kat([[m[k+'_s'],1,1],[m[k+'_s'],-1,1],[m[k+'_a'],1,1]]);this.g={fork_body:iki('fg'),fork_mast:iki('fm'),fork_inner:iki('fi'),fork_carriage:iki('fc'),dir:m.fd_a,kol:m.fk_a,zin:m.fz_a};
    // lambalar: 2 far, 3 fren, 4/5 sinyal, 6 geri, 8 tepe lambası
    const R={l_far:[2,.86,.86,.8],l_fren:[3,.30,.006,.004],l_sig:[4,.75,.2,.005],l_geri:[6,.72,.72,.72],lt_tepe:[8,.80,.26,.0]},P=[];
    for(const k in m){const r=R[k.slice(0,-1)];if(!r)continue;const q=m[k],N=q.attributes.position.count,f=r[0]==4&&k.endsWith('R')?5:r[0],h=new THREE.BufferGeometry(),d=(s,fn)=>{const a=new Float32Array(N*s);for(let i=0;i<N;i++)for(let j=0;j<s;j++)a[i*s+j]=fn(i,j);return new THREE.BufferAttribute(a,s)},p=q.attributes.position,nm=q.attributes.normal;h.setAttribute('position',d(3,(i,j)=>p.getComponent(i,j)));h.setAttribute('normal',d(3,(i,j)=>nm.getComponent(i,j)));h.setAttribute('color',d(3,(i,j)=>r[1+j]));h.setAttribute('uv',d(2,(i,j)=>j?0:.18));h.setAttribute('uv1',d(2,(i,j)=>j?f/16:0));h.setIndex(q.index);P.push([h,1,1])}
    this.g.lam=Dorse.kat(P)},
  kur(v){if(!this.g)return;const M=v.dm=uberMat({foto:this.foto,paint:v.d.paint}),n=v.n;M.u.uRef.value=this.ref;M.u.uPK.value=1;const ek=(g,p,x=0,y=0,z=0)=>{const q=new THREE.Mesh(g,M);q.position.set(x,y,z);q.castShadow=q.receiveShadow=true;p.add(q);return q};
    for(const k of['fork_body','fork_mast','fork_inner','fork_carriage']){n[k].geometry=this.g[k];n[k].material=M}n.fork_steer.visible=false;v.root.add(new THREE.Mesh(this.g.lam,v.mat));
    // direksiyon ve kollar: sürücünün elleri bunları tutar
    const t=new THREE.Group();t.position.set(0,1.27,-.09);t.rotation.x=-.62;v.dir={t,R:.176,r:[.75,PI-.75]};v.frk={d:ek(this.g.dir,t),z:[-1,1].map(s=>ek(this.g.zin,n.fork_mast,s*.15,0,.055))};v.root.add(t);v.kol=[-.27,-.33,-.39].map(x=>{const q=ek(this.g.kol,v.root,x,1.08,.12);q.h=.16;return q})},
  // her kare: direksiyon ve zincir
  kare(v){const F=v.frk,f=v.f;if(!F)return;if(v!=G.veh)F.d.rotation.y=v.steer*5;const a=v.rest.fork_carriage.p.y+f.lift+.45,b=1.735+Math.max(0,f.lift-1);for(const z of F.z){z.position.y=a;z.scale.y=Math.max(.05,b-a)}}
};
