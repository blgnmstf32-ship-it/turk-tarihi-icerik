"""Expand editorial planning briefs into two 30-day draft calendars."""
import csv
from pathlib import Path

from scripts.instagram_brand import ROOT

DATA = ROOT / "data/instagram_16a"
STORY_SLOTS = (
    ("09:00", "İlk soru"), ("10:30", "Yakın plan"), ("12:00", "Tahmin / anket"),
    ("13:30", "Bağlam"), ("15:00", "Karşılaştırma"), ("16:30", "Mini test"),
    ("18:00", "Kaynak"), ("19:30", "Reels geçişi"), ("21:00", "Kaydetme kartı"),
    ("22:30", "Yanıt ve yarın"),
)


def thirty_days(brand):
    if brand not in {"tarih", "bakim"}:
        raise ValueError("Takvim için tanımlı bir marka gerekli.")
    with (DATA / f"{brand}.tsv").open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream, delimiter="\t"))
    for index, row in enumerate(rows):
        first, evidence = row["ilk_kare"], row["kanıt_odağı"]
        following = rows[index + 1]["konu"] if index + 1 < len(rows) else "Takipçilerin en çok merak ettiği konu"
        copy = (
            row["açılış"],
            f"Gösterilecek ayrıntı · {first}.",
            f"Anket · {row['konu']} bölümünde önce detay mı, bağlam mı görmek istersin?",
            f"Bağlam kartı · {evidence}.",
            f"İki kareyi eş ölçekte göster · {first}. Farkın görsel karşılığını işaretle.",
            f"Mini test · {evidence} için ekrandan görülebilen bir işareti seçtir; yanıtı sonraki kartta aç.",
            f"İşareti göster · {row['konu']}. Dayanak · {row['kaynak_adayı']}.",
            f"Bölüm bağlantısı · {row['konu']}. İlk kareyi ve soruyu kısa bir kesitle hatırlat.",
            f"Tek kartlık özet · {evidence}. {row['etkileşim']}",
            f"Bir izleyici sorusu için alan aç. Yarın · {following}.",
        )
        yield {**row, "gün": index + 1, "reels": 1, "durum": "editoryal_taslak",
               "stories": [{"saat": hour, "biçim": kind, "brief": prompt}
                           for (hour, kind), prompt in zip(STORY_SLOTS, copy, strict=True)]}


def export_calendar(out):
    out.mkdir(parents=True, exist_ok=True)
    fields = ("gün", "kategori", "konu", "açılış", "kanıt_odağı", "ilk_kare", "etkileşim", "kaynak_adayı", "durum")
    for brand in ("tarih", "bakim"):
        rows = list(thirty_days(brand))
        with (out / f"30_Gun_{brand.title()}.csv").open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow([*fields, *(f"{hour} · {kind}" for hour, kind in STORY_SLOTS)])
            for row in rows:
                writer.writerow([*(row[key] for key in fields), *(story["brief"] for story in row["stories"])])


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    export_calendar(parser.parse_args().out)
