"""Strict, metadata-only evidence for local visual reference and narration review."""
from __future__ import annotations

from collections import Counter
from math import isfinite
import re
from statistics import median

REA_COMMIT = "70a0d5ea314329a617d493ab5b4c9eddcdd1365c"
SHA = re.compile(r"[0-9a-f]{64}\Z")
TAG = re.compile(r"[a-z][a-z0-9_]{0,31}\Z")
PALETTE = re.compile(r"#[0-9a-f]{6}\Z")
MAX_SHOTS = 160
MOTIONS = {"locked", "push", "pull", "pan", "tilt", "other", "unknown"}
TRANSITIONS = {"start", "cut", "jump", "fade", "dissolve", "other"}
COVERAGE_REQUIRED = .25


def _object(data, keys):
    if not isinstance(data, dict) or data.keys() != set(keys.split()):
        raise ValueError("Unexpected visual learning fields")
    return data


def _fingerprint(value):
    if not isinstance(value, str) or not SHA.fullmatch(value):
        raise ValueError("Visual learning requires a SHA-256 receipt")
    return value


def _number(value, lower, upper):
    if type(value) not in (int,float) or not lower <= value <= upper or not isfinite(value):
        raise ValueError("Invalid visual measurement")
    return value


def _span(value, frames):
    if (not isinstance(value,list) or len(value)!=2 or any(type(x) is not int for x in value)
            or not 0<=value[0]<value[1]<=frames):
        raise ValueError("Invalid visual evidence frame range")
    return value


def _enum(value, supported):
    if not isinstance(value, str) or value not in supported:
        raise ValueError("Unsupported visual observation")
    return value


def summarize(report, *, brand, excluded_sha256=None):
    """Accept only bounded measurements. Discard edit copying and asset reuse."""
    _object(report, "schema_version brand source_sha256 permission permission_sha256 engine fps duration_frames shots animation_candidates")
    if type(report["schema_version"]) is not int or report["schema_version"] != 1 or report["brand"] != brand or brand not in {"tarih","bakim"}:
        raise ValueError("Unsupported visual learning report or brand")
    source = _fingerprint(report["source_sha256"])
    _fingerprint(report["permission_sha256"])
    _enum(report["permission"], {"owned_media","licensed_analysis"})
    if source == excluded_sha256:
        raise ValueError("A draft cannot be its own professional reference")
    if report["engine"] != REA_COMMIT:
        raise ValueError("Unknown visual measurement revision")
    fps = report["fps"]
    frames = report["duration_frames"]
    if (not isinstance(fps,list) or len(fps)!=2 or any(type(v) is not int for v in fps)
            or not 1<=fps[1]<=1001 or not 1<=fps[0]/fps[1]<=120 or type(frames) is not int
            or not 1<=frames<=120*fps[0]/fps[1]):
        raise ValueError("Invalid reference timebase or excerpt exceeds two minutes")
    shots = report["shots"]
    if not isinstance(shots,list) or not 1<=len(shots)<=MAX_SHOTS:
        raise ValueError("Invalid visual shot count")
    cursor, seconds, movement, transitions = 0, [], Counter(), Counter()
    repeats, contrast, focus_areas = [], [], []
    for shot in shots:
        _object(shot, "frames motion transition moving_fraction near_repeat_fraction light_luma framing palette")
        start,end = _span(shot["frames"],frames)
        if start!=cursor:
            raise ValueError("Visual shot measurements must cover the excerpt exactly")
        cursor=end
        movement[_enum(shot["motion"],MOTIONS)] += 1
        transitions[_enum(shot["transition"],TRANSITIONS)] += 1
        for field in ("moving_fraction","near_repeat_fraction"):
            _number(shot[field],0,1)
        _object(shot["light_luma"],"subject background")
        for value in shot["light_luma"].values():
            _number(value,0,255)
        _object(shot["framing"],"center_x center_y area")
        for value in shot["framing"].values():
            _number(value,0,1)
        colors=shot["palette"]
        if (not isinstance(colors,list) or not 1<=len(colors)<=5
                or any(not isinstance(c,str) or not PALETTE.fullmatch(c) for c in colors)):
            raise ValueError("Invalid measured palette")
        seconds.append((end-start)*fps[1]/fps[0])
        repeats.append(shot["near_repeat_fraction"])
        light = shot["light_luma"]
        contrast.append(light["subject"] - light["background"])
        focus_areas.append(shot["framing"]["area"])
    if cursor!=frames:
        raise ValueError("Incomplete visual shot coverage")
    animation=report["animation_candidates"]
    if type(animation) is not int or not 0<=animation<=160:
        raise ValueError("Invalid animation candidate count")
    return {"reference_sha256":source,"permission":report["permission"],"shot_count":len(shots),
            "median_shot_seconds":round(median(seconds),3),"longest_shot_seconds":round(max(seconds),3),
            "motion_counts":dict(movement),"transition_counts":dict(transitions),
            "animation_candidates_first_shot":animation,
            "pixel_observations":{
                "max_near_repeat_fraction":max(repeats),
                "subject_minus_background_gray_range":[min(contrast),max(contrast)],
                "focus_area_range":[min(focus_areas),max(focus_areas)],
            },
            "editorial_checks":[
                "show_claim_with_distinct_visual_evidence",
                "compare_adjacent_shot_source_receipts",
                "compare_subject_separation_and_framing",
                "review_cut_positions_against_narration_beats",
            ],
            "asset_reuse_approved":False,"human_interpretation_required":True}


