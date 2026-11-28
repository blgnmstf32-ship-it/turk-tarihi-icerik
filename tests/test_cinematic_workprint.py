import unittest

from scripts import cinematic_preview_15i3 as preview, video_quality_lab


class CinematicWorkprintContract(unittest.TestCase):
    def test_cue_rebase_preserves_words_and_rejects_cut_mid_caption(self):
        row = {"start":2.38,"end":3.96,"text":"The Met’teki kil yazıt, avuç","wordStarts":[2.38,2.58,2.99]}
        clipped, = preview.cropped_cues([row],69)
        self.assertEqual(clipped["text"],row["text"])
        self.assertEqual(clipped["wordStarts"],[.08,.28,.69])
        with self.assertRaises(ValueError):
            preview.cropped_cues([row],75)

    def test_preview_contract_does_not_lower_the_existing_release_gate(self):
        plan = {"brand":"tarih","fps":30,"resolution":[1080,1920],"duration_frames":600,
                "scenes":[{"id":"s01","start_frame":0,"end_frame":300},
                          {"id":"s02","start_frame":300,"end_frame":600}],
                "transitions":[{"id":"s01--s02","left":"s01","right":"s02","frame":300,"style":"cut"}]}
        plan["transitions"] = preview.daily.director._cuts(plan["scenes"])
        self.assertEqual(set(video_quality_lab._scene_index(plan,workprint=True)),{"s01","s02"})
        with self.assertRaises(ValueError):
            video_quality_lab._scene_index(plan)

    def test_mobile_failure_targets_only_the_intersecting_scene(self):
        plan = {"scenes":[{"id":"s01","start_frame":0,"end_frame":300},
                          {"id":"s02","start_frame":300,"end_frame":600}]}
        qa = {"technical":{"status":"review","detectors":{},"mobile":{
              "cue_frames":[40,390],"glyph_bounds":[{"safe_area_violations":0,"min_contrast_ratio":9},None]}}}
        self.assertEqual(preview.defect_scopes(qa,plan),{"s02":{"caption"}})
