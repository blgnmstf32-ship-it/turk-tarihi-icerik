import unittest

from scripts.tts_router import LocalVoice, LocalVoiceUnavailable, synthesize_local
from scripts.voice_provider import select_provider


class LocalVoiceRouterTests(unittest.TestCase):
    def setUp(self):
        self.primary = LocalVoice("pocket_turkish", "female_2")
        self.fallback = LocalVoice("ahenk_cep", "f022")
        self.routes = [self.primary, self.fallback]

    def test_fallback_requires_explicit_approval_and_records_actual_route(self):
        def unavailable(*args):
            raise LocalVoiceUnavailable()

        adapters = {"pocket_turkish": unavailable, "ahenk_cep": lambda text, voice: (text, voice)}
        with self.assertRaises(PermissionError):
            synthesize_local("Merhaba.", brand="bakim", routes=self.routes, adapters=adapters)
        result, report = synthesize_local("Merhaba.", brand="bakim", routes=self.routes,
                                          adapters=adapters, approved_fallbacks=[self.fallback])
        self.assertEqual(result, ("Merhaba.", "f022"))
        self.assertEqual(report["selected"], self.fallback)
        self.assertEqual(report["unavailable"], [self.primary])

    def test_model_validation_error_stops_chain(self):
        def invalid(*args):
            raise ValueError("invalid weights")

        with self.assertRaisesRegex(ValueError, "invalid weights"):
            synthesize_local("Merhaba.", brand="bakim", routes=self.routes,
                             adapters={"pocket_turkish": invalid}, approved_fallbacks=[self.fallback])

    def test_new_voices_cannot_replace_production_narration(self):
        with self.assertRaises(PermissionError):
            synthesize_local("Merhaba.", brand="bakim", routes=[self.primary],
                             adapters={}, for_production=True)
        self.assertEqual(select_provider(), "gemini_tts")
        with self.assertRaises(ValueError):
            synthesize_local("Merhaba.", brand="tarih", routes=[LocalVoice("piper", "dfki")], adapters={})
