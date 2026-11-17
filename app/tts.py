"""TTS — Şimdilik boş ses (ElevenLabs/Edge-TTS entegre edilebilir)"""
from pathlib import Path

def ses_uret(text: str, output_path: str, voice: str = "tr-TR") -> str:
    """
    Metni sese çevirir.
    Şu an boş bir ses dosyası oluşturur (test için).
    Gerçek TTS entegre etmek için alt kısmı değiştir.
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # TODO: Buraya gerçek TTS entegrasyonu ekle
    # Örnek: Edge-TTS (ücretsiz)
    # import edge_tts, asyncio
    # communicate = edge_tts.Communicate(text, voice="tr-TR-AhmetNeural")
    # asyncio.run(communicate.save(str(output_path)))

    # Şimdilik: MoviePy ile boş ses oluştur (5 saniye)
    from moviepy import AudioClip
    import numpy as np

    duration = max(5.0, len(text) / 15)  # Yaklaşık süre
    silent = AudioClip(lambda t: np.sin(2 * 3.14159 * 440 * t) * 0.001, duration=duration)
    silent.write_audiofile(str(output_path), fps=44100, logger=None)
    silent.close()

    print(f"🎙️ TTS (placeholder): {output_path} ({duration:.1f}s)")
    return str(output_path)
