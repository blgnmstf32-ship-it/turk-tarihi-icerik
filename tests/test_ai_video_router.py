from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from scripts import ai_video_router as router, scene_director, tool_router


class AIVideoRouterTests(unittest.TestCase):
    def setUp(self):
        self.request = router.TrialRequest("wan22-i2v-a14b-lightning", "i2v", True, False, "a"*64,
                                           input_transformation_approved=True, external_upload_approved=True)
        self.runtime = router.Runtime("anonymous_zerogpu", True, True,
                                      public_demo="zerogpu-aoti/wan2-2-fp8da-aoti-faster")
        self.plan = {"brand": "bakim", "fps": 30,
                     "scenes": [{"id": "s01", "kind": "macro", "start_frame": 0, "end_frame": 99,
                                 "render": {"primary": {"id": "media:three-js"}}}]}

    def decision(self, request=None, runtime=None):
        return scene_director.plan_ai_video_insert(self.plan, "s01", request=request or self.request,
                                                    runtime=runtime or self.runtime)

    def test_explicit_approved_candidate_keeps_three_js(self):
        result = self.decision()
        self.assertEqual(result["status"], "manual_trial_candidate")
        self.assertEqual(result["scene_plan_sha256"], scene_director._digest(self.plan))
        self.assertFalse(result["automatic_generation"])
        self.assertFalse(result["production_approved"])
        self.assertEqual(self.plan["scenes"][0]["render"]["primary"]["id"], "media:three-js")

    def test_unverified_runtime_and_consented_public_image_are_separate_gates(self):
        request = replace(self.request, external_upload_approved=False)
        runtime = replace(self.runtime, access_observed=False, no_charge_confirmed=False)
        report = self.decision(request=request, runtime=runtime)
        self.assertEqual(report["status"], "blocked")
        self.assertEqual(set(report["reasons"]), {"free_runtime_unverified", "external_upload_unapproved"})

    def test_existing_visual_and_the_wrong_scene_block_the_model(self):
        self.plan["scenes"][0]["kind"] = "barrier"
        report = self.decision(request=replace(self.request, licensed_visual_sufficient=True))
        self.assertEqual(set(report["reasons"]), {"scene_outside_reviewed_scope",
                                                  "existing_visual_or_no_generation_need"})

    def test_local_cuda_requires_a_supported_mode_and_measured_vram(self):
        request = router.TrialRequest("wan22-ti2v-5b", "t2v", True, False)
        result = self.decision(request=request, runtime=router.Runtime("local_cuda", True, True, vram_gib=16))
        self.assertEqual(result["reasons"], ["local_gpu_profile_unverified"])
        with self.assertRaises(ValueError):
            self.decision(request=replace(self.request, mode="t2v"))

    def test_asset_digest_is_checked_before_probe_and_native_fps_is_kept(self):
        from hashlib import sha256

        with TemporaryDirectory() as folder:
            clip = Path(folder) / "test.mp4"
            clip.write_bytes(b"sample")
            with patch("scripts.video_quality_lab._probe_picture") as probe:
                with self.assertRaisesRegex(ValueError, "reviewed asset"):
                    tool_router.review_ai_video_preview(clip, expected_sha256="b"*64)
                probe.assert_not_called()
                probe.return_value = {"width": 624, "height": 832, "avg_frame_rate": "16/1", "nb_frames": "53"}
                with patch("scripts.video_quality_lab._frame_health", return_value={}) as inspect:
                    reviewed = tool_router.review_ai_video_preview(clip, expected_sha256=sha256(b"sample").hexdigest())
                self.assertEqual(reviewed["duration_seconds"], 3.3125)
                self.assertEqual(reviewed["fps"], [16, 1])
                self.assertFalse(reviewed["publication_ready"])
                self.assertEqual(inspect.call_args.args[1:], (53, 16))

    def test_media_scope_rejects_six_seconds(self):
        self.plan["scenes"][0]["end_frame"] = 180
        with self.assertRaisesRegex(ValueError, "3–5 second"):
            self.decision()
