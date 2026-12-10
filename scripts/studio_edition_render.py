"""Render a reviewed studio edition (any date) without another model call."""
import argparse
from collections import Counter
import json
from pathlib import Path

from PIL import Image

from scripts import beauty_studio, capacity_15b as batch, render_capacity_15g as reel
from scripts.skill_registry import registry_view
from scripts import studio_scene_media as scene_media
from scripts.studio_schedule import SPARE


# Ten original visual beats per approved voice take. Story cards use five concise facts from each take.
TOPICS = {
    "antikythera-disli": {
        "brand": "tarih", "place": "Antikitera", "era": "Antik Yunan",
        "hint": "Türkçe belgesel. Antikitera mekanizması, sünger dalgıçları, bronz dişliler.",
        "headings": ["Tutulma hesabı", "Batığın keşfi", "Bronz dişliler", "Röntgen tomografisi", "Dişli ve kadran",
                     "Güneş ve Ay tutulmaları", "Takvim döngüleri", "Kayıp parçalar", "Temsilî model", "Gökyüzünü hesaplamak"],
        "stories": [(1, "ship", 1), (2, "trade", 0), (3, "seal", 0), (5, "islands", 0), (7, "tablet", 0)],
    },
    "pig-war-1859": {
        "brand": "tarih", "place": "San Juan Adası", "era": "1859–1872",
        "hint": "Türkçe belgesel. San Juan Adası, Domuz Savaşı, Hudson Körfezi Şirketi.",
        "headings": ["Bir domuz, iki ülke", "Bahçedeki olay", "Hudson Körfezi Şirketi", "Tartışmalı ada", "Sınır ve su yolları",
                     "Kriz adaya taşınıyor", "İki ayrı kamp", "Uluslararası karar", "Domuz Savaşı", "Park Servisi kaydı"],
        "stories": [(1, "garden", 0), (2, "trade", 0), (3, "islands", 0), (6, "gate", 0), (7, "seal", 0)],
    },
    "cilt-bariyeri-katmanlari": {
        "brand": "bakim", "hint": "Türkçe anlatım. Cilt bariyeri, epidermis, DermNet, Kaynaklar.",
        "headings": ["Cildin dış bariyeri", "Su kaybı", "Tuğla benzetmesi", "Koruyucu tabaka", "Bariyerin işlevi",
                     "Nazik temizleme", "Temiz havluyla kurutma", "Süren kuruluk", "Tuğla ve harç", "Kaynaklar"],
        "stories": [(1, "drop", 0), (2, "layers", 0), (4, "layers", 0), (5, "flask", 1), (6, "drop", 1)],
    },
    "nazik-sac-bakimi": {
        "brand": "bakim", "hint": "Türkçe anlatım. Saç derisi, şampuan, saç kremi, Amerika Dermatoloji Akademisi.",
        "headings": ["Saç bakım rutini", "Şampuan ve saç derisi", "Saç uçları", "Saç kremi", "Havlu ve sürtünme",
                     "Nazik tarama", "Isı ayarı", "Saç tipine göre bakım", "Günlük alışkanlık", "Rehber"],
        "stories": [(1, "flask", 0), (3, "shelf", 0), (4, "hair", 0), (5, "hair", 0), (6, "air", 0)],
    },
}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


# Story card motifs used when a brief has no hand-tuned story plan.
DEFAULT_MOTIFS = {"tarih": ("tablet", "trade", "rock", "islands", "roof"),
                  "bakim": ("drop", "flask", "sun", "calendar", "drop")}
DEFAULT_STORY_LINES = (1, 2, 3, 5, 7)


def heading_for(line, limit=34):
    """Derive a short scene heading from the first clause of a narration line."""
    clause = line.replace("?", ".").replace("!", ".").split(". ", 1)[0].split(", ", 1)[0].strip(" .")
    words, out = clause.split(), []
    for word in words:
        if len(" ".join(out + [word])) > limit:
            break
        out.append(word)
    return " ".join(out or words[:3])[:limit] or "Sahne"


