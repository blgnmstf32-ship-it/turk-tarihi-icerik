"""Original cinematic score and sound design, synthesised here (no third-party music to license).

music(): a slow cinematic bed - detuned, filtered pads with a convolution reverb, a low pulse and,
for history, deep drum hits; for beauty, soft bell plucks. sfx(): a short whoosh into every scene
cut, a low impact on the hook and a riser into the closing question. Both are mono 48 kHz WAV and
are mixed under the narration (the music is ducked by the voice, the effects stay quiet).
"""
from pathlib import Path
import wave

import numpy as np

RATE = 48000


def _write(path, audio):
    path = Path(path)
    with wave.open(str(path), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(RATE)
        handle.writeframes((np.clip(audio, -.98, .98) * 32767).astype("<i2").tobytes())
    return path


def _lowpass(signal, cutoff):
    alpha = 1 - np.exp(-2 * np.pi * cutoff / RATE)
    try:
        from scipy.signal import lfilter
        return lfilter([alpha], [1, alpha - 1], signal).astype(np.float32)
    except ImportError:
        pass
    out = np.empty_like(signal)
    acc = 0.0
    # Vectorised one-pole filter via cumulative trick is unstable; a short loop over blocks is fine.
    for i in range(0, len(signal), 4096):
        block = signal[i:i + 4096]
        filtered = np.empty_like(block)
        for k, x in enumerate(block):
            acc += alpha * (x - acc)
            filtered[k] = acc
        out[i:i + 4096] = filtered
    return out


def _reverb(signal, seconds=2.2, mix=.35, seed=7):
    rng = np.random.default_rng(seed)
    n = int(seconds * RATE)
    impulse = rng.normal(size=n).astype(np.float32) * np.exp(-np.linspace(0, 6, n)).astype(np.float32)
    impulse /= np.sqrt(np.sum(impulse ** 2)) + 1e-9
    size = 1 << int(np.ceil(np.log2(len(signal) + n)))
    wet = np.fft.irfft(np.fft.rfft(signal, size) * np.fft.rfft(impulse, size), size)[:len(signal)]
    return (1 - mix) * signal + mix * wet.astype(np.float32)


def _saw(freq, t):
    return 2 * ((freq * t) % 1.0) - 1


def music(seconds, path, brand="tarih"):
    n = int(seconds * RATE)
    t = np.arange(n, dtype=np.float32) / RATE
    if brand == "tarih":
        # D minor - Bb - F - C : a slow, serious documentary progression.
        chords = ((73.42, 110.0, 146.83), (58.27, 87.31, 116.54), (87.31, 130.81, 174.61), (65.41, 98.0, 130.81))
        bar = 6.0
    else:
        # C - Am - F - G : light and calm for skincare.
        chords = ((130.81, 164.81, 196.0), (110.0, 130.81, 164.81), (87.31, 110.0, 130.81), (98.0, 123.47, 146.83))
        bar = 4.0
    pad = np.zeros(n, dtype=np.float32)
    for index, start in enumerate(np.arange(0, seconds, bar)):
        segment = (t >= start - .8) & (t < start + bar + .8)
        u = t[segment] - start
        envelope = np.clip((u + .8) / 1.6, 0, 1) * np.clip((bar + .8 - u) / 1.6, 0, 1)
        for freq in chords[index % len(chords)]:
            for detune in (-.35, .35):
                pad[segment] += .045 * envelope * _saw(freq + detune, t[segment])
    pad = _lowpass(pad, 900 if brand == "tarih" else 1600)
    voice = np.zeros(n, dtype=np.float32)
    rng = np.random.default_rng(11)
    if brand == "tarih":
        for beat in np.arange(.4, seconds, bar / 2):
            i = int(beat * RATE)
            length = min(int(1.1 * RATE), n - i)
            if length <= 0:
                break
            tt = np.arange(length, dtype=np.float32) / RATE
            voice[i:i + length] += .55 * np.exp(-tt * 5.5) * np.sin(2 * np.pi * (52 - 18 * tt) * tt)
    else:
        notes = (523.25, 659.25, 783.99, 659.25, 587.33, 698.46)
        for count, beat in enumerate(np.arange(.5, seconds, bar / 4)):
            i = int(beat * RATE)
            length = min(int(1.4 * RATE), n - i)
            if length <= 0:
                break
            tt = np.arange(length, dtype=np.float32) / RATE
            freq = notes[count % len(notes)]
            voice[i:i + length] += .07 * np.exp(-tt * 3.2) * (np.sin(2 * np.pi * freq * tt)
                                                                + .3 * np.sin(2 * np.pi * freq * 2.01 * tt))
    air = .015 * _lowpass(rng.normal(size=n).astype(np.float32), 500)
    mixdown = _reverb(pad + voice + air, mix=.4)
    fade = np.minimum(1, t / 1.5) * np.clip((seconds - t) / 2.5, 0, 1)
    mixdown *= fade
    mixdown /= (np.max(np.abs(mixdown)) + 1e-9) / .8
    return _write(path, mixdown)


def sfx(seconds, path, cuts, brand="tarih"):
    """A soft whoosh into each cut, an impact on the opening, a riser into the last scene."""
    n = int(seconds * RATE)
    out = np.zeros(n, dtype=np.float32)
    rng = np.random.default_rng(23)

    def place(at, sound):
        i = max(0, int(at * RATE))
        end = min(n, i + len(sound))
        if end > i:
            out[i:end] += sound[:end - i]

    whoosh_len = int(.45 * RATE)
    tt = np.arange(whoosh_len, dtype=np.float32) / RATE
    noise = rng.normal(size=whoosh_len).astype(np.float32)
    swell = np.sin(np.pi * tt / tt[-1]) ** 2
    whoosh = _lowpass(noise * swell, 1800) * (.22 if brand == "tarih" else .14)
    for cut in cuts:
        place(cut - .32, whoosh)
    impact_len = int(1.6 * RATE)
    ti = np.arange(impact_len, dtype=np.float32) / RATE
    impact = .6 * np.exp(-ti * 3.5) * np.sin(2 * np.pi * (48 - 16 * ti) * ti)
    impact += .08 * _lowpass(rng.normal(size=impact_len).astype(np.float32), 400) * np.exp(-ti * 6)
    place(.05, impact if brand == "tarih" else impact * .5)
    if cuts:
        riser_len = int(2.2 * RATE)
        tr = np.arange(riser_len, dtype=np.float32) / RATE
        riser = .12 * _lowpass(rng.normal(size=riser_len).astype(np.float32), 2500) * (tr / tr[-1]) ** 2
        place(cuts[-1] - 2.2, riser)
    return _write(path, _reverb(out, seconds=1.4, mix=.25, seed=3))
