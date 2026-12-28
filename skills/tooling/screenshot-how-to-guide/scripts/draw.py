"""Draw the covers and the numbered marks into a copy of a screenshot."""
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageStat

from common import font_files
from plan import cover_box

COVER = (91, 100, 114)
TALL = 1.15
LONGEST = 2400


def font(size, bold=True):
    path = font_files_once()[1 if bold else 0]
    return ImageFont.truetype(str(path), size) if path else ImageFont.load_default(size)


def font_files_once(found=[]):  # noqa: B006 - the list keeps the answer, because the search reads many folders
    if not found:
        found.append(font_files())
    return found[0]


def is_tall(size):
    return size[1] > TALL * size[0]


def unit(size):
    """How many pixels of the picture make one pixel on the reader's screen."""
    return max(1.0, size[0] / (320 if is_tall(size) else 860))


def cover(image, items):
    """Paint over private parts. The pixels below are replaced, so nothing can bring them back."""
    pen = ImageDraw.Draw(image)
    for item in items:
        box, text = cover_box(item), item.get("text")
        left, top, right, bottom = box
        if not text:
            pen.rectangle((left, top, right - 1, bottom - 1), fill=COVER)
            continue
        part = image.crop(box)
        back = max(part.getcolors(part.width * part.height))[1]
        ink = (32, 36, 44) if ImageStat.Stat(Image.new("RGB", (1, 1), back).convert("L")).mean[0] > 127 else (240, 242, 246)
        pen.rectangle((left, top, right - 1, bottom - 1), fill=back)
        size = max(8, round((bottom - top) * 0.72))
        while size > 8 and font(size, False).getlength(text) > right - left - 4:
            size -= 1
        pen.text((left + 2, (top + bottom) / 2), text, fill=ink, font=font(size, False), anchor="lm")


def overlap(first, second):
    return max(0, min(first[2], second[2]) - max(first[0], second[0])) * max(0, min(first[3], second[3]) - max(first[1], second[1]))


def badge_place(edges, box, width, height, taken):
    """The spot beside the box where the badge hides the least."""
    left, top, right, bottom = box
    middle, centre = (top + bottom) / 2, (left + right) / 2
    spots = [(left - width / 2, middle), (right + width / 2, middle), (centre, top - height / 2), (centre, bottom + height / 2),
             (left, top), (right, top), (left, bottom), (right, bottom)]
    best = None
    for rank, (x, y) in enumerate(spots):
        x = min(max(x, width / 2 + 1), edges.width - width / 2 - 1)
        y = min(max(y, height / 2 + 1), edges.height - height / 2 - 1)
        place = tuple(round(value) for value in (x - width / 2, y - height / 2, x + width / 2, y + height / 2))
        busy = ImageStat.Stat(edges.crop(place)).mean[0]
        hidden = overlap(place, box) / (width * height)
        others = sum(overlap(place, other) for other in taken) / (width * height)
        cost = busy + 60 * hidden + 400 * others + rank * 0.5
        if best is None or cost < best[0]:
            best = (cost, place)
    return best[1]


def mark(image, boxes, names, color):
    """Outline each box and put its name on a badge beside it."""
    scale = unit(image.size)
    line, gap, height = round(3 * scale), round(4 * scale), round(26 * scale)
    letters = font(round(16 * scale))
    edges = image.convert("L").filter(ImageFilter.FIND_EDGES)
    grown = [(max(0, box[0] - gap), max(0, box[1] - gap), min(image.width - 1, box[2] + gap), min(image.height - 1, box[3] + gap)) for box in boxes]
    pen, taken = ImageDraw.Draw(image), []
    for box in grown:
        halo = round(1.5 * scale)
        outer = (box[0] - halo, box[1] - halo, box[2] + halo, box[3] + halo)
        pen.rounded_rectangle(outer, radius=round(7 * scale), outline="white", width=line + 2 * halo)
        pen.rounded_rectangle(box, radius=round(6 * scale), outline=color, width=line)
    for place, (box, name) in enumerate(zip(grown, names)):
        width = max(height, round(letters.getlength(name) + 14 * scale))
        others = [other for index, other in enumerate(grown) if index != place]
        spot = badge_place(edges, box, width, height, taken + others)
        taken.append(spot)
        pen.rounded_rectangle(spot, radius=height / 2, fill=color, outline="white", width=max(1, round(1.5 * scale)))
        pen.text(((spot[0] + spot[2]) / 2, (spot[1] + spot[3]) / 2), name, fill="white", font=letters, anchor="mm")
    return taken


def step_picture(plan, step):
    """The finished picture of one step: covered, cropped, marked."""
    image = plan.picture(step["shot"]).copy()
    cover(image, plan.covers(step["shot"]))
    left, top, right, bottom = step.get("crop") or (0, 0, *image.size)
    image = image.crop((left, top, right, bottom))
    boxes = [(box[0] - left, box[1] - top, box[2] - left, box[3] - top) for box in step["marks"]]
    mark(image, boxes, step["names"], plan.guide.get("color", "#d6246e"))
    if max(image.size) > LONGEST:
        image.thumbnail((LONGEST, LONGEST), Image.LANCZOS)
    return image
