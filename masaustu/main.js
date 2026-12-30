'use strict';
// Çamur Yolu Windows sürümü: oyunu kendi penceresinde, tam ekran ve güçlü ekran kartıyla açar.
const {app,BrowserWindow,Menu,ipcMain,session}=require('electron'),path=require('path');
app.setName('CamurYolu');app.setPath('userData',path.join(app.getPath('appData'),'CamurYolu'));
// çift kartlı laptopta dahili kart yerine RTX/Radeon seçilsin (kur.nsi aynı tercihi Windows'a da yazar)
app.commandLine.appendSwitch('force_high_performance_gpu');
app.commandLine.appendSwitch('ignore-gpu-blocklist');
app.commandLine.appendSwitch('autoplay-policy','no-user-gesture-required');
let w=null;
const giris=path.join(__dirname,'oyun','index.html');
if(!app.requestSingleInstanceLock())app.quit();
else{
  app.on('second-instance',()=>{if(w){if(w.isMinimized())w.restore();w.focus()}});
  app.whenReady().then(()=>{
    Menu.setApplicationMenu(null);
    const izin=p=>p=='pointerLock'||p=='fullscreen';
    session.defaultSession.setPermissionRequestHandler((_,p,cb)=>cb(izin(p)));
    session.defaultSession.setPermissionCheckHandler((_,p)=>izin(p));
    w=new BrowserWindow({width:1600,height:900,minWidth:960,minHeight:540,fullscreen:!process.argv.includes('--pencere'),backgroundColor:'#0b0c0d',title:'Çamur Yolu',webPreferences:{preload:path.join(__dirname,'preload.js'),contextIsolation:true,sandbox:true,nodeIntegration:false,backgroundThrottling:false,spellcheck:false}});
    w.webContents.setWindowOpenHandler(()=>({action:'deny'}));
    w.webContents.on('will-navigate',(e,u)=>{if(u.split(/[?#]/)[0]!=w.webContents.getURL().split(/[?#]/)[0])e.preventDefault()});
    w.webContents.on('before-input-event',(e,i)=>{if(i.type=='keyDown'&&(i.key=='F11'||i.key=='Enter'&&i.alt)){w.setFullScreen(!w.isFullScreen());e.preventDefault()}});
    ipcMain.on('kapat',()=>app.quit());
    w.on('closed',()=>{w=null});
    w.loadFile(giris);
  });
  app.on('window-all-closed',()=>app.quit());
}
