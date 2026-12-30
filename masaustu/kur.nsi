; Kurulum dosyası. makensis -DKAYNAK=<uygulama klasörü> -DCIKTI=<exe> -DIKON=<ico> -DSURUM=1.4.0 -DLISTE=<liste.nsh> kur.nsi
Unicode true
SetCompressor /SOLID lzma
SetCompressorDictSize 64
!include MUI2.nsh
!define AD "Çamur Yolu"
!define KAYIT "Software\Microsoft\Windows\CurrentVersion\Uninstall\CamurYolu"
!define KART "Software\Microsoft\DirectX\UserGpuPreferences"
Name "${AD}"
OutFile "${CIKTI}"
RequestExecutionLevel user
InstallDir "$LOCALAPPDATA\Programs\CamurYolu"
InstallDirRegKey HKCU "Software\CamurYolu" "Yer"
BrandingText " "
VIProductVersion "${SURUM}.0"
VIAddVersionKey /LANG=1055 "ProductName" "${AD}"
VIAddVersionKey /LANG=1055 "FileDescription" "${AD} kurulumu"
VIAddVersionKey /LANG=1055 "FileVersion" "${SURUM}"
VIAddVersionKey /LANG=1055 "LegalCopyright" "${AD}"
!define MUI_ICON "${IKON}"
!define MUI_UNICON "${IKON}"
!define MUI_ABORTWARNING
!define MUI_FINISHPAGE_RUN "$INSTDIR\CamurYolu.exe"
!define MUI_FINISHPAGE_RUN_TEXT "Oyunu başlat"
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "Turkish"

Section
  SetOutPath "$INSTDIR"
  File /r "${KAYNAK}/*.*"
  WriteUninstaller "$INSTDIR\Kaldir.exe"
  CreateShortCut "$DESKTOP\${AD}.lnk" "$INSTDIR\CamurYolu.exe"
  CreateShortCut "$SMPROGRAMS\${AD}.lnk" "$INSTDIR\CamurYolu.exe"
  WriteRegStr HKCU "Software\CamurYolu" "Yer" "$INSTDIR"
  ; Windows Ayarlar > Ekran > Grafik bölümündeki "Yüksek performans" seçiminin aynısı, yalnız bu oyun için
  WriteRegStr HKCU "${KART}" "$INSTDIR\CamurYolu.exe" "GpuPreference=2;"
  WriteRegStr HKCU "${KAYIT}" "DisplayName" "${AD}"
  WriteRegStr HKCU "${KAYIT}" "DisplayVersion" "${SURUM}"
  WriteRegStr HKCU "${KAYIT}" "DisplayIcon" "$INSTDIR\CamurYolu.exe"
  WriteRegStr HKCU "${KAYIT}" "UninstallString" '"$INSTDIR\Kaldir.exe"'
  WriteRegDWORD HKCU "${KAYIT}" "NoModify" 1
  WriteRegDWORD HKCU "${KAYIT}" "NoRepair" 1
SectionEnd

Section Uninstall
  ; yalnız kurulan dosyalar silinir (liste paketle.sh tarafından çıkarılır); kayıtlar %APPDATA%\CamurYolu içinde kalır
  !include "${LISTE}"
  Delete "$INSTDIR\Kaldir.exe"
  RMDir "$INSTDIR"
  Delete "$DESKTOP\${AD}.lnk"
  Delete "$SMPROGRAMS\${AD}.lnk"
  DeleteRegValue HKCU "${KART}" "$INSTDIR\CamurYolu.exe"
  DeleteRegKey HKCU "${KAYIT}"
  DeleteRegKey HKCU "Software\CamurYolu"
SectionEnd
