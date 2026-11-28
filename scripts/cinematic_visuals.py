"""Prepare local cinematic scene layers and distinguish plans from executions."""
from __future__ import annotations

from pathlib import Path
import re
import shutil
import subprocess

from scripts import capacity_15b, scene_director

REMOTION = "media:remotion"
FFMPEG = "media:ffmpeg"
GSAP = "media:gsap"
FPS = 30


def reframe_stock(source, target, *, frames, rate, focus):
    """Produce a full-bleed vertical stock layer without its original audio."""
    if (not isinstance(frames, int) or not 1 <= frames <= 2250 or not .05 <= rate <= 1 or
            len(focus) != 2 or any(not 0 <= value <= 100 for value in focus)):
        raise ValueError("Invalid stock scene geometry or duration")
    x, y = (value / 100 for value in focus)
    filters = (
        f"setpts=(PTS-STARTPTS)/{rate:.8f},fps={FPS},"
        f"scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920:(iw-ow)*{x:.3f}:(ih-oh)*{y:.3f},"
        "setsar=1,eq=contrast=1.045:saturation=0.95,tpad=stop_mode=clone:stop=2"
    )
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-threads", "2", "-i", str(source),
                    "-filter_threads", "2", "-vf", filters, "-an", "-frames:v", str(frames),
                    "-c:v", "libx264", "-threads", "2", "-preset", "veryfast", "-crf", "17",
                    "-pix_fmt", "yuv420p", str(target)], check=True, timeout=120)
    info = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0",
                                     "-show_entries", "stream=nb_frames", "-of", "csv=p=0", str(target)],
                                    text=True, timeout=20)
    if int(info) != frames:
        raise ValueError("The prepared stock layer is shorter than its scene")


def prepare(plan, shots, assets, licenses, public, meter):
    """Use the reviewed source prefix and only vetted local executables."""
    by_id = {scene["id"]: scene for scene in plan["scenes"]}
    if len(by_id) != len(shots) or by_id.keys() != {shot["id"] for shot in shots}:
        raise ValueError("Scene plan and composition differ")
    public.mkdir()
    paths = {name for shot in shots for name in (shot["image"], shot["footage"]) if name}
    for name in paths:
        row = licenses.get(name)
        if (Path(name).name != name or not row or not row.get("preview_frame_reviewed")
                or capacity_15b.digest(assets / name) != row.get("delivered_sha256")):
            raise ValueError("Cinematic layer does not match the reviewed media")
        shutil.copyfile(assets / name, public / name)
    available = {REMOTION, GSAP}
    if shutil.which("ffmpeg") and shutil.which("ffprobe"):
        available.add(FFMPEG)
    prepared, routes = [], []
    for shot in shots:
        scene_id = shot["id"]
        if not re.fullmatch(r"s[0-9]{2}", scene_id):
            raise ValueError("Invalid daily scene identifier")
        scene = by_id[scene_id]
        route = scene_director.cinematic_route(scene, shot, plan["brand"], available=available)
        focus = shot.get("focus", [50, 50])
        item = {**shot, "focus": focus, "motion": route["motion"]}
        receipt = {"scene": scene_id, "span": [item["start"], item["end"]], **route,
                   "source": item["footage"] or item["image"], "executed": []}
        if route["primary"] == FFMPEG:
            target = public / f"{scene_id}-stock.mp4"
            try:
                meter.measure(f"{scene_id}_ffmpeg_reframe", reframe_stock, public / item["footage"], target,
                              frames=item["end"] - item["start"], rate=item["rate"], focus=focus)
                receipt["executed"].append({"engine": FFMPEG, "artifact_sha256": capacity_15b.digest(target)})
                item.update(footage=target.name, rate=1, focus=[50, 50])
            except (OSError, ValueError, subprocess.SubprocessError) as exc:
                target.unlink(missing_ok=True)
                receipt.update(fallback="stock_preparation_failed", failure_type=type(exc).__name__,
                               final_primary=REMOTION)
                item["motion"] = "track"
        prepared.append(item)
        routes.append(receipt)
    return prepared, routes


def record_composition(routes, shots, output):
    """Call only after the compositor returns an output, before any repair."""
    digest = capacity_15b.digest(output)
    for route, shot in zip(routes, shots, strict=True):
        route["executed"].append({"engine": REMOTION, "video_sha256": digest})
        if shot["motion"] != "native":
            route["executed"].append({"engine": GSAP, "role": "per_frame_camera_curve", "video_sha256": digest})
    return routes
