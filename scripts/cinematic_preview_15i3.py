"""Two bounded cinema workprints from checked 15G receipts and recordings."""
from __future__ import annotations

import argparse
import math
from hashlib import sha256
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from scripts import audio_bed, cinematic_visuals, render_capacity_15g as daily, video_quality_lab as lab
from scripts.final_media_qa import Measurements, checked_frame_video
from scripts.skill_registry import registry_view

FPS = 30
FRAMES = 600
TOPICS = {
    "history": ("kultepe-kil-borc-kaydi", 69, 20, "Kultepe"),
    "beauty": ("goz-makyaji-aplikatoru", 0, 20, "Goz_Aplikatoru"),
}


def ff(*args, timeout=150):
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *map(str, args)], check=True, timeout=timeout)


def verify_inputs(root, name, key):
    source = root / name
    files = {name: daily.director._read(source / f"{name}.json") for name in
             ("STATUS", "SCENE_PLAN", "CAPTION_ALIGNMENT", "SOURCE_RECEIPTS", "ATTRIBUTION", "TTS_TAKE", "VIDEO_QUALITY_LAB")}
    status, take, plan = (files[name] for name in ("STATUS", "TTS_TAKE", "SCENE_PLAN"))
    voice = root / "voices" / (key + ".wav")
    original = source / "REVIEW_REQUIRED_REEL.mp4"
    receipt = daily.director._read(root / "voices/TTS_REPORT.json")
    lines = [row["narration"]["text"] for row in plan["scenes"]]
    if (not status["passed"] or status["instagram_published"] or status["topic"] != key or plan["topic"]["id"] != key
            or daily.batch.digest(original) != status["video_sha256"]
            or files["VIDEO_QUALITY_LAB"]["asset_sha256"] != status["video_sha256"] or take not in receipt["takes"]
            or take["status"] != "recorded" or take["voice"] != daily.director.VOICES[plan["brand"]]
            or daily.batch.digest(voice) != take["audio_sha256"]
            or sha256("\n".join(lines).encode()).hexdigest() != take["script_sha256"]
            or receipt["free_project_confirmation"] != "owner_verified_and_runner_matched"):
        raise ValueError("The 15G delivery, approved script and narration need matching receipts")
    return files, voice, original


def cropped_cues(cues, start_frame):
    start, end = start_frame / FPS, (start_frame + FRAMES) / FPS
    if any(row["start"] < start < row["end"] or row["start"] < end < row["end"] for row in cues):
        raise ValueError("The excerpt would interrupt an approved cue")
    return [{**row, "start": round(row["start"] - start, 8), "end": round(row["end"] - start, 8),
             "wordStarts": [round(mark - start, 8) for mark in row["wordStarts"]]}
            for row in cues if start <= row["start"] < end]


def approved_alignment(archive, start_frame):
    """Carry measured speech anchors through a sample-exact approved recording trim."""
    start,end = start_frame/FPS, (start_frame+FRAMES)/FPS
    historic = archive["VIDEO_QUALITY_LAB"]["actual"]["cue_matches"]
    offsets = []
    for cue, match in zip(archive["CAPTION_ALIGNMENT"], historic, strict=True):
        if start <= cue["start"] < end:
            if match["spoken_start"] is None:
                raise ValueError("The source cue has no archived speech anchor")
            frame = math.ceil(round((cue["start"]-start)*FPS,8))
            offsets.append(round(abs(frame/FPS+start-match["spoken_start"])*1000,2))
    if not offsets or max(offsets)>350:
        raise ValueError("Approved subtitle anchors exceed the existing sync gate")
    return {"kind":"archived_speech_anchor_same_wav_trimmed_and_frame_quantized",
            "max_offset_ms":max(offsets),"per_cue_ms":offsets}


