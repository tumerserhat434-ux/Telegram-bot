'use strict';
// ---- Boya: düz renkler, geçişli ve desenli kaplamalar (assets/desen.js; tools/desen.py). Desen numarası renk kodunda taşınır: #0d00NN ----
const BOYA=[['','Orijinal',4000],['#8f231c','Kiremit',4000],['#24496b','Lacivert',4000],['#3f5a3a','Orman',4500],['#c08a1e','Hardal',5000],['#b2551a','Pas turuncusu',5500],['#5a3b4a','Erik',6000],['#2b2d31','Kömür',7000],['#dcd8cc','Kırık beyaz',8000]];
// ad, fiyat, ortalama renk, boy oranı (0: aracın boyuna yayılır), kenar (0: uzar, 1: aynalanır)
const DESEN=[['Gün batımı',20000,'#9a5633',0,0],['Gece yağmuru',22000,'#395665',0,0],['Çam ormanı',24000,'#5b6848',0,0],['Bakır',26000,'#68452f',0,0],['Kamuflaj',29000,'#3d3b28',2.667,1],['Eski usul şerit',32000,'#96795f',0,0],['Alev',37000,'#5f3620',0,0],['Dağ sisi',42000,'#696f66',2.667,1],['Kilim',46000,'#72372c',2.667,1],['Altın işleme',50000,'#3f1a17',2.667,1]];
const Boya={
  no(c){const m=/^#0d00([0-9a-f]{2})$/i.exec(c||''),n=m?parseInt(m[1],16):0;return n<=DESEN.length?n:0},
  kod:n=>'#0d00'+n.toString(16).padStart(2,'0'),
  // düz boya için ortalama renk
  renk(c){const n=this.no(c);return n?DESEN[n-1][2]:c},
  fiyat(c){const n=this.no(c);return n?DESEN[n-1][1]:(BOYA.find(q=>q[0]==c)||BOYA[0])[2]},
  ad(c){const n=this.no(c);return n?DESEN[n-1][0]:(BOYA.find(q=>q[0]==c)||BOYA[0])[1]},
  // doku yalnız desenli bir araç görününce yüklenir
  doku(){if(this.y||!window.DESENR)return;this.y=1;loadImg(DESENR).then(t=>{const im=t.image;if(G.q=='dusuk'){const c=document.createElement('canvas');c.width=im.width/2;c.height=im.height/2;c.getContext('2d').drawImage(im,0,0,c.width,c.height);t=new THREE.Texture(c);t.flipY=false;t.colorSpace=THREE.SRGBColorSpace;t.needsUpdate=true}t.anisotropy=G.q=='dusuk'?2:8;GU.tDs.value=t}).catch(e=>{this.y=0;console.warn('desen',e)})},
  // desenin araca yayılacağı kutu: boyalı kabinin önü, alt ve üst sınırı
  kutu(v){if(v.byF===v.fm)return v.byK;const B=new THREE.Box3(),b=new THREE.Box3();v.root.traverse(q=>{if(q.isMesh&&q.material===v.fm&&q.geometry.attributes.position){q.geometry.boundingBox||q.geometry.computeBoundingBox();B.union(b.copy(q.geometry.boundingBox))}});if(B.isEmpty())return null;v.byF=v.fm;return v.byK={z:B.max.z,x:Math.min(1.28,B.max.x),y0:Math.max(.35,B.min.y),y1:B.max.y,L:B.max.z-Math.max(B.min.z,-6.5)}},
  // malzemeye uygula: m desenli çizilebilen araç malzemesi; dz,dy parçanın araç içindeki yeri; boy damperle uzayan araçlar için
  koy(m,n,K,dz=0,dy=0,boy=0){const u=m.u;if(!n||!K){u.uDs.value.x=0;return}this.doku();const d=DESEN[n-1],H=K.y1-K.y0,L=d[3]?H*d[3]:clamp(boy||K.L,H*1.25,H*2.8);u.uDs.value.set(n,1,d[4],0);u.uDk.value.set(K.z-dz,K.y0-dy,L,H);u.uDx.value=K.x},
  // aracın bütün boyalı parçaları (oyundaki araç ya da galerideki kopyası)
  giydir(v,c,kod){const t=ARAC[kod].renk,n=this.no(c),r=this.renk(c)||t,K=n?this.kutu(v):null;v.fm.u.uPK.value=c||KAPI[kod].as||KAPI[kod].tam?1:0;for(const m of[v.fm,v.dm,v.mat,v.sm])m?.u?.uPaint.value.set(r);const B=v.n?.kamyon_bed,boy=v.dm&&B&&K?K.z-B.position.z+.3:0;this.koy(v.fm,n,K,0,0,boy);if(v.dm)this.koy(v.dm,n,K,B?.position.z||0,B?.position.y||0,boy)},
  // --- tamircideki boya bölümü
  simdi:v=>G.paint?.[(v.type=='tir'?'tir_':'kam_')+v.kod]||'',
  html(v){const s=this.simdi(v),k=(c,ic,i)=>`<button data-c="${c}" class="${c==s?'var':''}" ${ic}><b>${this.ad(c)}</b><span>${c==s?'Üstünde':UI.para(this.fiyat(c))}</span></button>`;return`<h3>Boya atölyesi</h3><p class="acik">Seç, aracın üstünde gör. Beğenirsen ustalar boyasın.</p><div class="byd">${BOYA.map(([c])=>k(c,`style="--c:${c||ARAC[v.kod].renk}"`)).join('')}</div><h3>Geçişli ve desenli boyalar</h3><div class="byd dsn">${DESEN.map((d,i)=>k(this.kod(i+1),`style="background-position:${i%2*100}% ${(i>>1)*25}%"`)).join('')}</div><div class="byo" hidden><span></span><button data-bv>Vazgeç</button><button class="ana" data-bo></button></div>`},
  bagla(p,v){const o=p.querySelector('.byo');if(!o)return;p.style.setProperty('--ds',`url(${window.DESENR||''})`);let c=null;const geri=()=>{Tir.renk(v,this.simdi(v));v.dnm=0;c=null;o.hidden=true;p.querySelectorAll('[data-c]').forEach(b=>b.classList.remove('ac'))};
    p.querySelectorAll('[data-c]').forEach(b=>b.onclick=()=>{const y=b.dataset.c;Snd.click();if(y==this.simdi(v)){geri();return}c=y;v.dnm=1;Tir.renk(v,y);p.querySelectorAll('[data-c]').forEach(q=>q.classList.toggle('ac',q==b));o.hidden=false;o.querySelector('span').textContent=this.ad(y);o.querySelector('.ana').textContent='Boyat · '+UI.para(this.fiyat(y))});
    o.querySelector('[data-bv]').onclick=geri;
    o.querySelector('[data-bo]').onclick=()=>{const f=this.fiyat(c),y=c;if(G.money<f){G.msg('Paran yetmiyor: '+UI.para(f)+' gerekiyor','kotu');return}UI.close();if(!Tamir.basla(v,['boya'],y)){G.msg('Önce aracı atölyenin içine park et','kotu');return}G.money-=f;Snd.cash();
      // para gittiği an kayda geçer; sahne yarıda kalsa da boya kaybolmaz
      const n=(v.type=='tir'?'tir_':'kam_')+v.kod;G.paint={...G.paint,[n]:y};if(!y)delete G.paint[n];Save.now()}},
  // panel kapanınca denenen boya geri alınır
  birak(){for(const v of Vehs)if(v.dnm){v.dnm=0;Tir.renk(v,this.simdi(v))}},
  // denerken: panel yana çekilir, kamera aracın burnunu ve yan yüzünü birlikte gösterir
  kamera(cam){const v=Vehs.find(q=>q.dnm);if(!v)return false;const on=Tamir.burun(v),p=v.toW(V3(-4.1,2.25,on+1.75),V3()),h=v.toW(V3(-.2,1.35,on-1.9),V3()),f=V3().subVectors(h,p),s=V3(-f.z,0,f.x).normalize();h.addScaledVector(s,-f.length()*.20);cam.position.copy(p);cam.lookAt(h);if(cam.fov!=60||cam.near!=.12){cam.fov=60;cam.near=.12;cam.updateProjectionMatrix()}cam.updateMatrixWorld();return true},
  // sahnede: eski boya astara döner, astarın üstüne yenisi gelir (k 0..1)
  sahne(s){const v=s.v,k=s.ilr;if(!s.bo){const u=v.fm.u;s.bo={r:u.uPaint.value.clone(),n:u.uDs.value.x}}const A=this.as??=new THREE.Color('#8d8f8c'),a=sstep(.04,.34,k),b=sstep(.42,.96,k),ms=[v.fm,v.dm,v.trailer?.dm].filter(Boolean);if(k>.38&&!s.b2){s.b2=1;Tir.renk(v,s.boya);s.yr=v.fm.u.uPaint.value.clone()}
    const x=s.b2?_byc.copy(A).lerp(s.yr,b):_byc.copy(s.bo.r).lerp(A,a);if(!s.b2)v.fm.u.uPK.value=Math.max(v.fm.u.uPK.value,a);for(const m of ms){m.u.uPaint.value.copy(x);m.u.uDs.value.y=s.b2?b:1-a}return s.b2?s.yr:A}
};
const _byc=new THREE.Color();
