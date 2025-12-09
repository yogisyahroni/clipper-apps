from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from typing import Dict, Any
from sqlalchemy.orm import Session
import uuid
from ....database.database import get_db
from ....utils.editing import get_subtitle_processor
from ....database import models
from ....models.project import SubtitleSettingsCreate, SubtitleSettingsUpdate
from ....workers.task_queue import get_task_queue, TaskPriority

router = APIRouter()


@router.post("/subtitle-style", response_model=Dict[str, Any])
async def create_subtitle_style(
    subtitle_settings: SubtitleSettingsCreate,
    db: Session = Depends(get_db)
):
    """
    Membuat pengaturan subtitle baru
    """
    # Cek apakah klip yang dituju ada
    clip = db.query(models.Clip).filter(models.Clip.id == subtitle_settings.clip_id).first()
    if not clip:
        raise HTTPException(status_code=404, detail="Clip not found")
    
    # Buat entri subtitle settings di database
    db_subtitle_settings = models.SubtitleSettings(**subtitle_settings.dict())
    db.add(db_subtitle_settings)
    db.commit()
    db.refresh(db_subtitle_settings)
    
    return {
        "id": db_subtitle_settings.id,
        "clip_id": db_subtitle_settings.clip_id,
        "message": "Subtitle settings created successfully"
    }


@router.get("/subtitle-style/{clip_id}", response_model=Dict[str, Any])
async def get_subtitle_style(clip_id: int, db: Session = Depends(get_db)):
    """
    Mendapatkan pengaturan subtitle untuk klip tertentu
    """
    subtitle_settings = db.query(models.SubtitleSettings).filter(
        models.SubtitleSettings.clip_id == clip_id
    ).first()
    
    if not subtitle_settings:
        raise HTTPException(status_code=404, detail="Subtitle settings not found")
    
    return {
        "id": subtitle_settings.id,
        "clip_id": subtitle_settings.clip_id,
        "font_family": subtitle_settings.font_family,
        "font_size": subtitle_settings.font_size,
        "primary_color": subtitle_settings.primary_color,
        "highlight_color": subtitle_settings.highlight_color,
        "is_uppercase": subtitle_settings.is_uppercase,
        "max_chars_per_line": subtitle_settings.max_chars_per_line
    }


@router.put("/subtitle-style/{clip_id}", response_model=Dict[str, Any])
async def update_subtitle_style(
    clip_id: int,
    subtitle_settings_update: SubtitleSettingsUpdate,
    db: Session = Depends(get_db)
):
    """
    Memperbarui pengaturan subtitle untuk klip tertentu
    """
    subtitle_settings = db.query(models.SubtitleSettings).filter(
        models.SubtitleSettings.clip_id == clip_id
    ).first()
    
    if not subtitle_settings:
        raise HTTPException(status_code=404, detail="Subtitle settings not found")
    
    # Update data
    update_data = subtitle_settings_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(subtitle_settings, field, value)
    
    db.commit()
    db.refresh(subtitle_settings)
    
    return {
        "id": subtitle_settings.id,
        "clip_id": subtitle_settings.clip_id,
        "message": "Subtitle settings updated successfully"
    }


