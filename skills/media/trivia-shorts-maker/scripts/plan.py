"""Read quiz.json, find its faults, and work out when each thing happens."""
import re
from pathlib import Path

from PIL import Image

from common import SHAPES, Problem, ffmpeg, read_json

THEMES = ("night", "ocean", "sunny", "candy", "forest")
MUSIC = ("bounce", "tense", "none")
SOUNDS = (".mp3", ".wav", ".m4a", ".ogg", ".flac", ".aac")
CROWD = re.compile(r"\d\s?%|\b\d+\s?(percent|per cent|prozent)\b|\b1 (in|out of|von|sur|de cada) \d+\b|\bonly \d+ (in|out of|people|players)\b"
                   r"|\b(nobody|no one|hardly anyone|most people|everyone) (can|gets?|fails?|knows?)\b", re.I)
LAZY = re.compile(r"^(all|none|both|any) of (the|these|them)\b|^(all|none|both)$", re.I)
KEYS = {"title", "topic", "hook", "hook_source", "format", "theme", "accent", "seconds", "music", "questions", "end", "post"}
QUESTION_KEYS = {"ask", "options", "answer", "fact", "level", "picture", "proof"}


def words(text):
    return len(re.findall(r"\w+", text)) + len(re.findall(r"[\u3040-\u30ff\u4e00-\u9fff]", text)) // 3


def is_text(value):
    return isinstance(value, str) and bool(value.strip())


