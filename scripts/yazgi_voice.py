"""Owner-approved backup narrator for the history brand: yazgi-tts-1, voice male-04.

Used only when the Gemini Charon take for a Reel cannot be recorded (quota, provider error or an
out-of-range duration). yazgi-tts-1 is Apache-2.0 for code and weights; its NOTICE lists CC BY 4.0,
CC BY 3.0, CC0 1.0 and Apache-2.0 training sources and no restriction on generated audio.
https://huggingface.co/erkamk/yazgi-tts-1
"""
from hashlib import sha256
from pathlib import Path
from time import perf_counter
import wave

from scripts.studio_schedule import FALLBACK_MODEL, FALLBACK_VOICES

ENGINE_VOICE = "male-04"


def available():
    try:
        import yazgi_tts  # noqa: F401
    except ImportError:
        return False
    return True


def record(topic_id, brand, script, folder, *, engine=None):
    """Write <topic_id>.wav (16-bit PCM) and return a take receipt shaped like the Gemini one."""
    result = {"id": topic_id, "brand": brand, "model": FALLBACK_MODEL, "voice": FALLBACK_VOICES[brand],
              "script_sha256": sha256(script.encode()).hexdigest(), "api_calls": 0, "http_status": None,
              "fallback": True}
    started = perf_counter()
    import numpy
    if engine is None:
        from yazgi_tts import RATE, YazgiTTS
        engine = (YazgiTTS(), RATE)
    tts, rate = engine
    audio = tts.say(" ".join(line.strip() for line in script.splitlines() if line.strip()), voice=ENGINE_VOICE)
    seconds = len(audio) / rate
    if not 60 <= seconds <= 75:
        return {**result, "status": "duration_out_of_range", "rejected_seconds": round(seconds, 1),
                "wall_seconds": round(perf_counter() - started, 3)}
    folder = Path(folder)
    temporary = folder / f"{topic_id}.wav.tmp"
    samples = (numpy.clip(numpy.asarray(audio, dtype="float32").reshape(-1), -1.0, 1.0) * 32767).astype("<i2")
    with wave.open(str(temporary), "wb") as stream:
        stream.setnchannels(1)
        stream.setsampwidth(2)
        stream.setframerate(int(rate))
        stream.writeframes(samples.tobytes())
    temporary.replace(folder / f"{topic_id}.wav")
    raw = (folder / f"{topic_id}.wav").read_bytes()
    return {**result, "status": "recorded", "audio_file": f"{topic_id}.wav", "audio_sha256": sha256(raw).hexdigest(),
            "seconds": round(seconds, 3), "wall_seconds": round(perf_counter() - started, 3)}
