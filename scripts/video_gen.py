"""
video_gen.py
Combines a static image with a generated audio track into an MP4, looping the
image for the full duration. Also has a fallback image generator (a smooth
vertical gradient with soft "grain") in case you don't supply your own art,
so the pipeline never breaks for lack of a picture.

Usage:
    from video_gen import build_video, generate_background
    generate_background("bg.png", theme="rain")
    build_video("audio.wav", "bg.png", "out.mp4")
"""

import subprocess
import random
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import numpy as np

WIDTH, HEIGHT = 1920, 1080

THEME_PALETTES = {
    "rain": [(30, 38, 55), (18, 22, 34)],
    "heavy_rain": [(22, 28, 42), (10, 12, 20)],
    "rain_thunder": [(20, 22, 34), (8, 8, 14)],
    "ocean_waves": [(20, 55, 70), (10, 25, 40)],
    "fireplace": [(60, 28, 12), (20, 8, 4)],
    "wind": [(45, 55, 60), (20, 26, 32)],
    "brown_noise": [(35, 32, 40), (14, 12, 18)],
}


def generate_background(out_path, theme="rain", label=None):
    """Simple vertical-gradient image with soft grain, themed by color palette.
    Swap this out any time for your own artwork -- build_video() just needs a path."""
    top, bottom = THEME_PALETTES.get(theme, THEME_PALETTES["rain"])
    img = Image.new("RGB", (WIDTH, HEIGHT))
    px = img.load()
    for y in range(HEIGHT):
        ratio = y / HEIGHT
        r = int(top[0] * (1 - ratio) + bottom[0] * ratio)
        g = int(top[1] * (1 - ratio) + bottom[1] * ratio)
        b = int(top[2] * (1 - ratio) + bottom[2] * ratio)
        for x in range(0, WIDTH, 4):  # step for speed, then upscale-safe fill
            px[x, y] = (r, g, b)
            if x + 1 < WIDTH:
                px[x + 1, y] = (r, g, b)
            if x + 2 < WIDTH:
                px[x + 2, y] = (r, g, b)
            if x + 3 < WIDTH:
                px[x + 3, y] = (r, g, b)

    # soft grain for texture (avoids flat-banding look)
    noise = (np.random.normal(0, 6, (HEIGHT, WIDTH, 3))).astype(np.int16)
    arr = np.array(img).astype(np.int16) + noise
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    img = Image.fromarray(arr)
    img = img.filter(ImageFilter.GaussianBlur(radius=1.2))

    if label:
        draw = ImageDraw.Draw(img)
        try:
            font = ImageFont.truetype(
                "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 64
            )
        except Exception:
            font = ImageFont.load_default()
        bbox = draw.textbbox((0, 0), label, font=font)
        w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
        draw.text(
            ((WIDTH - w) / 2, (HEIGHT - h) / 2 - 40),
            label,
            font=font,
            fill=(235, 235, 235),
        )

    img.save(out_path, quality=92)
    return out_path


def build_video(audio_path, image_path, out_path, duration_sec=None, fps=1):
    """Loops the image for the length of the audio track and muxes them into an
    MP4 (H.264 + AAC), which is what YouTube expects.

    fps is deliberately low (default 1): the image never changes, so encoding
    at 24-30fps would mean rendering hundreds of thousands of identical frames
    for a multi-hour video -- wasted time with zero visual difference. 1fps is
    standard practice for long-form static-image ambience videos and keeps a
    multi-hour render from timing out on CI."""
    cmd = [
        "ffmpeg", "-y",
        "-loop", "1",
        "-framerate", str(fps),
        "-i", image_path,
        "-i", audio_path,
        "-c:v", "libx264",
        "-tune", "stillimage",
        "-r", str(fps),
        "-c:a", "aac",
        "-b:a", "192k",
        "-pix_fmt", "yuv420p",
        "-shortest",
        "-vf", "scale=1920:1080",
        out_path,
    ]
    if duration_sec:
        cmd[1:1] = ["-t", str(duration_sec)]
    subprocess.run(cmd, check=True, capture_output=True)
    return out_path


if __name__ == "__main__":
    generate_background("/tmp/test_bg.png", theme="fireplace", label="Cozy Fireplace")
    build_video("/tmp/test_fireplace.wav", "/tmp/test_bg.png", "/tmp/test_video.mp4")
    print("wrote /tmp/test_video.mp4")
