"""Read guide.json, find its faults, and turn it into plain steps for the writers."""
import re
from pathlib import Path

from PIL import Image, ImageChops, ImageStat

from common import Problem, read_json
from shots import source

LABELS = {"before": "Before you start", "result": "You should see", "tip": "Tip", "warning": "Careful", "gap": "To fill in",
          "after": "When you are done", "step": "Step", "steps": "Steps", "picture": "Screenshot for step"}
TOP = {"title", "intro", "before", "steps", "after", "cover", "public", "lang", "labels", "paper", "color"}
FIELDS = {"title", "do", "shot", "marks", "crop", "result", "tip", "warning", "gap"}
PRIVATE = [("an e-mail address", r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"),
           ("a long number", r"(?<![\w.])\+?\d(?:[ ()-]{0,2}\d){8,18}(?!\w)"),
           ("a key or token", r"\b(?=[A-Za-z_-]*\d)(?=[\d_-]*[A-Za-z])[A-Za-z0-9_-]{20,}\b")]
LETTERS = "abcdefghijklmnopqrstuvwxyz"


def is_box(value):
    return isinstance(value, list) and len(value) == 4 and all(isinstance(number, int) and not isinstance(number, bool) for number in value)


def cover_box(item):
    return item.get("box") if isinstance(item, dict) else item


def texts(guide):
    """Every text that a reader will see, with its place."""
    yield from ((name, guide.get(name)) for name in ("title", "intro", "after"))
    yield from ((f"before {place}", text) for place, text in enumerate(guide.get("before") or [], 1))
    for number, step in enumerate(guide.get("steps") or [], 1):
        if isinstance(step, dict):
            yield from ((f"step {number} {name}", step.get(name)) for name in ("title", "do", "result", "tip", "warning", "gap"))
    for shot, items in (guide.get("cover") or {}).items():
        yield from ((f"cover of shot {shot}", item.get("text")) for item in items if isinstance(item, dict))


def edge_share(image, box, across):
    """For each line of a strip, the share of it that lies on an edge between two colours. `across` means horizontal lines."""
    left, top, right, bottom = box
    before = image.crop((left, top - 1, right, bottom - 1) if across else (left - 1, top, right - 1, bottom))
    steps = ImageChops.difference(image.crop(box), before).point(lambda value: 255 if value > 6 else 0)
    line = steps.resize((1, bottom - top) if across else (right - left, 1), Image.BOX)
    return [value / 255 for value in line.tobytes()]


def fit(image, box):
    """Move the sides of a box to the nearest straight edges of a button, field or row, when there are some close by.

    Opposite sides are chosen together: of two near edges, the one that keeps the size of the box is right more often than the edge of a neighbor.
    """
    image, result = image.convert("L"), list(box)
    left, top, right, bottom = box
    scale = max(1, round(max(image.size) / 1500))
    for first, second, across in ((0, 2, False), (1, 3, True)):
        reach = min(16 * scale, round(0.4 * (box[second] - box[first])))
        inset = 0.2 * ((right - left) if across else (bottom - top))
        limit = image.height if across else image.width
        moves = []
        for side in (first, second):
            start, end = max(1, box[side] - reach), min(limit, box[side] + reach + 1)
            good = []
            if end - start > 1 and inset >= 1:
                strip = ((round(left + inset), start, round(right - inset), end) if across else
                         (start, round(top + inset), end, round(bottom - inset)))
                good = [start + place - box[side] for place, share in enumerate(edge_share(image, strip, across)) if share > 0.85]
            moves.append(good or [0])
        one, two = min(((one, two) for one in moves[0] for two in moves[1]), key=lambda pair: abs(pair[0]) + abs(pair[1]) + 1.5 * abs(pair[1] - pair[0]))
        if box[second] + two - box[first] - one > 4:
            result[first], result[second] = box[first] + one, box[second] + two
    return result


class Plan:
    def __init__(self, work):
        self.work = Path(work).resolve()
        self.book = read_json(self.work / "shots.json")
        self.guide = read_json(self.work / "guide.json")
        self.shots = {shot["id"]: shot for shot in self.book["shots"]}
        self.pictures, self.faults, self.notes = {}, [], []
        if not isinstance(self.guide, dict):
            raise Problem("guide.json must be one object with a title and steps")
        self.labels = {**LABELS, **(self.guide.get("labels") or {})}
        self.examine()

    def picture(self, number):
        if number not in self.pictures:
            self.pictures[number] = source(self.shots[number])
        return self.pictures[number]

    def covers(self, number):
        return [item if isinstance(item, dict) else {"box": item} for item in (self.guide.get("cover") or {}).get(str(number), [])]

    def box_fault(self, box, shot, place):
        if not is_box(box):
            return f"{place}: give four whole numbers [left, top, right, bottom]"
        left, top, right, bottom = box
        if left >= right or top >= bottom:
            return f"{place}: left must be less than right, and top less than bottom, in {box}"
        if left < 0 or top < 0 or right > shot["width"] or bottom > shot["height"]:
            return f"{place}: {box} is outside shot {shot['id']}, which is {shot['width']}x{shot['height']}"
        return None

    def flat(self, number, box):
        return ImageStat.Stat(self.picture(number).crop(box).convert("L")).stddev[0] < 2

    def cut(self, number, box):
        """The sides where the edge of the box goes through letters or a button. A side is clean when a plain line lies within three pixels."""
        image = self.picture(number).convert("L")
        left, top, right, bottom = box
        reach = max(3, round(max(image.size) / 480))
        found = []
        for side, place, across in (("left", left, False), ("top", top, True), ("right", right, False), ("bottom", bottom, True)):
            limit = image.height if across else image.width
            lines = [at for at in range(place - reach, place + reach + 1) if 0 <= at < limit]
            inset = 0.12 * ((right - left) if across else (bottom - top))
            spread = [ImageStat.Stat(image.crop((round(left + inset), at, round(right - inset), at + 1) if across else
                                                (at, round(top + inset), at + 1, round(bottom - inset)))).stddev[0] for at in lines]
            if spread and min(spread) > 9:
                found.append(side)
        return found

    def leftover(self, number, box):
        """The sides where letters go on directly beside a cover."""
        image = self.picture(number).convert("L")
        left, top, right, bottom = box
        wide = max(4, round((bottom - top) * 0.45))
        found = []
        for side, part in (("left", (left - wide, top, left, bottom)), ("right", (right, top, right + wide, bottom))):
            part = (max(0, part[0]), part[1], min(image.width, part[2]), part[3])
            if part[2] - part[0] > 1 and ImageStat.Stat(image.crop(part)).stddev[0] > 12:
                found.append(side)
        return found + [side for side in self.cut(number, box) if side in ("top", "bottom")]

    def examine(self):
        guide, fix = self.guide, self.faults.append
        for name in sorted(set(guide) - TOP):
            fix(f"unknown field {name!r}; the fields are {', '.join(sorted(TOP))}")
        if not isinstance(guide.get("title"), str) or not guide["title"].strip():
            fix("title is missing")
        if guide.get("paper", "A4") not in ("A4", "Letter"):
            fix("paper must be A4 or Letter")
        if not re.fullmatch(r"#[0-9a-fA-F]{6}", str(guide.get("color", "#d6246e"))):
            fix("color must look like #d6246e")
        if not isinstance(guide.get("before", []), list):
            fix("before must be a list of texts")
            guide["before"] = []
        if not str(guide.get("lang", "en")).lower().startswith("en"):
            missing = [name for name in LABELS if name not in (guide.get("labels") or {})]
            if missing:
                fix(f"lang is {guide['lang']}: give labels in that language for {', '.join(missing)}")
        steps = guide.get("steps")
        if not isinstance(steps, list) or not steps:
            fix("steps must be a list with one step or more")
            guide["steps"] = []
        self.examine_covers()
        for number, step in enumerate(guide["steps"], 1):
            self.examine_step(number, step)
        self.examine_words()
        shown = [step for step in guide["steps"] if isinstance(step, dict) and isinstance(step.get("shot"), int)]
        used = {step["shot"] for step in shown}
        spare = [str(number) for number in self.shots if number not in used]
        if spare:
            self.notes.append(f"not used in the guide: shot {', '.join(spare)}")
        placed = {step["shot"] for step in shown if step.get("marks")}
        placed |= {int(key) for key, items in (guide.get("cover") or {}).items() if key.isdigit() and items}
        blind = [str(number) for number in self.shots if number in placed & used and not (self.work / "look" / f"zoom-{number}.png").exists()]
        if blind:
            self.notes.append(f"you did not zoom in on shot {', '.join(blind)}; do it, and compare the numbers of the marks and covers")

    def examine_covers(self):
        cover = self.guide.get("cover") or {}
        if not isinstance(cover, dict) or not all(isinstance(items, list) for items in cover.values()):
            self.faults.append('cover must look like {"1": [[left, top, right, bottom]]}')
            self.guide["cover"] = {}
            return
        for key, items in cover.items():
            if not key.isdigit() or int(key) not in self.shots:
                self.faults.append(f"cover: there is no shot {key}")
                continue
            for place, item in enumerate(items, 1):
                box = cover_box(item)
                fault = self.box_fault(box, self.shots[int(key)], f"cover {place} of shot {key}")
                if fault:
                    self.faults.append(fault)
                elif self.flat(int(key), box):
                    self.notes.append(f"cover {place} of shot {key} is on an empty area; is it in the right place?")
                elif self.leftover(int(key), box):
                    self.notes.append(f"cover {place} of shot {key}: something goes on at its {' and '.join(self.leftover(int(key), box))} edge; "
                                      "zoom in, and make the cover larger if private letters stay visible")

    def examine_step(self, number, step):
        fix = self.faults.append
        if not isinstance(step, dict):
            fix(f"step {number} must be an object")
            return
        for name in sorted(set(step) - FIELDS):
            fix(f"step {number}: unknown field {name!r}; the fields are {', '.join(sorted(FIELDS))}")
        for name in ("title", "do"):
            if not isinstance(step.get(name), str) or not step[name].strip():
                fix(f"step {number}: {name} is missing")
        length = sum(len(str(step.get(name) or "").split()) for name in FIELDS - {"shot", "marks", "crop"})
        if length > 150:
            fix(f"step {number} has {length} words; split it into steps with one action each")
        shot, marks, crop = step.get("shot"), step.get("marks") or [], step.get("crop")
        if shot is None:
            if marks or crop:
                fix(f"step {number} has marks or a crop but no shot")
            return
        if shot not in list(self.shots):
            fix(f"step {number}: there is no shot {shot}")
            return
        if not isinstance(marks, list) or is_box(marks):
            fix(f"step {number}: marks must be a list of boxes, such as [[10, 20, 110, 60]]")
            return
        if crop is not None:
            fault = self.box_fault(crop, self.shots[shot], f"step {number} crop")
            if fault:
                fix(fault)
                crop = None
        for place, box in enumerate(marks):
            name = f"step {number} mark {LETTERS[place % 26]}"
            fault = self.box_fault(box, self.shots[shot], name)
            if fault:
                fix(fault)
                continue
            if crop and not (crop[0] <= box[0] and crop[1] <= box[1] and box[2] <= crop[2] and box[3] <= crop[3]):
                fix(f"{name} is outside the crop of that step")
            if self.flat(shot, box):
                self.notes.append(f"{name} is on an empty area; is it in the right place?")
            elif self.cut(shot, fit(self.picture(shot), box)):
                self.notes.append(f"{name}: its {' and '.join(self.cut(shot, fit(self.picture(shot), box)))} edge goes through something; zoom in and move the edge")
            area = (box[2] - box[0]) * (box[3] - box[1]) / (self.shots[shot]["width"] * self.shots[shot]["height"])
            if area > 0.35:
                self.notes.append(f"{name} covers {area:.0%} of the screenshot; mark the one thing to use")
        words = f"{step.get('do')} {step.get('result')}"
        used = set(re.findall(r"\{([a-z])\}", words))
        have = set(LETTERS[:len(marks)])
        if used - have:
            fix(f"step {number}: the text names mark {', '.join(sorted(used - have))}, but there are {len(marks)} marks")
        if len(marks) > 1 and have - used:
            fix(f"step {number}: put {', '.join('{' + letter + '}' for letter in sorted(have - used))} in the text, so that the reader knows which mark is which")

    def examine_words(self):
        allowed = {str(text).casefold() for text in self.guide.get("public") or []}
        for place, text in texts(self.guide):
            if text is not None and not isinstance(text, str):
                self.faults.append(f"{place} must be a text")
            for kind, pattern in PRIVATE if isinstance(text, str) else ():
                for found in re.findall(pattern, text):
                    if found.casefold() not in allowed and not re.search(r"@example\.|\.example$", found):
                        self.faults.append(f"{place} shows {kind} ({found}): write a made-up one, or put it in \"public\" when every reader may see it")

    def steps(self):
        """The steps in the form that the writers use."""
        result = []
        for number, step in enumerate(self.guide["steps"], 1):
            marks = [fit(self.picture(step["shot"]), box) for box in step.get("marks") or []]
            names = [str(number)] if len(marks) == 1 else [f"{number}{LETTERS[place]}" for place in range(len(marks))]
            result.append({**step, "number": number, "marks": marks, "names": names, "shot": step.get("shot")})
        return result

    def report(self):
        for fault in self.faults:
            print(f"FIX: {fault}")
        for note in self.notes:
            print(f"note: {note}")


def named(text, step):
    """The text with {a} or ({a}) replaced by the name on the mark, as (**4a**), so that it does not run into a button name."""
    return re.sub(r"\(\{([a-z])\}\)|\{([a-z])\}", lambda found: f"(**{step['names'][LETTERS.index(found[1] or found[2])]}**)", text)
