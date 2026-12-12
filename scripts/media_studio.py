"""Plan, verify and run the owner-authorized cross-platform publishing queue."""
import argparse
from contextlib import contextmanager
from datetime import date, datetime, timedelta, timezone
import fcntl
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import sys

from scripts.facebook_publish import FacebookPage, IG_SCOPES, MetaRequestError, inspect_token, meta_id, send
from scripts.instagram_brand import profiles
from scripts.instagram_publish import BRANDS, MetaClient, check_media, numeric_id
from scripts.studio_schedule import GRACE, ISTANBUL, PLATFORMS, edition, plan, slots
from scripts.studio_insights import capture, observations

PREPARE_EARLY = timedelta(minutes=10).total_seconds()
# A slot that was never started (no Meta container) and missed its window is moved to the next
# free time of the same day instead of being lost. Moved slots keep this spacing from other posts
# of the same brand and platform and must start before CATCH_UP_CUTOFF (Istanbul time).
CATCH_UP_SPACING = 20 * 60
# A Reel already uploaded to Meta may still be processing when its slot window closes (Facebook
# took longer than 12 minutes twice on 5 Dec 2026). It may then still be published this much later.
REEL_PROCESSING_GRACE = 45 * 60
CATCH_UP_CUTOFF = (23, 30)
MAX_ATTEMPTS = 3
SCHEMA = """
CREATE TABLE IF NOT EXISTS delivery (
    brand TEXT NOT NULL, platform TEXT NOT NULL, day TEXT NOT NULL, slot TEXT NOT NULL,
    account TEXT NOT NULL, sha TEXT NOT NULL, due INTEGER NOT NULL, deadline INTEGER NOT NULL,
    item TEXT NOT NULL, pilot INTEGER NOT NULL, state TEXT NOT NULL DEFAULT 'scheduled',
    remote TEXT, media_id TEXT, published_at INTEGER, next_try INTEGER NOT NULL DEFAULT 0,
    attempts INTEGER NOT NULL DEFAULT 0, reason TEXT,
    PRIMARY KEY (brand, platform, day, slot),
    UNIQUE (brand, platform, sha)
);
"""
ACTIVE = ("scheduled", "allocating", "preparing", "publishing", "retry_publish")


class InstagramDestination:
    def __init__(self, brand, env, *, session=None):
        self.client = MetaClient(brand, env, session=session)
        self.account_id = self.client.account_id
        self.env = env

    def verify(self):
        client = self.client
        result = client.verify()
        if not result["target_handle_active"]:
            raise PermissionError("The current Instagram username does not match the approved brand")
        asset_ids = {client.account_id}
        if client.page_id:
            asset_ids.add(client.page_id)
        kind = {"SYSTEM_USER"} if client.auth_mode == "unified" else {"USER"} if client.facebook_user_token else {"USER", "PAGE"}
        credential = inspect_token(client.session, client.token, self.env.get("META_APP_ACCESS_TOKEN"),
                                   self.env.get("META_APP_ID"), IG_SCOPES, kind, asset_ids)
        return {**result, "account_id": self.account_id, "credential": credential}

    def request(self, method, route, operation, data=None):
        client = self.client
        return send(client.session, method, f"{client.api}/{route}", operation, token=client.token, data=data)

    def allocate(self, item):
        kind = item["kind"]
        data = {"media_type": "REELS" if kind == "reel" else "STORIES",
                "image_url" if kind == "story_image" else "video_url": item["url"],
                "is_ai_generated": str(item["ai_generated"]).lower()}
        if kind == "reel":
            data["caption"] = item["captions"]["instagram"]
            if cover := item.get("cover"):
                data["cover_url"] = cover["url"]
        result = self.request("POST", f"{self.account_id}/media", "container_create", data)
        return {"id": meta_id(result.get("id"))}

    def status(self, remote):
        return self.request("GET", remote["id"], "container_status", {"fields": "status_code"}).get("status_code")

    def ready(self, item, remote):
        status = self.status(remote)
        if status in {"ERROR", "EXPIRED"}:
            raise PermissionError("Instagram processing rejected this media")
        return status == "FINISHED"

    def published(self, item, remote):
        if media_id := remote.get("accepted_media_id"):
            edge = "media" if item["kind"] == "reel" else "stories"
            result = self.request("GET", f"{self.account_id}/{edge}", "published_account_media",
                                  {"fields": "id", "limit": 100})
            if any(row.get("id") == media_id for row in result.get("data", []) if isinstance(row, dict)):
                return media_id
            return None
        # A container cannot supply the published asset ID after a lost response.
        return "" if self.status(remote) == "PUBLISHED" else None

    def publish(self, item, remote):
        result = self.request("POST", f"{self.account_id}/media_publish", "publish", {"creation_id": remote["id"]})
        return meta_id(result.get("id"))


