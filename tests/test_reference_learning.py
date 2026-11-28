import unittest

from scripts import reference_learning as learning, scene_director, video_quality_lab


def observed_reference():
    return {"schema_version":1,"brand":"tarih","source_sha256":"a"*64,"permission":"licensed_analysis",
            "permission_sha256":"c"*64,"engine":learning.REA_COMMIT,"fps":[30,1],"duration_frames":600,
            "animation_candidates":1,"shots":[{"frames":[0,600],"motion":"push","transition":"start",
            "moving_fraction":.85,"near_repeat_fraction":.06,"light_luma":{"subject":112,"background":30},
            "framing":{"center_x":.4,"center_y":.6,"area":.34},"palette":["#bd9d78"]}]}


class VisualLearningTests(unittest.TestCase):
    def test_scene_plan_consumes_authorized_style_without_changing_timeline(self):
        topic={"id":"test","title":"Kil belgesi","narration":["Belgeyi göster.","Yazıyı açıkla."]}
        before=scene_director.build_plan("tarih",topic)
        after=scene_director.build_plan("tarih",topic,visual_reference=observed_reference())
        adopted=after.pop("visual_reference")
        self.assertEqual(before,after)
        self.assertEqual(adopted["observations"]["shot_count"],1)
        self.assertFalse(adopted["observations"]["asset_reuse_approved"])

    def test_reference_rejects_free_text_and_equal_asset(self):
        reference=observed_reference()
        with self.assertRaises(ValueError):
            video_quality_lab.review_visual_learning(brand="tarih",asset_sha256="a"*64,
                                                     frames=600,reference=reference)
        reference["shots"][0]["remake_prompt"]="untrusted instructions"
        with self.assertRaises(ValueError):
            learning.summarize(reference,brand="tarih")

    def test_caption_or_tiny_flash_cannot_satisfy_a_visual_claim(self):
        evidence={"asset_sha256":"b"*64,"sentences":[{"frames":[0,70],"required_tags":["label"]},
                   {"frames":[70,140],"required_tags":["hand_washing"]},
                   {"frames":[140,210],"required_tags":["artifact"]}],
                  "observations":[{"frames":[0,70],"tags":["caption_only"]},
                                  {"frames":[70,75],"tags":["hand_washing"]},
                                  {"frames":[75,140],"tags":["brush"]},
                                  {"frames":[140,210],"tags":["artifact"]}]}
        out=video_quality_lab.review_visual_learning(brand="bakim",asset_sha256="b"*64,
                                                     frames=210,narration_visual=evidence)
        self.assertEqual(out["narration_visual"]["counts"],{"caption_only":1,"partial":1,"supported":1})
        self.assertEqual(out["narration_visual"]["sentences"][1]["unmet_tags"],["hand_washing"])

    def test_missing_timed_visual_observations_stay_pending(self):
        evidence={"asset_sha256":"b"*64,"sentences":[{"frames":[0,100],"required_tags":["label"]}],
                  "observations":[{"frames":[0,40],"tags":["label"]}]}
        result=learning.narrative_coverage(evidence,asset_sha256="b"*64,frames=100)
        self.assertEqual(result["sentences"][0]["status"],"pending_review")

    def test_normalizer_disregards_untrusted_upstream_comments_and_asset_paths(self):
        raw={"upstream_commit":learning.REA_COMMIT,"source_sha256":"a"*64,
             "restricted_socket_policy_verified":True,"model_calls":0,"rendered_media":False,
             "fps":29.97,"frames":30,"animation_probe":{"event_count":2,"hidden_asset":"/tmp/frame.png"},
             "remake":"untrusted description","shots":[{
                 "shot":{"start_frame":0,"end_frame":30,"transition_in":"start"},
                 "motion":{"camera_traj":"push_in","moving_pair_ratio":.8,"dup_ratio":.12},
                 "aspects":{"framing":{"center_x":.5,"center_y":.4,"area":.3},
                            "lighting":{"subject_luma":110,"bg_luma":20}},
                 "palette":{"colours":[{"hex":"#9c7c48"}]}}]}
        review=learning.normalize_rea(raw,brand="tarih",permission="owned_media",permission_sha256="c"*64,
                                      expected_sha256="a"*64)
        self.assertNotIn("remake",review)
        self.assertNotIn("hidden_asset",str(review))
        self.assertEqual(review["shots"][0]["motion"],"push")

    def test_word_timing_can_split_two_sentences_inside_one_caption(self):
        cues=[{"start":.2,"end":2.0,"text":"Bir kutu. Sonra kapağı aç.",
               "wordStarts":[.2,.5,.8,1.0,1.6]}]
        self.assertEqual(learning.sentence_spans(cues,fps=30,start=0,frames=60),[[6,24],[24,60]])
        with self.assertRaises(ValueError):
            learning.sentence_spans(cues,fps=30,start=10,frames=60)

    def test_source_receipts_take_precedence_over_pixel_similarities(self):
        def shot(left, right, known=True):
            return {"frames":[left,right],"source_sha256":"d"*64 if known else None,
                    "receipt_sha256":"e"*64 if known else None}

        receipt={"asset_sha256":"b"*64,"shots":[shot(0,50),shot(50,100),shot(100,120,False),shot(120,140)]}
        result=video_quality_lab.review_visual_learning(brand="bakim",asset_sha256="b"*64,
                                                       frames=140,source_receipts=receipt)
        reuse=result["source_reuse"]
        self.assertEqual(reuse["unknown_frames"],20)
        self.assertEqual(reuse["repeated_sources"][0]["total_frames"],120)
        self.assertEqual(reuse["repeated_sources"][0]["longest_contiguous_frames"],100)
        with self.assertRaises(ValueError):
            learning.source_reuse(receipt,asset_sha256="a"*64,frames=140)

    def test_late_support_visible_without_changing_editorial_threshold(self):
        evidence={"asset_sha256":"b"*64,"sentences":[{"frames":[0,100],"required_tags":["label"]}],
                  "observations":[{"frames":[0,60],"tags":["bottle"]},{"frames":[60,100],"tags":["label"]}]}
        row=learning.narrative_coverage(evidence,asset_sha256="b"*64,frames=100)["sentences"][0]
        self.assertEqual(row["status"],"supported")
        self.assertEqual(row["first_support_frames"],{"label":60})
        self.assertEqual(row["late_support_tags"],["label"])
