"""Create two frame-bounded, source-locked 15N.2 full-length review edits."""
from __future__ import annotations

import argparse
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path
import subprocess
import tempfile

from PIL import Image, ImageDraw, ImageFont, ImageOps

from scripts import daily_15n_render, pilot_media_measure, viewer_retention, video_quality_lab
from scripts.preview_15n1.build import BASELINE_FILES, BASELINE_HASHES, ff, ffprobe, digest, packets, read, write

ROOT = Path(__file__).resolve().parents[2]
WIDTH, HEIGHT, FPS = 1080, 1920, 30
PREVIEW = {
    "tarih": ("15N1_Resit_Tasi_20sn.mp4", "c48b1048bed0ced47e2d94ad803f186e2e0211005ca2d0535b5620fef7dced61"),
    "bakim": ("15N1_Gunes_Koruyucu_20sn.mp4", "0d73f1a3c44d299511773b749acfadff77e2241af3012dff4c8f68d70bbd1822"),
}
NAMES = {"tarih":"15N2_Resit_Tasi_Charon.mp4", "bakim":"15N2_Gunes_Koruyucu_Sulafat.mp4"}
ARCHIVE_CREDITS = {
    "front": "REŞİT TAŞI  ·  KEN ECKERT  ·  CC BY-SA 4.0",
    "side": "REŞİT TAŞI  ·  BABELSTONE  ·  CC BY-SA 3.0",
    "fort": "GÜNÜMÜZ FOTOĞRAFI  ·  ALEXGUIDE  ·  CC BY-SA 4.0",
    "canopus": "KAHİRE MISIR MÜZESİ  ·  DIVERDAVE  ·  CC BY-SA 4.0",
    "champollion": "LÉON COGNIET  ·  1831  ·  KAMU MALI",
    "gallery": "HANS HILLEWAERT  ·  CC BY-SA 2.5",
}
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"


@dataclass(frozen=True)
class Shot:
    first: int
    last: int
    source: str
    title: str = ""
    detail: str = ""
    seek: float = 0.0
    focus: tuple[float, float] = (.5,.5)
    speed: float = 1.0
    mode: str = "stock"
    crop: tuple[float, float, float, float] | None = None

    @property
    def length(self):
        return self.last - self.first


# Every overlay begins at a source-bound sentence or an authored visual pivot.
PLANS = {
    "tarih": (
        Shot(0,83,"side","@hook",mode="photo",focus=(.57,.37)),
        Shot(83,190,"preview",mode="keep"),
        Shot(190,262,"preview",mode="keep"),
        Shot(262,342,"preview",mode="keep"),
        Shot(342,457,"preview",mode="keep"),
        Shot(457,600,"preview",mode="keep"),
        Shot(600,642,"baseline",mode="keep"),
        Shot(642,777,"baseline",mode="keep"),
        Shot(777,877,"front","Aynı karar\nfarklı yazılar",mode="photo",focus=(.53,.68),
             crop=(.14,.26,.97,.81)),
        Shot(877,1082,"side","Üç yazı\nİki dil","Mısır dili ve Yunanca",mode="photo",
             focus=(.68,.42),crop=(.05,.25,.97,.93)),
        Shot(1082,1326,"baseline",mode="keep"),
        Shot(1326,1479,"fort","Reşit · 1799",mode="mesh"),
        Shot(1479,1595,"canopus","Kanopos Kararnamesi","Başka bir çok yazılı eser",mode="photo",focus=(.5,.32)),
        Shot(1595,1715,"champollion","Çözüm yıllar aldı",mode="photo",focus=(.52,.36)),
        Shot(1715,1814,"front","Üç bölümü\nayırabilir misin?",mode="photo",focus=(.54,.40)),
        Shot(1814,1939,"gallery","British Museum\nEA24","Nesne kaydı ve sergi rehberi",mode="photo",focus=(.43,.56)),
    ),
    "bakim": (
        Shot(0,80,"pool","@hook",seek=.25,focus=(.53,.47)),
        Shot(80,210,"preview",mode="keep"),
        Shot(210,274,"preview",mode="keep"),
        Shot(274,488,"preview",mode="keep"),
        Shot(488,600,"preview",mode="keep"),
        Shot(600,772,"holding","UVA ve UVB","Geniş spektrum",seek=1.5,focus=(.48,.43)),
        Shot(772,884,"splash","Suya dayanıklılık",seek=1.5),
        Shot(884,950,"swim",seek=3.1,focus=(.42,.47)),
        Shot(950,1018,"label40","Suya dayanıklılık testi",mode="blender"),
        Shot(1018,1094,"label80","Suya dayanıklılık testi",mode="blender"),
        Shot(1094,1181,"swim","Yüzme ve terleme",seek=12.2,focus=(.60,.44)),
        Shot(1181,1294,"holding","Yenileme talimatı",seek=5.8,focus=(.55,.50),speed=.94),
        Shot(1294,1435,"reapply",seek=2.0,focus=(.46,.54)),
        Shot(1435,1514,"shade","Gölge",seek=12.2,focus=(.56,.51)),
        Shot(1514,1642,"hat","Şapka ve örtücü giysi",seek=7,focus=(.51,.47)),
        Shot(1642,1744,"storage","Etikette saklama uyarısı",mode="blender"),
        Shot(1744,1854,"pool","Aşırı sıcak ve doğrudan güneş",seek=1.37,focus=(.46,.47),speed=.95),
        Shot(1854,1962,"shoulder","SPF\nGeniş spektrum\nKullanım talimatı",seek=.7,focus=(.51,.45),speed=.94),
        Shot(1962,2086,"stock_texture","Kendi etiketini\nkontrol et",seek=.55,focus=(.50,.51),speed=.94),
    ),
}


