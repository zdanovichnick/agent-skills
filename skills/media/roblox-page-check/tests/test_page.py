"""Tests of the scripts: python -m unittest test_page, in this folder. Needs pillow.

The tests in Live read a real page of roblox.com.
"""
import contextlib
import copy
import io
import json
import shutil
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest import mock

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
import page as program  # noqa: E402
import roblox  # noqa: E402
from common import HOOK, NAME_MOST, TEXT_MOST, Problem, core, emojis, numbers, short  # noqa: E402
from measure import measure, name_checks, text_checks  # noqa: E402
from review import faults, left_out  # noqa: E402

TODAY = date(2027, 1, 1)
LAVA, CLOUD = (json.loads((HERE / "assets" / name / "page.json").read_text("utf-8")) for name in ("lava-escape", "cloud-jumper"))
REVIEW = json.loads((HERE / "assets" / "review-lava.json").read_text("utf-8"))


def run(*words):
    """Run one step as a user would. Gives the exit code and what was printed."""
    said = io.StringIO()
    said.reconfigure = lambda **_: None
    with mock.patch.object(sys, "argv", ["page.py", *map(str, words)]), contextlib.redirect_stdout(said):
        return program.main(), said.getvalue()


def texts(found, status=None):
    return "\n".join(item["text"] for item in found if status in (None, item["status"]))


def about(today=TODAY, **changes):
    """What the text checks find on a good page after some changes."""
    page = {**CLOUD, **changes}
    return [*name_checks(page, today), *text_checks(page, today)]


class Folder(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)

    def game(self, name="lava-escape"):
        return Path(shutil.copytree(HERE / "assets" / name, self.root / name))


class Words(unittest.TestCase):
    def test_core_is_the_name_that_players_type(self):
        for name, wanted in (("🔥[UPD 3]🔥 Lava Escape", "Lava Escape"), ("Cloud Jumper Obby [40 LEVELS]", "Cloud Jumper Obby"), ("【NEW】Pet City!", "Pet City"), ("[???]", "[???]")):
            self.assertEqual(core(name), wanted)

    def test_numbers_in_all_spellings_are_the_same(self):
        self.assertEqual(numbers("1,000 and 1K and 1.5M"), {1000, 1500000})

    def test_a_flag_is_one_emoji(self):
        self.assertEqual(emojis("🇺🇸 and 🔥"), 2)

    def test_short(self):
        self.assertEqual([short(value) for value in (23, 1240, 184000, 2_000_000_000)], ["23", "1.2K", "184K", "2B"])


class Link(unittest.TestCase):
    def test_every_form_of_a_game_link(self):
        for link in ("https://www.roblox.com/games/132335197074703/Giftsplosion", "roblox.com/games/132335197074703", "https://www.roblox.com/de/games/132335197074703/x?a=1", "132335197074703"):
            self.assertEqual(str(roblox.place_of(link)), "132335197074703", link)

    def test_other_links_are_refused(self):
        for link in ("https://www.roblox.com/users/1/profile", "https://example.com/games/132335197074703", "my game"):
            with self.assertRaises(Problem, msg=link):
                roblox.place_of(link)

    def test_pictures_come_only_from_the_picture_servers_of_roblox(self):
        with self.assertRaises(Problem):
            roblox.picture("https://example.com/a.png", Path("unused.png"))


