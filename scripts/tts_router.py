"""Select an explicitly approved, local Turkish TTS route."""
from __future__ import annotations

from dataclasses import dataclass

LOCAL_VOICES = {
    "tarih": {("pocket_turkish", "male_1"), ("okur", "default")},
    "bakim": {("pocket_turkish", "female_2"), ("ahenk_cep", "f022"), ("okur", "default")},
}


@dataclass(frozen=True)
class LocalVoice:
    backend: str
    voice: str


class LocalVoiceUnavailable(RuntimeError):
    """The reviewed local adapter is unavailable or failed transiently."""


def synthesize_local(text, *, brand, routes, adapters, approved_fallbacks=(), for_production=False):
    """Try a local route chain. Callers supply reviewed, offline adapters."""
    if not isinstance(text, str) or not text.strip() or len(text) > 5_000:
        raise ValueError("Expected nonempty Turkish narration text")
    chain = tuple(routes)
    if not chain or len(chain) > 3 or any(not isinstance(route, LocalVoice) for route in chain):
        raise ValueError("Choose one to three reviewed local voice routes")
    if len(set(chain)) != len(chain) or any(
        (route.backend, route.voice) not in LOCAL_VOICES.get(brand, set()) for route in chain
    ):
        raise ValueError("Unreviewed voice or duplicate route")
    if for_production:
        raise PermissionError("Local narrators require editorial validation and user approval")
    if set(chain[1:]) - set(approved_fallbacks):
        raise PermissionError("Every alternative narrator must be explicitly approved for this audition")

    attempts = []
    for route in chain:
        adapter = adapters.get(route.backend)
        if adapter is not None:
            try:
                audio = adapter(text, route.voice)
            except LocalVoiceUnavailable:
                pass
            else:
                if audio is None:
                    raise ValueError("The local adapter returned no speech")
                return audio, {
                    "selected": route,
                    "unavailable": attempts,
                    "model_api_calls": 0,
                    "production_approved": False,
                }
        attempts.append(route)
    raise LocalVoiceUnavailable("No approved local voice is available")
