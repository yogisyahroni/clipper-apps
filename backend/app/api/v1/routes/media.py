from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from typing import Dict, Any
from sqlalchemy.orm import Session
from ....database.database import get_db
from ....utils.media import get_media_processor
from ....database import models
from ....models.project import SourceMediaCreate

router = APIRouter()


@router.post("/upload")
async def upload_media_file(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """
    Upload file media ke sistem
    """
    # Simpan file yang diupload
    upload_dir = "uploads"
    import os
    os.makedirs(upload_dir, exist_ok=True)
    
    file_path = os.path.join(upload_dir, file.filename)
    with open(file_path, "wb") as buffer:
        content = await file.read()
        buffer.write(content)
    
    # Proses file media
    processor = get_media_processor()
    
    try:
        result = processor.process_media_file(file_path)
        
        # Simpan informasi media ke database
        db_media = models.SourceMedia(
            project_id=0,  # Akan diupdate ketika proyek dibuat
            file_path=result["original_path"],
            proxy_path=result["proxy_path"],
            file_hash=result["file_hash"],
            media_metadata=result["metadata"]
        )
        
        db.add(db_media)
        db.commit()
        db.refresh(db_media)
        
        return {
            "id": db_media.id,
            "filename": file.filename,
            "file_path": result["original_path"],
            "file_hash": result["file_hash"],
            "media_metadata": result["metadata"],
            "proxy_path": result["proxy_path"],
            "thumbnail_path": result["thumbnail_path"],
            "message": "File berhasil diupload dan diproses"
        }
    except Exception as e:
        # Hapus file jika terjadi error
        if os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(status_code=400, detail=f"Error processing file: {str(e)}")


@router.get("/{media_id}")
async def get_media_info(media_id: int, db: Session = Depends(get_db)):
    """
    Mendapatkan informasi media berdasarkan ID
    """
    media = db.query(models.SourceMedia).filter(models.SourceMedia.id == media_id).first()
    if not media:
        raise HTTPException(status_code=404, detail="Media not found")
    
    return {
        "id": media.id,
        "project_id": media.project_id,
        "file_path": media.file_path,
        "proxy_path": media.proxy_path,
        "file_hash": media.file_hash,
        "media_metadata": media.media_metadata
    }


@router.get("/{media_id}/proxy")
async def get_proxy_file(media_id: int, db: Session = Depends(get_db)):
    """
    Mendapatkan file proxy untuk editing
    """
    media = db.query(models.SourceMedia).filter(models.SourceMedia.id == media_id).first()
    if not media or not media.proxy_path:
        raise HTTPException(status_code=404, detail="Proxy file not found")
    
    # Dalam implementasi nyata, ini akan mengembalikan file proxy
    return {
        "media_id": media_id,
        "proxy_path": media.proxy_path,
        "message": "Proxy file available"
    }


@router.get("/{media_id}/audio")
async def get_audio_track(media_id: int, db: Session = Depends(get_db)):
    """
    Mendapatkan track audio terpisah
    """
    media = db.query(models.SourceMedia).filter(models.SourceMedia.id == media_id).first()
    if not media or not media.audio_path:
        raise HTTPException(status_code=404, detail="Audio track not found")
    
    # Dalam implementasi nyata, ini akan mengembalikan file audio
    return {
        "media_id": media_id,
        "audio_path": media.audio_path,
        "message": "Audio track available"
    }