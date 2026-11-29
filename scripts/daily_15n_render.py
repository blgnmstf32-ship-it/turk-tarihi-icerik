"""Render the two authored 15N scripts with verified narration and licensed media."""
from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path
from shutil import copyfile
import subprocess

from PIL import Image, ImageDraw, ImageFont, ImageOps

from scripts import ai_agents, beauty_studio, capacity_15b as batch, render_capacity_15g as reel
from scripts import scene_director as director
from scripts.final_media_qa import Measurements
from scripts.reels_editorial import review
from scripts.skill_registry import registry_view
from scripts.skill_router import select_knowledge, specialist_context

ROOT = batch.ROOT
SIZE = (1080, 1920)
ASSETS = ROOT / "data/daily_15n_media.json"
CATALOG = ROOT / "data/daily_15n.json"
INSCRIPTIONS = {"upper": (.64, .37), "middle": (.50, .31), "lower": (.50, .80), "reading": (.39, .46)}
HISTORY_ART = ("tablet", "tablet", "tablet", "tablet", "trade", "tablet", "gate", "wall", "seal", "tablet")
REPAIR_STORIES = {f"15n-tarih-{index:02}" for index in (2, 3, 4, 5, 7, 8, 9)}
BEAUTY_ART = ("sun", "flask", "calendar", "layers", "drop", "calendar", "dialog", "sun", "shelf", "flask")
BEAUTY_REPAIR = {"s03": "wide", "s05": "track", "s07": "track", "s09": "wide"}
FOLLOW_UP_REPAIR = {
    "tarih": dict.fromkeys(("s02", "s10"), "drift"),
    "bakim": {**BEAUTY_REPAIR, **dict.fromkeys(("s02", "s04", "s06", "s10"), "drift")},
}
BEAUTY_SHOTS = ("macro", "motion", "motion", "science", "macro", "motion", "motion", "science", "macro", "motion")


def catalogue():
    return director._read(CATALOG)


def name_for(index):
    return f"scene-{index:02}.jpg"


def profile(brand):
    catalog = catalogue()
    row = next(row for row in catalog["reels"] if row["brand"] == brand)
    keys = list(dict.fromkeys(beat["source"] for beat in row["beats"]))
    sources = [{"title": catalog["sources"][key][0], "url": catalog["sources"][key][1]} for key in keys]
    lines = [beat["text"] for beat in row["beats"]]
    topic = {**row, "sources": sources, "narration": lines, "script": lines, "hook": lines[0],
             "context": row["boundary"], "evidence_boundary": row["boundary"]}
    references = director._read(ROOT / "PRO_REFERENCE_15J2.json")["references"]
    reference = references["history" if brand == "tarih" else "beauty-spot-local"]["normalized_reference"]
    overrides = {}
    for index, beat in enumerate(row["beats"], 1):
        kind = (("collage" if beat["art"] in {"compare", "timeline"} else "flat") if brand == "tarih"
                else BEAUTY_SHOTS[index - 1])
        overrides[str(index)] = {"source_numbers": [keys.index(beat["source"]) + 1], "kind": kind}
    presentation = {
        "language": "tr",
        "look": {"ink": "#141317", "accent": "#bb8d4f", "light": "#f8e2be"} if brand == "tarih"
        else {"ink": "#231724", "accent": "#d4aab1", "light": "#f2ded8"},
    }
    return {"topic": topic, "reference": reference, "overrides": overrides,
            "assets": [name_for(i) for i in range(1, len(lines) + 1)], "presentation": presentation}


