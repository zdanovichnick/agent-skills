"""Tests of the scripts: python -m unittest test_quiz, in this folder. Needs pillow, numpy and imageio-ffmpeg.

The tests in Live open real web pages.
"""
import contextlib
import copy
import http.server
import io
import json
import shutil
import sys
import tempfile
import threading
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
import quiz as program  # noqa: E402
from common import RATE, SHAPES, Problem, ffmpeg, write_json  # noqa: E402
from letters import Letters, wrap  # noqa: E402
from plan import CROWD, Quiz  # noqa: E402
from proof import page_text, plain, prove, unproven  # noqa: E402
from render import post_text  # noqa: E402
from review import facts, moments, still  # noqa: E402
from screens import AREA, PAD, THEMES, Screens, difference  # noqa: E402
from sound import loudness, make_sound  # noqa: E402

GOOD = {"title": "Sea quiz", "topic": "SEA QUIZ", "hook": "Can you get 3 out of 3?", "seconds": 3,
        "questions": [{"ask": "How many hearts does an octopus have?", "options": ["One", "Two", "Three", "Nine"], "answer": "Three",
                       "fact": "Two of the 3 serve the gills.", "level": "EASY", "proof": {"why": "test"}},
                      {"ask": "Is the sea salty?", "options": ["Yes", "No"], "answer": "Yes", "proof": {"why": "test"}},
                      {"ask": "Which ocean is the largest?", "answer": "Pacific Ocean", "proof": {"why": "test"}}],
        "end": {"ask": "How many did you get?", "levels": [{"from": 0, "to": 1, "name": "Visitor"}, {"from": 2, "to": 3, "name": "Captain"}]},
        "post": {"title": "Sea quiz", "text": "Write your score.", "hashtags": ["#quiz"]}}


class Case(unittest.TestCase):
    def setUp(self):
        self.folder = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.folder, True)
        self.data = copy.deepcopy(GOOD)

    def quiz(self):
        write_json(self.folder / "quiz.json", self.data)
        return Quiz(self.folder)

    def faults(self):
        quiz = self.quiz()
        quiz.check()
        return " | ".join(quiz.faults)

    def one(self, number=1):
        return self.data["questions"][number - 1]


