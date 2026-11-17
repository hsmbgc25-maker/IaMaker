"""Post-Processing — FFmpeg ile kalite artırma"""
import subprocess
from pathlib import Path
from typing import Optional

def post_process_video(input_path: str, output_path: Optional[str] = None) -> str:
    input_path = Path(input_path)
    if not input_path.exists():
        raise FileNotFoundError(f"Video bulunamadı: {input_path}")

    if output_path is None:
        output_path = input_path.parent / f"{input_path.stem}_final{input_path.suffix}"
    else:
        output_path = Path(output_path)

    output_path.parent.mkdir(parents=True, exist_ok=True)

    cmd = [
        "ffmpeg", "-y", "-i", str(input_path),
        "-vf", "scale=1080:1920:flags=lanczos,eq=brightness=0.02:contrast=1.1:saturation=1.15,unsharp=3:3:1.0:3:3:0.0,minterpolate=\'mi_mode=mci:mc_mode=aobmc:vsbmc=1:fps=60\'",
        "-c:v", "libx264", "-preset", "slow", "-crf", "18",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
        "-af", "loudnorm=I=-14:TP=-1:LRA=11",
        "-movflags", "+faststart",
        str(output_path)
    ]

    print(f"🔧 FFmpeg: {output_path.name}")
    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode != 0:
        print(f"⚠️ FFmpeg hatası (orijinal kullanılıyor): {result.stderr[:200]}")
        return str(input_path)

    print(f"✅ Final video: {output_path}")
    return str(output_path)

def create_thumbnail(video_path: str, output_path: str, time_sec: float = 2.0) -> str:
    cmd = ["ffmpeg", "-y", "-i", video_path, "-ss", str(time_sec), "-vframes", "1", "-q:v", "2", output_path]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode == 0:
        return output_path
    print(f"⚠️ Thumbnail hatası: {result.stderr[:100]}")
    return None
