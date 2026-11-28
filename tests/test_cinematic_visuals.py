"""Regressions for scene-level renderer selection and stock reframing."""
from pathlib import Path
import json
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest

from scripts import cinematic_visuals, scene_director, tool_router


class CinematicRoutingTests(unittest.TestCase):
    def setUp(self):
        self.base = {"media:remotion", "media:gsap"}
        self.scene = {"id": "s01", "start_frame": 0, "kind": "collage",
                      "render": {"primary": {"id": "media:hyperframes"}},
                      "review_skills": ["shotcraft-15h:tabletop-reframe"]}
        self.shot = {"layout": 0, "footage": None, "image": None}

    def test_archival_still_takes_precedence_over_synthetic_visual(self):
        shot = {**self.shot, "image": "approved.jpg"}
        plan = scene_director.cinematic_route(self.scene, shot, "tarih", available=self.base)
        self.assertEqual(plan["primary"], "media:remotion")
        self.assertEqual(plan["motion"], "push")
        self.assertEqual(plan["review_skills"], self.scene["review_skills"])

    def test_video_uses_ffmpeg_only_with_an_available_local_binding(self):
        shot = {**self.shot, "footage": "approved.mp4"}
        plan = scene_director.cinematic_route(self.scene, shot, "bakim", available=self.base | {"media:ffmpeg"})
        self.assertEqual(plan["planned"], ["media:ffmpeg", "media:remotion"])
        fallback = scene_director.cinematic_route(self.scene, shot, "bakim", available=self.base)
        self.assertEqual(fallback["requested"], "media:ffmpeg")
        self.assertEqual(fallback["primary"], "media:remotion")
        self.assertEqual(fallback["fallback"], "renderer_unavailable")

    def test_other_routes_and_knowledge_are_not_reported_as_daily_adapters(self):
        route = scene_director.cinematic_route(self.scene, self.shot, "tarih",
                                               available=self.base | {"media:hyperframes"})
        self.assertEqual(route["requested"], "media:hyperframes")
        self.assertEqual(route["fallback"], "no_daily_scene_binding")
        self.assertNotIn("media:hyperframes", route["planned"])
        self.assertIsNone(tool_router.cinematic_binding("shotcraft-15h:tabletop-reframe", "bakim"))

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "Local FFmpeg tools required")
    def test_preparer_renders_full_frame_vertical_stock_and_hashes_output(self):
        with TemporaryDirectory() as temp:
            base = Path(temp)
            assets = base / "assets"
            assets.mkdir()
            stock = assets / "approved.mp4"
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc2=s=320x180:r=30:d=0.3",
                            "-c:v", "libx264", "-threads", "2", str(stock)], check=True, timeout=20)
            shot = {"id": "s01", "image": None, "footage": stock.name, "start": 0, "end": 6,
                    "rate": 1, "layout": 0, "focus": [64, 50]}
            licenses = {stock.name: {"preview_frame_reviewed": True,
                                    "delivered_sha256": cinematic_visuals.capacity_15b.digest(stock)}}

            class Meter:
                def measure(self, name, call, *args, **kwargs):
                    return call(*args, **kwargs)

            plan = {"brand": "bakim", "scenes": [self.scene]}
            public = base / "public"
            shots, routes = cinematic_visuals.prepare(plan, [shot], assets, licenses, public, Meter())
            output = public / shots[0]["footage"]
            probe = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-of",
                                                        "json", str(output)], text=True, timeout=10))
            video, = probe["streams"]
            self.assertEqual((video["width"], video["height"], video["nb_frames"]), (1080, 1920, "6"))
            self.assertEqual([row["engine"] for row in routes[0]["executed"]], ["media:ffmpeg"])
            self.assertEqual(routes[0]["executed"][0]["artifact_sha256"], cinematic_visuals.capacity_15b.digest(output))
            licenses[stock.name]["delivered_sha256"] = "0" * 64
            with self.assertRaisesRegex(ValueError, "reviewed media"):
                cinematic_visuals.prepare(plan, [shot], assets, licenses, base / "tampered", Meter())