def archival_plate(source, output, *, macro=False):
    """Use the actual tablet pixels. Replace only the studio backdrop."""
    with Image.open(source) as original:
        image = original.convert("RGB")
    pixels = np.asarray(image).astype(np.int16)
    chroma = (pixels[:, :, 0] - pixels[:, :, 2]) > 24
    alpha = Image.fromarray((chroma * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.MinFilter(7))
    ImageDraw.floodfill(alpha, (0, 0), 96)
    alpha = alpha.point(lambda value: 0 if value == 96 else 255).filter(ImageFilter.GaussianBlur(1.15))
    box = alpha.getbbox()
    if not box or not (.10 < alpha.histogram()[255] / (image.width * image.height) < .65):
        raise ValueError("Could not isolate the reviewed clay tablet from its neutral backdrop")
    image = image.crop(box)
    image.putalpha(alpha.crop(box))
    width = 1410 if macro else 895
    image = image.resize((width, round(width * image.height / image.width)), Image.Resampling.LANCZOS)
    if macro:
        image = image.rotate(9, Image.Resampling.BICUBIC, expand=True)
    yy, xx = np.ogrid[:1920,:1080]
    light = np.exp(-((xx-320)/700)**2 - ((yy-680)/950)**2)
    grain = np.random.default_rng(1551).normal(0, .85, (1920,1080))
    rgb = np.stack([channel + strength * light + grain for channel, strength in ((16,53),(13,31),(12,23))], axis=-1)
    stage = Image.fromarray(np.uint8(np.clip(rgb,0,255))).convert("RGBA")
    x, y = (-238, 343) if macro else (92, 460)
    shadow = Image.new("RGBA", stage.size)
    ink = Image.new("RGBA",image.size,(0,0,0,155))
    ink.putalpha(image.getchannel("A"))
    shadow.paste(ink,(x+33,y+47))
    stage.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(43)))
    stage.alpha_composite(image,(x,y))
    stage.convert("RGB").save(output, quality=95)


def source_assets(root, out, name, original_licenses):
    source = root / ("assets-" + name)
    delivered = daily.director._read(source / "ATTRIBUTION.json")
    assets = out / "assets"
    assets.mkdir(exist_ok=True)
    for name_key, row in delivered.items():
        previous = original_licenses[name_key]
        exact = row["delivered_sha256"] == previous["delivered_sha256"]
        if (row["original_page"] != previous["original_page"] or row["license"] != previous["license"]
                or (not exact and name_key != "kultepe-kapanis.jpg")
                or daily.batch.digest(source / name_key) != row["delivered_sha256"]):
            raise ValueError("Preview media diverges from the original rights receipt")
        shutil.copyfile(source / name_key, assets / name_key)
        row["matches_15g_delivery_sha256"] = exact
    if name == "history":
        original = assets / "kultepe-kapanis.jpg"
        for derivative, macro in (("tablet-portrait.jpg", False), ("tablet-inscription.jpg", True)):
            asset = assets / derivative
            archival_plate(original, asset, macro=macro)
            delivered[derivative] = {**delivered[original.name],
                "parent_sha256": daily.batch.digest(original), "delivered_sha256": daily.batch.digest(asset),
                "treatment": "original tablet pixels with replaced neutral backdrop and editorial crop"}
    return assets, delivered


def direction(plan, name):
    brand = plan["brand"]
    if name == "history":
        cuts = [0, 132, 222, 424, 600]
        recipe = [
            ("flat","media:remotion","tablet-portrait.jpg",None,"Bir borcun kapanışı","THE MET · 66.245.16a",None),
            ("collage","media:hyperframes",None,None,"Kültepe?","OLASI BULUNTU YERİ",None),
            ("flat","media:remotion","tablet-inscription.jpg",None,"Gümüş borcu","THE MET · 66.245.16a",None),
            ("mechanism","media:three-js",None,None,"Kil zarf","TEMSİLÎ KİL ZARF",None),
        ]
    else:
        cuts = [0, 55, 235, 418, 600]
        recipe = [
            ("macro","media:blender",None,None,"Aplikatörün temiz mi?","TEMSİLÎ ÜRÜN · 3B",None),
            ("motion","media:remotion",None,"makyaj-fircalari.mp4","Etiketi oku","STOK · TEMSİLÎ UYGULAMA",(.20,.95,35)),
            ("motion","media:remotion",None,"makyaj-fircalari.mp4","Temiz uç kullan","STOK · TEMSİLÎ UYGULAMA",(3.12,.60,77)),
            ("macro","media:blender",None,None,"Kişisel tut","TEMSİLÎ ÜRÜN · 3B",None),
        ]
    scenes, shots = [], []
    for i, (kind, engine, image, footage, title, label, stock) in enumerate(recipe):
        first, end = cuts[i:i+2]
        old_index = (1,1,2,3)[i] if name == "history" else i
        old = plan["scenes"][old_index]
        scene = {**old, "id": f"s{i+1:02}", "kind":kind, "start_frame":first, "end_frame":end,
                 "start_seconds":first/FPS, "end_seconds":end/FPS, "purpose":"açılış" if not i else "kanıt_ve_açıklama",
                 "render":{**old["render"], "primary":daily.director._engine(engine, brand, registry_view()["entries"])}}
        shot = dict(id=scene["id"],start=first,end=end,title=title,proof=[],image=image,footage=footage,
                    rate=1,layout=i,label=label,credit="Rachel Claire · Pexels" if footage else "",
                    generatedLabel=label)
        if image is None and footage is None:
            shot["proof"] = [title]
        if stock:
            offset, rate, x = stock
            shot.update(offset=offset, rate=rate, focus=[x,50], grade="rose")
        if name == "beauty" and i == 0:
            shot.update(titleStyle="product")
        if name == "history" and i == 1:
            shot.update(collagePhoto="tablet-inscription.jpg", contextTitle="Kültepe?")
        if name == "history" and i == 3:
            shot.update(recipeRevision=2)
        scenes.append(scene)
        shots.append(shot)
    style = {"ink":"#241916","accent":"#64402c","light":"#ffd6a0"} if name == "history" else {
        "ink":"#281820","accent":"#af667a","light":"#ffe6e9"}
    return {**plan, "scenes":scenes, "duration_frames":FRAMES, "transitions":daily.director._cuts(scenes),
            "presentation":{"look":style,"language":"tr"}}, shots


