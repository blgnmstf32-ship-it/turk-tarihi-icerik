"""Offline tests for the daily studio chain: render spec, edition assembly, live receipts and serving."""
from contextlib import closing
from datetime import date, datetime, timedelta
import hashlib
import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest
from unittest import mock

from PIL import Image

from scripts import media_studio as studio
from scripts import studio_cloud_tick as cloud
from scripts import studio_edition_assemble as assemble
from scripts import studio_edition_render as render
from scripts.studio_schedule import ISTANBUL, QUALITY, edition, slots

DAY = "2026-12-05"
SCRIPT = "\n".join(f"Cümle {i} burada anlatılıyor, merak uyandıran bir bilgi veriyor." for i in range(10))


def brief_row(brand, topic, slot, keywords):
    return {"topic_id": topic, "title": f"{topic} başlığı", "voice": "Charon" if brand == "tarih" else "Sulafat",
            "sources": [{"title": "Resmî kaynak", "url": "https://example.org/kaynak"}],
            "script": SCRIPT, "slot": slot, "keywords": keywords}


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


class RenderSpecTests(unittest.TestCase):
    def test_dec3_topics_keep_hand_tuned_plan(self):
        spec = render.spec_for("antikythera-disli", "tarih", {})
        self.assertIs(spec, render.TOPICS["antikythera-disli"])

    def test_new_topic_gets_ten_headings_and_five_story_cards(self):
        row = brief_row("tarih", "ani-belgesel", "reel-1", [])
        spec = render.spec_for("ani-belgesel", "tarih", row)
        self.assertEqual(len(spec["headings"]), 10)
        self.assertEqual(len(spec["stories"]), 5)
        self.assertTrue(all(0 < len(h) <= 34 for h in spec["headings"]))


