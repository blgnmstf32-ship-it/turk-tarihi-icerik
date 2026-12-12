import hashlib
import json
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path
from unittest.mock import Mock, patch

from scripts import media_studio as studio
from scripts.facebook_publish import FB_SCOPES, FacebookPage, MetaRequestError, inspect_token
from scripts.studio_schedule import PILOT_TOPICS, QUALITY, edition, local_time, plan

DAY = date(2026, 12, 2)
HOST = "media.example.org"
ACCOUNTS = {"instagram": "220", "facebook": "110"}


class StudioTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        self.db = studio.connection(self.dir / "ledger.sqlite3")
        self.addCleanup(self.db.close)
        self.topic, self.digest = PILOT_TOPICS["tarih"]
        self.slot = "reel-1"
        self.item = {
            "slot": self.slot, "kind": "reel", "title": "Reşit Taşı", "sha256": self.digest,
            "url": f"https://{HOST}/{self.digest}.mp4", "topic_id": self.topic, "ai_generated": True,
            "captions": {"instagram": "Kaç dil var? #tarih #misir #arkeoloji", "facebook": "Yazıları ayıralım. #tarih"},
            "voice": "Charon", "resolution": [1080, 1920], "fps": 30, "duration_seconds": 64.63,
        }
        self.set_quality(8.5)
        self.data = {"day": DAY.isoformat(), "brand": "tarih", "items": [self.item]}
        self.now = local_time(DAY, "12:30")
        self.target = Mock()
        self.target.verify.return_value = {"account_id": "220", "page_id": "110", "available_api_posts": 100,
                                           "business_type_declared_by_owner": True}
        self.target.allocate.return_value = {"id": "550"}
        self.target.ready.return_value = True
        self.target.published.return_value = None
        self.target.publish.return_value = "720"
        self.env = {"STUDIO_DIRECT_ONLY": "1", "STUDIO_PILOT_INSTAGRAM_REELS": "1"}

    def set_quality(self, curiosity):
        evidence = {key: True for key in QUALITY} | {"curiosity": curiosity}
        raw = json.dumps({"brand": "tarih", "topic_id": self.topic, "media_sha256": self.item["sha256"],
                          "quality": evidence}).encode()
        sha = hashlib.sha256(raw).hexdigest()
        (self.dir / (sha + ".json")).write_bytes(raw)
        self.item["quality"] = {**evidence, "receipt_sha256": sha}

    def enqueue(self):
        return studio.enqueue(self.db, self.data, HOST, ACCOUNTS, evidence_dir=self.dir, pilot=True)

    def current(self, platform="instagram"):
        return self.db.execute("SELECT * FROM delivery WHERE platform=?", (platform,)).fetchone()

    def test_nominal_schedule_has_48_placements_and_24_shared_slots(self):
        rows = plan(DAY)["delivery"]
        self.assertEqual(len(rows), 48)
        self.assertEqual(len({(row["brand"], row["slot"]) for row in rows}), 24)
        self.assertIn({"brand": "bakim", "platform": "facebook", "slot": "reel-2", "description": "Reels 2",
                       "local": "2026-12-02T19:15:00+03:00", "utc": "2026-12-02T16:15:00+00:00"}, rows)
        self.assertEqual([r["local"][11:16] for r in rows if r["brand"] == "tarih"
                          and r["platform"] == "facebook" and r["slot"] == "story-10"], ["22:15"])

    def test_same_hash_is_queued_once_per_destination_with_independent_status(self):
        self.assertEqual(self.enqueue(), 2)
        self.assertEqual(self.enqueue(), 0)
        self.assertEqual(self.current()["sha"], self.current("facebook")["sha"])
        self.target.published.return_value = "720"
        studio.process(self.db, self.current(), self.target, True, lambda: self.now, checker=Mock())
        self.assertEqual(self.current()["media_id"], "720")
        self.assertEqual(self.current("facebook")["state"], "scheduled")

    def test_replayed_hash_and_changed_slot_are_refused(self):
        self.enqueue()
        self.data["day"] = "2026-12-03"
        with self.assertRaisesRegex(ValueError, "another edition"):
            self.enqueue()
        self.data["day"] = DAY.isoformat()
        self.item["title"] = "Değiştirilmiş başlık"
        # A bound slot is never rebound; a re-released edition only adds what is new.
        self.assertEqual(self.enqueue(), 0)
        self.assertEqual(self.db.execute("SELECT count(*) FROM delivery").fetchone()[0], 2)
        self.assertNotIn("Değiştirilmiş", self.current()["item"])

    def test_missing_proof_or_quality_threshold_stops_enrollment(self):
        with self.assertRaisesRegex(ValueError, "curiosity"):
            edition(self.data, HOST)
        path = self.dir / (self.item["quality"]["receipt_sha256"] + ".json")
        path.write_text("{}")
        with self.assertRaisesRegex(PermissionError, "verdict receipt"):
            self.enqueue()

    def test_wrong_account_and_zero_quota_never_allocate(self):
        self.enqueue()
        with patch.object(studio, "target_for", return_value=self.target):
            self.target.verify.return_value["account_id"] = "221"
            with self.assertRaisesRegex(PermissionError, "live account"):
                studio.dispatch(self.db, "tarih", "instagram", self.env, now=lambda: self.now)
            self.target.verify.return_value.update(account_id="220", available_api_posts=0)
            studio.dispatch(self.db, "tarih", "instagram", self.env, now=lambda: self.now)
        self.target.allocate.assert_not_called()

    def test_missed_slot_and_kill_switch_do_not_allocate(self):
        self.enqueue()
        with patch.object(studio, "target_for", side_effect=AssertionError("no network")):
            studio.dispatch(self.db, "tarih", "instagram", self.env | {"STUDIO_STOP_INSTAGRAM": "1"},
                            now=lambda: self.now)
            self.assertEqual(self.current()["state"], "scheduled")
            studio.dispatch(self.db, "tarih", "instagram", self.env, now=lambda: local_time(DAY, "23:40"))
            self.assertEqual(self.current()["state"], "expired")
            self.assertEqual(self.current()["reason"], "slot_elapsed_no_time_left_today")
        self.target.allocate.assert_not_called()

    def test_missed_slot_moves_to_the_next_free_time_of_the_same_day(self):
        self.enqueue()
        late = self.now + timedelta(hours=1)
        with patch.object(studio, "target_for", return_value=self.target), \
                patch.object(studio, "process") as process:
            report = studio.dispatch(self.db, "tarih", "instagram", self.env, now=lambda: late)
        process.assert_called_once()
        row = self.current()
        self.assertEqual((row["state"], row["reason"]), ("scheduled", "rescheduled_after_missed_slot"))
        self.assertEqual(row["due"], int(late.timestamp()) + 120)
        self.assertEqual(row["deadline"] - row["due"], int(studio.GRACE.total_seconds()))
        self.assertEqual(report[0], {"rescheduled": {"slot": "reel-1", "new_due": row["due"]}})
        self.assertEqual(self.enqueue(), 0)  # re-ingest accepts the moved slot
        self.assertEqual(self.current("facebook")["state"], "scheduled")

    def test_plainly_expired_never_started_slot_gets_a_second_chance(self):
        self.enqueue()
        self.db.execute("UPDATE delivery SET state='expired', reason='slot_elapsed'")
        self.db.commit()
        late = int(self.now.timestamp()) + 3600
        moved = studio.reschedule_missed(self.db, "tarih", "instagram", late)
        self.assertEqual(moved, [{"slot": "reel-1", "new_due": late + 120}])
        self.assertEqual(self.current()["state"], "scheduled")
        self.assertEqual(studio.reschedule_missed(self.db, "tarih", "instagram", late + 60), [])

    def test_switched_off_channel_is_not_moved_again_and_again(self):
        self.enqueue()
        late = int(self.now.timestamp()) + 3600
        off = {**self.env, "STUDIO_PILOT_INSTAGRAM_REELS": ""}
        self.assertEqual(studio.reschedule_missed(self.db, "tarih", "instagram", late, off), [])
        self.assertEqual((self.current()["state"], self.current()["reason"]), ("expired", "slot_elapsed_channel_off"))

    def test_moved_slots_keep_spacing_from_other_posts(self):
        self.db.execute("INSERT INTO delivery (brand,platform,day,slot,account,sha,due,deadline,item,pilot) "
                        "VALUES ('tarih','instagram',?,?,'220','a',?,?,'{}',0)",
                        (DAY.isoformat(), "story-09", int(self.now.timestamp()) + 3600 + 300,
                         int(self.now.timestamp()) + 3600 + 1020))
        self.enqueue()
        late = int(self.now.timestamp()) + 3600
        moved = studio.reschedule_missed(self.db, "tarih", "instagram", late)
        self.assertEqual(moved, [{"slot": "reel-1", "new_due": late + 300 + studio.CATCH_UP_SPACING}])

    def test_timeout_is_reconciled_without_second_post(self):
        self.enqueue()
        self.target.publish.side_effect = MetaRequestError("publish")
        with self.assertRaises(MetaRequestError):
            studio.process(self.db, self.current(), self.target, True, lambda: self.now, checker=Mock())
        self.assertEqual(self.current()["state"], "publishing")
        studio.process(self.db, self.current(), self.target, True, lambda: self.now)
        self.target.published.return_value = ""
        studio.process(self.db, self.current(), self.target, True, lambda: self.now)
        self.target.publish.assert_called_once()
        self.target.allocate.assert_called_once()
        self.assertEqual(self.current()["state"], "published_missing_id")

    def test_publish_ack_waits_for_account_readback_and_survives_restart(self):
        self.enqueue()
        studio.process(self.db, self.current(), self.target, True, lambda: self.now, checker=Mock())
        self.assertEqual(self.current()["state"], "publishing")
        self.assertIsNone(self.current()["media_id"])
        self.assertEqual(json.loads(self.current()["remote"])["accepted_media_id"], "720")
        self.target.published.return_value = "720"
        with studio.connection(self.dir / "ledger.sqlite3") as reopened:
            row = reopened.execute("SELECT * FROM delivery WHERE platform='instagram'").fetchone()
            studio.process(reopened, row, self.target, True, lambda: self.now)
        self.assertEqual(self.current()["media_id"], "720")
        self.target.publish.assert_called_once()

    def test_429_retries_same_remote_and_stops_at_limit(self):
        self.enqueue()
        self.target.publish.side_effect = MetaRequestError("publish", status=429, retry_after="45")
        for _ in range(studio.MAX_ATTEMPTS):
            studio.process(self.db, self.current(), self.target, True, lambda: self.now, checker=Mock())
        self.assertEqual(self.current()["state"], "held")
        self.assertEqual(self.target.publish.call_count, studio.MAX_ATTEMPTS)
        self.target.allocate.assert_called_once()
        self.assertEqual(self.target.published.call_count, studio.MAX_ATTEMPTS - 1)

    def test_daily_channel_requires_matching_pilot_media_id(self):
        # Exercise the queue path alone; config/studio_live_receipts.json records real off-queue pilots.
        patcher = patch.object(studio, "LIVE_RECEIPTS", self.dir / "no-receipts.json")
        patcher.start()
        self.addCleanup(patcher.stop)
        self.enqueue()
        row = self.current()
        self.assertFalse(studio.pilot_passed(self.db, row))
        studio.save(self.db, row, state="published", media_id="720")
        self.assertTrue(studio.pilot_passed(self.db, self.current()))
        self.assertFalse(studio.pilot_passed(self.db, self.current("facebook")))

    def test_facebook_upload_retries_same_remote_at_most_three_times(self):
        self.enqueue()
        self.target.ready.return_value = "needs_upload"
        now = local_time(DAY, "12:45")
        for _ in range(studio.MAX_ATTEMPTS + 1):
            studio.process(self.db, self.current("facebook"), self.target, True, lambda: now, checker=Mock())
        self.target.allocate.assert_called_once()
        self.target.publish.assert_not_called()
        self.assertEqual(self.target.upload.call_count, studio.MAX_ATTEMPTS)
        self.assertEqual(self.current("facebook")["state"], "held")


    def test_facebook_reel_is_uploaded_right_after_allocation(self):
        self.enqueue()
        self.target.allocate.return_value = {"id": "77", "upload_url": "https://rupload.facebook.com/video-upload/v27.0/77"}
        self.target.ready.return_value = False  # what Meta answers before any upload
        studio.process(self.db, self.current("facebook"), self.target, True, lambda: local_time(DAY, "12:40"),
                       checker=Mock())
        self.target.upload.assert_called_once()
        self.target.ready.assert_not_called()
        self.assertEqual(json.loads(self.current("facebook")["remote"])["upload_attempts"], 1)
        studio.process(self.db, self.current("facebook"), self.target, True, lambda: local_time(DAY, "12:42"),
                       checker=Mock())
        self.target.ready.assert_called_once()
        self.target.upload.assert_called_once()

    def test_uploaded_reel_still_processing_gets_extra_time_after_its_window(self):
        self.enqueue()
        self.target.ready.return_value = False
        studio.process(self.db, self.current("facebook"), self.target, True, lambda: local_time(DAY, "12:40"),
                       checker=Mock())
        self.assertEqual(self.current("facebook")["state"], "preparing")
        late = local_time(DAY, "13:20")  # past the 12-minute window, inside the processing grace
        self.assertTrue(self.current("facebook")["deadline"] < late.timestamp())
        self.target.ready.return_value = True
        studio.process(self.db, self.current("facebook"), self.target, True, lambda: late, checker=Mock())
        self.target.publish.assert_called_once()
        row = self.current("facebook")
        studio.save(self.db, row, state="preparing")
        too_late = local_time(DAY, "14:30")
        studio.process(self.db, self.current("facebook"), self.target, True, lambda: too_late, checker=Mock())
        self.assertEqual((self.current("facebook")["state"], self.current("facebook")["reason"]),
                         ("expired", "reel_processing_too_slow"))


