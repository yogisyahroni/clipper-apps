import os
import json
from typing import Dict, Any, List, Optional
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import cv2
from ..models.project import SubtitleSettings

class SubtitleStyleProcessor:
    """Kelas untuk memproses dan menerapkan gaya subtitle ke video"""
    
    def __init__(self):
        # Direktori untuk font-file
        self.font_dir = "fonts"
        os.makedirs(self.font_dir, exist_ok=True)
    
    def create_subtitle_image(self, text: str, settings: SubtitleSettings) -> Image:
        """Membuat gambar subtitle dengan pengaturan yang ditentukan"""
        # Buat gambar kosong
        img = Image.new('RGBA', (800, 100), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        # Muat font
        try:
            # Gunakan font default jika tidak tersedia
            font = ImageFont.truetype(settings.font_family, settings.font_size)
        except:
            font = ImageFont.load_default()
        
        # Ubah teks jika uppercase
        if settings.is_uppercase:
            text = text.upper()
        
        # Gambar teks
        draw.text(
            (10, 10), 
            text, 
            fill=settings.primary_color, 
            font=font
        )
        
        return img
    
    def apply_subtitles_to_video(self, video_path: str, output_path: str, 
                                transcript_data: List[Dict[str, Any]], 
                                settings: SubtitleSettings) -> bool:
        """Menerapkan subtitle ke video berdasarkan transkripsi"""
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            return False
        
        # Dapatkan properti video
        fps = cap.get(cv2.CAP_PROP_FPS)
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        # Siapkan writer untuk video output
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
        
        frame_number = 0
        current_subtitle_idx = 0
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Hitung waktu saat ini dalam video
            current_time = frame_number / fps
            
            # Cari subtitle yang sesuai dengan waktu saat ini
            subtitle_text = ""
            is_highlighted = False
            
            if current_subtitle_idx < len(transcript_data):
                current_segment = transcript_data[current_subtitle_idx]
                
                # Periksa apakah frame saat ini berada dalam rentang segmen transkripsi
                if current_segment['start'] <= current_time <= current_segment['end']:
                    subtitle_text = current_segment['text']
                    
                    # Cek apakah saat ini adalah kata yang sedang diucapkan (untuk karaoke effect)
                    if 'words' in current_segment and current_segment['words']:
                        for word in current_segment['words']:
                            if word['start'] <= current_time <= word['end']:
                                # Dalam implementasi nyata, ini akan menyorot kata tertentu
                                is_highlighted = True
                                break
                elif current_time > current_segment['end']:
                    # Pindah ke segmen berikutnya
                    current_subtitle_idx += 1
                    if current_subtitle_idx < len(transcript_data):
                        current_segment = transcript_data[current_subtitle_idx]
                        if current_segment['start'] <= current_time <= current_segment['end']:
                            subtitle_text = current_segment['text']
            
            # Tambahkan subtitle ke frame jika ada
            if subtitle_text:
                frame = self._add_subtitle_to_frame(frame, subtitle_text, settings, is_highlighted)
            
            out.write(frame)
            frame_number += 1
        
        cap.release()
        out.release()
        return True
    
    def _add_subtitle_to_frame(self, frame: np.ndarray, text: str, 
                              settings: SubtitleSettings, is_highlighted: bool = False) -> np.ndarray:
        """Menambahkan subtitle ke frame video"""
        # Konversi frame OpenCV (BGR) ke PIL (RGB)
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        pil_image = Image.fromarray(frame_rgb)
        
        # Buat gambar subtitle
        subtitle_img = self.create_subtitle_image(text, settings)
        
        # Atur posisi subtitle (misalnya di tengah bawah)
        pos_x = (pil_image.width - subtitle_img.width) // 2
        pos_y = pil_image.height - subtitle_img.height - 20  # 20px dari bawah
        
        # Tambahkan subtitle ke frame
        pil_image.paste(subtitle_img, (pos_x, pos_y), subtitle_img)
        
        # Konversi kembali ke OpenCV
        frame_with_subtitle = cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)
        
        return frame_with_subtitle
    
    def create_karaoke_effect(self, video_path: str, output_path: str, 
                             transcript_data: List[Dict[str, Any]], 
                             settings: SubtitleSettings) -> bool:
        """Membuat efek karaoke di mana kata yang sedang diucapkan disorot"""
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            return False
        
        # Dapatkan properti video
        fps = cap.get(cv2.CAP_PROP_FPS)
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        # Siapkan writer untuk video output
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
        
        frame_number = 0
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Hitung waktu saat ini dalam video
            current_time = frame_number / fps
            
            # Cari subtitle dan kata yang sedang diucapkan
            current_segment = None
            current_word = None
            
            for segment in transcript_data:
                if segment['start'] <= current_time <= segment['end']:
                    current_segment = segment
                    break
            
            if current_segment and 'words' in current_segment:
                for word in current_segment['words']:
                    if word['start'] <= current_time <= word['end']:
                        current_word = word
                        break
            
            # Tambahkan efek karaoke ke frame
            if current_segment:
                frame = self._add_karaoke_subtitle_to_frame(
                    frame, current_segment, current_word, settings
                )
            
            out.write(frame)
            frame_number += 1
        
        cap.release()
        out.release()
        return True
    
    def _add_karaoke_subtitle_to_frame(self, frame: np.ndarray, segment: Dict[str, Any], 
                                      current_word: Optional[Dict[str, Any]], 
                                      settings: SubtitleSettings) -> np.ndarray:
        """Menambahkan subtitle dengan efek karaoke ke frame"""
        # Konversi frame OpenCV (BGR) ke PIL (RGB)
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        pil_image = Image.fromarray(frame_rgb)
        
        # Siapkan teks dengan efek karaoke
        full_text = segment['text']
        
        # Dalam implementasi nyata, kita akan memproses teks untuk menyorot kata saat ini
        # Untuk sekarang, kita hanya menambahkan teks biasa
        draw = ImageDraw.Draw(pil_image)
        
        try:
            font = ImageFont.truetype(settings.font_family, settings.font_size)
        except:
            font = ImageFont.load_default()
        
        # Atur posisi subtitle
        text_width, text_height = draw.textsize(full_text, font=font)
        pos_x = (pil_image.width - text_width) // 2
        pos_y = pil_image.height - text_height - 20
        
        # Gambar teks
        if settings.is_uppercase:
            full_text = full_text.upper()
        
        # Dalam implementasi lengkap, kita akan menyorot kata yang sedang diucapkan
        draw.text((pos_x, pos_y), full_text, fill=settings.primary_color, font=font)
        
        # Konversi kembali ke OpenCV
        frame_with_subtitle = cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)
        
        return frame_with_subtitle


def get_subtitle_processor() -> SubtitleStyleProcessor:
    return SubtitleStyleProcessor()