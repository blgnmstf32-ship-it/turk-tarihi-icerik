"""Offline, read-only assessment of a Scene Director timeline and local evidence."""
from __future__ import annotations

import argparse
from collections import Counter
import json
import re
import subprocess
from fractions import Fraction
from hashlib import file_digest
from pathlib import Path
from statistics import median

from scripts import reels_editorial, viewer_retention
from scripts.editorial_state import EditorialState
from scripts.performance_learning import reels_benchmarks

TOOL_ID = "quality-lab:local-review"
REPORT = "VIDEO_QUALITY_LAB.json"

# Production review thresholds, expressed in frames or the unit in the field name.
RULES = {
    "opening": ("ffmpeg+faster-whisper", {"first_picture_frame": (0, 15), "first_word_frame": (0, 89)}),
    "narration": ("faster-whisper", {"words_per_minute": (95, 180)}),
    "visual_repeat": ("opencv-dhash64", {"min_hamming_distance": (6, 64)}),
    "subtitle_sync": ("faster-whisper+srt", {"matched_fraction": (0.9, 1), "p95_offset_ms": (0, 350)}),
    "mobile_readability": ("playwright-dom", {"safe_area_violations": (0, 0), "min_contrast_ratio": (4.5, 21)}),
    "black_frames": ("ffmpeg-blackdetect", {"unexpected_black_frames": (0, 0)}),
    "frozen_frames": ("ffmpeg-freezedetect", {"unexpected_frozen_frames": (0, 0)}),
    "audio_balance": ("ffmpeg-loudnorm+stems", {"integrated_lufs": (-19, -13), "true_peak_dbtp": (-99, -1),
                                              "voice_over_bed_db": (8, 70)}),
    "transitions": ("pyscenedetect+review", {"max_boundary_error_frames": (0, 6),
                                           "unexpected_cuts": (0, 0)}),
}
ADDITIONAL_COLLECTORS = {"mobile_readability": {"opencv-caption-pixels"},
                         "audio_balance": {"ffmpeg-loudnorm+waveform"}}
DIAGNOSTICS = {"vmaf": "ffmpeg-libvmaf"}
CODES = {"subtitle_sync": "sync_failed", "source_accuracy": "source_unverified"}
RECHECK_PRIORITY = ("source_unverified", "sync_failed", "quality_failed")
QA_ROLES = {"tarih": 16, "bakim": 20}
SHOT_FIELDS = {
    "scale": {"wide", "medium", "close", "detail", "unknown"},
    "motion": {"locked", "push", "pull", "slide", "tilt", "pan", "orbit", "handheld", "unknown"},
    "light": {"soft", "hard", "mixed", "unknown"},
    "transition": {"cut", "dissolve", "other", "none", "unknown"},
    "sound": {"speech", "ambience", "music", "effect", "silence", "unknown"},
}


def _number(value):
    return type(value) in (int, float) and -1e12 <= value <= 1e12


def _span(value, end):
    if (not isinstance(value, list) or len(value) != 2 or any(type(x) is not int for x in value)
            or not 0 <= value[0] < value[1] <= end):
        raise ValueError("Invalid half-open frame interval")
    return value


def _scene_index(plan, *, workprint=False):
    from scripts import scene_director as director

    minimum, maximum = (600, 600) if workprint else (900, 2700)
    if (plan["brand"] not in QA_ROLES or plan["fps"] != director.FPS or plan["resolution"] != [1080, 1920]
            or type(plan["duration_frames"]) is not int or not minimum <= plan["duration_frames"] <= maximum):
        raise ValueError("Unsupported Scene Director timeline")
    scenes = plan["scenes"]
    if not 2 <= len(scenes) <= 40:
        raise ValueError("Invalid scene count")
    index = {}
    cursor = 0
    for position, scene in enumerate(scenes, 1):
        start, end = _span([scene["start_frame"], scene["end_frame"]], plan["duration_frames"])
        if start != cursor or scene["id"] != f"s{position:02}":
            raise ValueError("Invalid scene boundaries")
        cursor = end
        index[scene["id"]] = scene
    if cursor != plan["duration_frames"] or plan["transitions"] != director._cuts(scenes):
        raise ValueError("Scene timeline or cuts do not match")
    return index


