"""Stock video clips from Pixabay (free API key, Pixabay Content License).

The license allows free commercial use and modification without attribution; we still credit the
creator and Pixabay on screen. Clips are converted to 1080x1920, 30 fps, silent H.264 and trimmed,
so the render treats them like any other licensed footage. Tags that point to brands or logos are
skipped (depicted trademarks stay protected).
"""
import json
import os
from pathlib import Path
import subprocess
import sys
import time

import requests

API = "https://pixabay.com/api/videos/"
LICENSE = "Pixabay Content License"
LICENSE_URL = "https://pixabay.com/service/license-summary/"
BLOCKED_TAGS = {"logo", "brand", "trademark", "advertisement", "nude", "naked", "erotic", "sexy", "lingerie", "bikini",
                # Never in a health or history Reel: smoking, drinking, weapons, injury.
                "cigarette", "smoking", "smoke", "smoker", "tobacco", "cigar", "vape", "alcohol", "wine", "beer",
                "whiskey", "cocktail", "drunk", "drugs", "weapon", "gun", "blood", "injury", "wound"}
MAX_BYTES = 150_000_000
CLIP_SECONDS = 10


def rendition(hit):
    """Prefer a vertical clip at least 1920 tall, else a 4K landscape clip (cropped without upscaling)."""
    options = [v for v in (hit.get("videos") or {}).values() if v.get("url") and (v.get("size") or 0) <= MAX_BYTES]
    vertical = [v for v in options if v.get("height", 0) > v.get("width", 0) and v.get("height", 0) >= 1900]
    if vertical:
        return min(vertical, key=lambda v: v["height"])
    wide = [v for v in options if v.get("height", 0) >= 2000]
    return min(wide, key=lambda v: v["height"]) if wide else None


def search(session, key, query, wait=time.sleep):
    for attempt in range(3):
        try:
            response = session.get(API, params={"key": key, "q": query[:100], "safesearch": "true", "per_page": 50},
                                   timeout=(8, 25))
            if response.status_code in {429, 500, 502, 503, 504} and attempt < 2:
                wait(5 * (attempt + 1))
                continue
            response.raise_for_status()
            return response.json().get("hits", [])
        except (requests.RequestException, ValueError) as exc:
            print(json.dumps({"pixabay": query, "error": type(exc).__name__}), file=sys.stderr)
            wait(5 * (attempt + 1))
    return []


def convert(source, target, poster, *, part="center", offset=0):
    """9:16 clip; a wide 4K clip can give a left and a right part (different moments) as two shots."""
    x = {"center": "(iw-1080)/2", "left": "0", "right": "iw-1080"}[part]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(offset), "-t", str(CLIP_SECONDS), "-i", str(source),
                    "-an", "-vf", f"scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920:{x}:0,"
                    "fps=30,format=yuv420p",
                    "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-movflags", "+faststart", str(target)],
                   check=True, timeout=300)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "1", "-i", str(target), "-frames:v", "1", str(poster)],
                   check=True, timeout=60)


def lively(clip):
    """Reject clips that are mostly dark or barely move: the render checks flag black and frozen frames."""
    from PIL import Image, ImageChops, ImageStat
    frames = []
    for second in (1, 4, 7):
        still = clip.with_suffix(f".{second}.jpg")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(second), "-i", str(clip), "-frames:v", "1",
                        "-vf", "scale=270:480", str(still)], check=True, timeout=60)
        with Image.open(still) as image:
            frames.append(image.convert("L").copy())
        still.unlink(missing_ok=True)
    if min(ImageStat.Stat(f).mean[0] for f in frames) < 35:
        return False
    change = max(ImageStat.Stat(ImageChops.difference(a, b)).mean[0] for a, b in zip(frames, frames[1:]))
    if change < 3:
        return False
    # Three samples can miss a pause: kivircik-sac-bakimi (15 Dec) failed twice on a clip that stood
    # still for its first seconds. Same filter and settings as the render's frozen-frame check.
    log = subprocess.run(["ffmpeg", "-v", "info", "-i", str(clip), "-vf", "freezedetect=n=-60dB:d=1",
                          "-an", "-f", "null", "-"], capture_output=True, text=True, timeout=120).stderr
    return "freeze_start" not in log


