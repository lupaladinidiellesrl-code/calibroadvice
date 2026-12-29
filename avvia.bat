@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Prima installazione: serve qualche minuto...
  py -3 -m venv .venv || python -m venv .venv
  if errorlevel 1 goto errore
)
".venv\Scripts\python.exe" -m pip install -q --disable-pip-version-check -r requirements.txt
if errorlevel 1 goto errore
".venv\Scripts\python.exe" -m streamlit run app_giornata.py
goto fine
:errore
echo.
echo Installazione non riuscita. Controlla di avere Python 3.12 e la connessione a Internet.
:fine
pause
