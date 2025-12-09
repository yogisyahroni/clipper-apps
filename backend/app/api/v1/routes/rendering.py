from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from typing import Dict, Any
from sqlalchemy.orm import Session
import uuid
from ....database.database import get_db
from ....utils.rendering import get_rendering_engine
from ....database import models
from ....workers.task_queue import get_task_queue, TaskPriority

router = APIRouter()


@router.post("/queue")
async def queue_rendering_task(
    clip_id: int,
    preset: str = "tiktok_1080x1920",
    background_tasks: BackgroundTasks = BackgroundTasks(),
    db: Session = Depends(get_db)
):
    """
    Menambahkan klip ke antrian rendering
    """
    # Dapatkan informasi klip dari database
    clip = db.query(models.Clip).filter(models.Clip.id == clip_id).first()
    if not clip:
        raise HTTPException(status_code=404, detail="Clip not found")
    
    # Dapatkan media sumber
    source_media = db.query(models.SourceMedia).filter(models.SourceMedia.project_id == clip.project_id).first()
    if not source_media:
        raise HTTPException(status_code=404, detail="Source media not found")
    
    # Buat ID tugas unik
    task_id = str(uuid.uuid4())
    
    # Tambahkan tugas ke antrian
    task_queue = get_task_queue()
    
    def run_rendering():
        rendering_engine = get_rendering_engine()
        
        # Tentukan path output
        output_path = f"renders/clip_{clip_id}_{task_id}.mp4"
        import os
        os.makedirs("renders", exist_ok=True)
        
        # Lakukan rendering
        success = rendering_engine.render_clip(
            input_path=source_media.file_path,
            output_path=output_path,
            start_time=clip.start_time,
            end_time=clip.end_time,
            preset=preset
        )
        
        if success:
            # Update status klip di database
            clip.render_status = 2 # 2 = Done
            db.commit()
            
            return {"clip_id": clip.id, "output_path": output_path, "success": True}
        else:
            # Update status klip sebagai gagal
            clip.render_status = 3  # 3 = Failed (kita tambahkan status ini)
            db.commit()
            
            raise Exception("Rendering failed")
    
    task_queue.add_task(
        task_id=task_id,
        task_type="rendering",
        function=run_rendering,
        priority=TaskPriority.NORMAL
    )
    
    # Update status klip sebagai sedang dirender
    clip.render_status = 1 # 1 = Rendering
    db.commit()
    
    return {
        "task_id": task_id,
        "clip_id": clip_id,
        "preset": preset,
        "message": "Rendering task queued"
    }


@router.get("/progress/{task_id}")
async def get_rendering_progress(task_id: str):
    """
    Mendapatkan status dan progres rendering
    """
    task_queue = get_task_queue()
    status = task_queue.get_task_status(task_id)
    
    if not status:
        raise HTTPException(status_code=404, detail="Rendering task not found")
    
    return status


@router.get("/presets")
async def get_available_presets():
    """
    Mendapatkan daftar preset rendering yang tersedia
    """
    rendering_engine = get_rendering_engine()
    presets = rendering_engine.get_available_presets()
    
    return {"presets": presets}


@router.post("/cancel/{task_id}")
async def cancel_rendering_task(task_id: str):
    """
    Membatalkan tugas rendering
    """
    task_queue = get_task_queue()
    success = task_queue.cancel_task(task_id)
    
    if not success:
        raise HTTPException(status_code=404, detail="Rendering task not found or already completed")
    
    return {"task_id": task_id, "message": "Rendering task cancelled"}