"""Write report.html, one file with everything in it, and new-text.txt to copy from."""
import base64
import html
import io

from PIL import Image

from common import HOOK, RULES, TEXT_MOST, core, liked, pictures_of, read_json, short
from measure import opened
from review import LOOKS, READS

WORDS = {"fix": "Fix", "look": "Look at it", "unsure": "Not sure", "ok": "Fine"}
ORDER, DOT = ("fix", "look", "unsure", "ok"), " \u00b7 "
STYLE = """
:root{--ink:#14161c;--soft:#5b6270;--line:#dfe2e8;--page:#f3f4f7;--card:#fff;--go:#0a7d4f;--go-b:#e0f5ea;--fix:#b93a0e;--fix-b:#ffe9df;--look:#7a5a00;--look-b:#fff3cf;--blue:#2447d8}
*{box-sizing:border-box}body{margin:0;background:var(--page);color:var(--ink);font:16px/1.5 system-ui,"Segoe UI",Roboto,Arial,sans-serif}
main{max-width:1080px;margin:0 auto;padding:32px 20px 64px}h1{font-size:34px;line-height:1.15;margin:0 0 6px;overflow-wrap:anywhere}h2{font-size:22px;margin:44px 0 14px}h3{font-size:16px;margin:0 0 6px}p{margin:0 0 10px}
.top{display:flex;gap:22px;align-items:center}.top img{width:112px;height:112px;border-radius:20px;flex:none}.soft{color:var(--soft)}.small{font-size:14px}a{color:var(--blue)}
.says{font-size:20px;line-height:1.4;margin:22px 0 0;max-width:46em}.count{display:flex;gap:10px;margin-top:16px;flex-wrap:wrap}.pill{display:inline-block;border-radius:99px;padding:3px 12px;font-weight:650;font-size:14px;white-space:nowrap}
.fix{background:var(--fix-b);color:var(--fix)}.look,.unsure{background:var(--look-b);color:var(--look)}.ok{background:var(--go-b);color:var(--go)}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px 20px}.stack>*+*{margin-top:12px}.two{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:18px}
ol.do{list-style:none;margin:0;padding:0;counter-reset:n}ol.do li{counter-increment:n;display:grid;grid-template-columns:44px 1fr auto;gap:6px 12px;align-items:start}ol.do li::before{content:counter(n);font-size:30px;font-weight:800;line-height:1;color:var(--fix)}ol.do p{margin:2px 0 0}
.phone{background:#121215;color:#f4f4f6;border-radius:26px;padding:20px 16px;width:100%}.view{max-width:380px;width:100%;margin:0 auto}.phone h3{color:#a9abb6;font-size:13px;font-weight:600;margin:0 0 10px}.phone .home>img{width:100%;aspect-ratio:16/9;border-radius:12px;display:block;object-fit:fill}
.who{display:flex;gap:10px;align-items:center;margin-top:10px}.who img{width:44px;height:44px;border-radius:9px}.who b,.tile b{display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:2;overflow:hidden;font-size:15px;line-height:1.25;font-weight:600;overflow-wrap:anywhere}.who small,.tile small{color:#a9abb6;font-size:12px}
.row{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-top:20px}.tile img{width:100%;aspect-ratio:1;border-radius:12px;display:block;margin-bottom:6px}.tile b{font-size:13px}.none{background:#2b2c33;border-radius:12px;display:grid;place-items:center;color:#a9abb6;font-size:13px;aspect-ratio:16/9}.tile .none{aspect-ratio:1;margin-bottom:6px}.bar{height:10px;border-radius:5px;background:#2b2c33;margin-top:8px;width:80%}.lead{margin-top:18px;font-size:14px;line-height:1.45;overflow-wrap:anywhere}.lead i{color:#a9abb6;font-style:normal}
pre{white-space:pre-wrap;overflow-wrap:anywhere;font:inherit;margin:0}.copy{float:right;border:1px solid var(--line);background:#fff;border-radius:8px;padding:5px 12px;font:600 14px system-ui,sans-serif;cursor:pointer;margin:0 0 6px 12px}.copy:hover,.copy:focus-visible{border-color:var(--blue);color:var(--blue)}
.pics{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:16px}.pics img{width:100%;border-radius:10px;display:block;margin-bottom:10px}.pics .icon img{max-width:190px}
table{width:100%;border-collapse:collapse;background:var(--card);border:1px solid var(--line);border-radius:14px;overflow:hidden}td,th{text-align:left;padding:10px 14px;border-top:1px solid var(--line);vertical-align:top}th{border-top:0;font-size:14px;color:var(--soft)}td.num{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}.wide{overflow-x:auto}
@media(max-width:560px){.top img{width:76px;height:76px}h1{font-size:25px}ol.do li{grid-template-columns:32px 1fr}ol.do .pill{grid-column:2;justify-self:start}td,th{padding:8px 9px}.checks tr{display:block;border-top:1px solid var(--line);padding:10px 12px}.checks tr:first-child{display:none}.checks td{border:0;padding:0;display:inline-block;margin-right:8px}.checks td:last-child{display:block;margin:6px 0 0}}@media print{.copy{display:none}body{background:#fff}}
"""
COPY = "document.addEventListener('click',e=>{const b=e.target.closest('.copy');if(!b)return;const t=b.parentElement.querySelector('pre');const done=()=>{b.textContent='Copied';setTimeout(()=>b.textContent='Copy',1500)};const old=()=>{const r=document.createRange();r.selectNodeContents(t);const s=getSelection();s.removeAllRanges();s.addRange(r);document.execCommand('copy');done()};navigator.clipboard&&window.isSecureContext?navigator.clipboard.writeText(t.textContent).then(done,old):old()})"


