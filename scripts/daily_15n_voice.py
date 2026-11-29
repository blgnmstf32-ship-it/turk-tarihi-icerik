"""Request the two original narrations from the owner-approved unbilled project."""
from __future__ import annotations

import argparse
from pathlib import Path

from scripts import capacity_15b as batch, gemini_tts, voice_capacity_15g
from scripts.daily_15n_access import known_free_key
from scripts.provider_budget import Budget
from scripts.scene_director import _read


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--quota", required=True, type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    args.quota.parent.mkdir(parents=True, exist_ok=True)
    approved = bool(known_free_key())
    budget = Budget(args.quota)
    report = {"free_project_confirmation": "owner_verified_and_runner_matched" if approved else "unverified",
              "model": gemini_tts.MODEL, "local_limits": list(gemini_tts.LOCAL_LIMIT), "takes": []}
    path = args.out / "TTS_REPORT.json"
    for topic in _read(batch.ROOT / "data/daily_15n.json")["reels"]:
        if not approved:
            report["takes"].append({"id": topic["id"], "status": "unverified_free_key", "api_calls": 0})
            continue
        words = sum(len(row["text"].split()) for row in topic["beats"])
        tempo = round(words * 60 / 68)
        result = voice_capacity_15g.take(topic, budget, args.out, target_seconds=68, tempo_wpm=tempo)
        report["takes"].append(result)
        batch.write(path, report)
        if "rejected_seconds" in result:
            adjusted = max(95, min(158, round(tempo * result["rejected_seconds"] / 68)))
            report["takes"].append(voice_capacity_15g.take(topic, budget, args.out, target_seconds=68,
                                                           tempo_wpm=adjusted))
        if report["takes"][-1]["status"] in {"provider_quota", "local_quota"} or result["http_status"] in {401, 403}:
            approved = False
    batch.write(path, report)


if __name__ == "__main__":
    main()
