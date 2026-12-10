@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"
title CESEC Estudos - Plataforma de Estudos

echo.
echo  ============================================================
echo    CESEC ESTUDOS - iniciando a plataforma
echo  ============================================================
echo.

if not exist ".venv\Scripts\python.exe" (
  echo  Primeira execucao: criando o ambiente Python...
  where py >nul 2>nul
  if %errorlevel%==0 (
    py -m venv .venv
  ) else (
    python -m venv .venv
  )
  if errorlevel 1 goto :erro
  echo  Instalando os pacotes (pode levar alguns minutos)...
  .venv\Scripts\python -m pip install --upgrade pip
  .venv\Scripts\python -m pip install -r requirements.txt
  if errorlevel 1 goto :erro
)

echo  Preparando o banco de dados e as questoes...
.venv\Scripts\python scripts\seed.py
if errorlevel 1 goto :erro

echo.
echo  ============================================================
echo    LINK NO COMPUTADOR:  http://localhost:8010
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\links.ps1"
echo  ============================================================
echo.
echo  Dica: no celular, use o link da rede Wi-Fi mostrado acima.
echo  Mantenha esta janela aberta enquanto estuda.
echo  Para parar o servidor, aperte Ctrl + C.
echo.

start "" cmd /c "timeout /t 3 >nul & start http://localhost:8010"
.venv\Scripts\python -m uvicorn app.main:app --host 0.0.0.0 --port 8010
if errorlevel 1 (
  echo.
  echo  O servidor foi encerrado ou a porta 8010 esta ocupada.
  echo  Feche outros programas e tente novamente.
)
pause
exit /b 0

:erro
echo.
echo  Algo deu errado. Confira se o Python 3.11 ou mais novo esta instalado.
echo  Baixe em: https://www.python.org/downloads/
echo.
pause
exit /b 1