def _covers(spans, end):
    cursor = 0
    for start, stop in sorted(spans):
        if start > cursor:
            return False
        cursor = max(cursor, stop)
    return cursor == end


def _metrics(name, values):
    _, rules = RULES[name]
    if not isinstance(values, dict) or values.keys() != rules.keys() or not all(map(_number, values.values())):
        raise ValueError("Missing or invalid numeric measures")
    return [metric for metric, (lo, hi) in rules.items() if not lo <= values[metric] <= hi]


def _reference_review(reference, asset_sha256):
    """Summarize a reviewed shot log without reading or reusing its video."""
    from scripts.scene_director import SHA

    if reference is None:
        return {"status": "not_supplied"}
    if (not isinstance(reference, dict) or reference.keys() != {
            "sha256", "fps", "duration_frames", "review_permission", "shots"
            } or reference["review_permission"] is not True):
        raise ValueError("Authorized local reference shot log required")
    fingerprint = reference["sha256"]
    if not isinstance(fingerprint, str) or not SHA.fullmatch(fingerprint) or fingerprint == asset_sha256:
        raise ValueError("Invalid or identical reference fingerprint")
    fps = reference["fps"]
    duration = reference["duration_frames"]
    if (not isinstance(fps, list) or len(fps) != 2 or any(type(x) is not int for x in fps)
            or not 1 <= fps[1] <= 1001 or not 1 <= fps[0] / fps[1] <= 120
            or type(duration) is not int or not 0 < duration <= 1800 * fps[0] / fps[1]):
        raise ValueError("Unsupported reference timebase or duration")
    shots = reference["shots"]
    if not isinstance(shots, list) or not 1 <= len(shots) <= 160:
        raise ValueError("Expected one to 160 reviewed shots")
    cursor = 0
    spans = []
    counts = {field: Counter() for field in SHOT_FIELDS}
    for shot in shots:
        if not isinstance(shot, dict) or shot.keys() != {"frames", *SHOT_FIELDS}:
            raise ValueError("Invalid reference shot fields")
        start, end = _span(shot["frames"], duration)
        if start < cursor:
            raise ValueError("Overlapping or unordered reference shots")
        for field, choices in SHOT_FIELDS.items():
            value = shot[field]
            if not isinstance(value, str) or value not in choices:
                raise ValueError("Unsupported reference observation")
            counts[field][value] += 1
        spans.append([start, end])
        cursor = end
    return {"status": "reviewed_metadata", "reference_sha256": fingerprint, "shots": shots,
            "timeline_covered": _covers(spans, duration),
            "median_observed_shot_seconds": round(median(end - start for start, end in spans) * fps[1] / fps[0], 3),
            "observations_by_field": {field: dict(values) for field, values in counts.items()},
            "method": "supplied_human_shot_log", "asset_reuse_approved": False}


def _pending_review_skills(scenes):
    from scripts.skill_registry import registry_view

    identifiers = {key for key, entry in registry_view()["entries"].items()
                   if key.startswith(("openmontage-15f:", "shotcraft-15h:"))
                   and entry["kind"] == "knowledge" and not entry["adapter"]}
    pending = {}
    for key, scene in scenes.items():
        skills = scene.get("review_skills", [])
        if (not isinstance(skills, list) or len(skills) > 5
                or any(not isinstance(skill, str) or skill not in identifiers for skill in skills)
                or len(set(skills)) != len(skills)
                or sum(skill.startswith("openmontage-15f:") for skill in skills) > 3
                or sum(skill.startswith("shotcraft-15h:") for skill in skills) > 2):
            raise ValueError("Unsupported scene review skills")
        if skills:
            pending[key] = {"status": "pending_editor_review", "skill_ids": skills}
    return pending


