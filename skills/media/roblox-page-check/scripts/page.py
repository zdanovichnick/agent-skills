"""Check the page of one Roblox game. Run: python page.py STEP "FOLDER" ...

get FOLDER LINK [LINK ...]   read the public page of the first game, and of up to three other games to stand next to it
start FOLDER --name NAME [--text FILE] [--icon FILE] [--picture FILE ...]   the same for a game without a public page
look FOLDER                  measure the page and draw look.jpg
report FOLDER                check review.json, then write report.html and new-text.txt
"""
import argparse
import shutil
import sys
from datetime import date
from pathlib import Path


def rivals_of(folder):
    from common import read_json
    return [(path.parent, read_json(path)) for path in sorted(folder.glob("others/*/page.json"))]


def keep_old(folder):
    """Put the last check aside, so that the report can say what changed."""
    from common import read_json
    if not (folder / "page.json").exists():
        return
    old = folder / "last-check"
    old.mkdir(exist_ok=True)
    for name in ("page.json", "checks.json", "review.json"):
        if (folder / name).exists():
            shutil.move(folder / name, old / name)
    for path in (*folder.glob("thumbnail-*.*"), *folder.glob("icon.*")):
        path.unlink()
    print(f"The last check, of {read_json(old / 'page.json').get('checked')}, is in last-check")


def get(folder, links):
    from common import Problem, liked, short
    from roblox import fetch, place_of
    if len(links) > 4:
        raise Problem("At most three other games")
    places = [place_of(link) for link in links]
    if len(set(places)) < len(places):
        raise Problem("The same game stands twice in the links")
    keep_old(folder)
    page = fetch(links[0], folder)
    likes = liked(page)
    print(f"Game: {page['name']}\nBy {page['creator']}, {' / '.join(page['genre']) or 'no genre'}, updated {page['updated']}")
    print(f"{short(page['playing'])} playing, {short(page['visits'])} visits, {'no votes' if likes is None else f'{likes}% like it'}")
    print(f"Saved: page.json, {page['icon'] or 'no icon'}, {len(page['thumbnails'])} thumbnails")
    if (folder / "others").exists():
        shutil.move(folder / "others", folder / f"others-before-{len(list(folder.glob('others-before-*'))) + 1}")
    for number, link in enumerate(links[1:], 1):
        other = fetch(link, folder / "others" / str(number), first_only=True)
        print(f"Next to it: {other['name']}")
    for note in page["notes"]:
        print("note", note)


def start(folder, options):
    from common import Problem, write_json
    for path in (options.text, options.icon, *(options.picture or [])):
        if path and not Path(path).is_file():
            raise Problem(f"There is no file {path}")
    keep_old(folder)
    folder.mkdir(parents=True, exist_ok=True)
    icon, pictures = None, []
    if options.icon:
        icon = "icon" + Path(options.icon).suffix.lower()
        shutil.copy(options.icon, folder / icon)
    for number, path in enumerate(options.picture or [], 1):
        pictures.append(f"thumbnail-{number}{Path(path).suffix.lower()}")
        shutil.copy(path, folder / pictures[-1])
    write_json(folder / "page.json", {
        "source": "files", "checked": date.today().isoformat(), "name": options.name,
        "description": Path(options.text).read_text("utf-8-sig") if options.text else "", "icon": icon, "thumbnails": pictures, "notes": []})
    print(f"Saved page.json with {len(pictures)} thumbnails")


def look(folder, today):
    from common import pictures_of, read_json, write_json
    from measure import measure
    from sheet import sheet
    page = read_json(folder / "page.json")
    found = measure(page, folder, today)
    write_json(folder / "checks.json", found)
    print(f"NAME\n{page['name']}\n\nDESCRIPTION\n{page['description'] or '(empty)'}\n")
    for part in ("passes", "badges"):
        if page.get(part):
            print(part.upper(), "; ".join(f"{item['name']}: {' '.join(item['text'].split()) or '(empty)'}" for item in page[part][:25]), "\n")
    for status in ("fix", "look", "ok"):
        for item in found:
            if item["status"] == status:
                print(f"{status.upper():5}{item['part']}: {item['text']}")
    for note in page["notes"]:
        print("note", note)
    if pictures_of(page):
        print("\nOpen", sheet(folder, page, rivals_of(folder)))


def report(folder):
    from common import read_json
    from report import write
    from review import faults, left_out
    page, review, rivals = read_json(folder / "page.json"), read_json(folder / "review.json"), rivals_of(folder)
    checks = read_json(folder / "checks.json")
    found = faults(page, review, [other for _, other in rivals])
    for text in found:
        print("FIX:", text)
    if found:
        print("Repair review.json and run this step again. There is no report yet.")
        return 1
    for code in left_out(page, review):
        print(f"note the new description leaves out the code {code}. Tell the user")
    for path in write(folder, page, checks, review, rivals):
        print("Saved", path)
    return 0


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("step", choices=("get", "start", "look", "report"))
    parser.add_argument("folder", type=Path)
    parser.add_argument("links", nargs="*")
    parser.add_argument("--name")
    parser.add_argument("--text")
    parser.add_argument("--icon")
    parser.add_argument("--picture", action="append")
    parser.add_argument("--today", type=date.fromisoformat, default=date.today(), help=argparse.SUPPRESS)
    options = parser.parse_args()
    try:
        import PIL  # noqa: F401
    except ImportError:
        print("FIX: pip install pillow")
        return 2
    from common import Problem
    folder = options.folder.resolve()
    try:
        if options.step == "get":
            if not options.links:
                raise Problem("get needs the link of the game page")
            get(folder, options.links)
        elif options.step == "start":
            if not options.name:
                raise Problem("start needs --name")
            start(folder, options)
        elif options.step == "look":
            look(folder, options.today)
        else:
            return report(folder)
    except Problem as fault:
        print("FIX:", fault)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
