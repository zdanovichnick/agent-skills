"""Read the screenshots, give each one a number, and draw previews with a pixel ruler."""
import re
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageOps, ImageStat, UnidentifiedImageError

from common import Problem, read_json, write_json

KINDS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".gif"}
RULER = 42
LONG = 1500


def natural(name):
    return [int(part) if part.isdigit() else part for part in re.split(r"(\d+)", name.casefold())]


def load(path):
    """The picture as RGB, upright, with see-through parts on white."""
    with Image.open(path) as raw:
        image = ImageOps.exif_transpose(raw)
        if image.mode in ("RGBA", "LA", "P"):
            image = image.convert("RGBA")
            white = Image.new("RGBA", image.size, "white")
            image = Image.alpha_composite(white, image)
        return image.convert("RGB")


def source(shot):
    path = Path(shot["path"])
    if not path.is_file():
        raise Problem(f"screenshot {shot['id']} is gone: {path}")
    return load(path)


def step_for(length):
    """A round distance between ruler lines that gives 6 to 15 lines."""
    for step in (5, 10, 20, 50, 100, 200, 500, 1000):
        if length / step <= 15:
            return step
    return 2000


def ruled(image, box, scale):
    """The part `box` of the picture at `scale`, with rulers that show the pixels of the full picture."""
    left, top, right, bottom = box
    view = image.crop(box).resize((max(1, round((right - left) * scale)), max(1, round((bottom - top) * scale))), Image.LANCZOS)
    step = step_for(max(right - left, bottom - top))
    lines = Image.new("RGBA", view.size, (0, 0, 0, 0))
    pen = ImageDraw.Draw(lines)
    sheet = Image.new("RGB", (view.width + RULER + 8, view.height + RULER + 8), "white")
    marks = []
    for start, end, across in ((left, right, True), (top, bottom, False)):
        for value in range(-(-start // step) * step, end + 1, step):
            spot = round((value - start) * scale)
            pen.line([(spot, 0), (spot, view.height)] if across else [(0, spot), (view.width, spot)], fill=(230, 0, 90, 90))
            marks.append((value, spot, across))
    sheet.paste(Image.alpha_composite(view.convert("RGBA"), lines).convert("RGB"), (RULER, RULER))
    pen, font = ImageDraw.Draw(sheet), ImageFont.load_default(13)
    for value, spot, across in marks:
        place = (RULER + spot, RULER - 4) if across else (RULER - 4, RULER + spot)
        pen.text(place, str(value), fill=(190, 0, 70), font=font, anchor="ms" if across else "rm")
    return sheet


def alike(first, second):
    """Two pictures of the same size with almost no different pixel."""
    if first.size != second.size:
        return False
    return ImageStat.Stat(ImageChops.difference(first.convert("L"), second.convert("L"))).mean[0] < 0.4


def files_in(folder):
    if not folder.is_dir():
        raise Problem(f"no such folder: {folder}")
    return sorted((path for path in folder.iterdir() if path.suffix.lower() in KINDS and path.is_file()), key=lambda path: natural(path.name))


def scan(folder, work):
    folder, work = Path(folder).resolve(), Path(work).resolve()
    paths = files_in(folder)
    if work == folder or folder in work.parents:
        raise Problem("the work folder is inside the screenshot folder; put it beside that folder")
    if not paths:
        raise Problem(f"no screenshots in {folder} (PNG, JPG, WEBP, BMP or GIF)")
    look = work / "look"
    look.mkdir(parents=True, exist_ok=True)
    book = work / "shots.json"
    known = {shot["path"]: shot["id"] for shot in read_json(book)["shots"]} if book.exists() else {}
    shots, seen, following = [], [], max(known.values(), default=0) + 1
    for path in paths:
        try:
            image = load(path)
        except (UnidentifiedImageError, OSError) as fault:
            print(f"note: {path.name} cannot be read and was skipped ({type(fault).__name__})")
            continue
        number = known.get(str(path))
        if number is None:
            number, following = following, following + 1
        shot = {"id": number, "name": path.name, "path": str(path), "width": image.width, "height": image.height}
        scale = min(1.0, (LONG - RULER) / max(image.size))
        ruled(image, (0, 0, *image.size), scale).save(look / f"shot-{number}.png")
        twin = next((other for other, small in seen if alike(small, image)), None)
        seen.append((number, image))
        print(f"shot {number}: {path.name}, {image.width}x{image.height}" + (f", almost the same as shot {twin}" if twin else ""))
        shots.append(shot)
    if not shots:
        raise Problem(f"no readable screenshots in {folder}")
    write_json(book, {"folder": str(folder), "shots": shots})
    print(f"{len(shots)} screenshots in file name order. Look at each look/shot-N.png; the red numbers are pixels of the real screenshot.")


def zoom(work, number, box):
    """A large view of one part, for exact numbers."""
    work = Path(work).resolve()
    shot = find(read_json(work / "shots.json"), number)
    left, top, right, bottom = box
    left, top, right, bottom = max(0, left), max(0, top), min(shot["width"], right), min(shot["height"], bottom)
    if right - left < 8 or bottom - top < 8:
        raise Problem(f"that part is outside shot {number} ({shot['width']}x{shot['height']}) or smaller than 8 pixels")
    scale = max(1.0, min(6.0, 1100 / max(right - left, bottom - top)))
    path = work / "look" / f"zoom-{number}.png"
    ruled(source(shot), (left, top, right, bottom), scale).save(path)
    print(f"Look at {path}")


def find(book, number):
    for shot in book["shots"]:
        if shot["id"] == number:
            return shot
    raise Problem(f"there is no shot {number}; the numbers are {', '.join(str(shot['id']) for shot in book['shots'])}")
