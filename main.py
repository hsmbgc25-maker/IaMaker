"""RevolutionAI V2 — Interaktif Menü + CLI
Kullanım:
    python main.py              → Interaktif menü açar
    python main.py --topic "..." → Direkt çalıştırır
    python main.py --batch ...   → Batch mod
"""
import argparse
import sys
import os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from app.pipeline import run_single_pipeline
from app.worker import run_batch
from app.queue import add_job, load_jobs


def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def print_banner():
    banner = r"""
    ╔══════════════════════════════════════════════════════════════╗
    ║                                                              ║
    ║     ██████╗ ███████╗██╗   ██╗ ██████╗ ██╗     ███████╗      ║
    ║     ██╔══██╗██╔════╝██║   ██║██╔═══██╗██║     ██╔════╝      ║
    ║     ██████╔╝█████╗  ██║   ██║██║   ██║██║     █████╗        ║
    ║     ██╔══██╗██╔══╝  ╚██╗ ██╔╝██║   ██║██║     ██╔══╝        ║
    ║     ██║  ██║███████╗ ╚████╔╝ ╚██████╔╝███████╗███████╗      ║
    ║     ╚═╝  ╚═╝╚══════╝  ╚═══╝   ╚═════╝ ╚══════╝╚══════╝      ║
    ║                                                              ║
    ║              🤖 AI VIDEO GENERATOR V2 🤖                     ║
    ║                                                              ║
    ╚══════════════════════════════════════════════════════════════╝
    """
    print(banner)


def print_menu():
    print("""
    ┌─────────────────────────────────────────┐
    │  📋 ANA MENÜ                            │
    ├─────────────────────────────────────────┤
    │  [1] 🎬 Tek Video Üret                  │
    │  [2] 📦 Batch Video Üret (20-25 adet)   │
    │  [3] 📥 Kuyruğa İş Ekle                 │
    │  [4] 📊 Kuyruk Durumunu Gör             │
    │  [5] 🚀 Demo Çalıştır (Test)            │
    │  [6] ⚙️  Ayarlar                        │
    │  [7] ❌ Çıkış                           │
    └─────────────────────────────────────────┘
    """)


def log_callback(step, status, detail=""):
    icons = {"running": "⏳", "done": "✅", "failed": "❌", "warning": "⚠️", 
             "started": "🚀", "completed": "🎉", "skipped": "⏭️", "idle": "💤"}
    icon = icons.get(status.lower(), "ℹ️")
    print(f"   {icon} [{status.upper():8}] {step:25} {detail}")


def menu_single_video():
    """Tek video üret."""
    clear_screen()
    print("═" * 60)
    print("   🎬 TEK VIDEO ÜRET")
    print("═" * 60)
    topic = input("📝 Video konusu nedir?> ").strip()

    if not topic:
        print("   ⚠️ Konu boş olamaz!")
        input("   Devam etmek için Enter'a bas...")
        return

    platforms = input("   📱 Platformlar (youtube,tiktok,instagram) [Enter=hepsi]:> ").strip()
    if not platforms:
        platforms = ["youtube", "tiktok", "instagram"]
    else:
        platforms = [p.strip() for p in platforms.split(",")]

    print(f"   🚀 '{topic[:50]}...' için video üretiliyor...")

    result = run_single_pipeline(topic, platforms=platforms, log_callback=log_callback)

    print("" + "═" * 60)
    if result["success"]:
        print("   ✅ VİDEO BAŞARIYLA ÜRETİLDİ!")
        print("═" * 60)
        print(f"   📁 Proje: {result.get('project')}")
        print(f"   🎬 Video: {result.get('final_video')}")
        print(f"   🖼️  Thumbnail: {result.get('thumbnail_path')}")
        print(f"   📝 Başlık: {result.get('title')}")
        print(f"📂 Tüm dosyalar proje klasöründe.")
    else:
        print("   ❌ HATA OLUŞTU!")
        print("═" * 60)
        print(f"   {result.get('error', 'Bilinmeyen hata')[:300]}")

    input("   Ana menüye dönmek için Enter'a bas...")   


