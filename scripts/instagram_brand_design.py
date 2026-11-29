"""Render draft covers and brand assets locally with Pillow."""
from PIL import Image, ImageDraw, ImageFont, ImageOps

from scripts.graphics import wrapped_lines
from scripts.instagram_brand import identity, profiles


def face(spec, size, kind="body"):
    return ImageFont.truetype(spec["fonts"][kind], size)


def tracked(draw, xy, value, font, fill, spacing=4):
    x, y = xy
    for char in value:
        draw.text((x, y), char, font=font, fill=fill, anchor="lt")
        x += draw.textlength(char, font=font) + spacing


def fit_lines(draw, text, spec, width, max_size, *, limit=3):
    words = text.split()
    for size in range(max_size, 36, -3):
        font = face(spec, size, "title")
        lines = [""]
        for word in words:
            joined = " ".join(part for part in (lines[-1], word) if part)
            if lines[-1] and draw.textlength(joined, font=font) > width:
                lines.append(word)
            else:
                lines[-1] = joined
        if len(lines) <= limit and all(draw.textlength(line, font=font) <= width for line in lines):
            return lines, font, size
    raise ValueError("Dikey kapak başlığı güvenli alana sığmadı.")


def _cover_title(draw, title, spec, y, *, fill):
    left, _, right, _ = spec["cover_text_box"]
    lines, font, size = fit_lines(draw, title, spec, right - left, 82)
    for index, line in enumerate(lines):
        draw.text((left, y + index * round(size * 1.17)), line, fill=fill, font=font, anchor="lt")


def cover(path, brand, title, *, image=None, credit=None, variant="primary"):
    spec = identity(brand)
    colors = spec["colors"]
    width, height = spec["cover_size"]
    history = spec["story_style"] == "archive"
    alternate = variant == "alternate"
    if variant not in {"primary", "alternate"} or not title.strip():
        raise ValueError("Kapak varyantı veya başlığı geçersiz.")
    base = colors["base"] if history or alternate else colors["paper"]
    ink = colors["paper"] if history or alternate else colors["ink"]
    accent = colors["accent"] if history or alternate else colors["surface"]
    canvas = Image.new("RGB", (width, height), base)
    draw = ImageDraw.Draw(canvas)
    if image is not None:
        with Image.open(image) as source:
            crop = ImageOps.fit(ImageOps.exif_transpose(source).convert("RGB"), (1080, 990), centering=(.5, .40))
        if history:
            crop = Image.blend(crop, ImageOps.colorize(ImageOps.grayscale(crop), "#19242A", "#E7BE82"), .42)
        if alternate:
            canvas.paste(ImageOps.fit(crop, (864, 650)), (108, 390))
        else:
            canvas.paste(crop, (0, 0))
    if alternate:
        draw.rectangle((106, 389, 974, 1042), outline=accent, width=3)
    else:
        draw.rectangle((0, 927, width, height), fill=base)
    left, _, right, _ = spec["cover_text_box"]
    draw.line((left, 1065, right, 1065), fill=accent, width=3)
    tracked(draw, (left, 1100), spec["cover_label"], face(spec, 27), accent)
    _cover_title(draw, title, spec, 1150, fill=ink)
    draw.line((left, 1550, right, 1550), fill=accent, width=2)
    tracked(draw, (left, 1594), spec["display_mark"].upper(), face(spec, 26), ink, spacing=2)
    if credit:
        font = face(spec, 23)
        for index, line in enumerate(wrapped_lines(draw, credit, font, right - left)[:3]):
            draw.text((left, 1658 + index * 31), line, font=font, fill=ink, anchor="lt")
    canvas.save(path, quality=93, optimize=True)


def _mark(draw, kind, ink, paper):
    """Marks and collection icons share a centered 480×480 design area."""
    if kind == "arch":
        draw.arc((339, 275, 741, 675), 180, 360, fill=ink, width=28)
        draw.line([(350, 475), (350, 774), (730, 774), (730, 475)], fill=ink, width=28)
        draw.rectangle((462, 508, 618, 635), outline=ink, width=18)
        draw.line((425, 697, 655, 697), fill=ink, width=18)
    elif kind == "monogram":
        font = ImageFont.truetype("DejaVuSerif.ttf", 280)
        draw.text((540, 526), "TG", anchor="mm", font=font, fill=ink)
        draw.line((380, 694, 700, 694), fill=ink, width=16)
        draw.arc((298, 298, 782, 782), 192, 348, fill=ink, width=10)
    elif kind == "lens":
        draw.ellipse((320, 320, 760, 760), outline=ink, width=22)
        draw.ellipse((398, 398, 682, 682), fill=ink)
        draw.ellipse((503, 389, 680, 575), fill=paper)
    elif kind == "wave":
        draw.arc((300, 310, 640, 650), 190, 359, fill=ink, width=38)
        draw.arc((440, 430, 780, 770), 10, 180, fill=ink, width=38)
        draw.line((340, 701, 473, 701), fill=ink, width=22)
        draw.ellipse((678, 352, 735, 409), fill=ink)
    elif kind == "start":
        draw.ellipse((343, 343, 737, 737), outline=ink, width=20)
        draw.polygon([(507, 449), (507, 631), (646, 540)], fill=ink)
    elif kind == "object":
        draw.polygon([(442, 327), (655, 361), (695, 737), (379, 737)], outline=ink, width=22)
        for y in (473, 549, 624):
            draw.line((463, y, 610, y), fill=ink, width=19)
    elif kind == "map":
        draw.line([(330, 433), (470, 370), (610, 425), (747, 368), (747, 646),
                   (610, 712), (470, 660), (330, 717), (330, 433)], fill=ink, width=21, joint="curve")
        for x, y in ((470, 371), (610, 426)):
            draw.line((x, y, x, y + 274), fill=ink, width=18)
    elif kind == "routine":
        draw.rounded_rectangle((444, 455, 636, 735), 36, outline=ink, width=23)
        draw.line([(501, 447), (501, 358), (630, 358)], fill=ink, width=22)
        draw.line((444, 577, 636, 577), fill=ink, width=20)
    elif kind == "label":
        draw.rounded_rectangle((344, 435, 736, 645), 32, outline=ink, width=22)
        draw.ellipse((389, 518, 431, 560), fill=ink)
        for y in (509, 574):
            draw.line((477, y, 654, y), fill=ink, width=17)
    elif kind == "source":
        draw.rounded_rectangle((382, 351, 698, 729), 27, outline=ink, width=22)
        for y in (452, 528, 604):
            draw.line((461, y, 622, y), fill=ink, width=18)
    else:
        raise ValueError(f"Bilinmeyen simge: {kind}")


