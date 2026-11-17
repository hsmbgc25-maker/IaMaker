"""Basit JSON kuyruk"""
import json
from pathlib import Path
from typing import List, Dict, Any
from app.config import BASE_DIR

JOBS_FILE = BASE_DIR / "queue" / "jobs.json"
JOBS_FILE.parent.mkdir(exist_ok=True)

def load_jobs() -> List[Dict[str, Any]]:
    if not JOBS_FILE.exists():
        return []
    with open(JOBS_FILE, "r", encoding="utf8") as f:
        return json.load(f)

def save_jobs(jobs: List[Dict[str, Any]]):
    with open(JOBS_FILE, "w", encoding="utf8") as f:
        json.dump(jobs, f, ensure_ascii=False, indent=2)

def add_job(topic: str, platforms: List[str] = None, priority: int = 0) -> str:
    import uuid
    jobs = load_jobs()
    job_id = str(uuid.uuid4())[:8]
    from datetime import datetime
    job = {
        "id": job_id,
        "topic": topic,
        "platforms": platforms or ["youtube", "tiktok", "instagram"],
        "priority": priority,
        "status": "pending",
        "created_at": datetime.now().isoformat(),
    }
    jobs.append(job)
    save_jobs(jobs)
    return job_id
