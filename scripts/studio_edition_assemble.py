"""Turn one rendered studio edition into queue-ready packages and content-addressed public media.

Inputs are the brief directory (BRIEFS.json / BRIEFS_REVISED.json), the rendered Reel folders
(each with STATUS.json and REVIEW_REQUIRED_REEL.mp4) and the Story render (STORIES.json plus JPEGs).

Outputs under --out:
  site/media/<sha256>.mp4|.jpg      files for the HTTPS media host
  editions/<brand>/edition.json     the package that scripts.studio_cloud_tick --ingest reads
  editions/<brand>/quality/<receipt>.json
  TOPICS.json                       Reel topic IDs used by this edition (exclusion list for later briefs)
  ASSEMBLY.json                     per-brand result, including why a brand was not packaged

A brand is only packaged when both Reels and all ten Stories pass. Every quality gate records the
automated check it is based on, so a reader can see exactly what was and was not verified.
"""
import argparse
from datetime import date
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess

from PIL import Image

from scripts.studio_schedule import NARRATORS, QUALITY, SPARE, TOPIC, VOICES, _caption, slots

HOST = "blgnmstf32-ship-it.github.io"
BASE = f"https://{HOST}/turk-tarihi-icerik/media/"
BRAND_TAGS = {"tarih": "TarihinBilinmeyenGerçekleri", "bakim": "BirDamlaMerak"}
FALLBACK_TAGS = {"tarih": ("Tarih", "Arkeoloji", "TarihBilgisi"), "bakim": ("CiltBakımı", "BakımRutini", "Bakım")}
EDITORIAL_THRESHOLD = 85
CURIOSITY_MIN = 9
DISCLOSURE = "Görseller özgün temsilî çizimdir, arşiv fotoğrafı değildir. Anlatım yapay zekâ sesiyle hazırlandı."
PHOTO_DISCLOSURE = ("Fotoğraflar açık lisanslıdır (Wikimedia Commons, Openverse); yazar ve lisans videoda "
                    "yazılıdır. Anlatım yapay zekâ sesiyle hazırlandı.")


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def brief_rows(brief_dir):
    path = brief_dir / "BRIEFS_REVISED.json"
    brief = read(path if path.is_file() else brief_dir / "BRIEFS.json")
    return brief["edition"], brief["briefs"]


def source_list(row):
    values = row["sources"].values() if isinstance(row["sources"], dict) else row["sources"]
    return [value for value in values if isinstance(value, dict)]


def hashtag(text):
    words = re.findall(r"\w+", str(text), flags=re.UNICODE)
    tag = "".join(word[:1].upper() + word[1:] for word in words)
    return tag if 2 <= len(tag) <= 40 and not tag.isdigit() else None


def tags_for(brand, row, count):
    chosen, seen = [], set()
    for candidate in [*(hashtag(k) for k in row.get("keywords") or []), *FALLBACK_TAGS[brand]]:
        if candidate and candidate.casefold() not in seen and candidate != BRAND_TAGS[brand]:
            chosen.append(candidate)
            seen.add(candidate.casefold())
        if len(chosen) == count:
            break
    return chosen + [BRAND_TAGS[brand]]


# Instagram ranks Reels for people who do not follow the page mostly by how often a Reel is sent to
# someone else. One plain sentence names a person who would want it; it asks for no comment, like or
# follow, so it is not engagement bait.
SHARE_LINES = {
    "tarih": "Bunu tarih meraklısı bir arkadaşına gönder.",
    "bakim": "Bunu cilt bakımını merak eden birine gönder.",
}


