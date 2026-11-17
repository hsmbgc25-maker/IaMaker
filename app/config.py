"""Minimal config — hiçbir API key gerekmez"""
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent
PROJECTS_DIR = BASE_DIR / "projects"
PROJECTS_DIR.mkdir(exist_ok=True)

# Video ayarları
TARGET_WIDTH = 1080
TARGET_HEIGHT = 1920
TARGET_FPS = 60
VIDEO_BITRATE = "8000k"
AUDIO_BITRATE = "192k"
