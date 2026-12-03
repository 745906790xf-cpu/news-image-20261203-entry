#!/usr/bin/env python3
"""Render the 3 December 2026 world-news front page (1024x1024 PNG).

Draws a newspaper front page with Pillow only: masthead, lead story with a
flat illustration of Kim Jong Un's armoured train arriving in Beijing, a
day-in-numbers strip, six story cards with small drawn icons, and an "also
today" footer. Every headline was checked against wire and press reports
dated 3 December 2026 (AP, Reuters, The Manila Times, ABC News, Times of
India, Agence France-Presse).
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (246, 241, 230)
INK = (26, 26, 26)
NAVY = (22, 35, 63)
RED = (179, 38, 30)
GOLD = (201, 162, 39)
GREY = (90, 90, 90)
CARD = (255, 255, 255)
LINE = (180, 172, 156)
SEA = (38, 90, 130)
SKY = (214, 231, 240)
GREEN = (28, 96, 58)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)
SANS = lambda s: font("DejaVuSans.ttf", s)


def wrap(draw, text, fnt, width):
    """Greedy word wrap returning a list of lines fitting width pixels."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, lines, x, y, fnt, fill, leading):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


# ---------------------------------------------------------------- icons
def icon_ship(d, x, y, s):
    # cargo ship on waves, inside an s x s box at (x, y)
    d.polygon([(x + 6, y + s * 0.62), (x + s - 6, y + s * 0.62),
               (x + s - 16, y + s * 0.86), (x + 16, y + s * 0.86)], fill=NAVY)
    d.rectangle([x + 22, y + 14, x + 40, y + s * 0.60], fill=RED)
    d.rectangle([x + 44, y + 22, x + 62, y + s * 0.60], fill=GOLD)
    d.rectangle([x + 66, y + 30, x + s - 18, y + s * 0.60], fill=SEA)
    d.rectangle([x + s - 16, y + 26, x + s - 8, y + s * 0.60], fill=INK)
    for wy in (y + s * 0.90, y + s * 0.96):
        d.arc([x + 4, wy - 4, x + s - 4, wy + 8], 0, 180, fill=SEA, width=3)


def icon_rocket(d, x, y, s):
    # rocket rising past two stars
    cx = x + s / 2
    d.polygon([(cx - 13, y + s * 0.62), (cx, y + 8), (cx + 13, y + s * 0.62)],
              fill=RED)
    d.rectangle([cx - 13, y + s * 0.55, cx + 13, y + s * 0.78], fill=CARD,
                outline=INK)
    d.ellipse([cx - 7, cy := y + s * 0.22, cx + 7, y + s * 0.22 + 14],
              fill=SKY, outline=INK)
    d.polygon([(cx - 13, y + s * 0.60), (cx - 26, y + s * 0.82),
               (cx - 13, y + s * 0.74)], fill=NAVY)
    d.polygon([(cx + 13, y + 0.60 * s), (cx + 26, y + s * 0.82),
               (cx + 13, y + s * 0.74)], fill=NAVY)
    d.polygon([(cx - 8, y + s * 0.78), (cx + 8, y + s * 0.78),
               (cx + 3, y + s * 0.95), (cx - 3, y + s * 0.95)], fill=GOLD)
    for sx, sy in ((x + 6, y + 10), (x + s - 12, y + 30)):
        d.text((sx, sy), "*", font=SANS_B(18), fill=GOLD)


def icon_money(d, x, y, s):
    # banknote with a dollar sign
    d.rectangle([x + 4, y + s * 0.30, x + s - 4, y + s * 0.72], fill=GREEN,
                outline=INK)
    d.ellipse([x + s / 2 - 17, y + s * 0.34, x + s / 2 + 17, y + s * 0.68],
              outline=(255, 255, 255), width=3)
    d.text((x + s / 2, y + s * 0.36), "$", font=SANS_B(30),
           fill=(255, 255, 255), anchor="ma")


def icon_star(d, x, y, s):
    # five-pointed gold star
    cx, cy, r = x + s / 2, y + s / 2, s * 0.44
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + math.pi * i / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=GOLD, outline=INK)


def icon_thermo(d, x, y, s):
    # thermometer, mercury high
    cx = x + s / 2
    d.rectangle([cx - 7, y + 8, cx + 7, y + s * 0.62], fill=CARD, outline=INK)
    d.ellipse([cx - 16, y + s * 0.58, cx + 16, y + s * 0.90], fill=RED,
              outline=INK)
    d.rectangle([cx - 4, y + s * 0.30, cx + 4, y + s * 0.66], fill=RED)
    for ty in (y + 22, y + 34, y + 46):
        d.line([cx + 7, ty, cx + 15, ty], fill=INK, width=2)


