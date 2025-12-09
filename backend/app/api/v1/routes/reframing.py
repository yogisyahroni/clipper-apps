from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from typing import Dict, Any
from sqlalchemy.orm import Session
import uuid
from ....database.database import get_db
from ....utils.reframing import get_reframing_processor
from ....database import models
from ....workers.task_queue import get_task_queue, TaskPriority

router = APIRouter()


@router.post("/process")
async def start_reframing_process(
    clip_id: int,
    target_aspect_ratio: str = "9:16",
    background_tasks: BackgroundTasks = BackgroundTasks(),
    db: Session = Depends(get_db)
):
    """
    Memulai proses auto-reframing untuk klip
    """
    # Dapatkan informasi klip dari database
    clip = db.query(models.Clip).filter(models.Clip.id == clip_id).first()
    if not clip:
        raise HTTPException(status_code=404, detail="Clip not found")
    
    # Dapatkan media sumber
    source_media = db.query(models.SourceMedia).filter(models.SourceMedia.project_id == clip.project_id).first()
    if not source_media:
        raise HTTPException(status_code=404, detail="Source media not found")
    
    # Dapatkan transkripsi terkait jika ada
    transcript = db.query(models.TranscriptData).filter(
        models.TranscriptData.source_media_id == source_media.id
    ).first()
    
    # Parsing aspect ratio
    try:
        width, height = map(int, target_aspect_ratio.split(':'))
        aspect_ratio = (width, height)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid aspect ratio format. Use format like '9:16'")
    
    # Buat ID tugas unik
    task_id = str(uuid.uuid4())
    
    # Tambahkan tugas ke antrian
    task_queue = get_task_queue()
    
    def run_reframing():
        reframing_processor = get_reframing_processor()
        
        # Tentukan path output
        output_path = f"reframed/clip_{clip_id}_{task_id}.mp4"
        import os
        os.makedirs("reframed", exist_ok=True)
        
        # Siapkan data transkripsi jika tersedia
        transcript_data = transcript.content if transcript else None
        
        # Jalankan reframing
        success = reframing_processor.apply_reframing(
            video_path=source_media.file_path,
            output_path=output_path,
            target_aspect_ratio=aspect_ratio,
            transcript_data=transcript_data
        )
        
        if success:
            return {
                "clip_id": clip.id,
                "output_path": output_path,
                "success": True,
                "aspect_ratio": target_aspect_ratio
            }
        else:
            raise Exception("Reframing process failed")
    
    task_queue.add_task(
        task_id=task_id,
        task_type="reframing",
        function=run_reframing,
        priority=TaskPriority.NORMAL
    )
    
    return {
        "task_id": task_id,
        "clip_id": clip_id,
        "target_aspect_ratio": target_aspect_ratio,
        "message": "Reframing task started"
    }


@router.get("/preview/{clip_id}")
async def get_reframing_preview(clip_id: int, db: Session = Depends(get_db)):
    """
    Mendapatkan preview hasil reframing
    """
    # Dalam implementasi nyata, ini akan mengembalikan frame preview
    # atau video pendek sebagai preview hasil reframing
    
    clip = db.query(models.Clip).filter(models.Clip.id == clip_id).first()
    if not clip:
        raise HTTPException(status_code=404, detail="Clip not found")
    
    # Dapatkan informasi media
    source_media = db.query(models.SourceMedia).filter(models.SourceMedia.project_id == clip.project_id).first()
    if not source_media:
        raise HTTPException(status_code=404, detail="Source media not found")
    
    return {
        "clip_id": clip_id,
        "preview_available": True,
        "message": "Preview endpoint ready for implementation"
    }


@router.post("/configure")
async def configure_reframing_settings(
    clip_id: int,
    layout_mode: str = "FACE_TRACKING",  # FACE_TRACKING, CENTER_CROP, SPLIT_SCREEN
    db: Session = Depends(get_db)
):
    """
    Mengonfigurasi mode layout untuk reframing
    """
    clip = db.query(models.Clip).filter(models.Clip.id == clip_id).first()
    if not clip:
        raise HTTPException(status_code=404, detail="Clip not found")
    
    # Update mode layout di database
    clip.layout_mode = layout_mode
    db.commit()
    db.refresh(clip)
    
    return {
        "clip_id": clip_id,
        "layout_mode": layout_mode,
        "message": "Reframing settings updated"
    }