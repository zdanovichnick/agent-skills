"""Turn screenshots into a how-to guide.

python guide.py scan  SCREENSHOT_FOLDER WORK_FOLDER     number the screenshots and draw previews with a pixel ruler
python guide.py zoom  WORK_FOLDER SHOT LEFT TOP RIGHT BOTTOM     a large view of one part
python guide.py check WORK_FOLDER     find the faults in guide.json
python guide.py build WORK_FOLDER     write guide/guide.html, guide.pdf, guide.md, the pictures, and close-ups in review/
"""
import sys
from pathlib import Path

try:
    from PIL import Image  # noqa: F401
except ImportError:
    sys.exit("FIX: python -m pip install pillow")

from common import Problem
from draw import step_picture
from pages import markdown, web_page
from plan import Plan
from review import write_review
from shots import scan, zoom


def save_pictures(plan, steps, folder):
    folder.mkdir(parents=True, exist_ok=True)
    for old in folder.glob("step-*.*"):
        old.unlink()
    pictures = {}
    for step in steps:
        if step["shot"] is None:
            continue
        image = step_picture(plan, step)
        path = folder / f"step-{step['number']:02d}.png"
        image.save(path, optimize=True)
        if path.stat().st_size > 1_500_000:
            path.unlink()
            path = path.with_suffix(".jpg")
            image.save(path, quality=90)
        pictures[step["number"]] = (path, image.size)
    return pictures


def build(work):
    plan = Plan(work)
    plan.report()
    if plan.faults:
        return 1
    try:
        from paper import write_pdf
    except ImportError:
        print("FIX: python -m pip install fpdf2")
        return 1
    steps, folder = plan.steps(), plan.work / "guide"
    pictures = save_pictures(plan, steps, folder / "images")
    (folder / "guide.html").write_text(web_page(plan, steps, pictures), encoding="utf-8")
    (folder / "guide.md").write_text(markdown(plan, steps, pictures), encoding="utf-8")
    target = folder / "guide.pdf"
    target.unlink(missing_ok=True)
    try:
        pages = write_pdf(plan, steps, pictures, target)
        print(f"guide.pdf: {pages} page{'s' if pages > 1 else ''}")
    except Problem as problem:
        print(f"note: {problem}")
    gaps = [str(step["number"]) for step in steps if step.get("gap")]
    if gaps:
        print(f"note: the reader sees a gap to fill in at step {', '.join(gaps)}")
    print(f"{len(steps)} steps, {len(pictures)} pictures, {sum(len(step['marks']) for step in steps)} marks, "
          f"{sum(len(plan.covers(number)) for number in plan.shots)} covers. The guide is in {folder}")
    for path in write_review(plan, steps, plan.work / "review"):
        print(f"Look at {path}")
    for path, _ in pictures.values():
        print(f"Look at {path}")
    return 0


def check(work):
    plan = Plan(work)
    plan.report()
    if not plan.faults:
        print("guide.json is complete")
    return 1 if plan.faults else 0


def main(arguments):
    try:
        match arguments:
            case ["scan", folder, work]:
                return scan(folder, work) or 0
            case ["zoom", work, shot, *box] if len(box) == 4 and all(text.isdigit() for text in (shot, *box)):
                return zoom(work, int(shot), [int(text) for text in box]) or 0
            case ["check", work]:
                return check(Path(work))
            case ["build", work]:
                return build(Path(work))
    except Problem as problem:
        print(f"FIX: {problem}")
        return 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main(sys.argv[1:]))
