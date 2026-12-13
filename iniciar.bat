@echo off
cd /d "%~dp0backend"
if not exist .venv (
  echo Creando entorno virtual...
  python -m venv .venv
)
call .venv\Scripts\activate
pip install -q -r requirements.txt
start "" http://localhost:5000
python app.py
