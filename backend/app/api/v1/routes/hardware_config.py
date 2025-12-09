from fastapi import APIRouter, Depends, HTTPException
from typing import List
from sqlalchemy.orm import Session
from ....database.database import get_db
from ....database import models
from ....models.project import HardwareConfigCreate, HardwareConfigUpdate, HardwareConfig

router = APIRouter()


@router.get("/", response_model=List[HardwareConfig])
async def get_hardware_configs(db: Session = Depends(get_db)):
    """
    Mendapatkan semua konfigurasi hardware
    """
    configs = db.query(models.HardwareConfig).all()
    return configs


@router.post("/", response_model=HardwareConfig)
async def create_hardware_config(config: HardwareConfigCreate, db: Session = Depends(get_db)):
    """
    Membuat konfigurasi hardware baru
    """
    db_config = models.HardwareConfig(**config.dict())
    db.add(db_config)
    db.commit()
    db.refresh(db_config)
    return db_config


@router.get("/{config_id}", response_model=HardwareConfig)
async def get_hardware_config(config_id: int, db: Session = Depends(get_db)):
    """
    Mendapatkan konfigurasi hardware berdasarkan ID
    """
    config = db.query(models.HardwareConfig).filter(models.HardwareConfig.id == config_id).first()
    if not config:
        raise HTTPException(status_code=404, detail="Hardware configuration not found")
    return config


@router.put("/{config_id}", response_model=HardwareConfig)
async def update_hardware_config(config_id: int, config_update: HardwareConfigUpdate, db: Session = Depends(get_db)):
    """
    Memperbarui konfigurasi hardware
    """
    config = db.query(models.HardwareConfig).filter(models.HardwareConfig.id == config_id).first()
    if not config:
        raise HTTPException(status_code=404, detail="Hardware configuration not found")
    
    update_data = config_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(config, field, value)
    
    db.commit()
    db.refresh(config)
    return config


@router.delete("/{config_id}")
async def delete_hardware_config(config_id: int, db: Session = Depends(get_db)):
    """
    Menghapus konfigurasi hardware
    """
    config = db.query(models.HardwareConfig).filter(models.HardwareConfig.id == config_id).first()
    if not config:
        raise HTTPException(status_code=404, detail="Hardware configuration not found")
    
    db.delete(config)
    db.commit()
    return {"message": "Hardware configuration deleted successfully"}


@router.post("/apply/{config_id}")
async def apply_hardware_config(config_id: int, db: Session = Depends(get_db)):
    """
    Menerapkan konfigurasi hardware ke sistem
    """
    config = db.query(models.HardwareConfig).filter(models.HardwareConfig.id == config_id).first()
    if not config:
        raise HTTPException(status_code=404, detail="Hardware configuration not found")
    
    # Dalam implementasi nyata, ini akan menerapkan konfigurasi ke sistem
    # seperti mengatur perangkat yang digunakan untuk tugas AI dan rendering
    
    return {
        "message": "Hardware configuration applied successfully",
        "config_id": config_id,
        "config_name": config.config_name
    }