def spec_for(key, brand, row):
    """Return the scene/story plan for a topic: hand-tuned for the Dec 3 edition, derived otherwise."""
    if key in TOPICS:
        return TOPICS[key]
    lines = row["script"].splitlines()
    headings = row.get("headings") or [heading_for(line) for line in lines]
    source_count = max(1, len(sources(row)))
    stories = [(index, motif, position % source_count)
               for position, (index, motif) in enumerate(zip(DEFAULT_STORY_LINES, DEFAULT_MOTIFS[brand]))]
    opening = lines[0].strip()
    names = sorted({w.strip(".,;:!?’'\"()") for line in lines for w in line.split()
                    if w[:1].isupper() and len(w.strip(".,;:!?’'\"()")) > 3}, key=str.casefold)[:12]
    spec = {"brand": brand, "hint": row.get("hint") or
            f"Türkçe {'belgesel' if brand == 'tarih' else 'anlatım'}. {row['title']} {opening} {', '.join(names)}.",
            "headings": headings, "stories": stories}
    if brand == "tarih":
        spec.update(place=row.get("place"), era=row.get("era"))
    return spec


# Pace: long recorded lines become two shorter scenes so a picture changes every ~3-4 seconds.
MAX_SCENES = 14
MIN_SPLIT_WORDS = 12
MIN_PART_WORDS = 5


def paced(lines, headings, max_scenes=MAX_SCENES):
    """Split the longest lines (never the hook or the closing line) into two scenes each."""
    words = [line.split() for line in lines]
    budget = max_scenes - len(lines)
    candidates = sorted((i for i in range(1, len(lines) - 1) if len(words[i]) >= MIN_SPLIT_WORDS),
                        key=lambda i: -len(words[i]))[:max(0, budget)]
    out_lines, out_headings = [], []
    for i, (line, heading) in enumerate(zip(lines, headings, strict=True)):
        if i not in candidates:
            out_lines.append(line)
            out_headings.append(heading)
            continue
        parts = words[i]
        middle = len(parts) / 2
        # Prefer a sentence end, then a clause boundary, near the middle; else the middle word.
        def bounds(marks):
            return [k + 1 for k, word in enumerate(parts[:-1]) if word.endswith(marks)
                    and MIN_PART_WORDS <= k + 1 <= len(parts) - MIN_PART_WORDS]
        options = bounds((".", "?", "!")) or bounds((",", ";", ":"))
        cut = min(options, key=lambda k: abs(k - middle)) if options else round(middle)
        first, second = " ".join(parts[:cut]), " ".join(parts[cut:])
        out_lines += [first, second]
        out_headings += [heading, heading_for(second)]
    return out_lines, out_headings


def reviewed(input_dir):
    path = input_dir / "BRIEFS_REVISED.json"
    brief = read(path if path.is_file() else input_dir / "BRIEFS.json")
    voiced_path = input_dir / "voices" / "VOICED.json"
    voiced = set(read(voiced_path)["brands"]) if voiced_path.is_file() else set(brief["briefs"])
    recorded = set(read(voiced_path).get("recorded", [])) if voiced_path.is_file() else None
    # A spare topic is produced only when its narration was recorded.
    rows = {row["topic_id"]: (brand, row) for brand, items in brief["briefs"].items() if brand in voiced
            for row in items if row.get("slot") != SPARE or recorded is None or row["topic_id"] in recorded}
    if brief["edition"] == "2026-12-03" and (rows.keys() != TOPICS.keys()
            or any(brand != TOPICS[key]["brand"] for key, (brand, _) in rows.items())):
        raise ValueError("The commissioning edition changed")
    return rows


def sources(row):
    if isinstance(row["sources"], dict):
        return list(row["sources"].values())
    return row["sources"]


