'use strict';
const {contextBridge,ipcRenderer}=require('electron');
contextBridge.exposeInMainWorld('MASA',{surum:(process.argv.find(a=>a.startsWith('--surum='))||'').slice(8),kapat:()=>ipcRenderer.send('kapat'),kopyala:t=>ipcRenderer.send('kopyala',String(t))});
