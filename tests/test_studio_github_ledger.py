import base64
from contextlib import closing
from datetime import date, timedelta
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock

from scripts import media_studio as studio
from scripts.studio_github_ledger import API, REPOSITORY, QueueUnavailable, RepositoryLedger
from scripts.studio_schedule import BRANDS, QUALITY, VOICES, slots


DAY = date(2026, 12, 3)


class FakeGitHub:
    def __init__(self):
        self.files = {}

    def request(self, method, url, **kwargs):
        if url == API:
            return Mock(status_code=200, json=Mock(return_value={"private": True, "full_name": REPOSITORY}))
        current = self.files.get(url)
        if method == "GET":
            return Mock(status_code=200 if current else 404, json=Mock(return_value=current))
        change = kwargs["json"]
        if (current or {}).get("sha") != change.get("sha"):
            return Mock(status_code=409)
        data = base64.b64decode(change["content"])
        row = {"sha": RepositoryLedger.blob_sha(data), "content": change["content"],
               "type": "file", "size": len(data), "encoding": "base64"}
        self.files[url] = row
        return Mock(status_code=200 if current else 201, json=Mock(return_value={"content": row}))


class QueueTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.directory = Path(temporary.name)
        self.remote = FakeGitHub()

    def open(self, worker, *, initialize=False):
        ledger = RepositoryLedger("test-only", session=self.remote)
        path = self.directory / worker
        ledger.restore(path, allow_create=initialize)
        return closing(studio.connection(path, checkpoint=ledger.checkpoint))

    def edition(self, brand):
        result = []
        for slot in slots(DAY, brand, "instagram"):
            topic = f"{brand}-{slot}"
            digest = hashlib.sha256(topic.encode()).hexdigest()
            reel = slot.startswith("reel")
            truth = dict.fromkeys(QUALITY, True) | ({"curiosity": 9.0} if reel else {})
            receipt = json.dumps({"brand": brand, "topic_id": topic, "media_sha256": digest,
                                  "quality": truth}).encode()
            receipt_sha = hashlib.sha256(receipt).hexdigest()
            (self.directory / (receipt_sha + ".json")).write_bytes(receipt)
            item = {"slot": slot, "kind": "reel" if reel else "story_image", "title": topic,
                    "topic_id": topic, "sha256": digest, "ai_generated": False,
                    "url": f"https://media.example.org/{digest}" + (".mp4" if reel else ".jpg"),
                    "quality": {**truth, "receipt_sha256": receipt_sha}}
            if reel:
                item.update(voice=VOICES[brand], resolution=[1080, 1920], fps=30, duration_seconds=63.0,
                            captions={"instagram": "Instagram #bir #iki #uc", "facebook": "Facebook #bir"})
            result.append(item)
        return {"day": DAY.isoformat(), "brand": brand, "items": result}

    def seed(self):
        with self.open("worker-0", initialize=True) as db:
            for brand in BRANDS:
                result = studio.enqueue(db, self.edition(brand), "media.example.org",
                                        {"instagram": "101", "facebook": "201"}, evidence_dir=self.directory)
                self.assertEqual(result, 24)

    def test_all_48_survive_a_new_worker_and_do_not_duplicate(self):
        self.seed()
        with self.open("worker-1") as db:
            self.assertEqual(db.execute("SELECT count(*), count(DISTINCT sha) FROM delivery").fetchone()[:], (48, 24))
            for brand in BRANDS:
                self.assertEqual(studio.enqueue(db, self.edition(brand), "media.example.org",
                                               {"instagram": "101", "facebook": "201"},
                                               evidence_dir=self.directory), 0)

    def test_concurrent_write_cannot_overwrite_checkpoint_or_allocate_twice(self):
        self.seed()
        now = slots(DAY, "tarih", "instagram")["reel-1"][0]
        target = Mock()
        target.allocate.return_value = {"id": "700"}
        target.ready.return_value = False
        with self.open("worker-1") as first, self.open("worker-2") as second:
            studio.process(first, self.row(first), target, True, lambda: now, checker=Mock())
            with self.assertRaisesRegex(QueueUnavailable, "HTTP 409"):
                studio.process(second, self.row(second), target, True, lambda: now, checker=Mock())
        target.allocate.assert_called_once()

    def test_lost_publish_response_is_reconciled_without_second_send(self):
        self.seed()
        now = slots(DAY, "tarih", "instagram")["reel-1"][0]
        target = Mock()
        target.allocate.return_value = {"id": "700"}
        target.ready.return_value = True
        target.publish.side_effect = SystemExit("abrupt runner termination")
        with self.open("worker-1") as first, self.assertRaises(SystemExit):
            studio.process(first, self.row(first), target, True, lambda: now, checker=Mock())
        with self.open("worker-2") as second:
            self.assertEqual(self.row(second)["state"], "publishing")
            target.published.return_value = "715"
            studio.process(second, self.row(second), target, True, lambda: now + timedelta(minutes=1), checker=Mock())
        target.publish.assert_called_once()
        with self.open("worker-3") as third:
            self.assertEqual((self.row(third)["state"], self.row(third)["media_id"]), ("published", "715"))

    def test_missed_window_stays_expired_after_worker_exits(self):
        self.seed()
        now = slots(DAY, "tarih", "instagram")["reel-1"][0] + timedelta(minutes=25)
        target = Mock()
        with self.open("worker-1") as first:
            studio.process(first, self.row(first), target, True, lambda: now, checker=Mock())
        with self.open("worker-2") as second:
            self.assertEqual(self.row(second)["state"], "expired")
        target.allocate.assert_not_called()
        target.publish.assert_not_called()

    @staticmethod
    def row(db):
        return db.execute("SELECT * FROM delivery WHERE brand='tarih' AND platform='instagram' "
                          "AND slot='reel-1'").fetchone()