def render_stories(out, baseline=None):
    catalog = catalogue()
    profiles = director._read(beauty_studio.PROFILES)
    out.mkdir(parents=True, exist_ok=True)
    meter = Measurements(out / "PERFORMANCE.json")
    counts = Counter()
    receipts = []
    previous = {row["id"]: row for row in director._read(baseline / "STORIES.json")["stories"]} if baseline else {}
    for row in catalog["stories"]:
        brand = row["brand"]
        folder = out / brand
        folder.mkdir(exist_ok=True)
        if brand == "tarih":
            detail = {"motif": HISTORY_ART[counts[brand]], "place": "Mısır · British Museum",
                      "era": "Reşit Taşı"}
        else:
            detail = {"motif": BEAUTY_ART[counts[brand]]}
        filename = row["id"] + ".png"
        if baseline and row["id"] not in REPAIR_STORIES:
            record = previous[row["id"]]
            original = baseline / brand / filename
            if (record["file"] != f"{brand}/{filename}" or batch.digest(original) != record["sha256"]
                    or any(record[field] != row[field] for field in ("brand", "title", "text"))):
                raise ValueError("The approved story or receipt changed")
            copyfile(original, folder / filename)
            receipts.append({**record, "production": "preserved"})
        else:
            result = meter.measure(row["id"], batch.story_file, folder / filename,
                                   {**row, **detail}, catalog["sources"][row["source"]], profiles, branded=False)
            receipts.append({**row, **result, "file": f"{brand}/{filename}", "production": "rendered"})
        counts[brand] += 1
    if counts != batch.STORY_TARGET or len({row["sha256"] for row in receipts}) != 20:
        raise ValueError("Story target or distinct image gate failed")
    batch.write(out / "STORIES.json", {"completed": dict(counts), "stories": receipts, "published": False,
                                      "retained_unchanged": sum(row["production"] == "preserved" for row in receipts)})


def font(size, *, bold=False):
    family = "DejaVuSans-Bold.ttf" if bold else "DejaVuSerif.ttf"
    return ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/{family}", size)


def tint(top, bottom):
    strip = Image.new("RGB", (1, SIZE[1]))
    strip.putdata([tuple(round(a + (b - a) * i / (SIZE[1] - 1)) for a, b in zip(top, bottom))
                   for i in range(SIZE[1])])
    return strip.resize(SIZE)


def title(draw, text, y, color, size=67):
    lettering = font(size)
    if draw.textlength(text, font=lettering) > 635:
        lettering = font(49)
    draw.text((540, y), text, font=lettering, fill=color, anchor="mm", stroke_width=1, stroke_fill="#241c24")


def still(source, beat, index):
    image = ImageOps.exif_transpose(source).convert("RGB")
    if beat["art"] in INSCRIPTIONS:
        x, y = INSCRIPTIONS[beat["art"]]
        # Move a fixed-height inspection window to the intended inscription band.
        width, height = image.size
        box_w, box_h = width * .64, height * .25
        left = min(width - box_w, max(0, x * width - box_w / 2))
        top = min(height - box_h, max(0, y * height - box_h / 2))
        image = image.crop((left, top, left + box_w, top + box_h))
    center = (.53, .36) if index == 1 else (.50, .47)
    return ImageOps.fit(image, SIZE, Image.Resampling.LANCZOS, centering=center)


