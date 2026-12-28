"""Script tests: python -m unittest discover -s tests

Needs pillow and fpdf2. The PDF text checks also need pypdfium2 and are skipped without it.
"""
import base64
import contextlib
import hashlib
import io
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
from PIL import Image, ImageDraw  # noqa: E402

import draw  # noqa: E402
import guide  # noqa: E402
import paper  # noqa: E402
import plan  # noqa: E402
import shots  # noqa: E402

ASSETS = HERE / "assets"
TRUTH = json.loads((ASSETS / "truth.json").read_text("utf-8"))
try:
    import pypdfium2
except ImportError:
    pypdfium2 = None


def run(*arguments):
    with contextlib.redirect_stdout(io.StringIO()) as printed:
        code = guide.main([str(argument) for argument in arguments])
    return code, printed.getvalue()


def hashes(folder):
    return {path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in folder.iterdir()}


class Base(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.work = self.root / "work"

    def write(self, **fields):
        value = {"title": "Do a thing", "steps": [{"title": "Press it", "do": "Press **OK**."}], **fields}
        (self.work / "guide.json").write_text(json.dumps(value), "utf-8")

    def start(self, name="invite", **fields):
        self.assertEqual(run("scan", ASSETS / name, self.work)[0], 0)
        self.write(**fields)

    def faults(self, **fields):
        self.start(**fields)
        code, text = run("check", self.work)
        self.assertEqual(code, 1, text)
        return text


class Scan(Base):
    def test_numbers_follow_the_natural_file_order(self):
        folder = self.root / "in"
        folder.mkdir()
        for place, name in enumerate(("shot 10.png", "shot 2.png", "shot 1.jpg")):
            Image.new("RGB", (300, 200), (place * 60, 9, 9)).save(folder / name)
        _, text = run("scan", folder, self.work)
        self.assertRegex(text, r"(?s)shot 1: shot 1\.jpg.*shot 2: shot 2\.png.*shot 3: shot 10\.png")

    def test_old_screenshots_keep_their_numbers(self):
        folder = self.root / "in"
        folder.mkdir()
        Image.new("RGB", (300, 200), "red").save(folder / "b.png")
        run("scan", folder, self.work)
        Image.new("RGB", (300, 200), "blue").save(folder / "a.png")
        run("scan", folder, self.work)
        book = json.loads((self.work / "shots.json").read_text("utf-8"))
        self.assertEqual({shot["name"]: shot["id"] for shot in book["shots"]}, {"a.png": 2, "b.png": 1})

    def test_the_screenshots_are_never_changed(self):
        before = hashes(ASSETS / "invite")
        self.start(steps=[{"title": "Open", "do": "Click it.", "shot": 2, "marks": [[670, 229, 738, 268]]}], cover={"2": [[270, 340, 560, 370]]})
        self.assertEqual(run("build", self.work)[0], 0)
        self.assertEqual(hashes(ASSETS / "invite"), before)

    def test_a_copy_of_a_screenshot_is_named(self):
        folder = self.root / "in"
        folder.mkdir()
        for name in ("a.png", "b.png"):
            Image.open(ASSETS / "invite" / "01-home.png").save(folder / name)
        self.assertIn("almost the same as shot 1", run("scan", folder, self.work)[1])

    def test_a_broken_picture_is_skipped_and_named(self):
        folder = self.root / "in"
        folder.mkdir()
        Image.new("RGB", (300, 200), "red").save(folder / "a.png")
        (folder / "b.png").write_text("not a picture")
        code, text = run("scan", folder, self.work)
        self.assertEqual(code, 0)
        self.assertIn("b.png cannot be read", text)

    def test_refused_folders(self):
        folder = self.root / "in"
        folder.mkdir()
        self.assertIn("no screenshots", run("scan", folder, self.work)[1])
        self.assertIn("no such folder", run("scan", self.root / "nope", self.work)[1])
        code, text = run("scan", ASSETS / "invite", ASSETS / "invite" / "work")
        self.assertEqual(code, 1)
        self.assertIn("inside the screenshot folder", text)

    def test_a_see_through_picture_is_put_on_white(self):
        path = self.root / "a.png"
        Image.new("RGBA", (40, 40), (0, 0, 0, 0)).save(path)
        self.assertEqual(shots.load(path).getpixel((5, 5)), (255, 255, 255))

    def test_the_ruler_shows_real_pixels(self):
        image = Image.new("RGB", (3000, 1000), "white")
        ImageDraw.Draw(image).rectangle((1000, 0, 1010, 999), fill="black")
        sheet = shots.ruled(image, (0, 0, 3000, 1000), 0.5)
        self.assertLess(sum(sheet.getpixel((shots.RULER + 502, shots.RULER + 210))), 300)
        self.assertGreater(sum(sheet.getpixel((shots.RULER + 520, shots.RULER + 210))), 600)

    def test_zoom(self):
        self.start()
        self.assertEqual(run("zoom", self.work, 3, 1200, 60, 1440, 140)[0], 0)
        with Image.open(self.work / "look" / "zoom-3.png") as image:
            self.assertGreater(image.width, 900)
        self.assertIn("there is no shot 9", run("zoom", self.work, 9, 0, 0, 90, 90)[1])
        self.assertIn("outside shot 3", run("zoom", self.work, 3, 5000, 0, 5100, 90)[1])
        self.assertEqual(run("zoom", self.work, 3, "x", 0, 1, 2)[0], 2)


class Check(Base):
    def test_a_complete_guide_passes(self):
        self.start(steps=[{"title": "Open", "do": "Click it.", "shot": 3, "marks": [[1267, 88, 1394, 127]]}])
        code, text = run("check", self.work)
        self.assertEqual(code, 0, text)
        self.assertIn("not used in the guide: shot 1, 2, 4, 5", text)

    def test_a_screenshot_that_was_never_zoomed_is_named(self):
        self.start(cover={"1": [[1180, 15, 1420, 43]]}, steps=[
            {"title": "A", "do": "x", "shot": 2, "marks": [[670, 229, 738, 268]]}, {"title": "B", "do": "x", "shot": 3, "marks": [[1285, 88, 1412, 127]]},
            {"title": "C", "do": "x", "shot": 4}, {"title": "D", "do": "x", "shot": 1}])
        run("zoom", self.work, 3, 1200, 60, 1440, 160)
        self.assertIn("you did not zoom in on shot 1, 2;", run("check", self.work)[1])
        for number in (1, 2):
            run("zoom", self.work, number, 600, 10, 1440, 300)
        self.assertNotIn("did not zoom", run("check", self.work)[1])

    def test_missing_and_unknown_fields(self):
        text = self.faults(title=" ", stpes=[], steps=[{"do": "x", "mark": []}])
        for part in ("title is missing", "unknown field 'stpes'", "unknown field 'mark'", "step 1: title is missing"):
            self.assertIn(part, text)

    def test_a_shot_that_is_not_a_number(self):
        text = self.faults(cover=None, steps=[{"title": "A", "do": "x", "shot": [1]}, {"title": "B", "do": "x", "shot": "2"}])
        self.assertIn("step 1: there is no shot [1]", text)
        self.assertIn("step 2: there is no shot 2", text)

    def test_wrong_boxes(self):
        text = self.faults(cover={"1": [[1, 2, 3]], "8": []}, steps=[
            {"title": "A", "do": "x", "shot": 1, "marks": [[10, 10, 5, 20], [0, 0, 9999, 10], [1.5, 2, 3, 4]]},
            {"title": "B", "do": "x", "shot": 1, "marks": [1, 2, 3, 4]}, {"title": "C", "do": "x", "shot": 77},
            {"title": "D", "do": "x", "marks": [[1, 1, 9, 9]]},
            {"title": "E", "do": "x", "shot": 1, "crop": [0, 0, 100, 100], "marks": [[200, 200, 300, 300]]}])
        for part in ("cover 1 of shot 1: give four", "there is no shot 8", "left must be less", "outside shot 1, which is 1440x900",
                     "mark c: give four", "step 2: marks must be a list of boxes", "no shot 77", "step 4 has marks or a crop but no shot",
                     "step 5 mark a is outside the crop"):
            self.assertIn(part, text)

    def test_every_one_of_several_marks_is_in_the_text(self):
        two = [[498, 294, 942, 338], [837, 445, 942, 484]]
        self.assertIn("put {b} in the text", self.faults(steps=[{"title": "A", "do": "Fill in {a}.", "shot": 4, "marks": two}]))
        self.write(steps=[{"title": "A", "do": "Fill in {a}, {b} and {c}.", "shot": 4, "marks": two}])
        self.assertIn("the text names mark c", run("check", self.work)[1])

    def test_private_data_in_the_text_is_refused(self):
        text = self.faults(intro="Ask jonas@northquay-mail.com", steps=[{"title": "A", "do": "Call +31 6 5550 1842."},
                                                                      {"title": "B", "do": "Paste hd_live_7Qm2xVt94LrKp8Zb1NwY6sEa"}])
        for part in ("an e-mail address (jonas@northquay-mail.com)", "a long number (+31 6 5550 1842)", "a key or token"):
            self.assertIn(part, text)

    def test_public_and_made_up_addresses_may_stay(self):
        self.start(public=["Help@Harbor.io"], steps=[{"title": "A", "do": "Write to help@harbor.io or name@example.com. Order 2026 of 12345."}])
        code, text = run("check", self.work)
        self.assertEqual(code, 0, text)

    def test_ordinary_long_words_are_not_keys(self):
        self.start(steps=[{"title": "A", "do": "Open Donaudampfschifffahrtsgesellschaft and the page terms-and-conditions-of-use."}])
        self.assertEqual(run("check", self.work)[0], 0)

    def test_another_language_needs_all_labels(self):
        self.assertIn("give labels in that language for result", self.faults(
            lang="de", labels={name: "x" for name in plan.LABELS if name != "result"}))

    def test_a_step_that_is_too_long_is_refused(self):
        self.assertIn("split it into steps", self.faults(steps=[{"title": "A", "do": "word " * 160}]))

    def test_wrong_values(self):
        text = self.faults(color="red", paper="A3", before="one", steps=[{"title": "A", "do": "x", "tip": 5}])
        for part in ("color must look like", "paper must be", "before must be a list", "step 1 tip must be a text"):
            self.assertIn(part, text)

    def test_broken_json_and_missing_files(self):
        self.start()
        (self.work / "guide.json").write_text('{"title": ', "utf-8")
        self.assertIn("guide.json is not valid JSON", run("check", self.work)[1])
        self.assertIn("shots.json is missing", run("check", self.root)[1])

    def test_marks_and_covers_on_nothing_are_named(self):
        self.start(steps=[{"title": "A", "do": "x", "shot": 1, "marks": [[600, 700, 700, 740]]}], cover={"1": [[600, 600, 700, 640]]})
        _, text = run("check", self.work)
        self.assertIn("step 1 mark a is on an empty area", text)
        self.assertIn("cover 1 of shot 1 is on an empty area", text)


class Edges(unittest.TestCase):
    PRIVATE = ("mail-1", "mail-2", "mail-3", "mail-4", "address", "address-2", "account", "api-key")

    @classmethod
    def setUpClass(cls):
        cls.pictures = {(folder, name): shots.load(ASSETS / folder / name) for folder in TRUTH for name in TRUTH[folder]}

    def plan(self, image):
        value = plan.Plan.__new__(plan.Plan)
        value.pictures = {1: image}
        return value

    def test_a_mark_that_is_a_little_off_moves_to_the_button(self):
        for (folder, name), image in self.pictures.items():
            scale = 2 if folder == "address" else 1
            for key, box in TRUTH[folder][name].items():
                if key in ("invite", "open-team", "send", "mail-field", "add", "save", "go", "do-export") and name != "04-invite.png":
                    for dx, dy in ((5, 0), (-5, 0), (0, 4), (0, -4)):
                        moved = [box[0] + dx * scale, box[1] + dy * scale, box[2] + dx * scale, box[3] + dy * scale]
                        got = plan.fit(image, moved)
                        self.assertLessEqual(max(abs(a - b) for a, b in zip(got, box)), 2 * scale, (folder, name, key, moved, got))

    def test_a_right_mark_stays(self):
        for (folder, name), image in self.pictures.items():
            for key, box in TRUTH[folder][name].items():
                if key not in self.PRIVATE:
                    got = plan.fit(image, box)
                    inside = [max(box[0], got[0]), max(box[1], got[1]), min(box[2], got[2]), min(box[3], got[3])]
                    share = (inside[2] - inside[0]) * (inside[3] - inside[1]) / ((box[2] - box[0]) * (box[3] - box[1]))
                    self.assertGreater(share, 0.7, (folder, name, key, box, got))

    def test_a_cover_that_is_too_short_is_named_and_a_right_one_is_not(self):
        for (folder, name), image in self.pictures.items():
            scale = 2 if folder == "address" else 1
            for key, box in TRUTH[folder][name].items():
                if key in self.PRIVATE and name != "04-invite.png":
                    value = self.plan(image)
                    right = [box[0] - 3, box[1] - 2, box[2] + 3, box[3] + 2]
                    self.assertEqual(value.leftover(1, right), [], (name, key))
                    self.assertIn("right", value.leftover(1, [*right[:2], box[2] - 12 * scale, right[3]]), (name, key))


class Draw(Base):
    def test_a_cover_replaces_every_pixel(self):
        image = shots.load(ASSETS / "invite" / "02-settings.png")
        box = [270, 340, 560, 372]
        draw.cover(image, [{"box": box}])
        self.assertEqual(image.crop(box).getcolors(), [((box[2] - box[0]) * (box[3] - box[1]), draw.COVER)])

    def test_a_made_up_text_leaves_nothing_of_the_old_text(self):
        first, second = Image.new("RGB", (300, 60), "white"), Image.new("RGB", (300, 60), "white")
        ImageDraw.Draw(first).text((20, 20), "maria.keller@northquay-mail.com", fill="black")
        for image in (first, second):
            draw.cover(image, [{"box": [10, 10, 290, 50], "text": "name@example.com"}])
        self.assertEqual(first.tobytes(), second.tobytes())

    def test_a_long_made_up_text_stays_in_the_box(self):
        image = Image.new("RGB", (400, 60), "white")
        draw.cover(image, [{"box": [100, 10, 220, 50], "text": "a.long.name@example.com"}])
        self.assertEqual(len(image.crop((222, 0, 400, 60)).getcolors()), 1)

    def test_badges_stay_in_the_picture_and_off_the_other_marks(self):
        image = Image.new("RGB", (900, 500), "white")
        boxes = [(2, 2, 200, 40), (2, 60, 200, 98), (700, 450, 898, 498), (300, 200, 420, 240)]
        for place, spot in enumerate(draw.mark(image, boxes, ["1a", "1b", "1c", "1d"], "#d6246e")):
            self.assertTrue(0 <= spot[0] and 0 <= spot[1] and spot[2] <= 900 and spot[3] <= 500, spot)
            for other, box in enumerate(boxes):
                if other != place:
                    self.assertEqual(draw.overlap(spot, box), 0, (place, other))


class Build(Base):
    def made(self, name="invite", **fields):
        self.start(name, **fields)
        code, text = run("build", self.work)
        self.assertEqual(code, 0, text)
        folder = self.work / "guide"
        return text, (folder / "guide.html").read_text("utf-8"), (folder / "guide.md").read_text("utf-8")

    def test_the_whole_guide(self):
        text, page, words = self.made(before=["You are an **Owner**."], after="Done.", steps=[
            {"title": "Open the team page", "do": "Click **Open**.", "shot": 2, "marks": [[670, 229, 738, 268]], "result": "A list."},
            {"title": "Fill it in", "do": "Type it {a} and click **Send** ({b}).", "shot": 4, "marks": [[498, 294, 942, 338], [837, 445, 942, 484]], "crop": [440, 160, 1000, 540]},
            {"title": "Tell them", "do": "Write a message.", "gap": "How long the link works."}])
        self.assertIn("3 steps, 2 pictures, 3 marks, 0 covers", text)
        self.assertIn("a gap to fill in at step 3", text)
        self.assertEqual(page.count("<img "), 2)
        self.assertIn('<b class="m">2a</b>', page)
        self.assertIn("<strong>To fill in:</strong> How long the link works.", page)
        self.assertIn("Type it (**2a**) and click **Send** (**2b**).", words)
        self.assertIn("![Screenshot for step 1: Open the team page](images/step-01.png)", words)
        with Image.open(self.work / "guide" / "images" / "step-02.png") as image:
            self.assertEqual(image.size, (560, 380))
        self.assertTrue((self.work / "review" / "close-up-1.png").exists())

    def test_covered_letters_are_in_no_file_to_share(self):
        box = [270, 338, 562, 374]
        _, page, _ = self.made(cover={"2": [box]}, steps=[{"title": "A", "do": "x", "shot": 2}, {"title": "B", "do": "x", "shot": 2, "crop": [230, 300, 800, 420]}])
        for data in re.findall(r"base64,([^\"]+)", page):
            image = Image.open(io.BytesIO(base64.b64decode(data))).convert("RGB")
            left, top = (0, 0) if image.width == 1440 else (230, 300)
            part = image.crop((box[0] - left, box[1] - top, box[2] - left, box[3] - top))
            self.assertEqual(len(part.getcolors()), 1)
        self.assertEqual({path.name for path in (self.work / "guide").rglob("*") if path.is_file()},
                         {"guide.html", "guide.md", "guide.pdf", "step-01.png", "step-02.png"})

    def test_html_in_a_text_stays_text(self):
        _, page, _ = self.made(title="<script>alert(1)</script>", steps=[{"title": "a < b", "do": 'Type <b>"x"</b> & go.'}])
        self.assertNotIn("<script", page)
        self.assertIn("&lt;b&gt;&quot;x&quot;&lt;/b&gt; &amp; go.", page)

    def test_the_page_loads_nothing_from_outside(self):
        _, page, _ = self.made(steps=[{"title": "A", "do": "x", "shot": 1}])
        self.assertEqual(re.findall(r"(?:src|href)=\"(?!data:|#)[^\"]*|url\(|@import", page), [])

    def test_a_second_build_leaves_no_old_picture(self):
        self.made(steps=[{"title": "A", "do": "x", "shot": 1}, {"title": "B", "do": "x", "shot": 2}])
        self.made(steps=[{"title": "A", "do": "x", "shot": 1}])
        self.assertEqual([path.name for path in (self.work / "guide" / "images").iterdir()], ["step-01.png"])

    def test_a_guide_with_a_fault_is_not_built(self):
        self.start(title="")
        self.assertEqual(run("build", self.work)[0], 1)
        self.assertFalse((self.work / "guide").exists())

    def test_letters_without_a_font_give_a_note_and_the_web_page(self):
        text, page, _ = self.made(title="Open \U00013000 now")
        self.assertIn("so there is no PDF", text)
        self.assertIn("\U00013000", page)
        self.assertFalse((self.work / "guide" / "guide.pdf").exists())

    def test_a_computer_without_a_known_font(self):
        with mock.patch.object(paper, "font_files", return_value=(None, None)):
            text, _, _ = self.made(title="Café")
            self.assertIn("guide.pdf: 1 page", text)
            text, _, _ = self.made(title="Привіт")
            self.assertIn("no known font", text)

    def test_an_old_pdf_does_not_stay_when_there_is_no_new_one(self):
        self.made()
        self.made(title="Open \U00013000 now")
        self.assertFalse((self.work / "guide" / "guide.pdf").exists())

    @unittest.skipUnless(pypdfium2, "needs pypdfium2")
    def test_each_step_of_a_long_pdf_is_on_one_page_with_its_picture(self):
        words = "Look at the top right and click the button that opens the list. " * 3
        steps = [{"title": f"Step title {number:02d}", "do": f"Begin{number:02d} {words} End{number:02d}", "shot": number % 5 + 1,
                  "tip": f"Tip{number:02d}"} for number in range(1, 13)]
        self.made(steps=steps)
        with contextlib.closing(pypdfium2.PdfDocument(self.work / "guide" / "guide.pdf")) as pdf:
            pages = [(page.get_textpage().get_text_range(), sum(1 for _ in page.get_objects(filter=[3]))) for page in pdf]
        for number in range(1, 13):
            at = [place for place, (text, _) in enumerate(pages) if f"Begin{number:02d}" in text]
            for part in ("Step title ", "End", "Tip"):
                self.assertEqual([place for place, (text, _) in enumerate(pages) if f"{part}{number:02d}" in text], at, number)
        for text, pictures in pages:
            self.assertEqual(len(re.findall(r"Begin\d\d", text)), pictures)

    @unittest.skipUnless(pypdfium2, "needs pypdfium2")
    def test_the_pdf_keeps_other_letters_and_command_options(self):
        labels = {name: "Мітка" for name in plan.LABELS}
        self.made("address", title="Доставка", lang="uk", labels=labels, paper="Letter",
                  steps=[{"title": "Крок", "do": "Type **--force** __now__ ~~x~~ [a](b).", "shot": 1}])
        with contextlib.closing(pypdfium2.PdfDocument(self.work / "guide" / "guide.pdf")) as pdf:
            text = pdf[0].get_textpage().get_text_range()
            self.assertEqual(round(pdf[0].get_width()), 612)
        for part in ("Доставка", "--force __now__ ~~x~~ [a](b)."):
            self.assertIn(part, text)


class Safety(unittest.TestCase):
    def test_the_scripts_use_no_network_and_no_shell(self):
        for path in (HERE.parent / "scripts").glob("*.py"):
            self.assertNotRegex(path.read_text("utf-8"), r"\b(subprocess|socket|urllib|requests|http\.client|os\.system|eval\(|exec\()", path.name)


if __name__ == "__main__":
    unittest.main()
