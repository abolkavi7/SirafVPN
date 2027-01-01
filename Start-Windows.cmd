@echo off
setlocal
cd /d "%~dp0"
for /d %%D in ("dist\Siraf-VPN-*") do if exist "%%D\siraf-vpn.exe" (
  start "" /D "%%~fD" "%%~fD\siraf-vpn.exe"
  exit /b
)
echo No local Windows build found. Building with Flutter, Go, Visual Studio, PowerShell 7 and Inno Setup...
for %%T in (pwsh flutter go) do where %%T >nul 2>nul || goto missing
pwsh -NoProfile -File "%~dp0scripts\build-windows.ps1"
if errorlevel 1 goto failed
for /d %%D in ("dist\Siraf-VPN-*") do if exist "%%D\siraf-vpn.exe" (
  start "" /D "%%~fD" "%%~fD\siraf-vpn.exe"
  exit /b
)
:missing
echo See START-FA.md for required build tools. Use the Setup x64 release when available.
:failed
pause
