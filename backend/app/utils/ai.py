import os
import logging
from typing import Dict, Any, List, Optional
from faster_whisper import WhisperModel
import torch
from ..core.config import settings

logger = logging.getLogger(__name__)


class AITranscriber:
    """Kelas untuk melakukan transkripsi otomatis menggunakan model Whisper"""
    
    def __init__(self):
        self.model = None
        self.model_size = settings.WHISPER_MODEL_SIZE
        self.device = settings.WHISPER_DEVICE
        self._initialize_model()
    
    def _initialize_model(self):
        """Menginisialisasi model Whisper berdasarkan konfigurasi dan ketersediaan hardware"""
        try:
            # Deteksi perangkat yang tersedia
            if self.device == "auto":
                if torch.cuda.is_available():
                    self.device = "cuda"
                    compute_type = "float16"  # Gunakan float16 untuk GPU
                else:
                    self.device = "cpu"
                    compute_type = "int8"  # Gunakan quantization untuk CPU
            else:
                compute_type = "float16" if self.device == "cuda" else "int8"
            
            # Sesuaikan ukuran model berdasarkan ketersediaan VRAM
            if self.device == "cuda":
                try:
                    gpu_memory = torch.cuda.get_device_properties(0).total_memory / (1024**3)  # GB
                    if gpu_memory < 8:
                        if self.model_size in ["large", "large-v1", "large-v2", "large-v3"]:
                            logger.info(f"VRAM terbatas ({gpu_memory:.1f}GB), menggunakan model medium")
                            self.model_size = "medium"
                            compute_type = "int8"
                except Exception as e:
                    logger.warning(f"Tidak dapat mendeteksi VRAM: {e}")
            
            # Inisialisasi model
            self.model = WhisperModel(
                self.model_size,
                device=self.device,
                compute_type=compute_type,
                # download_root=os.path.join(os.getcwd(), "models")  # Direktori download model
            )
            
            logger.info(f"Model Whisper diinisialisasi: {self.model_size}, device={self.device}, compute_type={compute_type}")
        except Exception as e:
            logger.error(f"Error saat menginisialisasi model Whisper: {e}")
            raise
    
    def transcribe_audio(self, audio_path: str, language: Optional[str] = None) -> Dict[str, Any]:
        """Melakukan transkripsi audio dengan model Whisper"""
        if not self.model:
            raise RuntimeError("Model Whisper belum diinisialisasi")
        
        try:
            # Jalankan transkripsi
            segments, info = self.model.transcribe(
                audio_path,
                language=language,
                word_timestamps=True  # Aktifkan timestamps per kata
            )
            
            # Konversi hasil ke format yang diinginkan
            result = {
                "language": info.language,
                "model_used": f"Whisper-{self.model_size}",
                "content": []
            }
            
            for segment in segments:
                segment_data = {
                    "start": segment.start,
                    "end": segment.end,
                    "text": segment.text,
                    "speaker": "Speaker A",  # Placeholder untuk speaker diimplementasikan nanti
                    "words": []
                }
                
                # Tambahkan informasi per kata jika tersedia
                if hasattr(segment, 'words') and segment.words:
                    for word in segment.words:
                        word_data = {
                            "text": word.word,
                            "start": word.start,
                            "end": word.end,
                            "probability": getattr(word, 'probability', 0.0)
                        }
                        segment_data["words"].append(word_data)
                
                result["content"].append(segment_data)
            
            return result
        except Exception as e:
            logger.error(f"Error saat melakukan transkripsi: {e}")
            raise
    
    def detect_speakers(self, audio_path: str, transcript: Dict[str, Any]) -> Dict[str, Any]:
        """Mendeteksi pembicara dalam transkripsi (placeholder, implementasi lengkap memerlukan library tambahan)"""
        # Ini adalah placeholder - implementasi lengkap memerlukan library seperti pyannote.audio
        # atau solusi speaker diarization lainnya
        logger.info("Speaker detection adalah fitur lanjutan, saat ini hanya menggunakan placeholder")
        
        # Untuk saat ini, kita hanya menambahkan informasi speaker berdasarkan durasi
        for i, segment in enumerate(transcript["content"]):
            # Assign speaker berdasarkan urutan segment (dalam implementasi nyata, ini akan berdasarkan analisis audio)
            segment["speaker"] = f"Speaker {(i % 2) + 1}"  # Alternatif antara Speaker 1 dan 2
        
        return transcript


def get_ai_transcriber() -> AITranscriber:
    return AITranscriber()