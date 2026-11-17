"""Batch worker"""
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Callable, Optional
from app.pipeline import run_single_pipeline

def run_batch(topics: List[str], platforms: List[str] = None,
              max_workers: int = 2, log_callback: Optional[Callable] = None) -> List[dict]:
    results = []
    total = len(topics)
    if log_callback:
        log_callback("Batch", "started", f"{total} video, {max_workers} workers")

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        future_to_topic = {
            executor.submit(run_single_pipeline, topic, platforms, log_callback): topic
            for topic in topics
        }
        for i, future in enumerate(as_completed(future_to_topic)):
            topic = future_to_topic[future]
            try:
                result = future.result()
                results.append(result)
                status = "SUCCESS" if result.get("success") else "FAILED"
                if log_callback:
                    log_callback(f"Batch [{i+1}/{total}]", status, topic[:40])
            except Exception as e:
                results.append({"success": False, "topic": topic, "error": str(e)})
                if log_callback:
                    log_callback(f"Batch [{i+1}/{total}]", "crashed", str(e)[:100])

    success_count = sum(1 for r in results if r.get("success"))
    if log_callback:
        log_callback("Batch", "completed", f"{success_count}/{total} başarılı")
    return results
