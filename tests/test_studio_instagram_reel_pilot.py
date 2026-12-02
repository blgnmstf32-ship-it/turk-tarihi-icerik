from datetime import datetime, timedelta
import unittest
from unittest.mock import Mock, patch

from scripts import studio_first_instagram_reel as pilot


class InstagramReelPilotTests(unittest.TestCase):
    def test_verify_leaves_both_platforms_read_only(self):
        target, page, checks = self.dependencies()
        with checks:
            receipt = pilot.run("tarih", "verify", self.bundle(), self.env())
        self.assertEqual(receipt["facebook_publish_status"], "scheduled")
        self.assertEqual(receipt["state"], "verified_only")
        target.allocate.assert_not_called()
        target.publish.assert_not_called()
        page.publish.assert_not_called()

    def test_existing_reel_and_unknown_crossposting_each_prevent_release(self):
        for duplicate in (False, True):
            target, _, checks = self.dependencies()
            if duplicate:
                target.request.return_value = {"data": [{"id": "121", "caption": "Reşit Taşı",
                                                         "media_product_type": "REELS"}]}
            with self.subTest(duplicate=duplicate), checks, self.assertRaises(PermissionError):
                pilot.run("tarih", "publish", self.bundle(), self.env(direct_only=duplicate),
                          deadline=datetime.now(pilot.ISTANBUL) + timedelta(minutes=10))
            target.allocate.assert_not_called()
            target.publish.assert_not_called()

    def test_publication_requires_account_readback_and_leaves_original_facebook_video_alone(self):
        target, page, checks = self.dependencies()
        target.allocate.return_value = {"id": "101"}
        target.status.return_value = "FINISHED"
        target.publish.return_value = "121"
        target.request.side_effect = [{"data": []}, {"data": []}, {"data": [
            {"id": "121", "caption": "Reşit Taşı", "media_product_type": "REELS"}]}]
        with checks, patch("builtins.print"):
            result = pilot.run("tarih", "publish", self.bundle(), self.env(direct_only=True),
                               deadline=datetime.now(pilot.ISTANBUL) + timedelta(minutes=10))
        self.assertEqual(result["state"], "published")
        self.assertEqual(result["media_id"], "121")
        target.publish.assert_called_once()
        page.publish.assert_not_called()

    @staticmethod
    def dependencies():
        target, page = Mock(), Mock()
        target.account_id = "98"
        target.verify.return_value = {"business_type_declared_by_owner": True, "available_api_posts": 99}
        target.request.return_value = {"data": []}
        checks = patch.multiple(pilot, target_for=Mock(side_effect=[target, page]), check_media=Mock(),
                                video_state=Mock(return_value=({}, {"publishing_phase": {"publish_status": "scheduled"}})))
        return target, page, checks

    @staticmethod
    def bundle():
        return {"brands": {"tarih": {
            "reel": {"sha256": pilot.PILOT_TOPICS["tarih"][1],
                     "platform_captions": {"instagram": "Reşit Taşı"}},
            "cover": {"object": "cover.jpg", "sha256": "0" * 64},
        }}}

    @staticmethod
    def env(*, direct_only=False):
        return {"IG_MEDIA_HOST": pilot.HOST, "IG_EXPECTED_USERNAME": "tarihinbilinmeyen_gercekleri",
                "STUDIO_DIRECT_ONLY": "1" if direct_only else ""}
