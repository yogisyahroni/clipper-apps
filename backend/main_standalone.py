import sys
import os
from pathlib import Path

# Tambahkan path untuk mengakses modul app
sys.path.insert(0, str(Path(__file__).parent))

# Import modul dengan benar
from app.api.v1.routes import hardware, media, ai, rendering, projects, hardware_config, reframing, editing
from app.core.config import settings
from app.database.database import engine, Base
import uvicorn
import asyncio
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Buat tabel database
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="ClipperPro Desktop API",
    description="API untuk aplikasi ClipperPro Desktop",
    version="1.0"
)

# Konfigurasi CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Registrasi routes
app.include_router(hardware.router, prefix="/api/v1", tags=["hardware"])
app.include_router(media.router, prefix="/api/v1", tags=["media"])
app.include_router(ai.router, prefix="/api/v1", tags=["ai"])
app.include_router(rendering.router, prefix="/api/v1", tags=["rendering"])
app.include_router(projects.router, prefix="/api/v1", tags=["projects"])
app.include_router(hardware_config.router, prefix="/api/v1", tags=["hardware_config"])
app.include_router(reframing.router, prefix="/api/v1", tags=["reframing"])
app.include_router(editing.router, prefix="/api/v1", tags=["editing"])

@app.get("/")
async def root():
    return {"message": "ClipperPro Desktop API"}

@app.get("/api/v1/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)