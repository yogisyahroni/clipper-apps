from pydantic_settings import BaseSettings
from typing import List, Optional


class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "sqlite:///./clipperpro.db"
    
    # API
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "ClipperPro Desktop"
    
    # Security
    SECRET_KEY: str = "09d25e094faa6ca2556c818166b7a9563b93f7099f6f0f4caa6cf63b88e8d3e7"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Hardware
    ALLOWED_ORIGINS: List[str] = ["*"]
    
    # AI Models
    WHISPER_MODEL_SIZE: str = "large"  # tiny, base, small, medium, large
    WHISPER_DEVICE: str = "auto"  # cpu, cuda, auto
    
    # Rendering
    DEFAULT_RENDERING_PRESET: str = "tiktok_1080x1920"
    
    # Hardware acceleration
    ENABLE_NVENC: bool = True
    ENABLE_AMF: bool = True
    ENABLE_VIDEOTOOLBOX: bool = True
    
    # Performance
    MAX_PARALLEL_WORKERS: int = 4
    VRAM_LIMIT_GB: float = 8.0
    
    class Config:
        env_file = ".env"


settings = Settings()