class Quiz:
    def __init__(self, folder):
        self.folder = Path(folder).resolve()
        self.data = read_json(self.folder / "quiz.json")
        self.faults, self.notes = [], []
        if not isinstance(self.data, dict):
            raise Problem("quiz.json must be one object with the fields of the field list")
        self.questions = self.data.get("questions") if isinstance(self.data.get("questions"), list) else []
        self.shape = self.data.get("format", "vertical")
        self.seconds = self.data.get("seconds", 5)
        self.end = self.data.get("end") if isinstance(self.data.get("end"), dict) else {}
        self.voices = self.find_voices()

    def fix(self, text):
        self.faults.append(text)

    def note(self, text):
        self.notes.append(text)

    # ---- faults

    def limit(self, name, value, most, needed=True):
        if value is None and not needed:
            return
        if not is_text(value):
            self.fix(f"{name}: write a text")
        elif len(value) > most:
            self.fix(f"{name}: {len(value)} characters, at most {most}")

    def check(self):
        data = self.data
        for key in sorted(set(data) - KEYS):
            self.fix(f"{key}: this field does not exist")
        self.limit("title", data.get("title"), 100)
        self.limit("topic", data.get("topic"), 28)
        self.limit("hook", data.get("hook"), 70)
        for key, known in (("format", tuple(SHAPES)), ("theme", THEMES), ("music", MUSIC)):
            if key in data and data[key] not in known:
                self.fix(f"{key}: use one of {', '.join(known)}")
        if "accent" in data and not (is_text(data["accent"]) and re.fullmatch(r"#[0-9a-fA-F]{6}", data["accent"])):
            self.fix('accent: write a colour such as "#ffcc33"')
        if isinstance(self.seconds, bool) or not isinstance(self.seconds, int) or not 3 <= self.seconds <= 15:
            self.fix("seconds: the time to think is a whole number from 3 to 15")
        if not 3 <= len(self.questions) <= 12:
            self.fix(f"questions: {len(self.questions)} found, use 3 to 12")
        for number, question in enumerate(self.questions, 1):
            self.check_question(number, question)
        if not self.faults:
            self.check_pattern()
        self.check_end()
        self.check_post()
        if not self.faults:
            for name, text in (("hook", data["hook"]), ("title", data["title"]), ("post title", data["post"]["title"]), ("end", self.end["ask"])):
                if CROWD.search(text) and not is_text(data.get("hook_source")):
                    self.fix(f"{name}: it says how many people fail or know this. Take it out, or put the study in hook_source")
        if not self.faults:
            self.check_look()
        return not self.faults

    def check_question(self, number, question):
        name = f"question {number}"
        if not isinstance(question, dict):
            return self.fix(f"{name}: must be an object")
        for key in sorted(set(question) - QUESTION_KEYS):
            self.fix(f"{name}: {key} does not exist")
        self.limit(f"{name} ask", question.get("ask"), 110)
        self.limit(f"{name} answer", question.get("answer"), 45)
        self.limit(f"{name} fact", question.get("fact"), 100, needed=False)
        self.limit(f"{name} level", question.get("level"), 14, needed=False)
        options = question.get("options")
        if options is not None:
            if not isinstance(options, list) or not 2 <= len(options) <= 4 or not all(map(is_text, options)):
                self.fix(f"{name} options: write 2 to 4 texts, or leave options out for a question without choices")
            else:
                if len({option.strip().casefold() for option in options}) < len(options):
                    self.fix(f"{name} options: two of them are the same")
                if options.count(question.get("answer")) != 1:
                    self.fix(f"{name} answer: write exactly the same text as the right option")
                for option in options:
                    self.limit(f"{name} option", option, 45)
                    if LAZY.search(option.strip()):
                        self.fix(f'{name}: "{option}" is not a real choice')
        self.check_picture(name, question)
        self.check_proof(name, question)
        return None

    def check_picture(self, name, question):
        if "picture" not in question:
            return
        picture = question["picture"]
        if not isinstance(picture, dict) or not is_text(picture.get("file")):
            return self.fix(f'{name} picture: write {{"file": "pictures/one.jpg", "credit": "who made it and the licence"}}')
        if not is_text(picture.get("credit")):
            self.fix(f'{name} picture: credit is missing. For a picture of the user write "own picture"')
        path = (self.folder / picture["file"]).resolve()
        if not path.is_relative_to(self.folder):
            return self.fix(f"{name} picture: copy the file into the quiz folder")
        try:
            with Image.open(path) as image:
                image.verify()
                if min(image.size) < 200:
                    self.note(f"{name} picture: only {image.width}x{image.height}, it will look soft")
        except (OSError, SyntaxError, ValueError):
            self.fix(f"{name} picture: {picture['file']} is missing or is not a picture")
        return None

    def check_proof(self, name, question):
        proof = question.get("proof")
        if not isinstance(proof, dict) or not (is_text(proof.get("why")) or (is_text(proof.get("url")) and is_text(proof.get("quote")))):
            return self.fix(f'{name} proof: write {{"url": ..., "quote": ...}}, or {{"why": ...}} when no page can prove it')
        if "url" in proof:
            if not re.match(r"https?://[^\s/]+\.[^\s/]+", str(proof["url"])):
                self.fix(f"{name} proof: url must be the full address of the page")
            if is_text(proof.get("quote")) and words(proof["quote"]) < 3:
                self.fix(f"{name} proof: quote at least three words from the page")
        return None

    def check_pattern(self):
        """Viewers see quickly when the right answer has a habit."""
        closed = [question for question in self.questions if question.get("options")]
        kinds = {(len(question.get("options") or []), bool(question.get("picture"))) for question in self.questions}
        if len(self.questions) > 3 and len(kinds) == 1:
            self.note("all questions have the same form. If you wrote them, make one true or false, or one without choices. Leave the user's own questions as they are")
        if len(closed) < 3:
            return
        places = [question["options"].index(question["answer"]) for question in closed]
        top = max(set(places), key=places.count)
        if places.count(top) == len(places):
            self.fix(f"the right answer is always choice {'ABCD'[top]}. Change the order of the options")
        elif places.count(top) > 0.6 * len(places):
            self.note(f"the right answer is choice {'ABCD'[top]} in {places.count(top)} of {len(places)} questions")
        for place in range(len(places) - 2):
            if len(set(places[place:place + 3])) == 1 and len(set(places)) > 1:
                self.note(f"questions {place + 1} to {place + 3} all have the right answer at {'ABCD'[places[place]]}")
        long = [question for question in closed
                if len(question["answer"]) > 1.4 * max(len(option) for option in question["options"] if option != question["answer"])]
        if len(long) > len(closed) / 2:
            self.note("the right answer is often the longest text. Make the wrong ones as exact as the right one")

    def check_end(self):
        self.limit("end ask", self.end.get("ask"), 60)
        levels = self.end.get("levels")
        if levels is None:
            return
        good = isinstance(levels, list) and 2 <= len(levels) <= 4 and all(
            isinstance(level, dict) and isinstance(level.get("from"), int) and isinstance(level.get("to"), int) and is_text(level.get("name"))
            for level in levels)
        if not good:
            return self.fix('end levels: write 2 to 4 of {"from": 0, "to": 2, "name": "Beginner"}')
        reach = [score for level in levels for score in range(level["from"], level["to"] + 1)]
        if reach != list(range(len(self.questions) + 1)):
            self.fix(f"end levels: together they must cover each score from 0 to {len(self.questions)} once")
        for level in levels:
            self.limit("end level name", level["name"], 26)
        return None

    def check_post(self):
        post = self.data.get("post")
        if not isinstance(post, dict):
            return self.fix("post: write title, text and hashtags")
        self.limit("post title", post.get("title"), 100)
        self.limit("post text", post.get("text"), 600)
        labels = post.get("labels") or {}
        if not isinstance(labels, dict) or set(labels) - {"sources", "pictures"} or not all(is_text(word) and len(word) <= 30 for word in labels.values()):
            self.fix('post labels: write the words for "sources" and "pictures", at most 30 characters each')
        tags = post.get("hashtags")
        if not isinstance(tags, list) or not 1 <= len(tags) <= 5 or not all(is_text(tag) and re.fullmatch(r"#\w+", tag) for tag in tags):
            self.fix('post hashtags: write 1 to 5, such as "#quiz"')
        return None

    def check_look(self):
        """Draw each screen once: this finds letters without a font and text without room."""
        from screens import Screens
        try:
            screens = Screens(self)
        except Problem as problem:
            return self.fix(str(problem))
        for problem in screens.problems():
            self.fix(problem)
        length = self.length
        if self.shape == "vertical" and length > 180:
            self.fix(f"the video would last {length:.0f} seconds. YouTube takes a Short of at most 180: use fewer questions")
        elif self.shape == "vertical" and length > 75:
            self.note(f"the video lasts {length:.0f} seconds. Under 60 is easier to watch to the end")
        return None

    # ---- time

    def find_voices(self):
        """voice/hook.*, q1.*, a1.*, end.*: the length of each file in seconds."""
        found, names = {}, {"hook", "end"} | {f"{kind}{number}" for kind in "qa" for number in range(1, len(self.questions) + 1)}
        folder = self.folder / "voice"
        if folder.is_dir():
            for path in sorted(folder.iterdir()):
                if path.suffix.lower() in SOUNDS and path.stem.lower() in names:
                    sound, _ = ffmpeg("-i", path, "-f", "s16le", "-ac", "1", "-ar", "8000", "-")
                    found[path.stem.lower()] = (path, len(sound) / 16000)
                elif path.suffix.lower() in SOUNDS:
                    self.note(f"voice/{path.name} has no place. Use hook, q1, a1, q2, a2 ... and end")
        return found

    def spoken(self, name):
        return self.voices[name][1] + 0.35 if name in self.voices else 0

    @property
    def times(self):
        """Start and end of each screen. A question has also the moments when the clock starts and when the answer comes."""
        hook = max(1.7, 0.6 + 0.27 * words(self.data["hook"]), self.spoken("hook"))
        screens, now = [{"kind": "hook", "start": 0.0, "end": hook}], hook
        for number, question in enumerate(self.questions, 1):
            clock = now + max(1.0, 0.5 + 0.16 * words(question["ask"]), self.spoken(f"q{number}"))
            reveal = clock + self.seconds
            hold = max(1.8, 1.3 + 0.27 * words(question.get("fact") or ""), self.spoken(f"a{number}"))
            screens.append({"kind": "question", "number": number, "start": now, "clock": clock, "reveal": reveal, "end": reveal + hold})
            now = reveal + hold
        last = max(3.0, 1.2 + 0.27 * (words(self.end["ask"]) + 3 * len(self.end.get("levels") or [])), self.spoken("end"))
        return [*screens, {"kind": "end", "start": now, "end": now + last}]

    @property
    def length(self):
        return self.times[-1]["end"]

    def report(self):
        for text in self.faults:
            print(f"FIX: {text}")
        for text in self.notes:
            print(f"note: {text}")
