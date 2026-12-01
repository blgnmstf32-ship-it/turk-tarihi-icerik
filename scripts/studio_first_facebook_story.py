"""Release an approved Page Story after its Instagram counterpart."""
import argparse
from datetime import date, datetime, timedelta
import json
import os
from pathlib import Path
import time

from scripts.facebook_publish import MetaRequestError, meta_id
from scripts.instagram_publish import check_media
from scripts.media_studio import target_for
from scripts.studio_pilot_preflight import HOST, pilot_asset
from scripts.studio_schedule import GRACE, ISTANBUL, PILOT_STORIES, slots

DAY = date(2026, 12, 1)
INSTAGRAM_STORY = "18130268326672204"
PHOTO = "122096462895572627"
PHOTOS = {"bakim": PHOTO, "tarih": "122104045323561762"}


def history_instagram_story(receipt_path, username, *, day=DAY, slot="story-10"):
    for line in receipt_path.read_text(encoding="utf-8").splitlines():
        record = json.loads(line)
        if (record.get("state") == "published" and record.get("brand") == "tarih"
                and record.get("platform") == "instagram" and record.get("format") == "story"
                and record.get("slot") == slot and record.get("username") == username
                and record.get("sha256") == PILOT_STORIES["tarih"]):
            if day != DAY:
                due = slots(day, "tarih", "instagram")[slot][0]
                stamp = datetime.fromisoformat(record["published_at"])
                if stamp.tzinfo is None or not due <= stamp < due + GRACE:
                    continue
            return meta_id(record.get("media_id"))
    raise PermissionError("The original Instagram history pilot has no matching live publication receipt")


def active_page_stories(page):
    result = page.request("GET", f"{page.page_id}/stories", "page_story_duplicate_check",
                          {"limit": 100})
    rows = result.get("data")
    if not isinstance(rows, list) or (result.get("paging") or {}).get("next"):
        raise RuntimeError("The Facebook Page Story list could not be fully checked")
    if any(not isinstance(row, dict) or str(row.get("status")).upper() not in {"PUBLISHED", "ARCHIVED"} for row in rows):
        raise RuntimeError("The Facebook Page Story list returned an unexpected status")
    return [row for row in rows if row["status"].upper() == "PUBLISHED"]


def matching_story(rows, photo):
    return next((row for row in rows if str(row.get("media_id")) == photo), None)


def release(env, *, brand="bakim", instagram_story=INSTAGRAM_STORY, day=DAY, slot="story-10"):
    now = datetime.now(ISTANBUL)
    if now.date() != day or (day == DAY and not 19 <= now.hour <= 22):
        raise PermissionError("The authorized pilot window is closed")
    if any(env.get(key) == "1" for key in ("STUDIO_STOP", "STUDIO_STOP_FACEBOOK", "STUDIO_STOP_FACEBOOK_STORIES")):
        raise PermissionError("The Facebook Story stop control is active")
    if env.get("IG_MEDIA_HOST") != HOST:
        raise PermissionError("The verified pilot media host is required")
    photo = PHOTOS[brand]
    page = target_for(brand, "facebook", env)
    identity = page.verify()
    item = pilot_asset("story_image", PILOT_STORIES[brand])
    check_media(item)
    recent_ig = page.request("GET", f"{page.ig_id}/stories", "instagram_story_proof",
                             {"fields": "id,timestamp", "limit": 25})
    instagram = next((row for row in recent_ig.get("data", []) if row.get("id") == instagram_story), None)
    if instagram is None:
        raise PermissionError("The reviewed Story is not live on the linked Instagram account")
    live_since = datetime.fromisoformat(instagram["timestamp"])
    due = live_since + timedelta(minutes=15)
    if brand == "tarih":
        planned = slots(day, brand, "facebook")[slot][0]
        if (day == DAY and now < planned) or now >= planned + GRACE or not planned <= due < planned + GRACE:
            raise PermissionError("The paired Facebook Story slot is outside the allowed window")
        time.sleep(max(0, (due - datetime.now(ISTANBUL)).total_seconds()))
        if datetime.now(ISTANBUL) >= planned + GRACE:
            raise PermissionError("The paired Facebook Story slot elapsed before the duplicate check")
    elif now < due:
        raise PermissionError("The Facebook duplicate check must follow the Instagram publish window")

    active = active_page_stories(page)
    match = matching_story(active, photo)
    if match is None:
        if active:
            raise PermissionError("The Page already has a Story. Check it for the same Instagram card before sending")
        acknowledged = None
        failure = None
        try:
            acknowledged = page.publish(item, {"id": photo})
        except MetaRequestError as exc:
            failure = exc

        for attempt in range(10):
            if attempt:
                time.sleep(4)
            match = matching_story(active_page_stories(page), photo)
            if match:
                break
            if failure and not failure.ambiguous:
                raise failure
        if match is None:
            raise failure or MetaRequestError("pilot_page_story_readback_unconfirmed")
        if acknowledged is not None and meta_id(match.get("post_id")) != acknowledged:
            raise MetaRequestError("pilot_page_story_id_mismatch")

    return {"brand": brand, "platform": "facebook", "format": "story", "state": "published",
            "linked_instagram": identity["instagram_username"], "sha256": item["sha256"],
            "instagram_media_id": instagram_story, "photo_id": photo,
            "post_id": meta_id(match.get("post_id")), "meta_creation_time": match.get("creation_time"),
            "verified_at": datetime.now(ISTANBUL).isoformat()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--brand", choices=PHOTOS, default="bakim")
    parser.add_argument("--instagram-receipt", type=Path)
    parser.add_argument("--date", type=date.fromisoformat, default=DAY)
    args = parser.parse_args()
    if args.brand == "tarih" and args.instagram_receipt is None:
        parser.error("--instagram-receipt is required for the history pilot")
    if args.date != DAY and (args.brand != "tarih" or args.date <= DAY):
        parser.error("Only the history pilot can recover on a later Story slot")
    slot = "story-10" if args.date == DAY else "story-01"
    try:
        instagram_story = INSTAGRAM_STORY
        if args.brand == "tarih":
            instagram_story = history_instagram_story(args.instagram_receipt, os.environ.get("IG_EXPECTED_USERNAME"),
                                                     day=args.date, slot=slot)
        print(json.dumps(release(os.environ, brand=args.brand, instagram_story=instagram_story, day=args.date, slot=slot)))
    except MetaRequestError as exc:
        print(json.dumps(exc.diagnostic()))
        return 1
    except (OSError, RuntimeError, ValueError) as exc:
        print(json.dumps(getattr(exc, "diagnostic", None) or {"error": type(exc).__name__, "message": str(exc)}))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