class AssembleTests(unittest.TestCase):
    def build(self, root, *, score=92, passed=True, spare=False, failing=(), photos=None):
        brief = {"edition": DAY, "briefs": {
            "tarih": [brief_row("tarih", "ani-belgesel", "reel-1", ["Ani", "İpek Yolu", "Orta Çağ kentleri"]),
                      brief_row("tarih", "catalhoyuk-belgesel", "reel-2", ["Çatalhöyük", "Neolitik Anadolu"])]}}
        topics = ["ani-belgesel", "catalhoyuk-belgesel"]
        if spare:
            brief["briefs"]["tarih"].append(brief_row("tarih", "nan-madol-belgesel", "spare",
                                                      ["Nan Madol", "Pohnpei", "Mikronezya"]))
            topics.append("nan-madol-belgesel")
        (root / "brief").mkdir()
        (root / "brief" / "BRIEFS.json").write_text(json.dumps(brief, ensure_ascii=False))
        for topic in topics:
            folder = root / "reels" / topic
            folder.mkdir(parents=True)
            if photos is not None and topic == "ani-belgesel":
                (folder / "PHOTO_ATTRIBUTION.json").write_text(json.dumps(photos))
            video = folder / "REVIEW_REQUIRED_REEL.mp4"
            video.write_bytes(b"mp4" + topic.encode())
            (folder / "STATUS.json").write_text(json.dumps({
                "topic": topic, "voice": "Charon", "passed": passed and topic not in failing, "seconds": 66.0,
                "video_sha256": digest(video), "editorial_score": score}))
        stories = []
        for topic in topics:
            for index in (1, 2, 3, 5, 7):
                folder = root / "stories" / "tarih"
                folder.mkdir(parents=True, exist_ok=True)
                jpeg = folder / f"{topic}-story-{index:02}.jpg"
                Image.new("RGB", (1080, 1920), (index * 20, len(topic), 40)).save(jpeg)
                stories.append({"id": f"{topic}-story-{index:02}", "topic_id": topic, "brand": "tarih",
                                "title": f"Kart {index}", "file": f"tarih/{jpeg.stem}.png", "size": [1080, 1920],
                                "source": "https://example.org/kaynak", "jpeg_sha256": digest(jpeg)})
        (root / "stories" / "STORIES.json").write_text(json.dumps({"stories": stories}))

    def run_assembly(self, root):
        with mock.patch.object(assemble, "probe", return_value=([1080, 1920], "30/1", 66.0)):
            return assemble.assemble(root / "brief", root / "reels", root / "stories", root / "out")

    def test_complete_brand_passes_the_queue_validator(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.build(root)
            report = self.run_assembly(root)
            self.assertTrue(report["brands"]["tarih"]["packaged"], report)
            package = root / "out" / "editions" / "tarih"
            data = json.loads((package / "edition.json").read_text())
            day, brand, items = edition(data, assemble.HOST)
            self.assertEqual(set(items), set(slots(day, "tarih", "instagram")))
            for item in items.values():
                quality = dict(item["quality"])
                receipt = quality.pop("receipt_sha256")
                raw = (package / "quality" / f"{receipt}.json").read_bytes()
                self.assertEqual(hashlib.sha256(raw).hexdigest(), receipt)
                self.assertEqual(json.loads(raw), {"brand": "tarih", "topic_id": item["topic_id"],
                                                   "media_sha256": item["sha256"], "quality": quality})
                self.assertTrue((root / "out" / "site" / "media" / item["url"].rsplit("/", 1)[1]).is_file())
            reel = items["reel-1"]
            self.assertNotEqual(reel["captions"]["instagram"], reel["captions"]["facebook"])
            self.assertEqual(items["story-01"]["topic_id"], "ani-belgesel-story-01")
            self.assertEqual(items["story-06"]["topic_id"], "catalhoyuk-belgesel-story-01")

    def test_captions_name_the_topic_and_ask_for_a_share_without_engagement_bait(self):
        row = brief_row("tarih", "ani-belgesel", "reel-1", ["Ani", "İpek Yolu"])
        copy = assemble.captions("tarih", row)
        for platform, text in copy.items():
            with self.subTest(platform=platform):
                self.assertIn(assemble.SHARE_LINES["tarih"], text)
                self.assertLessEqual(len(text), 2200)
        self.assertIn("ani-belgesel başlığı hakkında kaynaklı kısa anlatım.", copy["instagram"])
        self.assertNotEqual(copy["instagram"], copy["facebook"])
        # The share line comes before the long source and disclosure block, so it is not cut off.
        self.assertLess(copy["instagram"].index(assemble.SHARE_LINES["tarih"]), copy["instagram"].index("Kaynak:"))
        lowered = " ".join(copy.values()).casefold()
        for bait in ("yorum yaz", "beğen", "takip et", "etiketle"):
            self.assertNotIn(bait, lowered)

    def test_failed_reel_or_low_score_blocks_the_brand(self):
        for kwargs in ({"passed": False}, {"score": 86}):
            with self.subTest(**kwargs), TemporaryDirectory() as tmp:
                root = Path(tmp)
                self.build(root, **kwargs)
                report = self.run_assembly(root)
                self.assertFalse(report["brands"]["tarih"]["packaged"])
                self.assertFalse((root / "out" / "editions" / "tarih" / "edition.json").exists())
                self.assertEqual(json.loads((root / "out" / "TOPICS.json").read_text()), [])


    def test_spare_reel_replaces_a_failed_primary_with_its_stories(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.build(root, spare=True, failing={"ani-belgesel"})
            report = self.run_assembly(root)
            row = report["brands"]["tarih"]
            self.assertTrue(row["packaged"], report)
            self.assertEqual(row["reels"], {"reel-1": "nan-madol-belgesel", "reel-2": "catalhoyuk-belgesel"})
            self.assertEqual(row["replaced"][0]["slot"], "reel-1")
            data = json.loads((root / "out" / "editions" / "tarih" / "edition.json").read_text())
            day, brand, items = edition(data, assemble.HOST)
            self.assertEqual(items["story-01"]["topic_id"], "nan-madol-belgesel-story-01")
            self.assertEqual(json.loads((root / "out" / "TOPICS.json").read_text()),
                             ["catalhoyuk-belgesel", "nan-madol-belgesel"])

    def test_one_passing_reel_without_spare_publishes_a_partial_day(self):
        from scripts import studio_tick
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.build(root, failing={"ani-belgesel"})
            report = self.run_assembly(root)
            row = report["brands"]["tarih"]
            self.assertTrue(row["packaged"] and row["partial"], report)
            package = root / "out" / "editions" / "tarih"
            data = json.loads((package / "edition.json").read_text())
            day, brand, items = edition(data, assemble.HOST)
            self.assertEqual(set(items), {"reel-2", "story-01", "story-02", "story-03", "story-04", "story-05"})
            self.assertEqual(items["story-01"]["topic_id"], "catalhoyuk-belgesel-story-01")
            with mock.patch.object(studio_tick.studio, "enqueue", return_value=12) as enqueue:
                studio_tick.ingest_edition(None, package, day, "tarih", {})
            enqueue.assert_called_once()
            self.assertEqual(json.loads((root / "out" / "TOPICS.json").read_text()), ["catalhoyuk-belgesel"])

    def test_photo_reel_gets_photo_disclosure_and_needs_licensed_credits(self):
        good = {"scene-01.jpg": {"license": "CC BY-SA 2.0", "attribution": "A · CC BY-SA 2.0 · Wikimedia Commons",
                                 "source": "https://commons.wikimedia.org/wiki/File:Ani.jpg"}}
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.build(root, photos=good)
            report = self.run_assembly(root)
            self.assertTrue(report["brands"]["tarih"]["packaged"], report)
            data = json.loads((root / "out" / "editions" / "tarih" / "edition.json").read_text())
            reel = next(item for item in data["items"] if item["topic_id"] == "ani-belgesel")
            self.assertIn("Wikimedia Commons", reel["captions"]["instagram"])
            other = next(item for item in data["items"] if item["topic_id"] == "catalhoyuk-belgesel")
            self.assertIn("arşiv fotoğrafı değildir", other["captions"]["instagram"])
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.build(root, photos={"scene-01.jpg": {"license": "", "attribution": "", "source": ""}})
            report = self.run_assembly(root)
            self.assertEqual(report["brands"]["tarih"]["reels"], {"reel-2": "catalhoyuk-belgesel"})

    def test_unused_spare_stays_available(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.build(root, spare=True)
            report = self.run_assembly(root)
            self.assertEqual(report["brands"]["tarih"]["replaced"], [])
            self.assertEqual(json.loads((root / "out" / "TOPICS.json").read_text()),
                             ["ani-belgesel", "catalhoyuk-belgesel"])

    def test_unvoiced_brand_is_reported_and_its_topics_stay_available(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.build(root)
            brief = json.loads((root / "brief" / "BRIEFS.json").read_text())
            brief["briefs"]["bakim"] = [brief_row("bakim", "nazik-cilt-bakimi", "reel-1", []),
                                        brief_row("bakim", "lazer-on-gorusme", "reel-2", [])]
            (root / "brief" / "BRIEFS.json").write_text(json.dumps(brief, ensure_ascii=False))
            (root / "brief" / "voices").mkdir()
            (root / "brief" / "voices" / "VOICED.json").write_text(json.dumps({"brands": ["tarih"]}))
            report = self.run_assembly(root)
            self.assertTrue(report["brands"]["tarih"]["packaged"])
            self.assertEqual(report["brands"]["bakim"]["problems"][0]["reason"], "narration_not_recorded")
            spent = json.loads((root / "out" / "TOPICS.json").read_text())
            self.assertEqual(spent, ["ani-belgesel", "catalhoyuk-belgesel"])


class SpareBriefTests(unittest.TestCase):
    def test_only_a_recorded_spare_is_produced(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            rows = [brief_row("tarih", "ani-belgesel", "reel-1", []),
                    brief_row("tarih", "catalhoyuk-belgesel", "reel-2", []),
                    brief_row("tarih", "nan-madol-belgesel", "spare", [])]
            (root / "BRIEFS.json").write_text(json.dumps({"edition": DAY, "briefs": {"tarih": rows}}))
            (root / "voices").mkdir()
            voiced = {"brands": ["tarih"], "recorded": ["ani-belgesel", "catalhoyuk-belgesel"]}
            (root / "voices" / "VOICED.json").write_text(json.dumps(voiced))
            self.assertEqual(set(render.reviewed(root)), {"ani-belgesel", "catalhoyuk-belgesel"})
            voiced["recorded"].append("nan-madol-belgesel")
            (root / "voices" / "VOICED.json").write_text(json.dumps(voiced))
            self.assertIn("nan-madol-belgesel", render.reviewed(root))


class StatusReportTests(unittest.TestCase):
    def test_report_flags_missing_package_and_held_posts(self):
        from scripts import studio_status_report as status
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            db = studio.connection(root / "delivery-bakim.sqlite3")
            for slot, state, reason in (("story-01", "published", None), ("story-02", "held", "upload_retry_limit"),
                                        ("story-03", "scheduled", "rescheduled_after_missed_slot")):
                db.execute("INSERT INTO delivery (brand,platform,day,slot,account,sha,due,deadline,item,pilot,state,reason) "
                           "VALUES ('bakim','instagram',?,?,'1',?,0,0,'{}',0,?,?)", (DAY, slot, slot, state, reason))
            db.commit()
            db.close()
            assembly = {"brands": {"tarih": {"packaged": True, "items": 12, "replaced": []},
                                   "bakim": {"packaged": False, "problems": [{"reason": "quality_gate"}]}}}
            text, alert = status.report(DAY, assembly, root, [])
            self.assertTrue(alert)
            self.assertIn("Bakım Instagram: 1/3 yayında, 1 sırada, 1 kaçan paylaşım ileri alındı", text)
            self.assertIn("Bakım için yarın paylaşım yok", text)
            self.assertIn("Tarih: kuyruk okunamadı", text)


class ReceiptTests(unittest.TestCase):
    def row(self, platform, slot):
        return {"brand": "bakim", "platform": platform, "account": "1", "slot": slot}

    def test_recorded_live_publications_open_only_their_channel(self):
        db = studio.connection(":memory:")
        self.assertTrue(studio.pilot_passed(db, self.row("facebook", "reel-1")))
        self.assertTrue(studio.pilot_passed(db, self.row("instagram", "story-03")))
        self.assertTrue(studio.pilot_passed(db, {**self.row("instagram", "reel-1"), "brand": "tarih"}))
        self.assertTrue(studio.pilot_passed(db, {**self.row("facebook", "reel-1"), "brand": "tarih"}))
        with mock.patch.object(studio, "LIVE_RECEIPTS", Path("/nonexistent/receipts.json")):
            self.assertFalse(studio.pilot_passed(db, {**self.row("facebook", "reel-1"), "brand": "tarih"}))


class FakeLedger:
    """Stand-in for the private GitHub file: optimistic writes with a revision counter."""
    store = {}

    def __init__(self, token, *, queue, session=None):
        self.queue, self.sha = queue, None

    def restore(self, path, *, allow_create=False):
        data, revision = self.store.get(self.queue, (None, None))
        if data is None:
            if not allow_create:
                raise cloud.QueueUnavailable("missing")
        else:
            path.write_bytes(data)
        self.sha = revision

    def checkpoint(self, db):
        current = self.store.get(self.queue, (None, None))[1]
        if current != self.sha:
            raise cloud.QueueUnavailable("Private queue checkpoint rejected (HTTP 409)")
        self.sha = (current or 0) + 1
        self.store[self.queue] = (db.serialize(), self.sha)


class ServeTests(unittest.TestCase):
    def setUp(self):
        FakeLedger.store = {}
        patcher = mock.patch.object(cloud, "RepositoryLedger", FakeLedger)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.env = {"STUDIO_QUEUE_TOKEN": "x"}
        cloud.pulse("tarih", self.env, initialize=True)

    def clock(self, start):
        state = {"now": start}

        def now():
            return state["now"]

        def wait(seconds):
            state["now"] += timedelta(seconds=seconds)
        return now, wait

    def test_one_run_serves_until_its_budget_and_releases_the_lease(self):
        now, wait = self.clock(datetime(2026, 12, 5, 7, 30, tzinfo=ISTANBUL))
        calls = []
        with mock.patch.object(studio, "dispatch", side_effect=lambda *a, **k: calls.append(a[2]) or []):
            result = cloud.serve("tarih", self.env, 30, None, owner="run-1", clock=now, wait=wait)
        self.assertEqual(result["mode"], "serve")
        self.assertGreater(result["passes"], 30)
        self.assertEqual(set(calls), {"instagram", "facebook"})
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "q.sqlite3"
            path.write_bytes(FakeLedger.store["queue/delivery-tarih.sqlite3"][0])
            with closing(sqlite3.connect(path)) as db:
                self.assertEqual(db.execute("SELECT count(*) FROM serve_lease").fetchone()[0], 0)
        revisions = FakeLedger.store["queue/delivery-tarih.sqlite3"][1]
        self.assertLess(revisions, 10, "lease refreshes must not commit on every pass")

    def test_second_run_stands_by_while_the_lease_is_live(self):
        start = datetime(2026, 12, 5, 9, 0, tzinfo=ISTANBUL)
        cloud.with_queue("tarih", self.env, lambda db, ledger: cloud.lease(db, "run-1", start))
        now, wait = self.clock(start)
        with mock.patch.object(studio, "dispatch", return_value=[]) as dispatched:
            result = cloud.serve("tarih", self.env, 10, None, owner="run-2", clock=now, wait=wait)
        dispatched.assert_not_called()
        self.assertEqual(result["passes"], 0)

    def test_serving_stops_at_the_daily_stop_time(self):
        from datetime import time
        now, wait = self.clock(datetime(2026, 12, 5, 22, 50, tzinfo=ISTANBUL))
        with mock.patch.object(studio, "dispatch", return_value=[]):
            result = cloud.serve("tarih", self.env, 300, time(23, 0), owner="run-1", clock=now, wait=wait)
        self.assertLessEqual(datetime.fromisoformat(result["stopped_at"]),
                             datetime(2026, 12, 5, 23, 0, 30, tzinfo=ISTANBUL))


if __name__ == "__main__":
    unittest.main()


class CatalogLengthTests(unittest.TestCase):
    """Narrations shorter than ~130 words recorded under 60 s on 3 Dec and stopped the whole edition."""

    def test_every_history_reel_script_fits_a_60_to_75_second_take(self):
        rows = [r for r in json.loads((Path(__file__).resolve().parents[1] / "data/topics.json").read_text())
                if r.get("narration") and r.get("sources")]
        self.assertGreaterEqual(len(rows), 16)
        for row in rows:
            with self.subTest(topic=row["id"]):
                self.assertEqual(len(row["narration"]), 10)
                self.assertTrue(136 <= sum(len(line.split()) for line in row["narration"]) <= 150)
                self.assertTrue(all(s["url"].startswith("https://") for s in row["sources"]))

    def test_every_beauty_reel_script_is_long_enough_and_valid(self):
        from scripts import beauty_production
        topics = json.loads(beauty_production.CATALOG.read_text())["topics"]
        self.assertGreaterEqual(len(topics), 12)
        for key in topics:
            with self.subTest(topic=key):
                row = beauty_production.load_topic(key)
                beauty_production.make_plan(row)
                self.assertTrue(130 <= sum(len(b["text"].split()) for b in row["beats"]) <= 150)

    def test_topic_memory_backlog_is_well_formed(self):
        memory = json.loads((Path(__file__).resolve().parents[1] / "data/topic_memory.json").read_text())
        self.assertTrue(memory["backlog"])
        self.assertTrue(all(row["status"] in {"needs_research", "idea"} and row["reason"] for row in memory["backlog"]))


class BackupNarratorTests(unittest.TestCase):
    """The owner-approved yazgi-tts-1 male-04 voice steps in only when Charon could not be recorded."""

    class Engine:
        def __init__(self, seconds):
            self.seconds = seconds

        def say(self, text, voice):
            import numpy
            assert voice == "male-04"
            return numpy.zeros(int(24000 * self.seconds), dtype="float32")

    def brief(self):
        script = "\n".join(f"Satır {i} tarih anlatısı." for i in range(10))
        return {"edition": DAY, "briefs": {
            "tarih": [{"topic_id": "ani-belgesel", "script": script}],
            "bakim": [{"topic_id": "nazik-cilt-bakimi", "script": script}]}}

    def run_narrate(self, take_status, seconds=68.0):
        from scripts import studio_next_brief as nb
        from scripts import yazgi_voice
        calls = []

        def fake_take(topic, budget, folder, **kwargs):
            calls.append(topic["id"])
            return {"id": topic["id"], "status": take_status, "http_status": 429 if take_status == "provider_quota" else 200,
                    "voice": "Charon", "api_calls": 1}

        real_record = yazgi_voice.record

        def fake_record(key, brand, script, folder):
            return real_record(key, brand, script, folder, engine=(self.Engine(seconds), 24000))
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        with mock.patch.object(nb, "take", side_effect=fake_take), \
             mock.patch.object(nb, "known_free_key", return_value="key"), \
             mock.patch.object(nb.yazgi_voice, "available", return_value=True), \
             mock.patch.object(nb.yazgi_voice, "record", side_effect=fake_record):
            report = nb.narrate(self.brief(), Path(tmp.name) / "voices", Path(tmp.name) / "q.sqlite3")
        return report, Path(tmp.name) / "voices"

    def test_quota_failure_uses_backup_for_history_only(self):
        report, folder = self.run_narrate("provider_quota")
        recorded = {r["id"]: r for r in report["takes"] if r["status"] == "recorded"}
        self.assertEqual(set(recorded), {"ani-belgesel"})
        take = recorded["ani-belgesel"]
        self.assertEqual((take["voice"], take["model"]), ("yazgi-male-04", "yazgi-tts-1"))
        import wave
        with wave.open(str(folder / "ani-belgesel.wav"), "rb") as stream:
            self.assertAlmostEqual(stream.getnframes() / stream.getframerate(), 68.0, places=2)
            self.assertEqual(stream.getsampwidth(), 2)

    def test_backup_respects_the_reel_duration_rule(self):
        report, folder = self.run_narrate("provider_error", seconds=81.6)
        self.assertFalse(any(r["status"] == "recorded" for r in report["takes"]))
        self.assertFalse((folder / "ani-belgesel.wav").exists())

    def test_queue_and_assembly_accept_only_listed_narrators(self):
        from scripts.studio_schedule import NARRATORS
        self.assertEqual(NARRATORS["tarih"], {"Charon", "yazgi-male-04"})
        self.assertEqual(NARRATORS["bakim"], {"Sulafat"})
