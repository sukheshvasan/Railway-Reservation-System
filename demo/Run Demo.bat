@echo off
set PORT=3000
title Railway Reservation Demo
echo Starting standalone demo on http://localhost:3000...
start /B node server.js
echo Waiting for server to start...
timeout /t 3 >nul
start http://localhost:3000
echo.
echo The demo is now running in your browser.
echo KEEP THIS WINDOW OPEN while using the demo.
echo Close this window when you are finished to stop the server.
pause
