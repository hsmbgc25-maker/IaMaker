def create_storyboard(parts: list, character: dict) -> list:
    storyboard = []
    moods = ["epic", "mysterious", "dramatic", "shocking", "inspiring"]
    cameras = ["wide shot", "medium shot", "close-up", "overhead", "tracking"]
    for i, part in enumerate(parts):
        storyboard.append({
            "scene_no": i + 1,
            "description": part,
            "mood": moods[i % len(moods)],
            "camera": cameras[i % len(cameras)],
        })
    return storyboard
