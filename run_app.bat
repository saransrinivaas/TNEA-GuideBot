@echo off
echo Setting up virtual environment...
if not exist .venv (
    python -m venv .venv
)
echo Installing dependencies...
.venv\Scripts\python.exe -m pip install -r requirements.txt
echo Starting TNEA GuideBot...
.venv\Scripts\python.exe -m streamlit run app.py
pause
