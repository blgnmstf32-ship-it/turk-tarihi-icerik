"""Use one verified 15N.2 Story per brand in a bounded pilot slot."""
import argparse
from datetime import date, datetime, timedelta
import json
import os
import time

from scripts.facebook_publish import MetaRequestError, meta_id
from scripts.instagram_publish import check_media
from scripts.media_studio import target_for
from scripts.studio_first_facebook_reel import DAY
from scripts.studio_pilot_preflight import HOST, pilot_asset, wait_ready
from scripts.studio_schedule import GRACE, ISTANBUL, PILOT_STORIES, slots

FOLLOW_UP = {"bakim": "story-09", "tarih": "story-10"}


def publish_story(brand, env, *, day=DAY, slot=None):
    slot = slot or FOLLOW_UP[brand]
    due = slots(day, brand, "instagram")[slot][0]
    now = datetime.now(ISTANBUL)
    if now.date() != day or now >= due + GRACE:
        raise PermissionError("The approved one-time Story slot has closed")
    if any(env.get(key) == "1" for key in ("STUDIO_STOP", "STUDIO_STOP_INSTAGRAM", "STUDIO_STOP_INSTAGRAM_STORIES")):
        raise PermissionError("The Instagram Story stop control is active")
    if env.get("IG_MEDIA_HOST") != HOST:
        raise PermissionError("The verified pilot media host is required")
    item = {**pilot_asset("story_image", PILOT_STORIES[brand]), "ai_generated": True}
    check_media(item)
    # Hold only until shortly before the designated slot so account and quota checks stay current.
    time.sleep(max(0, (due - timedelta(minutes=3) - datetime.now(ISTANBUL)).total_seconds()))
    target = target_for(brand, "instagram", env)
    verified = target.verify()
    if not verified["business_type_declared_by_owner"] or not verified["available_api_posts"]:
        raise PermissionError("Instagram Business status and available quota are required")
    if day != DAY:
        active = target.request("GET", f"{target.account_id}/stories", "story_duplicate_check", {"fields": "id", "limit": 24})
        if active.get("data") != [] or (active.get("paging") or {}).get("next"):
            raise PermissionError("The history recovery requires a fully checked, empty active Story list")
    remote = target.allocate(item)
    print(json.dumps({"brand": brand, "container_id": remote["id"], "state": "allocated", "sha256": item["sha256"]}), flush=True)
    wait_ready(lambda: target.status(remote))
    time.sleep(max(0, (due - datetime.now(ISTANBUL)).total_seconds()))
    if datetime.now(ISTANBUL) >= due + GRACE or target.status(remote) != "FINISHED":
        raise PermissionError("The reviewed Story is outside its publish window or no longer ready")
    try:
        media = target.publish(item, remote)
    except MetaRequestError:
        # Preserve the prepared container if the publish response was lost. Never send it twice.
        state = target.status(remote)
        print(json.dumps({"brand": brand, "container_id": remote["id"], "container_status": state}), flush=True)
        raise
    receipt = {"brand": brand, "platform": "instagram", "format": "story", "slot": slot,
               "username": env["IG_EXPECTED_USERNAME"], "sha256": item["sha256"], "container_id": remote["id"],
               "media_id": meta_id(media), "state": "accepted_pending_readback", "planned_at": due.isoformat()}
    print(json.dumps(receipt), flush=True)
    for _ in range(10):
        active = target.request("GET", f"{target.account_id}/stories", "story_readback", {"fields": "id,timestamp"})
        for story in active.get("data", []):
            if story.get("id") == media:
                return {**receipt, "state": "published", "published_at": story.get("timestamp")}
        time.sleep(5)
    raise MetaRequestError("pilot_story_readback_unconfirmed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--brand", choices=FOLLOW_UP, required=True)
    parser.add_argument("--date", type=date.fromisoformat, default=DAY)
    parser.add_argument("--recovery", action="store_true", help="Use the first Story slot on a new date")
    args = parser.parse_args()
    if args.recovery and (args.brand != "tarih" or args.date <= DAY):
        parser.error("Only the failed history Story can use a later first-slot recovery")
    if args.date != DAY and not args.recovery:
        parser.error("A new day is only for a verified failed history Story recovery")
    try:
        print(json.dumps(publish_story(args.brand, os.environ, day=args.date, slot="story-01" if args.recovery else None)))
    except MetaRequestError as exc:
        print(json.dumps(exc.diagnostic()))
        return 1
    except (OSError, RuntimeError, ValueError) as exc:
        print(json.dumps(getattr(exc, "diagnostic", None) or {"error": type(exc).__name__, "message": str(exc)}))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
