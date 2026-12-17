"""Istanbul publication schedule and validation for shared studio media."""
from datetime import date, datetime, time, timedelta, timezone
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo
import re
import json
from pathlib import Path

from scripts.instagram_publish import BRANDS, TYPES, hex_sha, safe_public_url

ISTANBUL = ZoneInfo("Europe/Istanbul")
PLATFORMS = ("instagram", "facebook")
GRACE = timedelta(minutes=12)
EXPERIMENT_DAYS = 14
OPERATIONS = {
    "00:30": "research", "01:00": "editorial", "02:00": "production",
    "06:00": "quality", "07:00": "package", "23:30": "insights",
}
REELS = {"tarih": ("12:30", "20:30"), "bakim": ("11:30", "19:00")}
STORIES = {
    "tarih": (
        ("08:00", "Günün tarihi bilgisi"), ("09:30", "Bilinmeyen gerçek"),
        ("11:00", "Tarihi eser veya belge"), ("12:00", "Birinci Reels tanıtımı"),
        ("13:00", "Birinci Reels sonrası ek bilgi"), ("15:30", "Tarihi olay"),
        ("17:00", "Arkeolojik keşif"), ("19:30", "Tarihi gizem"),
        ("20:00", "İkinci Reels tanıtımı"), ("22:00", "İkinci Reels sonrası bilgi"),
    ),
    "bakim": (
        ("08:00", "Sabah bakım önerisi"), ("09:30", "Bakım hatası"),
        ("11:00", "Birinci Reels tanıtımı"), ("12:00", "Birinci Reels sonrası bilgi"),
        ("14:00", "Kozmetik içerik bilgisi"), ("15:30", "Doğru bilinen yanlış"),
        ("17:00", "Ürün etiketi incelemesi"), ("18:30", "İkinci Reels tanıtımı"),
        ("19:30", "İkinci Reels sonrası bilgi"), ("22:00", "Akşam bakım bilgisi"),
    ),
}
VOICES = {"tarih": "Charon", "bakim": "Sulafat"}
PAUSED_FILE = Path(__file__).resolve().parents[1] / "config" / "studio_paused_brands.json"


def paused_brands():
    """Brands the owner has stopped: no new Reels are produced and nothing queued is published."""
    try:
        return set(json.loads(PAUSED_FILE.read_text(encoding="utf-8")).get("paused", []))
    except FileNotFoundError:
        return set()
# Owner-approved backup narrator (3 Dec 2026): used only when the Gemini take cannot be recorded.
# yazgi-tts-1 is Apache-2.0 (code and weights); its training data is CC BY / CC0 / Apache-2.0.
FALLBACK_VOICES = {"tarih": "yazgi-male-04"}
FALLBACK_MODEL = "yazgi-tts-1"
NARRATORS = {brand: {voice, *([FALLBACK_VOICES[brand]] if brand in FALLBACK_VOICES else [])}
             for brand, voice in VOICES.items()}
QUALITY = {
    "facts", "sources", "rights", "disclosures", "hook", "storytelling", "retention",
    "picture", "audio", "captions", "duplicates", "meta_policy",
}
PILOT_TOPICS = {
    "tarih": ("rosetta-yazi-izleri-15n", "6fb9a9c16cea605a225cfc33c149db321cf6088792d373f34c5d8fde89d0f497"),
    "bakim": ("spf-etiket-makro-15n", "990276b6f69de51ccbde6c02ee298610d2d605a646ab9de600acf1e1582185bf"),
}
PILOT_STORIES = {
    "tarih": "f544306782839e7fa0aee612ebd5960e7c774cfbfbdea6018e0c19028797f89b",
    "bakim": "8b291f7458bb46c9b592418a83169c0c16d8728b4670ca1385fd53ae77aa6fb2",
}
TOPIC = re.compile(r"[a-z0-9][a-z0-9_-]{0,94}")


def local_time(day, hhmm):
    return datetime.combine(day, time.fromisoformat(hhmm), ISTANBUL)


# Brief slot of the extra, fully produced Reel that replaces a primary Reel failing its checks.
SPARE = "spare"


def slots(day, brand, platform):
    delay = timedelta(minutes=15 if platform == "facebook" else 0)
    result = {}
    for i, clock in enumerate(REELS[brand], 1):
        result[f"reel-{i}"] = (local_time(day, clock) + delay, f"Reels {i}")
    for i, (clock, description) in enumerate(STORIES[brand], 1):
        result[f"story-{i:02}"] = (local_time(day, clock) + delay, description)
    return result


