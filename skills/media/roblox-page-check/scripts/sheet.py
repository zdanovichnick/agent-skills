"""look.jpg: the pictures at the sizes that players see, on the dark and the light theme."""
from PIL import Image, ImageDraw, ImageFont

from measure import opened

DARK, LIGHT, INK, WIDE = (18, 18, 21), (255, 255, 255), (60, 64, 72), 1240


def label(draw, at, text, size=20, fill=INK):
    draw.text(at, text.encode("ascii", "replace").decode(), font=ImageFont.load_default(size), fill=fill)


def sheet(folder, page, rivals):
    """Draw the sheet. Rivals are (folder, page) pairs."""
    names = page.get("thumbnails") or []
    height = 380 + 260 * len(names) + (330 if rivals else 0)
    paper = Image.new("RGB", (WIDE, height), (236, 238, 242))
    draw = ImageDraw.Draw(paper)
    label(draw, (20, 12), "ICON at 256, 150, 75 and 48 pixels, on both themes", 22)
    if page.get("icon"):
        icon, x = opened(folder, page["icon"]), 20
        for back in (DARK, LIGHT):
            draw.rectangle((x, 48, x + 590, 348), fill=back)
            left = x + 16
            for size in (256, 150, 75, 48):
                paper.paste(icon.resize((size, size), Image.LANCZOS), (left, 64))
                left += size + 12
            x += 610
    else:
        label(draw, (20, 60), "No icon")
    y = 380
    for name in names:
        image = opened(folder, name)
        label(draw, (20, y), f"{name}: as on a phone. The line marks the bottom fifth, where the player count can cover it")
        paper.paste(image.resize((356, 200), Image.LANCZOS), (20, y + 32))
        draw.line((20, y + 192, 376, y + 192), fill=(255, 60, 60), width=1)
        paper.paste(image.resize((178, 100), Image.LANCZOS), (396, y + 32))
        label(draw, (396, y + 140), "half size", 16)
        y += 260
    if rivals:
        label(draw, (20, y), "NEXT TO the other games: icons and first thumbnails, all at one size")
        x = 20
        for where, other in [(folder, page), *rivals][:4]:
            if other.get("icon"):
                paper.paste(opened(where, other["icon"]).resize((110, 110), Image.LANCZOS), (x, y + 32))
            if other.get("thumbnails"):
                paper.paste(opened(where, other["thumbnails"][0]).resize((284, 160), Image.LANCZOS), (x, y + 150))
            label(draw, (x + 118, y + 60), other["name"][:16], 15)
            x += 300
    paper.save(folder / "look.jpg", quality=90)
    return folder / "look.jpg"