class FacebookTests(unittest.TestCase):
    def setUp(self):
        self.session = Mock()
        self.env = {"IG_PAGE_ID": "110", "IG_USER_ID": "220", "IG_EXPECTED_USERNAME": "example",
                    "FB_PAGE_ACCESS_TOKEN": "mock", "META_APP_ACCESS_TOKEN": "mock-app", "META_APP_ID": "330"}

    def responses(self, *results):
        self.session.request.side_effect = [Mock(status_code=200, json=Mock(return_value=r)) for r in results]

    def test_page_token_validation_requires_matching_asset_and_expiry(self):
        valid = {"app_id": "330", "is_valid": True, "type": "PAGE", "profile_id": "110",
                 "scopes": sorted(FB_SCOPES), "expires_at": 0, "data_access_expires_at": 1800000000}
        self.responses({"id": "110", "instagram_business_account": {"id": "220", "username": "example"}},
                       {"data": valid})
        self.assertTrue(FacebookPage(self.env, session=self.session).verify()["publish_scopes_verified"])
        self.responses({"data": valid | {"expires_at": 1}})
        with self.assertRaisesRegex(PermissionError, "expired"):
            inspect_token(self.session, "mock", "mock-app", "330", FB_SCOPES, {"PAGE"}, {"110"})

    def test_user_token_without_token_expiry_requires_current_data_access_deadline(self):
        valid = {"app_id": "330", "is_valid": True, "type": "USER", "scopes": sorted(FB_SCOPES),
                 "expires_at": 0, "data_access_expires_at": 1800000000}
        now = local_time(DAY, "12:45")
        self.responses({"data": valid})
        checked = inspect_token(self.session, "mock", "mock-app", "330", FB_SCOPES, {"USER"}, {"110"}, now=now)
        self.assertEqual(checked["expires_at"], 0)
        for end in (None, 0, 1):
            self.responses({"data": valid | {"data_access_expires_at": end}})
            with self.assertRaises(PermissionError):
                inspect_token(self.session, "mock", "mock-app", "330", FB_SCOPES, {"USER"}, {"110"}, now=now)

    def test_photo_story_post_binds_staged_image_and_retains_real_post_id(self):
        self.responses({"id": "550"}, {"success": True, "post_id": "110_720"})
        target = FacebookPage(self.env, session=self.session)
        image = {"kind": "story_image", "url": "https://media.example.org/story.jpg"}
        ref = target.allocate(image)
        self.assertEqual(target.publish(image, ref), "110_720")
        self.assertEqual([it.args[1].rsplit("/", 1)[-1] for it in self.session.request.call_args_list],
                         ["photos", "photo_stories"])
        self.assertEqual(self.session.request.call_args_list[0].kwargs["data"]["published"], "false")

    def test_upload_url_cannot_forward_page_token_to_another_host(self):
        self.responses({"video_id": "550", "upload_url": "https://wrong.example.org/video-upload/v27.0/550"})
        with self.assertRaisesRegex(MetaRequestError, "unexpected_upload_url"):
            FacebookPage(self.env, session=self.session).allocate({"kind": "reel"})
        self.session.request.assert_called_once()


if __name__ == "__main__":
    unittest.main()
