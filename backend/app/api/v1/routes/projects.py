from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.sql import func
from typing import List
from sqlalchemy.orm import Session
from ....database.database import get_db
from ....database import models
from ....models.project import ProjectCreate, ProjectUpdate, Project, ClipCreate, ClipUpdate, Clip, SourceMediaCreate

router = APIRouter()


@router.get("/", response_model=List[Project])
async def get_projects(db: Session = Depends(get_db)):
    """
    Mendapatkan daftar semua proyek
    """
    projects = db.query(models.Project).all()
    return projects


@router.post("/", response_model=Project)
async def create_project(project: ProjectCreate, db: Session = Depends(get_db)):
    """
    Membuat proyek baru
    """
    db_project = models.Project(**project.dict())
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    return db_project


@router.get("/{project_id}", response_model=Project)
async def get_project(project_id: int, db: Session = Depends(get_db)):
    """
    Mendapatkan detail proyek berdasarkan ID
    """
    project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project


@router.put("/{project_id}", response_model=Project)
async def update_project(project_id: int, project_update: ProjectUpdate, db: Session = Depends(get_db)):
    """
    Memperbarui informasi proyek
    """
    project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    update_data = project_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(project, field, value)
    
    db.commit()
    db.refresh(project)
    return project


@router.delete("/{project_id}")
async def delete_project(project_id: int, db: Session = Depends(get_db)):
    """
    Menghapus proyek
    """
    project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    db.delete(project)
    db.commit()
    return {"message": "Project deleted successfully"}


@router.post("/{project_id}/clips", response_model=Clip)
async def create_clip(project_id: int, clip: ClipCreate, db: Session = Depends(get_db)):
    """
    Membuat klip baru dalam proyek
    """
    # Verifikasi bahwa proyek ada
    project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Pastikan clip sesuai dengan proyek
    clip_data = clip.dict()
    clip_data["project_id"] = project_id
    
    db_clip = models.Clip(**clip_data)
    db.add(db_clip)
    db.commit()
    db.refresh(db_clip)
    return db_clip


@router.get("/{project_id}/clips", response_model=List[Clip])
async def get_project_clips(project_id: int, db: Session = Depends(get_db)):
    """
    Mendapatkan semua klip dalam proyek
    """
    clips = db.query(models.Clip).filter(models.Clip.project_id == project_id).all()
    return clips


@router.put("/{project_id}/clips/{clip_id}", response_model=Clip)
async def update_clip(project_id: int, clip_id: int, clip_update: ClipUpdate, db: Session = Depends(get_db)):
    """
    Memperbarui informasi klip
    """
    clip = db.query(models.Clip).filter(
        models.Clip.id == clip_id,
        models.Clip.project_id == project_id
    ).first()
    
    if not clip:
        raise HTTPException(status_code=404, detail="Clip not found in project")
    
    update_data = clip_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(clip, field, value)
    
    db.commit()
    db.refresh(clip)
    return clip


@router.post("/{project_id}/save")
async def save_project(project_id: int, db: Session = Depends(get_db)):
    """
    Menyimpan perubahan proyek (endpoint untuk menyimpan state proyek saat ini)
    """
    project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Dalam implementasi nyata, ini akan menyimpan semua perubahan terkait proyek
    # termasuk klip, subtitle settings, dll.
    
    project.updated_at = func.now()
    db.commit()
    
    return {"message": "Project saved successfully", "project_id": project_id}