import cv2
import numpy as np
from typing import List, Dict, Any, Tuple, Optional
import logging

logger = logging.getLogger(__name__)

# Coba impor mediapipe, jika gagal maka buat kelas dummy
try:
    import mediapipe as mp
    MEDIAPIPE_AVAILABLE = True
except ImportError:
    logger.warning("Mediapipe tidak tersedia. Fitur reframing akan dinonaktifkan.")
    MEDIAPIPE_AVAILABLE = False


class ReframingProcessor:
    """Kelas untuk melakukan auto-reframing pada video"""
    
    def __init__(self):
        if MEDIAPIPE_AVAILABLE:
            # Inisialisasi MediaPipe untuk deteksi wajah
            self.mp_face_detection = mp.solutions.face_detection
            self.mp_face_mesh = mp.solutions.face_mesh
            self.face_detection = self.mp_face_detection.FaceDetection(
                model_selection=1,  # Model yang lebih baik untuk jarak jauh
                min_detection_confidence=0.5
            )
            self.face_mesh = self.mp_face_mesh.FaceMesh(
                static_image_mode=False,
                max_num_faces=10, # Dukungan untuk beberapa wajah
                min_detection_confidence=0.5,
                min_tracking_confidence=0.5
            )
        else:
            self.face_detection = None
            self.face_mesh = None
    
    def detect_faces(self, frame: np.ndarray) -> List[Dict[str, Any]]:
        """Mendeteksi wajah dalam frame"""
        if not MEDIAPIPE_AVAILABLE or self.face_detection is None:
            # Jika mediapipe tidak tersedia, kembalikan daftar kosong
            return []
            
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.face_detection.process(rgb_frame)
        
        faces = []
        if results.detections:
            h, w, _ = frame.shape
            for detection in results.detections:
                bboxC = detection.location_data.relative_bounding_box
                bbox = {
                    'xmin': int(bboxC.xmin * w),
                    'ymin': int(bboxC.ymin * h),
                    'width': int(bboxC.width * w),
                    'height': int(bboxC.height * h),
                    'confidence': detection.score[0]
                }
                
                # Pastikan koordinat berada dalam batas frame
                bbox['xmin'] = max(0, bbox['xmin'])
                bbox['ymin'] = max(0, bbox['ymin'])
                bbox['width'] = min(w - bbox['xmin'], bbox['width'])
                bbox['height'] = min(h - bbox['ymin'], bbox['height'])
                
                faces.append(bbox)
        
        return faces
    
    def track_faces_across_frames(self, video_path: str) -> List[List[Dict[str, Any]]]:
        """Melacak wajah di seluruh frame video"""
        if not MEDIAPIPE_AVAILABLE:
            # Jika mediapipe tidak tersedia, kembalikan daftar kosong
            cap = cv2.VideoCapture(video_path)
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            cap.release()
            return [[] for _ in range(total_frames)]
            
        cap = cv2.VideoCapture(video_path)
        all_faces = []
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            faces_in_frame = self.detect_faces(frame)
            all_faces.append(faces_in_frame)
        
        cap.release()
        return all_faces
    
    def determine_active_speaker(self, transcript_data: List[Dict[str, Any]], frame_number: int, fps: float) -> Optional[int]:
        """Menentukan pembicara aktif berdasarkan transkripsi dan nomor frame"""
        # Hitung waktu frame saat ini
        current_time = frame_number / fps
        
        # Cari segmen transkripsi yang sesuai dengan waktu saat ini
        for i, segment in enumerate(transcript_data):
            if segment['start'] <= current_time <= segment['end']:
                # Dalam implementasi nyata, ini akan mengembalikan ID pembicara
                # Untuk saat ini, kita hanya mengembalikan indeks pembicara
                return i % 2  # Alternatif antara 2 pembicara
        
        return None
    
    def calculate_reframing_bbox(self, faces: List[Dict[str, Any]], active_speaker_idx: Optional[int] = None) -> Tuple[int, int, int, int]:
        """Menghitung bounding box untuk reframing berdasarkan wajah yang terdeteksi"""
        if not faces:
            return 0, 0, 0, 0  # Tidak ada wajah, kembalikan bounding box kosong
        
        if active_speaker_idx is not None and len(faces) > active_speaker_idx:
            # Fokus pada pembicara aktif
            face = faces[active_speaker_idx]
            return face['xmin'], face['ymin'], face['xmin'] + face['width'], face['ymin'] + face['height']
        
        # Jika tidak ada pembicara aktif, fokus pada wajah pertama atau area tengah
        if len(faces) == 1:
            # Hanya satu wajah, fokus padanya
            face = faces[0]
            return face['xmin'], face['ymin'], face['xmin'] + face['width'], face['ymin'] + face['height']
        elif len(faces) > 1:
            # Banyak wajah, buat bounding box yang mencakup semua wajah
            min_x = min(f['xmin'] for f in faces)
            min_y = min(f['ymin'] for f in faces)
            max_x = max(f['xmin'] + f['width'] for f in faces)
            max_y = max(f['ymin'] + f['height'] for f in faces)
            
            # Tambahkan sedikit padding
            padding_x = int((max_x - min_x) * 0.1)
            padding_y = int((max_y - min_y) * 0.1)
            
            min_x = max(0, min_x - padding_x)
            min_y = max(0, min_y - padding_y)
            max_x = min(10000, max_x + padding_x)  # Ganti 10000 dengan lebar sebenarnya dari frame
            max_y = min(10000, max_y + padding_y)  # Ganti dengan tinggi sebenarnya dari frame
            
            return min_x, min_y, max_x, max_y
        else:
            # Tidak ada wajah, kembalikan area tengah
            return 0, 0, 0, 0
    
    def apply_reframing(self, video_path: str, output_path: str, target_aspect_ratio: Tuple[int, int] = (9, 16),
                       transcript_data: Optional[List[Dict[str, Any]]] = None) -> bool:
        """Menerapkan auto-reframing ke video"""
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            logger.error(f"Tidak dapat membuka video: {video_path}")
            return False
        
        # Dapatkan properti video
        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        # Siapkan writer untuk video output
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(output_path, fourcc, fps, (target_aspect_ratio[0] * 100, target_aspect_ratio[1] * 100))  # Placeholder size
        
        # Hitung ukuran output berdasarkan rasio aspek target
        target_width = width  # Kita akan menyesuaikan ini nanti
        target_height = int(target_width * target_aspect_ratio[1] / target_aspect_ratio[0])
        
        # Dapatkan frame pertama untuk menentukan ukuran sebenarnya
        ret, first_frame = cap.read()
        if not ret:
            logger.error("Tidak dapat membaca frame pertama")
            cap.release()
            return False
        
        # Hitung ukuran target sebenarnya berdasarkan frame pertama
        if height / width > target_aspect_ratio[1] / target_aspect_ratio[0]:
            # Video lebih tinggi dari rasio target, sesuaikan lebar
            target_width = width
            target_height = int(width * target_aspect_ratio[1] / target_aspect_ratio[0])
        else:
            # Video lebih lebar dari rasio target, sesuaikan tinggi
            target_height = height
            target_width = int(height * target_aspect_ratio[0] / target_aspect_ratio[1])
        
        # Ganti writer dengan ukuran yang benar
        out = cv2.VideoWriter(output_path, fourcc, fps, (target_width, target_height))
        
        # Deteksi wajah di seluruh video - jika mediapipe tidak tersedia, gunakan pendekatan dasar
        if MEDIAPIPE_AVAILABLE:
            cap.set(cv2.CAP_PROP_POS_FRAMES, 0)  # Reset ke frame pertama
            all_faces = self.track_faces_across_frames(video_path)
        else:
            # Jika mediapipe tidak tersedia, buat daftar kosong untuk setiap frame
            all_faces = [[] for _ in range(total_frames)]
            logger.warning("Mediapipe tidak tersedia. Menggunakan reframing dasar tanpa deteksi wajah.")
        
        frame_number = 0
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Dapatkan wajah di frame saat ini
            if frame_number < len(all_faces):
                faces = all_faces[frame_number]
            else:
                faces = []
            
            # Tentukan pembicara aktif (jika transcript tersedia)
            active_speaker = None
            if transcript_data:
                active_speaker = self.determine_active_speaker(transcript_data, frame_number, fps)
            
            # Hitung bounding box untuk reframing
            bbox = self.calculate_reframing_bbox(faces, active_speaker)
            
            if bbox == (0, 0, 0, 0) or not MEDIAPIPE_AVAILABLE:
                # Tidak ada wajah terdeteksi atau mediapipe tidak tersedia, gunakan frame asli
                # Kita perlu resize frame ke rasio target
                resized_frame = cv2.resize(frame, (target_width, target_height))
                out.write(resized_frame)
            else:
                # Crop frame berdasarkan bounding box
                x1, y1, x2, y2 = bbox
                
                # Tambahkan padding untuk membuatnya lebih estetis
                padding_x = int((x2 - x1) * 0.2)
                padding_y = int((y2 - y1) * 0.2)
                
                x1 = max(0, x1 - padding_x)
                y1 = max(0, y1 - padding_y)
                x2 = min(width, x2 + padding_x)
                y2 = min(height, y2 + padding_y)
                
                # Crop frame
                cropped_frame = frame[y1:y2, x1:x2]
                
                # Resize ke ukuran target
                resized_frame = cv2.resize(cropped_frame, (target_width, target_height))
                
                out.write(resized_frame)
            
            frame_number += 1
        
        cap.release()
        out.release()
        
        logger.info(f"Auto-reframing selesai. Output disimpan di: {output_path}")
        return True


def get_reframing_processor() -> ReframingProcessor:
    return ReframingProcessor()