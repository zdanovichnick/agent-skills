"""Write the guide as one web page and as Markdown."""
import base64
import html
import re

from draw import is_tall
from plan import LETTERS, named

STYLE = """
:root{--mark:%s;color-scheme:light}
*{box-sizing:border-box}
body{margin:0;background:#f4f5f8;color:#1d2230;font:17px/1.6 "Segoe UI",system-ui,-apple-system,"Helvetica Neue",Arial,sans-serif}
main{max-width:940px;margin:0 auto;padding:44px 20px 60px}
h1{font-size:36px;line-height:1.2;margin:0 0 12px;text-wrap:balance}
.intro{font-size:19px;color:#4a5163;margin:0 0 26px;max-width:68ch}
.box,.step{background:#fff;border:1px solid #e1e4ec;border-radius:14px;padding:22px 26px;margin:0 0 22px}
.box h2{font-size:18px;margin:0 0 8px}
.box ul,.box ol{margin:0;padding-left:22px}
.box a{color:inherit}
.step h2{display:flex;gap:12px;align-items:center;font-size:22px;line-height:1.3;margin:0 0 10px}
.no{flex:none;min-width:34px;height:34px;padding:0 8px;border-radius:17px;background:var(--mark);color:#fff;font-size:17px;display:grid;place-items:center}
.step p{margin:0 0 12px;max-width:72ch}
.step img{display:block;max-width:100%%;height:auto;border:1px solid #d5d9e3;border-radius:8px;margin:14px 0}
.tall{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,320px);gap:28px;align-items:start}
.tall img{margin:0}
.m{display:inline-block;background:var(--mark);color:#fff;border-radius:11px;padding:0 8px;font-size:14px;line-height:22px}
.say{border-left:4px solid #b9c0cf;padding:2px 0 2px 14px}
.warning{border-color:#c77700}.gap{border-color:#b3261e}.result{border-color:#2e7d4f}
@media(max-width:640px){.tall{grid-template-columns:1fr}h1{font-size:29px}.box,.step{padding:18px}}
@media print{body{background:#fff}main{padding:0}.step{break-inside:avoid;border:0;padding:0}}
"""


def rich(text, step=None):
    """Escaped text with bold words, line breaks and the names of the marks."""
    safe = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", html.escape(text))
    if step:
        safe = re.sub(r"\{([a-z])\}", lambda found: f'<b class="m">{step["names"][LETTERS.index(found[1])]}</b>', safe)
    return safe.replace("\n", "<br>")


def said(step, labels, order=("result", "tip", "warning", "gap")):
    return [(kind, labels[kind], step[kind]) for kind in order if step.get(kind)]


def alt(step, labels):
    return f"{labels['picture']} {step['number']}: {step['title']}"


def web_page(plan, steps, pictures):
    guide, labels = plan.guide, plan.labels
    out = [f'<!DOCTYPE html>\n<html lang="{html.escape(guide.get("lang", "en"))}">\n<head>\n<meta charset="utf-8">',
           '<meta name="viewport" content="width=device-width, initial-scale=1">', f"<title>{html.escape(guide['title'])}</title>",
           f"<style>{STYLE % guide.get('color', '#d6246e')}</style>\n</head>\n<body>\n<main>\n<h1>{html.escape(guide['title'])}</h1>"]
    if guide.get("intro"):
        out.append(f'<p class="intro">{rich(guide["intro"])}</p>')
    if guide.get("before"):
        out.append(f'<section class="box"><h2>{html.escape(labels["before"])}</h2><ul>{"".join(f"<li>{rich(text)}</li>" for text in guide["before"])}</ul></section>')
    if len(steps) > 5:
        links = "".join(f'<li><a href="#step-{step["number"]}">{html.escape(step["title"])}</a></li>' for step in steps)
        out.append(f'<nav class="box"><h2>{html.escape(labels["steps"])}</h2><ol>{links}</ol></nav>')
    for step in steps:
        words = f"<p>{rich(step['do'], step)}</p>" + "".join(
            f'<p class="say {kind}"><strong>{html.escape(label)}:</strong> {rich(text, step)}</p>' for kind, label, text in said(step, labels))
        picture = pictures.get(step["number"])
        image, tall = "", False
        if picture:
            path, size = picture
            data = base64.b64encode(path.read_bytes()).decode("ascii")
            image = f'<img src="data:image/{"jpeg" if path.suffix == ".jpg" else "png"};base64,{data}" width="{size[0]}" height="{size[1]}" alt="{html.escape(alt(step, labels))}">'
            tall = is_tall(size)
        body = f'<div class="tall"><div>{words}</div>{image}</div>' if tall else words.replace("</p>", "</p>" + image, 1)
        out.append(f'<section class="step" id="step-{step["number"]}"><h2><span class="no">{step["number"]}</span>{html.escape(step["title"])}</h2>{body}</section>')
    if guide.get("after"):
        out.append(f'<section class="box"><h2>{html.escape(labels["after"])}</h2><p>{rich(guide["after"])}</p></section>')
    return "\n".join(out) + "\n</main>\n</body>\n</html>\n"


def markdown(plan, steps, pictures):
    guide, labels = plan.guide, plan.labels
    out = [f"# {guide['title']}"]
    if guide.get("intro"):
        out.append(guide["intro"])
    if guide.get("before"):
        out += [f"## {labels['before']}", "\n".join(f"- {text}" for text in guide["before"])]
    for step in steps:
        out += [f"## {step['number']}. {step['title']}", named(step["do"], step)]
        if step["number"] in pictures:
            out.append(f"![{alt(step, labels)}](images/{pictures[step['number']][0].name})")
        out += [f"> **{label}:** {named(text, step)}" for _, label, text in said(step, labels)]
    if guide.get("after"):
        out += [f"## {labels['after']}", guide["after"]]
    return "\n\n".join(out) + "\n"