class Check(Case):
    def test_good_quiz_has_no_fault_and_no_note(self):
        quiz = self.quiz()
        self.assertTrue(quiz.check())
        self.assertEqual(([], []), (quiz.faults, quiz.notes))

    def test_faults_are_named(self):
        cases = {"answer: write exactly the same": lambda: self.one().update(answer="three"),
                 "two of them are the same": lambda: self.one().update(options=["One", "one", "Three"]),
                 "not a real choice": lambda: self.one().update(options=["One", "Three", "All of the above"]),
                 "write 2 to 4 texts": lambda: self.one().update(options=["Three"]),
                 "question 1 ask: write a text": lambda: self.one().pop("ask"),
                 "characters, at most 110": lambda: self.one().update(ask="long " * 30),
                 "question 1 proof": lambda: self.one().pop("proof"),
                 "at least three words": lambda: self.one().update(proof={"url": "https://example.org/a", "quote": "three hearts"}),
                 "full address": lambda: self.one().update(proof={"url": "octopus page", "quote": "they have three hearts"}),
                 "hint does not exist": lambda: self.one().update(hint="x"),
                 "use 3 to 12": lambda: self.data.update(questions=self.data["questions"][:2]),
                 "questions: 0 found": lambda: self.data.update(questions="none"),
                 "seconds:": lambda: self.data.update(seconds=2.5),
                 "theme: use one of": lambda: self.data.update(theme="pink"),
                 "format: use one of": lambda: self.data.update(format="tall"),
                 "accent:": lambda: self.data.update(accent="yellow"),
                 "each score from 0 to 3": lambda: self.data["end"]["levels"][1].update({"from": 3}),
                 "end levels: write": lambda: self.data["end"].update(levels=["Captain"]),
                 "hashtags": lambda: self.data["post"].update(hashtags=["quiz"]),
                 "post: write": lambda: self.data.pop("post"),
                 "end ask": lambda: self.data.pop("end"),
                 "picture: pictures/no.jpg is missing": lambda: self.one().update(picture={"file": "pictures/no.jpg", "credit": "x"}),
                 "copy the file into": lambda: self.one().update(picture={"file": "../no.jpg", "credit": "x"}),
                 "credit is missing": lambda: self.one().update(picture={"file": "pictures/no.jpg"})}
        for wanted, spoil in cases.items():
            with self.subTest(wanted):
                self.data = copy.deepcopy(GOOD)
                spoil()
                self.assertIn(wanted, self.faults())

    def test_wrong_kinds_of_values_give_a_message_and_no_crash(self):
        for field in ("title", "topic", "hook", "format", "theme", "accent", "seconds", "music", "questions", "end", "post"):
            for value in (None, 5, [], {}, "", True, [None], {"a": 1}):
                with self.subTest(field=field, value=value):
                    self.data = {**copy.deepcopy(GOOD), field: value}
                    try:
                        self.quiz().check()
                    except Problem:
                        pass
        for field in ("ask", "options", "answer", "fact", "level", "picture", "proof"):
            for value in (None, 5, [], {}, "", True, [None, 3], {"a": 1}):
                with self.subTest(question=field, value=value):
                    self.data = copy.deepcopy(GOOD)
                    self.one()[field] = value
                    self.quiz().check()

    def test_broken_json_names_the_line(self):
        (self.folder / "quiz.json").write_text('{\n"title": }', "utf-8")
        with self.assertRaisesRegex(Problem, "line 2"):
            Quiz(self.folder)

    def test_same_place_of_every_answer(self):
        for question in self.data["questions"]:
            question.update(options=["A good one", "Another one"], answer="A good one")
        self.assertIn("always choice A", self.faults())

    def test_answer_that_is_always_the_longest(self):
        for place, question in enumerate(self.data["questions"]):
            question.update(options=["Short", "Tiny"], answer="A very long and exact answer")
            question["options"].insert(place, question["answer"])
        quiz = self.quiz()
        quiz.check()
        self.assertIn("longest", " ".join(quiz.notes))

    def test_questions_of_one_form(self):
        self.data["questions"] = [dict(copy.deepcopy(self.one()), ask=f"Question {number}?") for number in range(4)]
        for number, question in enumerate(self.data["questions"]):
            question["options"].insert(number, question["options"].pop(2))
        self.data["end"] = {"ask": "How many did you get?"}
        for changed, noted in ((False, True), (True, False)):
            if changed:
                self.one(4).update(options=["Two", "Three"])
            quiz = self.quiz()
            quiz.check()
            self.assertEqual(noted, "the same form" in " ".join(quiz.notes))

    def test_invented_crowds_stop_and_dares_pass(self):
        for text in ("99% fail this", "Only 1 in 10 can do it", "Nobody gets number 5", "95 percent get this wrong", "Only 5 people know this"):
            self.assertTrue(CROWD.search(text), text)
            self.data["hook"] = text
            self.assertIn("how many people", self.faults())
        for text in ("Can you get 5 out of 5?", "5 questions in 60 seconds", "Question 5 is the hard one", "What do most people eat?"):
            self.assertFalse(CROWD.search(text), text)
        self.data.update(hook="Only 1 in 10 can do it", hook_source="Survey of 2024, https://example.org")
        self.assertEqual("", self.faults())

    def test_too_long_for_a_short(self):
        self.data["seconds"] = 15
        self.data["questions"] = [{**copy.deepcopy(self.one(2)), "answer": ("Yes", "No")[place % 2]} for place in range(12)]
        self.data["end"].pop("levels")
        self.assertIn("at most 180", self.faults())
        self.data["format"] = "wide"
        self.assertEqual("", self.faults())


