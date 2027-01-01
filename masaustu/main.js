'use strict';
// Çamur Yolu Windows sürümü: oyunu kendi penceresinde, tam ekran ve güçlü ekran kartıyla açar.
const {app,BrowserWindow,Menu,ipcMain,session,clipboard}=require('electron'),path=require('path');
app.setName('CamurYolu');app.setPath('userData',path.join(app.getPath('appData'),'CamurYolu'));
// çift kartlı laptopta dahili kart yerine RTX/Radeon seçilsin (kur.nsi aynı tercihi Windows'a da yazar)
app.commandLine.appendSwitch('force_high_performance_gpu');
app.commandLine.appendSwitch('ignore-gpu-blocklist');
app.commandLine.appendSwitch('autoplay-policy','no-user-gesture-required');
// aynı evdeki iki bilgisayar birbirini ev ağından bulabilsin (adres yalnız odadaki oyunculara, şifreli gider)
app.commandLine.appendSwitch('disable-features','WebRtcHideLocalIpsWithMdns');
let w=null;
const giris=path.join(__dirname,'oyun','index.html');
if(!app.requestSingleInstanceLock())app.quit();
else{
  app.on('second-instance',()=>{if(w){if(w.isMinimized())w.restore();w.focus()}});
  app.whenReady().then(()=>{
    Menu.setApplicationMenu(null);
    // mikrofon (yalnız ses) odadaki sesli konuşma için
    const izin=(p,d)=>p=='pointerLock'||p=='fullscreen'||p=='media'&&!(d?.mediaTypes||[]).includes('video')&&d?.mediaType!='video';
    session.defaultSession.setPermissionRequestHandler((_,p,cb,d)=>cb(izin(p,d)));
    session.defaultSession.setPermissionCheckHandler((_,p,o,d)=>izin(p,d));
    w=new BrowserWindow({width:1600,height:900,minWidth:960,minHeight:540,fullscreen:!process.argv.includes('--pencere'),backgroundColor:'#0b0c0d',title:'Çamur Yolu',webPreferences:{preload:path.join(__dirname,'preload.js'),contextIsolation:true,sandbox:true,nodeIntegration:false,backgroundThrottling:false,additionalArguments:['--surum='+app.getVersion()],spellcheck:false}});
    w.webContents.setWindowOpenHandler(()=>({action:'deny'}));
    w.webContents.on('will-navigate',(e,u)=>{if(u.split(/[?#]/)[0]!=w.webContents.getURL().split(/[?#]/)[0])e.preventDefault()});
    w.webContents.on('before-input-event',(e,i)=>{if(i.type=='keyDown'&&(i.key=='F11'||i.key=='Enter'&&i.alt)){w.setFullScreen(!w.isFullScreen());e.preventDefault()}});
    ipcMain.on('kapat',()=>app.quit());
    ipcMain.on('kopyala',(_,t)=>{if(/^[A-Z0-9-]{1,14}$/.test(t))clipboard.writeText(t)});
    w.on('closed',()=>{w=null});
    w.loadFile(giris);
  });
  app.on('window-all-closed',()=>app.quit());
}
