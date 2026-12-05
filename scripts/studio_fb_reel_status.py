"""Read-only check of the history Page's 1 December Reel and of the Page's most recent Reels."""
import json
import os

from scripts.facebook_publish import MetaRequestError
from scripts.media_studio import target_for
from scripts.studio_first_facebook_reel import UPLOADS, meta_publish_time


def main():
    page = target_for("tarih", "facebook", os.environ)
    page.verify()
    video = UPLOADS["tarih"][0]
    try:
        row = page.request("GET", video, "reel_status",
                           {"fields": "id,from,status,created_time,published,scheduled_publish_time,permalink_url"})
    except MetaRequestError as exc:
        print(json.dumps(exc.diagnostic()))
        return 1
    if (row.get("from") or {}).get("id") != page.page_id:
        print(json.dumps({"error": "video_not_on_verified_page"}))
        return 1
    try:
        recent = page.request("GET", f"{page.page_id}/video_reels", "recent_reels",
                              {"fields": "id,created_time,published,status", "limit": 6})
    except MetaRequestError as exc:
        recent = {"error": exc.diagnostic()}
    print(json.dumps({"recent_page_reels": [
        {"id": r.get("id"), "created_time": r.get("created_time"), "published": r.get("published"),
         "video_status": (r.get("status") or {}).get("video_status"),
         "publish_status": ((r.get("status") or {}).get("publishing_phase") or {}).get("publish_status")}
        for r in recent.get("data", [])] or recent}, ensure_ascii=False))
    phase = (row.get("status") or {}).get("publishing_phase") or {}
    when = meta_publish_time(phase)
    print(json.dumps({"video_id": row.get("id"), "created_time": row.get("created_time"),
                      "published": row.get("published"), "scheduled_publish_time": row.get("scheduled_publish_time"),
                      "status": row.get("status"), "meta_publish_time": when.isoformat() if when else None,
                      "has_permalink": bool(row.get("permalink_url"))}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
