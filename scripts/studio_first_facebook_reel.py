"""Release only the two reviewed, already uploaded 1 December Facebook Reels."""
import argparse
from datetime import date, datetime, timedelta
import json
import os
import time

from scripts.facebook_publish import MetaRequestError
from scripts.instagram_publish import check_media
from scripts.media_studio import target_for
from scripts.studio_pilot import FACEBOOK_COPY
from scripts.studio_pilot_preflight import HOST, pilot_asset
from scripts.studio_schedule import GRACE, ISTANBUL, PILOT_TOPICS, slots

DAY = date(2026, 12, 1)
UPLOADS = {
    "bakim": ("2138104280133013", "Güneş koruyucuda sayı, kapsam ve talimat"),
    "tarih": ("1193890696654818", "Reşit Taşı: Bir kararname nasıl okundu?"),
}


def video_state(page, video):
    row = page.request("GET", video, "pilot_video_status", {"fields": "id,from,status,created_time"})
    if row.get("id") != video or (row.get("from") or {}).get("id") != page.page_id:
        raise PermissionError("The prepared video does not belong to the verified Page")
    status = row.get("status") or {}
    return row, status


def meta_publish_time(phase):
    value = phase.get("publish_time")
    if isinstance(value, str) and value.isdecimal():
        value = int(value)
    if type(value) is int:
        return datetime.fromtimestamp(value, ISTANBUL)
    if isinstance(value, str):
        return datetime.fromisoformat(value).astimezone(ISTANBUL)
    return None


def published_receipt(receipt, phase):
    actual = meta_publish_time(phase)
    checked_at = datetime.now(ISTANBUL)
    due = datetime.fromisoformat(receipt["planned_at"])
    # A completed Facebook Reel can retain the upload time in publish_time.
    valid_time = actual is not None and due <= actual <= checked_at
    return {**receipt, "state": "published", "media_id": receipt["upload_id"],
            "published_at": actual.isoformat() if valid_time else None, "verified_at": checked_at.isoformat()}


def release(brand, env):
    due = slots(DAY, brand, "facebook")["reel-2"][0]
    deadline = due + GRACE
    now = datetime.now(ISTANBUL)
    if now.date() != DAY or now >= deadline:
        raise PermissionError("The one-time Reel slot has closed")
    if any(env.get(key) == "1" for key in ("STUDIO_STOP", "STUDIO_STOP_FACEBOOK", "STUDIO_STOP_FACEBOOK_REELS")):
        raise PermissionError("The Facebook Reel stop control is active")
    if env.get("IG_MEDIA_HOST") != HOST:
        raise PermissionError("The verified pilot media host is required")
    page = target_for(brand, "facebook", env)
    identity = page.verify()
    video, title = UPLOADS[brand]
    item = pilot_asset("reel", PILOT_TOPICS[brand][1])
    check_media(item)
    attribution = f"https://{HOST}/turk-tarihi-icerik/atiflar/{brand}.html"
    copyright_note = "Görsel kaynakları ve lisanslar"
    caption, tags = FACEBOOK_COPY[brand].rsplit("\n\n", 1)
    description = f"{caption}\n\n{copyright_note} · {attribution}\n\n{tags}"
    receipt = {"brand": brand, "platform": "facebook", "format": "reel", "page_id": identity["page_id"],
               "linked_instagram": identity["instagram_username"], "upload_id": video, "sha256": item["sha256"],
               "planned_at": due.isoformat()}

    # Meta can hold a Reel in its own scheduler when the slot is far enough away.
    scheduled = due - datetime.now(ISTANBUL) >= timedelta(minutes=15)
    if not scheduled:
        time.sleep(max(0, (due - datetime.now(ISTANBUL)).total_seconds()))
    if datetime.now(ISTANBUL) >= deadline:
        raise PermissionError("The publishing window elapsed during preparation")

    _, status = video_state(page, video)
    publishing = status.get("publishing_phase") or {}
    if publishing.get("publish_status") == "published":
        return published_receipt(receipt, publishing)
    if (publishing.get("status") != "not_started" or publishing.get("publish_status")
            or (status.get("uploading_phase") or {}).get("status") != "complete"):
        raise PermissionError("The prepared video is already scheduled, processing, or in an unexpected state")

    payload = {"upload_phase": "finish", "video_id": video, "video_state": "SCHEDULED" if scheduled else "PUBLISHED",
               "title": title, "description": description, "is_ai_generated": "true"}
    if scheduled:
        payload["scheduled_publish_time"] = str(int(due.timestamp()))
    failure = None
    try:
        ack = page.request("POST", f"{page.page_id}/video_reels", "pilot_reel_finish", payload)
        if ack.get("success") is not True:
            failure = MetaRequestError("pilot_reel_finish_unconfirmed")
    except MetaRequestError as exc:
        # The finish request is never sent again after a lost or ambiguous response.
        failure = exc

    for attempt in range(12 if not scheduled else 5):
        if attempt:
            time.sleep(5)
        _, status = video_state(page, video)
        phase = status.get("publishing_phase") or {}
        state = phase.get("publish_status")
        if state == "published":
            return published_receipt(receipt, phase)
        if scheduled and state == "scheduled" and meta_publish_time(phase) == due:
            return {**receipt, "state": "scheduled", "confirmed_at": datetime.now(ISTANBUL).isoformat()}
        if failure and not failure.ambiguous:
            raise failure
    if failure:
        raise failure
    raise MetaRequestError("pilot_reel_state_unconfirmed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--brand", choices=UPLOADS, required=True)
    args = parser.parse_args()
    try:
        print(json.dumps(release(args.brand, os.environ)))
    except MetaRequestError as exc:
        print(json.dumps(exc.diagnostic()))
        return 1
    except (OSError, RuntimeError, ValueError) as exc:
        print(json.dumps(getattr(exc, "diagnostic", None) or {"error": type(exc).__name__, "message": str(exc)}))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
