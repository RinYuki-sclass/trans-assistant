@echo off
chcp 65001 >nul
title Haitang BL Tracker - Dam My Hai Duong Hoan (Full Raw)
cd /d "%~dp0"

echo ========================================================
echo    HAITANG BL TRACKER - DAM MY HAI DUONG HOAN
echo    PC URL: http://localhost:8689
echo    iPhone PWA: mo link IP LAN hien ben duoi tren Safari
echo ========================================================
echo.

start "" "http://localhost:8689"
python scripts/haitang_tracker_server.py --host 0.0.0.0 --port 8689
pause