def _rhythm_review(review, asset_id, plan):
    """Compare supplied frame observations without treating them as release evidence."""
    if (not isinstance(review, dict) or review.keys() != {"asset_sha256", "events"}
            or asset_id is None or review["asset_sha256"] != asset_id):
        raise ValueError("Rhythm observations must name the same local media fingerprint")
    events = review["events"]
    cuts = {cut["id"]: cut["frame"] for cut in plan["transitions"]}
    if not isinstance(events, list) or not 1 <= len(events) <= len(cuts):
        raise ValueError("Expected one rhythm observation per reviewed transition")

    def in_timeline(frame):
        return type(frame) is int and 0 <= frame < plan["duration_frames"]

    def milliseconds(frames):
        return round(1000 * frames / plan["fps"], 2)

    compared = {}
    for event in events:
        if (not isinstance(event, dict) or event.keys() != {
                "transition_id", "observed_cut_frame", "audio_event_frame", "grid_frame"}):
            raise ValueError("Invalid rhythm observation fields")
        cut_id = event["transition_id"]
        actual, audible, grid = (event[k] for k in ("observed_cut_frame", "audio_event_frame", "grid_frame"))
        if (not isinstance(cut_id, str) or cut_id not in cuts or cut_id in compared
                or not in_timeline(actual) or not in_timeline(audible)
                or (grid is not None and not in_timeline(grid))):
            raise ValueError("Invalid rhythm transition or frame")
        compared[cut_id] = {**event, "planned_cut_frame": cuts[cut_id],
                            "observed_cut_minus_plan_ms": milliseconds(actual - cuts[cut_id]),
                            "observed_cut_minus_audio_ms": milliseconds(actual - audible),
                            "grid_minus_audio_ms": milliseconds(grid - audible) if grid is not None else None}
    return {"status": "reviewed_metadata", "method": "supplied_local_frame_observations",
            "events": list(compared.values()), "release_gate": False}


def review_visual_learning(*, brand, asset_sha256, frames, reference=None, narration_visual=None, source_receipts=None):
    from scripts.reference_learning import narrative_coverage, source_reuse, summarize

    result = {}
    if reference is not None:
        result["professional_reference"] = summarize(reference, brand=brand, excluded_sha256=asset_sha256)
    if narration_visual is not None:
        result["narration_visual"] = narrative_coverage(narration_visual, asset_sha256=asset_sha256, frames=frames)
    if source_receipts is not None:
        result["source_reuse"] = source_reuse(source_receipts, asset_sha256=asset_sha256, frames=frames)
    return result