def icon_rain(d, x, y, s):
    # storm cloud over rain
    d.ellipse([x + 8, y + 12, x + 44, y + 42], fill=NAVY)
    d.ellipse([x + 26, y + 4, x + 66, y + 38], fill=NAVY)
    d.ellipse([x + 48, y + 14, x + s - 8, y + 44], fill=NAVY)
    d.rectangle([x + 10, y + 32, x + s - 10, y + 44], fill=NAVY)
    for i, rx in enumerate((x + 16, x + 38, x + 60)):
        d.line([rx, y + 56, rx - 6, y + 74], fill=SEA, width=4)
        d.line([rx + 2, y + 56, rx - 4, y + 74], fill=SEA, width=2)


def lead_scene(d, x, y, w, h):
    """Flat illustration: Kim's armoured train arriving in Beijing."""
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    d.ellipse([x + w - 70, y + 10, x + w - 18, y + 62], fill=(244, 196, 66))
    # skyline: towers and a pavilion with upturned-eave roofs
    d.rectangle([x + 8, y + h * 0.34, x + 44, y + h * 0.72], fill=NAVY)
    d.rectangle([x + 52, y + h * 0.44, x + 84, y + h * 0.72], fill=NAVY)
    d.rectangle([x + w - 96, y + h * 0.30, x + w - 60, y + h * 0.72],
                fill=NAVY)
    d.rectangle([x + w - 52, y + h * 0.46, x + w - 14, y + h * 0.72],
                fill=NAVY)
    # pavilion: columns, red roof with upturned eaves
    px, pw = x + w / 2 - 78, 156
    d.rectangle([px + 8, y + h * 0.52, px + pw - 8, y + h * 0.72], fill=RED)
    d.polygon([(px - 8, y + h * 0.54), (px + pw / 2, y + h * 0.36),
               (px + pw + 8, y + h * 0.54), (px + pw - 10, y + h * 0.46),
               (px + 10, y + h * 0.46)], fill=GOLD)
    for col in range(4):
        cx0 = px + 20 + col * 38
        d.rectangle([cx0, y + h * 0.56, cx0 + 8, y + h * 0.72], fill=CARD)
    # flags on the pavilion
    d.line([px + pw / 2, y + h * 0.36, px + pw / 2, y + h * 0.20], fill=INK,
           width=3)
    d.polygon([(px + pw / 2, y + h * 0.20), (px + pw / 2 + 22, y + h * 0.24),
               (px + pw / 2, y + h * 0.28)], fill=RED)
    # the train: dark-green carriages with lit windows and a red star
    ty = y + h * 0.74
    d.rectangle([x + 6, ty, x + w - 6, ty + 42], fill=GREEN)
    d.rectangle([x + 6, ty, x + w - 6, ty + 10], fill=(18, 66, 40))
    for wx in range(x + 16, x + w - 30, 34):
        d.rectangle([wx, ty + 15, wx + 22, ty + 30], fill=(255, 238, 170))
    d.polygon([(x + w / 2, ty + 10), (x + w / 2 + 4, ty + 18),
               (x + w / 2 + 12, ty + 18), (x + w / 2 + 6, ty + 24),
               (x + w / 2 + 9, ty + 32), (x + w / 2, ty + 27),
               (x + w / 2 - 9, ty + 32), (x + w / 2 - 6, ty + 24),
               (x + w / 2 - 12, ty + 18), (x + w / 2 - 4, ty + 18)],
              fill=RED)
    # tracks
    d.line([x + 4, ty + 52, x + w - 4, ty + 52], fill=INK, width=4)
    d.line([x + 4, ty + 62, x + w - 4, ty + 62], fill=INK, width=4)
    for tx in range(x + 10, x + w - 10, 26):
        d.line([tx, ty + 50, tx, ty + 64], fill=INK, width=3)
    d.text((x + 10, y + 8), "BEIJING", font=SANS_B(15), fill=RED)


