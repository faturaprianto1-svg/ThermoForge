@echo off
title ThermoForge - Metallurgy & Thermodynamics Workstation
echo ============================================================
echo   THERMOFORGE WORKSTATION (Blast Furnace Studio + NIST-JANAF)
echo ============================================================
echo.
echo Menjalankan server Streamlit di WSL Ubuntu-24.04...
echo Browser akan otomatis terbuka di http://localhost:8501
echo Biarkan jendela ini terbuka selama aplikasi digunakan (Ctrl+C untuk berhenti).
echo.
start "" /b cmd /c "timeout /t 3 /nobreak >nul & start http://localhost:8501"
wsl.exe -d Ubuntu-24.04 -e bash -lc "cd ~/projects/ThermoForge && ./start_thermoforge.sh"
pause
