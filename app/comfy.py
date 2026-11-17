import json
import uuid
import requests
import time
import os

COMFY_URL = "http://127.0.0.1:8188"
COMFY_OUTPUT = r"C:\AI\ComfyUI\output"
WORKFLOW = "workflows/txt2img.json"


def generate_image(prompt, filename, negative_prompt=None):

    # Workflow'u yükle
    with open(WORKFLOW, "r", encoding="utf-8") as f:
        workflow = json.load(f)

    # Positive Prompt
    workflow["4"]["inputs"]["text"] = prompt

    # Negative Prompt
    if negative_prompt:
        workflow["3"]["inputs"]["text"] = negative_prompt

    # Dosya adı
    workflow["9"]["inputs"]["filename_prefix"] = f"RevolutionAI/{filename}"

    # ComfyUI'ye gönder
    response = requests.post(
        f"{COMFY_URL}/prompt",
        json={
            "prompt": workflow,
            "client_id": str(uuid.uuid4())
        }
    )

    response.raise_for_status()

    prompt_id = response.json()["prompt_id"]

    print(f"🎨 Görsel oluşturuluyor... ({prompt_id})")

    # İş bitene kadar bekle
    while True:

        history = requests.get(
            f"{COMFY_URL}/history/{prompt_id}"
        )

        history.raise_for_status()

        history = history.json()

        if prompt_id in history:

            outputs = history[prompt_id]["outputs"]

            for node in outputs.values():

                if "images" in node:

                    image = node["images"][0]

                    image_path = os.path.join(
                        COMFY_OUTPUT,
                        image["subfolder"],
                        image["filename"]
                    )

                    if os.path.exists(image_path):

                        print(f"✅ Oluşturuldu: {image_path}")

                        return image_path

        time.sleep(1)