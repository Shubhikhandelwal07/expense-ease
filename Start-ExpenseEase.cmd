@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" python -m venv .venv
if not exist ".venv\Scripts\python.exe" goto failed
set "PY=.venv\Scripts\python.exe"
"%PY%" -c "import streamlit, sklearn, plotly, reportlab, pdfplumber, openpyxl, xlrd; assert streamlit.__version__=='1.52.2'" >nul 2>&1
if errorlevel 1 (
  "%PY%" -m pip install -r requirements.txt
  if errorlevel 1 goto failed
)
"%PY%" -m streamlit run app.py --server.address localhost --server.port 8517
if errorlevel 1 goto failed
exit /b 0
:failed
echo Check Python 3.13, internet on first launch and port 8517. See START-HERE.md.
pause
exit /b 1
