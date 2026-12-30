// Başsız fizik testi: node tools/simtest.js <senaryo>
const fs=require('fs'),vm=require('vm'),path=require('path');global.THREE=require(process.env.THREE_CJS||'three');
const src=['core','world','sky','gfx','vehicles','tirlar'].map(f=>fs.readFileSync(path.join(__dirname,'../js',f+'.js'),'utf8').replace("'use strict';",'')).join('\n');
const sc=process.argv[2]||'yol',arg=process.argv.slice(3);
vm.runInThisContext(src+`
var G={msg(){},cargoShock(v,s){G.sh=(G.sh||0)+s}},Snd={shift(){}},Teker={s:null};Particles.emit=()=>{};
var stub=n=>{const o=new THREE.Object3D();o.name=n;return o};
var mk=(t,kids)=>{const o=stub(VDEF[t].node);for(const k of kids){let p=o;for(const x of k.split('/')){let c=p.children.find(q=>q.name==x);if(!c){c=stub(x);p.add(c)}p=c}}return o};
var PP={tir_body:mk('tir',['tir_steer']),dorse_body:mk('dorse',[]),kamyon_sasi:mk('kamyon',['kamyon_bed/kamyon_gate']),kamyon_body:stub('kamyon_body'),fork_body:mk('fork',[]),loader_body:mk('loder',['loader_front']),exc_body:mk('exc',[])};
var WP=new Proxy({},{get:()=>new THREE.Object3D()});MATS.glass=null;
`);
vm.runInThisContext(`(function(sc,arg){
 const t0=Date.now();buildWorld();const bt=Date.now()-t0;const scene=new THREE.Scene();VDEF.tir=tirDef(process.env.TIR||'emektar');const mk2=t=>{const v=new Vehicle(t,t,PP,WP,scene);v.tyre=v.d.grip||0;return v};
 const st=v=>'v='+v.v.length().toFixed(2)+' w='+v.w.length().toFixed(3)+' y='+(v.pos.y-macroH(v.pos.x,v.pos.z)).toFixed(2);
 if(sc=='dunya'){console.log('kurulum ms',bt);W.roads.forEach((r,i)=>{let mx=0,side=0;for(let k=1;k<r.h.length;k++)mx=Math.max(mx,Math.abs(r.h[k]-r.h[k-1])/2);let er=0;r.P.forEach((p,k)=>{if(!(r.kopru&&W.rivDist(...p)<24))er=Math.max(er,Math.abs(macroH(...p)-r.h[k]))});console.log('yol',i,'uzunluk',r.P.length*2,'maks egim %',(mx*100).toFixed(1),'yukseklik sapma',er.toFixed(2))});let mn=1e9,mxh=-1e9;for(const h of W.H){mn=Math.min(mn,h);mxh=Math.max(mxh,h)}console.log('min/max',mn,mxh);for(const k in SITES)console.log(k,macroH(SITES[k].x,SITES[k].z).toFixed(2),SITES[k].h);console.log(route('depo','koy').len,route('hizar','santiye').len);return}
 if(sc=='dur'){for(const t of['tir','kamyon','fork','loder','exc']){Vehs.length=0;const v=mk2(t);let tr=null;v.place(0,640,.3);if(t=='tir'){tr=mk2('dorse');v.trailer=tr;const p=v.toW(V3(0,0,-6.17),V3());tr.place(p.x,p.z,.3)}Deform.recenter(0,640);let o='';for(let i=0;i<240;i++){v.sleep=0;physics(1/60);if(i%60==59)o+=' | '+st(v)}console.log(t,o,'comp',v.wh.map(w=>w.comp.toFixed(3)).join(),tr?'dorse '+st(tr)+' '+tr.wh.map(w=>w.comp.toFixed(3)).join():'')}return}
 // yol: sürücü
 const[type,ri,load,help,rev]=arg;const r=W.roads[+ri],P=rev=='1'?r.P.slice().reverse():r.P;const v=mk2(type);let a=Math.atan2(P[6][0]-P[1][0],P[6][1]-P[1][1]);v.place(P[2][0],P[2][1],a);let tr;if(type=='tir'){tr=mk2('dorse');const p=v.toW(V3(0,0,-6.17),V3());tr.place(p.x,p.z,a);v.trailer=tr;tr.mass+=+load}else v.mass+=+load;
 v.on=true;v.rpm=700;v.occupied=true;v.park=false;v.sel='D';v.diff=v.awd=help!='0';W.wet=+(process.env.WET||0);let k=2,T=0,out='',minv=9,stuck=0,ms=0,mxr=0,mxH=0;const D=+(process.env.T||240);
 while(T<D&&k<P.length-8){let b=1e9;for(let i=k;i<Math.min(P.length,k+12);i++){const d=(P[i][0]-v.pos.x)**2+(P[i][1]-v.pos.z)**2;if(d<b){b=d;k=i}}
  const t=P[Math.min(P.length-1,k+5)],dx=t[0]-v.pos.x,dz=t[1]-v.pos.z,h=Math.atan2(v.fwd.x,v.fwd.z);const s=v.speed;v.steerT=clamp(wrapA(Math.atan2(dx,dz)-h)*1.8,-1,1);const lim=7.5-4*Math.abs(v.steerT);v.thr=s<lim?1:.15;v.brk=s>lim+1.5?.5:0;
  Deform.recenter(v.pos.x,v.pos.z);const q=performance.now();physics(1/60);ms+=performance.now()-q;T+=1/60;const e=v.R.elements;mxr=Math.max(mxr,Math.abs(Math.asin(e[1])));if(tr)mxH=Math.max(mxH,v.toW(_h1.set(...v.d.hitch),_h1).distanceTo(tr.toW(_h2.set(...tr.d.pin),_h2)));if(T>5&&Math.abs(s)<.3)stuck+=1/60;
  if(isNaN(s)){console.log('NaN',T);return}
  if((T*60|0)%1200==0)out+='\\n  t='+T.toFixed(0)+' k='+k+'/'+P.length+' v='+(s*3.6).toFixed(1)+'km/h vites '+(v.gear+1)+' rpm '+v.rpm.toFixed(0)+' kayma '+v.avgSlip.toFixed(2)+' camur '+v.wh[2].mud.toFixed(2)+' def '+Deform.get(v.wh[2].cx,v.wh[2].cz).toFixed(2)+' yalpa '+(Math.asin(e[1])*57).toFixed(0)}
 console.log(process.env.TIR||'',type,'yol',ri,'yuk',load,'yardim',help,rev=='1'?'ters':'',k>=P.length-9?'VARDI':'KALDI k='+k,'t='+T.toFixed(0),'ort km/h',(k*2/T*3.6).toFixed(1),'takili sn',stuck.toFixed(1),'maks yalpa',(mxr*57).toFixed(0),'baglanti hata',mxH.toFixed(3),'hasar',v.dmg.toFixed(2),'ms/kare',(ms/T/60).toFixed(3),process.env.V?out:'');
})`)(sc,arg);