class StudioConnection(sqlite3.Connection):
    checkpoint = None


def connection(path, *, checkpoint=None):
    db = sqlite3.connect(path, timeout=20, factory=StudioConnection)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    db.checkpoint = checkpoint
    return db


@contextmanager
def destination_lock(path, brand, platform):
    with open(f"{path}.{brand}.{platform}.lock", "a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield


def key(row):
    return tuple(row[name] for name in ("brand", "platform", "day", "slot"))


def save(db, row, **changes):
    with db:
        db.execute(f"UPDATE delivery SET {', '.join(name + ' = ?' for name in changes)} "
                   "WHERE brand = ? AND platform = ? AND day = ? AND slot = ?",
                   (*changes.values(), *key(row)))
    if db.checkpoint is not None:
        db.checkpoint(db)


def enqueue(db, data, host, accounts, *, evidence_dir, pilot=False):
    day, brand, items = edition(data, host, pilot=pilot)
    if any(not numeric_id(accounts.get(platform)) for platform in PLATFORMS):
        raise PermissionError("Both protected destination IDs are required")
    for item in items.values():
        quality = {**item["quality"]}
        evidence_sha = quality.pop("receipt_sha256")
        raw = (evidence_dir / (evidence_sha + ".json")).read_bytes()
        if hashlib.sha256(raw).hexdigest() != evidence_sha or json.loads(raw) != {
                "brand": brand, "topic_id": item["topic_id"], "media_sha256": item["sha256"], "quality": quality}:
            raise PermissionError("The verdict receipt does not match the exact media and checks")
    created, kept = 0, []
    with db:
        for platform in PLATFORMS:
            for slot, item in items.items():
                if item["kind"] == "reel" and db.execute(
                    "SELECT 1 FROM delivery WHERE brand=? AND platform=? AND day<>? "
                    "AND slot LIKE 'reel-%' AND json_extract(item, '$.topic_id')=? LIMIT 1",
                    (brand, platform, day.isoformat(), item["topic_id"])
                ).fetchone():
                    raise ValueError("The Reel topic already appears in another edition")
                when = slots(day, brand, platform)[slot][0]
                values = (brand, platform, day.isoformat(), slot, accounts[platform], item["sha256"],
                          int(when.timestamp()), int((when + GRACE).timestamp()),
                          json.dumps(item, ensure_ascii=False, sort_keys=True), int(pilot))
                count = db.execute("INSERT INTO delivery (brand,platform,day,slot,account,sha,due,deadline,item,pilot) "
                                   "VALUES (?,?,?,?,?,?,?,?,?,?) ON CONFLICT(brand,platform,day,slot) DO NOTHING",
                                   values).rowcount
                if not count:
                    current = db.execute("SELECT brand,platform,day,slot,account,sha,due,deadline,item,pilot "
                                         "FROM delivery WHERE brand=? AND platform=? AND day=? AND slot=?",
                                         values[:4]).fetchone()
                    # due/deadline may differ when a missed slot was moved later the same day.
                    # A same-day repair re-releases the edition with a recovered Reel and may deal the
                    # story cards out differently. A bound slot is never rebound: it keeps its delivery,
                    # and the rest of the edition (the recovered Reel) is still added (12 Dec: the whole
                    # re-ingest was refused and the repaired lazer Reel never went out).
                    if tuple(current)[:6] + tuple(current)[8:] != values[:6] + values[8:]:
                        kept.append(slot)
                    continue
                if db.execute("SELECT 1 FROM delivery WHERE brand=? AND platform=? AND day=? AND sha=? AND slot<>?",
                              (brand, platform, day.isoformat(), item["sha256"], slot)).fetchone():
                    # The same media already holds another slot of this day: never post it twice.
                    db.execute("DELETE FROM delivery WHERE brand=? AND platform=? AND day=? AND slot=?", values[:4])
                    kept.append(slot)
                    continue
                created += count
    if created and db.checkpoint is not None:
        db.checkpoint(db)
    return created


def consent(env, row):
    if env.get("STUDIO_DIRECT_ONLY") != "1" or env.get("STUDIO_STOP") == "1":
        return False
    channel = "REELS" if row["slot"].startswith("reel-") else "STORIES"
    target = row["platform"].upper()
    if env.get(f"STUDIO_STOP_{target}") == "1" or env.get(f"STUDIO_STOP_{target}_{channel}") == "1":
        return False
    return env.get(f"STUDIO_{'PILOT' if row['pilot'] else 'AUTO'}_{target}_{channel}") == "1"


LIVE_RECEIPTS = Path(__file__).resolve().parents[1] / "config" / "studio_live_receipts.json"


def live_receipt(brand, platform, kind):
    """A verified real publication recorded outside the queue (the first pilots ran before it existed)."""
    try:
        rows = json.loads(LIVE_RECEIPTS.read_text(encoding="utf-8"))["receipts"]
    except (OSError, ValueError, KeyError):
        return False
    return any(r.get("brand") == brand and r.get("platform") == platform and r.get("kind") == kind
               and str(r.get("media_id", "")).isdigit() for r in rows)


def pilot_passed(db, row):
    prefix = "reel-" if row["slot"].startswith("reel-") else "story-"
    if live_receipt(row["brand"], row["platform"], prefix[:-1]):
        return True
    return db.execute("SELECT 1 FROM delivery WHERE brand=? AND platform=? AND account=? "
                      "AND pilot=1 AND slot LIKE ? AND state='published' AND media_id <> '' LIMIT 1",
                      (row["brand"], row["platform"], row["account"], prefix + "%")).fetchone() is not None


def backoff(db, row, state, error, instant, attempts):
    if attempts >= MAX_ATTEMPTS:
        save(db, row, state="held", reason="retry_limit")
    else:
        wait = max(30 * 2 ** attempts, error.retry_after)
        save(db, row, state=state, next_try=instant + wait, reason="rate_limited")


def window_end(row):
    """Last moment a row may still go out (an uploaded Reel gets processing time)."""
    reel = row["slot"].startswith("reel-")
    return row["deadline"] + (REEL_PROCESSING_GRACE if reel and row["state"] == "preparing" else 0)


def process(db, row, target, enabled, now, *, checker=check_media):
    instant = int(now().timestamp())
    item = json.loads(row["item"])
    state = row["state"]
    attempts = row["attempts"]
    remote = json.loads(row["remote"]) if row["remote"] else None

    if state in {"publishing", "retry_publish"}:
        media_id = target.published(item, remote)
        if media_id is not None:
            save(db, row, state="published" if media_id else "published_missing_id", media_id=media_id,
                 published_at=instant, reason=None if media_id else "provider_confirmed_without_public_id")
            return
        if state == "publishing":
            if instant > row["deadline"] + 3600:
                save(db, row, state="held", reason="publish_result_unknown")
            return  # A request may already have reached Meta. Never submit it again blindly.

    processing = state == "preparing" and item.get("kind") == "reel"
    limit = window_end(row)
    if instant > limit:
        save(db, row, state="expired", reason="slot_elapsed" if not processing else "reel_processing_too_slow")
        return
    if not enabled or instant < row["due"] - PREPARE_EARLY:
        return
    if state == "allocating":
        save(db, row, state="held", reason="unconfirmed_remote_allocation")
        return

    if state == "scheduled":
        checker(item)
        if cover := item.get("cover"):
            checker({"kind": "story_image", **cover})
        if int(now().timestamp()) > row["deadline"]:
            save(db, row, state="expired", reason="slot_elapsed")
            return
        save(db, row, state="allocating", attempts=attempts + 1, reason=None)
        try:
            remote = target.allocate(item)
        except MetaRequestError as exc:
            if exc.throttled:
                backoff(db, row, "scheduled", exc, instant, attempts + 1)
                return
            raise
        save(db, row, state="preparing", remote=json.dumps(remote), attempts=0, next_try=0)
        attempts = 0
        limit = row["deadline"] + (REEL_PROCESSING_GRACE if item.get("kind") == "reel" else 0)

    # A Facebook Reel allocation must be uploaded once before Meta reports any upload phase; asking
    # first only ever answered "not ready", and every Facebook Reel expired on 5-6 Dec 2026.
    fresh_upload = "upload_url" in remote and not remote.get("upload_attempts")
    ready = "needs_upload" if fresh_upload else target.ready(item, remote)
    if ready == "needs_upload":
        uploads = remote.get("upload_attempts", 0)
        if uploads >= MAX_ATTEMPTS:
            save(db, row, state="held", reason="upload_retry_limit")
            return
        if int(now().timestamp()) > limit:
            save(db, row, state="expired", reason="slot_elapsed")
            return
        remote["upload_attempts"] = uploads + 1
        save(db, row, remote=json.dumps(remote), next_try=instant + 60)
        target.upload(item, remote)
        return
    if not ready or int(now().timestamp()) < row["due"]:
        return
    if int(now().timestamp()) > limit:
        save(db, row, state="expired", reason="slot_elapsed")
        return
    save(db, row, state="publishing", attempts=attempts + 1, reason=None)
    try:
        media_id = target.publish(item, remote)
    except MetaRequestError as exc:
        if exc.throttled:
            backoff(db, row, "retry_publish", exc, instant, attempts + 1)
            return
        raise
    if media_id:
        remote["accepted_media_id"] = media_id
        save(db, row, remote=json.dumps(remote))
        if target.published(item, remote) == media_id:
            save(db, row, state="published", media_id=media_id, published_at=int(now().timestamp()), reason=None)


def target_for(brand, platform, env):
    username = profiles()["brands"][brand]["target_username"]
    if env.get("IG_EXPECTED_USERNAME") != username:
        raise PermissionError("Execution environment does not match this brand")
    return InstagramDestination(brand, env) if platform == "instagram" else FacebookPage(env)


def verify(brand, platform, env):
    target = target_for(brand, platform, env)
    result = target.verify()
    if platform == "facebook":
        try:
            result["stories_read_access"] = target.story_edge()
        except MetaRequestError as exc:
            result.update(stories_read_access=False, stories_error=exc.diagnostic())
        result["stories_live_publish_verified"] = False
    return {"brand": brand, "platform": platform, **result}


def reschedule_missed(db, brand, platform, instant, env=None):
    """Move never-started slots whose window passed to the next free time of their own day."""
    # Rows an older server expired the plain way ("slot_elapsed") get the same second chance.
    missed = db.execute("SELECT * FROM delivery WHERE brand=? AND platform=? AND remote IS NULL AND deadline<? "
                        "AND (state='scheduled' OR (state='expired' AND reason='slot_elapsed')) ORDER BY due",
                        (brand, platform, instant)).fetchall()
    moved = []
    for row in missed:
        # A channel that is switched off would only be moved again and again; leave it to expire.
        if env is not None and not consent(env, row):
            if row["state"] == "scheduled":
                save(db, row, state="expired", reason="slot_elapsed_channel_off")
            continue
        day = date.fromisoformat(row["day"])
        cutoff = int(datetime(day.year, day.month, day.day, *CATCH_UP_CUTOFF,
                              tzinfo=ISTANBUL).timestamp())
        busy = [r["due"] for r in db.execute(
            "SELECT due FROM delivery WHERE brand=? AND platform=? AND state IN (?,?,?,?,?) "
            "AND NOT (day=? AND slot=?)", (brand, platform, *ACTIVE, row["day"], row["slot"]))]
        when = instant + 120
        while any(abs(when - other) < CATCH_UP_SPACING for other in busy):
            when = min(other for other in busy if abs(when - other) < CATCH_UP_SPACING) + CATCH_UP_SPACING
        if when > cutoff:
            save(db, row, state="expired", reason="slot_elapsed_no_time_left_today")
            continue
        save(db, row, state="scheduled", due=when, deadline=when + (row["deadline"] - row["due"]), next_try=0,
             reason="rescheduled_after_missed_slot")
        moved.append({"slot": row["slot"], "new_due": when})
    return moved


def dispatch(db, brand, platform, env, *, now=lambda: datetime.now(timezone.utc)):
    instant = int(now().timestamp())
    moved = reschedule_missed(db, brand, platform, instant, env)
    eligible = db.execute("SELECT * FROM delivery WHERE brand=? AND platform=? AND "
                          "state IN (?,?,?,?,?) AND due<=? AND next_try<=? ORDER BY due",
                          (brand, platform, *ACTIVE, instant + PREPARE_EARLY, instant)).fetchall()
    if not eligible:
        return [{"rescheduled": m} for m in moved]
    state_due = {"publishing", "retry_publish"}
    for row in eligible:
        if instant > window_end(row) and row["state"] not in state_due:
            save(db, row, state="expired", reason="slot_elapsed")
    candidates = [row for row in eligible if
                  (row["state"] in state_due or instant <= window_end(row) and consent(env, row)
                   and (row["pilot"] or pilot_passed(db, row)))]
    if not candidates:
        return [{"rescheduled": m} for m in moved]
    target = target_for(brand, platform, env)
    checked = target.verify()
    account = checked.get("account_id") if platform == "instagram" else checked["page_id"]
    if any(row["account"] != account for row in candidates):
        raise PermissionError("Queued destination does not match the live account")
    reports = [{"rescheduled": m} for m in moved]
    remaining = checked.get("available_api_posts") or 0
    for row in candidates:
        story = row["slot"].startswith("story-")
        enabled = consent(env, row) and (row["pilot"] or pilot_passed(db, row))
        if platform == "instagram":
            enabled = enabled and remaining > 0 and (not story or checked["business_type_declared_by_owner"])
        try:
            if platform == "facebook" and story and not target.story_edge():
                raise PermissionError("Facebook Stories edge is unavailable")
            process(db, row, target, enabled, now)
        except MetaRequestError as exc:
            current = db.execute("SELECT state FROM delivery WHERE brand=? AND platform=? AND day=? AND slot=?",
                                 key(row)).fetchone()["state"]
            if exc.throttled or exc.ambiguous or current in {"publishing", "retry_publish"}:
                save(db, row, next_try=int(now().timestamp()) + max(60, exc.retry_after),
                     reason=exc.operation)
            else:
                save(db, row, state="held", reason=exc.operation)
            reports.append({"slot": row["slot"], **exc.diagnostic()})
        except (ValueError, PermissionError, RuntimeError) as exc:
            if row["state"] not in state_due:
                save(db, row, state="held", reason=type(exc).__name__)
            reports.append({"slot": row["slot"], "error": type(exc).__name__})
        status = db.execute("SELECT state,media_id,published_at,reason FROM delivery "
                            "WHERE brand=? AND platform=? AND day=? AND slot=?", key(row)).fetchone()
        if status["state"] in {"published", "published_missing_id", "publishing"}:
            remaining = max(remaining - 1, 0)
        reports.append({"slot": row["slot"], **dict(status)})
    return reports


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("plan", "verify", "enqueue", "dispatch", "receipts", "insights"))
    parser.add_argument("--brand", choices=BRANDS)
    parser.add_argument("--platform", choices=PLATFORMS)
    parser.add_argument("--date", type=date.fromisoformat)
    parser.add_argument("--db", type=Path)
    parser.add_argument("--edition", type=Path)
    parser.add_argument("--evidence-dir", type=Path)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args(argv)
    env = os.environ
    if args.command in {"verify", "dispatch", "insights"} and not (args.brand and args.platform):
        parser.error("--brand and --platform are required")
    try:
        if args.command == "plan":
            if args.date is None:
                parser.error("--date is required")
            result = plan(args.date)
        elif args.command == "verify":
            result = verify(args.brand, args.platform, env)
        else:
            if not args.db:
                parser.error("--db must point to the shared persistent SQLite queue")
            with connection(args.db) as db:
                if args.command == "enqueue":
                    if args.edition is None or args.evidence_dir is None:
                        parser.error("--edition and --evidence-dir are required")
                    data = json.loads(args.edition.read_text())
                    brand = data["brand"]
                    if env.get("IG_EXPECTED_USERNAME") != profiles()["brands"][brand]["target_username"]:
                        raise PermissionError("The edition does not match this brand environment")
                    result = {"queued": enqueue(db, data, env.get("IG_MEDIA_HOST"),
                              {"instagram": env.get("IG_USER_ID"), "facebook": env.get("IG_PAGE_ID")},
                              evidence_dir=args.evidence_dir, pilot=args.pilot)}
                elif args.command == "dispatch":
                    with destination_lock(args.db, args.brand, args.platform):
                        result = dispatch(db, args.brand, args.platform, env)
                elif args.command == "insights":
                    target = target_for(args.brand, args.platform, env)
                    checked = target.verify()
                    scope = "instagram_manage_insights" if args.platform == "instagram" else "read_insights"
                    if scope not in checked["credential"]["granted_scopes"]:
                        raise PermissionError("Insights scope is missing")
                    account = checked.get("account_id") or checked.get("page_id")
                    with destination_lock(args.db, args.brand, args.platform):
                        result = {"snapshots": capture(db, args.brand, args.platform, account, target),
                                  "learning": observations(db, args.brand, args.platform)}
                else:
                    result = [dict(row) for row in db.execute("SELECT brand,platform,day,slot,state,media_id,"
                              "published_at,reason FROM delivery ORDER BY due")]
        print(json.dumps(result, ensure_ascii=False))
        return 0
    except MetaRequestError as exc:
        print(json.dumps(exc.diagnostic()), file=sys.stderr)
    except (KeyError, OSError, RuntimeError, ValueError, TypeError, sqlite3.Error) as exc:
        error = {"error": type(exc).__name__}
        if fields := getattr(exc, "diagnostic", None):
            error.update(fields)
        print(json.dumps(error), file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
