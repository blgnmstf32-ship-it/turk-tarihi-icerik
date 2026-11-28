"""Regressions for scene-level renderer selection and stock reframing."""
from pathlib import Path
import json
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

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

    def test_unsupported_tools_and_knowledge_cannot_render(self):
        scene = {**self.scene, "render": {"primary": {"id": "motion:manim"}}}
        route = scene_director.cinematic_route(scene, self.shot, "tarih",
                                               available=self.base | {"motion:manim"})
        self.assertEqual(route["requested"], "motion:manim")
        self.assertEqual(route["fallback"], "no_daily_scene_binding")
        self.assertIsNone(tool_router.cinematic_binding("shotcraft-15h:tabletop-reframe", "bakim"))
        self.assertIsNone(tool_router.cinematic_binding("motion:animefx", "tarih"))

    def test_three_dimensional_reconstruction_requires_a_matching_subject_and_budget(self):
        scene = {**self.scene, "kind": "map", "render": {"primary": {"id": "media:three-js"}}}
        available = self.base | {"media:three-js"}
        route = scene_director.cinematic_route(scene, self.shot, "tarih", available=available)
        self.assertEqual(route["fallback"], "no_subject_matched_recipe")
        topic = {"visual_mode": "atlantic_atlas"}
        route = scene_director.cinematic_route(scene, self.shot, "tarih", available=available, topic=topic)
        self.assertEqual((route["primary"], route["motion"], route["recipe"]),
                         ("media:three-js", "native", "atlantic_atlas"))
        capped = scene_director.cinematic_route(scene, self.shot, "tarih", available=available,
                                                topic=topic, spatial_budget=False)
        self.assertEqual(capped["fallback"], "spatial_scene_budget_reached")

    def test_failed_scene_is_retried_and_valid_neighbour_is_reused(self):
        available = self.base | {"media:hyperframes"}
        plan = {"brand": "tarih", "scenes": [self.scene, {**self.scene, "id": "s02", "start_frame": 6}]}
        shots = [{**self.shot, "id": name, "start": i * 6, "end": (i + 1) * 6, "title": name}
                 for i, name in enumerate(("s01", "s02"))]
        called = []

        def generate(engine, path, shot, *_args, **_kwargs):
            called.append(shot["id"])
            if shot["id"] == "s02" and called.count("s02") == 1:
                raise RuntimeError("fixture failure")
            path.write_bytes(shot["id"].encode())

        class Meter:
            def measure(self, _name, call, *args):
                return call(*args)

        with (TemporaryDirectory() as temp, patch.object(cinematic_visuals.engines, "available", return_value=available),
              patch.object(cinematic_visuals, "_render_video", side_effect=generate)):
            root = Path(temp)
            generations = []
            for generation in ("first", "retry"):
                props, receipts = cinematic_visuals.prepare(plan, shots, root, {}, root / generation, Meter(),
                                                            evidence=root / "layers")
                generations.append((props, receipts))
            (first_shots, first), (_, retry) = generations
            self.assertEqual(first[1]["fallback"], "scene_preparation_failed")
            self.assertEqual(first[1]["executed"], [])
            self.assertIsNone(first_shots[1]["footage"])
            self.assertEqual(retry[0]["executed"][0]["status"], "reused")
            self.assertEqual(retry[1]["executed"][0]["status"], "rendered")
            self.assertEqual(called, ["s01", "s02", "s02"])
            cache_entry = root / "layers" / retry[0]["executed"][0]["artifacts"][0]["path"]
            cache_entry.write_bytes(b"tampered")
            _, third = cinematic_visuals.prepare(plan, shots, root, {}, root / "after-tamper", Meter(),
                                                 evidence=root / "layers")
            self.assertEqual(third[0]["executed"][0]["status"], "rendered")
            self.assertEqual(third[1]["executed"][0]["status"], "reused")
            self.assertEqual(called, ["s01", "s02", "s02", "s01"])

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