def _tags(values, *, required=False):
    if (not isinstance(values,list) or not 1<=len(values)<=8
            or any(not isinstance(x,str) or not TAG.fullmatch(x) for x in values)
            or len(values)!=len(set(values))):
        raise ValueError("Expected bounded visual observation tags")
    if required and "caption_only" in values:
        raise ValueError("Captions cannot stand in for required visual proof")
    return set(values)


def sentence_spans(cues, *, fps, start, frames):
    """Recover complete sentence ranges from approved per-word caption anchors."""
    limit = start + frames
    origin = None
    previous = 0
    result = []
    for cue in cues:
        left,right = round(cue["start"]*fps),round(cue["end"]*fps)
        if right <= start or left >= limit:
            continue
        if not start<=left<right<=limit or left<previous:
            raise ValueError("Review the source caption boundary before aligning narrative")
        words, anchors = cue["text"].split(), [round(t*fps) for t in cue["wordStarts"]]
        if (not words or len(words)!=len(anchors) or anchors[0]!=left or anchors[-1]>=right
                or any(a>b for a,b in zip(anchors,anchors[1:]))):
            raise ValueError("Expected the original approved word anchors")
        for word,first,last in zip(words,anchors,[*anchors[1:],right],strict=True):
            if origin is None:
                origin = first
            if word.rstrip('”’"»').endswith((".","!","?","…")):
                result.append(_span([origin-start,last-start],frames))
                origin = None
        previous = right
    if origin is not None or not result:
        raise ValueError("An editor must resolve the incomplete narration sentence")
    return result


def narrative_coverage(evidence, *, asset_sha256, frames):
    """Check timed editorial tags. Pixel measurements alone cannot approve a sentence."""
    _object(evidence,"asset_sha256 sentences observations")
    if _fingerprint(evidence["asset_sha256"])!=_fingerprint(asset_sha256) or type(frames) is not int or frames<1:
        raise ValueError("Narration visual evidence must match the evaluated media")
    sentences, observations=evidence["sentences"],evidence["observations"]
    if (not isinstance(sentences,list) or not 1<=len(sentences)<=MAX_SHOTS
            or not isinstance(observations,list) or len(observations)>MAX_SHOTS):
        raise ValueError("Too many sentences or observations")
    visible=[]
    previous=0
    for row in observations:
        _object(row,"frames tags")
        start,end=_span(row["frames"],frames)
        if start<previous:
            raise ValueError("Visual observations overlap or are out of order")
        previous=end
        visible.append((start,end,_tags(row["tags"])))
    results=[]
    previous=0
    for index,row in enumerate(sentences,1):
        _object(row,"frames required_tags")
        start,end=_span(row["frames"],frames)
        if start<previous:
            raise ValueError("Narration sentences overlap or are out of order")
        previous=end
        required=_tags(row["required_tags"], required=True)
        hits=Counter({tag:0 for tag in required})
        reviewed=0
        captions_only=0
        first_evidence={}
        for left,right,tags in visible:
            shared=max(0,min(right,end)-max(left,start))
            reviewed += shared
            captions_only += shared if tags=={"caption_only"} else 0
            if shared:
                for tag in required & tags:
                    hits[tag] += shared
                    first_evidence.setdefault(tag, max(left,start))
        minimum=max(1,COVERAGE_REQUIRED*(end-start))
        missing=sorted(tag for tag, count in hits.items() if count<minimum)
        if reviewed < end-start:
            status="pending_review"
        elif not missing:
            status="supported"
        elif captions_only==reviewed:
            status="caption_only"
        else:
            status="partial" if any(hits.values()) else "missing"
        results.append({"sentence":index,"frames":[start,end],"status":status,"unmet_tags":missing,
                        "reviewed_frames":reviewed,"matched_frames":dict(sorted(hits.items())),
                        "first_support_frames":dict(sorted(first_evidence.items())),
                        "late_support_tags":sorted(tag for tag, first in first_evidence.items()
                                                   if first - start >= (end-start)/2)})
    return {"method":"human_observations_aligned_to_timed_sentences","minimum_fraction_per_required_tag":COVERAGE_REQUIRED,
            "human_approval_required":True,"counts":dict(Counter(row["status"] for row in results)),"sentences":results}