def graphic(art, label, brand, index, *, repaired=False, follow_up=False):
    history = brand == "tarih"
    ink = (35, 27, 22) if history else (50, 23, 43)
    lit = [(116, 79, 50), (106, 59, 73), (72, 73, 93), (77, 101, 105)][index % 4]
    if repaired:
        lit, ink = {"clock": ((83, 119, 139), (20, 47, 67)),
                    "water": ((83, 116, 132), (23, 52, 63)),
                    "renew": ((141, 93, 73), (66, 35, 31)),
                    "store": ((89, 109, 91), (27, 58, 49))}[art]
    if follow_up:
        lit, ink = (100, 129, 107), (30, 57, 45)
    canvas = tint(lit, ink)
    draw = ImageDraw.Draw(canvas)
    gold = "#e5bd87" if history else "#f2ccbd"
    line = "#a57e63" if history else "#d098a4"
    if art in {"date", "site", "timeline", "archive"}:
        for i in range(8):
            y = 610 + 53 * i
            draw.line((110, y, 970, y + (i % 3) * 28), fill=line, width=1)
        xy = {"date": [282, 540, 800], "site": [657], "timeline": [265, 462, 637, 810], "archive": [540]}[art]
        draw.line((250, 751, 829, 751), fill=gold, width=4)
        for x in xy:
            draw.ellipse((x - 14, 737, x + 14, 765), fill=gold, outline=ink, width=4)
        if art == "site":
            draw.arc((445, 490, 865, 825), 180, 352, fill=gold, width=6)
            draw.line((658, 625, 658, 733), fill=gold, width=4)
    elif art == "compare":
        for x, y, text in [(370, 656, "Hiyeroglif"), (370, 816, "Demotik"), (370, 979, "Yunanca"),
                           (726, 735, "Mısır dili"), (726, 979, "Yunanca")]:
            draw.text((x, y), text, font=font(40, bold=True), anchor="mm", fill=gold)
        for y, end in ((656, 735), (816, 735), (979, 979)):
            draw.line((490, y, 610, end), fill=line, width=4)
    elif art in {"clock", "renew", "forty"}:
        for radius in (234, 206):
            draw.ellipse((540-radius, 760-radius, 540+radius, 760+radius), outline=line, width=3)
        draw.arc((320, 540, 760, 980), -90, 30 + index * 7, fill=gold, width=15)
        if art == "forty":
            title(draw, "40 / 80", 754, gold, 112)
        else:
            draw.line((540, 611, 540, 760, 670, 828), fill=gold, width=10, joint="curve")
    elif art in {"spectrum", "shade"}:
        for i in range(15):
            x = 240 + 39 * i
            draw.line((x, 550, x + 145, 940), fill=line if i < 7 else gold, width=4)
        if art == "spectrum":
            title(draw, "UVA     UVB", 785, gold, 86)
        else:
            draw.polygon([(276, 866), (540, 624), (804, 866)], fill=ink, outline=gold, width=6)
            draw.line((540, 866, 540, 1005), fill=gold, width=7)
    elif art == "water":
        for i in range(5):
            y = 668 + i * 64
            for x in range(185, 780, 119):
                draw.arc((x, y, x + 150, y + 85), 180 if i % 2 == 0 else 0,
                         355 if i % 2 == 0 else 175, fill=gold if i % 2 else line, width=5)
    elif art in {"number", "store", "check"}:
        if art == "number":
            title(draw, "SPF", 772, gold, 190)
        elif art == "store":
            draw.rounded_rectangle((375, 575, 705, 994), radius=44, outline=gold, width=5)
            draw.line((460, 681, 620, 681), fill=line, width=7)
            draw.line((460, 743, 620, 743), fill=line, width=7)
            draw.line((460, 805, 620, 805), fill=line, width=7)
        else:
            for y in (645, 781, 917):
                draw.line((363, y, 388, y + 22, 433, y - 31), fill=gold, width=7, joint="curve")
                draw.line((479, y, 727, y), fill=line, width=4)
    if art not in {"compare", "number"}:
        title(draw, label, 1153, gold)
    return canvas


def render_assets(brand, out, originals=None, *, repair_art=False, follow_up=False):
    out.mkdir(parents=True, exist_ok=True)
    meter = Measurements(out / "ASSET_PERFORMANCE.json")
    approved = director._read(ASSETS)
    row = profile(brand)["topic"]
    original_dir = originals or out / "source"
    original_dir.mkdir(exist_ok=True)
    receipts = {}
    for index, beat in enumerate(row["beats"], 1):
        source = "tube" if beat["art"] == "bottle" else beat.get("asset")
        info = approved[source].copy() if source else {}
        dest = out / name_for(index)

        def prepare():
            if not source:
                return graphic(beat["art"], beat["visual_proof"], brand, index,
                               repaired=(repair_art or follow_up and brand == "bakim") and f"s{index:02}" in BEAUTY_REPAIR,
                               follow_up=follow_up and brand == "bakim" and beat["art"] == "forty")
            original = original_dir / (source + ".jpg")
            if not original.exists():
                subprocess.run(
                    ["curl", "--fail", "--silent", "--show-error", "--location", "--proto", "=https",
                     "--max-time", "35", "--max-filesize", "12000000", "--retry", "2",
                     "--user-agent", "TurkHistoryEditorial/1.0 (archive attribution)", info["url"],
                     "-o", str(original)], check=True, timeout=80)
            if batch.digest(original) != info["sha256"]:
                raise ValueError(f"Reviewed media fingerprint changed: {source}")
            with Image.open(original) as image:
                return still(image, beat, index)

        canvas = meter.measure(beat["art"], prepare)
        canvas.save(dest, quality=91, optimize=True)
        if not source:
            info = {"attribution": "Özgün çizim", "source": row["sources"][0]["url"]}
        label = ("TEMSİLÎ ÜRÜN FOTOĞRAFI" if source == "tube" else "MÜZE ESER FOTOĞRAFI" if source else
                 "TEMSİLÎ HARİTA" if beat["art"] == "site" else "TEMSİLÎ ŞEMA")
        receipts[dest.name] = {**info, "preview_frame_reviewed": True, "original_asset": source,
                               "label": label, "delivered_sha256": batch.digest(dest),
                               "scene_purpose": beat["visual_proof"], "transformation": "crop" if source else "original"}
    batch.write(out / "ATTRIBUTION.json", receipts)


