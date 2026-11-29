"""Assemble and verify only the two 20-second 15N.1 review clips."""
from __future__ import annotations

import argparse
from dataclasses import dataclass
from hashlib import file_digest, sha256
from itertools import combinations
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from PIL import Image, ImageOps
from scripts import cinematic_visuals, daily_15n_render, pilot_media_measure
from scripts import skill_registry, tool_router, video_quality_lab

FPS, WIDTH, HEIGHT = 30, 1080, 1920
FRAMES = 20 * FPS
BASELINE_HASHES = {
    "tarih": "e6adf191dd38a1986ece6a8a8ba72200900af63bee3a8d569d32b0f791f73adf",
    "bakim": "b462e5db30f6f7d7cb194839189b055637e8dba87d8941597362d58190c00400",
}
BASELINE_FILES = {
    "tarih": "15N_Resit_Tasi_Charon.mp4",
    "bakim": "15N_Gunes_Koruyucu_Etiketi_Sulafat.mp4",
}
NAMES = {
    "tarih": "15N1_Resit_Tasi_20sn.mp4",
    "bakim": "15N1_Gunes_Koruyucu_20sn.mp4",
}
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"


@dataclass(frozen=True)
class Shot:
    first: int
    last: int
    piece: str | None = None
    heading: str = ""
    credit: str = ""
    engines: tuple[str, ...] = ()

    @property
    def frames(self):
        return self.last - self.first


# Reuse the successful opening on both and two inscription spans on history.
PLANS = {
    "tarih": (
        Shot(0, 83),
        Shot(83, 190, "temple", "Ptolemaios dönemi · MÖ 196", "TEMSİLÎ CANLANDIRMA",
             ("media:blender",)),
        Shot(190, 262, "edfu", "Edfu Tapınağı", "MİMARİ ÖRNEK · VYACHESLAV ARGENBERG · CC BY 4.0",
             ("motion:depth-small", "media:three-js")),
        Shot(262, 342),
        Shot(342, 457, "edge", "Kırık üst kenar", "MÜZE ESERİ · BABELSTONE · CC BY-SA 3.0",
             ("media:ffmpeg",)),
        Shot(457, 600),
    ),
    "bakim": (
        Shot(0, 80),
        Shot(80, 210, "macro", engines=("media:hyperframes", "media:gsap")),
        Shot(210, 274, "arm", "Koruma düzeyi", "", ("media:ffmpeg",)),
        Shot(274, 488, "application", "", "", ("media:ffmpeg",)),
        Shot(488, 600, "label", "", "TEMSİLÎ AMBALAJ · GENİŞ SPEKTRUM", ("media:blender",)),
    ),
}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def ff(*args, verbose=False):
    return subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "info" if verbose else "error",
                           *map(str, args)], check=True, timeout=210, capture_output=True)


def ffprobe(path, *args):
    command = ["ffprobe", "-v", "error", *args, "-of", "json", str(path)]
    return json.loads(subprocess.run(command, check=True, timeout=25, capture_output=True).stdout)


def frame_hashes(path, crop=None):
    filters = ["-vf", crop] if crop else []
    data = ff("-threads", 2, "-i", path, "-map", "0:v:0", "-an", *filters,
              "-frames:v", FRAMES, "-f", "framemd5", "-").stdout
    return [line.rsplit(b",", 1)[-1].strip() for line in data.splitlines() if not line.startswith(b"#")]


def packets(path):
    return ffprobe(path, "-select_streams", "a:0", "-show_packets", "-show_data_hash", "sha256",
                   "-show_entries", "packet=pts,dts,duration,size,data_hash:packet_side_data")["packets"]


def picture_filter(shot, work):
    operations = [
        "fps=30", "scale=1080:1920:flags=lanczos", "setsar=1",
    ]
    if shot.piece in ("temple", "label"):
        operations.append("hqdn3d=2.2:1.8:4:3")
    for key, text, font_path, size, y in (
        ("heading", shot.heading, FONT_SERIF, 57, 282),
        ("credit", shot.credit, FONT_BOLD, 23, 237),
    ):
        if text:
            file = work / f"{shot.piece}-{key}.txt"
            file.write_text(text, encoding="utf-8")
            operations.append(f"drawtext=fontfile={font_path}:textfile={file}:x=110:y={y}:"
                              f"fontsize={size}:fontcolor=0xffead1:shadowx=2:shadowy=3:shadowcolor=0x1a110b")
    operations.extend((f"trim=end_frame={shot.frames}", "setpts=N/(30*TB)", "format=yuv420p"))
    return ",".join(operations)