def has_cut(clip):
    """Stock clips are often edited montages. A cut inside a clip is a cut the Reel did not plan, and
    the render's quality check fails it (lazer-on-gorusme, 11 Dec: five in-clip cuts). Same detector
    and settings as the final check."""
    try:
        from scenedetect import SceneManager, open_video
        from scenedetect.detectors import ContentDetector
    except ImportError:
        output = subprocess.run(["ffmpeg", "-v", "info", "-i", str(clip), "-vf",
                                 "scale=270:480,select='gt(scene,0.30)',showinfo", "-f", "null", "-"],
                                capture_output=True, text=True, timeout=120).stderr
        return "pts_time" in output
    manager = SceneManager()
    manager.add_detector(ContentDetector(threshold=24, min_scene_len=8))
    manager.detect_scenes(open_video(str(clip)))
    return len(manager.get_scene_list()) > 1


def probe(path):
    output = subprocess.run(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(path)],
                            check=True, capture_output=True, text=True, timeout=60).stdout
    return json.loads(output)


def fetch_visuals(topic, output_dir, session=requests, limit=10, *, start=0, max_queries=12, wait=time.sleep):
    key = os.environ.get("PIXABAY_API_KEY", "").strip()
    if not key:
        return []
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    found, seen, authors = [], set(), {}
    queries = (topic.get("visual_search_queries") or [])[:max_queries]
    # Spread the clips over the queries (and so the fallback footage): on 11 Dec the first query
    # alone filled the whole quota and the scene picker's photographer and look-alike checks then
    # left 9 of 10 scenes. The picker allows two clips per photographer; so does the download.
    per_query = max(2, -(-limit // max(1, min(len(queries), 6))))
    for query in queries:
        taken = 0
        hits = search(session, key, query, wait)
        print(json.dumps({"pixabay": query, "results": len(hits)}), file=sys.stderr)
        for hit in hits:
            tags = {t.strip().casefold() for t in (hit.get("tags") or "").split(",")}
            choice = rendition(hit)
            # Short clips get slowed down to fill a scene and then read as frozen frames.
            if hit.get("id") in seen or not choice or tags & BLOCKED_TAGS or (hit.get("duration") or 0) < 9:
                continue
            if taken >= per_query:
                break
            if authors.get(hit.get("user") or "Pixabay", 0) >= 2:
                continue
            seen.add(hit.get("id"))
            raw = output_dir / f"{start + len(found) + 1:02d}_pixabay_raw.mp4"
            wide = choice.get("width", 0) > choice.get("height", 0)
            long_enough = (hit.get("duration") or 0) >= 2 * CLIP_SECONDS
            parts = [("left", 0), ("right", CLIP_SECONDS if long_enough else 0)] if wide else [("center", 0)]
            try:
                with session.get(choice["url"], stream=True, timeout=(8, 120)) as response:
                    response.raise_for_status()
                    with raw.open("wb") as handle:
                        for chunk in response.iter_content(1 << 20):
                            handle.write(chunk)
                for part, offset in parts:
                    number = start + len(found) + 1
                    clip = output_dir / f"{number:02d}_pixabay.mp4"
                    poster = output_dir / f"{number:02d}_pixabay.jpg"
                    convert(raw, clip, poster, part=part, offset=offset)
                    if not lively(clip) or has_cut(clip):
                        clip.unlink(missing_ok=True)
                        poster.unlink(missing_ok=True)
                        continue
                    taken += 1
                    authors[hit.get("user") or "Pixabay"] = authors.get(hit.get("user") or "Pixabay", 0) + 1
                    found.append({
                        "file": poster.name, "video": clip.name, "title": " ".join(sorted(tags)),
                        "artist": hit.get("user") or "Pixabay", "license": LICENSE, "license_url": LICENSE_URL,
                        "description_url": hit.get("pageURL") or "https://pixabay.com/videos/", "query": query,
                        "framing": f"stock_video_{part}", "source_collection": "pixabay",
                        "full": raw.name if wide else None,
                    })
                    if len(found) >= limit:
                        return found
            except (requests.RequestException, subprocess.SubprocessError, OSError):
                continue
            finally:
                raw.unlink(missing_ok=True)
    return found
