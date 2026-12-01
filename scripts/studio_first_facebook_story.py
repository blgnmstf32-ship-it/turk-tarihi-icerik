"""Release the approved care pilot as a Page Story after its Instagram counterpart."""
from datetime import date, datetime, timedelta
import json
import os
import time

from scripts.facebook_publish import MetaRequestError, meta_id
from scripts.instagram_publish import check_media
from scripts.media_studio import target_for
from scripts.studio_pilot_preflight import HOST, pilot_asset
from scripts.studio_schedule import ISTANBUL, PILOT_STORIES

DAY = date(2026, 12, 1)
BRAND = "bakim"
INSTAGRAM_STORY = "18130268326672204"
PHOTO = "122096462895572627"


def active_page_stories(page):
    result = page.request("GET", f"{page.page_id}/stories", "page_story_duplicate_check",
                          {"limit": 100})
    rows = result.get("data")
    if not isinstance(rows, list) or (result.get("paging") or {}).get("next"):
        raise RuntimeError("The Facebook Page Story list could not be fully checked")
    if any(not isinstance(row, dict) or row.get("status") not in {"PUBLISHED", "ARCHIVED"} for row in rows):
        raise RuntimeError("The Facebook Page Story list returned an unexpected status")
    return [row for row in rows if row["status"] == "PUBLISHED"]


def matching_story(rows):
    return next((row for row in rows if str(row.get("media_id")) == PHOTO
                 and row.get("status") == "PUBLISHED"), None)


def release(env):
    now = datetime.now(ISTANBUL)
    if now.date() != DAY or not 19 <= now.hour <= 22:
        raise PermissionError("The December 1 evening pilot window is closed")
    if any(env.get(key) == "1" for key in ("STUDIO_STOP", "STUDIO_STOP_FACEBOOK", "STUDIO_STOP_FACEBOOK_STORIES")):
        raise PermissionError("The Facebook Story stop control is active")
    if env.get("IG_MEDIA_HOST") != HOST:
        raise PermissionError("The verified pilot media host is required")
    page = target_for(BRAND, "facebook", env)
    identity = page.verify()
    item = pilot_asset("story_image", PILOT_STORIES[BRAND])
    check_media(item)
    recent_ig = page.request("GET", f"{page.ig_id}/stories", "instagram_story_proof",
                             {"fields": "id,timestamp", "limit": 25})
    instagram = next((row for row in recent_ig.get("data", []) if row.get("id") == INSTAGRAM_STORY), None)
    if instagram is None:
        raise PermissionError("The reviewed Story is not live on the linked Instagram account")
    live_since = datetime.fromisoformat(instagram["timestamp"])
    if now - live_since < timedelta(minutes=15):
        raise PermissionError("The Facebook duplicate check must follow the Instagram publish window")

    active = active_page_stories(page)
    match = matching_story(active)
    if match is None:
        if active:
            raise PermissionError("The Page already has a Story. Check it for the same Instagram card before sending")
        acknowledged = None
        failure = None
        try:
            acknowledged = page.publish(item, {"id": PHOTO})
        except MetaRequestError as exc:
            failure = exc

        for attempt in range(10):
            if attempt:
                time.sleep(4)
            match = matching_story(active_page_stories(page))
            if match:
                break
            if failure and not failure.ambiguous:
                raise failure
        if match is None:
            raise failure or MetaRequestError("pilot_page_story_readback_unconfirmed")
        if acknowledged is not None and meta_id(match.get("post_id")) != acknowledged:
            raise MetaRequestError("pilot_page_story_id_mismatch")

    return {"brand": BRAND, "platform": "facebook", "format": "story", "state": "published",
            "linked_instagram": identity["instagram_username"], "sha256": item["sha256"],
            "instagram_media_id": INSTAGRAM_STORY, "photo_id": PHOTO,
            "post_id": meta_id(match.get("post_id")), "meta_creation_time": match.get("creation_time"),
            "verified_at": datetime.now(ISTANBUL).isoformat()}


def main():
    try:
        print(json.dumps(release(os.environ)))
    except MetaRequestError as exc:
        print(json.dumps(exc.diagnostic()))
        return 1
    except (OSError, RuntimeError, ValueError) as exc:
        print(json.dumps(getattr(exc, "diagnostic", None) or {"error": type(exc).__name__, "message": str(exc)}))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
