"""Plan explicitly requested, no-charge AI video trials for individual inserts."""
from __future__ import annotations

from dataclasses import dataclass
import re


@dataclass(frozen=True)
class Model:
    modes: frozenset[str]
    weights_license: str
    local_minimum_vram_gib: int | None = None
    public_demo: str | None = None


MODELS = {
    "wan21-t2v-1.3b": Model(frozenset({"t2v"}), "Apache-2.0", 9),
    "wan22-ti2v-5b": Model(frozenset({"t2v", "i2v"}), "Apache-2.0", 24),
    "wan22-i2v-a14b-lightning": Model(frozenset({"i2v"}), "Apache-2.0 upstream",
                                    public_demo="zerogpu-aoti/wan2-2-fp8da-aoti-faster"),
    "ltxv-098-13b-distilled": Model(frozenset({"t2v", "i2v"}), "LTX Video Open Weights 0.9.8",
                                  public_demo="Lightricks/ltx-video-distilled"),
}
SHA256 = re.compile(r"[0-9a-f]{64}\Z")
SCENES = {"tarih": "city", "bakim": "macro"}
LABELS = {"tarih": "Yapay zekâ ile temsili canlandırma",
          "bakim": "Yapay zekâ ile ürün görselleştirmesi"}


@dataclass(frozen=True)
class TrialRequest:
    model: str
    mode: str
    needed: bool
    licensed_visual_sufficient: bool
    input_sha256: str | None = None
    input_transformation_approved: bool = False
    external_upload_approved: bool = False


@dataclass(frozen=True)
class Runtime:
    kind: str
    access_observed: bool
    no_charge_confirmed: bool
    vram_gib: int | None = None
    public_demo: str | None = None


def plan_trial(request, runtime, *, brand, scene_kind, duration_frames, fps):
    """Return a lab decision. Executing the daily route does not execute this trial."""
    if not isinstance(request, TrialRequest) or not isinstance(runtime, Runtime):
        raise ValueError("Explicit AI video request and runtime evidence are required")
    model = MODELS.get(request.model)
    if model is None or request.mode not in model.modes:
        raise ValueError("Unknown AI video model or unsupported input mode")
    if (brand not in SCENES or type(duration_frames) is not int or type(fps) is not int
            or fps <= 0 or not 3 * fps <= duration_frames <= 5 * fps):
        raise ValueError("AI video trials are bounded to a single 3–5 second insert")
    if request.mode == "i2v":
        if not isinstance(request.input_sha256, str) or not SHA256.fullmatch(request.input_sha256):
            raise ValueError("Image-to-video requires a content-bound input")
    elif request.input_sha256 is not None:
        raise ValueError("Text-to-video cannot carry an image receipt")

    reasons = []
    if request.needed is not True or request.licensed_visual_sufficient is not False:
        reasons.append("existing_visual_or_no_generation_need")
    if scene_kind != SCENES[brand]:
        reasons.append("scene_outside_reviewed_scope")
    if runtime.no_charge_confirmed is not True or runtime.access_observed is not True:
        reasons.append("free_runtime_unverified")
    if request.mode == "i2v" and request.input_transformation_approved is not True:
        reasons.append("image_transformation_unapproved")
    if runtime.kind == "local_cuda":
        if (model.local_minimum_vram_gib is None or type(runtime.vram_gib) is not int
                or runtime.vram_gib < model.local_minimum_vram_gib):
            reasons.append("local_gpu_profile_unverified")
    elif runtime.kind == "anonymous_zerogpu":
        if model.public_demo is None or runtime.public_demo != model.public_demo:
            reasons.append("unreviewed_public_demo")
        if request.mode == "i2v" and request.external_upload_approved is not True:
            reasons.append("external_upload_unapproved")
    else:
        reasons.append("unreviewed_runtime")

    return {"status": "blocked" if reasons else "manual_trial_candidate", "reasons": reasons,
            "model": request.model, "mode": request.mode, "brand": brand,
            "label": LABELS[brand], "weights_license": model.weights_license,
            "input_sha256": request.input_sha256, "review_required": True,
            "automatic_generation": False, "production_approved": False}
