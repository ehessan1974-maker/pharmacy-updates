@echo off
chcp 65001 >nul
title Apotheca Access Bridge v123
cd /d "%~dp0"
setlocal EnableDelayedExpansion

echo ==========================================================
echo    Apotheca Access Bridge v123  (MDB_be.accdb - no conversion)
echo ==========================================================
echo.

rem ---- [1/4] Python ----
echo [1/4] Checking Python ...
set "PYCMD="
python --version >nul 2>&1 && set "PYCMD=python"
if not defined PYCMD (
    py --version >nul 2>&1 && set "PYCMD=py"
)
if not defined PYCMD (
    echo     [X] Python not found. Install it from https://www.python.org/downloads/
    echo         IMPORTANT: tick "Add python.exe to PATH" during setup, then run this again.
    echo.
    pause
    exit /b 1
)
echo     Python OK: %PYCMD%

rem ---- [2/4] pyodbc ----
echo [2/4] Checking libraries - pyodbc ...
%PYCMD% -c "import pyodbc" >nul 2>&1
if errorlevel 1 (
    echo     Installing pyodbc - one time only ...
    %PYCMD% -m pip install pyodbc --quiet
    %PYCMD% -c "import pyodbc" >nul 2>&1
    if errorlevel 1 (
        echo     [X] pyodbc could not be installed. Run:  %PYCMD% -m pip install pyodbc
        echo.
        pause
        exit /b 1
    )
    echo     pyodbc installed.
) else (
    echo     Libraries OK.
)

rem ---- [3/4] cloudflared (optional) ----
echo [3/4] Checking cloudflared ...
if exist "cloudflared.exe" (
    taskkill /f /im cloudflared.exe >nul 2>&1
    if exist "cf_tunnel.log" del /f /q "cf_tunnel.log" >nul 2>&1
    echo     cloudflared found - starting tunnel in the background ...
    start "" /min cmd /c "cloudflared.exe tunnel --url http://127.0.0.1:8765 > cf_tunnel.log 2>&1"
    echo     Waiting 10 seconds for the link ...
    timeout /t 10 /nobreak >nul
    set "CF_URL="
    for /f "tokens=*" %%A in ('powershell -NoProfile -Command "if (Test-Path 'cf_tunnel.log') { (Select-String -Path 'cf_tunnel.log' -Pattern 'https://[a-zA-Z0-9-]+\.trycloudflare\.com' -AllMatches).Matches.Value | Select-Object -First 1 }"') do (
        set "CF_URL=%%A"
    )
    if defined CF_URL (
        echo     Link: !CF_URL!
        <nul set /p="!CF_URL!" | clip
        echo     The link above was copied to the clipboard cleanly.
    ) else (
        echo     [!] Link not ready yet. Check cf_tunnel.log after a few seconds.
    )
    echo     (Tunnel assumes the default port 8765.)
) else (
    echo     Local mode only - no cloudflared.exe next to this file.
)

rem ---- [4/4] server ----
echo [4/4] Starting server ...
echo.
echo    KEEP THIS WINDOW OPEN while you work.
echo    The bridge address is http://127.0.0.1:8765
echo    To stop: close this window.
echo.
if not exist "bridge.py" (
    echo     [X] bridge.py not found in this folder.
    echo         Copy bridge.py from the package next to this .bat and run again.
    echo.
    taskkill /f /im cloudflared.exe >nul 2>&1
    pause
    exit /b 1
)
%PYCMD% bridge.py
taskkill /f /im cloudflared.exe >nul 2>&1
echo.
echo ============================================
echo    The server stopped. Take a photo of this window and send it.
echo ============================================
pause