def safe(text):
    return html.escape(str(text))


def embedded(folder, name, wide):
    image = opened(folder, name)
    image.thumbnail((wide, wide), Image.LANCZOS)
    store = io.BytesIO()
    image.save(store, "JPEG", quality=86)
    return "data:image/jpeg;base64," + base64.b64encode(store.getvalue()).decode()


def pill(status):
    return f'<span class="pill {status}">{WORDS[status]}</span>'


def numbers_line(page):
    likes = liked(page)
    parts = [] if likes is None else [f"{likes}% like it"]
    return DOT.join(parts + ([f"{short(page['playing'])} playing"] if "playing" in page else []))


def phone(title, name, text, pictures, page, others):
    icon, first = pictures
    shown = safe(text[:HOOK].strip()) + ("\u2026 <i>more</i>" if len(text) > HOOK else "")
    tiles = [(icon, name, page), *others]
    row = "".join(f'<div class="tile">{f"<img src={chr(34)}{src}{chr(34)} alt={chr(34)}{chr(34)}>" if src else "<div class=none>No icon</div>"}<b>{safe(label)}</b><small>{"" if liked(game) is None else f"{liked(game)}%"}</small></div>'
                  for src, label, game in tiles[:3])
    row += '<div class="tile"><div class="none"></div><div class="bar"></div></div>' * (3 - len(tiles))
    return (f'<div class="view"><h3>{safe(title)}</h3><div class="phone"><h3>On Home</h3><div class="home">'
            f'{f"<img src={chr(34)}{first}{chr(34)} alt={chr(34)}{chr(34)}>" if first else "<div class=none>No thumbnail of your own</div>"}'
            f'<div class="who">{f"<img src={chr(34)}{icon}{chr(34)} alt={chr(34)}{chr(34)}>" if icon else ""}<div><b>{safe(name)}</b><small>{safe(numbers_line(page))}</small></div></div></div>'
            f'<div class="row">{row}</div><p class="lead">{shown or "<i>No description</i>"}</p></div></div>')


def checks_table(checks, review):
    rows = [(item["status"], item["part"], item["text"], item.get("rule")) for item in checks]
    questions = {**LOOKS, **READS}
    rows += [(item["status"], "looked at", f"{questions[key]} {item['why']}", None) for key, item in (review.get("judged") or {}).items() if key in questions]
    rows.sort(key=lambda row: ORDER.index(row[0]))
    body = "".join(f"<tr><td>{pill(status)}</td><td>{safe(part.capitalize())}</td><td>{safe(text)}"
                   + (f' <a class="small" href="{RULES[rule][1]}">{RULES[rule][0]}</a>' if rule in RULES else "") + "</td></tr>"
                   for status, part, text, rule in rows)
    return rows, f'<div class="wide"><table class="checks"><tr><th>Result</th><th>Part</th><th>What was found</th></tr>{body}</table></div>'


