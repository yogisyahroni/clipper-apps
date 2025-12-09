Product Requirements Document (PRD): ClipperPro Desktop
Version: 1.0 Status: Draft - Engineering Review Type: Desktop Application (Local-First)

1. Executive Summary
ClipperPro adalah aplikasi desktop high-performance yang dirancang untuk mengubah konten video berdurasi panjang (podcast, webinar) menjadi klip pendek vertikal (TikTok, Shorts, Reels) secara otomatis.

Core Philosophy:

Local-First: Semua pemrosesan (AI Transcription, Face Detection, Rendering) dilakukan di perangkat pengguna. Tidak ada data yang diunggah ke cloud.

Hardware Aware: Aplikasi mendeteksi dan memanfaatkan spesifikasi hardware (CPU vs GPU) secara maksimal, memberikan kontrol kepada pengguna untuk alokasi sumber daya.

2. Technical Stack & Architecture
A. Core Components
Frontend (UI/UX): Electron + React (TypeScript). Menggunakan IPC untuk komunikasi ringan.

Backend (Engine): Python (FastAPI/Uvicorn running as sidecar).

Alasan: Ekosistem AI (PyTorch/Whisper) dan manipulasi hardware (pynvml) terbaik ada di Python.

Database: SQLite (Embedded).

Media Processing: FFmpeg (Custom build dengan dukungan akselerasi hardware: NVENC, AMF, VideoToolbox).

AI Models:

Transcription: OpenAI Whisper (implementasi faster-whisper atau CTranslate2 untuk efisiensi).

Face Detection: MediaPipe atau YOLOv8 (untuk auto-reframing 9:16).

B. Hardware Management
Aplikasi wajib menggunakan library native OS untuk telemetri:

NVIDIA: pynvml (NVIDIA Management Library).

AMD/Intel/Mac: psutil (CPU) dan library spesifik vendor lainnya jika tersedia.

3. Comprehensive Feature List
Module 1: Hardware Intelligence (Fitur Kunci)
Resource Scanner: Saat startup, memindai semua CPU (Logical/Physical cores) dan GPU yang tersedia.

Resource Dashboard: Menampilkan metrik real-time:

CPU: Nama Model, Core Usage (per core), Temperature.

GPU: Nama Model, VRAM Total/Used, Core Load, Temperature, CUDA Compute Capability.

Task Allocator: User dapat memilih perangkat mana yang menangani tugas spesifik:

Selector: "Gunakan [RTX 3060] untuk AI Inference" dan "Gunakan [Intel i7] untuk UI".

Module 2: Media Ingestion & Management
Proxy Workflow: Otomatis membuat file proxy (720p, bitrate rendah) untuk video 4K agar editing di timeline lancar.

Audio Extraction: Memisahkan track audio secara otomatis untuk diproses AI.

Format Support: MP4, MOV, MKV, MP3, WAV.

Module 3: AI Processing Suite
Auto-Transcription (Subtitles):

Generate subtitle dengan timestamp akurat (level kata).

Deteksi pembicara (Speaker Diarization: Speaker A vs Speaker B).

Smart Split (Podcast Split):

Silence Detection: Memotong bagian hening/dead-air.

Topic Segmentation: (Advanced) Menggunakan NLP untuk mendeteksi perpindahan topik pembicaraan dan memisahkan klip berdasarkan konteks.

Auto-Reframing (9:16 Logic):

Active Speaker Detection: Kamera otomatis "pan & crop" ke wajah pembicara yang sedang aktif berbicara.

Split View Layout: Jika dua orang berbicara bersamaan, buat layout atas-bawah.

Module 4: Editing & Customization
Karaoke Style Subtitles: Highlight kata yang sedang diucapkan saat itu (animasi warna).

Caption Styling: Preset font, warna, stroke, shadow, dan background box.

Trimming Tool: Waveform visualizer untuk memotong audio/video secara presisi.

Module 5: Export & Rendering
Batch Rendering: Render 10 klip sekaligus dalam antrean.

Hardware Encoding: Memaksa penggunaan NVENC (NVIDIA) atau AMF (AMD) untuk rendering 5x lebih cepat daripada CPU.

Preset Export: TikTok (1080x1920), Youtube Shorts (1080x1920), IG Feed (1080x1080).

