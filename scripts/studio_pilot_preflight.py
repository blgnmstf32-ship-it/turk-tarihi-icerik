"""Check the approved Reel and Facebook Story media without publishing a post."""
import argparse
import json
import os
import time

from scripts.facebook_publish import IG_SCOPES, MetaRequestError, inspect_token, meta_id
from scripts.instagram_publish import check_media
from scripts.media_studio import target_for
from scripts.studio_schedule import BRANDS, PILOT_STORIES, PILOT_TOPICS, PLATFORMS


HOST = "blgnmstf32-ship-it.github.io"


def pilot_asset(kind, digest):
    suffix = "mp4" if kind == "reel" else "jpg"
    return {"kind": kind, "sha256": digest, "url": f"https://{HOST}/turk-tarihi-icerik/media/{digest}.{suffix}"}


def wait_ready(reader, *, attempts=20, interval=4):
    for _ in range(attempts):
        state = reader()
        if state is True or state == "FINISHED":
            return
        if state in {"ERROR", "EXPIRED"}:
            raise RuntimeError("Meta rejected the media container")
        time.sleep(interval)
    raise TimeoutError("The unpublished media was not ready within the preflight window")


def preflight(brand, platform, env):
    if env.get("IG_MEDIA_HOST") != HOST:
        raise ValueError("The pilot host must be the verified Pages host")
    page = target_for(brand, "facebook", env)
    page.verify()
    reel = pilot_asset("reel", PILOT_TOPICS[brand][1])
    check_media(reel)
    if platform == "instagram":
        instagram = target_for(brand, platform, env)
        report = instagram.verify()
        if not report["business_type_declared_by_owner"] or not report["available_api_posts"]:
            raise PermissionError("Instagram Business confirmation and quota are required")
        inspect_token(page.session, page.token, page.app_token, page.app_id, IG_SCOPES,
                      {"PAGE"}, {page.page_id, instagram.account_id})
        result = page.request("POST", f"{instagram.account_id}/media", "instagram_reel_preflight",
                              {"media_type": "REELS", "video_url": reel["url"]})
        reel_id = meta_id(result.get("id"))
        wait_ready(lambda: page.request("GET", reel_id, "instagram_container_status",
                                        {"fields": "status_code"}).get("status_code"))
        prepared = {"reel_container_id": reel_id}
    else:
        if not page.story_edge():
            raise PermissionError("Facebook Stories could not be read")
        remote = page.allocate(reel)
        page.upload(reel, remote)
        wait_ready(lambda: page.ready(reel, remote))
        story = pilot_asset("story_image", PILOT_STORIES[brand])
        check_media(story)
        photo = page.allocate(story)
        prepared = {"reel_upload_id": remote["id"], "unpublished_story_photo_id": photo["id"]}
    return {"brand": brand, "platform": platform, **prepared, "published": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--brand", choices=BRANDS, required=True)
    parser.add_argument("--platform", choices=PLATFORMS, required=True)
    args = parser.parse_args()
    try:
        print(json.dumps(preflight(args.brand, args.platform, os.environ)))
    except MetaRequestError as exc:
        print(json.dumps(exc.diagnostic()))
        return 1
    except (OSError, RuntimeError, ValueError) as exc:
        print(json.dumps(getattr(exc, "diagnostic", None) or {"error": type(exc).__name__, "message": str(exc)}))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
