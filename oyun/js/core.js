'use strict';
// ---- Ortak yardımcılar ----
const PI=Math.PI, TAU=PI*2;
const clamp=(x,a=0,b=1)=>x<a?a:x>b?b:x, lerp=(a,b,t)=>a+(b-a)*t;
const sstep=(a,b,x)=>{x=clamp((x-a)/(b-a));return x*x*(3-2*x)};
const damp=(a,b,k,dt)=>lerp(a,b,1-Math.exp(-k*dt));
const toward=(a,b,d)=>a<b?Math.min(b,a+d):Math.max(b,a-d);
const wrapA=a=>{a=(a+PI)%TAU;if(a<0)a+=TAU;return a-PI};
function rng(s){return()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
const V3=(x,y,z)=>new THREE.Vector3(x,y,z);
const $=s=>document.querySelector(s);
// Perlin gürültüsü (prosedürel arazi)
const PERM=(()=>{const r=rng(1337),p=new Uint8Array(512),a=[...Array(256).keys()];for(let i=255;i>0;i--){const j=r()*(i+1)|0;[a[i],a[j]]=[a[j],a[i]]}for(let i=0;i<512;i++)p[i]=a[i&255];return p})();
const GX=new Float32Array(256),GZ=new Float32Array(256);for(let i=0;i<256;i++){const a=i/256*TAU;GX[i]=Math.cos(a);GZ[i]=Math.sin(a)}
function pn(x,z){const X=Math.floor(x),Z=Math.floor(z),fx=x-X,fz=z-Z,i=X&255,j=Z&255;
  const u=fx*fx*fx*(fx*(fx*6-15)+10),v=fz*fz*fz*(fz*(fz*6-15)+10);
  const a=PERM[PERM[i]+j],b=PERM[PERM[i+1]+j],c=PERM[PERM[i]+j+1],d=PERM[PERM[i+1]+j+1];
  const p=GX[a]*fx+GZ[a]*fz,q=GX[b]*(fx-1)+GZ[b]*fz,r=GX[c]*fx+GZ[c]*(fz-1),s=GX[d]*(fx-1)+GZ[d]*(fz-1);
  return 1.5*(p+(q-p)*u+(r+(s-r)*u-p-(q-p)*u)*v)}
function fbm(x,z,o){let s=0,a=.5,f=1;for(let i=0;i<o;i++){s+=a*pn(x*f+i*17.3,z*f-i*9.1);a*=.5;f*=2.03}return s}
function ridged(x,z,o){let s=0,a=.5,f=1,w=1;for(let i=0;i<o;i++){let n=1-Math.abs(pn(x*f+i*31.7,z*f+i*11.9));n*=n*w;w=clamp(n*1.6);s+=a*n;a*=.5;f*=2.07}return s}
const _v1=V3(),_v2=V3(),_v3=V3(),_v4=V3(),_q1=new THREE.Quaternion(),_q2=new THREE.Quaternion(),_m1=new THREE.Matrix4();

// Sonradan inen içerik dosyası (tır, kabin, işçi). Web sayfasında PAKET=1'dir: dosyanın sıkıştırılmış hâli (.bin, tools/sayfa.py) iner, açılıp aynen çalıştırılır
const icerik=async(yol,hata)=>{if(!window.PAKET)return new Promise((ok,no)=>{const s=document.createElement('script');s.src=yol;s.onload=ok;s.onerror=()=>no(new Error(hata));document.head.append(s);setTimeout(()=>s.remove(),0)});
  let b;try{const r=await fetch(yol.replace(/\.js$/,'.bin'));if(!r.ok)throw r.status;b=new Uint8Array(await new Response(r.body.pipeThrough(new DecompressionStream('deflate'))).arrayBuffer())}catch(e){throw new Error(hata+' ('+(e.message||e)+')')}
  const n=new DataView(b.buffer).getUint32(0,true),L=JSON.parse(new TextDecoder().decode(b.subarray(4,4+n))),K=[];let o=4+n;const iskelet=new TextDecoder().decode(b.subarray(o,o+=L[0]));for(const u of L.slice(1)){let s='';for(let i=0;i<u;i+=24576)s+=btoa(String.fromCharCode.apply(null,b.subarray(o+i,o+Math.min(u,i+24576))));o+=u;K.push(s)}
  const s=document.createElement('script');s.textContent=iskelet.replace(/\u0001(\d+)\u0001/g,(_,i)=>K[i]);document.head.append(s);s.remove()};