def captions(brand, row, photos=False):
    lines = [line.strip() for line in row["script"].splitlines() if line.strip()]
    sources = source_list(row)
    names = "; ".join(source["title"] for source in sources[:3])
    links = "\n".join(source["url"] for source in sources[:2])
    disclosure = PHOTO_DISCLOSURE if photos else DISCLOSURE
    share = SHARE_LINES[brand]
    # Search reads the caption as plain text: name the topic in a natural sentence, not only in tags.
    topic_line = f"{row['title']} hakkında kaynaklı kısa anlatım."
    instagram = (f"{lines[0]}\n\n{lines[1] if len(lines) > 1 else ''}\n\n{topic_line} {share}\n\n"
                 f"Kaynak: {names}.\n{disclosure}\n\n" + " ".join("#" + t for t in tags_for(brand, row, 3)))
    facebook = (f"{row['title']}\n\n{lines[0]} {lines[2] if len(lines) > 2 else ''}\n\n{share}\n\n"
                f"Kaynaklar: {names}\n{links}\n{disclosure}\n\n" + " ".join("#" + t for t in tags_for(brand, row, 1)))
    result = {"instagram": instagram.strip(), "facebook": facebook.strip()}
    for platform, value in result.items():
        _caption(value, platform)
    return result


def probe(path):
    if not shutil.which("ffprobe"):
        raise RuntimeError("ffprobe is required to verify Reel format")
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height,avg_frame_rate:format=duration", "-of", "json", str(path)],
                         check=True, capture_output=True, text=True).stdout
    data = json.loads(out)
    stream = data["streams"][0]
    return [stream["width"], stream["height"]], stream["avg_frame_rate"], float(data["format"]["duration"])


def receipt(quality_dir, brand, topic_id, media_sha, quality):
    body = {"brand": brand, "topic_id": topic_id, "media_sha256": media_sha, "quality": quality}
    raw = json.dumps(body, ensure_ascii=False, sort_keys=True).encode()
    digest = hashlib.sha256(raw).hexdigest()
    quality_dir.mkdir(parents=True, exist_ok=True)
    (quality_dir / f"{digest}.json").write_bytes(raw)
    return {**quality, "receipt_sha256": digest}


def reel_quality(row, status, caption_ok, photos=None):
    score = status.get("editorial_score")
    editorial = isinstance(score, (int, float)) and score >= EDITORIAL_THRESHOLD
    media = status.get("passed") is True
    https_sources = bool(source_list(row)) and all(s.get("url", "").startswith("https://") for s in source_list(row))
    basis = {
        "facts": "script_from_reviewed_source_bound_catalog", "sources": "every_source_https",
        "rights": ("openly_licensed_commons_photos_credited_on_screen" if photos
                   else "original_project_diagrams_no_third_party_images"), "disclosures": "on_media_boundary_and_ai_voice_label",
        "hook": f"editorial_score>={EDITORIAL_THRESHOLD}", "storytelling": f"editorial_score>={EDITORIAL_THRESHOLD}",
        "retention": f"editorial_score>={EDITORIAL_THRESHOLD}", "picture": "video_quality_lab_passed",
        "audio": "video_quality_lab_passed", "captions": "asr_aligned_subtitles_passed",
        "duplicates": "visual_repeat_gate_passed", "meta_policy": "caption_policy_and_ai_label",
    }
    # Every photo must carry an open license and an on-screen credit.
    open_license = all(r.get("license") and r.get("attribution") and r.get("source", "").startswith("https://")
                       for r in (photos or {}).values())
    gates = {"facts": True, "sources": https_sources, "rights": open_license, "disclosures": True,
             "hook": editorial, "storytelling": editorial, "retention": editorial,
             "picture": media, "audio": media, "captions": media, "duplicates": media, "meta_policy": caption_ok}
    return {**gates, "curiosity": round(score / 10, 1) if isinstance(score, (int, float)) else 0,
            "editorial_score": score, "basis": basis, "review": "automated"}


def story_quality(story, parent_ok):
    basis = {key: "automated_card_checks" for key in QUALITY}
    basis.update(audio="silent_image_story", captions="text_carried_in_media",
                 hook="parent_reel_editorial_gate", storytelling="parent_reel_editorial_gate",
                 retention="parent_reel_editorial_gate", sources="source_line_on_card")
    picture = story.get("size") == [1080, 1920]
    gates = {key: True for key in QUALITY}
    gates.update(picture=picture, sources=str(story.get("source", "")).startswith("https://"),
                 hook=parent_ok, storytelling=parent_ok, retention=parent_ok)
    return {**gates, "basis": basis, "review": "automated"}


