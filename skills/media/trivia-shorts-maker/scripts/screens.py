"""Draw every moment of the quiz."""
import math
import random
from functools import lru_cache

from PIL import Image, ImageChops, ImageColor, ImageDraw, ImageFilter, ImageOps

from common import SHAPES, Problem
from letters import Letters, wrap

# back: the two colours of the background. choice: the choice cards. Text on back and choice is white, text on accent is ink.
THEMES = {"night": {"back": ("#1a1040", "#43208a"), "glow": "#7b4dff", "ink": "#1a1040", "choice": "#36227a", "accent": "#ffd23f"},
          "ocean": {"back": ("#032b43", "#0a6c86"), "glow": "#19b5c9", "ink": "#032b43", "choice": "#0b4a66", "accent": "#ffd166"},
          "sunny": {"back": ("#b23a00", "#e07a00"), "glow": "#ffb703", "ink": "#4a1800", "choice": "#6e2600", "accent": "#ffe45c"},
          "candy": {"back": ("#8e1257", "#5b22b8"), "glow": "#ff5fa2", "ink": "#3d0a4d", "choice": "#4c1180", "accent": "#ffe14d"},
          "forest": {"back": ("#0b3126", "#1f6b47"), "glow": "#5fbf6a", "ink": "#0b3126", "choice": "#124838", "accent": "#ffc94d"}}
RIGHT, RIGHT_INK, WHITE, EDGE = "#35d67f", "#04301a", "#ffffff", "#c2c6d0"
# left, right, top, bottom of the part that no app covers with its buttons; how many choices stand side by side; base text size
AREA = {"vertical": (80, 1000, 200, 1540, 1, 1.0), "square": (56, 1024, 48, 1032, 2, 0.8), "wide": (150, 1770, 56, 1024, 2, 1.0)}
PAD = 30
SLIDE = 0.32


def ease(value):
    value = min(max(value, 0.0), 1.0)
    return 1 - (1 - value) ** 3


def spring(value):
    value = min(max(value, 0.0), 1.0)
    return 1 + 1.9 * (value - 1) ** 3 + 0.9 * (value - 1) ** 2


@lru_cache(maxsize=512)
def shape(width, height, radius):
    """A smooth mask of a rounded box."""
    big = Image.new("L", (width * 3, height * 3), 0)
    ImageDraw.Draw(big).rounded_rectangle((0, 0, width * 3 - 1, height * 3 - 1), radius * 3, fill=255)
    return big.resize((width, height), Image.LANCZOS)