class Edge(Case):
    def test_a_white_picture_has_an_edge_on_the_white_card(self):
        Image.new("RGB", (300, 200), "white").save(self.folder / "white.png")
        self.one()["picture"] = {"file": "white.png", "credit": "own picture"}
        self.one().pop("level")
        quiz = self.quiz()
        frame = np.asarray(Screens(quiz).frame(dict(moments(quiz))["question 1"]).convert("L")).astype(int)
        column = frame[:, frame.shape[1] // 2]
        card = np.flatnonzero(column > 250)[0]
        edge = card + np.flatnonzero(column[card:] < 250)[0]
        self.assertLess(150, column[edge + 1])
        self.assertLess(column[edge + 1], 215)
        self.assertGreater(column[edge + 6], 250)


class Text(Case):
    def test_lines_are_even_and_keep_every_word(self):
        letters = Letters("abc")
        text = "What is the deepest known place in the whole wide ocean of the Earth?"
        lines = wrap(text, letters.bold(60), 700)
        self.assertEqual(text, " ".join(lines))
        wide = [letters.bold(60).getlength(line) for line in lines]
        self.assertLessEqual(max(wide), 700)
        self.assertGreater(min(wide), 0.5 * max(wide))

    def test_a_word_that_is_too_wide(self):
        self.assertIsNone(wrap("Donaudampfschifffahrtsgesellschaft", Letters("abc").bold(60), 300))

    def test_signs_that_no_font_can_draw_or_join(self):
        for text, wanted in (("Octopus \U0001f419", "emoji"), ("\u0645\u0631\u062d\u0628\u0627", "cannot join"), ("\u0e01\u0e34\u0e19", "cannot join")):
            self.data["hook"] = text
            self.assertIn(wanted, self.faults())

    def test_languages(self):
        for text in ("Wie viele Herzen hat ein Krake? Größe, Übung", "Скільки сердець у восьминога? Її ґанок є", "¿Cuántos corazones tiene un pulpo?",
                     "Πόσες καρδιές έχει ένα χταπόδι;", "Ile serc ma ośmiornica? Żółć"):
            self.data = copy.deepcopy(GOOD)
            self.one()["ask"] = text
            self.assertEqual("", self.faults(), text)


class Drawing(Case):
    def test_answer_does_not_show_before_the_time_is_over(self):
        """The same quiz with another right answer looks the same in every frame until the reveal."""
        for shape in SHAPES:
            self.data = {**copy.deepcopy(GOOD), "format": shape}
            first = self.quiz()
            pictures = Screens(first)
            self.one()["answer"], self.one(2)["answer"] = "One", "No"
            second = self.quiz()
            others = Screens(second)
            self.assertEqual(first.times, second.times)
            for screen in first.times[1:3]:
                for at in np.arange(screen["start"], screen["reveal"], 0.31).tolist() + [screen["reveal"] - 0.001]:
                    self.assertEqual(0, difference(pictures.frame(at), others.frame(at)), (shape, at))
                self.assertGreater(difference(pictures.frame(screen["reveal"] + 0.5), others.frame(screen["reveal"] + 0.5)), 60)

    def test_answer_without_choices_does_not_show_before_the_time_is_over(self):
        first = Screens(self.quiz())
        screen = first.quiz.times[3]
        self.one(3)["answer"] = "Arctic Ocean"
        second = Screens(self.quiz())
        for at in (screen["start"] + 0.5, screen["clock"], screen["reveal"] - 0.001):
            self.assertEqual(0, difference(first.frame(at), second.frame(at)))
        self.assertGreater(difference(first.frame(screen["reveal"] + 0.5), second.frame(screen["reveal"] + 0.5)), 60)

    def test_only_the_right_choice_turns_green(self):
        quiz = self.quiz()
        screens = Screens(quiz)
        picture = screens.frame(quiz.times[1]["end"] - 0.3)
        green = []
        for choice in screens.parts(1)["choices"]:
            sprite = choice["wait"]
            red, high, blue = picture.getpixel((sprite.x + sprite.image.width - PAD - 40, sprite.y + PAD + 18))
            green.append(high > 180 and high > red + 60 and high > blue + 60)
        self.assertEqual([False, False, True, False], green)

    def test_everything_stays_inside_the_free_part(self):
        long = {"ask": "Which of these cities was the capital of the country before the year 1960, and is it still a large city today?"[:110],
                "options": ["Rio de Janeiro, on the Atlantic coast"] * 3 + ["Brasilia, planned by a single architect"], "answer": "Brasilia, planned by a single architect",
                "level": "HARD", "fact": "The new capital was built in only 41 months and has the outline of a plane.", "proof": {"why": "x"}}
        long["options"] = [f"{text} {place}" if place < 3 else text for place, text in enumerate(long["options"])]
        for shape, (left, right, top, bottom, *_) in AREA.items():
            self.data = {**copy.deepcopy(GOOD), "format": shape}
            self.data["questions"][1] = long
            quiz = self.quiz()
            self.assertTrue(quiz.check(), (shape, quiz.faults))
            screens = Screens(quiz)
            for number in (1, 2, 3):
                parts = screens.parts(number)
                for sprite in [parts["card"], parts["fact"], *[choice["wait"] for choice in parts["choices"]]]:
                    if sprite:
                        self.assertGreaterEqual(sprite.x + PAD, left - 1)
                        self.assertLessEqual(sprite.x + sprite.image.width - PAD, right + 1)
                        self.assertGreaterEqual(sprite.y + PAD, top)
                        self.assertLessEqual(sprite.y + sprite.image.height - PAD, bottom + 2)

    def test_the_first_frame_is_the_cover_and_not_empty(self):
        screens = Screens(self.quiz())
        self.assertEqual(0, difference(screens.cover(), screens.frame(0)))
        self.assertGreater(difference(screens.cover(), screens.canvas(0)), 150)

    def test_text_is_easy_to_read_in_every_theme(self):
        def light(color):
            parts = [int(color[place:place + 2], 16) / 255 for place in (1, 3, 5)]
            return sum(share * (part / 12.92 if part <= 0.03928 else ((part + 0.055) / 1.055) ** 2.4) for share, part in zip((0.2126, 0.7152, 0.0722), parts))

        def contrast(first, second):
            high, low = sorted((light(first), light(second)), reverse=True)
            return (high + 0.05) / (low + 0.05)
        for name, theme in THEMES.items():
            self.assertGreater(contrast("#ffffff", theme["choice"]), 7, name)
            self.assertGreater(contrast(theme["ink"], theme["accent"]), 7, name)
            self.assertGreater(contrast(theme["ink"], "#ffffff"), 7, name)
            self.assertGreater(min(contrast("#ffffff", color) for color in theme["back"]), 3, name)

    def test_pictures_are_shown_whole(self):
        (self.folder / "pictures").mkdir()
        picture = Image.new("RGB", (600, 900), "#808080")
        for corner, color in (((0, 0), "#ff0000"), ((540, 0), "#0000ff"), ((0, 840), "#ff00ff"), ((540, 840), "#00ffff")):
            picture.paste(color, (*corner, corner[0] + 60, corner[1] + 60))
        picture.save(self.folder / "pictures" / "tall.png")
        self.one()["picture"] = {"file": "pictures/tall.png", "credit": "own picture"}
        for shape in SHAPES:
            self.data["format"] = shape
            quiz = self.quiz()
            self.assertTrue(quiz.check(), quiz.faults)
            card = np.asarray(Screens(quiz).parts(1)["card"].image.convert("RGB")).astype(int)
            for color in ((255, 0, 0), (0, 0, 255), (255, 0, 255), (0, 255, 255)):
                self.assertGreater((np.abs(card - color).sum(axis=2) < 40).sum(), 50, (shape, color))


class Time(Case):
    def test_the_clock_waits_for_the_voice(self):
        (self.folder / "voice").mkdir()
        silent = self.quiz()
        ffmpeg("-f", "lavfi", "-i", "sine=frequency=300:duration=6", self.folder / "voice" / "q1.wav")
        ffmpeg("-f", "lavfi", "-i", "sine=frequency=300:duration=5", self.folder / "voice" / "a1.wav")
        spoken = self.quiz()
        screen = spoken.times[1]
        self.assertGreaterEqual(screen["clock"] - screen["start"], 6.3)
        self.assertGreaterEqual(screen["end"] - screen["reveal"], 5.3)
        self.assertGreater(spoken.length, silent.length + 5)
        shutil.copy(self.folder / "voice" / "q1.wav", self.folder / "voice" / "q9.wav")
        self.assertIn("q9.wav has no place", " ".join(self.quiz().notes))

    def test_ticks_come_when_the_clock_runs(self):
        self.data["music"] = "none"
        quiz = self.quiz()
        sound = np.frombuffer(make_sound(quiz), "<i2")[::2].astype(float)

        def power(start, length):
            return np.sqrt(np.mean(sound[round(start * RATE):round((start + length) * RATE)] ** 2))
        clock = quiz.times[1]["clock"]
        for second in range(3):
            self.assertGreater(power(clock + second, 0.03), 20 * power(clock + second + 0.6, 0.2) + 1)
        self.assertGreater(power(quiz.times[1]["reveal"], 0.3), 200)

    def test_loudness(self):
        for kind in ("bounce", "tense", "none"):
            self.data["music"] = kind
            self.assertAlmostEqual(-14, loudness(make_sound(self.quiz())), delta=1.5, msg=kind)


class Pages(http.server.BaseHTTPRequestHandler):
    pages = {"/octopus": ("text/html; charset=utf-8", "<html><script>they have nine hearts</script><p>Octopuses are clever. They have <b>three</b>\n hearts"
                          "<sup class=\"reference\">[12]</sup>, and 1,200 species&nbsp;of \u201csea\u201d animals live here.</p></html>"),
             "/%D0%BC%D0%BE%D1%80%D0%B5": ("text/html; charset=utf-8", "<p>Море дуже солоне.</p>"),
             "/file.pdf": ("application/pdf", "%PDF")}

    def do_GET(self):  # noqa: N802
        kind, text = self.pages.get(self.path, ("text/html", ""))
        self.send_response(200 if self.path in self.pages else 404)
        self.send_header("Content-Type", kind)
        self.end_headers()
        self.wfile.write(text.encode())

    def log_message(self, *_):
        pass


class Proof(Case):
    @classmethod
    def setUpClass(cls):
        cls.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Pages)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.site = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def prove(self, **proof):
        self.one()["proof"] = {"url": self.site + "/octopus", "quote": "They have three hearts", **proof}
        quiz = self.quiz()
        return prove(quiz), json.loads((self.folder / "proof.json").read_text("utf-8"))[0]

    def test_quote_on_the_page(self):
        self.one()["fact"] = "1200 species live there."
        self.assertEqual((0, "found"), (self.prove()[0], self.prove()[1]["state"]))
        self.assertEqual(0, self.prove(quote='1,200 species of "sea" animals')[0])

    def test_quote_that_is_not_there_or_only_in_a_script(self):
        self.one()["fact"] = None
        self.assertEqual(1, self.prove(quote="They have four hearts")[0])
        self.assertEqual(1, self.prove(quote="they have nine hearts")[0])

    def test_number_in_the_fact_that_the_page_does_not_have(self):
        self.one()["fact"] = "They live 5 years."
        count, entry = self.prove()
        self.assertEqual((1, "missing"), (count, entry["state"]))
        self.assertIn("5", entry["remark"])

    def test_page_that_does_not_open(self):
        self.one()["fact"] = None
        for path in ("/gone", "/file.pdf"):
            self.assertEqual("closed", self.prove(url=self.site + path)[1]["state"])

    def test_link_with_letters_of_another_alphabet(self):
        self.one()["fact"] = None
        for path in ("/море", "/%D0%BC%D0%BE%D1%80%D0%B5"):
            self.assertEqual("found", self.prove(url=self.site + path, quote="Море дуже солоне")[1]["state"])

    def test_read_prints_text_that_prove_finds(self):
        def read(*arguments):
            with contextlib.redirect_stdout(io.StringIO()) as out:
                code = program.main(["read", *arguments])
            return code, out.getvalue()
        code, text = read(self.site + "/octopus", "HEARTS", "whale")
        self.assertEqual(0, code)
        self.assertIn('"HEARTS": 1 times', text)
        self.assertIn('"whale": 0 times', text)
        self.assertIn("They have three hearts, and 1,200 species of", text)
        self.assertNotIn("nine hearts", text)
        self.assertIn("Octopuses are clever", read(self.site + "/octopus")[1])
        for bad in (self.site + "/gone", "file:///C:/Windows/win.ini", "en.wikipedia.org/wiki/Octopus"):
            self.assertEqual(1, read(bad)[0], bad)

    def test_saved_text(self):
        self.one()["fact"] = None
        (self.folder / "sources").mkdir()
        (self.folder / "sources" / "a.txt").write_text("They have three hearts.", "utf-8")
        self.assertEqual("read", self.prove(file="sources/a.txt")[1]["state"])
        self.assertEqual("missing", self.prove(file="../a.txt")[1]["state"])

    def test_a_changed_question_needs_a_new_proof(self):
        self.one()["fact"] = None
        self.prove()
        self.assertEqual([], unproven(self.quiz()))
        self.one().update(answer="Nine")
        self.assertEqual([1], unproven(self.quiz()))

    def test_render_refuses_without_proof(self):
        self.quiz()
        self.assertEqual(1, program.main(["render", str(self.folder)]))
        self.assertFalse((self.folder / "quiz.mp4").exists())

    def test_small_differences_do_not_matter(self):
        self.assertEqual(plain("It\u2019s \u201cdeep\u201d \u2014 10,935 m[3] ."), plain('it\'s "deep" - 10,935 m.'))


