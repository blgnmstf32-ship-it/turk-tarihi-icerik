"""Technical and visual measurements over decoded workprint frames."""
from itertools import combinations
import json
import math
import subprocess

import numpy as np
from PIL import Image, ImageDraw

from scripts.pilot_scene_repair import caption_panel_pixels

FPS = 30
SIZE = (120, 214)
POLICY = ("-protocol_whitelist","file","-f","mov","-enable_drefs","0")


def _decoded(path, size, *, bgr=False, selection=None):
    width, height = size
    filters = [f"scale={width}:{height}:flags=area"]
    if selection:
        expression = "+".join(f"eq(n\\,{frame})" for frame in selection)
        filters.insert(0, f"select={expression}")
    data = subprocess.check_output(["ffmpeg","-nostdin","-v","error","-threads","2",*POLICY,"-i",str(path),
        "-an","-filter_threads","1","-vf",",".join(filters),"-fps_mode","passthrough",
        "-pix_fmt","bgr24" if bgr else "rgb24","-f","rawvideo","pipe:1"],timeout=150)
    return np.frombuffer(data,dtype=np.uint8).reshape((-1,height,width,3))


def _picture(frames, scenes):
    # Exclude the opening/title and the bottom subtitle region from motion/texture scores.
    area = frames[:,46:145,6:-6]
    luminance = np.dot(area,[.2126,.7152,.0722]).astype(np.float32)
    differences = np.abs(np.diff(luminance,axis=0)).mean(axis=(1,2))
    gradients = np.abs(np.diff(luminance,axis=2))
    samples, representative, cuts = [], [], []
    for scene in scenes:
        start,end = scene["start_frame"],scene["end_frame"]
        representative.append(area[(start+end)//2,::4,::4].astype(np.float32))
        motion = differences[start:end-1]
        samples.append({"id":scene["id"],"frames":[start,end],"median_motion_luma":round(float(np.median(motion)),3),
          "low_motion_pairs_below_point_15":int((motion<.15).sum()),
          "edge_detail_luma":round(float(np.concatenate([gradients[start:end,:,:17],gradients[start:end,:,-17:]],axis=2).mean()),3),
          "center_detail_luma":round(float(gradients[start:end,:,31:76].mean()),3)})
        if start:
            window=range(max(1,start-6),min(len(frames),start+7))
            near=max(window,key=lambda frame:differences[frame-1])
            cuts.append({"planned":start,"observed_peak":near,"delta_frames":near-start,
                         "luma_change_at_cut":round(float(differences[start-1]),3)})
    pairs=[float(np.abs(a-b).mean()) for a,b in combinations(representative,2)]
    return {"scenes":samples,"cuts":cuts,"first_three_seconds_mean_motion":round(float(differences[:89].mean()),3),
            "median_rgb_difference_between_scenes":round(float(np.median(pairs)),3),
            "pixel_diagnostics_are_advisory":True}


def _loudness(path):
    run = subprocess.run(["ffmpeg","-nostdin","-hide_banner","-nostats","-i",str(path),"-vn",
        "-af","loudnorm=I=-16:TP=-1:LRA=7:print_format=json","-f","null","-"],check=True,text=True,
        stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,timeout=60)
    data=json.loads(run.stderr[run.stderr.rfind("{"):run.stderr.rfind("}")+1])
    return {"integrated_lufs":float(data["input_i"]),"true_peak_dbtp":float(data["input_tp"])}


def _mobile(path,cues):
    import cv2

    # Retain the original cue time after rounding to the next complete frame.
    numbers = [(math.ceil(c["start"]*FPS),int((c["start"]+c["end"])*FPS/2)) for c in cues]
    wanted=sorted(set(frame for group in numbers for frame in group))
    samples=_decoded(path,(360,640),bgr=True,selection=wanted)
    lookup=dict(zip(wanted,samples,strict=True))
    found=[caption_panel_pixels(lookup[mid],"tarih",cv2) for _,mid in numbers]
    anchor=[round((frame/FPS-cue["start"])*1000,2) for (frame,_),cue in zip(numbers,cues,strict=True)]
    return {"visible_cues":sum(item is not None for item in found),"expected":len(cues),"cue_frames":[x[1] for x in numbers],
            "min_contrast":min((item["min_contrast_ratio"] for item in found if item),default=None),
            "horizontal_safe_violations":sum(item["safe_area_violations"] for item in found if item),
            "cue_quantization_max_ms":max(anchor,default=0),"glyph_bounds":found}


def _sheet(before, after, points, output):
    canvas=Image.new("RGB",(180*len(points),676),"#151315")
    draw=ImageDraw.Draw(canvas)
    for row,frames in enumerate((before,after)):
        for i,frame in enumerate(points):
            canvas.paste(Image.fromarray(frames[frame]).resize((180,320),Image.Resampling.LANCZOS),(i*180,row*338+16))
            draw.text((i*180+5,row*338+1),f"{'15G' if row==0 else '15I.3'} {frame/FPS:.2f}s",fill="#fff")
    canvas.save(output,quality=93)


def review(target, old, plan, cues, dry, bed, out, collect):
    new_frames, old_frames = _decoded(target,SIZE), _decoded(old,SIZE)
    if len(new_frames)!=600 or len(old_frames)!=600:
        raise ValueError("Comparison source has an unexpected 20-second frame count")
    review_points=[18, min(86,plan["scenes"][0]["end_frame"]-4),
                   *[(s["start_frame"]+s["end_frame"])//2 for s in plan["scenes"][1:]]]
    _sheet(old_frames,new_frames,review_points,out/"FRAME_COMPARISON.jpg")
    mobile=_mobile(target,cues)
    prior_mobile=_mobile(old,cues)
    levels=_loudness(target)
    voice=_loudness(dry)["integrated_lufs"]
    backing=_loudness(bed)["integrated_lufs"]
    technical=collect(target,plan,workprint=True)
    prior_technical=collect(old,plan,workprint=True)
    new_picture=_picture(new_frames,plan["scenes"])
    old_picture=_picture(old_frames,plan["scenes"])
    candidates=[item for rows in technical["observations"].values() for item in rows if item.get("candidate")]
    observed={"decoded_frames":len(new_frames),"geometry":[1080,1920],"fps":30,
              "detectors":technical["observations"],"previous_detectors":prior_technical["observations"],
              "mobile":mobile,"previous_mobile":prior_mobile,"audio":{**levels,
              "narration_pre_mix_lufs":voice,"music_effects_lufs":backing,
              "voice_over_bed_margin_db":round(voice-backing-20*math.log10(.18),2)},
              "planned_cuts":new_picture["cuts"]}
    gates={"no_black_or_freeze_candidate":not candidates,
           "captions_visible":mobile["visible_cues"]==len(cues),
           "mobile_contrast":mobile["min_contrast"] is not None and mobile["min_contrast"]>=4.5,
           "safe_area":not mobile["horizontal_safe_violations"],
           "audio":-19<=levels["integrated_lufs"]<=-13 and levels["true_peak_dbtp"]<=-1,
           "timed_cuts":all(abs(c["delta_frames"])<=3 for c in new_picture["cuts"])}
    return {"technical":{"status":"pass" if all(gates.values()) else "review","gates":gates,**observed},
            "aesthetic":{"status":"human_approval_required","before":old_picture,"after":new_picture,
                         "contact_sheet":"FRAME_COMPARISON.jpg"}}