def box(width, height, radius, fill, shadow=True, line=None):
    """A rounded box with a soft shadow. The box starts PAD pixels inside the image. line: the colour of a thin edge."""
    width, height = round(width), round(height)
    image = Image.new("RGBA", (width + 2 * PAD, height + 2 * PAD), (0, 0, 0, 0))
    mask = shape(width, height, min(radius, height // 2, width // 2))
    if shadow:
        dark = Image.new("L", image.size, 0)
        dark.paste(mask.point(lambda value: value * 80 // 255), (PAD, PAD + 8))
        image.putalpha(dark.filter(ImageFilter.GaussianBlur(9)))
    image.paste(Image.new("RGBA", (width, height), line or fill), (PAD, PAD), mask)
    if line:
        image.paste(Image.new("RGBA", (width - 8, height - 8), fill), (PAD + 4, PAD + 4), shape(width - 8, height - 8, min(radius - 4, height // 2 - 4)))
    return image


def lighter(color, share):
    return tuple(round(part + (255 - part) * share) for part in ImageColor.getrgb(color))


class Sprite:
    def __init__(self, image, x, y):
        self.image, self.x, self.y = image, round(x), round(y)

    def put(self, frame, dx=0, dy=0, alpha=1.0, scale=1.0):
        image, x, y = self.image, self.x + dx, self.y + dy
        if scale != 1.0:
            size = max(1, round(image.width * scale)), max(1, round(image.height * scale))
            x, y = x + (image.width - size[0]) / 2, y + (image.height - size[1]) / 2
            image = image.resize(size, Image.BILINEAR)
        mask = image.getchannel("A")
        if alpha < 1:
            mask = mask.point(lambda value: round(value * alpha))
        frame.paste(image, (round(x), round(y)), mask)


class Screens:
    def __init__(self, quiz):
        self.quiz, self.data = quiz, quiz.data
        self.size = SHAPES[quiz.shape]
        self.colors = dict(THEMES[self.data.get("theme", "night")])
        self.colors["accent"] = self.data.get("accent", self.colors["accent"])
        texts = [self.data["topic"], self.data["hook"], quiz.end["ask"], "0123456789/ABCD?-"]
        texts += [level["name"] for level in quiz.end.get("levels") or []]
        for question in quiz.questions:
            texts += [question["ask"], question["answer"], question.get("fact") or "", question.get("level") or "", *(question.get("options") or [])]
        self.letters = Letters(" ".join(texts))
        self.back = self.background()
        self.made = {}

    def problems(self):
        """Build each screen and give the faults."""
        found = []
        for number in ["hook", *range(1, len(self.quiz.questions) + 1), "end"]:
            try:
                self.parts(number)
            except Problem as problem:
                found.append(str(problem))
        return found

    def parts(self, number):
        if number not in self.made:
            self.made[number] = self.hook() if number == "hook" else self.last() if number == "end" else self.question(number)
        return self.made[number]

    # ---- pieces

    def background(self):
        width, height = self.size[0] + 120, self.size[1] + 120
        first, second = self.colors["back"]
        ramp = Image.linear_gradient("L").rotate(35, Image.BICUBIC, expand=True)
        cut = ramp.width // 4
        ramp = ramp.crop((cut, cut, ramp.width - cut, ramp.height - cut)).resize((width, height), Image.BICUBIC)
        image = Image.composite(Image.new("RGB", (width, height), second), Image.new("RGB", (width, height), first), ramp)
        glow = Image.new("L", (width // 8, height // 8), 0)
        pen = ImageDraw.Draw(glow)
        pen.ellipse((glow.width * 0.45, -glow.height * 0.2, glow.width * 1.3, glow.height * 0.35), fill=120)
        pen.ellipse((-glow.width * 0.4, glow.height * 0.7, glow.width * 0.45, glow.height * 1.2), fill=90)
        glow = glow.filter(ImageFilter.GaussianBlur(glow.width / 7)).resize((width, height), Image.BICUBIC)
        image.paste(self.colors["glow"], (0, 0), glow)
        marks, dice = Image.new("L", (width, height), 0), random.Random(7)
        for row in range(height // 330 + 1):
            for column in range(width // 330 + 1):
                sign = Image.new("L", (260, 260), 0)
                ImageDraw.Draw(sign).text((130, 130), "?", font=self.letters.heavy(dice.choice((90, 130, 170))), fill=17, anchor="mm")
                sign = sign.rotate(dice.uniform(-35, 35), Image.BICUBIC)
                spot = column * 330 + (165 if row % 2 else 0) + dice.randint(-30, 30), row * 330 + dice.randint(-30, 30)
                marks.paste(sign, spot, sign.point(lambda value: 255 if value else 0))
        image.paste(WHITE, (0, 0), marks.filter(ImageFilter.GaussianBlur(1)))
        return image

    def canvas(self, now):
        x, y = 60 + 55 * math.sin(now * 0.23), 60 + 55 * math.cos(now * 0.19)
        return self.back.crop((round(x), round(y), round(x) + self.size[0], round(y) + self.size[1]))

    def fitted(self, text, face, sizes, width, lines):
        """The largest size at which the text needs no more than this many lines."""
        for size in sizes:
            broken = wrap(text, face(size), width)
            if broken and len(broken) <= lines:
                return broken, size
        return None, None

    def pill(self, text, size, fill, ink):
        face = self.letters.bold(size)
        wide, high = face.getlength(text) + size * 1.4, size * 1.75
        image = box(wide, high, round(high / 2), fill, shadow=False)
        ImageDraw.Draw(image).text((PAD + wide / 2, PAD + high / 2), text, font=face, fill=ink, anchor="mm")
        return image, wide, high

    def write(self, image, lines, face, size, fill, x, y, anchor="mm"):
        pen = ImageDraw.Draw(image)
        for place, line in enumerate(lines):
            pen.text((x, y + (place + 0.5) * size * 1.2), line, font=face(size), fill=fill, anchor=anchor)

    # ---- screens

    def header(self, number, unit):
        left, right, top, *_ = AREA[self.quiz.shape]
        wide, high = right - left, round(78 * unit)
        image = Image.new("RGBA", (wide, high), (0, 0, 0, 0))
        pen, size = ImageDraw.Draw(image), 36 * unit
        pen.text((0, size * 0.6), self.data["topic"], font=self.letters.bold(size), fill=self.colors["accent"], anchor="lm")
        total, gap = len(self.quiz.questions), 10
        pen.text((wide, size * 0.6), f"{number}/{total}", font=self.letters.bold(size), fill=WHITE, anchor="rm")
        step = (wide + gap) / total
        for place in range(total):
            fill = self.colors["accent"] if place < number else (255, 255, 255, 70)
            bar = shape(round(step - gap), 12, 6)
            image.paste(Image.new("RGBA", bar.size, fill), (round(place * step), high - 14), bar)
        return Sprite(image, left, top), high

    def question(self, number):
        item = self.quiz.questions[number - 1]
        left, right, top, bottom, side, unit = AREA[self.quiz.shape]
        header, used = self.header(number, unit)
        room = bottom - top - used - 24
        for step in range(15):
            built = self.blocks(item, right - left, side, unit * (1.4 - 0.05 * step), room)
            if built and built["height"] <= room:
                break
        else:
            raise Problem(f"question {number}: too much text for the {self.quiz.shape} screen. Write a shorter question, options or fact")
        y = top + used + 24 + (room - built["height"]) / 2
        for name in ("card", "fact"):
            if built[name]:
                built[name].x, built[name].y = built[name].x + left, round(built[name].y + y)
        for choice in built["choices"]:
            for sprite in choice.values():
                sprite.x, sprite.y = sprite.x + left, round(sprite.y + y)
        x_ring, y_ring, radius = built["ring"]
        return {**built, "header": header, "ring": (x_ring + left, y_ring + y, radius)}

    def blocks(self, item, wide, side, unit, room):
        """Card, choices and fact below each other, from y = 0. None when a word is wider than its box."""
        gap, inner = round(22 * unit), wide - round(96 * unit)
        radius = round(74 * unit)
        lines, size = self.fitted(item["ask"], self.letters.bold, [60 * unit, 54 * unit, 48 * unit], inner, 3 if self.quiz.shape == "wide" else 5)
        if not lines:
            return None
        card, x, y = self.card(item, lines, size, wide, unit, radius, room)
        blocks = {"card": Sprite(card, -PAD, -PAD), "ring": (x, y, radius)}
        y = card.height - 2 * PAD + radius + gap
        blocks["choices"], y = self.choices(item, wide, side, unit, gap, y)
        if blocks["choices"] is None:
            return None
        blocks["fact"] = None
        if item.get("fact"):
            inside = 34 * unit
            lines, size = self.fitted(item["fact"], self.letters.bold, [40 * unit, 36 * unit, 32 * unit], wide - 2 * inside, 3)
            if not lines:
                return None
            high = len(lines) * size * 1.2 + 44 * unit
            image = box(wide, high, round(30 * unit), (*ImageColor.getrgb(self.colors["ink"]), 215), shadow=False)
            self.write(image, lines, self.letters.bold, size, self.colors["accent"], PAD + wide / 2, PAD + 22 * unit)
            blocks["fact"] = Sprite(image, -PAD, y + gap - PAD)
            y += gap + high
        blocks["height"] = y
        return blocks

    def card(self, item, lines, size, wide, unit, radius, room):
        pad, level = round(44 * unit), None
        text_high = len(lines) * size * 1.2
        high = pad + text_high + radius + round(20 * unit)
        if item.get("level"):
            level = self.pill(item["level"], 30 * unit, self.colors["accent"], self.colors["ink"])
            high += level[2] + 18 * unit
        picture = None
        if item.get("picture"):
            most = room * 0.3
            with Image.open(self.quiz.folder / item["picture"]["file"]) as source:
                picture = ImageOps.exif_transpose(source).convert("RGBA")
            picture = Image.alpha_composite(Image.new("RGBA", picture.size, WHITE), picture)
            scale = min((wide - 2 * pad) / picture.width, most / picture.height)
            picture = picture.resize((max(1, round(picture.width * scale)), max(1, round(picture.height * scale))), Image.LANCZOS)
            high += picture.height + 26 * unit
        image = box(wide, high, round(40 * unit), WHITE)
        y = PAD + pad
        if level:
            image.alpha_composite(level[0], (round(PAD + (wide - level[1]) / 2) - PAD, round(y) - PAD))
            y += level[2] + 18 * unit
        if picture:
            place, corner, edge = (round(PAD + (wide - picture.width) / 2), round(y)), round(22 * unit), 3
            image.paste(EDGE, (place[0] - edge, place[1] - edge, place[0] + picture.width + edge, place[1] + picture.height + edge),
                        shape(picture.width + 2 * edge, picture.height + 2 * edge, corner + edge))
            image.paste(picture, place, shape(*picture.size, corner))
            y += picture.height + 26 * unit
        self.write(image, lines, self.letters.bold, size, self.colors["ink"], PAD + wide / 2, y)
        return image, wide / 2, high

    def choices(self, item, wide, side, unit, gap, y):
        options = item.get("options")
        if not options:
            hidden = self.choice("?", None, wide, 150 * unit, unit, self.colors["choice"], WHITE, (64 * unit, 1))
            for look in ((60, 1), (50, 1), (42, 2)):
                shown = self.choice(item["answer"], None, wide, 150 * unit, unit, RIGHT, RIGHT_INK, (look[0] * unit, look[1]))
                if shown:
                    break
            else:
                return None, y
            return [{"wait": Sprite(hidden, -PAD, y - PAD), "after": Sprite(shown, -PAD, y - PAD)}], y + 150 * unit
        column = (wide - gap * (side - 1)) / side
        for high, size, lines in ((118, 50, 1), (118, 44, 1), (118, 38, 1), (118, 38, 2), (150, 40, 2), (150, 36, 2)):
            high, look = high * unit, (size * unit, lines)
            made = [self.choice(text, "ABCD"[place], column, high, unit, self.colors["choice"], WHITE, look) for place, text in enumerate(options)]
            if all(made):
                break
        else:
            return None, y
        choices = []
        for place, (text, image) in enumerate(zip(options, made)):
            row, spot = divmod(place, side)
            x = spot * (column + gap)
            if side > 1 and place == len(options) - 1 and spot == 0:
                x = (wide - column) / 2
            after = self.choice(text, "ABCD"[place], column, high, unit, RIGHT, RIGHT_INK, look) if text == item["answer"] else None
            spot = -PAD + x, y - PAD + row * (high + gap)
            choices.append({"wait": Sprite(image, *spot), **({"after": Sprite(after, *spot)} if after else {})})
        rows = math.ceil(len(options) / side)
        return choices, y + rows * high + (rows - 1) * gap

    def choice(self, text, letter, wide, high, unit, fill, ink, look):
        """One card with a text of this size and this many lines at most, or None when the text does not fit."""
        badge = high * 0.62 if letter else 0
        room = wide - (badge + 74 * unit if letter else 60 * unit)
        lines, size = self.fitted(text, self.letters.bold, [look[0]], room, look[1])
        if not lines or len(lines) * size * 1.2 > high * 0.86:
            return None
        image = box(wide, high, round(30 * unit), fill, line=WHITE if fill == RIGHT else lighter(fill, 0.35))
        x = PAD + wide / 2
        if letter:
            good = fill == RIGHT
            edge = (high - badge) / 2
            image.paste(Image.new("RGBA", (round(badge), round(badge)), WHITE if good else self.colors["accent"]), (round(PAD + edge), round(PAD + edge)),
                        shape(round(badge), round(badge), round(18 * unit)))
            center = PAD + edge + badge / 2, PAD + high / 2
            if good:
                self.tick(image, *center, badge * 0.3, RIGHT_INK)
            else:
                ImageDraw.Draw(image).text(center, letter, font=self.letters.heavy(badge * 0.62), fill=self.colors["ink"], anchor="mm")
            x = PAD + edge + badge + 26 * unit
        self.write(image, lines, self.letters.bold, size, ink, x, PAD + (high - len(lines) * size * 1.2) / 2, "lm" if letter else "mm")
        return image

    @staticmethod
    def tick(image, x, y, reach, fill):
        points = [(x - reach, y + reach * 0.05), (x - reach * 0.25, y + reach * 0.75), (x + reach, y - reach * 0.7)]
        size = round(reach * 4)
        big = Image.new("L", (size * 4, size * 4), 0)
        moved = [((px - x) * 4 + size * 2, (py - y) * 4 + size * 2) for px, py in points]
        pen, line = ImageDraw.Draw(big), round(reach * 1.7)
        pen.line(moved, fill=255, width=line, joint="curve")
        for px, py in moved:
            pen.ellipse((px - line / 2, py - line / 2, px + line / 2, py + line / 2), fill=255)
        mask = big.resize((size, size), Image.LANCZOS)
        image.paste(Image.new(image.mode, mask.size, fill), (round(x - size / 2), round(y - size / 2)), mask)

    def hook(self):
        left, right, top, bottom, _, unit = AREA[self.quiz.shape]
        wide, tall = right - left, self.quiz.shape == "vertical"
        sizes = [size * unit for size in ((230, 210, 190, 170, 150, 134, 118, 104, 92, 80) if tall else (170, 150, 132, 116, 102, 90, 78))]
        ring = (112 if tall else 96) * unit
        room = bottom - top - (105 if tall else 81) * unit - 96 * unit - 2 * ring - 20
        lines = None
        while sizes and not (lines and len(lines) * size * 1.2 <= room):
            lines, size = self.fitted(self.data["hook"], self.letters.heavy, sizes, wide, 5 if tall else 3)
            sizes = sizes[1:]
        if not lines or len(lines) * size * 1.2 > room:
            raise Problem("hook: this text is too long for the screen. Use at most eight short words")
        label, label_wide, label_high = self.pill(self.data["topic"], (60 if tall else 46) * unit, self.colors["accent"], self.colors["ink"])
        text = Image.new("RGBA", (wide + 40, round(len(lines) * size * 1.2) + 20), (0, 0, 0, 0))
        shadow = text.copy()
        self.write(shadow, lines, self.letters.heavy, size, (0, 0, 0, 110), wide / 2 + 20, 8)
        text = Image.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(6)), text)
        self.write(text, lines, self.letters.heavy, size, WHITE, wide / 2 + 20, 0)
        high = label_high + 40 * unit + text.height + 56 * unit + 2 * ring
        y = top + (bottom - top - high) / 2
        middle = (left + right) / 2
        tiles, side = [], ring * 1.5
        for place, (letter, turn) in enumerate(zip("ABCD", (9, -6, 6, -9))):
            tile = box(side, side, round(ring * 0.34), self.colors["choice"], line=WHITE)
            ImageDraw.Draw(tile).text((PAD + side / 2, PAD + side / 2), letter, font=self.letters.heavy(side * 0.6), fill=self.colors["accent"], anchor="mm")
            tile = tile.rotate(turn, Image.BICUBIC, expand=True)
            x = middle + (-1 if place < 2 else 1) * (ring * 1.12 + side * (0.55 + 1.03 * (place in (0, 3))))
            tiles.append(Sprite(tile, x - tile.width / 2, y + high - ring - tile.height / 2 + ring * (0.18 if place in (0, 3) else 0)))
        return {"tiles": tiles, "label": Sprite(label, middle - label_wide / 2 - PAD, y - PAD), "text": Sprite(text, left - 20, y + label_high + 40 * unit),
                "ring": (middle, y + high - ring, ring)}

    def last(self):
        left, right, top, bottom, _, unit = AREA[self.quiz.shape]
        wide, levels = right - left, self.quiz.end.get("levels") or []
        unit *= 1.2 if self.quiz.shape == "vertical" else 1
        lines, size = self.fitted(self.quiz.end["ask"], self.letters.heavy, [size * unit for size in (112, 100, 90, 80, 70)], wide, 4 if levels else 5)
        if not lines:
            raise Problem("end ask: this text is too long for the screen")
        text = Image.new("RGBA", (wide + 40, round(len(lines) * size * 1.2) + 12), (0, 0, 0, 0))
        self.write(text, lines, self.letters.heavy, size, WHITE, wide / 2 + 20, 0)
        row_high, gap, band = 122 * unit, 22 * unit, min(wide, 1000)
        high = text.height + (56 * unit + len(levels) * (row_high + gap) - gap if levels else 0)
        y = top + (bottom - top - high) / 2
        rows, below = [], y + text.height + 56 * unit
        for place, level in enumerate(levels):
            image = box(band, row_high, round(30 * unit), WHITE)
            score = str(level["from"]) if level["from"] == level["to"] else f"{level['from']}-{level['to']}"
            score_wide = 190 * unit
            tab = shape(round(score_wide), round(row_high), round(30 * unit))
            image.paste(Image.new("RGBA", tab.size, self.colors["accent"]), (PAD, PAD), tab)
            pen = ImageDraw.Draw(image)
            pen.text((PAD + score_wide / 2, PAD + row_high / 2), score, font=self.letters.heavy(56 * unit), fill=self.colors["ink"], anchor="mm")
            name, name_size = self.fitted(level["name"], self.letters.bold, [50 * unit, 44 * unit, 38 * unit, 32 * unit], band - score_wide - 60 * unit, 1)
            if not name:
                raise Problem(f"end level {level['name']}: this text is too long for the screen")
            pen.text((PAD + score_wide + 34 * unit, PAD + row_high / 2), name[0], font=self.letters.bold(name_size), fill=self.colors["ink"], anchor="lm")
            rows.append(Sprite(image, (left + right - band) / 2 - PAD, below + place * (row_high + gap) - PAD))
        return {"text": Sprite(text, left - 20, y), "rows": rows}

    # ---- frames

    def clock(self, frame, x, y, radius, share, text, fill=None):
        """The round clock. share: how much time is left, from 1 to 0."""
        size = round(radius * 2 + 12)
        big = Image.new("RGBA", (size * 3, size * 3), (0, 0, 0, 0))
        pen, edge, line = ImageDraw.Draw(big), 6 * 3, round(radius * 0.17) * 3
        inner = (edge, edge, size * 3 - edge, size * 3 - edge)
        pen.ellipse(inner, fill=fill or self.colors["ink"], outline=WHITE if fill else self.colors["choice"], width=line)
        if share > 0 and not fill:
            pen.arc(inner, -90, -90 + 360 * share, fill="#ff5a4f" if share <= 0.4 else self.colors["accent"], width=line)
        small = big.resize((size, size), Image.LANCZOS)
        corner = round(x - size / 2), round(y - size / 2)
        frame.paste(small, corner, small.getchannel("A"))
        if text:
            ImageDraw.Draw(frame).text((x, y), text, font=self.letters.heavy(radius * 0.95), fill=WHITE, anchor="mm")

    def frame(self, now):
        screens = self.quiz.times
        place = next((index for index, screen in enumerate(screens) if now < screen["end"]), len(screens) - 1)
        screen, frame = screens[place], self.canvas(now)
        getattr(self, "draw_" + screen["kind"])(frame, screen, now)
        return frame

    def draw_hook(self, frame, screen, now):
        parts, leave = self.parts("hook"), -self.size[0] * ease((now - screen["end"] + 0.2) / 0.2) if now > screen["end"] - 0.2 else 0
        parts["label"].put(frame, leave)
        parts["text"].put(frame, leave)
        x, y, radius = parts["ring"]
        for place, tile in enumerate(parts["tiles"]):
            tile.put(frame, leave, 10 * math.sin(now * 5 + place * 1.6))
        beat = 1 + 0.05 * math.sin(now * 2 * math.pi * 1.6)
        self.clock(frame, x + leave, y, radius * beat, 1 - 0.25 * now / screen["end"], "?")

    def draw_question(self, frame, screen, now):
        parts, wide = self.parts(screen["number"]), self.size[0]
        since, after = now - screen["start"], now - screen["reveal"]
        leave = -wide * ease((now - screen["end"] + 0.2) / 0.2) if now > screen["end"] - 0.2 else 0
        parts["header"].put(frame)
        slide = wide * (1 - ease(since / SLIDE)) + leave
        parts["card"].put(frame, slide)
        for place, choice in enumerate(parts["choices"]):
            shift = wide * (1 - ease((since - 0.07 * (place + 1)) / SLIDE)) + leave
            if after < 0:
                choice["wait"].put(frame, shift)
            elif "after" in choice:
                choice["after"].put(frame, shift, scale=1 + 0.06 * math.sin(math.pi * min(after / 0.35, 1)) if after < 0.35 else 1.0)
            else:
                choice["wait"].put(frame, shift, alpha=1 - 0.68 * ease(after / 0.25))
        x, y, radius = parts["ring"]
        if after < 0:
            left = min(self.quiz.seconds, screen["reveal"] - now)
            self.clock(frame, x + slide, y, radius, left / self.quiz.seconds, str(math.ceil(left - 1e-6)))
            return
        grown = radius * max(0.2, spring(after / 0.35))
        self.clock(frame, x + leave, y, grown, 0, None, fill=RIGHT)
        self.tick(frame, x + leave, y, grown * 0.4, RIGHT_INK)
        if parts["fact"]:
            parts["fact"].put(frame, leave, 40 * (1 - ease((after - 0.25) / 0.3)), alpha=ease((after - 0.25) / 0.3))
        self.confetti(frame, x + leave, y, after, screen["number"])

    def confetti(self, frame, x, y, after, seed):
        if after > 1.1:
            return
        dice, pen = random.Random(seed), ImageDraw.Draw(frame)
        for _ in range(34):
            angle, speed, turn = dice.uniform(-math.pi, 0), dice.uniform(500, 1250), dice.uniform(-9, 9)
            color, size = dice.choice((self.colors["accent"], WHITE, RIGHT, self.colors["glow"])), dice.uniform(9, 17) * (1 - after / 1.15)
            px, py = x + math.cos(angle) * speed * after, y + math.sin(angle) * speed * after + 1500 * after * after
            spin = turn * after
            corners = [(math.cos(spin + part) * size, math.sin(spin + part) * size * 0.7) for part in (0.7, 2.4, 3.9, 5.5)]
            pen.polygon([(px + cx, py + cy) for cx, cy in corners], fill=color)

    def draw_end(self, frame, screen, now):
        parts, since = self.parts("end"), now - screen["start"]
        parts["text"].put(frame, self.size[0] * (1 - ease(since / SLIDE)))
        for place, row in enumerate(parts["rows"]):
            row.put(frame, self.size[0] * (1 - ease((since - 0.12 * (place + 1)) / SLIDE)))

    def cover(self):
        return self.frame(0.0)


def difference(first, second):
    """The largest difference between two pictures, from 0 to 255."""
    return max(high for _, high in ImageChops.difference(first, second).getextrema())
