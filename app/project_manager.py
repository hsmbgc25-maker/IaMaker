"""Proje klasörü oluştur"""
from datetime import datetime
from pathlib import Path
from app.config import PROJECTS_DIR

def create_project(prefix="rev") -> Path:
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    project_dir = PROJECTS_DIR / f"{prefix}_{timestamp}"
    for sub in ["images", "audio", "video", "publish"]:
        (project_dir / sub).mkdir(parents=True, exist_ok=True)
    return project_dir
