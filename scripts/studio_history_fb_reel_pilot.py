"""Owner-approved (5 Dec 2026) one-time live Facebook Reel on the history Page.

Opens the history Facebook Reels channel: the 1 December pilot is still stuck as "scheduled" at
Meta, so the daily chain keeps that channel closed. This publishes one finished, quality-passed
history Reel immediately (video_state=PUBLISHED, the same call the daily chain uses), reads it back
and prints the receipt that goes into config/studio_live_receipts.json.
"""
import argparse
import json
import os
from pathlib import Path
import time

import requests

from scripts.facebook_publish import MetaRequestError
from scripts.media_studio import target_for
from scripts.studio_edition_assemble import CURIOSITY_MIN, captions, sha256


def load(reel_dir, brief_path, topic):
    status = json.loads((reel_dir / "STATUS.json").read_text())
    video = reel_dir / "REVIEW_REQUIRED_REEL.mp4"
    if status.get("topic") != topic or status.get("passed") is not True:
        raise PermissionError("Only a Reel that passed every quality check may be published")
    if (status.get("editorial_score") or 0) < CURIOSITY_MIN * 10 or sha256(video) != status.get("video_sha256"):
        raise PermissionError("The Reel receipt does not match the video or its score is too low")
    brief = json.loads(brief_path.read_text())
    row = next(r for rows in brief["briefs"].values() for r in rows if r["topic_id"] == topic)
    return status, video, row


def publish(page, video, row, *, wait=time.sleep):
    item = {"kind": "reel", "title": row["title"][:160], "ai_generated": True,
            "captions": captions("tarih", row)}
    remote = page.allocate(item)
    size = video.stat().st_size
    response = requests.post(remote["upload_url"], data=video.read_bytes(), timeout=(10, 300),
                             headers={"Authorization": "OAuth " + page.token, "offset": "0",
                                      "file_size": str(size)}, allow_redirects=False)
    try:
        confirmed = response.json().get("success") is True
    except ValueError:
        confirmed = False
    if response.status_code != 200 or not confirmed:
        raise MetaRequestError("video_upload", status=response.status_code)
    for _ in range(60):
        if page.ready(item, remote) is True:
            break
        wait(10)
    else:
        raise MetaRequestError("video_processing_timeout")
    page.publish(item, remote)
    for _ in range(60):
        if page.published(item, remote):
            return remote["id"]
        wait(10)
    raise MetaRequestError("publish_not_confirmed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reel", type=Path, required=True)
    parser.add_argument("--brief", type=Path, required=True)
    parser.add_argument("--topic", required=True)
    args = parser.parse_args()
    if any(os.environ.get(k) == "1" for k in ("STUDIO_STOP", "STUDIO_STOP_FACEBOOK", "STUDIO_STOP_FACEBOOK_REELS")):
        raise PermissionError("A Facebook stop control is active")
    status, video, row = load(args.reel, args.brief, args.topic)
    page = target_for("tarih", "facebook", os.environ)
    page.verify()
    try:
        media_id = publish(page, video, row)
    except MetaRequestError as exc:
        print(json.dumps(exc.diagnostic()))
        return 1
    print(json.dumps({"brand": "tarih", "platform": "facebook", "kind": "reel", "media_id": media_id,
                      "topic": args.topic, "video_sha256": status["video_sha256"]}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
