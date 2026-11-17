# 🎬 RevolutionAI V2 — Sadece Local Çalışan Versiyon

API key, Ollama, ComfyUI olmadan hemen çalıştırıp test edebileceğin versiyon.
Sosyal medya upload YOK — sadece bilgisayara kaydeder.

## 🚀 Hemen Başla

```bash
# 1. Bağımlılıkları yükle (sadece 3 paket!)
pip install moviepy pillow numpy

# 2. Çalıştır — hiçbir ayar gerekmez!
python main.py

# 3. Veya kendi konunu ver
python main.py --topic "Tarihteki en büyük sırlar"
```

## 📂 Batch Mod (20-25 Video)

```bash
# topics.txt oluştur
cat > topics.txt <<EOF
Uzayın derinliklerindeki gizemler
Tarihteki kayıp medeniyetler
Geleceğin teknolojileri
Doğanın gizli güçleri
Bilinmeyen hayvan türleri
EOF

# 5 video üret (2 paralel worker)
python main.py --batch topics.txt --count 5 --workers 2
```

## 📁 Çıktı Yapısı

```
projects/
└── rev_20260725_005030/
    ├── images/
    │   ├── scene_001.png
    │   ├── scene_002.png
    │   ├── scene_003.png
    │   ├── scene_004.png
    │   └── scene_005.png
    ├── audio/
    │   └── narration.mp3
    ├── video/
    │   ├── shorts_raw.mp4      ← Ham video
    │   └── shorts_raw_final.mp4 ← Post-processed (FFmpeg varsa)
    ├── publish/
    │   ├── metadata.json        ← Başlık, açıklama, etiketler
    │   ├── title.txt
    │   ├── description.txt
    │   ├── tags.txt
    │   ├── thumb.jpg            ← Thumbnail
    │   └── results.json         ← Platform durumları (hepsi skipped)
    ├── character.json
    └── story.json               ← Tüm pipeline verisi
```

## ⚙️ Sonraki Adımlar

### 1. Gerçek AI Entegrasyonu
- **Görseller**: `app/image_generator.py`'de PIL yerine ComfyUI API çağrısı ekle
- **Ses**: `app/tts.py`'ye Edge-TTS (ücretsiz) veya ElevenLabs ekle
- **Hikaye**: `app/agents/` klasöründe Ollama/OpenAI entegrasyonu ekle

### 2. Sosyal Medya Upload
- `app/publisher.py`'de `YouTubeUploader`, `TikTokUploader`, `InstagramUploader` sınıflarını aktif et
- API key'leri `.env` dosyasına ekle

### 3. FFmpeg (Opsiyonel ama önerilir)
```bash
# Windows: https://ffmpeg.org/download.html
# Mac: brew install ffmpeg
# Linux: sudo apt install ffmpeg
```
FFmpeg olmadan da çalışır ama post-processing (60fps, color grade) atlanır.

## 🎯 Bu Versiyonda Neler Var?

| Özellik | Durum |
|---------|-------|
| 1080×1920 60fps video | ✅ |
| Ken Burns efekti | ✅ |
| 5 sahneli otomatik storyboard | ✅ |
| Placeholder görseller (PIL) | ✅ |
| Metadata üretimi (başlık, açıklama, etiket) | ✅ |
| Thumbnail çıkarma | ✅ |
| Batch 20-25 video | ✅ |
| Paralel worker | ✅ |
| Hata yönetimi + state recovery | ✅ |
| FFmpeg post-processing | ✅ (FFmpeg varsa) |
| YouTube upload | ❌ (manuel aktif et) |
| TikTok upload | ❌ (manuel aktif et) |
| Instagram upload | ❌ (manuel aktif et) |
| Gerçek AI görselleri | ❌ (ComfyUI entegre et) |
| Gerçek TTS sesi | ❌ (Edge-TTS entegre et) |