def source_reuse(evidence, *, asset_sha256, frames):
    """Count reuse from receipt-backed source hashes on the final cut timebase."""
    _object(evidence, "asset_sha256 shots")
    if _fingerprint(evidence["asset_sha256"]) != _fingerprint(asset_sha256):
        raise ValueError("Source reuse evidence must match the evaluated media")
    shots = evidence["shots"]
    if not isinstance(shots,list) or not 1 <= len(shots) <= MAX_SHOTS:
        raise ValueError("Invalid source receipt count")
    cursor = 0
    groups = {}
    unknown_frames = 0
    for shot in shots:
        _object(shot, "frames source_sha256 receipt_sha256")
        start,end = _span(shot["frames"],frames)
        if start != cursor:
            raise ValueError("Source receipts must describe a contiguous timeline")
        cursor = end
        source, receipt = shot["source_sha256"], shot["receipt_sha256"]
        if source is None and receipt is None:
            unknown_frames += end-start
            continue
        source = _fingerprint(source)
        _fingerprint(receipt)
        groups.setdefault(source, []).append([start,end])
    if cursor != frames:
        raise ValueError("Source receipts do not cover the evaluated timeline")
    repeated = []
    for source, spans in groups.items():
        if len(spans) < 2:
            continue
        runs = []
        for start, end in spans:
            if runs and runs[-1][1] == start:
                runs[-1][1] = end
            else:
                runs.append([start,end])
        repeated.append({"source_sha256":source,"shot_count":len(spans),"spans":spans,
                         "total_frames":sum(end-start for start,end in spans),
                         "longest_contiguous_frames":max(end-start for start,end in runs)})
    return {"method":"source_hashes_from_supplied_production_receipts","unknown_frames":unknown_frames,
            "repeated_sources":repeated,"human_approval_required":True}


def normalize_rea(raw, *, brand, permission, permission_sha256, expected_sha256):
    """Project only typed measurements from the audited REA CPU trace."""
    if (raw.get("upstream_commit") != REA_COMMIT or raw.get("source_sha256") != expected_sha256
            or raw.get("restricted_socket_policy_verified") is not True
            or raw.get("model_calls") != 0 or raw.get("rendered_media") is not False):
        raise ValueError("REA trace is not from the reviewed local CPU path")
    from fractions import Fraction

    fps = Fraction(raw["fps"]).limit_denominator(1001)
    shots = []
    motions = {"static":"locked","push_in":"push","pull_out":"pull","pan_left":"pan","pan_right":"pan",
               "tilt_up":"tilt","tilt_down":"tilt"}
    for row in raw["shots"]:
        cut, motion, aspects = row["shot"], row["motion"], row["aspects"]
        framing, light = aspects["framing"], aspects["lighting"]
        transition = cut["transition_in"]
        shots.append({"frames":[cut["start_frame"],cut["end_frame"]],
            "motion":motions.get(motion["camera_traj"],"unknown"),
            "transition":transition if transition in TRANSITIONS else "other",
            "moving_fraction":round(motion["moving_pair_ratio"],4),
            "near_repeat_fraction":round(motion["dup_ratio"],4),
            "light_luma":{"subject":light["subject_luma"],"background":light["bg_luma"]},
            "framing":{k:framing[k] for k in ("center_x","center_y","area")},
            "palette":[color["hex"] for color in row["palette"]["colours"]]})
    result = {"schema_version":1,"brand":brand,"source_sha256":expected_sha256,"permission":permission,
        "permission_sha256":permission_sha256,"engine":REA_COMMIT,"fps":[fps.numerator,fps.denominator],
        "duration_frames":raw["frames"],"shots":shots,"animation_candidates":raw["animation_probe"]["event_count"]}
    summarize(result, brand=brand)
    return result


def main(argv=None):
    """Build an analysis-only reference from a local trace and rights receipt."""
    import argparse
    from hashlib import sha256
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description=main.__doc__)
    parser.add_argument("--trace",type=Path,required=True)
    parser.add_argument("--brand",choices=("tarih","bakim"),required=True)
    parser.add_argument("--source-sha256",required=True)
    parser.add_argument("--permission",choices=("owned_media","licensed_analysis"),required=True)
    parser.add_argument("--permission-receipt",type=Path,required=True)
    parser.add_argument("--out",type=Path,required=True)
    args=parser.parse_args(argv)
    try:
        if not 0<args.permission_receipt.stat().st_size<=64_000 or not 0<args.trace.stat().st_size<=2_000_000:
            raise ValueError("Unbounded reference trace or rights receipt")
        data=json.loads(args.trace.read_text(encoding="utf-8"))
        reference=normalize_rea(data,brand=args.brand,permission=args.permission,
                                permission_sha256=sha256(args.permission_receipt.read_bytes()).hexdigest(),
                                expected_sha256=args.source_sha256)
        with args.out.open("x",encoding="utf-8") as output:
            output.write(json.dumps(reference,ensure_ascii=False,indent=2,allow_nan=False)+"\n")
    except (OSError,ValueError,KeyError,TypeError) as exc:
        parser.error(str(exc))


if __name__=="__main__":
    main()
