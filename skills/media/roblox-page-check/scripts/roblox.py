"""Read the public page of a game from Roblox, without an account. Only these addresses are called."""
import json
import re
import time
import urllib.error
import urllib.request
from datetime import date
from urllib.parse import urlsplit

from common import Problem, write_json

GAMES, PICTURES, APIS = "https://games.roblox.com/v1/games", "https://thumbnails.roblox.com/v1", "https://apis.roblox.com"
AGENT = {"User-Agent": "Mozilla/5.0 (compatible; roblox-page-check/1.0)"}
OFFLINE = "Ask the user for the pictures and the text, and use: page.py start"
MOST_BYTES = 12_000_000


def read(url, kind="json"):
    fault = ""
    for wait in (0, 2, 6):
        time.sleep(wait)
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=25) as answer:
                body = answer.read(MOST_BYTES + 1)
            if len(body) > MOST_BYTES:
                raise Problem(f"The answer of {urlsplit(url).netloc} is too big")
            return json.loads(body) if kind == "json" else body
        except urllib.error.HTTPError as error:
            fault = f"{urlsplit(url).netloc} answered {error.code}"
            if error.code not in (429, 500, 502, 503, 504):
                break
        except (urllib.error.URLError, TimeoutError, ConnectionError) as error:
            fault = f"{urlsplit(url).netloc} did not answer: {getattr(error, 'reason', error)}"
        except json.JSONDecodeError:
            fault = f"{urlsplit(url).netloc} gave something that is not JSON"
    raise Problem(f"{fault}. {OFFLINE}")


def place_of(link):
    """The place number in a game link, or the number itself."""
    text = link.strip()
    if text.isdigit():
        return int(text)
    parts = urlsplit(text if "//" in text else "https://" + text)
    if not (parts.hostname or "").endswith("roblox.com"):
        raise Problem(f"{link} is not a roblox.com link")
    found = re.search(r"/games/(\d+)", parts.path) or re.search(r"(?:^|&)placeId=(\d+)", parts.query, re.I)
    if not found:
        raise Problem("This link has no game number. Ask for the address of the game page: https://www.roblox.com/games/NUMBER/Name")
    return int(found[1])


def picture(url, path):
    parts = urlsplit(url)
    if parts.scheme != "https" or not (parts.hostname or "").endswith(".rbxcdn.com"):
        raise Problem(f"Roblox gave a picture address that is not its own: {parts.hostname}")
    path.write_bytes(read(url, "bytes"))


def listed(url, key, notes, what):
    """One optional list. A page without it is still worth a check."""
    try:
        return read(url).get(key) or []
    except Problem as fault:
        notes.append(f"The {what} could not be read ({str(fault).split('.')[0]})")
        return []


def fetch(link, folder, first_only=False):
    """Save page.json, icon.png and thumbnail-N.png in the folder. Gives the page."""
    place = place_of(link)
    universe = read(f"{APIS}/universes/v1/places/{place}/universe").get("universeId")
    found = read(f"{GAMES}?universeIds={universe}").get("data") if universe else None
    if not found:
        raise Problem(f"Roblox shows no public game with the number {place}. Is the game private? {OFFLINE}")
    game, notes = found[0], []
    folder.mkdir(parents=True, exist_ok=True)
    page = {
        "source": "roblox", "link": f"https://www.roblox.com/games/{game['rootPlaceId']}", "checked": date.today().isoformat(),
        "name": game["name"], "description": game.get("description") or "", "creator": (game.get("creator") or {}).get("name", ""),
        "genre": [part for part in (game.get("genre_l1"), game.get("genre_l2")) if part], "max_players": game.get("maxPlayers"),
        "playing": game.get("playing") or 0, "visits": game.get("visits") or 0, "favorites": game.get("favoritedCount") or 0,
        "created": (game.get("created") or "")[:10], "updated": (game.get("updated") or "")[:10], "notes": notes}
    votes = listed(f"{GAMES}/votes?universeIds={universe}", "data", notes, "votes")
    page["up"], page["down"] = (votes[0]["upVotes"], votes[0]["downVotes"]) if votes else (0, 0)
    icons = read(f"{PICTURES}/games/icons?universeIds={universe}&size=512x512&format=Png").get("data") or []
    page["icon"] = None
    if icons and icons[0].get("state") == "Completed":
        picture(icons[0]["imageUrl"], folder / "icon.png")
        page["icon"] = "icon.png"
    elif icons:
        notes.append(f"The icon is not shown by Roblox: {icons[0].get('state')}")
    count = 1 if first_only else 10
    sets = read(f"{PICTURES}/games/multiget/thumbnails?universeIds={universe}&countPerUniverse={count}&defaults=false&size=768x432&format=Png").get("data") or []
    page["thumbnails"], seen = [], set()
    for number, item in enumerate((sets[0].get("thumbnails") or []) if sets else [], 1):
        if item.get("state") != "Completed":
            notes.append(f"Thumbnail {number} is not shown by Roblox: {item.get('state')}")
        elif item["targetId"] not in seen:
            seen.add(item["targetId"])
            name = f"thumbnail-{len(page['thumbnails']) + 1}.png"
            picture(item["imageUrl"], folder / name)
            page["thumbnails"].append(name)
    if not first_only:
        media = listed(f"https://games.roblox.com/v2/games/{universe}/media", "data", notes, "list of videos")
        page["videos"] = sum("video" in str(item.get("assetType", "")).lower() for item in media)
        passes = listed(f"{APIS}/game-passes/v1/universes/{universe}/game-passes?passView=Full&pageSize=50", "gamePasses", notes, "passes")
        page["passes"] = [{"name": item.get("displayName") or item.get("name") or "", "text": item.get("displayDescription") or "",
                           "price": item.get("price")} for item in passes if item.get("isForSale")]
        badges = listed(f"https://badges.roblox.com/v1/universes/{universe}/badges?limit=50", "data", notes, "badges")
        page["badges"] = [{"name": item.get("name") or "", "text": item.get("description") or ""} for item in badges if item.get("enabled")]
    write_json(folder / "page.json", page)
    return page