def editorial_audit(plan, routes, full_plan):
    """Scan all existing entries and all primary roles, with topic filters and no model calls."""
    inventory = registry_view()
    brand = plan["brand"]
    decisions = {i for row in routes for i in (row["requested"], *row["planned"], *row["review_skills"])}
    rows = {}
    for entry, value in inventory["entries"].items():
        roles = [key for key in value["expert_ids"] if key.startswith(brand + ":")]
        state = "other_brand" if not roles else "not_needed_for_this_excerpt"
        if roles and entry in decisions:
            state = "planned_tool" if value["adapter"] else "relevant_guidance"
        rows[entry] = {"decision":state,"matched_roles":roles}
    roles = [{"id":key,"name":value["name"],"matched":len(set(value["entry_ids"]) & decisions)
              if value["brand"]==brand else 0}
             for key,value in inventory["experts"].items() if value["primary"]]
    topic = next(item for item in daily.batch.load()["reels"] if item["id"] == full_plan["topic"]["id"])
    result = daily.review({**topic, "sources":full_plan["sources"], "evidence_boundary":topic["boundary"]},
                          brand, [s["narration"]["text"] for s in full_plan["scenes"]], fixed_recording=True)
    if result["status"] != "passes_edit_index" or result["best"]["total"] < 85:
        raise ValueError("The source-bound editorial score gate failed")
    return {"method":"local_rule_based_editorial_director","entries":rows,"primary_roles":roles,
            "script_plan_score":result["best"]["total"],"model_calls":0,"human_approval_required":True}


def ambience(name, props, path):
    audio_bed.create(20,path,rate=24000)
    with wave.open(str(path),"rb") as stream:
        params = stream.getparams()
        signal = np.frombuffer(stream.readframes(stream.getnframes()),dtype="<i2").astype(float)/32768
    rate = params.framerate
    rng = np.random.default_rng(15153 if name == "history" else 15154)
    if name == "beauty":
        # A restrained, original tonal bed for a product spot.
        t = np.arange(len(signal))/rate
        envelope = np.minimum(t/.25,1)*np.minimum((20-t)/1.1,1)
        signal = .29*signal + .075*envelope*(np.sin(t*2*np.pi*130.81)+.63*np.sin(t*2*np.pi*196))
    for scene in props["shots"]:
        start = round(rate*(scene["start"]/FPS+.035))
        stop = min(start+round(rate*.21),len(signal))
        n = stop-start
        t = np.arange(n)/rate
        texture = np.convolve(rng.normal(size=n),np.hanning(13)/6,mode="same")
        body = np.sin(2*np.pi*t*(115 if name=="history" else 402)*(1-t))
        signal[start:stop] += (.12*texture+.065*body)*np.exp(-24*t)*np.minimum(t/.013,1)
    with wave.open(str(path),"wb") as stream:
        stream.setparams(params)
        stream.writeframes((np.clip(signal,-.95,.95)*32767).astype("<i2").tobytes())


