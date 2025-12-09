from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .database import Base


class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    status = Column(String, default="DRAFT")  # DRAFT, RENDERED

    # Relationships
    source_media = relationship("SourceMedia", back_populates="project")
    clips = relationship("Clip", back_populates="project")


class SourceMedia(Base):
    __tablename__ = "source_media"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"))
    file_path = Column(String)  # Path absolut file asli
    proxy_path = Column(String)  # Path file proxy cache
    file_hash = Column(String)  # MD5/SHA256 untuk integritas
    media_metadata = Column(JSON)  # Codec, Duration, FPS, Resolution

    # Relationships
    project = relationship("Project", back_populates="source_media")
    transcript_data = relationship("TranscriptData", back_populates="source_media", uselist=False)


class TranscriptData(Base):
    __tablename__ = "transcript_data"

    id = Column(Integer, primary_key=True, index=True)
    source_media_id = Column(Integer, ForeignKey("source_media.id"))
    language = Column(String)
    model_used = Column(String)  # Whisper-Large-v3
    content = Column(JSON)  # Structure: [{start, end, text, speaker, word_confidence}]

    # Relationships
    source_media = relationship("SourceMedia", back_populates="transcript_data")


class Clip(Base):
    __tablename__ = "clips"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"))
    title = Column(String)
    start_time = Column(Float)
    end_time = Column(Float)
    aspect_ratio = Column(String, default="9:16")
    layout_mode = Column(String, default="FACE_TRACKING")  # FACE_TRACKING, CENTER_CROP, SPLIT_SCREEN
    render_status = Column(Integer, default=0)  # 0=Pending, 1=Rendering, 2=Done

    # Relationships
    project = relationship("Project", back_populates="clips")
    subtitle_settings = relationship("SubtitleSettings", back_populates="clip", uselist=False)


class SubtitleSettings(Base):
    __tablename__ = "subtitle_settings"

    id = Column(Integer, primary_key=True, index=True)
    clip_id = Column(Integer, ForeignKey("clips.id"))
    font_family = Column(String, default="Arial")
    font_size = Column(Integer, default=24)
    primary_color = Column(String, default="#FFFFFF")
    highlight_color = Column(String, default="#FFFF00")
    is_uppercase = Column(Boolean, default=False)
    max_chars_per_line = Column(Integer, default=30)

    # Relationships
    clip = relationship("Clip", back_populates="subtitle_settings")


class HardwareConfig(Base):
    __tablename__ = "hardware_configs"

    id = Column(Integer, primary_key=True, index=True)
    config_name = Column(String)
    ai_device_id = Column(String)  # GPU UUID or CPU
    render_device_id = Column(String)  # GPU UUID or CPU
    max_parallel_workers = Column(Integer, default=4)
    vram_limit_gb = Column(Float, default=8.0)