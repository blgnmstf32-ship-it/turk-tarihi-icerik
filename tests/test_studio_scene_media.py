from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest import mock

from PIL import Image, ImageDraw, ImageOps

from scripts import studio_scene_media as scene_media


def fake_fetch(count):
    def fetch(topic, folder, limit, **kwargs):
        folder.mkdir(parents=True, exist_ok=True)
        found = []
        for index in range(count):
            image = Image.new("RGB", (1080, 1920), (20, 20, 20))
            draw = ImageDraw.Draw(image)
            for row in range(8):
                for col in range(9):
                    if (index >> ((row + col) % 6)) & 1 or (row * 3 + col * index) % 5 == 0:
                        draw.rectangle((col * 120, row * 240, col * 120 + 119, row * 240 + 239), fill=(230, 230, 230))
            name = f"{index + 1:02d}_commons.jpg"
            image.save(folder / name)
            found.append({"file": name, "title": f"Ani archaeological ruins {index}", "artist": "Example Author",
                          "license": "CC BY-SA 4.0", "description_url": f"https://commons.wikimedia.org/wiki/File:{index}.jpg",
                          "query": "Ani archaeological site", "framing": "portrait_crop"})
        return found
    return fetch


class ScenePhotoTests(unittest.TestCase):
    def test_photos_spread_over_scenes_with_credits_and_last_scene_kept(self):
        with TemporaryDirectory() as tmp:
            names, motions, receipts = scene_media.scene_photos("ani-belgesel", 10, Path(tmp), fetch=fake_fetch(4))
            used = [i for i, name in enumerate(names) if name]
            self.assertEqual(used[0], 0)
            self.assertIsNone(names[-1])
            self.assertEqual(set(receipts), {name for name in names if name})
            for index in used:
                receipt = receipts[names[index]]
                self.assertIn("CC BY-SA 4.0 · Wikimedia Commons", receipt["attribution"])
                self.assertEqual(receipt["delivered_sha256"], scene_media.digest(Path(tmp) / names[index]))
            self.assertEqual(len({motions[i] for i in used}), len(used))

    def test_prepared_photos_load_offline_and_tampering_is_refused(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            names = scene_media.prepare("ani-belgesel", 10, folder, fetch=fake_fetch(3))
            loaded, motions, receipts = scene_media.load_prepared(folder, "ani-belgesel", 10)
            self.assertEqual(loaded, names)
            self.assertEqual(set(motions), {i for i, n in enumerate(names) if n})
            with self.assertRaisesRegex(ValueError, "another Reel"):
                scene_media.load_prepared(folder, "uluburun-batigi", 10)
            (folder / names[0]).write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "diverged"):
                scene_media.load_prepared(folder, "ani-belgesel", 10)
            self.assertEqual(scene_media.load_prepared(Path(tmp) / "none", "x", 10), ([None] * 10, {}, {}))

    def test_homonyms_are_not_used(self):
        def entry(title, page):
            return {"title": title, "description_url": "https://commons.wikimedia.org/wiki/File:" + page,
                    "query": "Ani archaeological site"}
        self.assertFalse(scene_media.relevant(entry("Smooth-billed ani (Crotophaga ani) GC", "Crotophaga_ani.jpg")))
        self.assertFalse(scene_media.relevant(entry("Aat Ani Zamindar Bari notice (4)", "Aat_Ani.jpg")))
        self.assertTrue(scene_media.relevant({**entry("Cathedral of Ani", "Ani_cathedral.jpg"),
                                              "query": "Ani Cathedral Turkey"}))
        self.assertTrue(scene_media.relevant(entry("Ani ruins, archaeological site", "Ani_site.jpg")))

    def test_stock_clips_pass_the_filters(self):
        def fetch(topic, folder, limit, **kwargs):
            folder.mkdir(parents=True, exist_ok=True)
            found = []
            for index in range(3):
                frame = Image.new("RGB", (1080, 1920), (20, 20, 20))
                draw = ImageDraw.Draw(frame)
                for k in range(12):
                    if (k * (index + 3)) % 5 < 2:
                        draw.rectangle(((k % 4) * 270, (k // 4) * 640, (k % 4) * 270 + 269, (k // 4) * 640 + 639),
                                       fill=(240, 240, 240))
                frame.save(folder / f"{index}.jpg")
                (folder / f"{index}.mp4").write_bytes(b"clip")
                found.append({"file": f"{index}.jpg", "video": f"{index}.mp4", "title": "lips cosmetics",
                              "artist": f"P{index}", "license": "Pixabay Content License",
                              "description_url": "https://pixabay.com/videos/x", "query": "lip balm",
                              "framing": "stock_video_center", "source_collection": "pixabay"})
            return found
        with TemporaryDirectory() as tmp, mock.patch.object(scene_media.pixabay_media, "probe", return_value={}):
            names, _, receipts = scene_media.scene_photos("dudak-yalamak", 10, Path(tmp), fetch=fetch, locator=False)
            self.assertEqual(sum(1 for n in names if n and n.endswith(".mp4")), 3)

    def test_explicit_photos_are_never_used(self):
        self.assertFalse(scene_media.relevant({"title": "Gobekli Tepe ithyphallic statue", "query": "Gobekli Tepe museum",
                                               "description_url": "https://commons.wikimedia.org/wiki/File:x.jpg"}))

    def test_wide_photos_give_second_crops_when_photos_are_few(self):
        def fetch(topic, folder, limit, **kwargs):
            folder.mkdir(parents=True, exist_ok=True)
            found = []
            for index in range(2):
                wide = Image.new("RGB", (2560, 1600), (30, 30, 30))
                draw = ImageDraw.Draw(wide)
                for k in range(16):
                    shade = (k * 37 + index * 90) % 255
                    draw.rectangle((k * 160, (k * 97) % 1400, k * 160 + 150, (k * 97) % 1400 + 200 + 40 * index),
                                   fill=(shade, 255 - shade, (shade * 3) % 255))
                full = f"{index + 1:02d}_commons_full.jpg"
                wide.save(folder / full)
                crop = ImageOps.fit(wide, (1080, 1920))
                name = f"{index + 1:02d}_commons.jpg"
                crop.save(folder / name)
                found.append({"file": name, "full": full, "title": f"Ani ruins site {index}", "artist": f"A{index}",
                              "license": "CC BY 4.0", "description_url": f"https://commons.wikimedia.org/wiki/File:{index}.jpg",
                              "query": "Ani archaeological site", "framing": "landscape_crop"})
            return found
        with TemporaryDirectory() as tmp:
            names, _, receipts = scene_media.scene_photos("ani-belgesel", 10, Path(tmp), fetch=fetch)
            framings = [receipt["framing"] for receipt in receipts.values()]
            self.assertTrue(any(f.startswith("second_crop_") for f in framings), framings)
            self.assertEqual(len(framings), sum(1 for name in names if name))

    def test_crops_of_one_photo_are_never_neighbours(self):
        with TemporaryDirectory() as tmp:
            pool = Path(tmp)
            entries = []
            for name, color, full in (("a.jpg", (200, 40, 40), "A"), ("a_left.jpg", (190, 50, 40), "A"),
                                      ("b.jpg", (30, 60, 200), "B"), ("c.jpg", (40, 200, 60), "C")):
                Image.new("RGB", (1080, 1920), color).save(pool / name)
                entries.append({"file": name, "full": full})
            ordered = scene_media.contrast_order(entries, pool)
            self.assertEqual(ordered[0]["file"], "a.jpg")
            for first, second in zip(ordered, ordered[1:]):
                self.assertNotEqual(first["full"], second["full"])

    def test_unknown_topic_keeps_every_diagram(self):
        with TemporaryDirectory() as tmp:
            self.assertEqual(scene_media.scene_photos("yok", 10, Path(tmp), fetch=fake_fetch(3)),
                             ([None] * 10, {}, {}))


if __name__ == "__main__":
    unittest.main()


class PaceTests(unittest.TestCase):
    def test_long_lines_become_two_scenes_without_changing_the_words(self):
        from scripts.studio_edition_render import MAX_SCENES, paced
        lines = ["Kanca cümlesi burada duruyor."] + [
            f"Bu uzun cümle {i} numaralı sahnede anlatılıyor. Sonra ikinci cümle de biraz daha devam ediyor."
            for i in range(8)] + ["Kaynaklar açıklamada yer alıyor ve okunabilir."]
        out, headings = paced(lines, [f"h{i}" for i in range(len(lines))])
        self.assertEqual(len(out), MAX_SCENES)
        self.assertEqual(len(out), len(headings))
        self.assertEqual(" ".join(out), " ".join(lines))
        self.assertEqual((out[0], out[-1]), (lines[0], lines[-1]))
        self.assertTrue(any(part.endswith("anlatılıyor.") for part in out))

    def test_queries_gain_extra_angles_on_the_main_subject(self):
        queries = scene_media.queries_for("gobeklitepe-belgesel")
        self.assertGreater(len(queries), 6)
        self.assertEqual(len(queries), len(set(queries)))


class SpeechAnchorTests(unittest.TestCase):
    def test_recogniser_spelling_and_joined_words_still_anchor(self):
        from scripts.render_capacity_15g import matches, tokens
        expected = tokens("Kahvehaneler İstanbul'da yasaklandı ama halk vazgeçmedi")
        heard = {"words": [{"text": t, "start": i * .4, "end": i * .4 + .35} for i, t in
                           enumerate(["Kahvehanaler", "İstanbulda", "yasaklandı", "ama", "halk", "vazgeçmedi"])]}
        found = matches(expected, heard)
        self.assertIn(0, found)
        self.assertEqual(found[3], (.8, 1.15))

    def test_missing_first_word_is_estimated_from_its_neighbour(self):
        from scripts.render_capacity_15g import estimate_anchor
        words = ["Sonra", "padişah", "yasağı", "kaldırdı."]
        start, end = estimate_anchor(words, [0, 1, 2, 3], {1: (10.0, 10.5), 2: (10.5, 11.0)}, floor=8.0)
        self.assertLess(start, 10.0)
        self.assertGreaterEqual(start, 9.4)
        self.assertLessEqual(end, 10.0)
        self.assertIsNone(estimate_anchor(words, [0, 1, 2, 3], {}, floor=0))
