"""Small things that every script needs."""
import json
import re

ICON, MOST_PICTURES, NAME_MOST, TEXT_MOST, HOOK = 512, 10, 50, 1000, 160  # NAME_MOST is advice of this skill: Roblox names no limit in its documentation.
DOCS = "https://create.roblox.com/docs/"
RULES = {
    "names": ("Roblox: name and description", DOCS + "production/publishing/publish-games-and-places"),
    "text": ("Roblox: game descriptions", DOCS + "production/publishing/descriptions"),
    "icons": ("Roblox: icons", DOCS + "production/publishing/experience-icons"),
    "thumbnails": ("Roblox: thumbnails", DOCS + "production/publishing/thumbnails"),
    "discovery": ("Roblox: discovery", DOCS + "discovery"),
}
EMOJI = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF\u231A-\u23FF]")
TAG = re.compile(r"[\[(\u3010{][^\])\u3011}]*[\])\u3011}]")
SCALE = {"k": 1_000, "m": 1_000_000, "b": 1_000_000_000}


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


def emojis(text):
    """How many emoji a text has. A flag is made of two characters and counts as one."""
    return len(EMOJI.findall(re.sub("[\U0001F1E6-\U0001F1FF]{2}", "\U0001F3F3", text)))


def core(name):
    """The name without [tags] and emoji: what players type into the search."""
    bare = EMOJI.sub("", TAG.sub(" ", name)).replace("\ufe0f", "").replace("\u200d", "")
    return re.sub(r"\s+", " ", bare).strip(" -|!:~*.") or name.strip()


def numbers(text):
    """Every number in a text as a plain value, so that 1,000 and 1K are the same."""
    found = set()
    for match in re.finditer(r"(\d[\d,]*(?:\.\d+)?)\s?([kKmMbB](?![a-zA-Z]))?", text):
        value = float(match[1].replace(",", "")) * SCALE.get((match[2] or "").lower(), 1)
        found.add(round(value, 3))
    return found


def pictures_of(page):
    """The picture files of a page, the icon first."""
    return [name for name in (page.get("icon"), *(page.get("thumbnails") or [])) if name]


def short(value):
    for size, letter in ((1_000_000_000, "B"), (1_000_000, "M"), (1_000, "K")):
        if value >= size:
            return f"{value / size:.1f}".rstrip("0").rstrip(".") + letter
    return str(value)


def liked(page):
    """The share of thumbs up in percent, or None when nobody has voted."""
    votes = (page.get("up") or 0) + (page.get("down") or 0)
    return round(100 * page["up"] / votes) if votes else None
