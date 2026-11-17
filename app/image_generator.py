"""Görsel üretimi — PIL ile placeholder (ComfyUI entegre edilebilir)"""
from pathlib import Path
from typing import List
from app.comfy import generete_image 
import random

def create_images(prompts: List[str], output_dir: str, log=None) -> List[str]:
    """
    Her prompt için renkli placeholder görsel oluşturur.
    ComfyUI entegre etmek istersen burayı değiştir.
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    paths = []

    # Güzel renk paleti
    colors = [
        (25, 25, 40), (40, 25, 25), (25, 40, 25),
        (30, 30, 50), (50, 30, 30), (30, 50, 30),
        (20, 35, 45), (45, 20, 35), (35, 45, 20),
    ]

    for i, prompt in enumerate(prompts):
        img = Image.new("RGB", (512, 768), color=colors[i % len(colors)])
        draw = ImageDraw.Draw(img)

        # Gradient efekti (basit)
        for y in range(768):
            r = int(colors[i % len(colors)][0] + (y / 768) * 30)
            g = int(colors[i % len(colors)][1] + (y / 768) * 20)
            b = int(colors[i % len(colors)][2] + (y / 768) * 40)
            draw.line([(0, y), (512, y)], fill=(r, g, b))

        # Sahne numarası
        try:
            font = ImageFont.truetype("arial.ttf", 40)
        except:
            font = ImageFont.load_default()

        text = f"Scene {i+1}"
        bbox = draw.textbbox((0, 0), text, font=font)
        text_w = bbox[2] - bbox[0]
        text_h = bbox[3] - bbox[1]
        x = (512 - text_w) // 2
        y = (768 - text_h) // 2

        draw.text((x+2, y+2), text, fill=(0, 0, 0), font=font)
        draw.text((x, y), text, fill=(255, 255, 255), font=font)

        # Prompt önizlemesi (küçük)
        small_font = ImageFont.load_default()
        preview = prompt[:60] + "..."
        draw.text((20, 700), preview, fill=(200, 200, 200), font=small_font)

        path = output_dir / f"scene_{i+1:03d}.png"
        img.save(path, "PNG")
        paths.append(str(path))

        if log:
            log(f"Image [{i+1}/{len(prompts)}]", "done", str(path.name))

    return paths
