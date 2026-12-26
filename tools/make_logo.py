#!/usr/bin/env python3
"""The course logo: a photo as pixel art in the C64's 16 colours, a frame of bits, a pixel font.

    python3 tools/make_logo.py PHOTO [PIXELS]

writes web/static/logo.png (1024 x 1024), logo-256.png, logo-icon.png (64 x 64) and favicon.ico.
The photo of 2026-12-10 is the trainer's GitHub picture (C64, Atari 800XL, CPC 6128 with M4),
square, 460 x 460. PIXELS is the pixel-art resolution, 96 by default. Needs Pillow (python3-pil).
The frame spells COACHING in ASCII, bit 7 first, clockwise from the top left: light = 1, grey = 0.
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps, ImageEnhance

SRC = sys.argv[1]
PIX = int(sys.argv[2]) if len(sys.argv) > 2 else 96          # pixel-art resolution
STATIC = Path(__file__).resolve().parent.parent / "web" / "static"
OUT = str(STATIC / "logo.png")

# the 16 colours of the C64 (common "Pepto" values)
C64 = [(0, 0, 0), (255, 255, 255), (104, 55, 43), (112, 164, 178), (111, 61, 134), (88, 141, 67),
       (53, 40, 121), (184, 199, 111), (111, 79, 37), (67, 57, 0), (154, 103, 89), (68, 68, 68),
       (108, 108, 108), (154, 210, 132), (108, 94, 181), (149, 149, 149)]
BG, PANEL, INK, ACCENT, DIM = C64[6], C64[0], C64[1], C64[14], C64[11]

# a 5x7 font, drawn by hand for this logo: '#' = pixel
FONT = {
    "C": [" ### ", "#   #", "#    ", "#    ", "#    ", "#   #", " ### "],
    "O": [" ### ", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "],
    "A": [" ### ", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"],
    "H": ["#   #", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"],
    "I": [" ### ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "],
    "N": ["#   #", "##  #", "# # #", "#  ##", "#   #", "#   #", "#   #"],
    "G": [" ### ", "#   #", "#    ", "# ###", "#   #", "#   #", " ####"],
    "R": ["#### ", "#   #", "#   #", "#### ", "# #  ", "#  # ", "#   #"],
    "E": ["#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#####"],
    "T": ["#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  "],
    "F": ["#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#    "],
    "M": ["#   #", "## ##", "# # #", "#   #", "#   #", "#   #", "#   #"],
    "B": ["#### ", "#   #", "#   #", "#### ", "#   #", "#   #", "#### "],
    "S": [" ####", "#    ", "#    ", " ### ", "    #", "    #", "#### "],
    "U": ["#   #", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "],
    "P": ["#### ", "#   #", "#   #", "#### ", "#    ", "#    ", "#    "],
    " ": ["     "] * 7,
}


def text(d, s, x, y, px, col):
    """Draw s with its top-left at (x, y), each font pixel px x px. Returns the width."""
    for ch in s:
        for r, row in enumerate(FONT[ch]):
            for c, v in enumerate(row):
                if v == "#":
                    d.rectangle([x + c * px, y + r * px, x + c * px + px - 1, y + r * px + px - 1], fill=col)
        x += 6 * px
    return 6 * px * len(s) - px


def width(s, px):
    return 6 * px * len(s) - px


# the photo: square, pixelated, reduced to the C64's colours (no dithering: clean blocks)
photo = ImageOps.autocontrast(Image.open(SRC).convert("RGB"), cutoff=2)
photo = ImageEnhance.Color(ImageEnhance.Contrast(photo).enhance(1.5)).enhance(1.6)
photo = photo.resize((PIX, PIX), Image.LANCZOS)
pal = Image.new("P", (1, 1))
pal.putpalette([v for c in C64 for v in c] + [0] * (768 - 48))
photo = photo.quantize(palette=pal, dither=Image.Dither.NONE).convert("RGB")

W = 1024
img = Image.new("RGB", (W, W), BG)
d = ImageDraw.Draw(img)

# the photo panel
size = 640
scale = size // PIX
size = scale * PIX
total = (size + 48 + 2 * (14 + 12)) + 46 + 7 * 12 + 26 + 7 * 5     # frame, title, tagline
px0, py0 = (W - size) // 2, (W - total) // 2 + 24 + 14 + 12
d.rectangle([px0 - 24, py0 - 24, px0 + size + 23, py0 + size + 23], fill=PANEL)
img.paste(photo.resize((size, size), Image.NEAREST), (px0, py0))

# the bit frame around the panel: "COACHING" in ASCII, bit 7 first, clockwise from the top left
bits = "".join(format(ord(c), "08b") for c in "COACHING")
gap, cell = 14, 12                                 # distance from the panel, size of one bit
x0, y0 = px0 - 24 - gap - cell, py0 - 24 - gap - cell
x1, y1 = px0 + size + 24 + gap, py0 + size + 24 + gap
n = 40                                             # bits per side
span = x1 - x0
pos = ([(x0 + span * i // n, y0) for i in range(n)] + [(x1, y0 + span * i // n) for i in range(n)] +
       [(x1 - span * i // n, y1) for i in range(n)] + [(x0, y1 - span * i // n) for i in range(n)])
for k, (x, y) in enumerate(pos):
    d.rectangle([x, y, x + cell - 1, y + cell - 1], fill=ACCENT if bits[k % len(bits)] == "1" else DIM)

# the title and the tagline
t = "COACHING"
text(d, t, (W - width(t, 12)) // 2, py0 + size + 24 + 14 + 12 + 46, 12, INK)
tag = "FROM THE BITS UP"
text(d, tag, (W - width(tag, 5)) // 2, py0 + size + 24 + 14 + 12 + 46 + 7 * 12 + 26, 5, ACCENT)

img.save(OUT)
img.resize((256, 256), Image.LANCZOS).save(OUT.replace(".png", "-256.png"))
# the icon for the browser tab: only the pixel photo with a thin frame, 64 x 64, then the sizes of a .ico
icon = Image.new("RGB", (PIX + 8, PIX + 8), BG)
ImageDraw.Draw(icon).rectangle([2, 2, PIX + 5, PIX + 5], fill=PANEL)
icon.paste(photo, (4, 4))
icon = icon.resize((64, 64), Image.LANCZOS)
icon.save(OUT.replace(".png", "-icon.png"))
icon.save(str(STATIC / "favicon.ico"), sizes=[(16, 16), (32, 32), (48, 48), (64, 64)])
print("ok", OUT)
