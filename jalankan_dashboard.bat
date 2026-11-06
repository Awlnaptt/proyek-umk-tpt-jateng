@echo off
REM Jalankan dashboard dengan klik dua kali, tanpa mengetik apa pun.
REM
REM Jendela hitam yang muncul ADALAH server-nya, bukan error. Biarkan
REM terbuka selama memakai dashboard; menutupnya mematikan dashboard.

cd /d "%~dp0"

REM Pakai Python di .venv kalau ada, supaya paketnya pasti yang benar.
if exist ".venv\Scripts\python.exe" (
    set PY=.venv\Scripts\python.exe
) else (
    set PY=python
)

%PY% -c "import streamlit" 2>nul
if errorlevel 1 (
    echo.
    echo Streamlit belum terpasang. Jalankan dulu:
    echo     pip install -r requirements.txt
    echo.
    pause
    exit /b 1
)

if not exist "data\processed\panel_umk_tpt.csv" (
    echo.
    echo Panel final belum ada. Jalankan dulu:
    echo     python src/ekstrak.py
    echo     python src/bersihkan.py
    echo     python src/gabung.py
    echo.
    pause
    exit /b 1
)

echo Menyalakan dashboard. Browser akan terbuka sendiri.
echo Tekan Ctrl+C di jendela ini untuk mematikannya.
echo.
%PY% -m streamlit run dashboard/app.py
pause