def menu_batch():
    """Batch video üret."""
    clear_screen()
    print("═" * 60)
    print("   📦 BATCH VIDEO ÜRET (20-25 Adet)")
    print("═" * 60)

    print("""
   📋 Konuları nasıl gireceksiniz?

   [1] 📝 Dosyadan oku (topics.txt)
   [2] ✏️  Manuel gir (her satır bir konu)
   [3] 🔙 Geri dön
    """)

    choice = input("   > ").strip()

    topics = []
    if choice == "1":
        filepath = input("   📁 Dosya yolu [topics.txt]:> ").strip() or "topics.txt"
        if not Path(filepath).exists():
            print(f"   ❌ Dosya bulunamadı: {filepath}")
            input("   Devam etmek için Enter'a bas...")
            return
        with open(filepath, "r", encoding="utf8") as f:
            topics = [line.strip() for line in f if line.strip()]

    elif choice == "2":
        print("   ✏️  Konuları girin (boş satır = bitir):")
        while True:
            line = input("   > ").strip()
            if not line:
                break
            topics.append(line)
    else:
        return

    if not topics:
        print("   ⚠️ Hiç konu girilmedi!")
        input("   Devam etmek için Enter'a bas...")
        return

    count = input(f" 🔢 Kaç video üretilsin? [1-{len(topics)}]:> ").strip()
    count = int(count) if count.isdigit() else len(topics)
    count = min(count, len(topics))

    workers = input("   ⚙️  Paralel worker sayısı [2]:> ").strip()
    workers = int(workers) if workers.isdigit() else 2

    print(f"🚀 {count} video üretiliyor ({workers} worker)...")

    results = run_batch(topics[:count], max_workers=workers, log_callback=log_callback)

    success = sum(1 for r in results if r.get("success"))
    print("" + "═" * 60)
    print(f"   ✅ TAMAMLANDI: {success}/{count} başarılı")
    print("═" * 60)

    for r in results:
        icon = "✅" if r.get("success") else "❌"
        topic_short = r['topic'][:45] + "..." if len(r['topic']) > 45 else r['topic']
        if r.get("success"):
            print(f"   {icon} {topic_short}")
            print(f"      → {r.get('final_video', 'N/A')}")
        else:
            print(f"   {icon} {topic_short}")
            print(f"      → Hata: {r.get('error', 'Bilinmeyen')[:60]}")

    input("Ana menüye dönmek için Enter'a bas...")


def menu_queue_add():
    """Kuyruğa iş ekle."""
    clear_screen()
    print("═" * 60)
    print("   📥 KUYRUĞA İŞ EKLE")
    print("═" * 60)

    topic = input("📝 Video konusu:> ").strip()
    if not topic:
        print("   ⚠️ Konu boş olamaz!")
        input("   Devam etmek için Enter'a bas...")
        return

    priority = input("   ⭐ Öncelik (0-10) [0]:> ").strip()
    priority = int(priority) if priority.isdigit() else 0

    job_id = add_job(topic, priority=priority)
    print(f"✅ Kuyruğa eklendi! Job ID: {job_id}")
    print(f"   💡 Worker çalıştırarak işleme alabilirsiniz.")
    input("   Ana menüye dönmek için Enter'a bas...")



def menu_queue_status():
    """Kuyruk durumunu göster."""
    clear_screen()
    print("═" * 60)
    print("   📊 KUYRUK DURUMU")
    print("═" * 60)

    jobs = load_jobs()
    if not jobs:
        print("💤 Kuyruk boş.")
    else:
        print(f"Toplam iş: {len(jobs)}")
        print("   {" + "-" * 56 + "}")
        print(f"   {'ID':<10} {'Durum':<12} {'Öncelik':<10} {'Konu':<20}")
        print("   {" + "-" * 56 + "}")

        for job in jobs[-10:]:  # Son 10 iş
            status_icons = {
                "pending": "⏳", "running": "🔄", "completed": "✅",
                "failed": "❌", "skipped": "⏭️"
            }
            icon = status_icons.get(job.get("status", "pending"), "❓")
            topic_short = job['topic'][:18] + "..." if len(job['topic']) > 18 else job['topic']
            print(f"   {job['id']:<10} {icon} {job.get('status', 'pending'):<10} {job.get('priority', 0):<10} {topic_short:<20}")

    input("   Ana menüye dönmek için Enter'a bas...")


def menu_demo():
    """Demo çalıştır."""
    clear_screen()
    print("═" * 60)
    print("   🚀 DEMO ÇALIŞTIR (Test)")
    print("═" * 60)
    print("Bu demo otomatik bir konu ile video üretir.")
    print("   Hiçbir ayar gerekmez!")

    topic = "Uzayın derinliklerindeki gizemler ve keşfedilmemiş gezegenler"
    print(f"   📝 Konu: {topic}")

    result = run_single_pipeline(topic, log_callback=log_callback)

    print("" + "═" * 60)
    if result["success"]:
        print("   ✅ DEMO BAŞARILI!")
        print("═" * 60)
        print(f"   📁 Proje: {result.get('project')}")
        print(f"   🎬 Video: {result.get('final_video')}")
        print(f"🎉 Her şey çalışıyor! Artık kendi konularınızla deneyebilirsiniz.")
    else:
        print("   ❌ DEMO BAŞARISIZ!")
        print("═" * 60)
        print(f"   {result.get('error', 'Bilinmeyen hata')[:300]}")

    input("Ana menüye dönmek için Enter'a bas...")


