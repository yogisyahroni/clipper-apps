# ClipperPro Desktop

ClipperPro adalah aplikasi desktop high-performance yang dirancang untuk mengubah konten video berdurasi panjang (podcast, webinar) menjadi klip pendek vertikal (TikTok, Shorts, Reels) secara otomatis.

## Fitur Utama

- **Local-First**: Semua pemrosesan (AI Transcription, Face Detection, Rendering) dilakukan di perangkat pengguna. Tidak ada data yang diunggah ke cloud.
- **Hardware Aware**: Aplikasi mendeteksi dan memanfaatkan spesifikasi hardware (CPU vs GPU) secara maksimal, memberikan kontrol kepada pengguna untuk alokasi sumber daya.
- **Transkripsi Otomatis**: Menggunakan model Whisper untuk menghasilkan subtitle dengan timestamp akurat (level kata) dan deteksi pembicara.
- **Auto-Reframing**: Kamera otomatis "pan & crop" ke wajah pembicara yang sedang aktif berbicara.
- **Rendering Cepat**: Mendukung akselerasi hardware (NVENC, AMF) untuk rendering 5x lebih cepat daripada CPU.

## Arsitektur

### Backend (Python)
- **Framework**: FastAPI
- **Database**: SQLite (Embedded)
- **Media Processing**: FFmpeg dengan dukungan akselerasi hardware
- **AI Models**: OpenAI Whisper (faster-whisper), MediaPipe

### Frontend (Electron + React)
- **Framework**: React dengan TypeScript
- **Komunikasi**: IPC untuk komunikasi ringan antara Electron dan Python backend

## Instalasi

### Prerequisites
- Python 3.8+
- Node.js 16+
- FFmpeg
- NVIDIA GPU (opsional, untuk akselerasi hardware)

### Backend

```bash
cd backend
pip install -r requirements.txt
```

### Frontend

```bash
cd frontend
npm install
```

## Penggunaan

1. Jalankan backend:
```bash
cd backend
python -m uvicorn app.main:app --reload
```

2. Jalankan frontend:
```bash
cd frontend
npm start
```

## Struktur Proyek

```
clipperpro/
├── backend/                 # Backend Python FastAPI
│   ├── app/
│   │   ├── main.py          # Aplikasi utama FastAPI
│   │   ├── api/             # Endpoint API
│   │   ├── models/          # Model Pydantic
│   │   ├── schemas/         # Skema database
│   │   ├── database/        # Konfigurasi database
│   │   ├── core/            # Konfigurasi inti
│   │   ├── utils/           # Fungsi utilitas
│   │   └── workers/         # Worker untuk tugas antrian
│   ├── requirements.txt
│   └── pyproject.toml
├── frontend/                # Frontend Electron + React
│   ├── public/
│   ├── src/
│   ├── package.json
│   └── webpack.config.js
├── uploads/                 # Direktori upload file media
├── renders/                 # Direktori output rendering
└── README.md
```

## Modul Utama

1. **Hardware Intelligence**: Deteksi dan monitoring spesifikasi hardware
2. **Media Ingestion**: Upload, proxy workflow, dan ekstraksi audio
3. **AI Processing**: Transkripsi otomatis dan deteksi pembicara
4. **Auto-Reframing**: Deteksi wajah dan framing otomatis
5. **Editing**: Customisasi subtitle dan preset
6. **Export & Rendering**: Batch rendering dengan preset platform

## Kontribusi

Silakan buat pull request untuk kontribusi pada proyek ini. Untuk perubahan besar, buat issue terlebih dahulu untuk membicarakan perubahan yang ingin dilakukan.

## Lisensi

Proyek ini dilisensikan di bawah lisensi MIT - lihat file [LICENSE](LICENSE) untuk detailnya.