4. Entity Relationship Diagram (ERD)
Database SQLite digunakan untuk menyimpan metadata proyek, hasil transkripsi, dan konfigurasi hardware agar state aplikasi persisten.

Cuplikan kode

erDiagram
    %% Core Project Structure
    PROJECT {
        int id PK
        string name
        datetime created_at
        datetime updated_at
        string status "DRAFT, RENDERED"
    }

    SOURCE_MEDIA {
        int id PK
        int project_id FK
        string file_path "Path absolut file asli"
        string proxy_path "Path file proxy cache"
        string file_hash "MD5/SHA256 untuk integritas"
        json metadata "Codec, Duration, FPS, Resolution"
    }

    %% AI & Processing Data
    TRANSCRIPT_DATA {
        int id PK
        int source_media_id FK
        string language
        string model_used "Whisper-Large-v3"
        json content "Structure: [{start, end, text, speaker, word_confidence}]"
    }

    CLIP {
        int id PK
        int project_id FK
        string title
        float start_time
        float end_time
        string aspect_ratio "9:16"
        string layout_mode "FACE_TRACKING, CENTER_CROP, SPLIT_SCREEN"
        int render_status "0=Pending, 1=Rendering, 2=Done"
    }

    SUBTITLE_SETTINGS {
        int id PK
        int clip_id FK
        string font_family
        int font_size
        string primary_color
        string highlight_color
        boolean is_uppercase
        int max_chars_per_line
    }

    %% Hardware Configuration Persistence
    HARDWARE_CONFIG {
        int id PK
        string config_name
        string ai_device_id "GPU UUID or CPU"
        string render_device_id "GPU UUID or CPU"
        int max_parallel_workers
        float vram_limit_gb
    }

    %% Relationships
    PROJECT ||--|{ SOURCE_MEDIA : contains
    SOURCE_MEDIA ||--|| TRANSCRIPT_DATA : generates
    PROJECT ||--|{ CLIP : produces
    CLIP ||--|| SUBTITLE_SETTINGS : has
    PROJECT }|..|| HARDWARE_CONFIG : uses_profile
5. Hardware Data Structures (API Spec)
Untuk fitur monitoring, Backend (Python) akan mengirimkan JSON dengan struktur berikut ke Frontend (Electron) setiap 1-2 detik.

Endpoint: GET /api/system/telemetry

JSON

{
  "timestamp": 1702105500,
  "cpu": {
    "model": "Intel Core i9-13900K",
    "total_usage_percent": 15.4,
    "cores": [12, 10, 5, 80, ...], // Usage per core
    "temperature_c": 45.0
  },
  "gpus": [
    {
      "index": 0,
      "name": "NVIDIA GeForce RTX 4090",
      "uuid": "GPU-8e2...",
      "load_percent": 85.2,
      "memory": {
        "total_mb": 24576,
        "used_mb": 12040,
        "free_mb": 12536
      },
      "temperature_c": 62,
      "fan_speed_percent": 40,
      "process_active": true // Sedang dipakai render/AI?
    },
    {
      "index": 1,
      "name": "Intel UHD Graphics 770",
      "uuid": "GPU-Integrated...",
      "load_percent": 5.0,
      // ...
    }
  ],
  "ram": {
    "total_gb": 64.0,
    "available_gb": 32.5
  }
}
6. Security & Performance Guidelines (Engineering Notes)
A. Performance Bottlenecks
VRAM Overflow: Model Whisper Large v3 membutuhkan ~10GB VRAM.

Solusi: Implementasikan fallback logic. Jika VRAM GPU < 8GB, otomatis gunakan model Medium atau alihkan ke CPU (Quantized int8).

Concurrency: Jangan jalankan Transkripsi dan Rendering secara bersamaan pada satu GPU. Gunakan Job Queue (Antrean).

B. Deployment Strategy
Gunakan PyInstaller untuk membungkus engine Python menjadi single executable agar user tidak perlu instal Python/Dependencies manual.

Bundle FFmpeg static binary di dalam installer aplikasi.

C. File Handling
Gunakan hashing pada file video. Jika user memindahkan file asli, aplikasi harus mendeteksi missing file dan meminta relink, bukan crash.