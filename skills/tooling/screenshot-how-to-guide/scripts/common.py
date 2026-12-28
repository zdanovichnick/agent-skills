"""Small things that every script needs."""
import json
from pathlib import Path

FONTS = [("segoeui.ttf", "segoeuib.ttf"), ("Arial.ttf", "Arial Bold.ttf"), ("arial.ttf", "arialbd.ttf"),
         ("DejaVuSans.ttf", "DejaVuSans-Bold.ttf"), ("NotoSans-Regular.ttf", "NotoSans-Bold.ttf"),
         ("LiberationSans-Regular.ttf", "LiberationSans-Bold.ttf")]
FOLDERS = ["C:/Windows/Fonts", "/System/Library/Fonts/Supplemental", "/Library/Fonts", "/usr/share/fonts", "/usr/local/share/fonts",
           str(Path.home() / ".fonts"), str(Path.home() / ".local/share/fonts")]


class Problem(Exception):
    """A fault that the user or the agent can repair. The text says how."""


def read_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        raise Problem(f"{path.name} is missing in {path.parent}") from None
    except json.JSONDecodeError as fault:
        raise Problem(f"{path.name} is not valid JSON: line {fault.lineno}, {fault.msg}") from None


def write_json(path, value):
    path.write_text(json.dumps(value, indent=1, ensure_ascii=False), encoding="utf-8")


def font_files():
    """The regular and the bold file of the first known font on this computer, or (None, None)."""
    have = {}
    for folder in map(Path, FOLDERS):
        if folder.is_dir():
            for path in folder.rglob("*.ttf"):
                have.setdefault(path.name, path)
    for regular, bold in FONTS:
        if regular in have and bold in have:
            return have[regular], have[bold]
    return None, None
