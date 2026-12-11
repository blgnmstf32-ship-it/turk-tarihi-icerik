"""Licensed Wikimedia Commons photographs for the scenes of a daily history Reel.

Each topic in data/topics.json carries English Commons search queries. Openly licensed photos
(public domain, CC0, CC BY, CC BY-SA) are fetched, deduplicated, cropped to 9:16 and assigned to
the Reel's scenes; scenes without a good photo keep the original diagram. Every photo carries its
author, license and Commons page on screen and in ATTRIBUTION.json, and is never presented as
anything but what it is (a site, object or archive photograph from Commons).
"""
from hashlib import sha256
import json
from pathlib import Path
import re
from urllib.parse import unquote

from scripts import commons_media, openverse_media, pixabay_media, satellite_locator

ROOT = Path(__file__).resolve().parents[1]
# Scenes whose sentence is about method or sources keep the diagram; the photo goes elsewhere.
# The owner wants no drawn visuals in the Reels (8 Dec 2026): every scene gets a photo.
KEEP_DIAGRAM_LAST = 0
# Different enough from every other picked photo (the render QA wants dhash distance >= 6).
MIN_DISTANCE = 12
# Camera moves cycled over photo scenes so consecutive shots never move the same way.
# No extreme macro zoom (it blurs a photo) and no near-static wide move.
MOTIONS = ("push", "drift", "reveal", "track")
# Only frame-filling photos; a small photo on a blurred matte reads as a slideshow.
FILLED = {"portrait_crop", "landscape_crop"}


def tokens(text):
    return {word for word in re.findall(r"[^\W\d_]{3,}", unquote(text).casefold())}


# Ancient art can be explicit; such photos are not used on Instagram/Facebook.
BLOCKED = {"phallus", "phallic", "ithyphallic", "penis", "nude", "naked", "erotic", "nudity", "genitals"}


def relevant(entry, loose=False):
    """A photo must name at least two words of the query that found it (the Ani cathedral, not the
    ani bird or an unrelated "Aat Ani" house)."""
    found = tokens(entry["title"]) | tokens(entry["description_url"].rsplit("/", 1)[-1].replace("_", " "))
    wanted = tokens(entry["query"])
    # Stock-video search already ranks by the query; one shared word is enough there.
    need = 1 if loose else min(2, len(wanted))
    # Singular/plural and suffixes count as the same word ("lip" ~ "lips").
    shared = sum(1 for w in wanted if any(f.startswith(w) or w.startswith(f) for f in found if len(f) >= 3))
    return shared >= need and not found & BLOCKED


# Extra angles on the topic's first (main) query: more distinct, relevant photos for 12-14 scenes.
ANGLES = ("excavation", "detail", "aerial view", "museum", "relief", "landscape")


BEAUTY_FALLBACK = ["skincare routine", "applying face cream", "face cream jar", "skin care woman",
                   "spa facial treatment", "water drops skin", "cosmetic bottles", "washing face"]


def queries_for(topic_id):
    beauty = json.loads((ROOT / "data" / "beauty_visual_queries.json").read_text(encoding="utf-8"))
    if topic_id in beauty:
        # Narrow topics (peeling, laser) found only 5-8 usable clips for ten scenes (11 Dec); general
        # skincare footage that fits any beauty narration fills the rest after the topic's own queries.
        return list(dict.fromkeys(list(beauty[topic_id]) + BEAUTY_FALLBACK))
    for row in json.loads((ROOT / "data" / "topics.json").read_text(encoding="utf-8")):
        if row["id"] == topic_id:
            base = list(row.get("visual_search_queries") or [])
            if not base:
                return []
            # The main subject is the first query's leading words (e.g. "Gobekli Tepe").
            subject = " ".join(base[0].split()[:2])
            extra = [f"{subject} {angle}" for angle in ANGLES]
            return list(dict.fromkeys(base + extra))
    return []


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def collection(entry):
    source = entry.get("source_collection")
    if not source or source in {"wikimedia", "commons"}:
        return "Wikimedia Commons"
    return {"flickr": "Flickr", "pixabay": "Pixabay", "nasa": "NASA"}.get(source, source.replace("_", " ").title())


