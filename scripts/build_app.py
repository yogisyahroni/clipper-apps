#!/usr/bin/env python3
"""
Skrip untuk membuat executable aplikasi ClipperPro Desktop
"""
import os
import sys
import subprocess
import shutil
from pathlib import Path


def install_pyinstaller():
    """Menginstal PyInstaller jika belum terinstal"""
    try:
        import PyInstaller
        print("PyInstaller sudah terinstal")
    except ImportError:
        print("Menginstal PyInstaller...")
        subprocess.run([sys.executable, "-m", "pip", "install", "pyinstaller"], check=True)


def build_backend():
    """Membangun executable untuk backend Python"""
    print("Membangun executable backend...")
    
    # Cek apakah Python tersedia
    try:
        subprocess.run([sys.executable, "--version"], check=True, stdout=subprocess.DEVNULL)
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("Python tidak ditemukan. Pastikan Python 3.8+ telah terinstal.")
        return False
    
    # Cek apakah pip tersedia
    try:
        subprocess.run([sys.executable, "-m", "pip", "--version"], check=True, stdout=subprocess.DEVNULL)
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("pip tidak ditemukan. Pastikan pip telah terinstal.")
        return False
    
    # Direktori backend
    backend_dir = Path("backend")
    
    # File utama backend
    main_script = backend_dir / "app" / "main.py"
    
    if not main_script.exists():
        print(f"File {main_script} tidak ditemukan!")
        return False
    
    # Direktori dist untuk output
    dist_dir = Path("dist")
    backend_dist = dist_dir / "backend"
    
    # Hapus direktori lama jika ada
    if backend_dist.exists():
        shutil.rmtree(backend_dist)
    
    # Buat perintah PyInstaller
    cmd = [
        "pyinstaller",
        "--name=clipperpro-backend",
        "--onedir",
        "--hidden-import=sqlalchemy.sql.default_comparator",
        "--collect-all=faster_whisper",
        "--collect-all=mediapipe",
        f"--distpath={dist_dir}",
        str(main_script)
    ]
    
    try:
        subprocess.run(cmd, check=True, cwd=backend_dir.parent)
        print("Backend executable berhasil dibuat")
        return True
    except subprocess.CalledProcessError as e:
        print(f"Gagal membuat backend executable: {e}")
        return False


def build_frontend():
    """Membangun aplikasi Electron"""
    print("Membangun aplikasi Electron...")
    
    frontend_dir = Path("frontend")
    
    if not (frontend_dir / "package.json").exists():
        print(f"File package.json tidak ditemukan di {frontend_dir}!")
        return False
    
    # Cek apakah npm tersedia
    try:
        subprocess.run(["npm", "--version"], check=True, stdout=subprocess.DEVNULL)
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("npm tidak ditemukan. Pastikan Node.js telah terinstal dan ada di PATH.")
        print("Silakan instal Node.js dari https://nodejs.org/")
        return False
    
    try:
        # Install dependensi
        print("Menginstal dependensi frontend...")
        subprocess.run(["npm", "install"], check=True, cwd=frontend_dir)
        
        # Build aplikasi
        print("Membangun aplikasi frontend...")
        subprocess.run(["npm", "run", "build"], check=True, cwd=frontend_dir)
        
        print("Frontend berhasil dibangun")
        return True
    except subprocess.CalledProcessError as e:
        print(f"Gagal membangun frontend: {e}")
        return False


def create_installer():
    """Membuat installer untuk aplikasi"""
    print("Membuat installer aplikasi...")
    
    # Untuk sementara, kita hanya akan membuat skrip untuk menjalankan kedua bagian
    installer_script = """@echo off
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
"""
    
    with open("run_clipperpro.bat", "w") as f:
        f.write(installer_script)
    
    print("File run_clipperpro.bat telah dibuat untuk menjalankan aplikasi")
    return True


def main():
    """Fungsi utama untuk membuat executable"""
    print("Mulai pembuatan executable ClipperPro Desktop")
    
    # Pastikan direktori kerja benar
    project_root = Path(__file__).parent.parent
    os.chdir(project_root)
    
    # Install PyInstaller
    install_pyinstaller()
    
    # Build backend
    backend_success = build_backend()
    
    # Build frontend
    frontend_success = build_frontend()
    
    # Buat skrip untuk menjalankan aplikasi
    installer_success = create_installer()
    
    print("\nRingkasan pembuatan aplikasi:")
    print(f"Backend executable: {'Berhasil' if backend_success else 'Gagal'}")
    print(f"Frontend build: {'Berhasil' if frontend_success else 'Gagal'}")
    print(f"Run script: {'Berhasil' if installer_success else 'Gagal'}")
    
    if backend_success and frontend_success:
        print("\nAplikasi berhasil dibangun!")
        print("Untuk menjalankan aplikasi, eksekusi file run_clipperpro.bat")
        print("Pastikan FFmpeg telah terinstal di sistem Anda")
    else:
        print("\nTerjadi kesalahan saat membuat aplikasi.")
        print("Silakan periksa pesan kesalahan di atas.")
        sys.exit(1)


if __name__ == "__main__":
    main()