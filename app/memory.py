"""Basit JSON kayıt"""
import json
from pathlib import Path
from app.config import BASE_DIR

MEMORY_DIR = BASE_DIR / "memory"
MEMORY_DIR.mkdir(exist_ok=True)

def save_story(data, path=None):
    if path is None:
        path = MEMORY_DIR / "story.json"
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2, default=str)
    return path

def save_character(data, path=None):
    if path is None:
        path = MEMORY_DIR / "character.json"
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    return path
