import json
import re
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from PIL import Image, ImageColor

from scripts import beauty_studio, daily_editorial, instagram_brand_design
from scripts.instagram_brand import ROOT, identity, profiles
from scripts.instagram_content_calendar import DATA, thirty_days
from scripts.reels_editorial import specialist_guidance
from scripts.skill_registry import registry_view


class InstagramBrandTests(unittest.TestCase):
    def test_independent_brand_contract_keeps_voice_and_approval_locks(self):
        history, beauty = identity("tarih"), identity("bakim")
        self.assertEqual(history["name"], "Tarihin Bilinmeyen Gerçekleri")
        self.assertEqual(beauty["name"], "Bir Damla Merak")
        self.assertEqual(beauty["name_status"], "fixed")
        self.assertEqual((history["selected_design"]["mark"], beauty["selected_design"]["mark"]), ("arch", "wave"))
        self.assertEqual((history["target_username"], beauty["target_username"]),
                         ("tarihinbilinmeyen_gercekleri", "guzellikkisiselbakim.tr"))
        self.assertEqual((history["voice"], beauty["voice"]), ("Charon", "Sulafat"))
        self.assertNotEqual(history["colors"], beauty["colors"])
        for brand, profile in (("tarih", history), ("bakim", beauty)):
            self.assertEqual(profile["design_status"], "approved")
            self.assertTrue(profile["human_review_required"])
            self.assertFalse(profile["auto_publish"])
            self.assertLessEqual(len(profiles()["brands"][brand]["languages"]["tr"]["bio"]), 150)
        for platform in ("facebook", "tiktok", "youtube"):
            with self.assertRaises(ValueError):
                identity("tarih", platform=platform)
        with self.assertRaises(KeyError):
            identity("bakim", language="en")

    def test_name_choices_and_calendar_are_draft_only(self):
        options = json.loads((DATA / "profil_adaylari.json").read_text(encoding="utf-8"))
        self.assertEqual(len({row["name"] for row in options["bakim"]["names"]}), 10)
        handles = options["tarih"]["handles"] + [handle for row in options["bakim"]["names"] for handle in row["handles"]]
        self.assertEqual(len(set(handles)), 35)
        self.assertTrue(all(re.fullmatch(r"[a-z0-9_.]{1,30}", handle) for handle in handles))
        for brand in ("tarih", "bakim"):
            days = list(thirty_days(brand))
            self.assertEqual([row["gün"] for row in days], list(range(1, 31)))
            self.assertEqual(len({row["açılış"] for row in days}), 30)
            self.assertEqual(len({row["konu"] for row in days}), 30)
            slots = list(daily_editorial.STORY_TIMES)
            self.assertTrue(all(row["reels"] == 1 and row["durum"] == "editoryal_taslak"
                                and [story["saat"] for story in row["stories"]] == slots for row in days))
            self.assertEqual(len({story["brief"] for row in days for story in row["stories"]}), 300)

    def test_assignments_resolve_to_existing_specialists(self):
        for brand, filename in (("tarih", "agents.json"), ("bakim", "beauty_agents.json")):
            roster = json.loads((ROOT / "config" / filename).read_text(encoding="utf-8"))
            roles = {role["id"]: role for role in roster if 1 <= role["id"] <= 20}
            self.assertEqual(len(roles), 20)
            for role_id, expected in profiles()["brands"][brand]["role_tasks"].items():
                self.assertEqual(specialist_guidance(roles[int(role_id)], brand)["brand_assignment"], expected)
        self.assertEqual(len(registry_view()["entries"]), 175)

    def test_production_story_palettes_and_cover_output(self):
        with TemporaryDirectory() as folder:
            out = Path(folder)
            source = out / "source.png"
            Image.new("RGB", (500, 500), "#a9afb8").save(source)
            history = daily_editorial.story_candidates(daily_editorial.load_json(daily_editorial.STORY_CATALOGUE))[0]
            beauty_profile = daily_editorial.load_json(beauty_studio.PROFILES)["bakim"]
            beauty = daily_editorial.load_json(beauty_studio.DATA)[0]
            daily_editorial.render_story(out / "tarih.png", history)
            beauty_studio.draw_story(out / "bakim.png", beauty_profile, beauty)
            daily_editorial.render_story(out / "locked.png", history, branded=False)
            self.assertNotEqual((out / "tarih.png").read_bytes(), (out / "locked.png").read_bytes())
            for brand, role in (("tarih", "base"), ("bakim", "paper")):
                color = ImageColor.getrgb(identity(brand)["colors"][role])
                with Image.open(out / f"{brand}.png") as image:
                    self.assertEqual((image.size, image.getpixel((0, 1919))), ((1080, 1920), color))
                cover = out / f"{brand}.jpg"
                instagram_brand_design.cover(cover, brand, "Bir ayrıntıya yakından bak", image=source)
                with Image.open(cover) as image:
                    shade = image.getpixel((20, 1820))
                    self.assertEqual((image.size, image.format), ((1080, 1920), "JPEG"))
                    self.assertLess(max(abs(a-b) for a, b in zip(shade, color)), 4)
