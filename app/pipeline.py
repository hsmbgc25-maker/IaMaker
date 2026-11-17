"""Ana Pipeline — Tüm adımlar birleşik"""
import traceback
from pathlib import Path
from typing import Callable, Optional, List

from app.project_manager import create_project
from app.memory import save_story, save_character
from app.post_processor import post_process_video, create_thumbnail

from app.agents.researcher import research_topic
from app.agents.screenwriter import write_story
from app.agents.character import create_character
from app.agents.story_splitter import split_story
from app.agents.director import create_storyboard
from app.agents.prompt_engineer import build_prompts
from app.agents.title import create_title
from app.agents.image_critic import review_images

from app.image_generator import create_images
from app.tts import ses_uret
from app.video import video_olustur
from app.publisher import publish


def write_log(log_callback, step: str, status: str, detail: str = ""):
    msg = f"[{status.upper():8}] {step:20} {detail}"
    print(msg)
    if log_callback:
        log_callback(step, status, detail)


def run_single_pipeline(
    topic: str,
    platforms: List[str] = None,
    log_callback: Callable = None,
    project_override: Path = None
) -> dict:
    state = {"success": False, "topic": topic, "error": None}

    try:
        # 1. PROJE
        project = project_override or create_project()
        state["project"] = str(project)
        write_log(log_callback, "Project", "done", str(project.name))

        project_dir = Path(project)
        image_dir = project_dir / "images"
        audio_dir = project_dir / "audio"
        video_dir = project_dir / "video"

        # 2. RESEARCH
        write_log(log_callback, "Research", "running")
        research = research_topic(topic)
        write_log(log_callback, "Research", "done", f"{len(research)} chars")
        state["research"] = research

        # 3. STORY
        write_log(log_callback, "Story", "running")
        story = write_story(research)
        write_log(log_callback, "Story", "done", f"{len(story)} chars")
        state["story"] = story

        # 4. CHARACTER
        write_log(log_callback, "Character", "running")
        character = create_character(story)
        save_character(character, project_dir / "character.json")
        write_log(log_callback, "Character", "done", character.get("name", "N/A"))
        state["character"] = character

        # 5. SPLIT
        write_log(log_callback, "Story Splitter", "running")
        parts = split_story(story)
        write_log(log_callback, "Story Splitter", "done", f"{len(parts)} parts")
        state["parts"] = parts

        # 6. STORYBOARD
        write_log(log_callback, "Storyboard", "running")
        storyboard = create_storyboard(parts, character)
        write_log(log_callback, "Storyboard", "done", f"{len(storyboard)} scenes")
        state["storyboard"] = storyboard

        # 7. PROMPTS
        write_log(log_callback, "Prompt Engineer", "running")
        prompts = build_prompts(storyboard, character)
        write_log(log_callback, "Prompt Engineer", "done", f"{len(prompts)} prompts")
        state["prompts"] = prompts

        # 8. IMAGES
        write_log(log_callback, "Image Generation", "running")
        image_paths = create_images(prompts, str(image_dir), log=log_callback)
        write_log(log_callback, "Image Generation", "done", f"{len(image_paths)} images")
        state["image_paths"] = image_paths

        # 9. IMAGE CRITIC
        write_log(log_callback, "Image Critic", "running")
        review = review_images(image_paths, prompts)
        write_log(log_callback, "Image Critic", "done", review.get("verdict", "OK"))

        # 10. TTS
        write_log(log_callback, "TTS", "running")
        audio_path = str(audio_dir / "narration.mp3")
        ses_uret(story, audio_path)
        write_log(log_callback, "TTS", "done", audio_path)
        state["audio_path"] = audio_path

        # 11. VIDEO
        write_log(log_callback, "Video", "running")
        raw_video = str(video_dir / "shorts_raw.mp4")
        video_path = video_olustur(
            image_paths=image_paths,
            audio_path=audio_path,
            output_path=raw_video,
            add_ken_burns=True,
            log=log_callback
        )
        write_log(log_callback, "Video", "done", video_path)
        state["video_path"] = video_path

        # 12. POST-PROCESS
        write_log(log_callback, "Post-Process", "running")
        final_video = post_process_video(video_path)
        write_log(log_callback, "Post-Process", "done", final_video)
        state["final_video"] = final_video

        # 13. THUMBNAIL
        write_log(log_callback, "Thumbnail", "running")
        thumb_path = str(project_dir / "publish" / "thumb.jpg")
        create_thumbnail(final_video, thumb_path)
        write_log(log_callback, "Thumbnail", "done", thumb_path)
        state["thumbnail_path"] = thumb_path

        # 14. TITLE
        write_log(log_callback, "Title", "running")
        title = create_title(story)
        write_log(log_callback, "Title", "done", title)
        state["title"] = title

        # 15. PUBLISH (SADECE LOCAL)
        write_log(log_callback, "Publish", "running")
        publish_results = publish(
            project_path=str(project_dir),
            story=story,
            video_path=final_video,
            title=title,
            topic=topic,
            platforms=platforms,
            thumbnail_path=thumb_path,
            log=log_callback
        )
        state["publish_results"] = publish_results
        write_log(log_callback, "Publish", "done", "Sadece local kayıt")

        # 16. KAYDET
        save_story({
            "topic": topic, "project": str(project_dir),
            "research": research, "story": story,
            "character": character, "parts": parts,
            "storyboard": storyboard, "prompts": prompts,
            "image_paths": image_paths, "audio_path": audio_path,
            "video_path": video_path, "final_video": final_video,
            "thumbnail_path": thumb_path, "title": title,
            "publish_results": publish_results
        }, project_dir / "story.json")

        state["success"] = True
        return state

    except Exception as e:
        error_msg = f"{type(e).__name__}: {str(e)}\n{traceback.format_exc()}"
        write_log(log_callback, "Pipeline", "failed", error_msg[:300])
        state["error"] = error_msg
        if "project" in state:
            save_story(state, Path(state["project"]) / "failed_state.json")
        return state


def run_pipeline(topic: str, log=None):
    """Eski API uyumlu."""
    return run_single_pipeline(topic, log_callback=log)
