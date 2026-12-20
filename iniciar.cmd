@echo off
chcp 65001 >nul
cd /d "%~dp0"
if not exist .venv (echo Rode primeiro o instalar.cmd & pause & exit /b 1)
start "Central - agente local" cmd /k ".venv\Scripts\python agente_local\agente.py"
echo Central em http://127.0.0.1:8000  (feche esta janela para desligar)
start "" http://127.0.0.1:8000
.venv\Scripts\python -m uvicorn central.main:app --host 127.0.0.1 --port 8000
