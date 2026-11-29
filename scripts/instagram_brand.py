"""Local brand identity contracts for review-only production."""
from functools import lru_cache
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


@lru_cache(maxsize=1)
def profiles():
    return json.loads((ROOT / "config/instagram_brands.json").read_text(encoding="utf-8"))


def identity(brand, *, platform="instagram", language="tr"):
    config = profiles()
    profile = config["brands"][brand]
    adapter = config["platforms"][platform]
    if not adapter["draft_adapter"]:
        raise ValueError(f"{platform} taslak adaptörü kapalı.")
    locale = profile["languages"][language]
    return {
        "version": config["version"], "brand": brand, "platform": platform, "language": language,
        "name": profile["name"], "display_mark": profile["name"] or locale["preview_mark"],
        "name_status": "fixed" if profile["name"] else "pending_user_choice",
        "design_status": "approved" if profile["design_approved"] else "preview",
        "selected_design": dict(profile["selected_design"]) if profile.get("selected_design") else None,
        "target_username": profile.get("target_username"), "voice": profile["voice"], "colors": dict(profile["colors"]), "fonts": dict(profile["fonts"]),
        "story_style": profile["story_style"], "cover_label": locale["cover_label"],
        "promise": locale["promise"], "cover_text_box": list(adapter["cover_text_box"]),
        "cover_size": list(adapter["cover"]), "story_size": list(adapter["story"]),
        "avatar_size": list(adapter["avatar"]), "search_terms": list(locale["search_terms"]),
        "human_review_required": True, "auto_publish": False,
    }


def specialist_task(brand, role_id):
    return profiles()["brands"][brand]["role_tasks"].get(str(role_id))
