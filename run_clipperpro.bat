@echo off
echo Memulai ClipperPro Desktop...
echo.

REM Periksa apakah Python tersedia
python --version >nul 2>&1
if errorlevel 1 (
    echo Python tidak ditemukan. Pastikan Python 3.8+ telah terinstal dan ada di PATH.
    pause
    exit /b 1
)

REM Periksa apakah npm tersedia
npm --version >nul 2>&1
if errorlevel 1 (
    echo npm tidak ditemukan. Pastikan Node.js telah terinstal dan ada di PATH.
    pause
    exit /b 1
)

REM Menjalankan backend
echo Menjalankan backend...
start /min cmd /c "cd /d backend && python -m uvicorn app.main:app --host 127.0.0.1 --port 800"

REM Tunggu sebentar agar backend siap
echo Menunggu backend siap...
timeout /t 5 /nobreak >nul

REM Menjalankan frontend
echo Menjalankan frontend...
cd /d frontend
npm start

REM Membersihkan
echo.
echo Aplikasi telah ditutup.
pause
