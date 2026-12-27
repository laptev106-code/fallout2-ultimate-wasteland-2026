# -*- coding: utf-8 -*-
"""
Renders branded Inno Setup 6 wizard images for
"Fallout 2: Ultimate Wasteland Edition (2026) - Open Beta v1.0 (FIX-135)".

Sources:
  D:\\Boosty_Screenshots\\00_boosty_cover_fallout_ultimate_wasteland.png
  launcher_nextgen/ui/assets/vault13_icon.png

Output (24-bit BMP, no artifacts, aspect 164:314 / square):
  installer/wizard/wizard_image_<dpi>.bmp
  installer/wizard/wizard_small_<dpi>.bmp

Run from the project root:  py installer/make_banners.py
"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "wizard")

COVER = r"D:\Boosty_Screenshots\00_boosty_cover_fallout_ultimate_wasteland.png"
if not os.path.exists(COVER):
    COVER = os.path.join(ROOT, "launcher_nextgen", "ui", "assets", "posters", "rpg_balance_2026.png")
EMBLEM = os.path.join(ROOT, "launcher_nextgen", "ui", "assets", "vault13_icon.png")

AMBER = (242, 193, 78)
AMBER_DARK = (176, 126, 36)
WHITE = (240, 236, 228)
GREY = (178, 172, 160)
INK = (14, 12, 10)

FONT_BLACK = r"C:\Windows\Fonts\ariblk.ttf"
FONT_BOLD = r"C:\Windows\Fonts\arialbd.ttf"
FONT_REG = r"C:\Windows\Fonts\arial.ttf"

# Inno Setup 6.6+ default font: image area per DPI
WIZARD_SIZES = [("100", 202, 386), ("125", 269, 515), ("150", 336, 643),
                ("175", 403, 772), ("200", 430, 824), ("250", 534, 1022)]
SMALL_SIZES = [("100", 58), ("125", 77), ("150", 97), ("175", 116), ("250", 159)]

MASTER_W, MASTER_H = 1128, 2160  # 164:314


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


def tracked(draw, xy, text, fnt, fill, spacing=0, anchor_center=False):
    """Draw text with manual letter spacing."""
    widths = [draw.textlength(ch, font=fnt) for ch in text]
    total = sum(widths) + spacing * (len(text) - 1)
    x, y = xy
    if anchor_center:
        x -= total / 2
    for ch, w in zip(text, widths):
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += w + spacing
    return total


def fit_font(draw, text, path, size, spacing, max_width):
    """Largest font size (<= size) whose tracked text fits max_width."""
    while size > 8:
        f = font(path, size)
        w = sum(draw.textlength(ch, font=f) for ch in text) + spacing * (len(text) - 1)
        if w <= max_width:
            return f
        size -= 2
    return font(path, 8)


def build_wizard_master():
    cover = Image.open(COVER).convert("RGB")
    cw, ch = cover.size
    # Portrait crop around the Vault Dweller on the right side of the cover
    crop_w = int(ch * MASTER_W / MASTER_H)
    # left part of the cover: New Reno street, the rifleman and the Vault Boy mural;
    # avoids the Fallout logo printed on the artwork and any cropped headline text
    left = min(max(int(cw * 0.02), 0), cw - crop_w)
    art = cover.crop((left, 0, left + crop_w, ch)).resize((MASTER_W, MASTER_H), Image.LANCZOS)

    art = ImageEnhance.Color(art).enhance(0.92)
    art = ImageEnhance.Contrast(art).enhance(1.08)
    art = ImageEnhance.Brightness(art).enhance(0.94)

    # Dark gradient (bottom 62%) so the typography stays readable
    overlay = Image.new("RGBA", art.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    top = int(MASTER_H * 0.38)
    for y in range(top, MASTER_H):
        t = (y - top) / (MASTER_H - top)
        a = int(248 * (t ** 1.25))
        od.line([(0, y), (MASTER_W, y)], fill=INK + (a,))
    # subtle top shade for the small caption
    for y in range(0, int(MASTER_H * 0.10)):
        a = int(90 * (1 - y / (MASTER_H * 0.10)))
        od.line([(0, y), (MASTER_W, y)], fill=(0, 0, 0, a))
    art = Image.alpha_composite(art.convert("RGBA"), overlay).convert("RGB")

    d = ImageDraw.Draw(art)
    margin = 78
    cx = MASTER_W // 2

    # top caption
    f_top = font(FONT_BOLD, 26)
    tracked(d, (cx, 64), "PIP-BOY 2000 PLUS  //  MASTER LAUNCHER", f_top, (222, 214, 196),
            spacing=4, anchor_center=True)

    # title block
    maxw = MASTER_W - margin * 2 - 20
    y = MASTER_H - 528
    d.rectangle([margin, y - 8, margin + 130, y + 4], fill=AMBER)
    y += 22
    f_title = fit_font(d, "FALLOUT 2", FONT_BLACK, 150, 8, maxw)
    tracked(d, (cx, y), "FALLOUT 2", f_title, AMBER, spacing=8, anchor_center=True)
    y += 158
    tracked(d, (cx, y), "ULTIMATE", fit_font(d, "ULTIMATE", FONT_BLACK, 74, 12, maxw), WHITE,
            spacing=12, anchor_center=True)
    y += 88
    tracked(d, (cx, y), "WASTELAND EDITION", fit_font(d, "WASTELAND EDITION", FONT_BOLD, 32, 8, maxw),
            AMBER, spacing=8, anchor_center=True)
    y += 50
    d.line([(margin, y), (MASTER_W - margin, y)], fill=(120, 106, 78), width=2)
    y += 20
    tracked(d, (cx, y), "2026  //  OPEN BETA v1.0", fit_font(d, "2026  //  OPEN BETA v1.0", FONT_BOLD, 27, 4, maxw),
            WHITE, spacing=4, anchor_center=True)
    y += 36
    tracked(d, (cx, y), "BUILD FIX-135  //  RU + EN", fit_font(d, "BUILD FIX-135  //  RU + EN", FONT_REG, 23, 3, maxw),
            GREY, spacing=3, anchor_center=True)
    y += 42
    tracked(d, (cx, y), "TWO EDITIONS  -  ONE INSTALLER", fit_font(d, "TWO EDITIONS  -  ONE INSTALLER", FONT_BOLD, 21, 3, maxw),
            (206, 172, 108), spacing=3, anchor_center=True)
    tracked(d, (cx, y + 27), "NO FALLOUT 2 INSTALL REQUIRED", fit_font(d, "NO FALLOUT 2 INSTALL REQUIRED", FONT_REG, 20, 2, maxw),
            (150, 143, 132), spacing=2, anchor_center=True)

    # thin amber frame
    d.rectangle([0, 0, MASTER_W - 1, MASTER_H - 1], outline=(70, 58, 40), width=2)
    return art


def build_small_master():
    size = 640
    base = Image.new("RGB", (size, size), (16, 18, 26))
    d = ImageDraw.Draw(base)
    for i in range(size // 2):
        t = i / (size / 2)
        c = (int(24 + 10 * t), int(26 + 12 * t), int(38 + 16 * t))
        d.rectangle([0, i, size, size - i], fill=c)

    emblem = Image.open(EMBLEM).convert("RGBA")
    inner = int(size * 0.80)
    emblem = emblem.resize((inner, inner), Image.LANCZOS)
    base.paste(emblem, ((size - inner) // 2, (size - inner) // 2), emblem)

    d.rectangle([0, 0, size - 1, size - 1], outline=AMBER_DARK, width=10)
    d.rectangle([14, 14, size - 15, size - 15], outline=(60, 54, 44), width=3)
    return base


def save_bmp(img, w, h, path):
    out = img.resize((w, h), Image.LANCZOS).convert("RGB")
    out.save(path, "BMP")
    print("wrote", os.path.relpath(path, ROOT), out.size)


def main():
    os.makedirs(OUT, exist_ok=True)
    wizard = build_wizard_master()
    small = build_small_master()
    for tag, w, h in WIZARD_SIZES:
        save_bmp(wizard, w, h, os.path.join(OUT, "wizard_image_%s.bmp" % tag))
    for tag, s in SMALL_SIZES:
        save_bmp(small, s, s, os.path.join(OUT, "wizard_small_%s.bmp" % tag))


if __name__ == "__main__":
    main()
