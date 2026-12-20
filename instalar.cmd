@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo Instalando a Central de Atendimentos...
if not exist .venv (
  py -3.11 -m venv .venv || (echo Nao achei o Python 3.11. Instale em python.org e rode de novo. & pause & exit /b 1)
)
.venv\Scripts\python -m pip install -q --upgrade pip
.venv\Scripts\python -m pip install -q -r requirements-dev.txt || (echo Falha ao instalar as bibliotecas. & pause & exit /b 1)
if not exist .env copy .env.example .env >nul
echo.
echo Pronto. Agora rode iniciar.cmd
pause