# ---------------------------------------------------------------- page
def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W - 1, H - 1], outline=NAVY, width=6)

    # masthead
    d.rectangle([6, 6, W - 7, 118], fill=NAVY)
    d.text((W // 2, 16), "THE WORLD TODAY", font=SERIF_B(62),
           fill=(255, 255, 255), anchor="ma")
    d.line([60, 92, W - 60, 92], fill=GOLD, width=2)
    d.text((W // 2, 96), "THURSDAY, 3 DECEMBER 2026  ·  ONE DAY IN WORLD NEWS",
           font=SANS_B(20), fill=GOLD, anchor="ma")

    # lead story
    lx, ly, lw, lh = 24, 134, W - 48, 300
    d.rectangle([lx, ly, lx + lw, ly + lh], fill=CARD, outline=NAVY, width=2)
    d.rectangle([lx, ly, lx + 10, ly + lh], fill=RED)
    tx = lx + 28
    d.text((tx, ly + 16), "BEIJING  ·  LEAD STORY", font=SANS_B(19),
           fill=RED)
    d.text((tx, ly + 46), "KIM IN BEIJING", font=SERIF_B(46), fill=INK)
    d.text((tx, ly + 96), "AFTER 15 YEARS", font=SERIF_B(46), fill=INK)
    deck = ("Kim Jong Un arrives by armoured train for his first state "
            "visit to China in 15 years. Xi Jinping pledges 'steadfast "
            "support' as the two agree to tighten ties.")
    draw_lines(d, wrap(d, deck, SANS(21), 560), tx, ly + 158, SANS(21),
               (60, 60, 60), 27)
    d.text((tx, ly + 262), "AP  ·  BEIJING", font=SANS_B(15), fill=GREY)
    lead_scene(d, lx + lw - 330, ly + 22, 306, 256)

    # day in numbers
    stats = [
        ("224", "migrant boat sinks\noff Mauritania"),
        ("$1.5tn", "Trump's military\nbudget ask"),
        ("7.5", "Aleutian quake;\ntsunami warning"),
        ("41", "elephants die of\nthirst in Botswana"),
        ("24", "killed in Myanmar\nbus crash"),
    ]
    sy, sh, gap = 448, 74, 10
    bw = (W - 48 - gap * 4) // 5
    for i, (num, label) in enumerate(stats):
        bx = 24 + i * (bw + gap)
        d.rectangle([bx, sy, bx + bw, sy + sh], fill=CARD, outline=LINE,
                    width=1)
        d.text((bx + bw // 2, sy + 6), num, font=SERIF_B(27), fill=RED,
               anchor="ma")
        ly2 = sy + 38
        for line in label.split("\n"):
            d.text((bx + bw // 2, ly2), line, font=SANS(13), fill=INK,
                   anchor="ma")
            ly2 += 15

    # section header
    d.line([24, 536, 380, 536], fill=NAVY, width=2)
    d.line([644, 536, W - 24, 536], fill=NAVY, width=2)
    d.rectangle([372, 522, 652, 552], fill=PAPER)
    d.text((512, 528), "THE DAY IN BRIEF", font=SANS_B(20), fill=NAVY,
           anchor="ma")

    cards = [
        ("SPACE", "China tested a space weapon",
         "Reuters: China tried out a new space weapon in low Earth orbit "
         "in October, U.S. officials say.",
         icon_rocket),
        ("USA", "Trump seeks $1.5tn budget",
         "The president urges Congress to approve the huge military "
         "budget; he also authorises U.S. aid to Syria.",
         icon_money),
        ("TRIBUTES", "Two legends die on one day",
         "Berkshire announces Buffett's death at 96; Caine dies at home "
         "in London at 93. Tributes pour in for both.",
         icon_star),
        ("CLIMATE", "November first month past 2°C",
         "November becomes the first month with temperatures more than "
         "2°C above the pre-industrial level.",
         icon_thermo),
        ("MIGRANTS", "224 dead as boat sinks",
         "A migrant boat sinks off the Mauritanian coast; 224 people are "
         "dead in one of the year's worst wrecks.",
         icon_ship),
        ("CALIFORNIA", "California floods and mudslides",
         "Extreme rainfall slams Southern California, bringing "
         "life-threatening flash floods and mudslides.",
         icon_rain),
    ]
    cw, chh, cgap = 488, 112, 8
    cx0, cy0 = 24, 552
    for i, (kicker, head, deck_text, icon) in enumerate(cards):
        cx = cx0 + (i % 2) * (cw + cgap)
        cy = cy0 + (i // 2) * (chh + cgap)
        d.rectangle([cx, cy, cx + cw, cy + chh], fill=CARD, outline=LINE,
                    width=1)
        icon(d, cx + 12, cy + 12, 84)
        tx2 = cx + 108
        d.text((tx2, cy + 10), kicker, font=SANS_B(15), fill=RED)
        hlines = wrap(d, head, SANS_B(20), cw - 122)[:2]
        hy = cy + 30
        for line in hlines:
            d.text((tx2, hy), line, font=SANS_B(20), fill=INK)
            hy += 22
        deck_y = hy + 2
        dlines = wrap(d, deck_text, SANS(15), cw - 122)
        max_deck = max(1, (chh - (deck_y - cy) - 2) // 18)
        draw_lines(d, dlines[:max_deck], tx2, deck_y, SANS(15),
                   (70, 70, 70), 18)

    # footer: also today
    fy = 912
    d.line([24, fy, W - 24, fy], fill=NAVY, width=2)
    d.text((24, fy + 10), "ALSO TODAY", font=SANS_B(17), fill=NAVY)
    also = ("Senate passes Epstein-files bill  ·  BBC reviews "
            "Israel-Palestine coverage  ·  UN: Israel committed war crimes "
            "in Lebanon  ·  6.8 quake rattles Mexico  ·  India expands "
            "parliament to 850 seats")
    draw_lines(d, wrap(d, also, SANS(17), W - 48), 24, fy + 36, SANS(17),
               INK, 22)
    d.line([24, 996, W - 24, 996], fill=LINE, width=1)
    d.text((W // 2, 1002),
           "Sources: AP, Reuters, The Manila Times, ABC News, Times of "
           "India  ·  The World Today, Thursday 3 December 2026",
           font=SANS(13), fill=GREY, anchor="ma")

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "poster.png")
    img.save(out, "PNG", optimize=True)
    print(f"wrote {out} ({os.path.getsize(out)} bytes, {img.size})")


if __name__ == "__main__":
    main()
