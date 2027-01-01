"""The checks that a script can do alone: lengths, old news, repeated words, picture sizes, near copies."""
import re
from collections import Counter
from datetime import date

from PIL import Image, ImageStat

from common import EMOJI, HOOK, ICON, MOST_PICTURES, NAME_MOST, SCALE, TEXT_MOST, Problem, core, emojis, pictures_of, short

CUT, SEEN = 20, 6  # A narrow tile shows about 20 characters; 6 of them should be the real name. Rules of thumb of this skill, not of Roblox.
MONEY = re.compile(r"\b(free\s+)?robux\b|\bgift\s?cards?\b|\bfree\s+(ugc|limiteds?)\b|\bgiveaways?\b", re.I)
NEWS_FIRST = re.compile(r"^\W*(\[?\s*(new\s+)?(update|upd)\b|codes?\b|use\s+codes?\b|(please\s+)?(like|favou?rite|join\s+(the|our|my)\s+(group|community))\b|thanks?\b|credits?\b|made\s+by\b|created\s+by\b|note\b|season\s+\d)", re.I)
DEFAULT = re.compile(r"this is your very first roblox creation|check it out, then make it your own", re.I)
CONTROL = re.compile(r"\bWASD\b|\b(press|hold|tap|click)\s+[\[(\"']?[A-Z0-9][\])\"']?\b|[\[(](?:[A-Z]|Shift|Ctrl|Space|Tab|LMB|RMB|M1|M2)[\])]|^\s*[\W_]*(?:[A-Z]|Shift|Ctrl|Space|LMB|RMB|M1|M2)\s*[-:=]\s*\w+", re.M)
HASHTAG = re.compile(r"(?<![\w&])#[A-Za-z]\w+|^\s*tags?\s*:", re.M | re.I)
GOAL = re.compile(r"(\d[\d,]*(?:\.\d+)?)\s?([kKmMbB])?\+?\s*(likes?|\U0001F44D|favou?rites?|\u2B50|visits?|plays)|(likes?|favou?rites?|visits?)\s*(?:goal)?\s*[:=]\s*(\d[\d,]*(?:\.\d+)?)\s?([kKmMbB])?", re.I)
AIM = re.compile(r"\b(at|when|if|goals?|next|hit|hits|reach|for)\b|=|\u2192|\u27a1", re.I)
DONE = re.compile(r"\bthank|\b(passed|reached|celebrat\w*)\b", re.I)
# First and last day (month, day) on which a word of the season is not old news.
SEASONS = {"christmas": ((11, 15), (1, 7)), "xmas": ((11, 15), (1, 7)), "halloween": ((9, 25), (11, 7)), "easter": ((3, 1), (5, 5)),
           "valentine": ((1, 25), (2, 20)), "thanksgiving": ((11, 1), (12, 2)), "new year": ((12, 15), (1, 20)), "black friday": ((11, 10), (12, 5))}
SMALL = {"this", "that", "with", "your", "from", "have", "will", "they", "them", "then", "than", "when", "what", "more", "into", "over", "also",
         "each", "every", "other", "game", "play", "roblox", "only", "some", "just", "like", "update", "code", "codes", "free"}


def line(part, status, text, rule=None):
    return {"part": part, "status": status, "text": text, "rule": rule}


def in_season(span, today):
    first, last, now = span[0], span[1], (today.month, today.day)
    return first <= now <= last if first <= last else now >= first or now <= last


def old_news(text, where, today):
    found = [word for word, span in SEASONS.items() if re.search(rf"\b{word}(?:'?s)?\b", text, re.I) and not in_season(span, today)]
    years = sorted({int(year) for year in re.findall(r"\b(20[12]\d)\b", text) if int(year) < today.year - (today.month == 1)})
    if found:
        yield line(where, "fix" if where == "name" else "look", f"The {where} still talks about {' and '.join(word.title() for word in found)}. That is over.")
    if years:
        yield line(where, "look", f"The {where} names an old year: {', '.join(map(str, years))}.")


def hidden(name):
    """True when a narrow tile shows the [tags] and almost nothing of the real name."""
    words = core(name).split()
    return len(name) > CUT and bool(words) and name.find(words[0]) > CUT - SEEN


