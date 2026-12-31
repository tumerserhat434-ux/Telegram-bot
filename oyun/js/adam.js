'use strict';
// ---- İnsan modelleri: oyuncu (assets/sofor.js + sırt çantası) ve yol çalışanları (assets/isci/i1..i5.js). Hyper3D modelleri, oyundaki iskelete tools/hyper/adam*.py ile bağlandı ----
const Adam={hz:{},
  async doku(s,c,n){const im=(await loadImg(s)).image;let q=im;if(n&&n<im.width){q=document.createElement('canvas');q.width=q.height=n;q.getContext('2d').drawImage(im,0,0,n,n)}const t=new THREE.Texture(q);t.flipY=false;t.colorSpace=c?THREE.SRGBColorSpace:THREE.NoColorSpace;t.anisotropy=c?6:2;t.needsUpdate=true;return t},
  async mal(D,n,o={}){const[c,r,k]=await Promise.all([this.doku(D.c,1,n),this.doku(D.o,0,n/2),this.doku(D.n,0,n)]),y=ad=>{const m=new THREE.MeshStandardMaterial({map:c,aoMap:r,roughnessMap:r,metalnessMap:r,normalMap:k,metalness:1,roughness:1,envMapIntensity:.9,...o});m.name=ad;return m};return y},
  // kaynak insanı kur: D={g,c,o,n}
  async kur(D,n,cn){const b=atob(D.g),a=new Uint8Array(b.length);for(let i=0;i<b.length;i++)a[i]=b.charCodeAt(i);const[g,y,z]=await Promise.all([new THREE.GLTFLoader().parseAsync(a.buffer,''),this.mal(D,n),cn&&this.mal(cn,Math.min(n,1024))]),r=g.scene.children[0],M={};
    r.traverse(q=>{if(!q.isMesh)return;const ad=q.material.name,ct=ad=='canta',m=M[ad]||(M[ad]=(ct?z:y)(ad));if(ad.startsWith('head')){m.defines={...m.defines,SSS_TEN:'.4'};m.metalness=0}if(!ct&&/i\d$/.test(ad))m.side=THREE.DoubleSide;q.material=m;q.castShadow=q.receiveShadow=true;q.frustumCulled=false});D.g=D.c=D.o=D.n=null;return r},
  boy:()=>G.q=='dusuk'?1024:2048,
  oyuncu(){const a=window.SOFOR,c=window.CANTA;window.SOFOR=window.CANTA=null;return a?this.kur(a,this.boy(),c):null},
  // çalışanlar oyun açıldıktan sonra sırayla iner; inene kadar eski işçiler durur
  async isciler(){for(const k of['i1','i2','i3','i4','i5'])try{await new Promise((ok,no)=>{const s=document.createElement('script');s.src=`assets/isci/${k}.js`;s.onload=ok;s.onerror=()=>no(new Error('İşçi dosyası inmedi'));document.head.append(s);setTimeout(()=>s.remove(),0)});const D=ISCI[k];ISCI[k]=null;Me.src[k]=await this.kur(D,G.q=='dusuk'?512:G.q=='orta'?1024:1536);await new Promise(r=>setTimeout(r,250))}catch(e){console.warn(e)}},
  // i1..i5 hazırsa onu, değilse eski modeli ver
  sec:(k,y)=>Me.src?.[k]?k:y
};