@router.post("/apply-subtitles/{clip_id}")
async def apply_subtitles_to_clip(
    clip_id: int,
    background_tasks: BackgroundTasks = BackgroundTasks(),
    db: Session = Depends(get_db)
):
    """
    Menerapkan subtitle ke klip video
    """
    # Dapatkan informasi klip
    clip = db.query(models.Clip).filter(models.Clip.id == clip_id).first()
    if not clip:
        raise HTTPException(status_code=404, detail="Clip not found")
    
    # Dapatkan media sumber
    source_media = db.query(models.SourceMedia).filter(
        models.SourceMedia.project_id == clip.project_id
    ).first()
    if not source_media:
        raise HTTPException(status_code=404, detail="Source media not found")
    
    # Dapatkan transkripsi terkait
    transcript = db.query(models.TranscriptData).filter(
        models.TranscriptData.source_media_id == source_media.id
    ).first()
    if not transcript:
        raise HTTPException(status_code=404, detail="Transcript not found")
    
    # Dapatkan pengaturan subtitle
    subtitle_settings = db.query(models.SubtitleSettings).filter(
        models.SubtitleSettings.clip_id == clip_id
    ).first()
    if not subtitle_settings:
        raise HTTPException(status_code=404, detail="Subtitle settings not found")
    
    # Buat ID tugas unik
    task_id = str(uuid.uuid4())
    
    # Tambahkan tugas ke antrian
    task_queue = get_task_queue()
    
    def run_apply_subtitles():
        subtitle_processor = get_subtitle_processor()
        
        # Tentukan path output
        output_path = f"subtitled/clip_{clip_id}_{task_id}.mp4"
        import os
        os.makedirs("subtitled", exist_ok=True)
        
        # Jalankan proses penerapan subtitle
        success = subtitle_processor.apply_subtitles_to_video(
            video_path=source_media.file_path,
            output_path=output_path,
            transcript_data=transcript.content,
            settings=subtitle_settings
        )
        
        if success:
            return {
                "clip_id": clip.id,
                "output_path": output_path,
                "success": True
            }
        else:
            raise Exception("Subtitle application failed")
    
    task_queue.add_task(
        task_id=task_id,
        task_type="subtitle_application",
        function=run_apply_subtitles,
        priority=TaskPriority.NORMAL
    )
    
    return {
        "task_id": task_id,
        "clip_id": clip_id,
        "message": "Subtitle application task started"
    }


@router.post("/apply-karaoke/{clip_id}")
async def apply_karaoke_effect_to_clip(
    clip_id: int,
    background_tasks: BackgroundTasks = BackgroundTasks(),
    db: Session = Depends(get_db)
):
    """
    Menerapkan efek karaoke (highlight kata) ke klip video
    """
    # Dapatkan informasi klip
    clip = db.query(models.Clip).filter(models.Clip.id == clip_id).first()
    if not clip:
        raise HTTPException(status_code=404, detail="Clip not found")
    
    # Dapatkan media sumber
    source_media = db.query(models.SourceMedia).filter(
        models.SourceMedia.project_id == clip.project_id
    ).first()
    if not source_media:
        raise HTTPException(status_code=404, detail="Source media not found")
    
    # Dapatkan transkripsi terkait
    transcript = db.query(models.TranscriptData).filter(
        models.TranscriptData.source_media_id == source_media.id
    ).first()
    if not transcript:
        raise HTTPException(status_code=404, detail="Transcript not found")
    
    # Dapatkan pengaturan subtitle
    subtitle_settings = db.query(models.SubtitleSettings).filter(
        models.SubtitleSettings.clip_id == clip_id
    ).first()
    if not subtitle_settings:
        raise HTTPException(status_code=404, detail="Subtitle settings not found")
    
    # Buat ID tugas unik
    task_id = str(uuid.uuid4())
    
    # Tambahkan tugas ke antrian
    task_queue = get_task_queue()
    
    def run_apply_karaoke():
        subtitle_processor = get_subtitle_processor()
        
        # Tentukan path output
        output_path = f"karaoke/clip_{clip_id}_{task_id}.mp4"
        import os
        os.makedirs("karaoke", exist_ok=True)
        
        # Jalankan proses penerapan efek karaoke
        success = subtitle_processor.create_karaoke_effect(
            video_path=source_media.file_path,
            output_path=output_path,
            transcript_data=transcript.content,
            settings=subtitle_settings
        )
        
        if success:
            return {
                "clip_id": clip.id,
                "output_path": output_path,
                "success": True
            }
        else:
            raise Exception("Karaoke effect application failed")
    
    task_queue.add_task(
        task_id=task_id,
        task_type="karaoke_application",
        function=run_apply_karaoke,
        priority=TaskPriority.NORMAL
    )
    
    return {
        "task_id": task_id,
        "clip_id": clip_id,
        "message": "Karaoke effect application task started"
    }