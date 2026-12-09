@echo off
cd /d "%~dp0"

echo Iniciando servidor Flask...
start "Servidor - Sistema de Asistencia" cmd /k python app.py

timeout /t 4 /nobreak >nul

echo Abriendo interfaz web...
start "" "http://127.0.0.1:5000/admin/estudiantes"

echo Iniciando lector de QR...
start "Lector de QR" cmd /k python leer_qr.py

exit