def inspect_snapshot(snapshot, *, brand):
    """Allowlisted Tool Router entrypoint. It interprets evidence and has no I/O."""
    from scripts import scene_director as director

    if not isinstance(snapshot, dict) or set(snapshot) - {"plan", "evidence"}:
        raise ValueError("Invalid local quality snapshot")
    plan = snapshot["plan"]
    if plan["brand"] != brand:
        raise ValueError("Quality snapshot brand mismatch")
    scenes = _scene_index(plan)
    duration = plan["duration_frames"]
    plan_id = director._digest(plan)
    evidence = snapshot.get("evidence")
    if evidence is None:
        evidence = {"plan_sha256": plan_id, "observations": {}, "source_reviews": []}
    if evidence.get("plan_sha256") != plan_id:
        raise ValueError("Quality evidence does not match this scene plan")
    asset_id = evidence.get("asset_sha256")
    if asset_id is not None and (not isinstance(asset_id, str) or not director.SHA.fullmatch(asset_id)):
        raise ValueError("Invalid media fingerprint")
    reference = _reference_review(evidence.get("reference_review"), asset_id)
    planned_reviews = _pending_review_skills(scenes)
    editor_review = {"scenes": planned_reviews, "reference": reference}
    editor_review.update(review_visual_learning(brand=brand, asset_sha256=asset_id, frames=duration,
                                              reference=evidence.get("visual_learning_reference"),
                                              narration_visual=evidence.get("narration_visual"),
                                              source_receipts=evidence.get("source_receipts")))
    if "rhythm_review" in evidence:
        editor_review["rhythm"] = _rhythm_review(evidence["rhythm_review"], asset_id, plan)
    observations = evidence.get("observations", {})
    if observations.keys() - (RULES.keys() | DIAGNOSTICS.keys()):
        raise ValueError("Unknown measurement")
    technical, issues = {}, []
    for name, (collector, thresholds) in RULES.items():
        rows = observations.get(name, [])
        if not isinstance(rows, list) or len(rows) > 160:
            raise ValueError("Invalid measurement samples")
        limit = min(3 * plan["fps"], duration) if name == "opening" else duration
        results = []
        for row in rows:
            if row.get("collector") not in {collector, *ADDITIONAL_COLLECTORS.get(name, ())}:
                raise ValueError("Unsupported measurement provenance")
            frames = (_span(row["frames"], limit) if "frames" in row else
                      [0, limit] if name == "opening" else None)
            cut_id = row.get("transition_id")
            if cut_id is not None and (name != "transitions" or not frames or not any(
                    cut["id"] == cut_id and frames[0] <= cut["frame"] < frames[1] for cut in plan["transitions"])):
                raise ValueError("Invalid transition scope")
            if row.get("candidate") is True:
                if name not in {"black_frames", "frozen_frames"} or not frames or "values" in row:
                    raise ValueError("Invalid detector candidate")
                results.append({"frames": frames, "candidate": True, "outside_thresholds": []})
                continue
            failed = _metrics(name, row["values"])
            results.append({"frames": frames, "transition_id": cut_id, "collector": row["collector"], "values": row["values"],
                            "outside_thresholds": failed})
            if failed:
                issues.append({"check": name, "frames": frames, "transition_id": cut_id})
        covered = (any(r["frames"] is None for r in results) or
                   _covers([r["frames"] for r in results if r["frames"]], limit))
        technical[name] = {"status": ("fail" if any(r["outside_thresholds"] for r in results)
                                      else "needs_review" if any(r.get("candidate") for r in results)
                                      else "pass" if covered else "partial" if results else "not_measured"),
                           "collector": collector, "thresholds": thresholds, "observations": results}

    # VMAF is a reference-dependent diagnostic, with no pass gate and no fallback score.
    vmaf = observations.get("vmaf")
    diagnostic = {"status": "not_measured", "reason": "aligned_reference_and_libvmaf_required"}
    if vmaf is not None:
        if (vmaf.get("collector") != DIAGNOSTICS["vmaf"] or vmaf.get("aligned") is not True
                or not _number(vmaf.get("score")) or not 0 <= vmaf["score"] <= 100
                or not director.SHA.fullmatch(vmaf.get("reference_sha256", ""))
                or not director.SHA.fullmatch(vmaf.get("distorted_sha256", ""))
                or vmaf["distorted_sha256"] != asset_id
                or vmaf["reference_sha256"] == asset_id):
            raise ValueError("Unsupported VMAF evidence")
        diagnostic = {"status": "measured", **{key: vmaf[key] for key in (
            "collector", "score", "reference_sha256", "distorted_sha256")}}

    raw_reviews = evidence.get("source_reviews", [])
    if not isinstance(raw_reviews, list) or len(raw_reviews) > len(scenes):
        raise ValueError("Invalid source review list")
    reviews = {}
    for row in raw_reviews:
        scene_id = row["scene_id"]
        scene = scenes.get(scene_id)
        if not scene or scene_id in reviews or row["status"] not in {"verified", "unverified"}:
            raise ValueError("Invalid or repeated source review")
        refs = row.get("source_numbers", [])
        if (not isinstance(refs, list) or any(type(n) is not int for n in refs)
                or not set(refs).issubset({r["number"] for r in plan["sources"]})):
            raise ValueError("Unknown source reference")
        note = row.get("finding")
        if (not isinstance(note, str) or not note.strip() or len(note) > 480
                or row["status"] == "verified" and not refs):
            raise ValueError("A source finding and verified passage reference are required")
        reviews[scene_id] = {"status": row["status"], "source_numbers": refs, "finding": note}
        if row["status"] == "unverified":
            issues.append({"check": "source_accuracy", "frames": [scene["start_frame"], scene["end_frame"]],
                           "transition_id": None})
    source_accuracy = {"method": "supplied_human_source_review", "scenes": {
        key: reviews.get(key, {"status": "not_reviewed"}) for key in scenes}}
    source_accuracy["status"] = ("needs_review" if any(r["status"] == "unverified" for r in reviews.values())
                                 else "verified" if len(scenes) == len(reviews) else "not_reviewed")

    scene_causes, untargeted = {}, []
    for issue in issues:
        start_end = issue["frames"]
        if start_end is None or start_end == [0, duration]:
            untargeted.append(issue["check"])
            continue
        if issue["transition_id"]:
            cut = next(cut for cut in plan["transitions"] if cut["id"] == issue["transition_id"])
            targets = (cut["left"], cut["right"])
        else:
            start, end = start_end
            targets = [key for key, row in scenes.items()
                       if row["start_frame"] < end and row["end_frame"] > start]
        for key in targets:
            scene_causes.setdefault(key, set()).add(CODES.get(issue["check"], "quality_failed"))
    failures = {key: next(code for code in RECHECK_PRIORITY if code in causes)
                for key, causes in sorted(scene_causes.items())}
    status = ("fail" if any(r["status"] == "fail" for r in technical.values()) else
              "pass" if all(r["status"] == "pass" for r in technical.values()) else
              "needs_review" if any(r["status"] == "needs_review" for r in technical.values()) else
              "partial" if any(r["observations"] for r in technical.values()) else "not_measured")
    return {"plan_sha256": plan_id, "asset_sha256": asset_id, "brand": brand, "duration_frames": duration,
            "technical": {"status": status, "checks": technical, "vmaf": diagnostic},
            "source_accuracy": source_accuracy, "issues": issues,
            "editor_review": editor_review,
            "scene_recheck": {"failures": failures, "unlocated_checks": sorted(set(untargeted))}}


