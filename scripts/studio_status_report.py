"""Write the owner's short Turkish status report for the studio (daily build + delivery queues).

Inputs are files only: the edition's ASSEMBLY.json (optional), the brand queue databases and the
job results of the run. The workflow posts the Markdown as a comment on the status issue, which
GitHub forwards to the owner's phone and e-mail.
"""
import argparse
from datetime import date, datetime, timedelta
import json
from pathlib import Path
import sqlite3

from scripts.studio_schedule import ISTANBUL

BRANDS = {"tarih": "Tarih", "bakim": "Bakım"}
PLATFORMS = {"instagram": "Instagram", "facebook": "Facebook"}
DONE = {"published", "published_missing_id"}
WAITING = {"scheduled", "allocating", "preparing", "publishing", "retry_publish"}
REASONS = {
    "reel_missing_or_failed_quality_gate": "Reel kalite kontrolünden geçmedi",
    "quality_gate": "kalite kontrolü",
    "narration_not_recorded": "seslendirme kaydedilemedi (kota)",
    "story_count": "Story sayısı eksik",
    "caption_policy": "açıklama metni kuralı",
    "format": "video biçimi",
    "reel_receipt_mismatch": "video kaydı uyuşmuyor",
}


def queue_rows(path, day):
    if not path.is_file():
        return None
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    try:
        return [dict(row) for row in db.execute(
            "SELECT platform, slot, state, reason, due FROM delivery WHERE day=? ORDER BY due", (day,))]
    finally:
        db.close()


def clock(seconds):
    return datetime.fromtimestamp(seconds, ISTANBUL).strftime("%H:%M")


def delivery_lines(queues, day):
    lines, alerts = [], []
    for brand, label in BRANDS.items():
        rows = queue_rows(queues / f"delivery-{brand}.sqlite3", day)
        if rows is None:
            lines.append(f"- {label}: kuyruk okunamadı")
            alerts.append(f"{label} kuyruğu okunamadı")
            continue
        if not rows:
            lines.append(f"- {label}: bu gün için paket yok")
            continue
        for platform, name in PLATFORMS.items():
            mine = [r for r in rows if r["platform"] == platform]
            done = sum(r["state"] in DONE for r in mine)
            waiting = sum(r["state"] in WAITING for r in mine)
            lost = [r for r in mine if r["state"] not in DONE | WAITING]
            moved = sum(r["reason"] == "rescheduled_after_missed_slot" for r in mine)
            text = f"- {label} {name}: {done}/{len(mine)} yayında, {waiting} sırada"
            if moved:
                text += f", {moved} kaçan paylaşım ileri alındı"
            if lost:
                text += ", sorunlu: " + ", ".join(f"{r['slot']} ({r['state']}: {r['reason']})" for r in lost)
                alerts.extend(f"{label} {name} {r['slot']} {r['state']}" for r in lost
                              if r["state"] == "held")
            lines.append(text)
    return lines, alerts


def build_lines(assembly):
    if assembly is None:
        return ["- Yarının paketi bulunamadı"], ["Yarının paketi üretilmedi"]
    lines, alerts = [], []
    for brand, label in BRANDS.items():
        row = assembly["brands"].get(brand)
        if not row:
            lines.append(f"- {label}: üretilmedi")
            alerts.append(f"{label} için yarın paylaşım yok")
        elif row.get("packaged"):
            text = f"- {label}: hazır ({row['items']} paylaşım)"
            if row.get("partial"):
                text = f"- {label}: KISMEN hazır ({row['items']}/12 paylaşım; bir Reel geçemedi, yedek de yoktu)"
                alerts.append(f"{label} yarın eksik paylaşımla çıkacak")
            for swap in row.get("replaced", []):
                text += f"; {swap['slot']} yedek konuyla değişti ({swap['replacement']})"
            lines.append(text)
        else:
            reasons = sorted({REASONS.get(p.get("reason"), p.get("reason")) for p in row.get("problems", [])})
            lines.append(f"- {label}: HAZIR DEĞİL — " + ", ".join(reasons))
            alerts.append(f"{label} için yarın paylaşım yok")
    return lines, alerts


def report(today, assembly, queues, failed_jobs):
    tomorrow = (date.fromisoformat(today) + timedelta(days=1)).isoformat()
    # The build report cannot read the private queues (their token is an environment secret);
    # the delivery chain's end-of-day report covers them.
    if queues is not None and any(queues.glob("delivery-*.sqlite3")):
        delivered, alerts = delivery_lines(queues, today)
    else:
        delivered, alerts = None, []
    built, build_alerts = build_lines(assembly)
    alerts += build_alerts + [f"İş hatası: {job}" for job in failed_jobs]
    head = "⚠️ Dikkat gereken durum var" if alerts else "✅ Her şey yolunda"
    parts = [f"## Stüdyo durumu — {today}", "", head, ""]
    if alerts:
        parts += [f"- {text}" for text in alerts] + [""]
    if delivered is not None:
        parts += [f"**Bugünün paylaşımları ({today})**", *delivered, ""]
    parts += [f"**Yarının paketi ({tomorrow})**", *built]
    return "\n".join(parts) + "\n", bool(alerts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--today", default=datetime.now(ISTANBUL).date().isoformat())
    parser.add_argument("--assembly", type=Path)
    parser.add_argument("--queues", type=Path, required=True)
    parser.add_argument("--failed-jobs", default="")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    assembly = json.loads(args.assembly.read_text()) if args.assembly and args.assembly.is_file() else None
    failed = [job for job in args.failed_jobs.split(",") if job]
    text, alert = report(args.today, assembly, args.queues, failed)
    args.out.write_text(text, encoding="utf-8")
    print(text)
    print(json.dumps({"alert": alert}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
