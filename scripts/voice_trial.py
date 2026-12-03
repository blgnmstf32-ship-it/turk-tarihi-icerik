"""One-off listening test: read one sourced Reel script with free, commercially licensed Turkish TTS models.

Nothing is published and no Gemini quota is used. Output: output/voice-trial/<engine>-<voice>.mp3
"""
import argparse
import json
from pathlib import Path
import subprocess
import time

TOPIC = "gobeklitepe-belgesel"


def script():
    rows = json.loads(Path("data/topics.json").read_text(encoding="utf-8"))
    return next(r["narration"] for r in rows if r["id"] == TOPIC)


def to_mp3(wav, mp3):
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(wav), "-ac", "1", "-b:a", "96k", str(mp3)], check=True)
    wav.unlink()


def yazgi(out):
    import soundfile as sf
    from yazgi_tts import RATE, YazgiTTS
    tts = YazgiTTS()
    text = " ".join(script())
    report = {}
    for voice in ("male-01", "male-02", "male-03", "male-04", "female-01", "female-02", "female-03", "female-04"):
        start = time.time()
        audio = tts.say(text, voice=voice)
        wav = out / f"yazgi-{voice}.wav"
        sf.write(wav, audio, RATE)
        report[voice] = {"seconds": round(len(audio) / RATE, 1), "render_seconds": round(time.time() - start, 1)}
        to_mp3(wav, out / f"yazgi-{voice}.mp3")
    return report


def chatterbox(out):
    import torch
    import torchaudio as ta
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    model = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    start, parts = time.time(), []
    for line in script():
        parts.append(model.generate(line, language_id="tr"))
        parts.append(torch.zeros(1, int(model.sr * 0.25)))
    audio = torch.cat(parts, dim=1)
    wav = out / "chatterbox-default.wav"
    ta.save(str(wav), audio, model.sr)
    to_mp3(wav, out / "chatterbox-default.mp3")
    return {"default": {"seconds": round(audio.shape[1] / model.sr, 1), "render_seconds": round(time.time() - start, 1)}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("engine", choices=["yazgi", "chatterbox"])
    args = parser.parse_args()
    out = Path("output/voice-trial")
    out.mkdir(parents=True, exist_ok=True)
    report = (yazgi if args.engine == "yazgi" else chatterbox)(out)
    (out / f"{args.engine}.json").write_text(json.dumps(report, indent=2))
    print(json.dumps({args.engine: report}))


if __name__ == "__main__":
    main()