def editor_choice(brand):
    profile = daily_15n_render.profile(brand)
    topic = profile["topic"]
    hooks = read(ROOT / "data/daily_15n2_hooks.json")[brand]
    return viewer_retention.plan({**topic, "hook_subject": hooks["subject"], "viewer_hooks": hooks["viewer_hooks"]},
                                 brand, topic["narration"], sources=topic["sources"], fixed_recording=True)


def credit(shot):
    return ARCHIVE_CREDITS.get(shot.source, "TEMSİLÎ ETİKET" if shot.mode == "blender" else "")


def header(path, shot, opening, brand):
    """Put type only where there is a question, a reveal, or an asset credit."""
    title = opening if shot.title == "@hook" else shot.title
    label = credit(shot)
    if not any((title, shot.detail, label)):
        return None
    layer = Image.new("RGBA", (WIDTH, HEIGHT))
    draw = ImageDraw.Draw(layer)
    left = 116
    small = ImageFont.truetype(BOLD, 25)
    variant = SERIF if brand == "tarih" else BOLD
    font = ImageFont.truetype(variant, 68 if shot.title == "@hook" else 58)
    copy = []
    for paragraph in title.splitlines():
        line = ""
        for word in paragraph.split():
            combined = f"{line} {word}".strip()
            if line and draw.textlength(combined, font=font) > 850:
                copy.append(line)
                line = word
            else:
                line = combined
        if line:
            copy.append(line)
    if label:
        draw.text((left,231), label, font=small, fill="#ffefcc", stroke_width=2, stroke_fill="#251b15")
    y = 288 if title else 268
    for line in copy:
        draw.text((left,y), line, font=font, fill="#fff7e6", stroke_width=2, stroke_fill="#261b1a")
        y += font.size + 4
    if shot.detail:
        draw.text((left,y+11), shot.detail, font=ImageFont.truetype(FONT,35),
                  fill="#ffe9c9", stroke_width=2, stroke_fill="#201918")
    layer.save(path)
    return path


