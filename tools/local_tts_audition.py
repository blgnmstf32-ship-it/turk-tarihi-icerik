"""Generate a short Turkish audition with prepared local models and bundled voices."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import resource
from time import perf_counter
import wave

from scripts.tts_router import LOCAL_VOICES, LocalVoice, LocalVoiceUnavailable, synthesize_local
from tools.rea_video_cpu_probe import restrict_network


def local_adapters(models):
    def pocket(text, voice):
        from pocket_tts_turkish import TurkishTTS

        model = TurkishTTS.from_pretrained(models / "pocket-tts-turkish", device="cpu")
        return model.generate(text, voice=voice, seed=19), model.sample_rate

    def ahenk(text, voice):
        from web_pipeline import OnnxCep

        model = OnnxCep(models / "ahenk-cep-tr" / "onnx", threads=2)
        return model.say(text, seed=19)

    def okur(text, voice):
        from okur.export_web import OnnxSynthesizer

        model = OnnxSynthesizer(models / "okur-tts" / "onnx", threads=2)
        return model.say(text, seed=19), model.config["sample_rate"]

    return {
        "pocket_turkish": ("pocket-tts-turkish", pocket),
        "ahenk_cep": ("ahenk-cep-tr", ahenk),
        "okur": ("okur-tts", okur),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--models", type=Path, required=True)
    parser.add_argument("--brand", choices=sorted(LOCAL_VOICES), required=True)
    parser.add_argument("--provider", choices=("pocket_turkish", "ahenk_cep", "okur"), required=True)
    parser.add_argument("--fallback", choices=("pocket_turkish", "ahenk_cep", "okur"))
    parser.add_argument("--text", required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if not 1 <= len(args.text.strip()) <= 240 or args.out.suffix.lower() != ".wav":
        parser.error("Use at most 240 characters and select a new WAV file")
    voices = dict(LOCAL_VOICES[args.brand])
    names = [args.provider] + ([args.fallback] if args.fallback else [])
    if any(name not in voices for name in names):
        parser.error("This narrator is outside the audition profile for the selected brand")

    restrict_network()
    import numpy as np

    models = args.models.resolve(strict=True)
    routes = [LocalVoice(name, voices[name]) for name in names]
    installed = local_adapters(models)
    adapters = {name: fn for name, (folder, fn) in installed.items() if (models / folder).is_dir()}
    start = perf_counter()
    try:
        (audio, sample_rate), report = synthesize_local(args.text, brand=args.brand, routes=routes,
                                                       adapters=adapters, approved_fallbacks=routes[1:])
        audio = np.asarray(audio)
        if audio.ndim != 1 or not 0 < len(audio) <= 30 * sample_rate or not np.isfinite(audio).all():
            raise ValueError("Invalid or unbounded local WAV")
        with args.out.open("xb") as stream, wave.open(stream, "wb") as output:
            output.setparams((1, 2, sample_rate, 0, "NONE", "not compressed"))
            output.writeframes((np.clip(audio, -1, 1) * 32767).astype("<i2").tobytes())
    except (LocalVoiceUnavailable, OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps({
        "selected": vars(report["selected"]),
        "unavailable": [vars(route) for route in report["unavailable"]],
        "wall_seconds": round(perf_counter() - start, 3),
        "candidate_audio_seconds": round(len(audio) / sample_rate, 3),
        "peak_rss_mib": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 2),
        "model_api_calls": report["model_api_calls"],
        "production_approved": report["production_approved"],
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