def audio(visual, voice, name, start, props, out, work):
    dry, bed = work/"narrator.wav", work/"bed.wav"
    second = start/FPS
    ff("-i",voice,"-af",f"atrim=start={second:.6f}:duration=20,asetpts=PTS-STARTPTS,"
       "loudnorm=I=-16:TP=-2:LRA=7,afade=t=in:d=0.025,afade=t=out:st=19.96:d=0.04",
       "-ar",48000,"-c:a","pcm_s16le",dry)
    ambience(name,props,bed)
    subprocess.run(daily.audio_mix_command(visual,dry,bed,out),check=True,timeout=100)
    return dry, bed


def comparison(original, target, start, output):
    # Both versions retain the entire 9:16 viewport, in the same order and with their own mix.
    labels = ("15G · ÖNCE","15I.3 · SONRA")
    filters = []
    for i, label in enumerate(labels):
        filters += [f"[{i}:v]setsar=1,fps=30,settb=1/30,setpts=N,drawtext=text='{label}':font=DejaVu Sans:"
                    f"fontsize=27:fontcolor=white:shadowcolor=black:shadowx=2:shadowy=2:x=104:y=168[v{i}]",
                    f"[{i}:a]aresample=48000,aformat=channel_layouts=mono,apad=whole_dur=20,atrim=duration=20,asetpts=PTS-STARTPTS[a{i}]"]
    filters.append("[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]")
    ff("-threads",2,"-ss",start/FPS,"-t",20,"-i",original,"-threads",2,"-t",20,"-i",target,
       "-filter_complex_threads",2,"-filter_complex",";".join(filters),"-map","[v]","-map","[a]",
       "-c:v","libx264","-threads",3,"-preset","veryfast","-crf",19,"-c:a","aac","-b:a","160k",
       "-t",40,"-r",30,"-fps_mode","cfr","-frames:v",1200,"-movflags","+faststart",output)


def defect_scopes(qa, plan):
    technical = qa["technical"]
    if technical["status"] == "pass":
        return {}
    scopes = {}

    def add(first, end, kind):
        for scene in plan["scenes"]:
            if scene["start_frame"] < end and first < scene["end_frame"]:
                scopes.setdefault(scene["id"], set()).add(kind)

    mobile = technical["mobile"]
    for frame, sample in zip(mobile["cue_frames"], mobile["glyph_bounds"], strict=True):
        if sample is None or sample["safe_area_violations"] or sample["min_contrast_ratio"] < 4.5:
            add(frame, frame+1, "caption")
    for candidates in technical["detectors"].values():
        for item in candidates:
            if item.get("candidate"):
                add(*item["frames"], "picture")
    return scopes


def scoped_repair(qa, target, old, plan, props, public, browser, proof, dry, bed, out, cues, meter):
    scopes = defect_scopes(qa, plan)
    if not scopes:
        return qa, {"status":"not_needed" if qa["technical"]["status"]=="pass" else "requires_review"}
    folder = proof / "scoped-repair"
    folder.mkdir(exist_ok=True)
    parts, executed = [], []
    for shot in props["shots"]:
        if shot["id"] not in scopes:
            continue
        reasons = scopes[shot["id"]]
        shade = "caption" in reasons
        patch = {**shot, "captionShade":shade,
                 "motion":"track" if "picture" in reasons else shot.get("motion","push")}
        sequence = [{**item, **patch} if item["id"]==shot["id"] else item for item in props["shots"]]
        first,end = shot["start"],shot["end"]
        name = "repair_"+shot["id"]
        clip = folder / (name + ".mp4")
        meter.measure(name,daily.render,{**props,"shots":sequence},public,browser,clip,
                      out/"REPAIR_REMOTION.log",(first,end))
        parts.append((first,end,clip))
        executed.append({"scene":shot["id"],"reasons":sorted(reasons),"engine":"media:remotion",
                         "seconds":meter.stages[name]["wall_seconds"],"sha256":daily.batch.digest(clip),
                         "path":clip.relative_to(proof).as_posix()})
    candidate = folder / "candidate.mp4"
    meter.measure("scoped_splice",daily.repair.compose,target,parts,(0,1920),candidate)
    before, after = daily.repair.frame_hashes(target), daily.repair.frame_hashes(candidate)
    untouched = [i for i in range(FRAMES) if not any(a<=i<b for a,b,_ in parts)]
    audio_same = daily.repair.audio_hash(target)==daily.repair.audio_hash(candidate)
    if len(before)!=len(after) or not audio_same or any(before[i]!=after[i] for i in untouched):
        return qa, {"status":"original_retained","reason":"out_of_scope_frame_or_audio_changed","executed":executed}
    revised = meter.measure("repair_frame_quality",lab.review_workprint,candidate,old,plan,cues,dry,bed,folder)
    cleared = revised["technical"]["status"]=="pass"
    if cleared:
        candidate.replace(target)
        shutil.copyfile(folder/"FRAME_COMPARISON.jpg",out/"FRAME_COMPARISON.jpg")
    return (revised if cleared else qa), {"status":"accepted" if cleared else "original_retained",
             "untouched_decoded_frames":len(untouched),"audio_identical":audio_same,"executed":executed}