OPTIONS = {"tarih": ("arch", "monogram"), "bakim": ("lens", "wave")}
COLLECTIONS = {"tarih": ("start", "object", "map", "source"), "bakim": ("start", "routine", "label", "source")}


def square(path, brand, kind, *, reverse=False):
    spec = identity(brand)
    colors = spec["colors"]
    paper = colors["base"] if reverse or brand == "tarih" else colors["paper"]
    ink = colors["accent"] if paper == colors["base"] else colors["ink"]
    canvas = Image.new("RGB", tuple(spec["avatar_size"]), paper)
    draw = ImageDraw.Draw(canvas)
    if kind in OPTIONS[brand]:
        draw.ellipse((201, 201, 879, 879), outline=ink, width=5)
    _mark(draw, kind, ink, paper)
    canvas.save(path, optimize=True)


def collection_names(brand):
    return profiles()["brands"][brand]["languages"]["tr"]["highlights"]


def wordmark(path, brand, kind, *, reverse=False):
    spec = identity(brand)
    colors = spec["colors"]
    background = colors["base"] if reverse or brand == "tarih" else colors["paper"]
    text_color = colors["paper"] if background == colors["base"] else colors["ink"]
    accent = colors["accent"] if background == colors["base"] else colors["surface"]
    symbol = Image.new("RGB", (1080, 1080), background)
    _mark(ImageDraw.Draw(symbol), kind, accent, background)
    symbol = symbol.crop((230, 230, 850, 850)).resize((270, 270), Image.Resampling.LANCZOS)
    canvas = Image.new("RGB", (1500, 520), background)
    canvas.paste(symbol, (85, 122))
    draw = ImageDraw.Draw(canvas)
    draw.line((383, 132, 383, 388), fill=accent, width=3)
    if brand == "tarih":
        names = ("Tarihin Bilinmeyen", "Gerçekleri")
        size = 79
    else:
        names = (spec["display_mark"],)
        size = 86
    for index, name in enumerate(names):
        draw.text((447, 148 + index * 91), name, font=face(spec, size, "title"), fill=text_color, anchor="lt")
    tracked(draw, (450, 347), "KAYNAKLI TARİH" if brand == "tarih" else "CİLT BAKIMI VE KOZMETİK",
            face(spec, 28), accent, spacing=5)
    canvas.save(path, optimize=True)


def photo_story(path, brand, *, image, title, body, label, credit):
    """Photo-first story template with source line and a quiet mobile reading area."""
    spec = identity(brand)
    colors = spec["colors"]
    history = brand == "tarih"
    base = colors["base"] if history else colors["paper"]
    ink = colors["paper"] if history else colors["ink"]
    accent = colors["accent"] if history else colors["surface"]
    canvas = Image.new("RGB", tuple(spec["story_size"]), base)
    draw = ImageDraw.Draw(canvas)
    tracked(draw, (100, 249), label, face(spec, 28), accent)
    with Image.open(image) as source:
        crop = ImageOps.fit(ImageOps.exif_transpose(source).convert("RGB"), (880, 734), centering=(.5, .38))
    canvas.paste(crop, (100, 322))
    draw.line((100, 1110, 980, 1110), fill=accent, width=2)
    lines, font, size = fit_lines(draw, title, spec, 880, 72, limit=2)
    y = 1150
    for line in lines:
        draw.text((100, y), line, font=font, fill=ink, anchor="lt")
        y += round(size * 1.15)
    body_font = face(spec, 38)
    lines = wrapped_lines(draw, body, body_font, 880)
    if len(lines) > 4:
        raise ValueError("Hikâye görselinin metni güvenli alana sığmadı.")
    for index, line in enumerate(lines):
        draw.text((100, y + 20 + index * 53), line, font=body_font, fill=ink, anchor="lt")
    draw.line((100, 1585, 980, 1585), fill=accent, width=2)
    draw.text((100, 1624), credit, font=face(spec, 23), fill=accent, anchor="lt")
    canvas.save(path, optimize=True)
