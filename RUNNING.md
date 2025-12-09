# Cara Menjalankan Aplikasi ClipperPro Desktop

## Prerequisites

Sebelum menjalankan aplikasi, pastikan Anda telah menginstal:

1. **Python 3.8+**
2. **Node.js 16+**
3. **FFmpeg** - Dapat diinstal dengan skrip `scripts/install_ffmpeg.py`

## Instalasi Dependensi

### Backend (Python)

```bash
cd backend
pip install -r requirements.txt
```

### Frontend (Node.js)

```bash
cd frontend
npm install
```

## Menjalankan Aplikasi dalam Mode Pengembangan

### 1. Jalankan Backend

Buka terminal/command prompt di direktori proyek dan jalankan:

```bash
cd backend
python -m uvicorn app.main:app --reload
```

Backend akan berjalan di `http://127.0.0.1:8000`

### 2. Jalankan Frontend

Buka terminal/command prompt baru di direktori proyek dan jalankan:

```bash
cd frontend
npm start
```

Frontend akan berjalan sebagai aplikasi Electron.

## Membuat Executable

Untuk membuat executable aplikasi, Anda dapat menggunakan skrip build:

```bash
python scripts/build_app.py
```

Skrip ini akan:
1. Membangun backend menjadi executable menggunakan PyInstaller
2. Membangun frontend menggunakan npm
3. Membuat skrip `run_clipperpro.bat` untuk menjalankan aplikasi

Setelah proses selesai, Anda dapat menjalankan aplikasi menggunakan file `run_clipperpro.bat`.

## Alternatif: Jalankan Aplikasi Secara Manual

Jika Anda ingin menjalankan aplikasi secara manual:

1. Buka terminal/command prompt pertama, arahkan ke direktori `backend` dan jalankan:
   ```
   python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
   ```

2. Buka terminal/command prompt kedua, arahkan ke direktori `frontend` dan jalankan:
   ```
   npm start
   ```

Pastikan backend sudah berjalan sebelum menjalankan frontend.

## Catatan Penting

- Pastikan FFmpeg telah terinstal dan tersedia di PATH sistem atau di direktori proyek
- Aplikasi memerlukan koneksi internet untuk mengunduh model AI pertama kali
- Untuk kinerja terbaik, gunakan perangkat dengan GPU yang mendukung CUDA (NVIDIA) atau OpenCL (AMD)