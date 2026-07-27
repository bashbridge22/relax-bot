"""
bot.py
Main orchestrator. One call to main() = one full video generated + uploaded.
Run this 3x/day via cron / GitHub Actions (see .github/workflows/publish.yml).

Env vars used:
    YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN   (required for upload)
    DRY_RUN=1                                          (skip the actual upload,
                                                         just generate files --
                                                         useful for testing)
    PRIVACY_STATUS=public|unlisted|private             (default: public)
"""

import os
import sys
import tempfile
import traceback

from audio_gen import generate as generate_audio
from video_gen import generate_background, build_video
from content_library import pick_sound_type, pick_duration_hours, build_metadata


def run_once(work_dir=None):
    work_dir = work_dir or tempfile.mkdtemp(prefix="relaxbot_")

    sound_type = pick_sound_type()
    hours = pick_duration_hours()
    duration_sec = hours * 3600

    meta = build_metadata(sound_type, hours)
    print(f"[bot] Selected: {sound_type}, {hours}h -> '{meta['title']}'")

    audio_path = os.path.join(work_dir, "audio.wav")
    image_path = os.path.join(work_dir, "bg.png")
    video_path = os.path.join(work_dir, "final.mp4")

    print("[bot] Generating audio...")
    generate_audio(sound_type, duration_sec, audio_path)

    print("[bot] Generating background image...")
    generate_background(image_path, theme=sound_type, label=meta["display_name"])

    print("[bot] Rendering video (this can take a while for long durations)...")
    build_video(audio_path, image_path, video_path, duration_sec=duration_sec)

    if os.environ.get("DRY_RUN") == "1":
        print(f"[bot] DRY_RUN set -- skipping upload. File at {video_path}")
        return {"status": "dry_run", "video_path": video_path, "meta": meta}

    print("[bot] Uploading to YouTube...")
    from youtube_uploader import upload_video  # imported here so DRY_RUN works w/o creds
    privacy = os.environ.get("PRIVACY_STATUS", "public")
    video_id = upload_video(
        video_path,
        title=meta["title"],
        description=meta["description"],
        tags=meta["tags"],
        privacy_status=privacy,
    )

    return {"status": "uploaded", "video_id": video_id, "meta": meta}


def main():
    try:
        result = run_once()
        print("[bot] Done:", result.get("status"))
        return 0
    except Exception:
        print("[bot] FAILED:", file=sys.stderr)
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
