from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from typing import Dict, Any
from sqlalchemy.orm import Session
import uuid
from ....database.database import get_db
from ....utils.ai import get_ai_transcriber
from ....utils.media import get_media_processor
from ....database import models
from ....workers.task_queue import get_task_queue, TaskPriority
from ....models.project import TranscriptDataCreate

router = APIRouter()


@router.post("/transcribe")
async def start_transcription(
    media_id: int,
    language: str = None,
    background_tasks: BackgroundTasks = BackgroundTasks(),
    db: Session = Depends(get_db)
):
    """
    Memulai proses transkripsi media
    """
    # Dapatkan informasi media dari database
    media = db.query(models.SourceMedia).filter(models.SourceMedia.id == media_id).first()
    if not media:
        raise HTTPException(status_code=404, detail="Media not found")
    
    # Buat ID tugas unik
    task_id = str(uuid.uuid4())
    
    # Tambahkan tugas ke antrian
    task_queue = get_task_queue()
    
    def run_transcription():
        transcriber = get_ai_transcriber()
        media_processor = get_media_processor()
        
        # Lakukan transkripsi
        result = transcriber.transcribe_audio(media.audio_path or media.file_path, language)
        
        # Deteksi pembicara (jika diperlukan)
        result = transcriber.detect_speakers(media.audio_path or media.file_path, result)
        
        # Simpan hasil ke database
        db_transcript = models.TranscriptData(
            source_media_id=media_id,
            language=result["language"],
            model_used=result["model_used"],
            content=result["content"]
        )
        
        db.add(db_transcript)
        db.commit()
        
        return {"transcript_id": db_transcript.id, "result": result}
    
    task_queue.add_task(
        task_id=task_id,
        task_type="transcription",
        function=run_transcription,
        priority=TaskPriority.NORMAL
    )
    
    return {
        "task_id": task_id,
        "media_id": media_id,
        "message": "Transcription task started"
    }


@router.get("/transcript/{transcript_id}")
async def get_transcript(transcript_id: int, db: Session = Depends(get_db)):
    """
    Mendapatkan hasil transkripsi berdasarkan ID
    """
    transcript = db.query(models.TranscriptData).filter(models.TranscriptData.id == transcript_id).first()
    if not transcript:
        raise HTTPException(status_code=404, detail="Transcript not found")
    
    return {
        "id": transcript.id,
        "source_media_id": transcript.source_media_id,
        "language": transcript.language,
        "model_used": transcript.model_used,
        "content": transcript.content
    }


@router.get("/transcript/{transcript_id}/progress")
async def get_transcription_progress(transcript_id: str):
    """
    Mendapatkan status dan progres transkripsi
    """
    task_queue = get_task_queue()
    status = task_queue.get_task_status(transcript_id)
    
    if not status:
        raise HTTPException(status_code=404, detail="Transcription task not found")
    
    return status


@router.post("/diarization")
async def start_speaker_diarization(
    transcript_id: int,
    background_tasks: BackgroundTasks = BackgroundTasks(),
    db: Session = Depends(get_db)
):
    """
    Memulai proses deteksi pembicara (speaker diarization)
    """
    # Dapatkan transkripsi dari database
    transcript = db.query(models.TranscriptData).filter(models.TranscriptData.id == transcript_id).first()
    if not transcript:
        raise HTTPException(status_code=404, detail="Transcript not found")
    
    # Dapatkan media terkait
    media = db.query(models.SourceMedia).filter(models.SourceMedia.id == transcript.source_media_id).first()
    if not media:
        raise HTTPException(status_code=404, detail="Associated media not found")
    
    # Buat ID tugas unik
    task_id = str(uuid.uuid4())
    
    # Tambahkan tugas ke antrian
    task_queue = get_task_queue()
    
    def run_diarization():
        transcriber = get_ai_transcriber()
        
        # Lakukan deteksi pembicara pada transkripsi yang ada
        updated_transcript = transcriber.detect_speakers(
            media.audio_path or media.file_path, 
            {
                "language": transcript.language,
                "model_used": transcript.model_used,
                "content": transcript.content
            }
        )
        
        # Update hasil di database
        transcript.content = updated_transcript["content"]
        db.commit()
        
        return {"transcript_id": transcript.id, "updated": True}
    
    task_queue.add_task(
        task_id=task_id,
        task_type="diarization",
        function=run_diarization,
        priority=TaskPriority.NORMAL
    )
    
    return {
        "task_id": task_id,
        "transcript_id": transcript_id,
        "message": "Speaker diarization task started"
    }