def menu_settings():
    """Ayarlar menüsü."""
    clear_screen()
    print("═" * 60)
    print("   ⚙️  AYARLAR")
    print("═" * 60)
    print("""
   [1] 📁 Projeler klasörünü aç
   [2] 🗑️  Eski projeleri temizle
   [3] 📋 Gereksinimleri kontrol et
   [4] 🔙 Geri dön
    """)

    choice = input("   > ").strip()

    if choice == "1":
        from app.config import PROJECTS_DIR
        path = str(PROJECTS_DIR.absolute())
        print(f"📁 Projeler: {path}")
        if os.name == "nt":
            os.startfile(path)
        else:
            print(f"   💡 Manuel açın: {path}")

    elif choice == "2":
        from app.config import PROJECTS_DIR
        confirm = input("   ⚠️ Tüm projeler silinecek! Emin misin? (evet/hayır):> ").strip().lower()
        if confirm == "evet":
            import shutil
            count = 0
            for item in PROJECTS_DIR.iterdir():
                if item.is_dir():
                    shutil.rmtree(item)
                    count += 1
            print(f"   ✅ {count} proje silindi.")
        else:
            print("   ❌ İptal edildi.")

    elif choice == "3":
        print("📋 Gereksinim kontrolü:")
        deps = ["moviepy", "pillow", "numpy"]
        for dep in deps:
            try:
                __import__(dep)
                print(f"   ✅ {dep}")
            except ImportError:
                print(f"   ❌ {dep} — pip install {dep}")

        # FFmpeg kontrolü
        import subprocess
        try:
            result = subprocess.run(["ffmpeg", "-version"], capture_output=True, text=True)
            if result.returncode == 0:
                version = result.stdout.split("\n")[0]
                print(f"   ✅ FFmpeg: {version[:40]}")
            else:
                print(f"   ❌ FFmpeg bulunamadı")
        except FileNotFoundError:
            print(f"   ❌ FFmpeg bulunamadı — https://ffmpeg.org/download.html")

    input("Ana menüye dönmek için Enter'a bas...")
   


def interactive_menu():
    """Ana interaktif menü döngüsü."""
    while True:
        clear_screen()
        print_banner()
        print_menu()

        choice = input("   Seçiminiz [1-7]: ").strip()

        if choice == "1":
            menu_single_video()
        elif choice == "2":
            menu_batch()
        elif choice == "3":
            menu_queue_add()
        elif choice == "4":
            menu_queue_status()
        elif choice == "5":
            menu_demo()
        elif choice == "6":
            menu_settings()
        elif choice == "7":
            clear_screen()
            print("""
    ╔══════════════════════════════════════════════════════════════╗
    ║                                                              ║
    ║              👋 GÖRÜŞMEK ÜZERE!                              ║
    ║                                                              ║
    ╚══════════════════════════════════════════════════════════════╝
            """)
            sys.exit(0)
        else:
            print("   ⚠️ Geçersiz seçim!")
            input("   Devam etmek için Enter'a bas...")


def main():
    parser = argparse.ArgumentParser(description="RevolutionAI V2")
    parser.add_argument("--topic", type=str, help="Video konusu (direkt çalıştır)")
    parser.add_argument("--batch", type=str, help="Konu listesi dosyası")
    parser.add_argument("--count", type=int, default=1, help="Kaç video")
    parser.add_argument("--workers", type=int, default=2, help="Worker sayısı")
    parser.add_argument("--menu", action="store_true", help="İnteraktif menüyü aç")

    args = parser.parse_args()

    # Hiç argüman yoksa veya --menu varsa interaktif menü aç
    if args.menu or len(sys.argv) == 1:
        interactive_menu()
        return

    # CLI modu
    def log(step, status, detail=""):
        icons = {"running": "⏳", "done": "✅", "failed": "❌", "warning": "⚠️"}
        print(f"   {icons.get(status.lower(), 'ℹ️')} [{status.upper():8}] {step:25} {detail}")

    if args.batch:
        with open(args.batch, "r", encoding="utf8") as f:
            topics = [line.strip() for line in f if line.strip()]
        print(f"🚀 Batch: {len(topics[:args.count])} video, {args.workers} worker\n")
        results = run_batch(topics[:args.count], max_workers=args.workers, log_callback=log)
        success = sum(1 for r in results if r.get("success"))
        print(f"\n✅ {success}/{len(topics[:args.count])} başarılı")

    elif args.topic:
        print(f"🚀 Tekli: {args.topic}\n")
        result = run_single_pipeline(args.topic, log_callback=log)
        if result["success"]:
            print(f"\n✅ Video: {result.get('final_video')}")
        else:
            print(f"\n❌ Hata: {result.get('error', 'Bilinmeyen')[:200]}")


if __name__ == "__main__":
    main()