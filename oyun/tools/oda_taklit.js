// Test: sayfadan önce yüklenince claude.use("room") yerine geçer; aynı tarayıcının sekmeleri birbirini görür (?gec=ms gecikme)
(()=>{const GEC=+(new URLSearchParams(location.search).get('gec')||70),ch=new BroadcastChannel('oda'),me=Array.from({length:16},()=>'abcdefghjkmnpqrstuvwxyz234567'[Math.random()*29|0]).join('');
const fr=o=>{if(o&&typeof o=='object'){Object.values(o).forEach(fr);Object.freeze(o)}return o};let mine={},P=new Map(),snap=[],H=[],kirli=true,zam=0;window.__st={yol:0,bayt:0,mx:0,red:0};
const mk=(id,pr,same)=>Object.freeze({peer:id,by:null,isMe:same,sameTab:same,kind:'viewer',guest:!same,presence:pr,updatedAt:Date.now()});P.set(me,mk(me,fr({}),true));
const at=()=>{const t=JSON.stringify(mine);__st.yol++;__st.bayt+=t.length;ch.postMessage({id:me,p:t})};
ch.onmessage=e=>{const d=e.data;setTimeout(()=>{if(d.git){P.delete(d.id);kirli=true;return}if(!P.has(d.id)||d.sor)at();if(d.p){P.set(d.id,mk(d.id,fr(JSON.parse(d.p)),false));kirli=true}},GEC+Math.random()*GEC*.6)};
setInterval(()=>{if(kirli){kirli=false;snap=Object.freeze([...P.values()]);for(const h of H)h({peers:snap,joined:[],left:[],updated:[]})}},16);
addEventListener('pagehide',()=>ch.postMessage({id:me,git:1}));ch.postMessage({id:me,sor:1});
const room=Object.freeze({presence(o){const y={...mine};for(const k in o)if(o[k]===null)delete y[k];else y[k]=JSON.parse(JSON.stringify(o[k]));const n=new TextEncoder().encode(JSON.stringify(y)).length;__st.mx=Math.max(__st.mx,n);if(n>4096){__st.red++;return Promise.reject({code:'invalid_argument',message:n+' bayt'})}mine=y;P.set(me,mk(me,fr(JSON.parse(JSON.stringify(y))),true));kirli=true;if(!zam)zam=setTimeout(()=>{zam=0;at()},33);return Promise.resolve()},peers:()=>snap,onPeers(f){H.push(f);kirli=true;return()=>{}},onConnection(f){setTimeout(()=>f(true),5);return()=>{}},connected:()=>true,emit:()=>Promise.reject({code:'not_permitted'})});
window.claude={use:async n=>n=='room'?room:null};window.__ben=me})();