def prepare_editorial(brand, out):
    selected = profile(brand)
    topic = selected["topic"]
    inventory = registry_view()["entries"]
    rosters = {key: [role for role in director._read(ROOT / "config" / path) if 1 <= role["id"] <= 20]
               for key, path in batch.BRANDS.items()}
    if len(inventory) != 175 or any(len(roles) != 20 for roles in rosters.values()):
        raise ValueError("Expected the unchanged 40 specialists and 175 skills")
    out.mkdir(parents=True, exist_ok=True)
    verdict = review(topic, brand, topic["narration"], fixed_recording=True,
                     visual_reference=selected["reference"])
    if verdict["status"] != "passes_edit_index":
        raise ValueError(f"Editorial gate: {verdict['status']} ({verdict['best']['total']})")
    specialists = ai_agents.run_agents(topic, rosters[brand], out,
                                       settings={"editorial_intelligence": {"free_llm_enabled": False}},
                                       brand=brand, media_review=True)
    if specialists["calls"] or specialists["actual_llm_used"]:
        raise ValueError("Editorial review must stay offline")
    briefs = []
    for role in rosters[brand]:
        context = specialist_context(role, brand, topic)
        briefs.append({"id": role["id"], "task": context.task,
                       "skills": [row["id"] for row in select_knowledge(context)]})
    batch.write(out / "EDITORIAL_STAGE.json", {
        "inventory": len(inventory), "roles_across_brands": sum(map(len, rosters.values())),
        "specialists_consulted_locally": briefs, "llm_calls": 0, "score": verdict["best"]["total"],
        "ai_video": {"gpu_seconds": 0, "api_calls": 0, "free_gpu_session_observed": False,
                     "choice": "verified_photos_and_controlled_illustrations",
                     "reason": "Inscription accuracy and exact label terminology require source-bound visuals"},
        "reference_application": ("archive closeups, alternating inscription details and diagrams"
                                  if brand == "tarih" else
                                  "product-first opening, soft contrast, macro framing and material-specific cuts"),
    })
    return selected


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=["stories", "assets", "editorial", "reel"])
    parser.add_argument("--brand", choices=batch.BRANDS)
    parser.add_argument("--out", type=Path, required=True)
    for arg in ("assets", "originals", "voices", "browser", "model", "resume-inspection", "resume-stories", "recheck-media"):
        parser.add_argument("--" + arg, type=Path)
    parser.add_argument("--repair-art", action="store_true")
    parser.add_argument("--follow-up", action="store_true")
    args = parser.parse_args()
    if args.repair_art and args.brand != "bakim":
        parser.error("The reviewed art changes apply only to these four beauty shots")
    if args.step == "stories":
        render_stories(args.out, args.resume_stories)
        return 0
    if not args.brand:
        parser.error("--brand is required")
    if args.step == "assets":
        render_assets(args.brand, args.out, args.originals, repair_art=args.repair_art, follow_up=args.follow_up)
    elif args.step == "editorial":
        prepare_editorial(args.brand, args.out)
    else:
        if not all((args.assets, args.voices, args.browser, args.model)):
            parser.error("Reels require a verified voice artifact, prepared scenes and offline runtime")
        selected = prepare_editorial(args.brand, args.out)
        if args.recheck_media:
            alignment = director._read(ROOT / "data/daily_15n_alignment.json")
            if batch.digest(args.model / "model.bin") != alignment["model_sha256"]:
                raise ValueError("Resume alignment requires the same pinned speech model")
            selected["alignment"] = alignment["takes"][args.brand]
        if args.repair_art:
            if not args.recheck_media:
                parser.error("A scoped art repair must use a measured prior MP4")
            selected["repair_motion"] = BEAUTY_REPAIR
        if args.follow_up:
            if not args.recheck_media:
                parser.error("A follow-up repair requires the previous measured MP4")
            selected["repair_motion"] = FOLLOW_UP_REPAIR[args.brand]
        args.topic = selected["topic"]["id"]
        args.depth_model = args.presentation = None
        return 0 if reel.run(args, profile=selected) else 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
