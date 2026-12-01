"""Stage existing 15N.2 pilot media once, without fabricating a verdict or publishing."""
import argparse
from datetime import date
import hashlib
import json
from pathlib import Path
import tempfile
import zipfile

from scripts.instagram_publish import json_write
from scripts.studio_schedule import PILOT_STORIES, PILOT_TOPICS

ARCHIVE_SHA = "f4af3eecced6c4ffd19cb2b4efcd1b8ab1dc8664e3e593a29acdd27127d136cb"
FACEBOOK_COPY = {
    "tarih": (
        "Reşit Taşı'nda aynı rahipler kararnamesi üç yazı sistemiyle kayda geçirildi. "
        "Hiyeroglif ve demotik bölümler Mısır dilinde, alttaki bölüm Yunancadır. "
        "MÖ 196 tarihli taşta aynı metnin karşılaştırılabilmesi, çözümleme için bir başlangıç sağladı. "
        "Sizce üç yazı bandından hangisini ayırt etmek daha kolay?\n\n"
        "Kaynak: British Museum EA24 nesne kaydı. "
        "https://sharinghistory.museumwnf.org/database_item.php?id=object%3BAWE%3Buk%3B107%3Ben&sh=1"
        "\n\n#ReşitTaşı #AntikMısır"
    ),
    "bakim": (
        "ABD tipi güneş koruyucu etiketlerinde SPF, korumanın bir özelliğini gösterir. "
        "UVA ve UVB kapsamı için geniş spektrum ibaresine bakılır. "
        "40 veya 80 dakika ibaresi suya dayanıklılık testinin süresidir. "
        "Gün içinde yenileme için kendi ürününüzün etiketini kontrol edin. "
        "Siz bir güneş koruyucu alırken etiketin hangi bölümüne ilk bakıyorsunuz?\n\n"
        "Kaynak: FDA güneş koruyucu etiket rehberi. "
        "https://www.fda.gov/drugs/understanding-over-counter-medicines/sunscreen-how-help-protect-your-skin-sun"
        "\n\n#GüneşKoruyucu #CiltBakımı"
    ),
}


def file_sha(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def extract(source, member, expected, output):
    name = expected + Path(member).suffix
    destination = output / name
    if destination.exists():
        if file_sha(destination) != expected:
            raise ValueError("Existing staged media failed the content hash")
        return name
    with tempfile.TemporaryDirectory(dir=output) as holding:
        temporary = Path(holding) / name
        with source.open(member) as data, temporary.open("xb") as target:
            digest = hashlib.sha256()
            while chunk := data.read(1 << 20):
                target.write(chunk)
                digest.update(chunk)
        if digest.hexdigest() != expected:
            raise ValueError("Original media failed the content hash")
        temporary.replace(destination)
    return name


def stage(archive, day, directory):
    if file_sha(archive) != ARCHIVE_SHA:
        raise ValueError("The 16B.1 archive differs from the reviewed copy")
    directory.mkdir(parents=True, exist_ok=True)
    media = directory / "media"
    media.mkdir(exist_ok=True)
    plan = {"day": day.isoformat(), "status": "staged_pending_live_gates", "brands": {},
            "reels_original": 2, "stories_original": 20, "live_posts": 0}
    with zipfile.ZipFile(archive) as source:
        metadata = json.loads(source.read("inceleme_manifesti.json"))
        for brand, (topic, expected) in PILOT_TOPICS.items():
            row = metadata["brands"][brand]
            reel = row["reel"]
            stories = row["stories"]
            if (reel["sha256"] != expected or len(stories) != 10
                    or stories[0]["sha256"] != PILOT_STORIES[brand]):
                raise ValueError("Pilot contents differ from the reviewed package")
            reel_member = brand + "/" + reel["file"]
            cover = row["cover"]
            staged = {
                "handle": row["handle"], "voice": row["narrator"], "topic": topic,
                "reel": {"slot": "reel-2", **reel, "object": extract(source, reel_member, expected, media),
                         "platform_captions": {"instagram": reel["caption"], "facebook": FACEBOOK_COPY[brand]}},
                "cover": {"object": extract(source, brand + "/" + cover["file"], cover["sha256"], media),
                          "sha256": cover["sha256"]},
                "stories": [],
            }
            for i, story in enumerate(stories, 1):
                object_name = extract(source, brand + "/" + story["file"], story["sha256"], media)
                staged["stories"].append({**story, "slot": f"story-{i:02}", "object": object_name, "pilot": i == 1})
            (directory / (brand + "-attributions.md")).write_bytes(source.read(brand + "/gorsel_atiflari.md"))
            plan["brands"][brand] = staged
    json_write(directory / "pilot-staging.json", plan)
    return {"status": plan["status"], "shared_media": 22, "covers": 2,
            "reels": 2, "stories": 20, "ready_for_live": False}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--archive", type=Path, required=True)
    cli.add_argument("--date", type=date.fromisoformat, required=True)
    cli.add_argument("--out", type=Path, required=True)
    args = cli.parse_args()
    print(json.dumps(stage(args.archive, args.date, args.out)))


if __name__ == "__main__":
    main()