class Whole(Case):
    def test_from_the_plan_to_the_files(self):
        self.data["questions"][0]["proof"] = {"why": "test"}
        self.quiz()
        for step in (["prove"], ["render"], ["inspect"]):
            self.assertEqual(0, program.main([*step, str(self.folder)]), step)
        quiz = Quiz(self.folder)
        found = facts(self.folder / "quiz.mp4")
        self.assertEqual(((1080, 1920), True), (found["size"], found["sound"]))
        self.assertAlmostEqual(quiz.length, found["length"], delta=0.2)
        with Image.open(self.folder / "review.jpg") as page:
            self.assertGreater(page.width, 1500)
        name, at = moments(quiz)[2]
        drawn = Screens(quiz).frame(round(at * 30) / 30)
        shown = still(self.folder / "quiz.mp4", at)
        error = np.abs(np.asarray(drawn).astype(int) - np.asarray(shown).astype(int)).mean()
        self.assertLess(error, 6, name)
        self.assertEqual(1, program.main(["inspect", str(self.touch())]))

    def touch(self):
        self.data["title"] = "Changed"
        self.quiz()
        video = self.folder / "quiz.mp4"
        import os
        os.utime(video, (video.stat().st_mtime - 60,) * 2)
        return self.folder

    def test_post_text_has_sources_and_credits_once(self):
        for number in (1, 2):
            self.one(number)["proof"] = {"url": "https://example.org/a", "quote": "they have three hearts"}
        self.one(1)["picture"] = {"file": "a.png", "credit": "Ann Lee, CC BY 4.0"}
        self.one(2)["picture"] = {"file": "b.png", "credit": "Own picture"}
        text = post_text(self.quiz())
        self.assertEqual(1, text.count("https://example.org/a"))
        self.assertIn("1. Ann Lee, CC BY 4.0", text)
        self.assertNotIn("Own picture", text)

    def test_post_text_in_another_language(self):
        for number, url in ((1, "https://uk.wikipedia.org/wiki/%D0%9C%D0%BE%D1%80%D0%B5"), (2, "https://example.org/a%20b")):
            self.one(number)["proof"] = {"url": url, "quote": "they have three hearts"}
        self.data["post"]["labels"] = {"sources": "Джерела"}
        self.assertEqual("", self.faults())
        text = post_text(self.quiz())
        self.assertIn("Джерела:\nhttps://uk.wikipedia.org/wiki/Море\nhttps://example.org/a%20b\n", text)
        self.data["post"]["labels"] = {"source": "Джерела"}
        self.assertIn("post labels", self.faults())


class Live(unittest.TestCase):
    def test_real_pages(self):
        for url, quote in (("https://en.wikipedia.org/wiki/Octopus", "They have three hearts"),
                           ("https://en.wikipedia.org/wiki/Pacific_Ocean", "The Pacific Ocean is the largest and deepest"),
                           ("https://science.nasa.gov/jupiter/", "Jupiter is the largest and oldest planet in our solar system")):
            with self.subTest(url):
                self.assertIn(plain(quote), page_text(url))


if __name__ == "__main__":
    unittest.main()
