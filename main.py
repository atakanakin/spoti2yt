import argparse
from concurrent.futures import ThreadPoolExecutor
from utils.spotify import get_track_info
from utils.updater import update_yt_dlp
from utils.youtube import download_song

# Tuned for Galaxy S21 (8 cores) on 5G: ffmpeg MP3 encode is light, so the
# real limit is YouTube rate-limiting. 5 is fast; retries absorb the rest.
DEFAULT_JOBS = 5


def main(playlist_url, jobs=DEFAULT_JOBS):
    update_yt_dlp()
    print("Getting playlist details...")
    songs = get_track_info(playlist_url)
    print(f"Found {len(songs)} songs in the playlist.")
    print(f"Youtube download starting ({jobs} parallel jobs)...")
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        futures = [
            (s, pool.submit(download_song, s["title"], s["artist"], sequence=i))
            for i, s in enumerate(songs, start=1)
        ]
        failed = [s for s, f in futures if not f.result()]

    print(f"Download complete. {len(songs) - len(failed)}/{len(songs)} succeeded.")
    for s in failed:
        print(f"  failed: {s['title']} - {s['artist']}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Convert Spotify playlist to YouTube downloads"
    )
    parser.add_argument(
        "--url", required=True, help="The Spotify playlist URL to convert"
    )
    parser.add_argument(
        "-j", "--jobs", type=int, default=DEFAULT_JOBS,
        help=f"Parallel downloads (default: {DEFAULT_JOBS})",
    )
    args = parser.parse_args()
    main(args.url, jobs=max(1, args.jobs))
