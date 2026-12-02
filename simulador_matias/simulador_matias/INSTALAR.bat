@echo off
setlocal
cd /d "%~dp0"
set "ORIGEM=%~dp0Simulador Matias Group"
set "DESTINO=%LOCALAPPDATA%\Programs\Simulador Matias Group"

if not exist "%ORIGEM%\Simulador Matias Group.exe" set "ORIGEM=%~dp0dist\Simulador Matias Group"
if not exist "%ORIGEM%\Simulador Matias Group.exe" set "ORIGEM=%~dp0Entrega\Simulador Matias Group"
if not exist "%ORIGEM%\Simulador Matias Group.exe" (
  echo Nao encontrei o programa "Simulador Matias Group".
  echo.
  echo - Se voce ainda NAO gerou o programa: de dois cliques em 1_CRIAR_PROGRAMA.bat primeiro.
  echo - Se recebeu em ZIP: extraia TODO o conteudo e use o INSTALAR.bat da pasta "Entrega".
  pause
  exit /b 1
)

echo Instalando o Simulador Matias Group...
powershell -NoProfile -ExecutionPolicy Bypass -Command "Get-ChildItem -LiteralPath '%ORIGEM%' -Recurse -File | Unblock-File" >nul 2>nul
if exist "%DESTINO%" rmdir /s /q "%DESTINO%"
xcopy /e /i /q /y "%ORIGEM%" "%DESTINO%" >nul
if errorlevel 1 (
  echo Nao foi possivel copiar os arquivos.
  pause
  exit /b 1
)

powershell -NoProfile -ExecutionPolicy Bypass -Command "$s=New-Object -ComObject WScript.Shell; foreach($p in @([Environment]::GetFolderPath('Desktop'),[Environment]::GetFolderPath('Programs'))){ $l=$s.CreateShortcut((Join-Path $p 'Simulador Matias Group.lnk')); $l.TargetPath='%DESTINO%\Simulador Matias Group.exe'; $l.WorkingDirectory='%DESTINO%'; $l.IconLocation='%DESTINO%\Simulador Matias Group.exe'; $l.Save() }" >nul 2>nul

echo.
echo Pronto! Atalho "Simulador Matias Group" criado na Area de Trabalho.
start "" "%DESTINO%\Simulador Matias Group.exe"
timeout /t 4 >nul
exit /b 0