def evaluate(plan, *, evidence=None, topic=None, performance=(), state=None, previous_id=None):
    """Run the same local assessment used by the router and optionally scope a dry recheck."""
    from scripts import scene_director as director

    from scripts.skill_router import RouteContext
    from scripts.tool_router import run_tool

    brand = plan["brand"]
    if state is None:
        result = inspect_snapshot({"plan": plan, "evidence": evidence}, brand=brand)
        routing = None
    else:
        routing = run_tool(RouteContext(brand, QA_ROLES[brand], "video-quality"),
                           topic=plan["topic"], state=state,
                           snapshots={TOOL_ID: {"plan": plan, "evidence": evidence}})
        if routing["status"] not in {"success", "cache"}:
            raise ValueError("Video quality Tool Router rejected the local evidence")
        result = routing.pop("result")
    edit = {"status": "not_scored", "threshold": reels_editorial.THRESHOLD}
    if topic is not None:
        lines = [scene["narration"]["text"] for scene in plan["scenes"]]
        script = "narration" if brand == "tarih" else "script"
        if (topic["id"] != plan["topic"]["id"] or lines != [line.strip() for line in topic[script]]
                or director._topic_sources(topic) != plan["sources"]):
            raise ValueError("Editorial input does not match the planned script and sources")
        rating = reels_editorial.review(topic, brand, lines, fixed_recording=True,
                                        visual_reference=(evidence or {}).get("visual_learning_reference"))
        edit.update(status=rating["status"], score=rating["best"]["total"], blockers=rating["blockers"],
                    hook_score=rating["best"]["scores"]["hook"], hook_candidates=len(rating["hooks"]),
                    scenario_candidates=len(rating["scenarios"]))
    viewer = viewer_retention.assess(result.get("asset_sha256"), (evidence or {}).get("viewer_review"),
                                      technical_passed=result["technical"]["status"] == "pass")
    source_accuracy = result.pop("source_accuracy")
    failures = result["scene_recheck"]["failures"]
    if previous_id and state is None:
        raise ValueError("Scene continuity requires the original local state")
    recheck = director.preflight(plan, state, previous_id=previous_id, failures=failures) if previous_id and failures else None
    return {**result, "schema_version": 1,
            "editorial": {**edit, "score_is_viral_probability": False, "source_accuracy": source_accuracy},
            "viewer_retention": viewer,
            "instagram_performance": reels_benchmarks(performance, brand),
            "scene_recheck": {**result["scene_recheck"],
                              "status": "offline_rechecked" if recheck else "awaiting_prior_preflight" if failures else "no_targets",
                              "report_sha256": (recheck or {}).get("report_sha256")},
            "tool_route": routing, "human_approval_required": True, "media_created": False,
            "api_calls": 0, "instagram_published": False}, recheck



