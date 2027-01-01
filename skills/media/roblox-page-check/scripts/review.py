"""Check review.json: what the agent saw and wrote, against the page and the limits of Roblox."""
import re

from common import EMOJI, HOOK, NAME_MOST, TEXT_MOST, core, emojis, numbers, pictures_of
from measure import CONTROL, GOAL, HASHTAG, MONEY, NEWS_FIRST, hidden

STATUS = ("ok", "fix", "unsure")
LOOKS = {
    "icon_small": "Is the icon clear at 75 pixels?",
    "icon_tells": "Does the icon show what the game is?",
    "words": "Can you read the words in the pictures at phone size?",
    "bottom": "Is the bottom of each thumbnail free of text? The player count can cover it.",
    "different": "Does each thumbnail give another reason to click?",
    "ages": "Are the pictures fit for a broad audience?",
}
READS = {
    "says_what": "Do the first two sentences say what you do in the game?",
    "true": "Do the name, the text and the pictures promise the same game?",
}
PARTS = ("icon", "name", "description", "thumbnails", "passes", "badges", "video")
BOAST = re.compile(r"#\s?1\b|\bnumber one\b|\bbest\b[^.!?\n]{0,40}\bon roblox\b|\bmost (popular|played)\b", re.I)
PROMISE = re.compile(r"\bguarantee|\bgo(es)? viral\b|\b(will|to) (double|triple|boost|increase|get (you )?more) (your )?(plays|players|visits|clicks|robux)", re.I)
CODE = re.compile(r"\b(?i:codes?)\b\W{0,3}([A-Z0-9][A-Z0-9_!]{3,})\b")


def known(page, review):
    """Every number that the user or the page has given."""
    parts = [page["name"], page["description"], str(page.get("max_players") or ""), *map(str, review.get("from_user") or [])]
    parts += [item["name"] + " " + item["text"] for part in ("passes", "badges") for item in page.get(part) or []]
    return numbers("\n".join(parts))


def new_text_faults(label, text, page, review):
    strange = sorted(numbers(text) - known(page, review))
    if strange:
        yield f"{label}: the number {strange[0]:g} is not on the page and not in from_user. Take it out or ask the user"
    said = " ".join(map(str, review.get("from_user") or []))
    if BOAST.search(text) and not BOAST.search(said):
        yield f"{label}: nobody can prove \u201c{BOAST.search(text)[0]}\u201d. Say what the game has in place of that"
    if MONEY.search(text) and not MONEY.search(said):
        yield f"{label}: \u201c{MONEY.search(text)[0]}\u201d promises a reward of money. Roblox gives such pages less exposure"


def name_faults(page, review, rivals):
    names = review.get("names") or []
    for number, item in enumerate(names, 1):
        text, label = str(item.get("text") or "").strip(), f"name {number}"
        if not text or not item.get("why"):
            yield f"{label}: needs text and why"
            continue
        if len(text) > NAME_MOST:
            yield f"{label}: {len(text)} characters; keep it at {NAME_MOST} or fewer"
        if emojis(text) > 2:
            yield f"{label}: more than two emoji"
        if hidden(text):
            yield f"{label}: the real name starts too late; put the tag after it"
        if core(text).lower() in {core(rival["name"]).lower() for rival in rivals}:
            yield f"{label}: another game in this check has this name"
        yield from new_text_faults(label, text, page, review)
    if names and not review.get("rename") and core(page["name"]).lower() not in str(names[0].get("text", "")).lower():
        yield (f"name 1: keep \u201c{core(page['name'])}\u201d in the first name, because players search for it. "
               "Only when the user asked for another name, write \"rename\": true")


def description_faults(page, review):
    text = str(review.get("description") or "").strip()
    if not text:
        yield "description: write the new text, or \"keep\" when the old one is good"
        return
    if text == "keep":
        return
    if len(text) > TEXT_MOST:
        yield f"description: {len(text)} characters; {TEXT_MOST} fit"
    first = text.splitlines()[0]
    if len(first) > HOOK:
        yield f"description: the first line has {len(first)} characters; people see {HOOK} before they tap"
    if NEWS_FIRST.search(EMOJI.sub("", first)) or GOAL.search(first):
        yield "description: start with the game, not with news, codes or likes"
    if HASHTAG.search(text):
        yield "description: no tags or hashtags"
    if len(CONTROL.findall(text)) >= 3:
        yield "description: no list of controls"
    yield from new_text_faults("description", text, page, review)
    old = set(CODE.findall(page["description"])) | set(CODE.findall(" ".join(map(str, review.get("from_user") or []))))
    for code in sorted(set(CODE.findall(text)) - old):
        yield f"description: the code {code} is not on the page and not in from_user"


def judged_faults(wanted, given):
    for key, question in wanted.items():
        item = given.get(key) or {}
        if item.get("status") not in STATUS or not item.get("why"):
            yield f"judged.{key}: needs status ({', '.join(STATUS)}) and why. {question}"


def faults(page, review, rivals=()):
    """Everything to repair before the report, as plain lines."""
    files, found = pictures_of(page), []
    text_only = review.get("mode") == "text" or not files
    if len(str(review.get("summary") or "")) < 30:
        found.append("summary: say in one or two sentences what a new player understands in three seconds")
    found += judged_faults(READS if text_only else {**LOOKS, **READS}, review.get("judged") or {})
    if not text_only:
        seen = {item.get("file"): item for item in review.get("pictures") or []}
        for name in files:
            item = seen.get(name) or {}
            if item.get("status") not in STATUS or not item.get("shows") or not item.get("why"):
                found.append(f"pictures: {name} needs shows, status and why. Open the picture first")
        found += [f"pictures: {name} is not on this page" for name in seen if name not in files]
        plan = review.get("next_pictures") or []
        for number, item in enumerate(plan, 1):
            if not item.get("shows") or not item.get("reason"):
                found.append(f"next_pictures {number}: needs shows and reason")
            if len(str(item.get("words") or "").split()) > 4:
                found.append(f"next_pictures {number}: at most four words in a picture")
            found += new_text_faults(f"next_pictures {number}", str(item.get("words") or ""), page, review)
    fixes = review.get("fixes")
    if not isinstance(fixes, list) or len(fixes) > 6:
        found.append("fixes: give a list with at most six, the most important first. Nothing to fix? Write []")
    for number, item in enumerate(fixes if isinstance(fixes, list) else [], 1):
        if item.get("where") not in PARTS or not item.get("do") or not item.get("why"):
            found.append(f"fixes {number}: needs where ({', '.join(PARTS)}), do and why")
    found += name_faults(page, review, rivals)
    found += description_faults(page, review)
    said = PROMISE.search(str({key: value for key, value in review.items() if key != "from_user"}))
    if said:
        found.append(f"\u201c{said[0]}\u201d: nobody can promise more players. Say what gets clearer")
    return found


def left_out(page, review):
    """Codes that stood in the old text and are not in the new one."""
    text = str(review.get("description") or "")
    return [] if text in ("", "keep") else sorted(set(CODE.findall(page["description"])) - set(CODE.findall(text)))
