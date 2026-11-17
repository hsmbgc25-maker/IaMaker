"""Video Montaj — 1080×1920 60fps, Ken Burns efekti"""
from pathlib import Path
from typing import List, Optional
from moviepy import ImageClip, AudioFileClip, concatenate_videoclips, vfx
from app.config import TARGET_WIDTH, TARGET_HEIGHT, TARGET_FPS, VIDEO_BITRATE, AUDIO_BITRATE

def format_image_for_shorts(image_path: str) -> ImageClip:
    clip = ImageClip(image_path)
    orig_w, orig_h = clip.size
    target_ratio = TARGET_WIDTH / TARGET_HEIGHT
    orig_ratio = orig_w / orig_h
    if orig_ratio > target_ratio:
        new_w = int(orig_h * target_ratio)
        x1 = (orig_w - new_w) // 2
        clip = clip.with_effects([vfx.Crop(x1=x1, y1=0, width=new_w, height=orig_h)])
    else:
        new_h = int(orig_w / target_ratio)
        y1 = (orig_h - new_h) // 2
        clip = clip.with_effects([vfx.Crop(x1=0, y1=y1, width=orig_w, height=new_h)])
    clip = clip.resized(new_size=(TARGET_WIDTH, TARGET_HEIGHT))
    return clip

def apply_ken_burns(clip, duration: float, variant_index: int = 0) -> ImageClip:
    variants = ["zoom_in", "zoom_out"]
    variant = variants[variant_index % len(variants)]
    if variant == "zoom_in":
        return clip.resized(lambda t: 1 + 0.08 * (t / duration))
    else:
        return clip.resized(lambda t: 1.08 - 0.08 * (t / duration))

def video_olustur(
    image_paths: List[str],
    audio_path: str,
    output_path: str,
    scene_durations: Optional[List[float]] = None,
    add_ken_burns: bool = True,
    log=None
) -> str:
    if not image_paths:
        raise ValueError("image_paths boş olamaz!")

    audio_path = Path(audio_path)
    if not audio_path.exists():
        raise FileNotFoundError(f"Ses dosyası bulunamadı: {audio_path}")

    audio = AudioFileClip(str(audio_path))
    total_duration = audio.duration
    num_scenes = len(image_paths)

    if scene_durations is None:
        base_duration = total_duration / num_scenes
        scene_durations = [base_duration] * num_scenes
    else:
        total_scene = sum(scene_durations)
        if abs(total_scene - total_duration) > 1.0:
            scale = total_duration / total_scene
            scene_durations = [d * scale for d in scene_durations]

    clips = []
    for i, img_path in enumerate(image_paths):
        img_path = Path(img_path)
        if not img_path.exists():
            if log:
                log(f"Video Scene {i+1}", "warning", f"Atlanıyor: {img_path}")
            continue

        base_clip = format_image_for_shorts(str(img_path))
        duration = scene_durations[i]

        if add_ken_burns:
            base_clip = apply_ken_burns(base_clip, duration, i)

        clip = base_clip.with_duration(duration)
        clips.append(clip)

        if log:
            log(f"Video Scene {i+1}", "done", f"{duration:.2f}s")

    if not clips:
        raise RuntimeError("Hiçbir klip oluşturulamadı!")

    video = concatenate_videoclips(clips, method="compose")
    video = video.with_audio(audio)

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    if log:
        log("Video Render", "running", f"{TARGET_WIDTH}×{TARGET_HEIGHT} @ {TARGET_FPS}fps")

    video.write_videofile(
        str(output_path),
        codec="libx264",
        audio_codec="aac",
        fps=TARGET_FPS,
        bitrate=VIDEO_BITRATE,
        audio_bitrate=AUDIO_BITRATE,
        preset="slow",
        threads=4,
        logger=None
    )

    video.close()
    audio.close()
    for c in clips:
        c.close()

    if log:
        log("Video Render", "done", str(output_path))

    return str(output_path)
