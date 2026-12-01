"""Verify a deployed 15N.2 pilot by HTTPS, MIME type, and the reviewed SHA-256."""
from argparse import ArgumentParser
import json
from pathlib import Path
from urllib.parse import urlsplit

from scripts.instagram_publish import check_media, hex_sha, safe_public_url


def disk_objects(directory):
    for path in sorted(directory.iterdir()):
        kind = {".mp4": "reel", ".jpg": "story_image"}.get(path.suffix.lower())
        if kind is None or not path.is_file() or path.is_symlink():
            raise ValueError("Only approved MP4 and JPEG media are expected")
        yield kind, {"object": path.name, "sha256": path.stem}


def staged_objects(staged):
    for brand in ("tarih", "bakim"):
        content = staged["brands"][brand]
        yield "reel", content["reel"]
        yield "story_image", content["cover"]
        for story in content["stories"]:
            yield "story_image", story


def verify_objects(objects, origin, *, check=check_media):
    if not safe_public_url(origin):
        raise ValueError("Use a public HTTPS base URL")
    parsed = urlsplit(origin)
    if parsed.query or parsed.path.endswith("//"):
        raise ValueError("The HTTPS base URL cannot have query parameters")
    entries = {}
    for kind, obj in objects:
        suffix = ".mp4" if kind == "reel" else ".jpg"
        digest = obj["sha256"]
        if not hex_sha(digest) or obj["object"] != digest + suffix or digest in entries:
            raise ValueError("Pilot object does not match a unique SHA-256 file name")
        entries[digest] = {"kind": kind, "url": f"{origin.rstrip('/')}/media/{digest}{suffix}",
                           "sha256": digest}
    if len(entries) != 24 or sum(item["kind"] == "reel" for item in entries.values()) != 2:
        raise ValueError("Pilot preflight expected two Reels and 22 JPEGs")
    for item in entries.values():
        check(item)
    return {"https_objects_verified": len(entries), "reels": 2, "stories": 20, "covers": 2,
            "host": parsed.hostname}


def main():
    parser = ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--staged", type=Path)
    source.add_argument("--media-dir", type=Path)
    parser.add_argument("--base-url", required=True)
    args = parser.parse_args()
    objects = (disk_objects(args.media_dir) if args.media_dir else
               staged_objects(json.loads(args.staged.read_text(encoding="utf-8"))))
    print(json.dumps(verify_objects(objects, args.base_url), ensure_ascii=False))


if __name__ == "__main__":
    main()
