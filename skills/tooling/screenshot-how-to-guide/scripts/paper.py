"""Write the guide as a PDF."""
import logging
import re

from fpdf import FPDF

from common import Problem, font_files
from draw import is_tall
from pages import alt, said
from plan import named, texts

logging.getLogger("fontTools").setLevel(logging.ERROR)
NEVER = re.compile(r"(?!)")
MARGIN = 17
INK, SOFT = (29, 34, 48), (74, 81, 99)
SIDES = {"result": (46, 125, 79), "tip": (125, 134, 152), "warning": (199, 119, 0), "gap": (179, 38, 30)}


class Paper(FPDF):
    # Only ** ** has a meaning in a guide. A command such as "--force" must stay as it is.
    MARKDOWN_ITALICS_MARKER, MARKDOWN_UNDERLINE_MARKER, MARKDOWN_STRIKETHROUGH_MARKER = "\ue001\ue001", "\ue002\ue002", "\ue003\ue003"
    MARKDOWN_MARKERS = ("**", "\ue001\ue001", "\ue002\ue002", "\ue003\ue003")
    MARKDOWN_ESCAPE_CHARACTER = "\ue004"
    MARKDOWN_LINK_REGEX = MARKDOWN_BULLET_REGEX = NEVER

    def footer(self):
        self.set_y(-13)
        self.set_font(size=9)
        self.set_text_color(*SOFT)
        self.cell(0, 6, f"{self.page_no()} / {{nb}}", align="C")

    def words(self, text, x, y, width, size, color=INK, bold=False, dry=False):
        """Write wrapped text at a place and give its height."""
        self.set_font(style="B" if bold else "", size=size)
        self.set_text_color(*color)
        self.set_xy(x, y)
        return self.multi_cell(width, size * 0.52, text, align="L", markdown=not bold, dry_run=dry, output="HEIGHT")

    def said(self, items, step, x, y, width, dry=False):
        start = y
        for kind, label, text in items:
            y += 1.5
            height = self.words(f"**{label}:** {named(text, step)}", x + 4, y, width - 4, 10.5, dry=dry)
            if not dry:
                self.set_fill_color(*SIDES[kind])
                self.rect(x, y, 1, height, style="F")
            y += height + 1.5
        return y - start


def usable_font(plan):
    regular, bold = font_files()
    everything = "".join(text for _, text in texts(plan.guide) if text) + "".join(map(str, plan.labels.values()))
    if regular is None:
        if everything.encode("latin-1", "replace").decode("latin-1") != everything:
            raise Problem("this computer has no known font for these letters, so there is no PDF; the web page has everything")
        return None, None
    from fontTools.ttLib import TTFont
    with TTFont(str(regular), lazy=True) as face:
        have = face.getBestCmap()
    lost = sorted({letter for letter in everything if ord(letter) not in have and not letter.isspace()})
    if lost:
        raise Problem(f"the PDF font {regular.name} has no {' '.join(lost[:12])}, so there is no PDF; the web page has everything. "
                      "Without those characters in the text, the PDF works")
    return regular, bold


def write_pdf(plan, steps, pictures, target):
    guide, labels = plan.guide, plan.labels
    regular, bold = usable_font(plan)
    pdf = Paper(format=guide.get("paper", "A4"))
    if regular:
        pdf.add_font("guide", "", regular)
        pdf.add_font("guide", "B", bold)
        pdf.set_font("guide", size=11)
    else:
        pdf.set_font("Helvetica", size=11)
    pdf.set_title(guide["title"])
    pdf.set_lang(guide.get("lang", "en"))
    pdf.set_margin(MARGIN)
    pdf.c_margin = 0
    pdf.set_auto_page_break(True, margin=MARGIN)
    pdf.add_page()
    width, bottom = pdf.epw, pdf.h - MARGIN - 2
    y = MARGIN + pdf.words(guide["title"], MARGIN, MARGIN, width, 24, bold=True) + 3
    if guide.get("intro"):
        y += pdf.words(guide["intro"], MARGIN, y, width, 12, SOFT) + 4
    if guide.get("before"):
        y += pdf.words(labels["before"], MARGIN, y, width, 13, bold=True) + 1
        for text in guide["before"]:
            pdf.words("•", MARGIN + 1, y, 5, 11)
            y += pdf.words(text, MARGIN + 6, y, width - 6, 11) + 1
        y += 4
    color = tuple(int(guide.get("color", "#d6246e")[place:place + 2], 16) for place in (1, 3, 5))
    for step in steps:
        y = write_step(pdf, step, pictures.get(step["number"]), labels, color, y, width, bottom)
    if guide.get("after"):
        need = 9 + pdf.words(guide["after"], MARGIN, y, width, 11, dry=True)
        if y + need > bottom:
            pdf.add_page()
            y = MARGIN
        y += pdf.words(labels["after"], MARGIN, y, width, 13, bold=True) + 1
        pdf.words(guide["after"], MARGIN, y, width, 11)
    pdf.output(str(target))
    return pdf.page_no()


def write_step(pdf, step, picture, labels, color, y, width, bottom):
    """One step in one piece: the title, the words and the picture stay on the same page."""
    items, tall = said(step, labels), bool(picture) and is_tall(picture[1])
    column = width - 66 if tall else width
    title = pdf.words(step["title"], MARGIN + 13, y, width - 13, 15, bold=True, dry=True)
    text = pdf.words(named(step["do"], step), MARGIN, y, column, 11.5, dry=True) + 2
    below = pdf.said(items, step, MARGIN, y, column, dry=True)
    head, room = max(title, 9) + 3, bottom - MARGIN
    across = down = 0
    if picture:
        ratio = picture[1][1] / picture[1][0]
        across = 60 if tall else min(width, picture[1][0] * 0.2646)
        limit = room - head - 2 if tall else max(45, room - head - text - below - 6)
        if across * ratio > limit:
            across = limit / ratio
        # A picture that is a little too high for the rest of the page is made smaller, down to 62 percent.
        free = bottom - y - head - (0 if tall else text + below + 6)
        if across * ratio > free >= 0.62 * across * ratio:
            across = free / ratio
        down = across * ratio
    need = head + (max(text + below, down) if tall else text + below + (down + 6 if picture else 0))
    if y + need > bottom and y > MARGIN:
        pdf.add_page()
        y = MARGIN
    pdf.start_section(f"{step['number']}. {step['title']}")
    pdf.set_fill_color(*color)
    name = str(step["number"])
    pdf.rect(MARGIN, y, 9, 9, style="F", round_corners=True, corner_radius=4.49)
    pdf.set_font(style="B", size=12)
    pdf.set_text_color(255, 255, 255)
    pdf.set_xy(MARGIN, y)
    pdf.cell(9, 9, name, align="C")
    pdf.words(step["title"], MARGIN + 13, y + max(0, (9 - title) / 2), width - 13, 15, bold=True)
    y += head
    top = y
    y += pdf.words(named(step["do"], step), MARGIN, y, column, 11.5) + 2
    if picture:
        x, place = (MARGIN + width - across, top) if tall else (MARGIN, y + 1)
        pdf.image(str(picture[0]), x=x, y=place, w=across, h=down, alt_text=alt(step, labels))
        pdf.set_draw_color(213, 217, 227)
        pdf.set_line_width(0.2)
        pdf.rect(x, place, across, down)
        if not tall:
            y = place + down + 3
    y += pdf.said(items, step, MARGIN, y, column)
    return max(y, top + down if tall else y) + 9
