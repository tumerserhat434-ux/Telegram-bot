'use strict';
// ---- Cep telefonu: gelen aramalar, konuşma ve seçenekler. Yolda kalanlar, şoförler, müşteriler ve hikâye bunu kullanır ----
// arama: {ad, alt, L:[replik...], sec:[{t, f}, {t, f}], kac: kaçırınca, on: önemli (araya girer)}   f bir dizi döndürürse konuşma onunla sürer
const Telefon={S:[],c:null,b:0,log:[],
  // sıraya koy. Aynı kişi iki kez sırada durmaz
  ara(o){if(this.c?.ad==o.ad||this.S.some(q=>q.ad==o.ad))return false;o.on?this.S.unshift(o):this.S.push(o);return true},
  mesgul:()=>Menu.ac||Galeri.ac||!$('#panel').hidden||!$('#harB').hidden||Yika.s||Bakim.s||Kapi.b||G.state!='oyun',
  kur(){const e=this.e=document.createElement('div');e.id='tel';e.hidden=true;e.innerHTML='<div class="cam"><header><b></b><i></i></header><div class="ust"><u></u><strong></strong><span></span></div><ol></ol><div class="dug"></div></div>';$('#oyun').append(e);e.addEventListener('pointerdown',x=>x.stopPropagation());e.addEventListener('click',x=>{const b=x.target.closest('button');if(b)this.sec(+b.dataset.i)})},
  // düğmeler: 0 cevapla / ilk seçenek, 1 kapat / ikinci seçenek
  dug(L){const e=this.e.querySelector('.dug');e.className='dug'+(this.c.d=='cal'?' cal':'');e.innerHTML=L.map(([t,k],i)=>`<button data-i="${i}" class="${k}">${Tus.kap(i?'tel2':'tel1')}<span>${t}</span></button>`).join('')},
  sec(i){const c=this.c;if(!c)return;if(c.d=='cal'){if(i==0)this.cevap();else{c.d='bit';this.kapat();c.kac?.(1)}return}if(c.d!='sec')return;const s=(c.sec||[])[i];if(!s)return;Snd.click();this.sat(s.t,1);const y=s.f?.();c.sec=null;if(Array.isArray(y)&&y.length){c.L=y;c.i=0;c.t=.8;c.d='kon';this.dug([])}else{c.d='bit';c.t=1.1;this.dug([])}},
  cevap(){const c=this.c;c.d='kon';c.i=0;c.t=.5;c.sn=0;Snd.click();Snd.tone(980,980,.07,'sine',.05);this.e.classList.remove('cal');this.dug([])},
  sat(t,ben){const o=this.e.querySelector('ol'),l=document.createElement('li');l.className=ben?'ben':'';l.textContent=t;o.append(l);while(o.children.length>4)o.firstChild.remove();if(!ben)Snd.tone(330+Math.random()*60,300,.05,'triangle',.03)},
  kapat(){this.c=null;this.b=G.t+2.5;this.e.classList.add('in');setTimeout(()=>{if(!this.c)this.e.hidden=true;this.e.classList.remove('in')},260);UI.sync()},
  ac(o){this.c=o;o.d='cal';o.t=0;o.zT=0;const e=this.e;e.hidden=false;e.classList.remove('in');e.classList.add('cal');e.querySelector('header b').textContent=`${String(Sky.hour|0).padStart(2,'0')}:${String(Sky.hour%1*60|0).padStart(2,'0')}`;e.querySelector('u').textContent=o.ad.split(' ').map(q=>q[0]).slice(0,2).join('');e.querySelector('strong').textContent=o.ad;e.querySelector('ol').innerHTML='';this.dug([['Cevapla','yes'],['Reddet','kir']]);this.alt(o.alt||'Bilinmeyen numara')},
  alt(t){const s=this.e.querySelector('.ust span');if(s.textContent!=t)s.textContent=t},
  adim(dt){if(!this.e)this.kur();const c=this.c;if(!c){if(this.S.length&&G.t>this.b&&!this.mesgul())this.ac(this.S.shift());return}
    const mes=this.mesgul();this.e.style.visibility=mes?'hidden':'';if(mes)return;c.t+=c.d=='cal'?dt:-dt;
    if(c.d=='cal'){if((c.zT-=dt)<=0){c.zT=2.1;for(const[i,f]of[[0,1318],[.11,1568],[.22,1318],[.33,1976],[.62,1318],[.73,1568],[.84,1318]])setTimeout(()=>this.c==c&&c.d=='cal'&&Snd.tone(f,f,.1,'triangle',.085),i*1000);try{navigator.vibrate?.([180,90,180])}catch(e){}}if(c.t>17){c.d='bit';this.kapat();G.msg('Cevapsız arama: '+c.ad);c.kac?.(0)}return}
    c.sn+=dt;this.alt(`${c.sn/60|0}:${String(c.sn%60|0).padStart(2,'0')}`);
    if(c.d=='kon'&&c.t<=0){if(c.i<c.L.length){const s=c.L[c.i++];this.sat(s);c.t=1.1+s.length*.042}else if(c.sec){c.d='sec';this.dug(c.sec.map((s,i)=>[s.t,i?'kir':'yes']))}else{c.d='bit';c.t=.6}}
    else if(c.d=='bit'&&c.t<=0){Snd.tone(480,420,.12,'sine',.05);this.kapat();c.son?.()}}
};