def render_stories(input_dir, out):
    rows = reviewed(input_dir)
    profiles = read(beauty_studio.PROFILES)
    counts = Counter()
    receipts = []
    for key, (brand, row) in rows.items():
        spec = spec_for(key, brand, row)
        lines = row["script"].splitlines()
        for index, motif, source_index in spec["stories"]:
            counts[brand] += 1
            folder = out / brand
            folder.mkdir(parents=True, exist_ok=True)
            item = {"id": f"{key}-story-{index:02}", "topic_id": key, "brand": brand, "title": spec["headings"][index],
                    "text": lines[index].split(". ", 1)[0].rstrip(".") + ".", "motif": motif,
                    "place": spec.get("place"), "era": spec.get("era")}
            source = sources(row)[source_index]
            path = folder / f'{item["id"]}.png'
            report = batch.story_file(path, item, (source["title"], source["url"], item["text"]), profiles, branded=False)
            with Image.open(path) as image:
                image.convert("RGB").save(path.with_suffix(".jpg"), quality=92, optimize=True)
            receipts.append({**item, **report, "file": f"{brand}/{path.name}", "production": "rendered",
                             "jpeg_sha256": batch.digest(path.with_suffix(".jpg"))})
    # Five cards per Reel topic: ten for the two primaries, five more when a spare topic was voiced.
    per_topic = Counter(brand for brand, _ in rows.values())
    target = {brand: batch.STORY_TARGET[brand] // 2 * per_topic[brand] for brand in counts}
    if (not counts or counts != target or any(per_topic[b] < 2 for b in counts)
            or len({row["sha256"] for row in receipts}) != sum(target.values())):
        raise ValueError("Each produced brand must have five distinct story cards per Reel topic")
    batch.write(out / "STORIES.json", {"completed": dict(counts), "stories": receipts, "published": False})
    print(json.dumps({"stories": dict(counts), "distinct": len(receipts)}, ensure_ascii=False), flush=True)


def render_reel(args):
    brand, row = reviewed(args.input)[args.topic]
    spec = spec_for(args.topic, brand, row)
    descriptions = spec["headings"]
    lines = row["script"].splitlines()
    references = sources(row)
    overrides = {str(index + 1): {"kind": "flat", "source_numbers": list(range(1, len(references) + 1))}
                 for index in range(len(descriptions))}
    if len(lines) != len(descriptions) or len(lines) != 10:
        raise ValueError("The recorded script must match all ten scene briefs")
    recorded = lines
    # The photo step may have found photos for fewer scenes; pace only as far as the photos go.
    planned = scene_media.planned_scenes(args.out / "original-diagrams")
    # Beauty stays at its ten recorded lines: every extra stock clip is another cut, caption and
    # frozen/black-frame risk, and longer scenes let clips play at normal speed.
    limit = (planned or MAX_SCENES) if brand == "tarih" else len(lines)
    lines, descriptions = paced(lines, descriptions, limit)
    boundary = "Altyazı ve özgün temsili çizimler doğrulanmış anlatım metnine bağlıdır. Görseller arşiv fotoğrafı değildir."
    args.assets = args.out / "original-diagrams"
    args.assets.mkdir(parents=True, exist_ok=True)
    # Cinematic mode: a networked step before this offline render may have placed licensed Commons
    # photographs for the scenes (studio_scene_media); scenes without one keep the diagram.
    assets, motions, receipts = scene_media.load_prepared(args.assets, args.topic, len(lines))
    batch.write(args.assets / "ATTRIBUTION.json", receipts)
    # Owner decision (8 Dec 2026): no drawn visuals in the Reels. A Reel without a licensed photo for
    # every scene is not produced; the spare topic or a partial day covers it.
    if not all(assets):
        raise ValueError(f"Licensed photos cover {sum(1 for a in assets if a)} of {len(assets)} scenes; "
                         "a Reel needs a photo on every scene")
    boundary = ("Altyazı doğrulanmış anlatım metnine bağlıdır. Fotoğraflar açık lisanslıdır (Wikimedia Commons, "
                "Openverse) ve ekranda yazar ile lisansıyla gösterilir.")
    topic = {"id": args.topic, "title": row["title"], "brand": brand, "hint": spec["hint"],
             "hook": lines[0], "context": boundary, "boundary": boundary, "sources": references,
             "narration": lines, "script": lines, "recorded_lines": recorded,
             "beats": [{"text": text, "heading": heading, "visual_proof": heading}
                       for text, heading in zip(lines, descriptions, strict=True)]}
    if len(registry_view()["entries"]) != 175:
        raise ValueError("The existing media registry must remain available")
    args.voices = args.input / "voices"
    args.depth_model = args.presentation = args.resume_inspection = None
    look = {"ink": "#2d2117", "accent": "#be934f", "light": "#f4ddad"} if brand == "tarih" else {
        "ink": "#321c2d", "accent": "#cda3b1", "light": "#ffdfdf"}
    profile = {"topic": topic, "presentation": {"look": look, "language": "tr"}, "original_diagrams": True,
               "assets": assets, "motions": motions, "overrides": overrides, "reference": None}
    return reel.run(args, profile=profile)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--topic")
    parser.add_argument("--browser", type=Path)
    parser.add_argument("--model", type=Path)
    args = parser.parse_args()
    if args.topic:
        if args.topic not in reviewed(args.input):
            parser.error("The topic is not part of this edition brief")
        if not args.browser or not args.model:
            parser.error("Reels require local Chromium and the pinned speech model")
        return 0 if render_reel(args) else 1
    render_stories(args.input, args.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
