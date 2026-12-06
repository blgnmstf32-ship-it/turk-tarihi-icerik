"""Prepare audited local scene layers and record only verified outputs."""
from __future__ import annotations

from importlib.util import find_spec
import json
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory
from time import perf_counter

from scripts import capacity_15b, cinematic_engines as engines, scene_director
from scripts.motion_toolkit import select_opening_effect

REMOTION = "media:remotion"
FFMPEG = "media:ffmpeg"
GSAP = "media:gsap"
DEPTH = "motion:depth-small"
SPATIAL = {"media:blender", "media:three-js"}
FPS = 30


def reframe_stock(source, target, *, frames, rate, focus, offset=0, grade="standard"):
    """Produce a full-bleed vertical stock layer without its original audio."""
    if (not isinstance(frames, int) or not 1 <= frames <= 2250 or not .05 <= rate <= 1 or
            len(focus) != 2 or any(not 0 <= value <= 100 for value in focus)):
        raise ValueError("Invalid stock scene geometry or duration")
    x, y = (value / 100 for value in focus)
    color = ("colorbalance=rm=.028:bm=.024:rh=.016:bh=.016,eq=contrast=1.07:saturation=.79:brightness=.008"
             if grade == "rose" else "eq=contrast=1.045:saturation=0.95")
    filters = (
        f"setpts=(PTS-STARTPTS)/{rate:.8f},fps={FPS},"
        f"scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920:(iw-ow)*{x:.3f}:(ih-oh)*{y:.3f},"
        f"setsar=1,{color},tpad=stop_mode=clone:stop=2"
    )
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-threads", "2", "-ss", str(offset), "-i", str(source),
                    "-filter_threads", "2", "-vf", filters, "-an", "-frames:v", str(frames),
                    "-c:v", "libx264", "-threads", "2", "-preset", "veryfast", "-crf", "17",
                    "-pix_fmt", "yuv420p", str(target)], check=True, timeout=120)
    engines.checked_clip(target, frames)


def _render_video(engine, output, shot, route, *, brand, presentation, public, browser, photo=None):
    frames = shot["end"] - shot["start"]
    if engine == FFMPEG:
        reframe_stock(public / shot["footage"], output, frames=frames, rate=shot["rate"], focus=shot["focus"],
                      offset=shot.get("offset", 0), grade=shot.get("grade", "standard"))
        return
    if engine == "media:blender":
        engines.blender_clip(output, frames, route["recipe"])
    elif engine == "media:three-js":
        engines.three_clip(output, frames, browser, route["recipe"], shot["title"])
    elif engine == "media:hyperframes":
        engines.hyperframes_clip(output, frames, browser, brand, shot["title"],
                                 language=presentation.get("language", "tr"), look=presentation.get("look"), photo=photo)
    else:
        raise ValueError("No local scene video binding")
    engines.checked_clip(output, frames)


def _artifact(path, root):
    return {"path": path.relative_to(root).as_posix(), "sha256": capacity_15b.digest(path)}


def _cached(directory, signature):
    try:
        receipt = scene_director._read(directory / "receipt.json")
        if receipt["signature"] != signature or not receipt["artifacts"]:
            return None
        for item in receipt["artifacts"]:
            path = directory / item["path"]
            if Path(item["path"]).name != item["path"] or capacity_15b.digest(path) != item["sha256"]:
                return None
        return receipt
    except (OSError, ValueError, KeyError, TypeError):
        return None


def _render_layer(plan, shot, route, public, evidence, meter, *, browser, model, licenses):
    engine = route["primary"]
    source = shot["footage"] or shot["image"] or shot.get("collagePhoto")
    source_receipt = licenses.get(source, {})
    signature = scene_director._digest({"revision": 1, "engine": engine, "recipe": route["recipe"],
                                      "shot": shot, "source": source_receipt, "brand": plan["brand"],
                                      "presentation": plan.get("presentation", {}),
                                      "model": engines.verified_model_sha256(model) if engine == DEPTH else None})
    folder = evidence / shot["id"] / signature
    previous = _cached(folder, signature)
    if previous:
        timing, artifacts = previous["wall_seconds"], previous["artifacts"]
    else:
        folder.mkdir(parents=True, exist_ok=True)

        def execute(work):
            if engine == DEPTH:
                plane, layers = engines.depth_layers(work / "depth", public / shot["image"],
                                                     engines.depth_receipt(source_receipt), model)
                return [(plane, 0), *layers]
            target = work / "layer.mp4"
            photo = ((public / shot["collagePhoto"], engines.depth_receipt(source_receipt))
                     if shot.get("collagePhoto") else None)
            _render_video(engine, target, shot, route, brand=plan["brand"], photo=photo,
                          presentation=plan.get("presentation", {}), public=public, browser=browser)
            return [(target, 0)]

        with TemporaryDirectory(dir=folder) as directory:
            start = perf_counter()
            paths = meter.measure(f'{shot["id"]}_{engine.split(":")[1]}', execute, Path(directory))
            timing = round(perf_counter() - start, 3)
            artifacts = []
            for path, travel in paths:
                saved = folder / path.name
                path.replace(saved)
                artifacts.append({**_artifact(saved, folder), "travel_px": travel})
            scene_director._write(folder / "receipt.json", json.dumps({
                "signature": signature, "wall_seconds": timing, "artifacts": artifacts,
            }, sort_keys=True))
    names = []
    for item in artifacts:
        name = f'{shot["id"]}-{item["path"]}'
        output = public / name
        shutil.copyfile(folder / item["path"], output)
        if capacity_15b.digest(output) != item["sha256"]:
            raise ValueError("Scene artifact changed during copy")
        names.append((name, item["travel_px"]))
    receipt = {"engine": engine, "status": "reused" if previous else "rendered",
                "wall_seconds": 0 if previous else timing, "original_wall_seconds": timing,
                "artifact_sha256": artifacts[0]["sha256"],
                "artifacts": [{**item, "path": (folder / item["path"]).relative_to(evidence).as_posix()}
                              for item in artifacts]}
    if engine == DEPTH:
        shot.update(layers=[{"name": name, "travel": travel} for name, travel in names if travel],
                    label="ARŞİV · TEMSİLÎ DERİNLİK")
    else:
        shot.update(footage=names[0][0], image=None, rate=1, focus=[50, 50])
        if engine != FFMPEG:
            shot.update(label="TEMSİLÎ KOLAJ" if engine == "media:hyperframes" else "TEMSİLÎ CANLANDIRMA",
                        credit=shot.get("credit") or "")
    return receipt