class Measured(Folder):
    def test_all_planted_faults_are_found(self):
        found = texts(measure(LAVA, self.game(), TODAY), "fix")
        for part in ("3 emoji", "UPDATE 3 IS HERE", "hashtags", "controls", "500 likes is already passed", "thumbnail-2.jpg is almost the same picture as thumbnail-1.jpg", "Speed Boots", "Team Player"):
            self.assertIn(part, found)

    def test_a_good_page_has_no_fault_and_no_hint(self):
        self.assertEqual({item["status"] for item in measure(CLOUD, self.game("cloud-jumper"), TODAY)}, {"ok"})

    def test_length_limits(self):
        self.assertNotIn("characters", texts(about(name="A" * NAME_MOST, description="b " * (TEXT_MOST // 2)), "fix"))
        found = texts(about(name="A" * (NAME_MOST + 1), description="b" * (TEXT_MOST + 1)), "fix")
        self.assertIn("51 characters", found)
        self.assertIn("1001 characters", found)

    def test_empty_and_default_text(self):
        for text in ("", "  ", "This is your very first Roblox creation. Check it out, then make it your own with Roblox Studio!"):
            self.assertIn("no description of your own", texts(about(description=text), "fix"))

    def test_a_tag_first_is_only_a_hint(self):
        found = about(name="[🎄 CHRISTMAS EVENT 🎄] Pet City")
        self.assertIn("real name is not seen", texts(found, "look"))
        self.assertEqual(texts(found, "fix"), "")

    def test_old_season(self):
        self.assertIn("Halloween", texts(about(name="Pet City [HALLOWEEN]"), "fix"))
        self.assertIn("Christmas", texts(about(today=date(2027, 2, 1), name="Pet City [CHRISTMAS]"), "fix"))
        self.assertEqual(texts(about(name="Pet City [CHRISTMAS]"), "fix"), "")
        self.assertNotIn("Easter", texts(about(description=CLOUD["description"] + " Fight on the Eastern front.")))

    def test_like_goals(self):
        def found(text):
            return texts(about(description=CLOUD["description"] + "\n" + text), "fix")
        for text in ("500 likes = new code!", "Next code at 1K likes", "Goal: 2,000 👍", "Like goal: 1500"):
            self.assertIn("already passed", found(text), text)
        for text in ("Next code at 5K likes", "Thank you for 2K likes!", "We reached 2K likes", "Win 500 coins at the top"):
            self.assertEqual("", found(text), text)

    def test_news_first(self):
        for text in ("🔥 UPDATE 3 IS HERE!", "Use code SKY for coins", "Like the game for more!", "[NEW UPDATE] Ice world"):
            self.assertIn("not with the game", texts(about(description=text + "\n" + CLOUD["description"]), "fix"), text)
        self.assertEqual("", texts(about(description="Codebreakers: open the safe before time runs out.\n" + CLOUD["description"]), "fix"))

    def test_robux_in_the_name(self):
        self.assertIn("Robux", texts(about(name="Free Robux Obby"), "fix"))

    def test_pictures(self):
        folder = self.root
        Image.new("RGB", (300, 300), "red").save(folder / "small.png")
        Image.new("RGB", (512, 400), "red").save(folder / "wide.png")
        Image.new("RGB", (800, 800), "blue").save(folder / "square.png")
        own = {"source": "files", "name": "Pet City", "description": CLOUD["description"]}
        self.assertIn("only 300 pixels", texts(measure({**own, "icon": "small.png", "thumbnails": []}, folder, TODAY), "fix"))
        found = texts(measure({**own, "icon": "wide.png", "thumbnails": ["square.png"]}, folder, TODAY), "fix")
        for part in ("must be square", "stretches it to 16:9", "Only one thumbnail"):
            self.assertIn(part, found)
        self.assertNotIn("icon", texts(measure({**own, "icon": None, "thumbnails": []}, folder, TODAY)).lower())

    def test_missing_picture(self):
        with self.assertRaises(Problem):
            measure({**CLOUD, "icon": "gone.png"}, self.root, TODAY)


class Reviewed(unittest.TestCase):
    def found(self, page=LAVA, rivals=(), **changes):
        return "\n".join(faults(page, {**copy.deepcopy(REVIEW), **changes}, rivals))

    def named(self, text, **changes):
        return self.found(names=[{"text": text, "why": "x"}], **changes)

    def told(self, text, **changes):
        return self.found(description=text, **changes)

    def test_a_good_review_passes(self):
        self.assertEqual(self.found(), "")

    def test_keep_passes(self):
        self.assertEqual(self.found(description="keep", names=[], fixes=[]), "")

    def test_an_unknown_number_is_refused(self):
        self.assertIn("number 50", self.told("Climb 50 towers with your friends."))
        self.assertEqual("", self.told("Climb 50 towers with your friends.", from_user=["There are 50 towers"]))

    def test_boasts_and_promises(self):
        self.assertIn("nobody can prove", self.told("The #1 lava game. Climb the tower."))
        self.assertIn("nobody can prove", self.told("The best tower game on Roblox."))
        self.assertIn("nobody can promise", self.found(summary="This new text will double your visits in one week, for sure."))
        self.assertIn("reward of money", self.named("Lava Escape FREE ROBUX"))

    def test_the_name(self):
        self.assertIn("keep", self.named("Tower of Fire"))
        self.assertEqual("", self.named("Tower of Fire", rename=True))
        self.assertIn("51 characters", self.named("Lava Escape " + "x" * 39))
        self.assertIn("another game", self.found(rivals=[CLOUD], rename=True, names=[{"text": "Cloud Jumper Obby!", "why": "x"}]))
        self.assertIn("starts too late", self.named("[THE VERY BIG UPDATE] Lava Escape"))

    def test_the_description(self):
        self.assertIn("first line", self.told("The lava rises " * 12))
        self.assertIn("start with the game", self.told("UPDATE 3 is here!\nClimb."))
        self.assertIn("hashtags", self.told("Climb the tower. #lava"))
        self.assertIn("controls", self.told("Climb.\n[E] - hand\n[Q] - run\n[F] - jump"))
        self.assertIn("code LAVA999", self.told("Climb the tower. Use code LAVA999.", from_user=["999"]))

    def test_every_picture_needs_a_judgement(self):
        self.assertIn("thumbnail-3.jpg needs", self.found(pictures=REVIEW["pictures"][:3]))
        self.assertIn("other.jpg is not on this page", self.found(pictures=[*REVIEW["pictures"], {"file": "other.jpg"}]))

    def test_text_mode_needs_no_pictures(self):
        judged = {key: REVIEW["judged"][key] for key in ("says_what", "true")}
        self.assertEqual("", self.found(mode="text", pictures=[], judged=judged, next_pictures=[]))
        self.assertEqual("", self.found(page={**LAVA, "icon": None, "thumbnails": []}, pictures=[], judged=judged, next_pictures=[]))

    def test_an_empty_review_does_not_crash(self):
        self.assertGreater(len(faults(LAVA, {})), 10)

    def test_a_lost_code_is_reported(self):
        self.assertEqual(left_out(LAVA, {"description": "Climb the tower."}), ["LAVA500"])
        self.assertEqual(left_out(LAVA, REVIEW), [])


class Steps(Folder):
    def test_look_and_report(self):
        folder = self.game()
        self.assertEqual(run("look", folder, "--today", "2027-01-01")[0], 0)
        self.assertTrue((folder / "look.jpg").exists())
        shutil.copy(HERE / "assets" / "review-lava.json", folder / "review.json")
        code, said = run("report", folder)
        self.assertEqual(code, 0, said)
        html = (folder / "report.html").read_text("utf-8")
        for part in ("Fix first", "With the new text", "Lava Escape [NEW PETS]", "All checks", "Not checked", "data:image/jpeg;base64,"):
            self.assertIn(part, html)
        self.assertIn(REVIEW["description"], (folder / "new-text.txt").read_text("utf-8"))

    def test_the_report_loads_nothing_from_the_web(self):
        folder = self.game()
        run("look", folder)
        shutil.copy(HERE / "assets" / "review-lava.json", folder / "review.json")
        run("report", folder)
        html = (folder / "report.html").read_text("utf-8")
        for part in ('src="http', "@import", "url(http", "<link"):
            self.assertNotIn(part, html)

    def test_no_report_while_the_review_has_a_fault(self):
        folder = self.game()
        run("look", folder)
        (folder / "review.json").write_text(json.dumps({**REVIEW, "description": "The #1 game on Roblox"}), "utf-8")
        code, said = run("report", folder)
        self.assertEqual(code, 1)
        self.assertIn("FIX:", said)
        self.assertFalse((folder / "report.html").exists())

    def test_page_text_is_shown_as_text(self):
        folder = self.game()
        page = {**LAVA, "name": "Lava Escape <script>alert(1)</script>", "description": "<img src=x onerror=alert(1)> Climb the tower."}
        (folder / "page.json").write_text(json.dumps(page), "utf-8")
        run("look", folder)
        (folder / "review.json").write_text(json.dumps({**REVIEW, "description": "keep", "names": []}), "utf-8")
        code, said = run("report", folder)
        self.assertEqual(code, 0, said)
        html = (folder / "report.html").read_text("utf-8")
        self.assertNotIn("<script>alert", html)
        self.assertNotIn("<img src=x", html)

    def test_a_game_without_a_page(self):
        files, folder = HERE / "assets" / "own-files", self.root / "farm"
        code, said = run("start", folder, "--name", "Happy Farm Friends", "--icon", files / "icon.jpg", "--picture", files / "carrots.jpg", "--picture", files / "chickens.jpg")
        self.assertEqual(code, 0, said)
        said = run("look", folder)[1]
        self.assertIn("only 400 pixels", said)
        self.assertIn("no description of your own", said)

    def test_only_a_text(self):
        text = self.root / "text.txt"
        text.write_text("Plant carrots, feed chickens and sell eggs at the market with your friends.", "utf-8")
        run("start", self.root / "farm", "--name", "Happy Farm Friends", "--text", text)
        code, said = run("look", self.root / "farm")
        self.assertEqual(code, 0)
        self.assertNotIn("icon", said.lower())
        self.assertNotIn("Open", said)

    def test_the_second_check_says_what_changed(self):
        folder = self.game()
        run("look", folder, "--today", "2027-01-01")
        with contextlib.redirect_stdout(io.StringIO()):
            program.keep_old(folder)
        shutil.copytree(HERE / "assets" / "lava-escape", folder, dirs_exist_ok=True)
        (folder / "page.json").write_text(json.dumps({**LAVA, "description": REVIEW["description"], "visits": 190000}), "utf-8")
        run("look", folder, "--today", "2027-01-15")
        shutil.copy(HERE / "assets" / "review-lava.json", folder / "review.json")
        code, said = run("report", folder)
        self.assertEqual(code, 0, said)
        html = (folder / "report.html").read_text("utf-8")
        for part in ("Since the last check, 2027-01-01", "The description changed.", "No longer found: The goal of 500 likes", "184K to 190K"):
            self.assertIn(part, html)
        self.assertNotIn("The name changed.", html)

    def test_other_games(self):
        folder = self.game()
        shutil.copytree(HERE / "assets" / "cloud-jumper", folder / "others" / "1")
        run("look", folder)
        shutil.copy(HERE / "assets" / "review-lava.json", folder / "review.json")
        self.assertEqual(run("report", folder)[0], 0)
        self.assertIn("Next to the other games", (folder / "report.html").read_text("utf-8"))

    def test_wrong_use_gives_a_plain_message(self):
        for words in (("get", self.root / "x"), ("get", self.root / "x", "https://example.com"), ("look", self.root), ("start", self.root / "y"), ("start", self.root / "y", "--name", "A", "--icon", "gone.png")):
            code, said = run(*words)
            self.assertEqual(code, 1, words)
            self.assertIn("FIX:", said)


class Live(Folder):
    def test_a_real_page(self):
        folder = self.root / "real"
        code, said = run("get", folder, "https://www.roblox.com/games/132335197074703/Giftsplosion")
        self.assertEqual(code, 0, said)
        page = json.loads((folder / "page.json").read_text("utf-8"))
        self.assertTrue(page["name"] and page["description"] and page["visits"])
        self.assertTrue((folder / page["icon"]).exists() and (folder / page["thumbnails"][0]).exists())

    def test_a_game_that_does_not_exist(self):
        code, said = run("get", self.root / "none", "https://www.roblox.com/games/1818181818181818")
        self.assertEqual(code, 1)
        self.assertIn("FIX:", said)
        self.assertFalse((self.root / "none" / "page.json").exists())


if __name__ == "__main__":
    unittest.main()