def raw_clip(shot, assets, generated, out):
    tail = ["-an", "-frames:v", shot.length, "-c:v", "libx264", "-threads", 3,
            "-preset", "veryfast", "-crf", 16, "-pix_fmt", "yuv420p", out]
    if shot.mode == "stock":
        x,y=shot.focus
        effects=(f"setpts=(PTS-STARTPTS)/{shot.speed},fps=30,scale=1080:1920:force_original_aspect_ratio=increase,"
                 f"crop=1080:1920:(iw-ow)*{x}:(ih-oh)*{y},setsar=1,eq=contrast=1.035:saturation=.92")
        ff("-threads",2,"-ss",shot.seek,"-i",assets/(shot.source+".mp4"),"-filter_threads",2,"-vf",effects,*tail)
    elif shot.mode == "photo":
        photo=out.with_suffix(".jpg")
        with Image.open(assets/(shot.source+".jpg")) as opened:
            image=ImageOps.exif_transpose(opened).convert("RGB")
            if shot.crop:
                image=image.crop(tuple(round(coord*extent) for coord,extent in zip(shot.crop, image.size*2)))
            ImageOps.fit(image, (1296,2304), Image.Resampling.LANCZOS, centering=shot.focus).save(photo,quality=96)
        scale = .17 if shot.title == "@hook" else .11
        motion=(f"scale=2160:3840,zoompan=z='1.035+{scale}*on/{shot.length-1}':"
                "x='(iw-iw/zoom)*.53':y='(ih-ih/zoom)*.40':"
                f"d={shot.length}:s=1080x1920:fps=30,eq=contrast=1.055:saturation=.91")
        ff("-i",photo,"-filter_threads",2,"-vf",motion,*tail)
    elif shot.mode == "mesh":
        ff("-framerate",8,"-start_number",0,"-i",generated/"fort-mesh/frame-%04d.jpg",
           "-vf","framerate=30:scene=100,tpad=stop=4:stop_mode=clone,scale=1080:1920:flags=lanczos",*tail)
    elif shot.mode == "blender":
        effects = "hqdn3d=2.8:2:4.5:3,settb=1/300,setpts=PTS*1.17,framerate=30:scene=100"
        if shot.source == "label80":
            effects += (",scale=1390:2472,rotate=-0.19:fillcolor=0x2d4044,"
                        "crop=1080:1920:220:217,eq=contrast=1.10:brightness=-.034:saturation=.74")
        else:
            effects += ",scale=1080:1920:flags=lanczos"
        ff("-framerate",5,"-i",generated/shot.source/"frame-%04d.png","-vf",effects,*tail)
    else:
        raise ValueError("Unknown scene engine")
    stream,=ffprobe(out,"-select_streams","v:0","-show_streams")["streams"]
    if int(stream["nb_frames"]) != shot.length:
        raise ValueError(f"Scene {shot.source} is shorter than its planned cut")


def soft_caption_shadow(work, *, brighter_background=False):
    """A feathered text-band shadow. Most of the picture remains untouched."""
    import numpy as np

    x=np.arange(WIDTH)
    y=np.arange(HEIGHT)
    cx=np.clip(np.minimum((x-75)/85,(WIDTH-75-x)/85),0,1)
    center, spread, opacity = (1519, 93, 215) if brighter_background else (1527, 78, 164)
    cy=np.exp(-((y-center)/spread)**4) * ((y>1438)&(y<1626))
    alpha=(opacity*cy[:,None]*cx[None,:]).astype("uint8")
    layer=Image.new("RGBA",(WIDTH,HEIGHT),(19,15,13))
    layer.putalpha(Image.fromarray(alpha))
    path=work/("caption-shadow-bright.png" if brighter_background else "caption-shadow.png")
    layer.save(path)
    return path


def picture_patch(shot, baseline, raw, heading, shadow, target):
    filters=[
        f"[0:v]trim=start_frame={shot.first}:end_frame={shot.last},setpts=N/(30*TB),"
        "crop=1080:176:0:1444,format=yuva420p,lumakey=threshold=.13:tolerance=.20:softness=.24[glyph]",
        "[1:v]setpts=N/(30*TB)[source]",
        "[source][2:v]overlay=shortest=1:format=yuv420[under]",
        "[under][glyph]overlay=0:1444:shortest=1:format=yuv420[captioned]",
    ]
    inputs=["-threads",2,"-i",baseline,"-threads",2,"-i",raw,
            "-loop",1,"-framerate",30,"-i",shadow]
    name="captioned"
    if heading:
        inputs.extend(("-loop",1,"-framerate",30,"-i",heading))
        filters.append("[captioned][3:v]overlay=shortest=1:format=yuv420[styled]")
        name="styled"
    ff(*inputs,"-filter_complex_threads",2,"-filter_complex",";".join(filters),
       "-map",f"[{name}]","-an","-c:v","libx264","-threads",3,"-preset","veryfast","-qp",0,
       "-frames:v",shot.length,"-r",30,"-fps_mode","cfr",target)


