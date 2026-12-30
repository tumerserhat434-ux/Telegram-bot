'use strict';
const {contextBridge,ipcRenderer}=require('electron');
contextBridge.exposeInMainWorld('MASA',{kapat:()=>ipcRenderer.send('kapat')});