def preview(opts):
    name = opts.brand
    key, start, duration, stem = TOPICS[name]
    out = opts.out.resolve()
    out.mkdir(parents=True,exist_ok=True)
    archive, voice, original = verify_inputs(opts.inputs.resolve(),name,key)
    cues = cropped_cues(archive["CAPTION_ALIGNMENT"],start)
    plan, shots = direction(archive["SCENE_PLAN"],name)
    assets, licenses = source_assets(opts.inputs.resolve(), out,name, archive["ATTRIBUTION"])
    meter = Measurements(out/"PERFORMANCE.json")
    proof = out/"CINEMATIC_SCENES"
    with TemporaryDirectory(dir=out) as temporary:
        work = Path(temporary)
        public = work/"public"
        shots,routes = cinematic_visuals.prepare(plan,shots,assets,licenses,public,meter,browser=opts.browser.resolve(),
                                                depth_model=opts.depth_model,evidence=proof)
        props = {"brand":plan["brand"],"frames":FRAMES,"shots":shots,"captions":cues,**plan["presentation"]}
        editorial = editorial_audit(plan,routes,archive["SCENE_PLAN"])
        visual = proof/"visual.mp4"
        meter.measure("remotion",daily.render,props,public,opts.browser.resolve(),visual,out/"REMOTION.log")
        cinematic_visuals.record_composition(routes,shots,visual,wall_seconds=meter.stages["remotion"]["wall_seconds"],root=proof)
        target = out/f"{stem}_15I3.mp4"
        before = work/"previous.mp4"
        dry, bed = meter.measure("audio_mix",audio,visual,voice,name,start,props,target,work)
        ff("-ss",start/FPS,"-i",original,"-t",duration,"-map","0:v:0","-map","0:a:0",
           "-c:v","libx264","-preset","ultrafast","-crf",16,"-threads",2,"-c:a","aac",before)
        checked_frame_video(before,length=20)
        checked_frame_video(target,length=20)
        qa = meter.measure("frame_quality",lab.review_workprint,target,before,plan,cues,dry,bed,out)
        qa, repair = scoped_repair(qa,target,before,plan,props,public,opts.browser.resolve(),proof,dry,bed,out,cues,meter)
        qa["scoped_repair"] = repair
        compare = out/f"{stem}_15G_15I3.mp4"
        meter.measure("comparison",comparison,original,target,start,compare)
    if checked_frame_video(target,length=20)["video_frames"] != FRAMES:
        raise ValueError("Unexpected workprint frame count")
    qa["approved_source_interval_seconds"]=[start/FPS,start/FPS+duration]
    qa["approval"]="pending"
    qa["approved_caption_alignment"] = approved_alignment(archive,start)
    report = {"topic":key,"voice":archive["TTS_TAKE"]["voice"],"approved_wav_sha256":daily.batch.digest(voice),
              "original_mp4_sha256":daily.batch.digest(original),
              "approved_srt_sha256":daily.batch.digest(opts.inputs/name/"TR.srt"),"asset_receipts":licenses,
              "source_receipts":archive["SOURCE_RECEIPTS"],"scenes":routes,"quality":qa,"editorial":editorial,
              "outputs":{p.name:daily.batch.digest(p) for p in (target,compare)},
              "performance":daily.director._read(out/"PERFORMANCE.json"),"api_calls":0,"paid_cost_usd":0,
              "instagram_published":False}
    daily.batch.write(out/"PREVIEW_REPORT.json",report)
    daily.create_timed(cues,out/"TR.srt")
    print(f"{name}: {len(shots)} scenes, 600 frames, review required.",flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--brand",choices=TOPICS,required=True)
    for field in ("inputs","browser","out","depth-model"):
        parser.add_argument("--"+field,type=Path,required=field!="depth-model")
    preview(parser.parse_args())


if __name__=="__main__":
    main()
