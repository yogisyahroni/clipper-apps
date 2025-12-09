from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
from datetime import datetime


class ProjectBase(BaseModel):
    name: str
    status: str = "DRAFT"


class ProjectCreate(ProjectBase):
    pass


class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    status: Optional[str] = None


class Project(ProjectBase):
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class SourceMediaBase(BaseModel):
    project_id: int
    file_path: str
    file_hash: str
    metadata: Dict[str, Any]


class SourceMediaCreate(SourceMediaBase):
    pass


class SourceMedia(SourceMediaBase):
    id: int
    proxy_path: Optional[str] = None
    audio_path: Optional[str] = None
    thumbnail_path: Optional[str] = None
    
    class Config:
        from_attributes = True


class TranscriptDataBase(BaseModel):
    source_media_id: int
    language: str
    model_used: str
    content: List[Dict[str, Any]]


class TranscriptDataCreate(TranscriptDataBase):
    pass


class TranscriptData(TranscriptDataBase):
    id: int
    
    class Config:
        from_attributes = True


class ClipBase(BaseModel):
    project_id: int
    title: str
    start_time: float
    end_time: float
    aspect_ratio: str = "9:16"
    layout_mode: str = "FACE_TRACKING"


class ClipCreate(ClipBase):
    pass


class ClipUpdate(BaseModel):
    title: Optional[str] = None
    start_time: Optional[float] = None
    end_time: Optional[float] = None
    aspect_ratio: Optional[str] = None
    layout_mode: Optional[str] = None


class Clip(ClipBase):
    id: int
    render_status: int = 0  # 0=Pending, 1=Rendering, 2=Done
    
    class Config:
        from_attributes = True


class SubtitleSettingsBase(BaseModel):
    clip_id: int
    font_family: str = "Arial"
    font_size: int = 24
    primary_color: str = "#FFFFFF"
    highlight_color: str = "#FFFF00"
    is_uppercase: bool = False
    max_chars_per_line: int = 30


class SubtitleSettingsCreate(SubtitleSettingsBase):
    pass


class SubtitleSettings(SubtitleSettingsBase):
    id: int
    
    class Config:
        from_attributes = True


class SubtitleSettingsUpdate(BaseModel):
    font_family: Optional[str] = None
    font_size: Optional[int] = None
    primary_color: Optional[str] = None
    highlight_color: Optional[str] = None
    is_uppercase: Optional[bool] = None
    max_chars_per_line: Optional[int] = None


class HardwareConfigBase(BaseModel):
    config_name: str
    ai_device_id: Optional[str] = None
    render_device_id: Optional[str] = None
    max_parallel_workers: int = 4
    vram_limit_gb: float = 8.0


class HardwareConfigCreate(HardwareConfigBase):
    pass


class HardwareConfigUpdate(BaseModel):
    config_name: Optional[str] = None
    ai_device_id: Optional[str] = None
    render_device_id: Optional[str] = None
    max_parallel_workers: Optional[int] = None
    vram_limit_gb: Optional[float] = None


class HardwareConfig(HardwareConfigBase):
    id: int
    
    class Config:
        from_attributes = True