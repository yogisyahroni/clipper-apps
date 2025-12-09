#!/usr/bin/env python3
"""
Skrip untuk mengemas aplikasi ClipperPro Desktop menjadi satu file executable
"""
import os
import sys
import subprocess
import shutil
from pathlib import Path
import tempfile
import PyInstaller.__main__


def install_pyinstaller():
    """Menginstal PyInstaller jika belum terinstal"""
    try:
        import PyInstaller
        print("PyInstaller sudah terinstal")
    except ImportError:
        print("Menginstal PyInstaller...")
        subprocess.run([sys.executable, "-m", "pip", "install", "pyinstaller"], check=True)


def create_embedded_backend():
    """Membuat versi embedded dari backend yang bisa diintegrasikan ke Electron"""
    print("Membuat versi embedded dari backend...")
    
    # Membuat file Python yang akan diintegrasikan ke dalam executable Electron
    embedded_script = '''import sys
import os
import subprocess
import threading
import time
import logging
from pathlib import Path

# Tambahkan path untuk modul backend
backend_dir = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_dir))

def start_backend():
    """Fungsi untuk memulai backend FastAPI"""
    try:
        # Ganti dengan import modul backend yang sebenarnya
        from app.main import app
        import uvicorn
        
        # Konfigurasi logging
        logging.basicConfig(level=logging.INFO)
        
        # Jalankan server
        uvicorn.run(app, host="127.0.0.1", port=8000)
    except Exception as e:
        print(f"Error starting backend: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    start_backend()
'''
    
    # Simpan skrip embedded ke file
    with open("backend_embedded.py", "w") as f:
        f.write(embedded_script)
    
    print("Skrip embedded backend telah dibuat")
    return "backend_embedded.py"


def build_backend_embedded(backend_script):
    """Membangun backend embedded sebagai executable"""
    print("Membangun backend embedded...")
    
    # Direktori sementara untuk build
    temp_dir = Path("temp_build")
    temp_dir.mkdir(exist_ok=True)
    
    # Jalankan PyInstaller untuk backend embedded
    try:
        PyInstaller.__main__.run([
            backend_script,
            '--name=clipperpro_backend',
            '--onefile',
            '--distpath', str(temp_dir),
            '--specpath', str(temp_dir / 'spec'),
            '--workpath', str(temp_dir / 'build'),
            '--clean',
            '--noconfirm',
            '--hidden-import=sqlalchemy.sql.default_comparator',
            '--hidden-import=fastapi',
            '--hidden-import=uvicorn',
            '--hidden-import=app.main',
            '--hidden-import=app.api.v1.routes.hardware',
            '--hidden-import=app.api.v1.routes.media',
            '--hidden-import=app.api.v1.routes.ai',
            '--hidden-import=app.api.v1.routes.rendering',
            '--hidden-import=app.api.v1.routes.projects',
            '--hidden-import=app.api.v1.routes.hardware_config',
            '--hidden-import=app.api.v1.routes.reframing',
            '--hidden-import=app.api.v1.routes.editing',
            '--collect-all=faster_whisper',
            '--collect-all=mediapipe'
        ])
        
        backend_exe = temp_dir / "clipperpro_backend.exe"
        if backend_exe.exists():
            print("Backend embedded berhasil dibangun")
            return backend_exe
        else:
            print("Gagal menemukan executable backend")
            return None
    except Exception as e:
        print(f"Error saat membangun backend embedded: {e}")
        return None


