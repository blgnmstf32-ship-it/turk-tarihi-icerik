"""Run the studio queue on an ephemeral runner backed by private GitHub state."""
import argparse
from collections import Counter
from contextlib import closing
from datetime import datetime, timedelta
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import time

from scripts import media_studio as studio
from scripts.studio_github_ledger import QueueUnavailable, RepositoryLedger
from scripts.studio_schedule import BRANDS, GRACE, ISTANBUL, PLATFORMS, slots
from scripts.studio_tick import ingest_edition


def next_window(now):
    next_due = min((due for brand in BRANDS for platform in PLATFORMS
                    for due, _ in slots(now.date(), brand, platform).values()
                    if now - GRACE <= due <= now + timedelta(seconds=studio.PREPARE_EARLY)), default=None)
    return next_due + GRACE if next_due else now


def pulse(brand, env, *, package=None, initialize=False, observe=False,
          clock=lambda: datetime.now(ISTANBUL), wait=time.sleep):
    ledger = RepositoryLedger(env.get("STUDIO_QUEUE_TOKEN"))
    with TemporaryDirectory() as workspace:
        path = Path(workspace) / "delivery.sqlite3"
        ledger.restore(path, allow_create=initialize)
        with closing(studio.connection(path, checkpoint=ledger.checkpoint)) as db:
            if initialize:
                if ledger.sha is None:
                    ledger.checkpoint(db)
                return {"queue_initialized": True, "existing_deliveries": db.execute(
                    "SELECT count(*) FROM delivery").fetchone()[0]}
            day = clock().date()
            if package:
                queued = ingest_edition(db, package, day, brand, env)
                if queued is None:
                    raise QueueUnavailable("The ready edition is missing")
            if observe:
                return {"brand": brand, "mode": "read_only", "states": counts(db, day, brand)}
            end = next_window(clock())
            while True:
                for platform in PLATFORMS:
                    studio.dispatch(db, brand, platform, env, now=clock)
                rows = db.execute("SELECT * FROM delivery WHERE brand=? AND day=? AND due<=? "
                                  "AND deadline>=? AND state IN (?,?,?,?,?)",
                                  (brand, day.isoformat(), int(end.timestamp()), int(clock().timestamp()),
                                   *studio.ACTIVE)).fetchall()
                due = any(row["state"] == "publishing" or
                          studio.consent(env, row) and (row["pilot"] or studio.pilot_passed(db, row)) for row in rows)
                seconds = (end - clock()).total_seconds()
                if not due or seconds <= 0:
                    break
                wait(min(20, seconds))
            return {"brand": brand, "mode": "dispatch", "states": counts(db, day, brand)}


def counts(db, day, brand):
    return dict(Counter(row["state"] for row in db.execute(
        "SELECT state FROM delivery WHERE day=? AND brand=?", (day.isoformat(), brand))))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--brand", choices=BRANDS)
    parser.add_argument("--package", type=Path)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--initialize", action="store_true")
    group.add_argument("--observe", action="store_true")
    args = parser.parse_args()
    if not args.brand and not args.initialize:
        parser.error("--brand is required for dispatch or inspection")
    try:
        receipt = pulse(args.brand, os.environ, package=args.package, initialize=args.initialize, observe=args.observe)
    except QueueUnavailable as exc:
        print(json.dumps({"error": str(exc)}))
        return 1
    print(json.dumps(receipt))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