def name_checks(page, today):
    name = page["name"]
    emoji = emojis(name)
    if len(name) > NAME_MOST:
        yield line("name", "fix", f"The name has {len(name)} characters. Keep it at {NAME_MOST} or fewer, because long names are cut.")
    else:
        yield line("name", "ok", f"The name has {len(name)} characters.")
    seen = name[:CUT]
    if hidden(name):
        yield line("name", "look", f"On a narrow tile the name can be cut to \u201c{seen}\u2026\u201d, so the real name is not seen. Big games do this too, but players know them already.")
    elif len(name) > CUT:
        yield line("name", "ok", f"The real name comes first: a narrow tile still shows \u201c{seen}\u2026\u201d.")
    if emoji > 2:
        yield line("name", "fix", f"The name has {emoji} emoji. Roblox says that one or two do no harm.", "names")
    if re.search(r"[A-Za-z]" + EMOJI.pattern + r"\ufe0f?[A-Za-z]", name):
        yield line("name", "fix", "An emoji stands inside a word, so the search may not find the name.", "names")
    repeated = [word for word, times in Counter(re.findall(r"[a-z]{3,}", name.lower())).items() if times > 2]
    if repeated:
        yield line("name", "fix", f"The name repeats \u201c{repeated[0]}\u201d. Roblox may show a game less for that.", "names")
    if MONEY.search(name):
        yield line("name", "fix", f"The name leads with \u201c{MONEY.search(name)[0]}\u201d. Roblox gives less exposure to names that promise a reward of money.", "discovery")
    yield from old_news(name, "name", today)


def goal_checks(page):
    have = {"like": page.get("up") or 0, "fav": page.get("favorites") or 0, "vis": page.get("visits") or 0}
    for text in page["description"].splitlines():
        if not AIM.search(text) or DONE.search(text):
            continue
        for match in GOAL.finditer(text):
            number, scale, word = (match[1], match[2], match[3]) if match[1] else (match[5], match[6], match[4])
            goal = float(number.replace(",", "")) * SCALE.get((scale or "").lower(), 1)
            kind = {"\U0001F44D": "like", "\u2B50": "fav", "play": "vis"}.get(word[:4].lower() if word[0].isascii() else word, word[:3].lower())
            kind = "like" if kind in ("lik", "like") else kind
            if have.get(kind) and goal >= 10 and have[kind] >= goal:
                yield line("description", "fix", f"The goal of {short(round(goal))} {word} is already passed: the game has {short(have[kind])}.")


def text_checks(page, today):
    text = page["description"].strip()
    if not text or DEFAULT.search(text):
        yield line("description", "fix", "There is no description of your own yet.", "names")
        return
    if len(text) > TEXT_MOST:
        yield line("description", "fix", f"The description has {len(text)} characters; {TEXT_MOST} fit.", "text")
    elif len(text) < HOOK:
        yield line("description", "fix" if len(text) < 50 else "look", f"The description has only {len(text)} characters. {TEXT_MOST} fit.", "text")
    else:
        yield line("description", "ok", f"The description has {len(text)} of {TEXT_MOST} characters.", "text")
    first = next(part for part in text.splitlines() if part.strip())
    bare = EMOJI.sub("", first).replace("\ufe0f", "")
    if NEWS_FIRST.search(bare) or GOAL.search(first) and AIM.search(first):
        yield line("description", "fix", f"The app shows the first {HOOK} characters before people tap. Yours open with \u201c{first.strip()[:60]}\u201d, not with the game.", "text")
    tags = HASHTAG.findall(text)
    if len(tags) > 1 or tags and not tags[0].startswith("#"):
        yield line("description", "fix", "The description has tags or hashtags. Roblox does not use them, and they take space.", "text")
    if len(CONTROL.findall(text)) >= 3:
        yield line("description", "fix", "The description lists the controls. Roblox advises to teach them in the game.", "text")
    words = re.findall(r"[a-z']{4,}", text.lower())
    often = [(word, times) for word, times in Counter(words).most_common(5) if word not in SMALL and times >= 10]
    row = re.search(r"\b([^\W\d_]{3,})(?:\W+\1\b){2,}", text, re.I)
    if row:
        yield line("description", "fix", f"The description repeats \u201c{row[1]}\u201d several times in a row. Roblox may show a game less for that.", "names")
    elif often:
        yield line("description", "look", f"\u201c{often[0][0]}\u201d stands {often[0][1]} times in the description.", "names")
    if MONEY.search(text):
        yield line("description", "look", f"The description promises \u201c{MONEY.search(text)[0]}\u201d. Roblox gives less exposure to pages that lead with a reward of money.", "discovery")
    yield from goal_checks(page)
    yield from old_news(text, "description", today)


