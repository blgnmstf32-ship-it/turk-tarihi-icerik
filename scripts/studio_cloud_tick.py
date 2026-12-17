"""Run the studio queue on an ephemeral runner backed by private GitHub state.

Each brand has its own private SQLite file (queue/delivery-<brand>.sqlite3), so the two brand
jobs never overwrite each other's checkpoint.

Modes
  --initialize           create the brand queue if it is missing
  --ingest DIR           add a ready edition package (DIR/edition.json + DIR/quality/) and stop
  --observe              print queue state counts and stop
  --insights             store views/reach/watch-time snapshots of recent posts and print them
  --serve-minutes N      stay on the runner and deliver every due slot for up to N minutes
                         (optionally stop earlier at --serve-until HH:MM Istanbul time)
  (default)              one short pass around the next slot window (legacy behaviour)

GitHub's scheduled events on this account arrive 10 minutes to 2.5 hours late, so delivery does not
depend on cron timing: serving runs chain themselves around the clock (each one starts the next), and
a lease row stops a second serving run for the same brand from dispatching at the same time.
"""
import argparse
from collections import Counter
from contextlib import closing
from datetime import datetime, time as clock_time, timedelta
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import time

from scripts import media_studio as studio
from scripts.studio_github_ledger import BRAND_QUEUES, QueueUnavailable, RepositoryLedger
from scripts.studio_schedule import BRANDS, GRACE, ISTANBUL, PLATFORMS, slots
from scripts import studio_schedule
from scripts.studio_tick import ingest_edition

LEASE_SECONDS = 30 * 60
LEASE_SCHEMA = "CREATE TABLE IF NOT EXISTS serve_lease (id INTEGER PRIMARY KEY CHECK(id=1), owner TEXT, expires INTEGER)"


def ledger_for(brand, env, session=None):
    return RepositoryLedger(env.get("STUDIO_QUEUE_TOKEN"), queue=BRAND_QUEUES[brand], session=session)


def next_window(now):
    next_due = min((due for brand in BRANDS for platform in PLATFORMS
                    for due, _ in slots(now.date(), brand, platform).values()
                    if now - GRACE <= due <= now + timedelta(seconds=studio.PREPARE_EARLY)), default=None)
    return next_due + GRACE if next_due else now


def counts(db, day, brand):
    return dict(Counter(row["state"] for row in db.execute(
        "SELECT state FROM delivery WHERE day=? AND brand=?", (day.isoformat(), brand))))


def wanted(db, env, brand, end, now):
    rows = db.execute("SELECT * FROM delivery WHERE brand=? AND due<=? AND deadline>=? AND state IN (?,?,?,?,?)",
                      (brand, int(end.timestamp()), int(now.timestamp()), *studio.ACTIVE)).fetchall()
    return any(row["state"] == "publishing" or
               studio.consent(env, row) and (row["pilot"] or studio.pilot_passed(db, row)) for row in rows)


def lease(db, owner, now, *, release=False):
    """Take, refresh or release the single-server lease. Returns False if another live run holds it."""
    with db:
        db.execute(LEASE_SCHEMA)
        row = db.execute("SELECT owner, expires FROM serve_lease WHERE id=1").fetchone()
        if row and row["owner"] != owner and row["expires"] > int(now.timestamp()):
            return False
        if not release and row and row["owner"] == owner and row["expires"] - int(now.timestamp()) > LEASE_SECONDS // 3:
            return True  # Still fresh: avoid a private-repo commit on every pass.
        if release:
            if row and row["owner"] == owner:
                db.execute("DELETE FROM serve_lease WHERE id=1")
        else:
            db.execute("INSERT OR REPLACE INTO serve_lease VALUES (1, ?, ?)",
                       (owner, int(now.timestamp()) + LEASE_SECONDS))
    if db.checkpoint is not None:
        db.checkpoint(db)
    return True


def with_queue(brand, env, work, *, allow_create=False, session=None):
    ledger = ledger_for(brand, env, session)
    with TemporaryDirectory() as workspace:
        path = Path(workspace) / "delivery.sqlite3"
        ledger.restore(path, allow_create=allow_create)
        with closing(studio.connection(path, checkpoint=ledger.checkpoint)) as db:
            return work(db, ledger)


def pulse(brand, env, *, package=None, initialize=False, observe=False,
          clock=lambda: datetime.now(ISTANBUL), wait=time.sleep):
    def work(db, ledger):
        if initialize:
            if ledger.sha is None:
                ledger.checkpoint(db)
            return {"brand": brand, "queue_initialized": True,
                    "existing_deliveries": db.execute("SELECT count(*) FROM delivery").fetchone()[0]}
        day = clock().date()
        if package:
            edition = json.loads((Path(package) / "edition.json").read_text(encoding="utf-8"))
            day = datetime.fromisoformat(edition["day"]).date()
            queued = ingest_edition(db, Path(package), day, brand, env)
            if queued is None:
                raise QueueUnavailable("The ready edition is missing")
            return {"brand": brand, "mode": "ingest", "day": day.isoformat(), "queued": queued,
                    "states": counts(db, day, brand)}
        if observe:
            return {"brand": brand, "mode": "read_only", "states": counts(db, day, brand)}
        end = next_window(clock())
        while True:
            for platform in PLATFORMS:
                studio.dispatch(db, brand, platform, env, now=clock)
            seconds = (end - clock()).total_seconds()
            if not wanted(db, env, brand, end, clock()) or seconds <= 0:
                break
            wait(min(20, seconds))
        return {"brand": brand, "mode": "dispatch", "states": counts(db, day, brand)}
    return with_queue(brand, env, work, allow_create=initialize)