def plan(day):
    return {
        "day": day.isoformat(), "timezone": ISTANBUL.key, "baseline_days": EXPERIMENT_DAYS,
        "operations": [{"name": name, "local": local_time(day, hhmm).isoformat(),
                        "utc": local_time(day, hhmm).astimezone(timezone.utc).isoformat()}
                       for hhmm, name in OPERATIONS.items()],
        "delivery": [
            {"brand": brand, "platform": platform, "slot": name, "description": explanation,
             "local": at.isoformat(), "utc": at.astimezone(timezone.utc).isoformat()}
            for brand in BRANDS for platform in PLATFORMS for name, (at, explanation) in
            sorted(slots(day, brand, platform).items(), key=lambda pair: pair[1][0])
        ],
    }


def _public_file(url, host, digest, extension):
    if not host or not safe_public_url(url) or not hex_sha(digest):
        raise ValueError("Media requires an approved HTTPS host and SHA-256")
    parsed = urlsplit(url)
    if parsed.hostname != host or parsed.query or parsed.path.rsplit("/", 1)[-1] != digest + extension:
        raise ValueError("Media URL must point to the exact content-addressed object")


def _caption(value, platform):
    if not isinstance(value, str) or not value.strip() or len(value) > 2200:
        raise ValueError("An original platform caption is required for each Reel")
    tags = re.findall(r"(?<!\w)#(\w+)", value)
    low, high = (3, 5) if platform == "instagram" else (1, 3)
    if not low <= len(tags) <= high or len({tag.casefold() for tag in tags}) != len(tags):
        raise ValueError("Platform hashtag counts or uniqueness do not match the publication policy")


def edition(rows, host, *, pilot=False):
    day, brand = date.fromisoformat(rows["day"]), rows["brand"]
    if brand not in BRANDS:
        raise ValueError("Unknown studio brand")
    items = rows["items"]
    if not isinstance(items, list) or not items:
        raise ValueError("A studio edition requires media entries")
    accepted = {}
    topics = set()
    hashes = set()
    for item in items:
        slot, kind, digest = item["slot"], item["kind"], item["sha256"]
        if (slot not in slots(day, brand, "instagram") or slot in accepted or digest in hashes
                or kind not in TYPES or (kind == "reel") != slot.startswith("reel-")):
            raise ValueError("Invalid or repeated studio slot, kind or media hash")
        _public_file(item["url"], host, digest, TYPES[kind][0])
        quality = item["quality"]
        if any(quality.get(key) is not True for key in QUALITY) or not hex_sha(quality.get("receipt_sha256")):
            raise ValueError("The quality receipt has an unchecked gate")
        if not re.fullmatch(r"[^\n]{2,160}", item.get("title", "")):
            raise ValueError("A short title is required")
        if not TOPIC.fullmatch(item.get("topic_id", "")) or type(item.get("ai_generated")) is not bool:
            raise ValueError("Topic identity and AI disclosure must be explicit")
        if kind == "reel":
            topic = item["topic_id"]
            if topic in topics or set(item["captions"]) != set(PLATFORMS):
                raise ValueError("Use different topics and two platform captions")
            topics.add(topic)
            for platform, value in item["captions"].items():
                _caption(value, platform)
            if item["captions"]["facebook"] == item["captions"]["instagram"]:
                raise ValueError("Adapt each Reel description to the platform")
            if (item["voice"] not in NARRATORS[brand] or item["resolution"] != [1080, 1920] or item["fps"] != 30
                    or type(item["duration_seconds"]) not in {int, float} or not 60 <= item["duration_seconds"] <= 75):
                raise ValueError("Reel narration or media format failed the studio policy")
            if pilot:
                if (topic, digest) != PILOT_TOPICS[brand]:
                    raise ValueError("Pilot Reel must match the approved 15N.2 media")
            elif type(quality.get("curiosity")) not in {float, int} or not 9 <= quality["curiosity"] <= 10:
                raise ValueError("The Reel did not meet the curiosity threshold")
            if cover := item.get("cover"):
                _public_file(cover["url"], host, cover["sha256"], ".jpg")
        else:
            if item.get("captions") or item.get("cover"):
                raise ValueError("Story copy must be carried in its media")
            if item["ai_generated"] and item.get("ai_disclosure_in_media") is not True:
                raise ValueError("AI-generated Stories require an on-media disclosure")
            if pilot and (slot != "story-01" or digest != PILOT_STORIES[brand]):
                raise ValueError("Pilot Story must match the first approved 15N.2 card")
        accepted[slot] = item
        hashes.add(digest)
    if pilot and (len(topics) > 1 or len(accepted) > 2):
        raise ValueError("Pilot is limited to one Reel and one Story per brand")
    return day, brand, accepted
