'use strict';
// ---- Arızalı motor: hasar %50'yi geçince arada bir stop eder; hasar arttıkça sıklaşır ve kontak birkaç denemede tutar ----
const Ariza={
  // dakikada kaç kez stop eder (hasar yüzdesine göre)
  SIK:[[50,.28],[60,.5],[70,.85],[80,1.4],[90,2.1],[100,2.8]],
  sik(y){const T=this.SIK;if(y<50)return 0;for(let i=1;i<T.length;i++)if(y<=T[i][0])return lerp(T[i-1][1],T[i][1],(y-T[i-1][0])/(T[i][0]-T[i-1][0]));return 2.8},
  // kaç deneme boşa gider: 0 = ilk çevirişte çalışır
  bosa(y,r=Math.random()){return y<50?0:y<65?(r<.65?0:1):y<80?(r<.25?0:r<.7?1:2):r<.55?1:2},
  oksur(v,n=1){const p=v.toW(_t1.set(...(v.d.exh?.[0]||[.9,1.2,0])),_t1);for(let i=0;i<7*n;i++)Particles.emit(0,p.x,p.y+.1,p.z,v.v.x*.5+rnd(.5),1+Math.random()*.8,v.v.z*.5+rnd(.5),.24,1.5,[.13,.13,.135],.3,1,-.05,.9)},
  stop(v){v.on=false;v.crank=0;v.arB=this.bosa(v.yzd||0);v.arT=G.t;v.arC=0;Snd.play('darbe',.5,.5,{n:2,lp:420});Snd.stopEng();setTimeout(()=>Snd.play('darbe',.35,.42,{n:2,lp:360}),170);Snd.tone(520,330,.35,'square',.05);this.oksur(v);if(v==G.veh)UI.sync?.()},
  // marş bitti: tutmadıysa true
  tutmadi(v){if(v!=G.veh||v.d.kind!='truck'||v.uzak)return false;const y=v.yzd||0;if(v.arB==null&&y>=50&&Math.random()<(y-45)/70)v.arB=Math.max(1,this.bosa(y));if(v.arB>0&&y>=50){v.arB--;v.arC=(v.arC||0)+1;v.arT??=G.t;Snd.play('darbe',.4,.46,{n:2,lp:380});this.oksur(v,.6);return true}
    v.arB=null;v.arS=G.t;return false},
  adim(v,dt){const y=v.yzd||0;if(y<50){v.arB=v.arT=null;return}if(!v.on||Bakim.s||Yika.s||Kapi.b)return;v.arS??=G.t;if(G.t<v.arS)v.arS=G.t;if(G.t-v.arS<22)return;const is=Math.abs(v.speed)>.6||v.thr>.1?1:.12;if(Math.random()<dt*is*this.sik(y)/60)this.stop(v)},
  // uyarı yazısı: motor çalışana kadar ve çalıştıktan sonra 7 sn
  goster(v){if(!v||v.arT==null)return 0;if(!v.on)return 1;if(v.arS==null||G.t-v.arS>7||G.t<v.arS){v.arT=null;return 0}return 2}
};