def blender_preview(folder, count, path, kind):
    images = list(folder.glob("frame-*.png"))
    if len(images) != count:
        raise ValueError(f"Incomplete Blender frames for {kind}")
    expected = PLANS["tarih" if kind == "temple" else "bakim"]
    frames = next(shot.frames for shot in expected if shot.piece == kind)
    # Raise the 6 Hz camera sequence to the delivery rate using adjacent samples.
    # The stills are world-space Cycles frames. A straight trim would discard the last sample.
    ff("-framerate", 6, "-i", folder / "frame-%04d.png", "-vf",
       f"framerate=30:scene=100,tpad=stop=7:stop_mode=clone,trim=end_frame={frames}",
       "-an", "-c:v", "libx264", "-threads", 3, "-preset", "veryfast", "-crf", 14, path)


def mask(work):
    ramp = Image.new("L", (1, HEIGHT))
    ramp.putdata([max(0, min(255, round(255 * (1450 - y) / 210))) for y in range(HEIGHT)])
    path = work / "mask.png"
    ramp.resize((WIDTH, HEIGHT)).save(path)
    return path


def trimmed_source(shot, brand, asset, generated, work):
    if shot.piece == "macro":
        return generated / "hyper.mp4"
    if shot.piece in ("temple", "label"):
        folder, count = ("temple-pass", 20) if shot.piece == "temple" else ("product-pass", 24)
        out = work / f"{shot.piece}.mp4"
        blender_preview(generated / folder, count, out, shot.piece)
        return out
    if shot.piece in ("arm", "application"):
        out = work / f"{shot.piece}.mp4"
        rate, focus, offset = (.72, (32, 52), .04) if shot.piece == "arm" else (.97, (50, 45), .26)
        cinematic_visuals.reframe_stock(asset / f"{shot.piece}.mp4", out, frames=shot.frames,
                                        rate=rate, focus=focus, offset=offset)
        return out
    if shot.piece == "edfu":
        out = work / "edfu.mp4"
        ff("-framerate", 15, "-start_number", 0, "-i", generated / "archive-mesh/frame-%04d.jpg",
           "-vf", "framerate=30:scene=100,tpad=stop=6:stop_mode=clone", "-frames:v", shot.frames,
           "-an", "-c:v", "libx264", "-threads", 3, "-preset", "veryfast", "-crf", 15, out)
        return out
    if shot.piece == "edge":
        source = asset / "rosetta-side.jpg"
        approved = daily_15n_render.director._read(daily_15n_render.ASSETS)["side"]
        if digest(source) != approved["sha256"]:
            raise ValueError("The archive original changed")
        picture = work / "edge.jpg"
        with Image.open(source) as opened:
            crop = ImageOps.exif_transpose(opened).crop((38, 78, 1740, 1890))
            ImageOps.fit(crop, (WIDTH, HEIGHT), Image.Resampling.LANCZOS,
                         centering=(.65, .45)).save(picture, quality=95)
        out = work / "edge.mp4"
        ff("-i", picture, "-vf",
           f"scale=2160:3840,zoompan=z='1.025+.105*on/{shot.frames - 1}':"
           "x='(iw-iw/zoom)*0.54':y='(ih-ih/zoom)*0.18':"
           f"d={shot.frames}:s=1080x1920:fps=30,"
           "eq=contrast=1.055:brightness=-.022:saturation=.80",
           "-an", "-frames:v", shot.frames, "-c:v", "libx264", "-threads", 3, "-crf", 14, out)
        return out
    raise ValueError(f"Unknown 15N.1 insert in {brand}")


def overlay_source(shot, source, file, alpha, work, out):
    filters = (
        f"[0:v]trim=start_frame={shot.first}:end_frame={shot.last},setpts=N/(30*TB)[base];"
        f"[1:v]{picture_filter(shot, work)}[new];"
        "[2:v]format=gray[alpha];[new][alpha]alphamerge[picture];"
        "[base][picture]overlay=0:0:shortest=1:format=yuv420[v]"
    )
    ff("-threads", 2, "-i", source, "-threads", 2, "-i", file, "-loop", 1, "-framerate", 30,
       "-i", alpha, "-filter_complex_threads", 2, "-filter_complex", filters,
       "-map", "[v]", "-an", "-r", FPS, "-fps_mode", "cfr", "-c:v", "libx264",
       "-threads", 3, "-preset", "veryfast", "-qp", 0, "-frames:v", shot.frames, out)
    stream, = ffprobe(out, "-select_streams", "v:0", "-show_streams")["streams"]
    if int(stream["nb_frames"]) != shot.frames:
        raise ValueError(f"Frame count differs in {shot.piece}")


