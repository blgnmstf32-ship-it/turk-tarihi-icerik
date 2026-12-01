"""Capture separate observed Insights snapshots for confirmed studio media."""
from datetime import datetime, timezone
import json
import statistics

from scripts.facebook_publish import MetaRequestError, meta_id
from scripts.studio_schedule import ISTANBUL

SCHEMA = """
CREATE TABLE IF NOT EXISTS insight_snapshot (
    brand TEXT NOT NULL, platform TEXT NOT NULL, media_id TEXT NOT NULL,
    window_hours INTEGER NOT NULL, captured_at INTEGER NOT NULL, payload TEXT NOT NULL,
    PRIMARY KEY (brand, platform, media_id, window_hours)
);
"""
IG_METRICS = {
    "views": "views", "reach": "reach", "likes": "likes", "comments": "comments",
    "shares": "shares", "saved": "saves", "follows": "follows",
    "ig_reels_video_view_total_time": "total_watch_time",
    "ig_reels_avg_watch_time": "average_watch_time",
}
FB_METRICS = {
    "total_video_views": "views_3s",
    "total_video_view_total_time": "total_watch_ms",
    "total_video_avg_time_watched": "average_watch_ms",
    "total_video_retention_graph_autoplayed": "retention_autoplayed",
    "total_video_retention_graph_clicked_to_play": "retention_clicked_to_play",
    "total_video_reactions_by_type": "reactions_by_type",
    "total_video_stories_by_action_type": "actions_by_type",
}


def metric_payload(response, names):
    metrics = dict.fromkeys(names.values())
    for row in response.get("data", []):
        if not isinstance(row, dict):
            continue
        name = names.get(row.get("name"))
        if not name:
            continue
        total = row.get("total_value") or {}
        values = row.get("values") or []
        if isinstance(values, list) and values and isinstance(values[-1], dict):
            metrics[name] = values[-1].get("value")
        elif isinstance(total, dict):
            metrics[name] = total.get("value")
    return metrics


def capture(db, brand, platform, account, target, *, now=None):
    now = now or datetime.now(timezone.utc)
    timestamp = int(now.timestamp())
    db.executescript(SCHEMA)
    rows = db.execute("SELECT * FROM delivery WHERE brand=? AND platform=? AND account=? "
                      "AND state='published' AND published_at > ? ORDER BY published_at",
                      (brand, platform, account, timestamp - 9 * 86400)).fetchall()
    captured = []
    for row in rows:
        story = row["slot"].startswith("story-")
        hour = (timestamp - row["published_at"]) / 3600
        windows = ((1, 19), (19, 24)) if story else ((24, 48), (72, 120), (168, 216))
        window = next((start for start, end in windows if start <= hour < end), None)
        if window is None:
            continue
        media = meta_id(row["media_id"])
        key = (brand, platform, media, window)
        if db.execute("SELECT 1 FROM insight_snapshot WHERE brand=? AND platform=? AND media_id=? AND window_hours=?",
                      key).fetchone():
            continue
        if story and platform == "facebook":
            report = {"status": "stories_metric_endpoint_unverified", "metrics": {}}
        else:
            names = {"views": "views", "reach": "reach"} if story else IG_METRICS if platform == "instagram" else FB_METRICS
            edge = "insights" if platform == "instagram" else "video_insights"
            metrics, failures = dict.fromkeys(names.values()), []
            for metric in names:
                try:
                    response = target.request("GET", f"{media}/{edge}", "media_insights", {"metric": metric})
                except MetaRequestError as exc:
                    if exc.throttled or exc.ambiguous or exc.status in {401, 403} or exc.code in {10, 190, 200}:
                        raise
                    failures.append({"field": metric, **exc.diagnostic()})
                    continue
                metrics[names[metric]] = metric_payload(response, {metric: names[metric]})[names[metric]]
            report = {"status": "observed" if any(x is not None for x in metrics.values()) else "unavailable",
                      "metrics": metrics, "metric_errors": failures}
        item = json.loads(row["item"])
        report.update({"topic_id": item["topic_id"], "slot": row["slot"], "story": story,
                       "age_hours": round(hour, 2), "published_at": row["published_at"],
                       "hook_family": item.get("hook_family"), "actual_tools": item.get("actual_tools", [])})
        with db:
            db.execute("INSERT OR IGNORE INTO insight_snapshot VALUES (?,?,?,?,?,?)",
                       (*key, timestamp, json.dumps(report, ensure_ascii=False)))
        captured.append({"brand": brand, "platform": platform, "media_id": media, "window_hours": window, **report})
    return captured


def observations(db, brand, platform):
    db.executescript(SCHEMA)
    data = [json.loads(row["payload"]) for row in db.execute(
        "SELECT payload FROM insight_snapshot WHERE brand=? AND platform=? AND window_hours=24",
        (brand, platform))]
    rows = [item for item in data if not item["story"] and item["status"] == "observed"]
    dates = {datetime.fromtimestamp(item["published_at"], ISTANBUL).date() for item in rows}
    metric = "views" if platform == "instagram" else "views_3s"
    by_slot = {}
    for key in ("reel-1", "reel-2"):
        values = [x["metrics"].get(metric) for x in rows if x["slot"] == key]
        values = [value for value in values if type(value) in {int, float}]
        by_slot[key] = {"samples": len(values), "median": statistics.median(values) if values else None}
    ready = len(dates) >= 14 and all(row["samples"] >= 14 for row in by_slot.values())
    return {"brand": brand, "platform": platform, "observed_days": len(dates), "metric": metric,
            "slots": by_slot, "editorial_review_ready": ready, "comparison": "observational"}
