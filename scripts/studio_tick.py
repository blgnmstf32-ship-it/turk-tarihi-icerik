"""Run one restart-safe studio ingestion and delivery cycle on a persistent host."""
import argparse
from contextlib import closing
from datetime import datetime, timedelta
import json
from pathlib import Path
import sqlite3

from scripts import media_studio as studio
from scripts.studio_schedule import BRANDS, ISTANBUL, PLATFORMS, slots


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def credentials(directory, brand):
    path = directory / f"{brand}.json"
    if path.is_symlink() or not path.is_file() or path.stat().st_mode & 0o077:
        raise PermissionError("Each brand needs a protected credential file")
    env = read_json(path)
    if not isinstance(env, dict) or not all(isinstance(k, str) and isinstance(v, str) for k, v in env.items()):
        raise ValueError("Brand credentials must be a JSON object of string values")
    return env


def ingest_edition(db, directory, day, brand, env):
    manifest = directory / "edition.json"
    if not manifest.is_file():
        return None
    data = read_json(manifest)
    if data.get("brand") != brand or data.get("day") != day.isoformat():
        raise ValueError("The package path does not match its brand and date")
    expected = slots(day, brand, "instagram").keys()
    items = data.get("items") or []
    found = [item["slot"] for item in items]
    # A partial day (a Reel failed and had no spare) carries a subset of the twelve slots.
    if (len(found) != len(set(found)) or not set(found) <= set(expected)
            or not any(slot.startswith("reel-") for slot in found)):
        raise ValueError("A day needs distinct known slots and at least one Reel per brand")
    return studio.enqueue(db, data, env.get("IG_MEDIA_HOST"),
                          {"instagram": env.get("IG_USER_ID"), "facebook": env.get("IG_PAGE_ID")},
                          evidence_dir=directory / "quality")


def safe_error(exc):
    if isinstance(exc, studio.MetaRequestError):
        return exc.diagnostic()
    return getattr(exc, "diagnostic", None) or {"error": type(exc).__name__}


def cycle(root, config, *, now=lambda: datetime.now(ISTANBUL)):
    instant = now().astimezone(ISTANBUL)
    today = instant.date()
    database = root / "delivery.sqlite3"
    if not root.is_dir():
        raise ValueError("The persistent state directory is not available")
    result = {"checked_at": instant.isoformat(), "brands": {}}
    with studio.destination_lock(database, "studio", "tick"), closing(studio.connection(database)) as db:
        for brand in BRANDS:
            row = {"ingestion": {}, "delivery": {}}
            result["brands"][brand] = row
            try:
                env = credentials(config, brand)
                expected_username = studio.profiles()["brands"][brand]["target_username"]
                if env.get("IG_EXPECTED_USERNAME") != expected_username:
                    raise PermissionError("The credential file does not belong to its brand")
            except (OSError, RuntimeError, ValueError) as exc:
                row["credentials_error"] = safe_error(exc)
                continue
            for day in (today, today + timedelta(days=1)):
                package = root / "editions" / day.isoformat() / brand
                try:
                    count = ingest_edition(db, package, day, brand, env)
                    row["ingestion"][day.isoformat()] = {"queued": count} if count is not None else {"state": "waiting_for_edition"}
                except (KeyError, OSError, RuntimeError, ValueError, TypeError, sqlite3.Error) as exc:
                    row["ingestion"][day.isoformat()] = safe_error(exc)
            for platform in PLATFORMS:
                try:
                    with studio.destination_lock(database, brand, platform):
                        row["delivery"][platform] = studio.dispatch(db, brand, platform, env, now=now)
                except (OSError, RuntimeError, ValueError, sqlite3.Error) as exc:
                    row["delivery"][platform] = safe_error(exc)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state-dir", type=Path, required=True)
    parser.add_argument("--credential-dir", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(cycle(args.state_dir, args.credential_dir), ensure_ascii=False))


if __name__ == "__main__":
    main()
