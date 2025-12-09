import os
import hashlib
import subprocess
from pathlib import Path
from typing import Dict, Any, Optional, Tuple
import logging
from PIL import Image

# Coba import ffmpeg, jika gagal tetap lanjutkan
try:
    import ffmpeg
    FFMPEG_AVAILABLE = True
except ImportError:
    ffmpeg = None
    FFMPEG_AVAILABLE = False

logger = logging.getLogger(__name__)


class MediaProcessor:
    """Kelas untuk mengelola file media (import, ekstraksi metadata, pembuatan proxy)"""
    
    SUPPORTED_FORMATS = {'.mp4', '.mov', '.mkv', '.mp3', '.wav', '.avi', '.flv', '.wmv', '.m4a'}
    
    def __init__(self, storage_path: str = "./storage"):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(exist_ok=True)
    
    def validate_file(self, file_path: str) -> bool:
        """Memvalidasi apakah file didukung"""
        file_ext = Path(file_path).suffix.lower()
        return file_ext in self.SUPPORTED_FORMATS
    
    def calculate_file_hash(self, file_path: str) -> str:
        """Menghitung hash file untuk verifikasi integritas"""
        hash_sha256 = hashlib.sha256()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_sha256.update(chunk)
        return hash_sha256.hexdigest()
    
    def extract_metadata(self, file_path: str) -> Dict[str, Any]:
        """Mengekstrak metadata dari file media"""
        if not FFMPEG_AVAILABLE:
            logger.error("ffmpeg tidak tersedia")
            return {}
            
        try:
            probe = ffmpeg.probe(file_path)
            video_stream = next((stream for stream in probe['streams'] if stream['codec_type'] == 'video'), None)
            audio_stream = next((stream for stream in probe['streams'] if stream['codec_type'] == 'audio'), None)
            
            metadata = {
                "format": probe['format']['format_name'],
                "duration": float(probe['format']['duration']),
                "size_bytes": int(probe['format']['size']),
                "bit_rate": int(probe['format'].get('bit_rate', 0)),
            }
            
            if video_stream:
                metadata.update({
                    "video": {
                        "codec": video_stream['codec_name'],
                        "width": int(video_stream['width']),
                        "height": int(video_stream['height']),
                        "fps": eval(video_stream['r_frame_rate']),  # Format: "num/den"
                        "bit_rate": int(video_stream.get('bit_rate', 0)),
                        "aspect_ratio": video_stream.get('display_aspect_ratio', 'unknown')
                    }
                })
            
            if audio_stream:
                metadata.update({
                    "audio": {
                        "codec": audio_stream['codec_name'],
                        "sample_rate": int(audio_stream['sample_rate']),
                        "channels": int(audio_stream['channels']),
                        "bit_rate": int(audio_stream.get('bit_rate', 0))
                    }
                })
            
            return metadata
        except Exception as e:
            logger.error(f"Error saat mengekstrak metadata: {e}")
            return {}
    
    def create_proxy_file(self, original_path: str, output_path: Optional[str] = None) -> str:
        """Membuat file proxy dengan kualitas lebih rendah untuk editing"""
        if not FFMPEG_AVAILABLE:
            logger.error("ffmpeg tidak tersedia, tidak bisa membuat file proxy")
            raise RuntimeError("ffmpeg tidak tersedia")
            
        if not output_path:
            original_stem = Path(original_path).stem
            output_path = str(self.storage_path / f"{original_stem}_proxy.mp4")
        
        try:
            # Menggunakan ffmpeg untuk membuat file proxy 720p
            (
                ffmpeg
                .input(original_path)
                .filter('scale', -1, 720)  # Skala ke tinggi 720p, lebar disesuaikan
                .output(
                    output_path,
                    vcodec='libx264',
                    preset='fast',  # Preset untuk kecepatan encoding
                    crf=23,  # Kualitas (0-51, lebih rendah = kualitas lebih tinggi)
                    audio_bitrate='128k'  # Bitrate audio rendah
                )
                .overwrite_output()
                .run(quiet=True)
            )
            return output_path
        except Exception as e:
            logger.error(f"Error saat membuat file proxy: {e}")
            raise
    
    def extract_audio(self, video_path: str, output_path: Optional[str] = None) -> str:
        """Mengekstrak track audio dari file video"""
        if not FFMPEG_AVAILABLE:
            logger.error("ffmpeg tidak tersedia, tidak bisa mengekstrak audio")
            raise RuntimeError("ffmpeg tidak tersedia")
            
        if not output_path:
            original_stem = Path(video_path).stem
            output_path = str(self.storage_path / f"{original_stem}_audio.wav")
        
        try:
            (
                ffmpeg
                .input(video_path)
                .output(output_path, acodec='pcm_s16le', ac=1, ar=16000)  # Format audio yang sesuai untuk AI
                .overwrite_output()
                .run(quiet=True)
            )
            return output_path
        except Exception as e:
            logger.error(f"Error saat mengekstrak audio: {e}")
            raise
    
    def get_thumbnail(self, video_path: str, time: float = 0.0, output_path: Optional[str] = None) -> str:
        """Mengambil thumbnail dari video pada waktu tertentu"""
        if not FFMPEG_AVAILABLE:
            logger.error("ffmpeg tidak tersedia, tidak bisa membuat thumbnail")
            raise RuntimeError("ffmpeg tidak tersedia")
            
        if not output_path:
            original_stem = Path(video_path).stem
            output_path = str(self.storage_path / f"{original_stem}_thumb.jpg")
        
        try:
            (
                ffmpeg
                .input(video_path, ss=time)  # ss = seek to time
                .output(output_path, vframes=1)  # Ambil 1 frame
                .overwrite_output()
                .run(quiet=True)
            )
            return output_path
        except Exception as e:
            logger.error(f"Error saat membuat thumbnail: {e}")
            raise
    
    def process_media_file(self, file_path: str) -> Dict[str, Any]:
        """Memproses file media lengkap (hash, metadata, proxy, thumbnail)"""
        if not self.validate_file(file_path):
            raise ValueError(f"Format file tidak didukung: {file_path}")
        
        # Hitung hash
        file_hash = self.calculate_file_hash(file_path)
        
        # Ekstrak metadata
        metadata = self.extract_metadata(file_path)
        
        # Buat proxy file
        proxy_path = self.create_proxy_file(file_path)
        
        # Ekstrak audio jika ada track video
        has_video = 'video' in metadata
        audio_path = None
        if has_video:
            audio_path = self.extract_audio(file_path)
        
        # Buat thumbnail
        thumb_path = self.get_thumbnail(file_path)
        
        result = {
            "original_path": file_path,
            "file_hash": file_hash,
            "metadata": metadata,
            "proxy_path": proxy_path,
            "audio_path": audio_path,
            "thumbnail_path": thumb_path,
            "processed_at": str(Path(file_path).stat().st_mtime)
        }
        
        return result


def get_media_processor(storage_path: str = "./storage") -> MediaProcessor:
    return MediaProcessor(storage_path)