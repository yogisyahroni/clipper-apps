# Panduan Menjalankan Aplikasi ClipperPro dari File Executable

Dokumen ini menjelaskan cara menjalankan aplikasi ClipperPro yang telah dikompilasi menjadi file executable tunggal.

## Prasyarat

Sebelum menjalankan aplikasi, pastikan sistem Anda memenuhi persyaratan berikut:

- Sistem Operasi: Windows 10 atau 11 (64-bit)
- RAM: Minimal 8 GB (disarankan 16 GB untuk kinerja optimal)
- Penyimpanan: Minimal 2 GB ruang kosong
- Kartu grafis: Dukungan CUDA (jika ingin menggunakan GPU untuk pemrosesan AI)

## Menjalankan Aplikasi

### Langkah 1: Lokasi File Executable

File executable utama aplikasi berada di:

```
dist/clipperpro-backend/clipperpro-backend.exe
```

### Langkah 2: Menjalankan Aplikasi

1. Buka Command Prompt atau PowerShell
2. Navigasi ke direktori tempat file executable berada
3. Jalankan perintah berikut:

```cmd
.\clipperpro-backend.exe
```

### Langkah 3: Mengakses Aplikasi

Setelah aplikasi berjalan, Anda dapat mengaksesnya melalui browser di:

```
http://127.0.0.1:8000
```

Jika Anda ingin mengakses API secara langsung, dokumentasi API tersedia di:

```
http://127.0.0.1:8000/docs
```

## Fitur yang Tersedia

- **API Server**: Server API berbasis FastAPI yang menyediakan endpoint untuk berbagai fungsi
- **Deteksi Wajah**: Deteksi dan pelacakan wajah menggunakan MediaPipe (jika tersedia)
- **Transkripsi Otomatis**: Transkripsi audio/video menggunakan model Whisper
- **Reframing Otomatis**: Fitur auto-reframing untuk menyesuaikan video ke berbagai rasio aspek
- **Rendering Video**: Fitur rendering dan editing video
- **Manajemen Proyek**: Pembuatan dan manajemen proyek editing video

## Peringatan dan Catatan Penting

1. **Pertama Kali Menjalankan**:
   - Aplikasi mungkin memerlukan waktu lebih lama saat pertama kali dijalankan karena inisialisasi awal
   - Beberapa model AI mungkin perlu diunduh terlebih dahulu saat permintaan pertama

2. **Masalah Kompatibilitas**:
   - Jika Anda mengalami masalah dengan fitur reframing, kemungkinan MediaPipe tidak didukung di sistem Anda
   - Aplikasi akan tetap berfungsi tetapi dengan fitur yang terbatas

3. **Penggunaan GPU**:
   - Aplikasi akan secara otomatis mendeteksi dan menggunakan GPU jika tersedia
   - Anda dapat mengonfigurasi penggunaan GPU melalui file konfigurasi

4. **Log Aplikasi**:
   - Semua aktivitas aplikasi dicatat dalam file log
   - Lokasi file log akan ditampilkan di konsol saat aplikasi berjalan

## Troubleshooting

### Aplikasi Tidak Bisa Berjalan

1. Pastikan Anda menjalankan file `clipperpro-backend.exe` dan bukan file lain
2. Pastikan sistem Anda memenuhi persyaratan minimum
3. Coba jalankan sebagai administrator

### Error Saat Menjalankan

Jika Anda mengalami error saat menjalankan aplikasi:

1. Buka Command Prompt sebagai administrator
2. Navigasi ke direktori aplikasi
3. Jalankan perintah:
   ```
   .\clipperpro-backend.exe
   ```
4. Perhatikan pesan error yang muncul dan catat untuk ditindaklanjuti

### API Tidak Merespons

1. Pastikan port 8000 tidak digunakan oleh aplikasi lain
2. Nonaktifkan firewall sementara untuk pengujian
3. Pastikan tidak ada aplikasi lain yang berjalan di port 8000

## Menghentikan Aplikasi

Untuk menghentikan aplikasi, tekan `Ctrl+C` di jendela terminal tempat aplikasi dijalankan.

## Versi dan Pembaruan

File executable ini adalah versi mandiri dari ClipperPro yang mencakup semua dependensi yang diperlukan. Untuk mendapatkan versi terbaru, silakan periksa repositori resmi proyek.

## Dukungan

Jika Anda mengalami masalah atau memiliki pertanyaan:

1. Periksa dokumentasi lengkap di repositori proyek
2. Laporkan masalah di bagian Issues repositori
3. Pastikan untuk menyertakan versi aplikasi dan pesan error yang muncul