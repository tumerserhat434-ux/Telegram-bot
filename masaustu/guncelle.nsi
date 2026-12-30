; Küçük güncelleme: kurulu oyunun yalnız değişen kod dosyalarını yeniler, kayıtlara dokunmaz.
; makensis -DOYUN=<hazırlanan oyun klasörü> -DCIKTI=<exe> -DIKON=<ico> -DSURUM=1.0.1 guncelle.nsi
Unicode true
SetCompressor /SOLID lzma
!include MUI2.nsh
!include LogicLib.nsh
!define AD "Çamur Yolu"
Name "${AD}"
OutFile "${CIKTI}"
RequestExecutionLevel user
InstallDir "$LOCALAPPDATA\Programs\CamurYolu"
InstallDirRegKey HKCU "Software\CamurYolu" "Yer"
BrandingText " "
VIProductVersion "${SURUM}.0"
VIAddVersionKey /LANG=1055 "ProductName" "${AD}"
VIAddVersionKey /LANG=1055 "FileDescription" "${AD} güncellemesi"
VIAddVersionKey /LANG=1055 "FileVersion" "${SURUM}"
VIAddVersionKey /LANG=1055 "LegalCopyright" "${AD}"
!define MUI_ICON "${IKON}"
!define MUI_WELCOMEPAGE_TITLE "${AD} ${SURUM} güncellemesi"
!define MUI_WELCOMEPAGE_TEXT "Oyun açıksa önce kapat. Kayıtların olduğu gibi kalır.$\r$\n$\r$\nBaşlamak için Kur'a bas."
!define MUI_FINISHPAGE_RUN "$INSTDIR\CamurYolu.exe"
!define MUI_FINISHPAGE_RUN_TEXT "Oyunu başlat"
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_LANGUAGE "Turkish"

Function .onInit
  ${IfNot} ${FileExists} "$INSTDIR\resources\app\oyun\index.html"
    MessageBox MB_ICONSTOP|MB_OK "${AD} bu bilgisayarda kurulu değil. Önce CamurYolu-Kurulum.exe dosyasını çalıştır."
    Abort
  ${EndIf}
FunctionEnd

Section
  SetOutPath "$INSTDIR\resources\app\oyun"
  File "${OYUN}/index.html"
  File "${OYUN}/stil.css"
  SetOutPath "$INSTDIR\resources\app\oyun\js"
  File "${OYUN}/js/*.js"
  !ifdef ICERIK
    ; yeni içerik dosyaları (guncelle.sh 4. ve sonraki bağımsız değişkenler)
    !include "${ICERIK}"
  !endif
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\CamurYolu" "DisplayVersion" "${SURUM}"
SectionEnd
