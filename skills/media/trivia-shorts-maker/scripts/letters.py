"""Find a font that has every letter of the quiz, and break lines so that they look even."""
import unicodedata
from functools import lru_cache
from pathlib import Path

from PIL import ImageFont

from common import Problem

# (heavy file, bold file)
FONTS = [("seguibl.ttf", "segoeuib.ttf"), ("Arial Black.ttf", "Arial Bold.ttf"), ("ariblk.ttf", "arialbd.ttf"),
         ("NotoSans-Black.ttf", "NotoSans-Bold.ttf"), ("NotoSans-Bold.ttf", "NotoSans-Bold.ttf"), ("DejaVuSans-Bold.ttf", "DejaVuSans-Bold.ttf"),
         ("LiberationSans-Bold.ttf", "LiberationSans-Bold.ttf"), ("YuGothB.ttc", "YuGothB.ttc"), ("msyhbd.ttc", "msyhbd.ttc"),
         ("malgunbd.ttf", "malgunbd.ttf"), ("Hiragino Sans GB.ttc", "Hiragino Sans GB.ttc"), ("AppleSDGothicNeo.ttc", "AppleSDGothicNeo.ttc"),
         ("NotoSansCJK-Bold.ttc", "NotoSansCJK-Bold.ttc")]
FOLDERS = ["C:/Windows/Fonts", "/System/Library/Fonts", "/Library/Fonts", "/usr/share/fonts", "/usr/local/share/fonts",
           str(Path.home() / ".fonts"), str(Path.home() / ".local/share/fonts")]
# These scripts join or reorder their letters, which Pillow does only with an extra library.
JOINED = ("ARABIC", "HEBREW", "DEVANAGARI", "BENGALI", "THAI", "TAMIL", "TELUGU", "KANNADA", "MALAYALAM", "GUJARATI", "GURMUKHI", "SINHALA",
          "KHMER", "LAO", "MYANMAR", "TIBETAN", "SYRIAC", "THAANA")


@lru_cache(maxsize=1)
def installed():
    have = {}
    for folder in map(Path, FOLDERS):
        if folder.is_dir():
            for path in sorted(folder.rglob("*.tt[fc]")):
                have.setdefault(path.name, path)
    return have


@lru_cache(maxsize=256)
def load(path, size):
    return ImageFont.truetype(str(path), size)


def missing(path, letters):
    """The letters that this font draws as an empty box."""
    face = load(path, 40)
    box = bytes(face.getmask("\U0010fffe")), face.getbbox("\U0010fffe")
    return [letter for letter in letters if (bytes(face.getmask(letter)), face.getbbox(letter)) == box]


class Letters:
    """The heavy and the bold font for one quiz."""

    def __init__(self, text):
        letters = sorted({letter for letter in unicodedata.normalize("NFC", text) if not letter.isspace()})
        for letter in letters:
            if unicodedata.name(letter, "").startswith(JOINED):
                raise Problem(f"the letter {letter} belongs to a script that these fonts cannot join. Write the quiz in another script")
        best = None
        for heavy, bold in FONTS:
            if heavy in installed() and bold in installed():
                paths = installed()[heavy], installed()[bold]
                lost = sorted(set(missing(paths[0], letters)) | set(missing(paths[1], letters)))
                if best is None or len(lost) < len(best[1]):
                    best = paths, lost
                if not lost:
                    break
        if best is None:
            raise Problem("no known bold font is installed. Install Noto Sans or DejaVu Sans")
        if best[1]:
            raise Problem(f"no installed font can draw {' '.join(best[1][:12])}. Take these signs out (emoji do not work in the video)")
        self.paths = best[0]

    def heavy(self, size):
        return load(self.paths[0], round(size))

    def bold(self, size):
        return load(self.paths[1], round(size))


def pieces(text):
    """Words, and single signs for languages that write without spaces."""
    parts = []
    for word in text.split():
        start = True
        run = ""
        for letter in word:
            if unicodedata.east_asian_width(letter) in "WF" and not unicodedata.name(letter, "").startswith("HANGUL"):
                if run:
                    parts.append((run, start))
                    run, start = "", False
                if parts and unicodedata.category(letter).startswith("P"):
                    parts[-1] = parts[-1][0] + letter, parts[-1][1]
                else:
                    parts.append((letter, start))
                start = False
            else:
                run += letter
        if run:
            parts.append((run, start))
    return parts


def greedy(parts, face, width):
    lines, line = [], ""
    for part, spaced in parts:
        trial = line + (" " if spaced and line else "") + part
        if line and face.getlength(trial) > width:
            lines.append(line)
            line = part
        else:
            line = trial
        if face.getlength(line) > width:
            return None
    return [*lines, line]


def wrap(text, face, width):
    """Lines of nearly the same length, as few as possible. None when one word is wider than the box."""
    parts = pieces(text)
    lines = greedy(parts, face, width)
    if not lines or len(lines) == 1:
        return lines
    low, high = 0, width
    while high - low > 4:
        middle = (low + high) // 2
        trial = greedy(parts, face, middle)
        if trial and len(trial) == len(lines):
            high = middle
        else:
            low = middle
    return greedy(parts, face, high)