def split_track(baseline, preview, parts, master):
    """Stream each clip's exact YUV samples into a single fixed-rate encoder.

    Mixing color-tagged stock and prior Rec.709 previews through a concat filter
    can make FFmpeg convert samples in inherited scenes.
    """
    frame_bytes = WIDTH * HEIGHT * 3 // 2
    encoder = ["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "rawvideo", "-pixel_format", "yuv420p",
               "-video_size", f"{WIDTH}x{HEIGHT}", "-framerate", str(FPS), "-i", "pipe:0",
               "-i", str(baseline), "-map", "0:v:0", "-map", "1:a:0", "-c:a", "copy",
               "-c:v", "libx264", "-threads", "4", "-preset", "ultrafast", "-qp", "0",
               "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(master)]
    with tempfile.TemporaryFile() as log, subprocess.Popen(
            encoder, stdin=subprocess.PIPE, stderr=log) as sink:
        try:
            for shot, clip in parts:
                source = clip or (preview if shot.source == "preview" else baseline)
                first = 0 if clip else shot.first
                decoder = ["ffmpeg", "-nostdin", "-v", "error", "-threads", "2", "-i", str(source),
                           "-map", "0:v:0", "-an", "-vf",
                           f"trim=start_frame={first}:end_frame={first + shot.length}",
                           "-pix_fmt", "yuv420p", "-fps_mode", "passthrough", "-f", "rawvideo", "-"]
                byte_count = 0
                with subprocess.Popen(decoder, stdout=subprocess.PIPE, stderr=log) as child:
                    try:
                        while block := child.stdout.read(1024 * 1024):
                            sink.stdin.write(block)
                            byte_count += len(block)
                    finally:
                        child.stdout.close()
                    if child.wait(timeout=35) or byte_count != shot.length * frame_bytes:
                        raise ValueError(f"Lossless splice count mismatch at frame {shot.first}")
            sink.stdin.close()
            if sink.wait(timeout=120):
                raise RuntimeError("Lossless encoder stopped before the last frame")
        except BaseException:
            sink.kill()
            log.seek(0)
            details = log.read().decode(errors="replace").strip()
            if details:
                print(details)
            raise


def frame_hashes(path):
    raw=ff("-threads",2,"-i",path,"-map","0:v:0","-an","-f","framemd5","-").stdout
    return [line.rsplit(b",",1)[-1].strip() for line in raw.splitlines() if not line.startswith(b"#")]


def verify_scopes(parts, baseline, preview, master):
    before, short, after=map(frame_hashes,(baseline,preview,master))
    if len(before)!=len(after):
        raise ValueError("The existing duration was altered")
    for shot,clip in parts:
        if not clip:
            expected=(short if shot.source=="preview" else before)[shot.first:shot.last]
            if after[shot.first:shot.last] != expected:
                raise ValueError(f"A preserved {shot.source} image changed in {shot.first}:{shot.last}")
        elif after[shot.first:shot.last] != frame_hashes(clip):
            raise ValueError("An insert was not placed frame-exactly")


def technical(path, plan):
    import cv2
    import numpy as np

    info=ffprobe(path,"-show_streams","-show_format")
    picture,audio=info["streams"]
    frames=plan[-1].last
    shape=(picture["width"],picture["height"],picture["avg_frame_rate"],int(picture["nb_frames"]))
    if shape!=(WIDTH,HEIGHT,"30/1",frames) or picture["codec_name"]!="h264" or audio["codec_name"]!="aac":
        raise ValueError("Unexpected review delivery format")
    health=video_quality_lab._frame_health(path,frames,FPS)
    cv2.setNumThreads(1)
    reader=cv2.VideoCapture(str(path))
    hashes=[]
    changes=[]
    try:
        for shot in plan:
            pieces=[]
            for fraction in (.16,.5,.83):
                reader.set(cv2.CAP_PROP_POS_FRAMES,shot.first+round((shot.length-1)*fraction))
                present,frame=reader.read()
                if not present:
                    raise ValueError("Missing measured plan frame")
                pieces.append(cv2.cvtColor(cv2.resize(frame,(270,480),interpolation=cv2.INTER_AREA)[72:356],
                                            cv2.COLOR_BGR2GRAY))
            hashes.append(pilot_media_measure._hash(pieces[1],cv2))
            changes.append(round(float(np.mean(cv2.absdiff(pieces[0],pieces[2]))/255),4))
    finally:
        reader.release()
    # Source-continuous join at frame 600 retains picture on both sides.
    distances=[{"shots":[i,j],"distance":(hashes[i]^hashes[j]).bit_count()}
               for i,j in combinations(range(len(plan)),2)
               if not (j==i+1 and plan[i].mode=="keep" and plan[j].mode=="keep"
                       and plan[i].last==600)]
    repeats=[row for row in distances if row["distance"]<6]
    return {"frame_health":health,"repeated_visual_candidates":repeats,
            "min_hash_distance":min(row["distance"] for row in distances),
            "scenes_sampled":len(plan),"scene_motion":changes,"frames":frames,
            "seconds":round(float(picture["duration"]),4),"resolution":[WIDTH,HEIGHT],"fps":FPS,
            "technical_passed":not any(r.get("candidate") for rows in health.values() for r in rows) and not repeats}


def produce(brand, assets, inputs, generated, out):
    baseline=inputs/BASELINE_FILES[brand]
    preview=inputs/PREVIEW[brand][0]
    if digest(baseline)!=BASELINE_HASHES[brand] or digest(preview)!=PREVIEW[brand][1]:
        raise ValueError("The 15N or 15N.1 source file has changed")
    catalog=read(ROOT/"data/daily_15n2_assets.json")
    shots=PLANS[brand]
    if [0,*(s.last for s in shots[:-1])]!=[s.first for s in shots]:
        raise ValueError("Scene plan has an uncovered range")
    for shot in shots:
        if shot.mode in {"photo","stock","mesh"}:
            name=shot.source+(".mp4" if shot.mode=="stock" else ".jpg")
            if digest(assets/name)!=catalog[name]["sha256"]:
                raise ValueError(f"Unreviewed input {name}")
    decision=editor_choice(brand)
    opening=decision["selected"]
    if opening is None:
        raise ValueError("The editor could not select a defensible opening")
    master=generated/f"15n2-{brand}-master.mp4"
    with tempfile.TemporaryDirectory(prefix=brand+"-work-",dir=generated) as folder:
        work=Path(folder)
        shadow=soft_caption_shadow(work)
        bright_shadow=soft_caption_shadow(work, brighter_background=True)
        parts,receipts=[],[]
        for i,shot in enumerate(shots,1):
            print(brand,i,shot.source,flush=True)
            clip=None
            row={"first":shot.first,"last":shot.last,"source":shot.source,"method":shot.mode}
            if shot.mode!="keep":
                raw,clip=work/f"raw-{i}.mp4",work/f"insert-{i}.mp4"
                raw_clip(shot,assets,generated,raw)
                layer=header(work/f"title-{i}.png",shot,opening["line"],brand)
                picture_patch(shot,baseline,raw,layer,
                              bright_shadow if shot.source == "holding" else shadow,clip)
                row.update(raw_sha256=digest(raw),composite_sha256=digest(clip))
            parts.append((shot,clip))
            receipts.append(row)
        split_track(baseline,preview,parts,master)
        print(brand,"verify preservation",flush=True)
        verify_scopes(parts,baseline,preview,master)
    target=out/NAMES[brand]
    ff("-threads",3,"-i",master,"-c:v","libx264","-threads",4,"-preset","veryfast","-crf",17,
       "-profile:v","high","-level:v","4.2","-pix_fmt","yuv420p","-c:a","copy","-movflags","+faststart",target)
    original=packets(baseline)
    if not original or not (original==packets(master)==packets(target)):
        raise ValueError("Original full AAC packets and timing did not survive")
    audit=technical(target,shots)
    report={"preview_sha256":digest(target),"master_sha256":digest(master),"original_sha256":digest(baseline),
            "previous_20_second_preview_sha256":digest(preview),"original_aac_packets":len(original),
            "opening":decision,"retained_picture_frames_lossless":sum(s.length for s in shots if s.mode=="keep"),
            "shots":receipts,"technical":audit,"human_approval_required":True}
    write(generated/f"15n2-{brand}-receipt.json",report)
    print(brand,audit,flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("brand",choices=PLANS)
    for name in ("assets","inputs","generated","out"):
        parser.add_argument("--"+name,type=Path,required=True)
    a=parser.parse_args()
    produce(a.brand,*(getattr(a,x).resolve() for x in ("assets","inputs","generated","out")))


if __name__=="__main__":
    main()
