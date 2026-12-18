@echo off
setlocal
cd /d "%~dp0"
set "PYTHONDONTWRITEBYTECODE=1"
set "PYTHONUTF8=1"
set "PY=..\.venv-p4000\Scripts\python.exe"
if not exist "%PY%" set "PY=..\..\..\..\.venv-p4000\Scripts\python.exe"
if not exist "%PY%" (
  echo Missing .venv-p4000 Python environment.
  pause
  exit /b 1
)
"%PY%" -m streamlit run app.py %*
