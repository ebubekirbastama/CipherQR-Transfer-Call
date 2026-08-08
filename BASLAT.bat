@echo off
setlocal
chcp 65001 >nul
title CipherQR Local

:: Yönetici yetkisi kontrolü
fltmc >nul 2>&1
if not "%errorlevel%"=="0" (
    echo Yonetici izni isteniyor...
    powershell -NoProfile -ExecutionPolicy Bypass -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
    exit /b
)

cd /d "%~dp0"

echo ============================================================
echo  CipherQR Local - Yonetici Modu
echo ============================================================
echo.

:: TCP 8765 icin eski CipherQR kurallarini temizle ve yeniden olustur
echo [1/3] Windows Guvenlik Duvari kurali hazirlaniyor...
netsh advfirewall firewall delete rule name="CipherQR Local HTTPS TCP 8765" >nul 2>&1
netsh advfirewall firewall add rule name="CipherQR Local HTTPS TCP 8765" dir=in action=allow protocol=TCP localport=8765 profile=private >nul 2>&1

if not "%errorlevel%"=="0" (
    echo [HATA] Guvenlik duvari kurali eklenemedi.
    echo Windows Defender Firewall servisini kontrol edin.
    pause
    exit /b 1
)
echo [OK] HTTPS TCP 8765 - Ozel aglar icin izin verildi.

:: Ag profilini bilgi amacli goster
echo.
echo [2/3] Ag profili kontrol ediliyor...
powershell -NoProfile -Command "$p=Get-NetConnectionProfile -ErrorAction SilentlyContinue | Where-Object {$_.IPv4Connectivity -ne 'Disconnected'}; if($p){$p | ForEach-Object {Write-Host ('Ag: '+$_.Name+' / Profil: '+$_.NetworkCategory)}} else {Write-Host 'Aktif ag profili bulunamadi.'}"

echo.
echo [3/3] CipherQR Local baslatiliyor...
echo.

where py >nul 2>nul
if "%errorlevel%"=="0" (
    py cipherqr_local.py
    goto :end
)

where python >nul 2>nul
if "%errorlevel%"=="0" (
    python cipherqr_local.py
    goto :end
)

echo.
echo [HATA] Python 3 bulunamadi.
echo Python 3 kurduktan sonra BASLAT_YONETICI.bat dosyasini tekrar calistirin.
echo.
pause

:end
endlocal
