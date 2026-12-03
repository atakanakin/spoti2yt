import glob
import os
import random
import re
import subprocess
import sys
import time

# for termux use /storage/emulated/0/storage/downloads/spoti2yt
MAX_ATTEMPTS = 3

OUT_DIR = os.path.join(os.path.expanduser("~"), "storage", "downloads", "spoti2yt")
os.makedirs(OUT_DIR, exist_ok=True)
mp3_files = glob.glob(os.path.join(OUT_DIR, "*.mp3"))

if not mp3_files:
    pass

for f in mp3_files:
    try:
        os.remove(f)
    except OSError as e:
        pass


def slugify(text: str) -> str:
    tr_map = {
        "ç": "c",
        "Ç": "c",
        "ğ": "g",
        "Ğ": "g",
        "ı": "i",
        "İ": "i",
        "ö": "o",
        "Ö": "o",
        "ş": "s",
        "Ş": "s",
        "ü": "u",
        "Ü": "u",
    }
    for k, v in tr_map.items():
        text = text.replace(k, v)

    text = text.lower()

    # FAT32 illegal chars: \ / : * ? " < > |
    text = re.sub(r'[\\/:*?"<>|]', "", text)
    text = re.sub(r"[^a-z0-9\- _]", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text[:120]


def download_song(title: str, artist: str, sequence: int = 0) -> bool:
    """Download one song. Returns True on success."""
    print(f"Downloading: {title} - {artist}", flush=True)
    safe_title = slugify(title)
    safe_artist = slugify(artist)

    out_name = f"{sequence:02d} {safe_title} - {safe_artist}.mp3"
    out_path = os.path.join(OUT_DIR, out_name)

    query = f"{title} - {artist}"

    cmd = [
        sys.executable,
        "-m",
        "yt_dlp",
        f"ytsearch1:{query}",
        "-x",
        "--audio-format",
        "mp3",
        "--audio-quality",
        "128K",
        "--postprocessor-args",
        "ffmpeg:-ar 44100 -ac 2 -acodec libmp3lame",
        "--retries",
        "5",
        "--socket-timeout",
        "30",
        "--no-progress",
        "-q",
        "--no-warnings",
        "-o",
        out_path,
    ]

    for attempt in range(1, MAX_ATTEMPTS + 1):
        result = subprocess.run(cmd, check=False)
        if result.returncode == 0:
            return True
        if attempt < MAX_ATTEMPTS:
            # Exponential backoff + jitter so parallel workers don't retry in lockstep
            delay = 2**attempt + random.uniform(0, 2)
            print(
                f"Retry {attempt}/{MAX_ATTEMPTS - 1} in {delay:.0f}s: {title} - {artist}",
                flush=True,
            )
            time.sleep(delay)

    print(f"FAILED: {title} - {artist}", flush=True)
    return False
