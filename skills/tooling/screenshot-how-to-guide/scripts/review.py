"""Make close-up sheets of every mark and every cover, so that the agent can see if each one is in the right place."""
import textwrap

from PIL import Image, ImageDraw

from draw import cover, font, mark, unit
from plan import LETTERS, cover_box

WIDE, HIGH, WORDS = 460, 300, 62


def close_up(image, box):
    """The part around a box, wide enough to see what is beside it."""
    left, top, right, bottom = box
    width = max((right - left) * 1.8, 320 * unit(image.size), (bottom - top) * 1.8 * WIDE / HIGH)
    height = width * HIGH / WIDE
    x, y = (left + right - width) / 2, (top + bottom - height) / 2
    part = Image.new("RGB", (round(width), round(height)), (225, 228, 235))
    part.paste(image, (round(-x), round(-y)))
    return part.resize((WIDE, HIGH), Image.LANCZOS)


def tiles(plan, steps):
    for step in steps:
        if step["shot"] is None:
            continue
        image = plan.picture(step["shot"]).copy()
        cover(image, plan.covers(step["shot"]))
        mark(image, step["marks"], step["names"], plan.guide.get("color", "#d6246e"))
        for place, box in enumerate(step["marks"]):
            words = step["do"].replace("{" + LETTERS[place] + "}", f"[{step['names'][place]}]")
            yield close_up(image, box), f"Mark {step['names'][place]} (shot {step['shot']}): {words.replace('**', '')}"
    for number in plan.shots:
        items = plan.covers(number)
        if items:
            image = plan.picture(number).copy()
            cover(image, items)
            for place, item in enumerate(items, 1):
                yield close_up(image, cover_box(item)), f"Cover {place} of shot {number}: is every private letter hidden?"


def write_review(plan, steps, folder):
    """Sheets of up to nine close-ups. Gives the paths."""
    folder.mkdir(exist_ok=True)
    for old in folder.glob("close-up-*.png"):
        old.unlink()
    parts, paths = list(tiles(plan, steps)), []
    for start in range(0, len(parts), 9):
        group = parts[start:start + 9]
        rows = -(-len(group) // 3)
        sheet = Image.new("RGB", (3 * (WIDE + 12) + 12, rows * (HIGH + WORDS + 12) + 12), "white")
        pen, letters = ImageDraw.Draw(sheet), font(14, False)
        for place, (picture, words) in enumerate(group):
            x, y = 12 + place % 3 * (WIDE + 12), 12 + place // 3 * (HIGH + WORDS + 12)
            sheet.paste(picture, (x, y))
            pen.multiline_text((x, y + HIGH + 4), "\n".join(textwrap.wrap(words, 58)[:3]), fill=(20, 24, 32), font=letters)
        path = folder / f"close-up-{start // 9 + 1}.png"
        sheet.save(path)
        paths.append(path)
    return paths
