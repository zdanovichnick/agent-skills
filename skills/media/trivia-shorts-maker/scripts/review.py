"""Measure the finished file and put its important moments on one sheet."""
import io
import re

from PIL import Image, ImageDraw

from common import SHAPES, Problem, ffmpeg
from letters import Letters
from sound import loudness


def still(path, at):
    data, _ = ffmpeg("-ss", f"{at:.3f}", "-i", path, "-frames:v", "1", "-f", "image2pipe", "-c:v", "png", "-")
    if not data:
        raise Problem(f"there is no picture at second {at:.1f}")
    return Image.open(io.BytesIO(data)).convert("RGB")


def facts(path):
    _, text = ffmpeg("-i", path, "-f", "null", "-")
    hours, minutes, seconds = re.search(r"Duration: (\d+):(\d+):([\d.]+)", text).groups()
    size = re.search(r"Video:.*?, (\d+)x(\d+)", text)
    return {"length": int(hours) * 3600 + int(minutes) * 60 + float(seconds), "size": (int(size[1]), int(size[2])), "sound": "Audio:" in text}


def moments(quiz):
    """(name, second) of each picture on the sheet: the hook, each question with its clock and with its answer, the end."""
    found = [("start", 0.0)]
    for screen in quiz.times[1:-1]:
        found += [(f"question {screen['number']}", screen["clock"] + 0.5), (f"answer {screen['number']}", screen["end"] - 0.35)]
    return [*found, ("end", quiz.length - 0.4)]


def sheet(quiz, path):
    shots = [(name, still(path, at)) for name, at in moments(quiz)]
    wide = 330 if quiz.shape == "vertical" else 480
    high = round(wide * shots[0][1].height / shots[0][1].width)
    across = 6 if quiz.shape == "vertical" else 4
    rows = -(-len(shots) // across)
    page = Image.new("RGB", (across * (wide + 12) + 12, rows * (high + 46) + 12), "#202226")
    pen, face = ImageDraw.Draw(page), Letters("abc").bold(24)
    for place, (name, shot) in enumerate(shots):
        x, y = 12 + place % across * (wide + 12), 12 + place // across * (high + 46)
        pen.text((x, y), name, font=face, fill="white")
        page.paste(shot.resize((wide, high), Image.LANCZOS), (x, y + 32))
    page.save(quiz.folder / "review.jpg", quality=90)


def inspect(quiz):
    path, draft = quiz.folder / "quiz.mp4", False
    if not path.is_file() or (quiz.folder / "draft.mp4").is_file() and (quiz.folder / "draft.mp4").stat().st_mtime > path.stat().st_mtime:
        path, draft = quiz.folder / "draft.mp4", True
    if not path.is_file():
        raise Problem("there is no video yet. Run render first")
    if path.stat().st_mtime < (quiz.folder / "quiz.json").stat().st_mtime:
        raise Problem(f"quiz.json is newer than {path.name}. Render again")
    found, faults = facts(path), []
    if abs(found["length"] - quiz.length) > 0.3:
        faults.append(f"the video lasts {found['length']:.1f} seconds, planned {quiz.length:.1f}")
    if not draft and found["size"] != SHAPES[quiz.shape]:
        faults.append(f"the size is {found['size'][0]}x{found['size'][1]}")
    if not found["sound"]:
        faults.append("there is no sound")
    else:
        loud = loudness(path=path)
        if not -17 <= loud <= -12:
            faults.append(f"the loudness is {loud:.1f} LUFS, it should be near -14")
        print(f"{path.name}: {found['size'][0]}x{found['size'][1]}, {found['length']:.1f} seconds, {loud:.1f} LUFS")
    sheet(quiz, path)
    for fault in faults:
        print(f"FIX: {fault}")
    print(f"Look at {quiz.folder / 'review.jpg'}" + (" (this is the draft, not the result)" if draft else ""))
    return len(faults)
