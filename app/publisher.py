"""Publisher — SADECE BİLGİSAYARA KAYDET (Sosyal medya API'si YOK)
YouTube/TikTok/Instagram entegre etmek istersen burayı genişlet.
"""
import json
from pathlib import Path
from typing import List, Optional

def publish(
    project_path: str,
    story: str,
    video_path: str,
    title: str,
    topic: str = "",
    platforms: List[str] = None,
    thumbnail_path: Optional[str] = None,
    log=None
) -> dict:
    """
    Videoyu ve metadata'yı proje klasörüne kaydet.
    Sosyal medyaya YÜKLEMEZ — sadece local kayıt.
    """
    if platforms is None:
        platforms = ["youtube", "tiktok", "instagram"]

    # Metadata oluştur
    tags = ["shorts", "viral", "trending"] + topic.lower().split()[:3]
    tags = list(set(tags))[:15]

    metadata = {
        "title": title,
        "description": f"{title}\n\n{story[:300]}...\n\n🔔 Abone olmayı unutmayın!",
        "tags": tags,
        "platforms": platforms,
        "video_path": video_path,
        "thumbnail_path": thumbnail_path,
        "note": "Sosyal medya upload devre dışı — sadece local kayıt"
    }

    # Publish klasörüne kaydet
    publish_dir = Path(project_path) / "publish"
    publish_dir.mkdir(parents=True, exist_ok=True)

    with open(publish_dir / "metadata.json", "w", encoding="utf8") as f:
        json.dump(metadata, f, ensure_ascii=False, indent=2)

    with open(publish_dir / "title.txt", "w", encoding="utf8") as f:
        f.write(title)

    with open(publish_dir / "description.txt", "w", encoding="utf8") as f:
        f.write(metadata["description"])

    with open(publish_dir / "tags.txt", "w", encoding="utf8") as f:
        f.write(", ".join(tags))

    # Sonuçları kaydet (tüm platformlar "skipped")
    results = {}
    for platform in platforms:
        results[platform] = {
            "success": False,
            "status": "SKIPPED",
            "url": None,
            "error": "Sosyal medya upload devre dışı. "
                     "Aktif etmek için app/publisher.py'yi düzenleyin."
        }
        if log:
            log(f"Publish [{platform.upper()}]", "skipped", "Sadece local kayıt")

    with open(publish_dir / "results.json", "w", encoding="utf8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print(f"\n📁 Tüm dosyalar kaydedildi: {publish_dir}")
    print(f"   🎬 Video: {video_path}")
    print(f"   📝 Başlık: {title}")
    print(f"   🏷️ Etiketler: {', '.join(tags)}")
    print(f"\n💡 Sosyal medyaya yüklemek için app/publisher.py'yi düzenleyin.")

    return results
