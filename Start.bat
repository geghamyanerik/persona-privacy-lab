@echo off
setlocal
cd /d "%~dp0"

where uv >nul 2>nul
if errorlevel 1 (
  echo uv is not installed.
  echo Install it from https://docs.astral.sh/uv/getting-started/installation/
  pause
  exit /b 1
)

echo Preparing Python 3.12 and project dependencies...
uv python install 3.12
if errorlevel 1 goto :error

uv sync --python 3.12
if errorlevel 1 goto :error

echo.
echo Persona Privacy Research Lab is starting.
echo Open http://127.0.0.1:8000 in your browser.
echo Press Ctrl+C in this window to stop the server.
echo.
uv run uvicorn main:app --reload
exit /b 0

:error
echo.
echo Setup failed. Copy the error from this window and send it for debugging.
pause
exit /b 1