def splice(source, prepared, master):
    inputs = ["-threads", 2, "-i", source]
    filters, names = [], []
    for index, (shot, path) in enumerate(prepared):
        name = f"span{index}"
        if path:
            stream = len([entry for entry in inputs if entry == "-i"])
            inputs += ["-threads", 2, "-i", path]
            segment = f"[{stream}:v]trim=end_frame={shot.frames}"
        else:
            segment = f"[0:v]trim=start_frame={shot.first}:end_frame={shot.last}"
        filters.append(segment + f",setpts=N/(30*TB)[{name}]")
        names.append(f"[{name}]")
    filters.append("".join(names) + f"concat=n={len(names)}:v=1:a=0[v]")
    ff(*inputs, "-filter_complex_threads", 2, "-filter_complex", ";".join(filters),
       "-map", "[v]", "-map", "0:a:0", "-c:a", "copy",
       "-bsf:a", r"setts=duration=min(DURATION\,960000-PTS)", "-c:v", "libx264", "-threads", 4,
       "-preset", "veryfast", "-qp", 0, "-pix_fmt", "yuv420p", "-r", FPS, "-fps_mode", "cfr",
       "-t", "20", "-movflags", "+faststart", master)


def daily_binding(engine, brand):
    if engine == "media:blender" and brand == "tarih":
        # The reviewed Blender entry has beauty assignments. This authored history
        # insert is reviewed locally by History Visuals and leaves daily roles intact.
        return {"id": engine, "daily_binding_status": "no_history_expert_binding",
                "preview_entrypoint": "scripts/preview_15n1/blender_scene.py:temple"}
    return tool_router.cinematic_binding(engine, brand)


def prepare_output(brand, source, assets, generated, out, work):
    catalog = read(Path(__file__).parents[2] / "data" / "daily_15n1_assets.json")["assets"]
    for name, record in catalog.items():
        if record["brand"] == brand and digest(assets / name) != record["sha256"]:
            raise ValueError(f"The reviewed archive or stock asset changed: {name}")
    if digest(source) != BASELINE_HASHES[brand]:
        raise ValueError("The approved 15N source file fingerprint differs")
    shots = PLANS[brand]
    if [0, *(shot.last for shot in shots[:-1])] != [shot.first for shot in shots] or shots[-1].last != FRAMES:
        raise ValueError("Preview exceeds the fixed approved range")
    alpha = mask(work)
    parts, inserts = [], []
    for shot in shots:
        part = None
        if shot.piece:
            print(brand, shot.piece, flush=True)
            part = work / f"{shot.piece}-composite.mp4"
            raw = trimmed_source(shot, brand, assets, generated, work)
            overlay_source(shot, source, raw, alpha, work, part)
            inserts.append({
                "scene": shot.piece, "frames": [shot.first, shot.last],
                "prepared_visual_sha256": digest(raw), "composite_sha256": digest(part),
                "engines": list(shot.engines),
                "existing_bindings": [daily_binding(engine, brand) for engine in shot.engines],
            })
        parts.append((shot, part))
    master = generated / f"15n1-{brand}-master.mp4"
    splice(source, parts, master)
    original, updated = frame_hashes(source), frame_hashes(master)
    if len(original) != FRAMES or len(updated) != FRAMES:
        raise ValueError("Preview must contain exactly 600 decoded frames")
    original_caption = frame_hashes(source, "crop=1080:470:0:1450")
    final_caption = frame_hashes(master, "crop=1080:470:0:1450")
    if original_caption != final_caption:
        raise ValueError("An original burned-in subtitle frame changed")
    for shot, replacement in parts:
        actual = updated[shot.first:shot.last]
        expected = frame_hashes(replacement) if replacement else original[shot.first:shot.last]
        if actual != expected:
            raise ValueError("The patch or preserved scene is shifted or altered")
    ff("-threads", 3, "-i", master, "-map", "0:v:0", "-map", "0:a:0", "-c:a", "copy",
       "-c:v", "libx264", "-threads", 4, "-preset", "veryfast", "-crf", 17,
       "-profile:v", "high", "-level:v", "4.2", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out)
    original_audio, preview_audio = packets(source), packets(out)
    # Include the priming packet and compare original AAC payload and timestamp for the full prefix.
    prefix = original_audio[:len(preview_audio)]
    expected_last = {**prefix[-1], "duration": 960_000 - prefix[-1]["pts"]}
    if (preview_audio[:-1] != prefix[:-1] or preview_audio[-1] != expected_last
            or preview_audio != packets(master)):
        raise ValueError("The preview modified the original AAC payload or packet timestamps")
    return {"master_sha256": digest(master), "preview_sha256": digest(out), "original_sha256": digest(source),
            "unchanged_picture_frames_in_master": sum(shot.frames for shot in shots if not shot.piece),
            "identical_caption_band_frames_in_master": FRAMES, "original_aac_packets": len(preview_audio),
            "original_aac_packet_sequence_sha256": sha256(json.dumps(preview_audio, sort_keys=True).encode()).hexdigest(),
            "inserts": inserts}


