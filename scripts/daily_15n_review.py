"""Inspect a 15N Reels artifact using decoded frames and source-bound references."""
from __future__ import annotations

import argparse
from itertools import pairwise
import json
from pathlib import Path
from statistics import median

from PIL import Image, ImageDraw

from scripts import capacity_15b as batch, daily_15n_render as daily, scene_director as director
from scripts import video_quality_lab as lab
from scripts.graphics import font


def receipt(folder, name):
    return json.loads((folder / (name + ".json")).read_text())


def sample_frames(video, plan, preview):
    import cv2
    import numpy as np

    cv2.setNumThreads(1)
    cap = cv2.VideoCapture(str(video))
    if not cap.isOpened():
        raise ValueError("Cannot decode the inspection MP4")
    rows = []
    try:
        for scene in plan["scenes"]:
            start, end = scene["start_frame"], scene["end_frame"]
            positions = [start + round((end - start - 1) * ratio) for ratio in (.2, .5, .8)]
            pictures = []
            for position in positions:
                cap.set(cv2.CAP_PROP_POS_FRAMES, position)
                ok, frame = cap.read()
                if not ok or frame.shape[:2] != (1920, 1080):
                    raise ValueError(f"Missing full-frame picture at {position}")
                pictures.append(cv2.resize(frame, (270, 480), interpolation=cv2.INTER_AREA))
            # Exclude per-shot credits and subtitles before measuring picture-plane change.
            active = [p[105:344, 15:255] for p in pictures]
            brightness = cv2.cvtColor(active[1], cv2.COLOR_BGR2GRAY)
            colors = cv2.cvtColor(active[1], cv2.COLOR_BGR2HSV)
            motion = [float(np.mean(cv2.absdiff(a, b)) / 255) for a, b in pairwise(active)]
            for index, picture in enumerate(pictures):
                x = (len(rows) % 5) * 270
                y = (len(rows) // 5) * (3 * 480 + 50) + 45 + index * 480
                preview.paste(Image.fromarray(cv2.cvtColor(picture, cv2.COLOR_BGR2RGB)), (x, y))
            rows.append({"scene": scene["id"], "frames": [start, end], "sampled_frames": positions,
                         "between_sample_change_fraction": round(median(motion), 4),
                         "middle_frame_mean_luma": round(float(brightness.mean()), 2),
                         "middle_frame_mean_saturation": round(float(colors[:, :, 1].mean() / 255), 3)})
    finally:
        cap.release()
    return rows


def compare(folder, out, observations=None):
    outcome = receipt(folder, "STATUS")
    plan = receipt(folder, "SCENE_PLAN")
    quality = receipt(folder, "VIDEO_QUALITY_LAB")
    assets = receipt(folder, "ATTRIBUTION")
    video = folder / ("REVIEW_REQUIRED_REEL.mp4" if outcome["passed"] else "INSPECTION_REQUIRED.mp4")
    digest = batch.digest(video)
    if digest != outcome["video_sha256"] or digest != quality.get("asset_sha256"):
        raise ValueError("Quality receipt is not bound to the supplied output")
    selected = daily.profile(plan["brand"])
    out.mkdir(parents=True, exist_ok=True)
    preview = Image.new("RGB", (1350, 2980), "#201a19")
    decoded = sample_frames(video, plan, preview)
    draw = ImageDraw.Draw(preview)
    shots = []
    sentences = []
    for index, (row, scene, name, beat) in enumerate(zip(
            decoded, plan["scenes"], selected["assets"], selected["topic"]["beats"], strict=True)):
        asset = assets[name]
        row.update(visual=beat["visual_proof"], authored_text=scene["narration"]["text"],
                   source_type=asset["label"], source=asset["source"])
        start, end = row["frames"]
        draw.text((index % 5 * 270 + 10, index // 5 * 1490 + 11),
                  f"{row['scene']} · {start/30:.2f} – {end/30:.2f} sn", font=font(20), fill="#ffffff")
        shots.append({"frames": [start, end], "source_sha256": asset.get("sha256", asset["delivered_sha256"]),
                      "receipt_sha256": director._digest(asset)})
        sentences.append({"frames": [start, end], "required_tags": [beat["art"]]})
    preview.save(out / "CONTACT.jpg", quality=85)
    coverage = None
    if observations is not None:
        coverage = {"asset_sha256": digest, "sentences": sentences, "observations": observations}
    evidence = lab.review_visual_learning(
        brand=plan["brand"], asset_sha256=digest, frames=plan["duration_frames"],
        reference=selected["reference"], narration_visual=coverage,
        source_receipts={"asset_sha256": digest, "shots": shots},
    )
    if "narration_visual" in evidence:
        evidence["narration_visual"]["scope"] = "assistant review of three decoded frames per scene; approximate scene spans"
    batch.write(out / "VISUAL_EVIDENCE.json", {
        "video_sha256": digest, "technical": quality["technical"]["status"], "scenes": decoded,
        "review": evidence, "aesthetic_verdict": "user_review_required",
        "limitations": ["Sampled pixel change includes gradients and crops; it cannot establish camera or physical motion.",
                        "Aesthetic judgment, source accuracy and commercial approval require separate review."],
    })


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reel", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--observations", type=Path, help="Optional manually tagged observations of the decoded frames")
    args = parser.parse_args()
    compare(args.reel, args.out, director._read(args.observations) if args.observations else None)


if __name__ == "__main__":
    main()
