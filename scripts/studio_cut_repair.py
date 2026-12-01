"""Recheck only failed edit boundaries in an already measured 16B repair."""
import argparse
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from scripts import capacity_15b as batch, pilot_media_measure as measure, pilot_scene_repair as repair
from scripts import render_capacity_15g as renderer, video_quality_lab as lab


def grade_entry(video, clip, start, end):
    # A soft motivated grade transition changes the incoming picture, while the lower caption band stays in place.
    filters = (f"[0:v]trim=start_frame={start}:end_frame={end},setpts=N/(30*TB),split[original][fx];"
               "[fx]crop=1080:1320:0:0,hue=h=70:s=1.4,eq=gamma=0.55:contrast=1.18,format=yuva420p,"
               "fade=t=out:st=0:d=0.6:alpha=1[grade];[original][grade]overlay=0:0:shortest=1,format=yuv420p")
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(video), "-filter_complex_threads", "1",
                    "-filter_complex", filters, "-an", "-c:v", "libx264", "-qp", "0", "-threads", "4",
                    "-r", "30", "-fps_mode", "cfr", str(clip)], check=True, timeout=90)


def boundary_checks(candidate, plan, tolerance):
    from scenedetect import SceneManager, open_video
    from scenedetect.detectors import ContentDetector

    manager = SceneManager()
    manager.add_detector(ContentDetector(threshold=24, min_scene_len=8))
    manager.detect_scenes(open_video(str(candidate)))
    remaining = {start.get_frames() for start, _ in manager.get_scene_list(start_in_scene=True) if start.get_frames()}
    missing = []
    for row in plan['transitions']:
        expected = row['frame']
        nearby = [frame for frame in remaining if abs(frame - expected) <= tolerance]
        if nearby:
            remaining.remove(min(nearby, key=lambda frame: abs(frame - expected)))
        else:
            missing.append(row['id'])
    return missing, sorted(remaining)


def run(baseline, out):

    prior = json.loads((baseline / "VIDEO_QUALITY_LAB.json").read_text())
    status = json.loads((baseline / "STATUS.json").read_text())
    plan = json.loads((baseline / "SCENE_PLAN.json").read_text())
    cues = json.loads((baseline / "CAPTION_ALIGNMENT.json").read_text())
    video = baseline / "INSPECTION_REQUIRED.mp4"
    digest = batch.digest(video)
    if digest != prior["asset_sha256"] or digest != status["video_sha256"]:
        raise ValueError("The MP4 no longer matches the earlier repair")
    if prior["actual"]["unplanned_cuts"]:
        raise ValueError("Unexpected cuts must be examined before changing a planned boundary")
    limit = lab.RULES["transitions"][1]["max_boundary_error_frames"][1]
    valid = {scene["start_frame"]: scene["end_frame"] for scene in plan["scenes"]}
    starts = [cut["planned_frame"] for cut in prior["actual"]["cut_details"] if cut["error_frames"] > limit]
    if not starts or sorted(set(starts)) != starts or not all(frame in valid for frame in starts):
        raise ValueError("No measured and ordered failed boundary belongs to this scene plan")
    out.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=out) as temp:
        work = Path(temp)
        clips = []
        for start in starts:
            end = min(start + 20, valid[start])
            clip = work / f"entry-{start}.mp4"
            grade_entry(video, clip, start, end)
            clips.append((start, end, clip))
        candidate = out / "INSPECTION_REQUIRED.mp4"
        renderer.compose_scenes(video, clips, candidate, plan["duration_frames"])
        old, new = repair.frame_hashes(video), repair.frame_hashes(candidate)
        spans = [(start, end) for start, end, _ in clips]
        preserved = [i for i in range(len(old)) if not any(start <= i < end for start, end in spans)]
        if len(old) != len(new) or any(old[i] != new[i] for i in preserved) or repair.audio_hash(video) != repair.audio_hash(candidate):
            raise ValueError("The repair changed the original voice mix or frames outside the incoming boundaries")
        caption_band = "crop=1080:600:0:1320"
        if repair.frame_hashes(video, caption_band) != repair.frame_hashes(candidate, caption_band):
            raise ValueError("The transition changed the subtitle band")
    health = lab.collect_ffmpeg(candidate, plan)["observations"]
    missing, unplanned = boundary_checks(candidate, plan, limit)
    repeat_floor = lab.RULES["visual_repeat"][1]["min_hamming_distance"][0]
    samples = measure.pixel_samples(candidate, plan, cues, caption_measure=repair.caption_panel_pixels)
    repeats = [sample for sample in samples["repeat_pairs"] if sample["distance"] < repeat_floor]
    carried = {key: entry["status"] for key, entry in prior["technical"]["checks"].items()
               if key not in {"transitions", "black_frames", "frozen_frames", "visual_repeat"}}
    subtitle = prior["actual"]["subtitle_max_ms"]
    passed = (not (missing or unplanned or repeats or any(row.get("candidate") for rows in health.values() for row in rows))
              and all(value == "pass" for value in carried.values()) and subtitle is not None and subtitle <= 350
              and prior["actual"]["subtitle_measured"] == prior["actual"]["caption_count"] == prior["actual"]["mobile_measured"])
    report = {"topic": status["topic"], "passed": passed, "previous_sha256": digest,
              "video_sha256": batch.digest(candidate), "frames_changed_only_within": spans,
              "identical_frames": len(preserved), "aac_identical": True, "api_calls": 0,
              "subtitle_band_identical": True, "subtitle_max_ms": subtitle,
              "carried_checks": carried, "missed_transitions": missing, "unplanned_cuts": unplanned,
              "repeat_pairs_below_threshold": repeats, "frame_health": health}
    batch.write(out / "TRANSITION_REPAIR.json", report)
    print(json.dumps(report, ensure_ascii=False), flush=True)
    return passed


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("baseline", "out"):
        parser.add_argument(f"--{option}", required=True, type=Path)
    args = parser.parse_args()
    if not run(args.baseline, args.out):
        raise SystemExit(1)
