def build_prompts(storyboard: list, character: dict) -> list:
    base = character.get("style_prompt", "detailed character")
    prompts = []
    for scene in storyboard:
        prompt = (
            f"{base}, {scene['mood']} atmosphere, {scene['camera']}, "
            f"cinematic composition, dramatic lighting, 8k uhd, highly detailed, "
            f"scene: {scene['description'][:80]}"
        )
        prompts.append(prompt)
    return prompts
