import os
import subprocess
import logging
from typing import Dict, Any, List, Optional
from pathlib import Path
import ffmpeg
from ..core.config import settings

logger = logging.getLogger(__name__)


class RenderingEngine:
    """Kelas untuk mengelola proses rendering video klip"""
    
    def __init__(self):
        self.supported_presets = {
            "tiktok_1080x1920": {"width": 1080, "height": 1920, "aspect_ratio": "9:16"},
            "youtube_shorts_1080x1920": {"width": 1080, "height": 1920, "aspect_ratio": "9:16"},
            "instagram_feed_1080x1080": {"width": 1080, "height": 1080, "aspect_ratio": "1:1"},
            "instagram_reels_1080x1920": {"width": 1080, "height": 1920, "aspect_ratio": "9:16"},
            "twitter_video_1200x675": {"width": 1200, "height": 675, "aspect_ratio": "16:9"}
        }
    
    def get_available_presets(self) -> Dict[str, Any]:
        """Mengembalikan daftar preset rendering yang tersedia"""
        return self.supported_presets
    
    def detect_hardware_encoding(self) -> Dict[str, bool]:
        """Mendeteksi dukungan hardware encoding (NVENC, AMF, VideoToolbox)"""
        hardware_support = {
            "nvenc": False,  # NVIDIA GPU
            "amf": False,    # AMD GPU
            "videotoolbox": False, # Apple VideoToolbox
            "qsv": False     # Intel Quick Sync Video
        }
        
        try:
            # Cek dukungan NVENC (NVIDIA)
            result = subprocess.run(['ffmpeg', '-encoders'], 
                                  stdout=subprocess.PIPE, 
                                  stderr=subprocess.PIPE, 
                                  text=True)
            output = result.stdout
            
            if 'nvenc' in output.lower():
                hardware_support["nvenc"] = True
            
            if 'amf' in output.lower():
                hardware_support["amf"] = True
                
            if 'videotoolbox' in output.lower():
                hardware_support["videotoolbox"] = True
                
            if 'qsv' in output.lower():
                hardware_support["qsv"] = True
                
        except Exception as e:
            logger.warning(f"Tidak dapat mendeteksi dukungan hardware encoding: {e}")
        
        return hardware_support
    
    def render_clip(
        self, 
        input_path: str, 
        output_path: str, 
        start_time: float, 
        end_time: float,
        preset: str = "tiktok_1080x1920",
        subtitle_path: Optional[str] = None,
        hardware_acceleration: Optional[str] = None
    ) -> bool:
        """Melakukan rendering klip video dengan parameter yang ditentukan"""
        try:
            # Validasi preset
            if preset not in self.supported_presets:
                raise ValueError(f"Preset tidak dikenali: {preset}")
            
            preset_config = self.supported_presets[preset]
            
            # Deteksi hardware encoding yang tersedia
            hw_support = self.detect_hardware_encoding()
            
            # Tentukan hardware acceleration berdasarkan konfigurasi atau otomatis
            if not hardware_acceleration:
                if settings.ENABLE_NVENC and hw_support["nvenc"]:
                    hardware_acceleration = "cuda"
                elif settings.ENABLE_AMF and hw_support["amf"]:
                    hardware_acceleration = "amf"
                elif settings.ENABLE_VIDEOTOOLBOX and hw_support["videotoolbox"]:
                    hardware_acceleration = "videotoolbox"
                else:
                    hardware_acceleration = "cpu"
            
            # Bangun perintah ffmpeg
            input_args = {
                'ss': start_time,
                'to': end_time
            }
            
            output_args = {
                'vcodec': 'libx264',
                'preset': 'fast',  # Bisa disesuaikan: ultrafast, superfast, veryfast, faster, fast, medium, slow, slower, veryslow, ultrashow
                'crf': 23,  # Kualitas (0-51, lebih rendah = kualitas lebih tinggi)
                'movflags': '+faststart',  # Untuk streaming
                'pix_fmt': 'yuv420p'  # Kompatibilitas maksimum
            }
            
            # Tambahkan hardware acceleration jika tersedia
            if hardware_acceleration == "cuda" and hw_support["nvenc"]:
                output_args.update({
                    'vcodec': 'h264_nvenc',
                    'preset': 'p7',  # Preset untuk NVENC (p1-p7)
                    'tune': 'll'
                })
            elif hardware_acceleration == "amf" and hw_support["amf"]:
                output_args.update({
                    'vcodec': 'h264_amf',
                    'usage': 'transcoding'
                })
            elif hardware_acceleration == "videotoolbox" and hw_support["videotoolbox"]:
                output_args.update({
                    'vcodec': 'h264_videotoolbox',
                    'realtime': 1
                })
            elif hardware_acceleration == "qsv" and hw_support["qsv"]:
                output_args.update({
                    'vcodec': 'h264_qsv',
                    'preset': 'veryfast'
                })
            
            # Tambahkan resolusi output
            output_args.update({
                's': f"{preset_config['width']}x{preset_config['height']}"
            })
            
            # Tambahkan subtitle jika ada
            if subtitle_path:
                # Untuk saat ini, kita hanya menambahkan subtitle sebagai filter
                # Dalam implementasi lengkap, kita perlu menggabungkan subtitle ke video
                pass
            
            # Jalankan rendering
            stream = ffmpeg.input(input_path, **input_args)
            stream = ffmpeg.output(stream, output_path, **output_args)
            stream = ffmpeg.overwrite_output(stream)
            
            # Jalankan perintah
            ffmpeg.run(stream, quiet=True)
            
            # Periksa apakah file output berhasil dibuat
            if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
                logger.info(f"Rendering berhasil: {output_path}")
                return True
            else:
                logger.error(f"Rendering gagal: file output tidak ditemukan atau kosong")
                return False
                
        except Exception as e:
            logger.error(f"Error saat melakukan rendering: {e}")
            return False
    
    def create_reframed_clip(
        self,
        input_path: str,
        output_path: str,
        start_time: float,
        end_time: float,
        reframing_data: Dict[str, Any],
        preset: str = "tiktok_1080x1920"
    ) -> bool:
        """Membuat klip dengan reframing berdasarkan data deteksi wajah"""
        try:
            # Validasi preset
            if preset not in self.supported_presets:
                raise ValueError(f"Preset tidak dikenali: {preset}")
            
            preset_config = self.supported_presets[preset]
            
            # Bangun perintah ffmpeg dengan filter crop dan scale
            input_args = {
                'ss': start_time,
                'to': end_time
            }
            
            # Filter untuk reframing - ini adalah contoh dasar
            # Dalam implementasi nyata, kita akan menggunakan data reframing untuk crop area spesifik
            filters = []
            
            # Jika reframing_data berisi informasi deteksi wajah
            if 'face_tracking' in reframing_data:
                # Tambahkan filter crop untuk mengikuti wajah
                # Dalam implementasi nyata, kita akan menggunakan koordinat wajah dari reframing_data
                filters.append(f"scale={preset_config['width']}:{preset_config['height']}:force_original_aspect_ratio=decrease,pad={preset_config['width']}:{preset_config['height']}:(ow-iw)/2:(oh-ih)/2")
            else:
                # Jika tidak ada data reframing, gunakan center crop
                filters.append(f"scale={preset_config['width']}:{preset_config['height']}:force_original_aspect_ratio=decrease,pad={preset_config['width']}:{preset_config['height']}:(ow-iw)/2:(oh-ih)/2")
            
            filter_string = ','.join(filters)
            
            output_args = {
                'vcodec': 'libx264',
                'preset': 'fast',
                'crf': 23,
                'movflags': '+faststart',
                'pix_fmt': 'yuv420p'
            }
            
            # Jalankan rendering dengan filter
            stream = ffmpeg.input(input_path, **input_args)
            stream = ffmpeg.filter(stream, 'crop', preset_config['width'], preset_config['height'])
            stream = ffmpeg.output(stream, output_path, **output_args)
            stream = ffmpeg.overwrite_output(stream)
            
            # Jalankan perintah
            ffmpeg.run(stream, quiet=True)
            
            # Periksa apakah file output berhasil dibuat
            if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
                logger.info(f"Reframing rendering berhasil: {output_path}")
                return True
            else:
                logger.error(f"Reframing rendering gagal: file output tidak ditemukan atau kosong")
                return False
                
        except Exception as e:
            logger.error(f"Error saat melakukan reframing rendering: {e}")
            return False


def get_rendering_engine() -> RenderingEngine:
    return RenderingEngine()