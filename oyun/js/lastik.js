'use strict';
// ---- Arazi lastikleri: dişleri gerçek geometri, yazılı yanaklar (assets/lastik.js; tools/lastik.py üretir) ----
const Lastik={g:{},d:{},
  async yukle(){const L=window.LASTIK;window.LASTIK=null;const ac=(s,T)=>{const b=atob(s),a=new Uint8Array(b.length);for(let i=0;i<b.length;i++)a[i]=b.charCodeAt(i);return new T(a.buffer)};
    for(const k of['tir','tirL','buyuk','kucuk'])this.d[k]={p:Float32Array.from(ac(L[k].p,Int16Array),x=>x/32000),n:Float32Array.from(ac(L[k].n,Int8Array),x=>x/127),u:Float32Array.from(ac(L[k].u,Int16Array),x=>x/4000),i:ac(L[k].i,Uint16Array)};
    this.t=await Promise.all([[L.c,1],[L.o,0],[L.m,0]].map(async([s,c])=>{const t=await loadImg(s);t.wrapS=THREE.RepeatWrapping;t.colorSpace=c?THREE.SRGBColorSpace:THREE.NoColorSpace;t.anisotropy=8;return t}))},
  // L: [genişlik, x kayması]; r: yarıçap. Aynı mildeki lastikler tek ağda birleşir
  kur(k,r,L){const d=this.d[k],N=d.p.length/3,p=new Float32Array(N*3*L.length),n=new Float32Array(N*3*L.length),u=new Float32Array(N*2*L.length),x=new Uint16Array(d.i.length*L.length);L.forEach(([w,o],q)=>{const s=w/.582,b=q*N;for(let i=0;i<N;i++){const j=(b+i)*3;p[j]=d.p[i*3]*s+o;p[j+1]=d.p[i*3+1]*r;p[j+2]=d.p[i*3+2]*r;n[j]=d.n[i*3];n[j+1]=d.n[i*3+1];n[j+2]=d.n[i*3+2];u[(b+i)*2]=d.u[i*2]+q*.37;u[(b+i)*2+1]=d.u[i*2+1]}for(let i=0;i<d.i.length;i++)x[q*d.i.length+i]=d.i[i]+b});
    const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(p,3));g.setAttribute('normal',new THREE.BufferAttribute(n,3));g.setAttribute('uv',new THREE.BufferAttribute(u,2));g.setAttribute('uv1',new THREE.BufferAttribute(new Float32Array(p.length/3*2),2));g.setIndex(new THREE.BufferAttribute(x,1));return g},
  ag(t,hafif){const k=hafif||G.q=='dusuk'?'tirL':'tir';return this.g[t+k]??=this.kur(k,.52,t=='tek'?[[.32,0]]:[[.295,.125],[.295,-.2]])},
  mat(v){if(!v.lm){v.lm=uberMat({foto:this.t});for(const q of['uMud','uGY'])v.lm.u[q]=v.wmat.u[q]}return v.lm},
  // jant: tamamı modellenmiş (assets/jant.js; tools/jant.py üretir). k: tır, T: tek/cift
  jant(k,T,hafif){k=ARAC[k]?.jn||k;const K=k+(T=='tek'?0:1)+((hafif??(G.q=='dusuk'||G.q=='orta'))?'L':'');return this.g['j'+K]??=(()=>{const J=window.JANT[K],ac=(q,D)=>{const b=atob(q),a=new Uint8Array(b.length);for(let i=0;i<b.length;i++)a[i]=b.charCodeAt(i);return new D(a.buffer)},c=ac(J.c,Uint8Array),m=ac(J.m,Uint8Array),N=m.length/3,g=new THREE.BufferGeometry(),A=(n,s,a)=>g.setAttribute(n,new THREE.BufferAttribute(a,s)),u=new Float32Array(N*2),v=new Float32Array(N*2);for(let i=0;i<N;i++){u[i*2]=m[i*3]/255;u[i*2+1]=m[i*3+1]/255;v[i*2+1]=m[i*3+2]/16}
    A('position',3,Float32Array.from(ac(J.p,Int16Array),x=>x/32000*.52));A('normal',3,Float32Array.from(ac(J.n,Int8Array),x=>x/127));A('color',3,Float32Array.from(c,x=>x*x/65025));A('uv',2,u);A('uv1',2,v);g.setIndex(new THREE.BufferAttribute(ac(J.i,Uint16Array),1));return g})()},
  // iş makineleri: eski lastiği at, jantı bırak, yenisini tak
  giydir(v,m,nm,r){const g=m.geometry,B={wheel_loader:['buyuk',.58,.5],wheel_forkF:['kucuk',.26,.5],wheel_forkR:['kucuk',.2,.5]}[nm];if(!B)return;const k=g.userData.kes??(()=>{const p=g.attributes.position,x=g.index.array,y=[];for(let i=0;i<x.length;i+=3){const c=[0,1,2].reduce((a,j)=>a+Math.hypot(p.getY(x[i+j]),p.getZ(x[i+j])),0)/3;if(c<r*(B[2]+.022))y.push(x[i],x[i+1],x[i+2])}const h=g.clone();h.setIndex(y);h.applyMatrix4(new THREE.Matrix4().makeScale(1,1.1,1.1));return g.userData.kes=h})();
    m.geometry=k;const l=new THREE.Mesh(this.g[nm]??=this.kur(B[0],r,[[B[1],0]]),this.mat(v));l.castShadow=l.receiveShadow=true;m.add(l)}
};
