"""Local export settings shared by the integrated quick-cut renderer."""
from pathlib import Path
import subprocess

FONT_PATH = Path(__file__).resolve().parent / "assets" / "jf-openhuninn-2.1.ttf"
FONT_NAME = "jf-openhuninn-2.1"
VIDEO_EXT = {".mp4", ".mov", ".m4v", ".mkv", ".avi", ".webm"}
PHOTO_EXT = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}

def probe_duration(env, path):
    data = subprocess.check_output([env["ffprobe"], "-v", "error", "-show_entries",
                                    "format=duration", "-of", "csv=p=0", str(path)])
    return float(data)
