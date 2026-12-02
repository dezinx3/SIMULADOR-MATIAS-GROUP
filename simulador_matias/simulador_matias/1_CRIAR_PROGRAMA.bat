@echo off
cd /d "%~dp0"
echo ============================================================
echo   Simulador Matias Group - criando o programa
echo ============================================================
set "PY=python"
where py >nul 2>nul && set "PY=py"
%PY% --version >nul 2>nul
if errorlevel 1 (
  echo.
  echo Python nao encontrado. Instale em python.org marcando "Add Python to PATH".
  pause
  exit /b 1
)
echo.
echo [1/3] Instalando componentes...
%PY% -m pip install --upgrade pip
%PY% -m pip install -r requirements.txt pyinstaller
if errorlevel 1 goto erro

echo.
echo [2/3] Gerando o programa (pode levar alguns minutos)...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
%PY% -m PyInstaller --noconfirm --clean --onedir --windowed --noupx --name "Simulador Matias Group" --icon "assets\icone.ico" --version-file version.txt --add-data "assets;assets" --collect-all customtkinter simulador.py
if errorlevel 1 goto erro

echo.
echo [3/3] Montando a pasta de entrega...
if exist Entrega rmdir /s /q Entrega
mkdir Entrega
xcopy /e /i /q /y "dist\Simulador Matias Group" "Entrega\Simulador Matias Group" >nul
copy /y INSTALAR.bat Entrega\ >nul
copy /y LEIA-ME.txt Entrega\ >nul

echo.
echo ============================================================
echo   PRONTO! A pasta "Entrega" esta criada.
echo   Compacte (ZIP) e envie. Para instalar: INSTALAR.bat
echo ============================================================
explorer Entrega
pause
exit /b 0

:erro
echo.
echo Ocorreu um erro. Copie a mensagem acima e envie para suporte.
pause
exit /b 1
