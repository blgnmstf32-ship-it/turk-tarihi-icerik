"""Local, scene-sized adapter calls for the daily visual compositor."""
from __future__ import annotations

import json
import math
from pathlib import Path
import shutil
import subprocess

from scripts.animation_styles import hyperframes_ready, render_collage
from scripts.beauty_reel import ROOT, command, render_skin_frames
from scripts.motion_layers import DEPTH_MODEL_SHA256, depth_model, estimate_depth, prepare_parallax
from scripts.motion_toolkit import COMMERCIAL_LICENSES

VIDEO_ENGINES = {"media:ffmpeg", "media:blender", "media:three-js", "media:hyperframes"}


def available(browser):
    """Probe installed runtimes without downloading software or using credentials."""
    result = {"media:remotion", "media:gsap"}
    if shutil.which("ffmpeg") and shutil.which("ffprobe"):
        result.add("media:ffmpeg")
        if shutil.which("blender"):
            result.add("media:blender")
        if browser and Path(browser).is_file() and (ROOT / "node_modules/.bin/remotion").is_file():
            result.add("media:three-js")
        if hyperframes_ready(browser):
            result.add("media:hyperframes")
    return result


def _encode(inputs, target, frames, *, rate=1):
    command(["ffmpeg", "-nostdin", "-v", "error", "-threads", "2", *inputs, "-filter_threads", "2",
             "-vf", f"setpts=(PTS-STARTPTS)/{rate:.8f},fps=30,scale=1080:1920,setsar=1,"
                    "tpad=stop_mode=clone:stop=2",
             "-an", "-frames:v", str(frames), "-c:v", "libx264", "-threads", "2", "-preset",
             "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", str(target)], cwd=target.parent, isolated=True)


def blender_clip(target, frames, recipe="skin_cross_section"):
    if recipe in {"spoolie_macro", "paired_spoolies"}:
        source = target.parent / "product"
        source_frames = max(2, math.ceil(frames * 8 / 30))
        command(["blender", "-b", "-noaudio", "--threads", "3", "--python-exit-code", "1",
                 "-P", str(ROOT / "scripts/cinematic_preview_props.py"), "--", str(source),
                 str(source_frames), recipe], cwd=ROOT, log=target.parent / "product.log", isolated=True)
        _encode(["-framerate", "8", "-i", str(source / "product-%04d.png")], target, frames)
        return
    # Preserve the pilot's 12-frame sequence per second as the output camera rate.
    source = target.parent / "blender"
    render_skin_frames(source, max(2, math.ceil(frames * 12 / 30)), 216, isolated=True)
    _encode(["-framerate", "12", "-i", str(source / "skin-%04d.png")], target, frames)


def three_clip(target, frames, browser, recipe, title):
    source = target.parent / "three.mp4"
    if recipe == "skin_barrier":
        composition, props = "BeautySkinBarrier", {"kind": "barrier", "continuous": True}
        native_fps = 24
    elif recipe == "kil_zarf":
        composition, props, native_fps = "ArchiveEnvelope", {}, 30
    else:
        composition, props = "History3DPreview", {"kind": recipe, "title": title, "labels": []}
        native_fps = 30
    native_frames = min(192, max(2, math.ceil(frames * native_fps / 30))) if native_fps == 24 else frames
    args = [str(ROOT / "node_modules/.bin/remotion"), "render", "remotion/index.tsx", composition, str(source),
            "--props", json.dumps(props, ensure_ascii=False), f"--frames=0-{native_frames - 1}", "--codec=h264",
            "--crf=17", "--concurrency=2", "--gl=swangle", "--muted", "--license-key=free-license",
            f"--browser-executable={browser}", "--log=error"]
    command(args, cwd=ROOT, log=target.parent / "three.log", isolated=True)
    _encode(["-i", str(source)], target, frames, rate=min(1, native_frames * 30 / (frames * native_fps)))


def hyperframes_clip(target, frames, browser, brand, title, *, language, look, photo=None):
    output, result = render_collage(brand, title, max(frames, 6) / 30, target.parent / "hyperframes.mp4",
                                    browser=str(browser), full_bleed=True, language=language, look=look, photo=photo)
    if not output:
        raise RuntimeError("HyperFrames: " + result["reason"])
    _encode(["-i", str(output)], target, frames)


def depth_receipt(row):
    """Translate the reviewed 15G still receipt into the existing model contract."""
    license_name = row.get("license")
    return {"commercial_use_reviewed": (row.get("preview_frame_reviewed") is True
                                        and license_name in COMMERCIAL_LICENSES),
            "license": license_name, "source": row.get("original_page"),
            "attribution": row.get("attribution"), "sha256": row.get("delivered_sha256")}


def verified_model_sha256(model):
    depth_model(model)
    return DEPTH_MODEL_SHA256


def depth_layers(folder, source, receipt, model):
    folder.mkdir()
    depth = folder / "depth.png"
    report = estimate_depth(source, receipt, model, depth)
    result = prepare_parallax(source, receipt, depth, report, folder / "layers")
    return depth, [(folder / "layers" / item["name"], item["travel_px"]) for item in result["layers"]]


def checked_clip(path, frames):
    info = subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(path)],
                                   text=True, timeout=20)
    rows = json.loads(info)["streams"]
    if len(rows) != 1:
        raise ValueError("Expected a silent scene insert")
    video = rows[0]
    if (video.get("codec_name"), video.get("width"), video.get("height"), video.get("avg_frame_rate"),
            video.get("nb_frames")) != ("h264", 1080, 1920, "30/1", str(frames)):
        raise ValueError("Scene insert does not match its frame contract")
