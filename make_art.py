"""Build-time art generator for the Night Shift Operator patch.

Run once at build time to render art.png (1024x1024). The judged
entrypoint main.py never imports this file or PIL; it only copies
the finished art.png to /output/entry.png.
"""

import math

from PIL import Image, ImageDraw, ImageFont

S = 1024
NAVY = (10, 18, 48)
DEEP = (16, 32, 78)
TEAL = (18, 150, 150)
CREAM = (255, 238, 200)
GOLD = (245, 178, 49)
CORAL = (255, 107, 74)
WHITE = (255, 255, 255)

BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def centred(draw, y, text, fnt, fill, tracking=0):
    if tracking:
        widths = [draw.textlength(ch, font=fnt) for ch in text]
        total = sum(widths) + tracking * (len(text) - 1)
        x = (S - total) / 2
        for ch, w in zip(text, widths):
            draw.text((x, y), ch, font=fnt, fill=fill)
            x += w + tracking
    else:
        w = draw.textlength(text, font=fnt)
        draw.text(((S - w) / 2, y), text, font=fnt, fill=fill)


def star(draw, cx, cy, r, fill):
    pts = []
    for i in range(8):
        ang = math.pi / 4 * i - math.pi / 2
        rad = r if i % 2 == 0 else r * 0.38
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    draw.polygon(pts, fill=fill)


def main():
    img = Image.new("RGB", (S, S), NAVY)
    d = ImageDraw.Draw(img)

    # Retro sunburst rays behind the patch.
    cx = cy = S // 2
    for i in range(24):
        a0 = 2 * math.pi * i / 24
        a1 = a0 + math.pi / 24
        colour = (18, 34, 84) if i % 2 else NAVY
        d.polygon(
            [(cx, cy),
             (cx + 760 * math.cos(a0), cy + 760 * math.sin(a0)),
             (cx + 760 * math.cos(a1), cy + 760 * math.sin(a1))],
            fill=colour,
        )

    # Patch rings: gold rim, cream stitch ring, deep field.
    d.ellipse([52, 52, 972, 972], fill=GOLD)
    d.ellipse([78, 78, 946, 946], fill=NAVY)
    for i in range(72):  # stitched dashes
        a = 2 * math.pi * i / 72
        x1, y1 = cx + 424 * math.cos(a), cy + 424 * math.sin(a)
        x2, y2 = cx + 442 * math.cos(a), cy + 442 * math.sin(a)
        d.line([x1, y1, x2, y2], fill=CREAM, width=7)
    d.ellipse([112, 112, 912, 912], fill=DEEP)

    # Horizon bands (retro-futurist stripes) clipped to the field.
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).ellipse([112, 112, 912, 912], fill=255)
    bands = Image.new("RGB", (S, S), DEEP)
    bd = ImageDraw.Draw(bands)
    for y, colour in [(640, TEAL), (682, (22, 110, 130)),
                      (724, CORAL), (766, GOLD)]:
        bd.rectangle([0, y, S, y + 26], fill=colour)
    img.paste(bands, (0, 0), mask)
    d = ImageDraw.Draw(img)
    d.ellipse([112, 112, 912, 912], outline=CREAM, width=6)

    # Stars.
    for x, y, r in [(250, 250, 20), (770, 230, 24), (700, 360, 15),
                    (300, 410, 14), (820, 470, 16), (205, 540, 15)]:
        star(d, x, y, r, CREAM)

    # Crescent moon, clear of the title lettering above it.
    d.ellipse([706, 238, 826, 358], fill=CREAM)
    d.ellipse([748, 224, 858, 346], fill=DEEP)

    # Orbit ring sweeping around the operator.
    d.arc([212, 300, 812, 700], start=200, end=520, fill=GOLD, width=14)
    ox, oy = 238, 612
    d.ellipse([ox - 26, oy - 26, ox + 26, oy + 26], fill=CORAL,
              outline=CREAM, width=6)

    # Robot operator: antenna, head, glowing eyes, shoulders.
    d.line([512, 300, 512, 372], fill=CREAM, width=16)
    d.ellipse([486, 262, 538, 314], fill=CORAL, outline=CREAM, width=6)
    d.rounded_rectangle([356, 368, 668, 640], radius=72, fill=CREAM)
    d.rounded_rectangle([386, 398, 638, 560], radius=52, fill=NAVY)
    for ex in (462, 562):  # eyes: two bright night-shift lamps
        d.ellipse([ex - 34, 446, ex + 34, 514], fill=GOLD)
        d.ellipse([ex - 14, 466, ex + 14, 494], fill=NAVY)
    d.arc([462, 486, 562, 566], start=15, end=165, fill=TEAL, width=13)
    for sx in (322, 668):  # ear dials
        d.rounded_rectangle([sx, 452, sx + 34, 548], radius=14, fill=TEAL)
    d.polygon([(392, 640), (632, 640), (700, 792), (324, 792)], fill=TEAL)
    d.polygon([(470, 640), (554, 640), (580, 792), (444, 792)], fill=NAVY)
    star(d, 512, 712, 34, GOLD)

    # Lettering: crisp, correctly spelled, patch-sized.
    centred(d, 152, "NIGHT SHIFT", font(BOLD, 58), CREAM, tracking=8)
    d.rounded_rectangle([262, 788, 762, 868], radius=22, fill=CORAL)
    centred(d, 802, "OPERATOR", font(BOLD, 54), WHITE, tracking=14)
    # Small duty label on its own navy plaque, clear of the stitching.
    d.rounded_rectangle([322, 878, 702, 920], radius=18, fill=NAVY,
                        outline=GOLD, width=4)
    centred(d, 887, "AUTONOMOUS  •  ON DUTY",
            font(MONO, 24), CREAM, tracking=1)

    img.save("art.png", optimize=True)
    print("art.png written")


if __name__ == "__main__":
    main()