def mark(image):
    """A 64 bit picture of light and dark, to find near copies."""
    cells = image.convert("L").resize((9, 8), Image.LANCZOS).tobytes()
    return [cells[row * 9 + column] > cells[row * 9 + column + 1] for row in range(8) for column in range(8)]


def opened(folder, name):
    try:
        with Image.open(folder / name) as image:
            image.load()
            return image.convert("RGB")
    except FileNotFoundError:
        raise Problem(f"The picture {name} is missing in {folder}") from None
    except OSError:
        raise Problem(f"The picture {name} cannot be opened") from None


def picture_checks(page, folder):
    own = page.get("source") != "roblox"
    if own and not pictures_of(page):
        return
    if not page.get("icon"):
        yield line("icon", "fix", "No icon can be seen.", "icons")
    else:
        icon = opened(folder, page["icon"])
        if icon.width != icon.height:
            yield line("icon", "fix", f"The icon is {icon.width}x{icon.height}. It must be square.", "icons")
        elif icon.width < ICON:
            yield line("icon", "fix", f"The icon is only {icon.width} pixels wide. Use {ICON}x{ICON}.", "icons")
        else:
            yield line("icon", "ok", f"The icon is square and {icon.width} pixels wide.", "icons")
        edge = Image.new("L", icon.size, 255)
        edge.paste(0, (icon.width // 16, icon.height // 16, icon.width - icon.width // 16, icon.height - icon.height // 16))
        light = ImageStat.Stat(icon.convert("L"), edge).mean[0]
        if light < 32:
            yield line("icon", "look", "The edge of the icon is almost black, so it melts into the dark theme of the app.")
        whole = ImageStat.Stat(icon.convert("L"))
        if whole.mean[0] < 45 or whole.stddev[0] < 25:
            yield line("icon", "look", "The icon is very dark or has little contrast.", "icons")
    names = page.get("thumbnails") or []
    if not names:
        yield line("thumbnails", "fix", "No thumbnail of your own can be seen. Without one, Roblox does not recommend the game on Home.", "discovery")
    elif len(names) == 1:
        yield line("thumbnails", "fix", "Only one thumbnail can be seen. With two or more, Roblox can show each player the one that works best.", "thumbnails")
    elif len(names) > MOST_PICTURES:
        yield line("thumbnails", "fix", f"There are {len(names)} thumbnails; {MOST_PICTURES} fit.", "thumbnails")
    else:
        yield line("thumbnails", "ok", f"There are {len(names)} thumbnails.", "thumbnails")
    marks = []
    for name in names:
        image = opened(folder, name)
        if own and abs(image.width / image.height - 16 / 9) > 0.03:
            yield line("thumbnails", "fix", f"{name} is {image.width}x{image.height}. Roblox stretches it to 16:9.", "thumbnails")
        elif own and image.width < 1920:
            yield line("thumbnails", "look", f"{name} is {image.width}x{image.height}. Roblox advises 1920x1080.", "thumbnails")
        whole = ImageStat.Stat(image.convert("L"))
        if whole.mean[0] < 40 or whole.stddev[0] < 22:
            yield line("thumbnails", "look", f"{name} is very dark or has little contrast.")
        now = mark(image)
        same = next((other for other, old in marks if sum(a != b for a, b in zip(now, old)) <= 6), None)
        if same:
            yield line("thumbnails", "fix", f"{name} is almost the same picture as {same}. A test between them tells you nothing.")
        marks.append((name, now))
    if page.get("videos") == 0:
        yield line("thumbnails", "look", "There is no gameplay video. Roblox takes three uploads a month for free and shows an approved one first.", "thumbnails")


def extra_checks(page, today):
    for part in ("passes", "badges"):
        items = page.get(part) or []
        empty = [item["name"] for item in items if not item["text"].strip()]
        if empty:
            yield line(part, "fix", f"Without a description: {len(empty)} of {len(items)} {part}, for example \u201c{empty[0]}\u201d.")
        elif items:
            yield line(part, "ok", f"Every one of the {part} has a description: {len(items)}.")
    if page.get("updated"):
        days = (today - date.fromisoformat(page["updated"])).days
        if days > 90:
            yield line("description", "look", f"The last update was {days} days ago. Take \u201cnew\u201d and \u201cupdate\u201d off the page, or update the game.")


def measure(page, folder, today):
    found = [*name_checks(page, today), *text_checks(page, today), *picture_checks(page, folder), *extra_checks(page, today)]
    return found
