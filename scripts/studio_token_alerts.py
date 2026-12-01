"""Calculate publication credential reminders from non-secret Meta metadata."""
from argparse import ArgumentParser
from datetime import datetime
import json
from pathlib import Path

from scripts.studio_schedule import BRANDS, ISTANBUL, PLATFORMS


DEADLINES = ("expires_at", "data_access_expires_at")
LEAD_DAYS = (30, 15, 7, 1)
DEFAULT_REGISTRY = Path(__file__).resolve().parents[1] / "config/studio_token_expiry.json"


def instant(value):
    result = datetime.fromisoformat(value)
    if result.utcoffset() is None:
        raise ValueError("Credential timestamps require a time zone")
    return result.astimezone(ISTANBUL)


def report(registry, now):
    expected = {(brand, platform) for brand in BRANDS for platform in PLATFORMS}
    reminders, statuses = [], []
    now = instant(now.isoformat())
    for row in registry:
        target = row["brand"], row["platform"]
        if target not in expected or set(row) != {"brand", "platform", "type", *DEADLINES}:
            raise ValueError("Invalid or duplicate credential metadata row")
        expected.remove(target)
        if row["type"] not in ("USER", "PAGE", None):
            raise ValueError("Unexpected credential type")
        deadlines = {key: instant(row[key]) for key in DEADLINES if row[key] is not None}
        if row["type"] is None and deadlines:
            raise ValueError("Unverified credential cannot have a confirmed deadline")
        for key, deadline in deadlines.items():
            days = (deadline.date() - now.date()).days
            if days in LEAD_DAYS:
                reminders.append({"brand": target[0], "platform": target[1], "deadline": key,
                                  "deadline_istanbul": deadline.isoformat(), "days_left": days})
        statuses.append({"brand": target[0], "platform": target[1], "type": row["type"],
                         "status": ("unverified" if row["type"] is None else
                                    "expired" if any(t <= now for t in deadlines.values()) else
                                    "known_deadline" if deadlines else "no_known_deadline")})
    if expected:
        raise ValueError("Credential metadata must list both brands and platforms")
    return {"date_istanbul": now.date().isoformat(), "reminders": reminders, "statuses": statuses}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--registry", type=Path, default=DEFAULT_REGISTRY)
    parser.add_argument("--at", type=instant)
    args = parser.parse_args()
    registry = json.loads(args.registry.read_text(encoding="utf-8"))
    print(json.dumps(report(registry, args.at or datetime.now(ISTANBUL)), ensure_ascii=False))


if __name__ == "__main__":
    main()