def copied(title, text, why="", most=None):
    length = f' <span class="soft small">{len(text)}{f" of {most}" if most else ""} characters</span>'
    return (f'<div class="card"><button class="copy" type="button">Copy</button><h3>{safe(title)}{length}</h3><pre>{safe(text)}</pre>'
            + (f'<p class="soft small" style="margin-top:8px">{safe(why)}</p>' if why else "") + "</div>")


def beside(page, rivals):
    lines = (("Name", lambda one: one["name"]), ("Likes", lambda one: "no votes" if liked(one) is None else f"{liked(one)}%"),
             ("Playing now", lambda one: short(one["playing"])), ("Visits", lambda one: short(one["visits"])),
             ("Last update", lambda one: one["updated"]), ("Length of the description", lambda one: len(one["description"])))
    games = [page, *(other for _, other in rivals)]
    rows = "".join(f"<tr><th>{title}</th>" + "".join(f"<td>{safe(read(game))}</td>" for game in games) + "</tr>" for title, read in lines)
    return (f'<h2>Next to the other games</h2><div class="wide"><table>{rows}</table></div>'
            '<p class="soft small" style="margin-top:8px">These numbers show where each game stands. They do not show why.</p>')


def changes(folder, page, checks):
    """What is different since the last check of this folder."""
    old = folder / "last-check"
    if not (old / "page.json").exists() or not (old / "checks.json").exists():
        return ""
    before, was = read_json(old / "page.json"), read_json(old / "checks.json")
    lines = [f"The {part} changed." for part in ("name", "description") if before.get(part) != page.get(part)]
    count = len(page.get("thumbnails") or []) - len(before.get("thumbnails") or [])
    if count:
        lines.append(f"{abs(count)} thumbnails {'more' if count > 0 else 'fewer'}.")
    now = {item["text"] for item in checks if item["status"] == "fix"}
    gone = [item["text"] for item in was if item["status"] == "fix" and item["text"] not in now]
    lines += [f"No longer found: {text}" for text in gone]
    if page.get("visits") and before.get("visits"):
        lines.append(f"Visits went from {short(before['visits'])} to {short(page['visits'])}.")
    return (f'<h2>Since the last check, {safe(before.get("checked", ""))}</h2><div class="card"><ul style="margin:0;padding-left:20px">'
            + "".join(f"<li>{safe(text)}</li>" for text in lines or ["Nothing changed on the page."]) + "</ul></div>")