def credit(entry):
    author = " ".join(entry["artist"].split())
    if len(author) > 38:
        author = author[:37].rstrip() + "…"
    return f"{author} · {entry['license']} · {collection(entry)}"


def both_collections(topic, folder, limit, **kwargs):
    """History: Commons photos of the real site first, then Pixabay clips, then Openverse.
    Beauty: Pixabay stock video first (product, texture, application), then the photo collections."""
    found = []
    # Clips are heavy to download, convert and render: take only as many as the Reel can use.
    clips = max(1, (limit - 4) // 2)
    if topic.get("brand") == "bakim":
        # Owner decision (9 Dec 2026): beauty uses Pixabay stock video only - open photo archives
        # brought unrelated people and product logos into skincare Reels.
        # Every scene needs its own clip, and the relevance, photographer and look-alike checks
        # drop a few: fetch ten scenes' worth plus spares (5-8 of 10 passed with only 12 on 11 Dec).
        return pixabay_media.fetch_visuals(topic, folder, limit=max(clips + 2, (limit - 4) // 2 + 6), start=0)
    found += commons_media.fetch_visuals(topic, folder, limit=limit, **kwargs)
    if topic.get("brand") != "bakim" and len(found) < clips:
        found += pixabay_media.fetch_visuals(topic, folder, limit=min(6, clips - len(found)), start=len(found))
    found += openverse_media.fetch_visuals(topic, folder, limit=limit, start=len(found))
    return found


def scene_photos(topic_id, scene_count, folder, *, fetch=both_collections, locator=None):
    """Return per-scene file names (None keeps the diagram), shot motions and receipts."""
    queries = queries_for(topic_id)
    if not queries:
        return [None] * scene_count, {}, {}
    pool = Path(folder) / "commons"
    history = any(row["id"] == topic_id for row in
                  json.loads((ROOT / "data" / "topics.json").read_text(encoding="utf-8")))
    found = fetch({"visual_search_queries": queries, "brand": "tarih" if history else "bakim"}, pool, limit=scene_count * 2 + 4, fill=True, width=2560,
                  max_queries=len(queries), max_pages=60)
    pool.mkdir(parents=True, exist_ok=True)
    (pool / "FOUND.json").write_text(json.dumps(found, ensure_ascii=False))
    used_by_author = {}
    # Spread the photos over the queries so one object does not fill the whole Reel.
    per_query = -(-(scene_count - KEEP_DIAGRAM_LAST) // max(1, len(queries))) + 1
    used_by_query = {}
    from PIL import Image, ImageOps
    chosen, prints = [], []
    for entry in found:
        clip = entry.get("framing", "").startswith("stock_video")
        if not relevant(entry, loose=clip) or not (clip or entry.get("framing") in FILLED):
            continue
        # Two photos at most per query and per photographer (near-identical frames of one visit).
        # (Stock clips are scarce and already varied by the search; only the photographer cap applies.)
        if (not clip and used_by_query.get(entry["query"], 0) >= per_query) or used_by_author.get(entry["artist"], 0) >= 2:
            continue
        with Image.open(pool / entry["file"]) as image:
            mark = commons_media._fingerprint(image)
        if any((mark ^ other).bit_count() < MIN_DISTANCE for other in prints):
            continue
        prints.append(mark)
        used_by_query[entry["query"]] = used_by_query.get(entry["query"], 0) + 1
        used_by_author[entry["artist"]] = used_by_author.get(entry["artist"], 0) + 1
        chosen.append(entry)
    usable = scene_count - KEEP_DIAGRAM_LAST
    # Too few distinct photos: wide photos give a second, different crop (left or right part).
    extra = []
    for entry in list(chosen):
        if len(chosen) + len(extra) >= usable or not entry.get("full") or entry.get("video"):
            continue
        with Image.open(pool / entry["full"]) as image:
            image = image.convert("RGB")
            if image.height < 1420:
                continue
            for side, centering in (("left", (0.0, 0.5)), ("right", (1.0, 0.5)), ("detail", None)):
                if centering is None:
                    # A closer look at the middle of a large photo (no upscaling beyond ~1.35x).
                    box_h = int(image.height * 0.72)
                    box_w = int(box_h * 9 / 16)
                    if box_h < 1420:
                        continue
                    left, top = (image.width - box_w) // 2, (image.height - box_h) // 2
                    crop = image.crop((left, top, left + box_w, top + box_h)).resize((1080, 1920), Image.Resampling.LANCZOS)
                else:
                    crop = ImageOps.fit(image, (1080, 1920), method=Image.Resampling.LANCZOS, centering=centering)
                mark = commons_media._fingerprint(crop)
                if any((mark ^ other).bit_count() < MIN_DISTANCE for other in prints):
                    continue
                name = f"{Path(entry['file']).stem}_{side}.jpg"
                crop.save(pool / name, quality=92, optimize=True)
                prints.append(mark)
                extra.append({**entry, "file": name, "framing": f"second_crop_{side}"})
                # One extra crop per photo: more makes the Reel feel like one picture on repeat.
                break
    chosen += extra[:max(0, usable - len(chosen))]
    chosen = contrast_order(chosen, pool)
    # History: the second scene is a real satellite descent onto the place (NASA Blue Marble).
    if locator is None and (fetch is both_collections or (pool / "locator.json").is_file()):
        locator = satellite_locator.make
    if history and locator and scene_count >= 3:
        try:
            place = locator(topic_id, pool)
        except Exception as exc:  # the locator is a bonus shot; a failure keeps the photos
            print(json.dumps({"satellite_locator": type(exc).__name__}))
            place = None
        if place:
            chosen = (chosen[:1] + [place] + chosen[1:])[:max(len(chosen), 2)]
    names, motions, receipts = [None] * scene_count, {}, {}
    label = "ALAN / ESER FOTOĞRAFI" if history else "FOTOĞRAF"
    # Spread photos over the Reel (hook first) and keep diagrams in between when photos are few.
    if chosen:
        step = max(1, usable // len(chosen)) if len(chosen) < usable else 1
        slots = list(range(0, usable, step))[:len(chosen)]
        for count, (index, entry) in enumerate(zip(slots, chosen)):
            video = entry.get("video")
            name = f"scene-{index + 1:02d}.mp4" if video else f"scene-{index + 1:02d}.jpg"
            target = Path(folder) / name
            target.write_bytes((pool / (video or entry["file"])).read_bytes())
            names[index] = name
            motions[index] = MOTIONS[count % len(MOTIONS)]
            receipts[name] = {
                # Stock clips are representative, never the actual site or event.
                "label": ("UYDU GÖRÜNTÜSÜ" if entry.get("framing") == "satellite_locator" else
                          "TEMSİLÎ STOK GÖRÜNTÜ" if history else "STOK VİDEO") if video else label,
                "attribution": credit(entry), "title": entry["title"],
                "license": entry["license"], "license_url": entry.get("license_url", ""),
                "collection": collection(entry),
                "source": entry["description_url"], "query": entry["query"], "framing": entry["framing"],
                "delivered_sha256": digest(target), "preview_frame_reviewed": False,
                "review": "automated_commons_license",
                **({"probe": pixabay_media.probe(target)} if video else {}),
            }
    return names, motions, receipts


def contrast_order(entries, pool):
    """Order photos so neighbours look clearly different.

    Every scene change is a planned cut that the render QA must see; two similar neighbours (or two
    crops of one photo) hide the cut and fail the Reel. The hook photo stays first; each next photo is
    the remaining one from another source photo that differs most from the previous one.
    """
    if len(entries) < 3:
        return entries
    from PIL import Image, ImageStat
    looks = {}
    for entry in entries:
        with Image.open(pool / entry["file"]) as image:
            small = image.convert("RGB").resize((27, 48))
            looks[entry["file"]] = (commons_media._fingerprint(image), ImageStat.Stat(small).mean)

    def distance(a, b):
        (mark_a, mean_a), (mark_b, mean_b) = looks[a["file"]], looks[b["file"]]
        return (mark_a ^ mark_b).bit_count() + sum(abs(x - y) for x, y in zip(mean_a, mean_b)) / 12

    def source(entry):
        return entry.get("full") or entry["file"]

    ordered, rest = [entries[0]], entries[1:]
    while rest:
        last = ordered[-1]
        others = [e for e in rest if source(e) != source(last)] or rest
        best = max(others, key=lambda e: distance(last, e))
        ordered.append(best)
        rest.remove(best)
    return ordered


def prepare(topic_id, scene_count, folder, reuse=False, **kwargs):
    """Networked step: fetch, assign and record the photos (SCENES.json + ATTRIBUTION.json)."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    if reuse and "fetch" not in kwargs:
        cached = json.loads((folder / "commons" / "FOUND.json").read_text())
        kwargs["fetch"] = lambda topic, pool, limit, **_: cached
    for old in folder.glob("scene-*.jpg"):
        old.unlink()
    names, motions, receipts = scene_photos(topic_id, scene_count, folder, **kwargs)
    (folder / "ATTRIBUTION.json").write_text(json.dumps(receipts, ensure_ascii=False, indent=2), encoding="utf-8")
    (folder / "SCENES.json").write_text(json.dumps({"topic": topic_id, "names": names,
                                                     "motions": {str(k): v for k, v in motions.items()}}, indent=2))
    return names


def planned_scenes(folder):
    manifest = Path(folder) / "SCENES.json"
    return len(json.loads(manifest.read_text())["names"]) if manifest.is_file() else None


def load_prepared(folder, topic_id, scene_count):
    """Offline render step: use prepared photos only when every receipt still matches its file."""
    folder = Path(folder)
    manifest = folder / "SCENES.json"
    if not manifest.is_file():
        return [None] * scene_count, {}, {}
    plan = json.loads(manifest.read_text())
    receipts = json.loads((folder / "ATTRIBUTION.json").read_text(encoding="utf-8"))
    names = plan["names"]
    if plan["topic"] != topic_id or len(names) != scene_count:
        raise ValueError("Prepared scene photos belong to another Reel")
    for name in filter(None, names):
        if name not in receipts or digest(folder / name) != receipts[name]["delivered_sha256"]:
            raise ValueError("A prepared scene photo diverged from its attribution receipt")
    return names, {int(k): v for k, v in plan["motions"].items()}, {n: receipts[n] for n in filter(None, names)}


def main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--topic", required=True)
    parser.add_argument("--scenes", type=int, default=10)
    parser.add_argument("--input", type=Path, help="Edition brief folder: count the paced scenes of the topic")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    scenes, minimum = args.scenes, args.scenes
    if args.input:
        from scripts import studio_edition_render as render
        brand, row = render.reviewed(args.input)[args.topic]
        lines = row["script"].splitlines()
        minimum = len(lines)
        scenes = (len(render.paced(lines, render.spec_for(args.topic, brand, row)["headings"])[0])
                  if brand == "tarih" else len(lines))
    names = prepare(args.topic, scenes, args.out)
    found = sum(1 for name in names if name)
    if found < scenes and found >= minimum:
        # Fewer photos than paced scenes: use fewer (still >= the recorded lines) scenes instead.
        names = prepare(args.topic, found, args.out, reuse=True)
    print(json.dumps({"topic": args.topic, "photo_scenes": [i + 1 for i, n in enumerate(names) if n]}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