def prepare(plan, shots, assets, licenses, public, meter, *, browser=None, depth_model=None, evidence=None):
    """Prepare each independent shot. Reuse only receipt-bound successful layers."""
    by_id = {scene["id"]: scene for scene in plan["scenes"]}
    if len(by_id) != len(shots) or by_id.keys() != {shot["id"] for shot in shots}:
        raise ValueError("Scene plan and composition differ")
    public.mkdir()
    evidence = evidence or (public.parent / (public.name + "-evidence"))
    evidence.mkdir(parents=True, exist_ok=True)
    paths = {name for shot in shots for name in (shot["image"], shot["footage"], shot.get("collagePhoto")) if name}
    for name in paths:
        row = licenses.get(name)
        # Human-reviewed archive stills, or daily Commons photos whose license and fingerprint were
        # checked automatically (labelled as such; the owner reviews the trial video itself).
        reviewed = row and (row.get("preview_frame_reviewed") or row.get("review") == "automated_commons_license")
        if (Path(name).name != name or not reviewed
                or capacity_15b.digest(assets / name) != row.get("delivered_sha256")):
            raise ValueError("Cinematic layer does not match the reviewed media")
        shutil.copyfile(assets / name, public / name)
    available = engines.available(browser)
    if depth_model and Path(depth_model).is_file() and find_spec("onnxruntime"):
        available.add(DEPTH)
    prepared, routes, spatial_used = [], [], 0
    for shot in shots:
        scene_id = shot["id"]
        if not re.fullmatch(r"s[0-9]{2}", scene_id):
            raise ValueError("Invalid daily scene identifier")
        scene = by_id[scene_id]
        topic = plan.get("topic", {})
        # Depth is opt-in and limited to approved archival stills without an evidentiary scale.
        use_depth = bool(depth_model and shot["image"] and scene["kind"] == "flat"
                         and plan["brand"] == "tarih" and scene.get("purpose") == "açılış")
        route = scene_director.cinematic_route(scene, shot, plan["brand"], available=available, topic=topic,
                                               use_depth=use_depth, spatial_budget=spatial_used < 3)
        item = {**shot, "focus": shot.get("focus", [50, 50]), "motion": route["motion"]}
        receipt = {"scene": scene_id, "span": [item["start"], item["end"]], **route,
                   "source": item["footage"] or item["image"] or item.get("collagePhoto"), "executed": []}
        if route["primary"] in engines.VIDEO_ENGINES | {DEPTH}:
            started = perf_counter()
            try:
                receipt["executed"].append(_render_layer(plan, item, route, public, evidence, meter,
                                                        browser=browser, model=depth_model, licenses=licenses))
                spatial_used += route["primary"] in SPATIAL
            except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
                receipt.update(fallback="scene_preparation_failed", failure_type=type(exc).__name__,
                               failed_engine=route["primary"], failed_wall_seconds=round(perf_counter()-started, 3),
                               final_primary=REMOTION)
                item["motion"] = "track" if item["footage"] else "reveal"
        if scene["start_frame"] == 0 and not item["footage"]:
            preset = select_opening_effect(plan["brand"], topic, parallax=bool(item.get("layers")))
            if preset == "lines-reveal":
                item["openingEffect"] = preset
                receipt["local_opening_preset"] = preset
        prepared.append(item)
        routes.append(receipt)
    return prepared, routes


def record_composition(routes, shots, output, *, wall_seconds, root):
    """Call after the compositor returns a verified output, before any repair."""
    artifact = _artifact(output, root)
    for route, shot in zip(routes, shots, strict=True):
        route["executed"].append({"engine": REMOTION, "status": "rendered", "scope": "shared_composition",
                                  "wall_seconds": wall_seconds, "artifacts": [artifact.copy()]})
        if shot["motion"] != "native" or shot["start"] == 0 or shot.get("contextTitle"):
            route["executed"].append({"engine": GSAP, "role": "per_frame_camera_curve",
                                      "status": "embedded_in_remotion", "scope": "shared_composition",
                                      "wall_seconds": wall_seconds, "artifacts": [artifact.copy()]})
    return routes