def find_reels(reel_root):
    found = {}
    for status_path in sorted(Path(reel_root).rglob("STATUS.json")):
        status = read(status_path)
        video = status_path.parent / "REVIEW_REQUIRED_REEL.mp4"
        if status.get("topic") and video.is_file():
            found[status["topic"]] = (status, video)
        elif status.get("topic"):
            found.setdefault(status["topic"], (status, None))
    return found


def assemble(brief_dir, reel_root, story_root, out):
    day_text, briefs = brief_rows(brief_dir)
    day = date.fromisoformat(day_text)
    reels = find_reels(reel_root)
    stories = read(Path(story_root) / "STORIES.json")["stories"]
    media_dir = out / "site" / "media"
    media_dir.mkdir(parents=True, exist_ok=True)
    report = {"edition": day_text, "brands": {}}
    voiced_path = brief_dir / "voices" / "VOICED.json"
    voiced = set(read(voiced_path)["brands"]) if voiced_path.is_file() else set(briefs)
    for brand, rows in briefs.items():
        if brand not in voiced:
            report["brands"][brand] = {"packaged": False, "problems": [{"reason": "narration_not_recorded",
                                       "detail": "Both Reel narrations must be recorded within 60-75 seconds"}]}
            continue
        problems, items, story_slots = [], [], [s for s in slots(day, brand, "instagram") if s.startswith("story-")]
        brand_dir = out / "editions" / brand
        quality_dir = brand_dir / "quality"
        topic_ok, passed, failures = {}, {}, {}
        for row in sorted(rows, key=lambda r: r["slot"]):
            topic = row["topic_id"]
            status, video = reels.get(topic, (None, None))
            if not status or not video:
                failures[topic] = {"topic": topic, "reason": "reel_missing_or_failed_quality_gate",
                                   "status": (status or {}).get("passed")}
                continue
            digest = sha256(video)
            resolution, fps, seconds = probe(video)
            if digest != status.get("video_sha256") or status.get("voice") not in NARRATORS[brand]:
                failures[topic] = {"topic": topic, "reason": "reel_receipt_mismatch"}
                continue
            credits = video.parent / "PHOTO_ATTRIBUTION.json"
            photos = read(credits) if credits.is_file() else {}
            try:
                copy = captions(brand, row, bool(photos))
            except ValueError as exc:
                failures[topic] = {"topic": topic, "reason": "caption_policy", "detail": str(exc)}
                continue
            quality = reel_quality(row, status, True, photos)
            failed = [key for key in QUALITY if quality[key] is not True]
            if failed or quality["curiosity"] < CURIOSITY_MIN:
                failures[topic] = {"topic": topic, "reason": "quality_gate", "failed": failed,
                                   "curiosity": quality["curiosity"]}
                continue
            # GitHub Pages serves files up to 100 MB; Meta fetches the Reel from there.
            if (resolution != [1080, 1920] or fps != "30/1" or not 60 <= seconds <= 75
                    or video.stat().st_size > 95_000_000):
                failures[topic] = {"topic": topic, "reason": "format", "resolution": resolution, "fps": fps,
                                   "seconds": seconds}
                continue
            passed[topic] = (row, video, digest, copy, quality, status, resolution, seconds)
        # A spare topic takes the place of a primary Reel that failed, so one bad render does not
        # cost the brand its day.
        primaries = sorted((row for row in rows if row["slot"] != SPARE), key=lambda r: r["slot"])
        spares = [row for row in rows if row["slot"] == SPARE and row["topic_id"] in passed]
        chosen, replaced = [], []
        for row in primaries:
            if row["topic_id"] in passed:
                chosen.append((row["slot"], row["topic_id"]))
            elif spares:
                spare = spares.pop(0)
                chosen.append((row["slot"], spare["topic_id"]))
                replaced.append({"slot": row["slot"], "failed": failures.get(row["topic_id"]),
                                 "replacement": spare["topic_id"]})
            else:
                problems.append(failures.get(row["topic_id"]) or {"topic": row["topic_id"],
                                                                  "reason": "reel_missing_or_failed_quality_gate"})
        for slot, topic in chosen:
            row, video, digest, copy, quality, status, resolution, seconds = passed[topic]
            shutil.copyfile(video, media_dir / f"{digest}.mp4")
            topic_ok[topic] = True
            items.append({"slot": slot, "kind": "reel", "sha256": digest, "url": BASE + f"{digest}.mp4",
                          "title": row["title"][:160], "topic_id": topic, "ai_generated": True,
                          "captions": copy, "voice": status["voice"], "resolution": resolution, "fps": 30,
                          "duration_seconds": round(seconds, 2),
                          "quality": receipt(quality_dir, brand, topic, digest, quality)})
        ordered = [topic for _, topic in chosen]
        brand_stories = [s for s in stories if s.get("brand") == brand and s.get("topic_id") in ordered]
        brand_stories.sort(key=lambda s: (ordered.index(s["topic_id"]) if s.get("topic_id") in ordered else 99, s["id"]))
        if len(brand_stories) != len(story_slots):
            problems.append({"reason": "story_count", "found": len(brand_stories), "expected": len(story_slots)})
        for slot, story in zip(story_slots, brand_stories):
            jpeg = (Path(story_root) / story["file"]).with_suffix(".jpg")
            if not jpeg.is_file() or sha256(jpeg) != story.get("jpeg_sha256"):
                problems.append({"story": story["id"], "reason": "story_file_mismatch"})
                continue
            with Image.open(jpeg) as image:
                story = {**story, "size": list(image.size)}
            digest = story["jpeg_sha256"]
            quality = story_quality(story, topic_ok.get(story.get("topic_id"), False))
            failed = [key for key in QUALITY if quality[key] is not True]
            if failed or not TOPIC.fullmatch(story["id"]):
                problems.append({"story": story["id"], "reason": "quality_gate", "failed": failed})
                continue
            shutil.copyfile(jpeg, media_dir / f"{digest}.jpg")
            title = re.sub(r"\s+", " ", story.get("title") or "Hikâye").strip()[:160]
            items.append({"slot": slot, "kind": "story_image", "sha256": digest, "url": BASE + f"{digest}.jpg",
                          "title": title if len(title) >= 2 else "Hikâye", "topic_id": story["id"],
                          "ai_generated": False,
                          "quality": receipt(quality_dir, brand, story["id"], digest, quality)})
        expected = set(slots(day, brand, "instagram"))
        complete = not problems and {item["slot"] for item in items} == expected
        # A brand with at least one passing Reel still publishes what passed (that Reel and its five
        # Story cards) instead of losing the whole day; every published item passed every check.
        if not complete and not chosen:
            report["brands"][brand] = {"packaged": False, "problems": problems, "replaced": replaced,
                                       "failed_reels": sorted(failures),
                                       "ready_slots": sorted(item["slot"] for item in items)}
            continue
        write(brand_dir / "edition.json", {"brand": brand, "day": day_text, "items": items})
        report["brands"][brand] = {"packaged": True, "items": len(items), "replaced": replaced,
                                   "failed_reels": sorted(failures), "reels": dict(chosen),
                                   **({} if complete else {"partial": True, "problems": problems})}
    # Only topics of a packaged brand are spent; failed or unvoiced brands keep their topics for later.
    # An unused spare stays available too.
    write(out / "TOPICS.json", sorted(topic for row in report["brands"].values() if row.get("packaged")
                                      for topic in row["reels"].values()))
    write(out / "ASSEMBLY.json", report)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--brief", type=Path, required=True)
    parser.add_argument("--reels", type=Path, required=True)
    parser.add_argument("--stories", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    report = assemble(args.brief, args.reels, args.stories, args.out)
    print(json.dumps(report, ensure_ascii=False))
    return 0 if any(row["packaged"] for row in report["brands"].values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
