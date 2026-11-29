import unittest

from scripts import reels_editorial, render_capacity_15g, scene_director, viewer_retention


TOPIC = {
    "id": "archive-viewer",
    "title": "Reşit Taşı",
    "hook_subject": "Reşit Taşı",
    "hook": "Bu taş üç yazıyla konuşur.",
    "narration": ["Bu taş üç yazıyla konuşur.", "Kırık sınırı dikkatle incele.", "Üç ayrı yazı, iki dil var."],
    "sources": [{"title": "Müze", "url": "https://example.org/rosetta"}],
}


class ViewerRetentionTests(unittest.TestCase):
    def test_source_story_has_three_distinct_openings_and_a_later_payoff(self):
        review = reels_editorial.review(TOPIC, "tarih", TOPIC["narration"], fixed_recording=True)
        plan = review["viewer_retention"]
        self.assertGreaterEqual(len({row["line"] for row in plan["candidates"]}), 3)
        self.assertEqual(plan["selected"]["payoff_text"], TOPIC["narration"][-1])
        self.assertEqual(plan["opening_delivery"], "screen_title_keep_recording")

    def test_clickbait_never_wins_over_a_supported_opening(self):
        options = viewer_retention.default_candidates(TOPIC, "tarih", 3)
        options[0]["line"] = "Kimse bilmiyor, büyük şok!"
        options[1]["early_answer"] = True
        reviewed = viewer_retention.plan({**TOPIC, "viewer_hooks": options}, "tarih", TOPIC["narration"],
                                         sources=TOPIC["sources"])
        self.assertIn("unsupported_clickbait", reviewed["candidates"][0]["blockers"])
        self.assertIn("early_answer", reviewed["candidates"][1]["blockers"])
        self.assertEqual(reviewed["selected"]["line"], options[2]["line"])

    def test_scene_plan_assigns_the_hook_and_keeps_review_required(self):
        result = scene_director.build_plan("tarih", TOPIC, duration_frames=1800)
        self.assertEqual(result["scenes"][0]["viewer_review"]["shown_within_frames"], 90)
        self.assertEqual(result["scenes"][-1]["viewer_review"]["phase"], "ending")
        self.assertTrue(result["viewer_retention"]["human_approval_required"])

    def test_technical_pass_does_not_create_viewer_scores(self):
        result = viewer_retention.assess("a" * 64, None, technical_passed=True)
        self.assertIsNone(result["metrics"])
        self.assertFalse(result["actual_instagram_metrics"])

    def test_scores_must_bind_to_media_and_low_curiosity_is_reported(self):
        ratings = {key: {"score": 8, "reason": "Review frame and planned payoff."}
                   for key in viewer_retention.DIMENSIONS}
        observation = {"asset_sha256": "a" * 64, "method": "editorial_viewing_estimate", "ratings": ratings}
        result = viewer_retention.assess("a" * 64, observation, technical_passed=True)
        self.assertEqual(result["below_targets"], ["curiosity"])
        with self.assertRaises(ValueError):
            viewer_retention.assess("b" * 64, observation, technical_passed=True)


class ExistingMediaPlanTests(unittest.TestCase):
    def test_new_editorial_fields_preserve_existing_media_comparison(self):
        old = {"duration_frames": 100, "scenes": [{"start_frame": 0, "end_frame": 100}]}
        new = {"duration_frames": 100, "viewer_retention": {"status": "new"},
               "scenes": [{"start_frame": 0, "end_frame": 100, "viewer_review": {"phase": "opening"}}]}
        self.assertEqual(render_capacity_15g.comparable_media_plan(old),
                         render_capacity_15g.comparable_media_plan(new))
        new["scenes"][0]["end_frame"] = 99
        self.assertNotEqual(render_capacity_15g.comparable_media_plan(old),
                            render_capacity_15g.comparable_media_plan(new))
