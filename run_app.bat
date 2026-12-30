@echo off
set PYTHONPATH=%~dp0backend
"%~dp0backend\.venv\Scripts\streamlit.exe" run "%~dp0streamlit_app.py" --server.port 8501 --server.address 0.0.0.0
pause