def insights(brand, env):
    """Capture the Insights windows that are due (24-48 h, 72-120 h, 168-216 h after a Reel)."""
    def work(db, ledger):
        out = {}
        for platform in PLATFORMS:
            try:
                target = studio.target_for(brand, platform, env)
                checked = target.verify()
                scope = "instagram_manage_insights" if platform == "instagram" else "read_insights"
                if scope not in checked["credential"]["granted_scopes"]:
                    out[platform] = {"error": f"missing_scope:{scope}"}
                    continue
                account = checked.get("account_id") or checked.get("page_id")
                out[platform] = {"snapshots": studio.capture(db, brand, platform, account, target),
                                 "learning": studio.observations(db, brand, platform)}
            except (studio.MetaRequestError, PermissionError, KeyError, ValueError) as exc:
                out[platform] = {"error": type(exc).__name__, "detail": str(exc)[:200]}
        if any(row.get("snapshots") for row in out.values()):
            ledger.checkpoint(db)
        return {"brand": brand, "mode": "insights", **out}
    return with_queue(brand, env, work)


def serve(brand, env, minutes, until, *, owner, clock=lambda: datetime.now(ISTANBUL), wait=time.sleep,
          period=45):
    """Deliver due slots until the time budget or the daily stop time, restoring fresh state each pass."""
    start = clock()
    stop = min(start + timedelta(minutes=minutes),
               datetime.combine(start.date(), until, ISTANBUL) if until else start + timedelta(minutes=minutes))
    passes, reports, conflicts = 0, [], 0
    holding = False
    while clock() < stop:
        def work(db, ledger):
            nonlocal holding
            now = clock()
            if not lease(db, owner, now):
                return "busy"
            holding = True
            out = {}
            for platform in PLATFORMS:
                result = studio.dispatch(db, brand, platform, env, now=clock)
                if result:
                    out[platform] = result
            return out
        try:
            result = with_queue(brand, env, work)
            conflicts = 0
        except QueueUnavailable as exc:
            # A 409/422 means another writer (an edition ingest) moved the file first: reload and retry.
            if "(HTTP 409)" in str(exc) or "(HTTP 422)" in str(exc):
                conflicts += 1
                if conflicts > 5:
                    raise
                wait(5)
                continue
            raise
        if result == "busy":
            if holding:
                return {"brand": brand, "mode": "serve", "stopped": "lease_taken_over_by_another_run"}
            # Another serving run (or a crashed one whose lease has not expired) is active: stand by.
            wait(max(1, min(60, (stop - clock()).total_seconds())))
            continue
        passes += 1
        if result and result != "busy":
            reports.append({"at": clock().isoformat(), **result})
            print(json.dumps({"brand": brand, "at": clock().isoformat(), "delivery": result}, ensure_ascii=False),
                  flush=True)
        wait(max(1, min(period, (stop - clock()).total_seconds())))
    try:
        with_queue(brand, env, lambda db, ledger: lease(db, owner, clock(), release=True))
    except QueueUnavailable:
        pass  # The lease simply expires after LEASE_SECONDS.
    final = with_queue(brand, env, lambda db, ledger: counts(db, clock().date(), brand))
    return {"brand": brand, "mode": "serve", "passes": passes, "events": len(reports), "states_today": final,
            "stopped_at": clock().isoformat()}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--brand", choices=BRANDS)
    parser.add_argument("--package", "--ingest", dest="package", type=Path)
    parser.add_argument("--serve-minutes", type=int)
    parser.add_argument("--serve-until", type=clock_time.fromisoformat)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--initialize", action="store_true")
    group.add_argument("--observe", action="store_true")
    group.add_argument("--insights", action="store_true")
    args = parser.parse_args()
    if not args.brand:
        parser.error("--brand is required")
    env = os.environ
    if args.brand in studio_schedule.paused_brands():
        # Stopped by the owner: nothing is ingested or published for this brand.
        print(json.dumps({"brand": args.brand, "paused": True, "reason": "config/studio_paused_brands.json"}))
        return 0
    try:
        if args.insights:
            receipt = insights(args.brand, env)
        elif args.serve_minutes:
            owner = f"{env.get('GITHUB_RUN_ID', 'local')}-{env.get('GITHUB_RUN_ATTEMPT', '1')}-{args.brand}"
            receipt = serve(args.brand, env, args.serve_minutes, args.serve_until, owner=owner)
        else:
            receipt = pulse(args.brand, env, package=args.package, initialize=args.initialize, observe=args.observe)
    except QueueUnavailable as exc:
        print(json.dumps({"error": str(exc)}))
        return 1
    print(json.dumps(receipt, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
