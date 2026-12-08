"""Openly licensed photos from Openverse (Flickr, Wikimedia and other CC collections), no API key.

Only licenses that allow commercial use and modification are accepted (CC0, Public Domain Mark,
CC BY, CC BY-SA); NC and ND works are never fetched. Every entry keeps author, license, license URL
and the landing page so the Reel can credit the photo on screen.
"""
from io import BytesIO
import json
from pathlib import Path
import sys
import time

import requests
from PIL import Image, ImageOps

from scripts import commons_media

API = "https://api.openverse.org/v1/images/"
LICENSES = {"cc0": "CC0", "pdm": "Public Domain", "by": "CC BY", "by-sa": "CC BY-SA"}
HEADERS = {"User-Agent": "TurkTarihiDocumentary/0.7 (openly licensed photos, credited on screen)"}


def license_name(row):
    name = LICENSES.get((row.get("license") or "").lower())
    if not name:
        return None
    version = row.get("license_version") or ""
    return f"{name} {version}".strip() if name.startswith("CC BY") else name


def search(session, query, wait=time.sleep):
    """One search; the public API often answers 504 under load, so retry a few times."""
    for attempt in range(4):
        try:
            response = session.get(API, params={"q": query, "license_type": "commercial,modification",
                                                "page_size": 20, "mature": "false"},
                                   headers=HEADERS, timeout=(8, 25))
            if response.status_code in {429, 500, 502, 503, 504} and attempt < 3:
                wait(4 * (attempt + 1))
                continue
            response.raise_for_status()
            return response.json().get("results", [])
        except (requests.RequestException, ValueError) as exc:
            print(json.dumps({"openverse": query, "error": type(exc).__name__}), file=sys.stderr)
            if attempt == 3:
                return []
            wait(4 * (attempt + 1))
    return []


def fetch_visuals(topic, output_dir, session=requests, limit=10, *, fill=True, max_queries=12, start=0,
                  wait=time.sleep):
    """Same entry format as commons_media.fetch_visuals; files are numbered from start + 1."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    found, seen, fingerprints = [], set(), []
    for query in (topic.get("visual_search_queries") or [])[:max_queries]:
        results = search(session, query, wait)
        print(json.dumps({"openverse": query, "results": len(results)}), file=sys.stderr)
        for row in results:
            name = license_name(row)
            if not name or row.get("id") in seen or (row.get("height") or 0) < 1000:
                continue
            seen.add(row.get("id"))
            try:
                image_response = session.get(row["url"], headers=HEADERS, timeout=(8, 25))
                image_response.raise_for_status()
                if len(image_response.content) > 12_000_000:
                    continue
                with Image.open(BytesIO(image_response.content)) as opened:
                    image = ImageOps.exif_transpose(opened).convert("RGB")
            except (requests.RequestException, OSError, ValueError, KeyError):
                continue
            if max(image.size) > 2560:
                image.thumbnail((2560, 2560), Image.Resampling.LANCZOS)
            portrait, framing = commons_media._portrait(image, fill)
            mark = commons_media._fingerprint(portrait)
            if any((mark ^ other).bit_count() <= 4 for other in fingerprints):
                continue
            fingerprints.append(mark)
            number = start + len(found) + 1
            filename = output_dir / f"{number:02d}_openverse.jpg"
            portrait.save(filename, quality=92, optimize=True)
            full = output_dir / f"{number:02d}_openverse_full.jpg"
            image.save(full, quality=92, optimize=True)
            tags = " ".join(tag.get("name", "") for tag in row.get("tags") or [])
            found.append({
                "file": filename.name, "full": full.name, "title": f"{row.get('title') or ''} {tags}".strip(),
                "artist": row.get("creator") or "Yazar belirtilmemiş", "license": name,
                "license_url": row.get("license_url") or "", "description_url": row.get("foreign_landing_url") or "",
                "query": query, "framing": framing, "source_collection": row.get("source") or "openverse",
            })
            if len(found) >= limit:
                return found
    return found