def create_electron_app_with_backend():
    """Membuat aplikasi Electron yang menyertakan dan menjalankan backend"""
    print("Membuat aplikasi Electron dengan backend terintegrasi...")
    
    # Update file main.js untuk menjalankan backend sebelum frontend
    main_js_content = '''const { app, BrowserWindow, ipcMain } = require('electron');
const path = require('path');
const { spawn, exec } = require('child_process');
const fs = require('fs');

let mainWindow;
let backendProcess;

// Function to start the Python backend
function startPythonBackend() {
    // Path to the embedded backend executable
    const backendExe = path.join(process.resourcesPath, 'clipperpro_backend.exe');
    
    // Check if the executable exists in resources
    if (fs.existsSync(backendExe)) {
        // Run the backend executable
        backendProcess = spawn(backendExe, [], {
            cwd: path.dirname(backendExe),
            env: {
                ...process.env,
                PYTHONPATH: path.dirname(backendExe)
            }
        });

        backendProcess.stdout.on('data', (data) => {
            console.log(`Python backend: ${data}`);
        });

        backendProcess.stderr.on('data', (data) => {
            console.error(`Python backend error: ${data}`);
        });

        backendProcess.on('close', (code) => {
            console.log(`Python backend process exited with code ${code}`);
        });
    } else {
        // Fallback: try to run as Python script if executable is not found
        console.log('Embedded backend executable not found, trying Python script...');
        const backendPath = path.join(__dirname, 'backend', 'app', 'main.py');
        
        if (fs.existsSync(backendPath)) {
            backendProcess = spawn('python', [backendPath], {
                cwd: path.join(__dirname, 'backend'),
                env: {
                    ...process.env,
                    PYTHONPATH: path.join(__dirname, 'backend')
                }
            });

            backendProcess.stdout.on('data', (data) => {
                console.log(`Python backend: ${data}`);
            });

            backendProcess.stderr.on('data', (data) => {
                console.error(`Python backend error: ${data}`);
            });

            backendProcess.on('close', (code) => {
                console.log(`Python backend process exited with code ${code}`);
            });
        } else {
            console.error('Backend script not found!');
        }
    }
}

// Function to create the main window
function createWindow() {
    mainWindow = new BrowserWindow({
        width: 1400,
        height: 900,
        minWidth: 1024,
        minHeight: 768,
        webPreferences: {
            nodeIntegration: false,
            contextIsolation: true,
            preload: path.join(__dirname, 'preload.js')
        },
        icon: path.join(__dirname, 'assets', 'icon.png') // Optional: icon for the app
    });

    // Load the React app
    if (process.env.NODE_ENV === 'development') {
        mainWindow.loadURL('http://localhost:3000');
        mainWindow.webContents.openDevTools();
    } else {
        mainWindow.loadFile(path.join(__dirname, 'build', 'index.html'));
    }
}

// Handle app startup
app.whenReady().then(() => {
    // Start the Python backend
    startPythonBackend();
    
    // Create the main window after a brief delay to allow backend to start
    setTimeout(() => {
        createWindow();
    }, 2000); // Wait 2 seconds for backend to start

    app.on('activate', function () {
        if (BrowserWindow.getAllWindows().length === 0) createWindow();
    });
});

// Handle app closing
app.on('window-all-closed', function () {
    // Kill the Python process when the app closes
    if (backendProcess) {
        backendProcess.kill();
    }
    
    if (process.platform !== 'darwin') app.quit();
});

// IPC handlers for communication with the frontend
ipcMain.handle('get-system-telemetry', async () => {
    // This would make an API call to the Python backend
    const response = await fetch('http://127.0.0.1:8000/api/v1/telemetry');
    return response.json();
});

ipcMain.handle('get-available-devices', async () => {
    const response = await fetch('http://127.0.0.1:8000/api/v1/devices');
    return response.json();
});

// Additional IPC handlers can be added here as needed
'''

    # Simpan file main.js yang diperbarui
    frontend_dir = Path("frontend")
    main_js_path = frontend_dir / "public" / "main.js"
    
    # Backup file aslinya
    if main_js_path.exists():
        shutil.copy2(main_js_path, main_js_path.with_suffix('.js.backup'))
    
    # Simpan versi baru
    with open(main_js_path, 'w') as f:
        f.write(main_js_content)
    
    print("File main.js telah diperbarui untuk menjalankan backend terintegrasi")
    return main_js_path


def build_electron_app():
    """Membangun aplikasi Electron menjadi executable"""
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
        
        # Install electron-builder untuk membuat installer
        print("Menginstal electron-builder...")
        subprocess.run(["npm", "install", "electron-builder", "--save-dev"], check=True, cwd=frontend_dir)
        
        # Update package.json untuk menambahkan build script
        import json
        package_json_path = frontend_dir / "package.json"
        with open(package_json_path, 'r') as f:
            package_data = json.load(f)
        
        # Tambahkan skrip build jika belum ada
        if "build:app" not in package_data.get("scripts", {}):
            package_data.setdefault("scripts", {})
            package_data["scripts"]["build:app"] = "electron-builder --win --x64"
        
        with open(package_json_path, 'w') as f:
            json.dump(package_data, f, indent=2)
        
        print("Frontend berhasil dibangun")
        return True
    except subprocess.CalledProcessError as e:
        print(f"Gagal membangun frontend: {e}")
        return False


def main():
    """Fungsi utama untuk mengemas aplikasi menjadi satu executable"""
    print("Mulai pengemasan ClipperPro Desktop menjadi satu aplikasi executable")
    
    # Pastikan direktori kerja benar
    project_root = Path(__file__).parent.parent
    os.chdir(project_root)
    
    # Install PyInstaller
    install_pyinstaller()
    
    # Buat skrip embedded backend
    backend_script = create_embedded_backend()
    
    # Bangun backend embedded
    backend_exe = build_backend_embedded(backend_script)
    
    if backend_exe:
        print(f"Backend executable berhasil dibuat: {backend_exe}")
        
        # Update file main.js untuk menjalankan backend terintegrasi
        create_electron_app_with_backend()
        
        # Bangun aplikasi Electron
        frontend_success = build_electron_app()
        
        if frontend_success:
            print("\nAplikasi ClipperPro Desktop telah siap untuk dikemas!")
            print("Langkah selanjutnya:")
            print("1. Jalankan 'npm run build:app' di direktori frontend untuk membuat installer")
            print("2. Atau gunakan 'electron-builder' secara manual untuk membuat executable")
            print("\nCatatan: Proses ini akan membuat satu installer yang menyertakan")
            print("baik backend Python maupun frontend Electron dalam satu aplikasi.")
        else:
            print("\nGagal membangun aplikasi Electron.")
            print("Pastikan semua dependensi Node.js terpenuhi.")
    else:
        print("\nGagal membangun backend embedded.")
        print("Proses pengemasan aplikasi tidak dapat dilanjutkan.")


if __name__ == "__main__":
    main()