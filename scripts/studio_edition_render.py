"""Render the reviewed December 3 commissioning edition without another model call."""
import argparse
from collections import Counter
import json
from pathlib import Path

from PIL import Image

from scripts import beauty_studio, capacity_15b as batch, render_capacity_15g as reel
from scripts.skill_registry import registry_view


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


def reviewed(input_dir):
    brief = read(input_dir / "BRIEFS_REVISED.json")
    rows = {row["topic_id"]: (brand, row) for brand, items in brief["briefs"].items() for row in items}
    if (brief["edition"] != "2026-12-03" or rows.keys() != TOPICS.keys()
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
        spec = TOPICS[key]
        lines = row["script"].splitlines()
        for index, motif, source_index in spec["stories"]:
            counts[brand] += 1
            folder = out / brand
            folder.mkdir(parents=True, exist_ok=True)
            item = {"id": f"{key}-story-{index:02}", "brand": brand, "title": spec["headings"][index],
                    "text": lines[index].split(". ", 1)[0].rstrip(".") + ".", "motif": motif,
                    "place": spec.get("place"), "era": spec.get("era")}
            source = sources(row)[source_index]
            path = folder / f'{item["id"]}.png'
            report = batch.story_file(path, item, (source["title"], source["url"], item["text"]), profiles, branded=False)
            with Image.open(path) as image:
                image.convert("RGB").save(path.with_suffix(".jpg"), quality=92, optimize=True)
            receipts.append({**item, **report, "file": f"{brand}/{path.name}", "production": "rendered",
                             "jpeg_sha256": batch.digest(path.with_suffix(".jpg"))})
    if counts != batch.STORY_TARGET or len({row["sha256"] for row in receipts}) != 20:
        raise ValueError("The edition must have 20 distinct story cards")
    batch.write(out / "STORIES.json", {"completed": dict(counts), "stories": receipts, "published": False})
    print(json.dumps({"stories": dict(counts), "distinct": len(receipts)}, ensure_ascii=False), flush=True)


def render_reel(args):
    brand, row = reviewed(args.input)[args.topic]
    spec = TOPICS[args.topic]
    descriptions = spec["headings"]
    lines = row["script"].splitlines()
    references = sources(row)
    overrides = {str(index + 1): {"kind": "flat", "source_numbers": list(range(1, len(references) + 1))}
                 for index in range(len(descriptions))}
    if len(lines) != len(descriptions) or len(lines) != 10:
        raise ValueError("The recorded script must match all ten scene briefs")
    boundary = "Altyazı ve özgün temsili çizimler doğrulanmış anlatım metnine bağlıdır. Görseller arşiv fotoğrafı değildir."
    topic = {"id": args.topic, "title": row["title"], "brand": brand, "hint": spec["hint"],
             "hook": lines[0], "context": boundary, "boundary": boundary, "sources": references,
             "narration": lines, "script": lines,
             "beats": [{"text": text, "heading": heading, "visual_proof": heading}
                       for text, heading in zip(lines, descriptions, strict=True)]}
    if len(registry_view()["entries"]) != 175:
        raise ValueError("The existing media registry must remain available")
    args.voices = args.input / "voices"
    args.assets = args.out / "original-diagrams"
    args.assets.mkdir(parents=True, exist_ok=True)
    batch.write(args.assets / "ATTRIBUTION.json", {})
    args.depth_model = args.presentation = args.resume_inspection = None
    look = {"ink": "#2d2117", "accent": "#be934f", "light": "#f4ddad"} if brand == "tarih" else {
        "ink": "#321c2d", "accent": "#cda3b1", "light": "#ffdfdf"}
    profile = {"topic": topic, "presentation": {"look": look, "language": "tr"}, "original_diagrams": True,
               "assets": [None] * len(lines), "overrides": overrides, "reference": None}
    return reel.run(args, profile=profile)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--topic", choices=TOPICS)
    parser.add_argument("--browser", type=Path)
    parser.add_argument("--model", type=Path)
    args = parser.parse_args()
    if args.topic:
        if not args.browser or not args.model:
            parser.error("Reels require local Chromium and the pinned speech model")
        return 0 if render_reel(args) else 1
    render_stories(args.input, args.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
