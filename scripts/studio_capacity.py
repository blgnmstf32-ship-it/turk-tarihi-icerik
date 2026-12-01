"""Report the measured 16B batch from actual rendered files and QA receipts."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path

REELS = {
    "kultepe-kil-borc-kaydi": ("tarih", "Charon"),
    "ife-heykel-mum-kalip": ("tarih", "Charon"),
    "firca-kurutma-duzeni": ("bakim", "Sulafat"),
    "goz-makyaji-aplikatoru": ("bakim", "Sulafat"),
}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def digest(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def receipt(root):
    reels = []
    stories = []
    for topic, (brand, voice) in REELS.items():
        folder = root / f"16b-capacity-{topic}"
        status_path = folder / "STATUS.json"
        if not status_path.is_file():
            reels.append({"brand": brand, "topic": topic, "passed": False, "reason": "receipt_missing"})
            continue
        status = read(status_path)
        media = folder / "REVIEW_REQUIRED_REEL.mp4"
        verified = (status.get("passed") is True and status.get("topic") == topic and status.get("voice") == voice
                    and 60 <= status.get("seconds", 0) <= 75 and media.is_file()
                    and digest(media) == status.get("video_sha256"))
        reels.append({**status, "brand": brand, "passed": verified})

    folder = root / "16b-capacity-stories"
    if (folder / "STORIES.json").is_file():
        for row in read(folder / "STORIES.json")["stories"]:
            media = folder / row["brand"] / (row["id"] + ".png")
            if (row.get("production") == "rendered" and row.get("size") == [1080, 1920] and media.is_file()
                    and row.get("sha256") == digest(media)):
                stories.append({k: row[k] for k in ("id", "brand", "sha256")})
    reel_counts = Counter(row["brand"] for row in reels if row["passed"])
    story_counts = Counter(row["brand"] for row in stories)
    complete = (reel_counts == {"tarih": 2, "bakim": 2} and story_counts == {"tarih": 10, "bakim": 10}
                and len({row.get("video_sha256") for row in reels}) == 4
                and len({row["sha256"] for row in stories}) == 20)
    return {"technical_capacity_complete": complete, "scope": "real_render_of_reviewed_inputs_and_reused_narration",
            "live_publications": 0, "reels": reels, "story_counts": dict(story_counts), "stories": stories}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--root", type=Path, required=True)
    result = receipt(cli.parse_args().root)
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))
    return 0 if result["technical_capacity_complete"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