def _detected_intervals(log, name, duration, fps):
    """Parse FFmpeg event boundaries. A freeze reaching EOF lacks an end event."""
    fragments = re.findall(rf"\b{name}_(start|end):\s*(-?\d+(?:\.\d+)?)", log)
    start, spans = None, []
    for edge, time in fragments:
        frame = max(0, min(duration, round(float(time) * fps)))
        if edge == "start" and start is None:
            start = frame
        elif edge == "end" and start is not None and frame > start:
            spans.append([start, frame])
            start = None
        else:
            raise ValueError("Invalid FFmpeg interval")
    if start is not None and start < duration:
        spans.append([start, duration])
    return spans


_MP4_POLICY = ["-protocol_whitelist", "file", "-f", "mov", "-enable_drefs", "0"]


def _probe_picture(media):
    probe = subprocess.run(["ffprobe", "-v", "error", *_MP4_POLICY, "-i", str(media), "-select_streams", "v:0",
                            "-show_entries", "stream=width,height,avg_frame_rate,nb_frames", "-of", "json"],
                           capture_output=True, text=True, check=True, timeout=30)
    stream, = json.loads(probe.stdout)["streams"]
    return stream


def _frame_health(media, frames, fps):
    filters = "blackdetect=d=0.25:pix_th=0.10,freezedetect=n=-60dB:d=1"
    measured = subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", "-xerror", "-v", "info", *_MP4_POLICY,
                               "-threads", "2", "-i", str(media), "-map", "0:v:0", "-an", "-sn", "-dn",
                               "-filter_threads", "1", "-vf", filters, "-f", "null", "-"],
                              capture_output=True, text=True, check=True, timeout=120)
    observations = {}
    for check, event, metric in (("black_frames", "black", "unexpected_black_frames"),
                                 ("frozen_frames", "freeze", "unexpected_frozen_frames")):
        spans = _detected_intervals(measured.stderr, event, frames, fps)
        # Detector hits stay candidates until an editor resolves fades and holds.
        observations[check] = [
            {"collector": RULES[check][0], "frames": span, "candidate": True} for span in spans
        ] or [{"collector": RULES[check][0], "values": {metric: 0}}]
    return observations


def _local_mp4(path, limit):
    media = Path(path).resolve(strict=True)
    if media.suffix.casefold() != ".mp4" or not media.is_file() or media.stat().st_size > limit:
        raise ValueError("Expected a bounded, existing local MP4")
    return media


