"""Verify or deliver one original, approved Instagram Reel per brand."""
import argparse
from datetime import datetime, timedelta
import json
import os
from pathlib import Path
import time

from scripts.facebook_publish import MetaRequestError
from scripts.instagram_publish import BRANDS, check_media
from scripts.media_studio import target_for
from scripts.studio_first_facebook_reel import UPLOADS, video_state
from scripts.studio_pilot_preflight import HOST, pilot_asset, wait_ready
from scripts.studio_schedule import ISTANBUL, PILOT_TOPICS

PILOT_TERMS = {"tarih": ("reşit taşı",), "bakim": ("güneş koruyucu", "spf")}


def inspect_recent(target, brand):
    timeline = target.request("GET", f"{target.account_id}/media", "instagram_reel_duplicate_check",
                              {"fields": "id,caption,media_product_type,timestamp", "limit": 100})
    rows = timeline.get("data")
    if not isinstance(rows, list) or (timeline.get("paging") or {}).get("next"):
        raise PermissionError("The Instagram Reel list could not be checked completely")
    return [row["id"] for row in rows if row.get("media_product_type") == "REELS"
            and any(term in (row.get("caption") or "").casefold() for term in PILOT_TERMS[brand])]


def run(brand, stage, bundle, env, *, deadline=None):
    if env.get("IG_MEDIA_HOST") != HOST:
        raise PermissionError("The pilot must use the verified media host")
    target = target_for(brand, "instagram", env)
    identity = target.verify()
    if not identity["business_type_declared_by_owner"] or not identity["available_api_posts"]:
        raise PermissionError("Instagram Business status and posting quota are required")
    page = target_for(brand, "facebook", env)
    page.verify()
    page_video = UPLOADS[brand][0]
    _, page_status = video_state(page, page_video)
    existing = inspect_recent(target, brand)
    approved = bundle["brands"][brand]
    digest = PILOT_TOPICS[brand][1]
    if approved["reel"]["sha256"] != digest:
        raise ValueError("The staged Reel must match the original approval")
    reel = {**pilot_asset("reel", digest), "ai_generated": True,
            "captions": {"instagram": approved["reel"]["platform_captions"]["instagram"]},
            "cover": {"url": f"https://{HOST}/turk-tarihi-icerik/media/{approved['cover']['object']}",
                      "sha256": approved["cover"]["sha256"]}}
    check_media(reel)
    receipt = {"brand": brand, "platform": "instagram", "format": "reel", "sha256": digest,
               "username": env["IG_EXPECTED_USERNAME"], "existing_candidates": existing,
               "facebook_video_id": page_video,
               "facebook_publish_status": (page_status.get("publishing_phase") or {}).get("publish_status")}
    if stage == "verify":
        return {**receipt, "state": "verified_only"}
    if existing:
        raise PermissionError("A matching Instagram Reel already exists or needs reconciliation")
    if (env.get("STUDIO_DIRECT_ONLY") != "1" or any(env.get(key) == "1" for key in (
            "STUDIO_STOP", "STUDIO_STOP_INSTAGRAM", "STUDIO_STOP_INSTAGRAM_REELS"))):
        raise PermissionError("Direct-only publishing must be verified and all stop controls cleared")
    now = datetime.now(ISTANBUL)
    if deadline is None or deadline.utcoffset() is None or not now < deadline <= now + timedelta(hours=2):
        raise PermissionError("The one-time publish window is missing or has closed")
    remote = target.allocate(reel)
    print(json.dumps({**receipt, "container_id": remote["id"], "state": "allocated"}), flush=True)
    # Reels often take several minutes to process; 80 s timed out on 3 Dec.
    wait_ready(lambda: target.status(remote), attempts=60, interval=10)
    if datetime.now(ISTANBUL) >= deadline or inspect_recent(target, brand) or target.status(remote) != "FINISHED":
        raise PermissionError("The deadline, duplicate check or container readiness changed")
    try:
        media_id = target.publish(reel, remote)
    except MetaRequestError:
        status = target.status(remote)
        print(json.dumps({**receipt, "container_id": remote["id"], "container_status": status}), flush=True)
        raise
    accepted = {**receipt, "container_id": remote["id"], "media_id": media_id, "state": "accepted_pending_readback"}
    print(json.dumps(accepted), flush=True)
    for _ in range(10):
        if media_id in inspect_recent(target, brand):
            return {**accepted, "state": "published", "verified_at": datetime.now(ISTANBUL).isoformat()}
        time.sleep(5)
    raise MetaRequestError("instagram_reel_readback_unconfirmed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--brand", choices=BRANDS, required=True)
    parser.add_argument("--stage", choices=("verify", "publish"), required=True)
    parser.add_argument("--bundle", type=Path, required=True)
    parser.add_argument("--deadline", type=datetime.fromisoformat)
    args = parser.parse_args()
    try:
        bundle = json.loads(args.bundle.read_text(encoding="utf-8"))
        print(json.dumps(run(args.brand, args.stage, bundle, os.environ, deadline=args.deadline)), flush=True)
    except MetaRequestError as exc:
        print(json.dumps(exc.diagnostic()), flush=True)
        return 1
    except (OSError, RuntimeError, ValueError) as exc:
        print(json.dumps(getattr(exc, "diagnostic", None) or {"error": type(exc).__name__, "message": str(exc)}), flush=True)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
