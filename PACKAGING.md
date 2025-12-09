# Panduan Pengemasan Aplikasi ClipperPro Desktop

Dokumen ini menjelaskan cara mengemas aplikasi ClipperPro Desktop menjadi satu file executable (.exe) yang menyatukan baik backend maupun frontend.

## Prerequisites

Sebelum memulai proses pengemasan, pastikan Anda telah menginstal:

1. **Python 3.8+**
2. **Node.js 16+**
3. **FFmpeg**
4. **Git** (untuk beberapa dependensi npm)

## Proses Pengemasan

### 1. Persiapan Backend

Backend Python akan dikemas menjadi satu file executable menggunakan PyInstaller dan akan diintegrasikan ke dalam aplikasi Electron.

### 2. Integrasi Backend ke Electron

Aplikasi Electron akan dimodifikasi untuk:
- Menyertakan executable backend sebagai bagian dari aplikasi
- Menjalankan backend secara otomatis saat aplikasi dimulai
- Menghubungkan frontend dengan backend melalui API

### 3. Jalankan Skrip Pengemasan

Jalankan skrip pengemasan:

```bash
python scripts/package_app.py
```

Skrip ini akan:
1. Membangun backend menjadi executable terpisah
2. Memperbarui file main.js untuk menjalankan backend terintegrasi
3. Membangun aplikasi Electron

### 4. Membuat Installer

Setelah proses build Electron selesai, jalankan:

```bash
cd frontend
npm run build:app
```

Atau secara manual:

```bash
npx electron-builder --win --x64
```

## Struktur Hasil Pengemasan

Setelah proses selesai, Anda akan mendapatkan:

1. **Backend Executable**: `clipperpro_backend.exe` (dibuat sementara untuk proses build)
2. **Aplikasi Electron**: Dibangun dari file-file di direktori `frontend`
3. **Installer**: File `.exe` installer di direktori `frontend/dist` yang menyatukan semua komponen

## File Hasil

File installer akhir akan berada di:
- `frontend/dist/ClipperPro Desktop Setup x.x.x.exe`

## Catatan Penting

- Proses pengemasan membutuhkan ruang disk yang cukup besar (minimal 2GB)
- Ukuran installer akhir bisa mencapai 200MB-500MB tergantung pada dependensi
- Pastikan semua dependensi Python dan Node.js telah terinstal sebelum memulai proses
- Proses build bisa memakan waktu 10-30 menit tergantung spesifikasi komputer

## Troubleshooting

### Jika muncul error "npm tidak ditemukan"

Pastikan Node.js telah terinstal dan PATH sistem telah diperbarui:
1. Unduh dan instal Node.js dari https://nodejs.org/
2. Restart terminal/command prompt
3. Verifikasi instalasi dengan `npm --version`

### Jika muncul error PyInstaller

Pastikan PyInstaller terinstal:
```bash
pip install pyinstaller
```

### Jika ukuran file terlalu besar

Anda bisa mengoptimalkan ukuran dengan:
1. Menggunakan opsi `--exclude-module` untuk menghapus modul yang tidak diperlukan
2. Menggunakan teknik tree-shaking untuk mengurangi ukuran dependensi frontend