def write(folder, page, checks, review, rivals):
    files = pictures_of(page)
    text_only = review.get("mode") == "text" or not files
    icon = embedded(folder, page["icon"], 360) if page.get("icon") else ""
    first = embedded(folder, page["thumbnails"][0], 768) if page.get("thumbnails") else ""
    names, new = review.get("names") or [], review["description"].strip()
    name = names[0]["text"] if names else page["name"]
    text = page["description"].strip() if new == "keep" else new
    others = [(embedded(where, other["icon"], 220) if other.get("icon") else "", other["name"], other) for where, other in rivals]
    rows, table = checks_table(checks, review)
    counts = {status: sum(row[0] == status for row in rows) for status in ORDER}
    facts = [page.get("creator") and "by " + page["creator"], " / ".join(page.get("genre") or []), page.get("visits") and short(page["visits"]) + " visits",
             numbers_line(page), page.get("updated") and "updated " + page["updated"]]
    out = [f'<div class="top">{f"<img src={chr(34)}{icon}{chr(34)} alt={chr(34)}Icon{chr(34)}>" if icon else ""}<div><h1>{safe(page["name"])}</h1>'
           f'<p class="soft">{safe(DOT.join(filter(None, facts)))}</p><p class="soft small">Checked on {safe(page["checked"])}'
           + (f' \u00b7 <a href="{safe(page["link"])}">open the page</a>' if page.get("link") else "") + "</p></div></div>",
           f'<p class="says">{safe(review["summary"])}</p><div class="count">'
           + "".join(f'<span class="pill {status}">{counts[status]} {WORDS[status].lower()}</span>' for status in ORDER if counts[status]) + "</div>"]
    if review["fixes"]:
        out.append('<h2>Fix first</h2><ol class="do stack">' + "".join(
            f'<li class="card"><div><h3>{safe(item["do"])}</h3><p class="soft">{safe(item["why"])}</p></div><span class="pill look">{safe(item["where"])}</span></li>'
            for item in review["fixes"]) + "</ol>")
    else:
        out.append('<h2>Fix first</h2><div class="card">Nothing. This page is in good order.</div>')
    out.append(changes(folder, page, checks))
    same = name == page["name"] and new == "keep"
    out.append('<h2>What a player sees</h2><div class="two">' + phone("Today", page["name"], page["description"].strip(), (icon, first), page, others)
               + ("" if same else phone("With the new text", name, text, (icon, first), page, others))
               + '</div><p class="soft small" style="margin-top:12px">A drawing of the app, not a screenshot. The real app changes with the device and with Roblox updates.</p>')
    if names or new != "keep":
        out.append('<h2>New text to paste</h2><div class="stack">' + "".join(
            copied(f"Name {number}" if len(names) > 1 else "Name", item["text"], item["why"]) for number, item in enumerate(names, 1))
            + (copied("Description", new, most=TEXT_MOST) if new != "keep" else "") + "</div>")
    if not text_only:
        seen = {item["file"]: item for item in review.get("pictures") or []}
        out.append('<h2>Your pictures</h2><div class="pics">' + "".join(
            f'<div class="card{" icon" if item == page.get("icon") else ""}"><img src="{embedded(folder, item, 640)}" alt="{safe(seen[item]["shows"])}">'
            f'<h3>{safe(item.rsplit(".", 1)[0].replace("-", " ").capitalize())} {pill(seen[item]["status"])}</h3><p class="small">{safe(seen[item]["why"])}</p></div>'
            for item in files) + "</div>")
        if review.get("next_pictures"):
            out.append('<h2>Pictures to make next</h2><div class="two">' + "".join(
                f'<div class="card"><h3>{safe(item["shows"])}</h3>' + (f'<p>Words in it: <b>{safe(item["words"])}</b></p>' if item.get("words") else "<p>No words in it.</p>")
                + f'<p class="soft small">{safe(item["reason"])}</p></div>' for item in review["next_pictures"]) + "</div>")
    if rivals:
        out.append(beside(page, rivals))
    out.append("<h2>All checks</h2>" + table)
    limits = ["The thumbnails are those of the game page. The set for Home can be different, and only the owner sees it in the Creator Dashboard.",
              "Impressions, play-through rate and playtime are private. Look at them in the Creator Dashboard before and after a change.",
              "Nobody played the game for this check."] if page.get("source") == "roblox" else ["The page is not public yet, so only the given files were checked.", "Nobody played the game for this check."]
    if text_only:
        limits.append("Only the text was checked, not the pictures.")
    asks = [*page.get("notes", []), *(review.get("ask") or []), *limits]
    out.append('<h2>Not checked</h2><div class="card"><ul style="margin:0;padding-left:20px">' + "".join(f"<li>{safe(text)}</li>" for text in asks) + "</ul></div>")
    target = folder / "report.html"
    target.write_text('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
                      f'<title>Page check: {safe(core(page["name"]))}</title><style>{STYLE}</style></head><body><main>{"".join(out)}</main><script>{COPY}</script></body></html>', "utf-8")
    lines = [f"NAME {number}\n{item['text']}\n" for number, item in enumerate(names, 1)] + ([f"DESCRIPTION\n{new}\n"] if new != "keep" else [])
    made = [target]
    if lines:
        (folder / "new-text.txt").write_text("\n".join(lines), "utf-8")
        made.append(folder / "new-text.txt")
    else:
        (folder / "new-text.txt").unlink(missing_ok=True)
    return made