def samples(brand, output):
    import cv2
    import numpy as np

    info = ffprobe(output, "-show_streams", "-show_format")
    picture, audio = info["streams"]
    if (picture["codec_name"], picture["width"], picture["height"], picture["avg_frame_rate"],
            int(picture["nb_frames"]), audio["codec_name"]) != ("h264", WIDTH, HEIGHT, "30/1", FRAMES, "aac"):
        raise ValueError("The preview file has an unexpected media format")
    if (float(info["format"]["duration"]), float(picture["duration"]), float(audio["duration"])) != (20,20,20):
        raise ValueError("The 20-second preview boundary is not exact")
    checks = video_quality_lab._frame_health(output, FRAMES, FPS)
    capture = cv2.VideoCapture(str(output))
    cv2.setNumThreads(2)
    picked, scene_motion = [], []
    try:
        for shot in PLANS[brand]:
            samples = []
            for offset in (.22, .5, .78):
                capture.set(cv2.CAP_PROP_POS_FRAMES, shot.first + round((shot.frames - 1) * offset))
                ok, frame = capture.read()
                if not ok:
                    raise ValueError("Missing a scene sample")
                samples.append(cv2.resize(frame, (270, 480), interpolation=cv2.INTER_AREA)[49:358])
            scene_motion.append(round(float(np.mean(cv2.absdiff(samples[0], samples[-1]))) / 255, 5))
            picture_plane = cv2.cvtColor(samples[1], cv2.COLOR_BGR2GRAY)
            picked.append(pilot_media_measure._hash(picture_plane, cv2))
    finally:
        capture.release()
    distances = [(a ^ b).bit_count() for a, b in combinations(picked, 2)]
    if any(row.get("candidate") for rows in checks.values() for row in rows) or min(distances) < 6:
        raise ValueError(f"Black, freeze or near-duplicate candidate in {brand}: {checks}, {min(distances)}")
    return {"frames": FRAMES, "seconds": float(picture["duration"]), "file_seconds": float(info["format"]["duration"]),
            "resolution": [WIDTH, HEIGHT], "fps": FPS, "frame_detectors": checks,
            "visual_min_hamming": min(distances), "scene_motion_fraction": scene_motion,
            "scene_count": len(picked), "human_approval_required": True}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("brand", choices=PLANS)
    for name in ("baseline", "assets", "generated", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args(argv)
    assets, generated, output = [path.resolve() for path in (args.assets, args.generated, args.output)]
    output.mkdir(exist_ok=True, parents=True)
    source = args.baseline.resolve() / BASELINE_FILES[args.brand]
    registered = set(skill_registry.registry_view()["entries"])
    needed = {engine for shot in PLANS[args.brand] for engine in shot.engines}
    if len(registered) != 175 or not needed <= registered:
        raise ValueError(f"Registry contract changed: {needed - registered}")
    target = output / NAMES[args.brand]
    with TemporaryDirectory(prefix="preview-parts-", dir=generated) as directory:
        receipt = prepare_output(args.brand, source, assets, generated, target, Path(directory))
    receipt["technical"] = samples(args.brand, target)
    write(generated / f"15n1-{args.brand}-receipt.json", receipt)
    print(args.brand, receipt["technical"], flush=True)


if __name__ == "__main__":
    main()