def collect_ffmpeg(path, plan, *, workprint=False):
    """Optional local measurement of an existing MP4. No render or output media."""
    from scripts import scene_director as director

    _scene_index(plan, workprint=workprint)
    media = _local_mp4(path, 1_000_000_000)
    stream = _probe_picture(media)
    if ([stream["width"], stream["height"]] != plan["resolution"]
            or stream["avg_frame_rate"] != f"{plan['fps']}/1"
            or int(stream["nb_frames"]) != plan["duration_frames"]):
        raise ValueError("MP4 dimensions or frame timebase differ from the scene plan")
    observations = _frame_health(media, plan["duration_frames"], plan["fps"])
    with media.open("rb") as handle:
        asset_id = file_digest(handle, "sha256").hexdigest()
    return {"plan_sha256": director._digest(plan), "asset_sha256": asset_id, "observations": observations}


def collect_short_clip(path, *, expected_sha256):
    """Read-only picture checks at the generated clip's native frame rate."""
    media = _local_mp4(path, 100_000_000)
    with media.open("rb") as handle:
        asset_id = file_digest(handle, "sha256").hexdigest()
    if asset_id != expected_sha256:
        raise ValueError("AI video preview does not match the reviewed asset")
    stream = _probe_picture(media)
    frames = int(stream["nb_frames"])
    fps = Fraction(stream["avg_frame_rate"])
    width, height = stream["width"], stream["height"]
    if not (0 < width <= 1920 and 0 < height <= 1920
            and 8 <= fps <= 60 and 3 * fps <= frames <= 5 * fps):
        raise ValueError("AI video preview is outside the bounded 3–5 second lab profile")
    return {"scope": "picture_only", "asset_sha256": asset_id, "resolution": [width, height],
            "fps": [fps.numerator, fps.denominator], "duration_frames": frames,
            "duration_seconds": round(float(frames / fps), 4),
            "observations": _frame_health(media, frames, fps),
            "human_approval_required": True, "publication_ready": False}


def review_workprint(path, previous, plan, cues, dry, bed, output):
    from scripts.cinematic_workprint_qa import review

    _scene_index(plan, workprint=True)
    return review(path, previous, plan, cues, dry, bed, output, collect_ffmpeg)


def main(argv=None):
    from scripts import scene_director as director

    from scripts.content_strategy import load_learning

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", type=Path, required=True)
    inputs = parser.add_mutually_exclusive_group()
    inputs.add_argument("--evidence", type=Path)
    inputs.add_argument("--existing-mp4", type=Path, help="Read-only FFmpeg black/frozen-frame review")
    parser.add_argument("--topic", type=Path)
    parser.add_argument("--performance", type=Path, help="Local read-only Meta Insights JSONL archive")
    parser.add_argument("--state", type=Path)
    parser.add_argument("--previous-report", help="Report SHA-256 in the original Scene Director state")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    if args.previous_report and args.state is None:
        parser.error("--previous-report requires --state")
    args.out.mkdir(parents=True, exist_ok=True)
    state = EditorialState(args.state or args.out / ".scene-state.sqlite3")
    plan = director._read(args.plan)
    evidence = (director._read(args.evidence) if args.evidence else
                collect_ffmpeg(args.existing_mp4, plan) if args.existing_mp4 else None)
    report, recheck = evaluate(plan, state=state, previous_id=args.previous_report, evidence=evidence,
                               topic=director._read(args.topic) if args.topic else None,
                               performance=load_learning(args.performance) if args.performance else ())
    director._write(args.out / REPORT, json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    if recheck:
        director._write(args.out / director.REPORT, json.dumps(recheck, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"technical": report["technical"]["status"], "editorial": report["editorial"]["status"],
                      "instagram": report["instagram_performance"]["status"]}))
    failed = (report["technical"]["status"] == "fail"
              or report["editorial"]["status"] in {"blocked_by_editorial_safety", "needs_human_revision"}
              or report["editorial"]["source_accuracy"]["status"] == "needs_review")
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
