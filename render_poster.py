#!/usr/bin/env python3
"""Draw the front page of THE WORLD TODAY for Thursday 3 December 2026.

A single deterministic image (1024x1024 PNG) summing up the day's world
news: a newspaper front page. No network, no randomness, no timestamps
in the output, so two runs write identical bytes.

Layout, top to bottom:
  masthead  ->  lead story (Kim Jong Un in Beijing, with a drawn train)
  stat strip -> six story cards (2 columns x 3 rows) -> footer furniture
"""

import os
import textwrap

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 36

PAPER = (247, 243, 234)
INK = (22, 22, 22)
SOFT_INK = (70, 70, 70)
RULE = (22, 22, 22)
RED = (172, 32, 32)
CARD_BG = (255, 255, 255)
SKY = (214, 226, 235)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
SERIF = lambda s: font("DejaVuSerif.ttf", s)
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)
SANS = lambda s: font("DejaVuSans.ttf", s)


def wrap(draw, text, fnt, max_width):
    """Greedy word wrap measured in pixels; returns a list of lines."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_centered(draw, y, text, fnt, fill=INK, x0=0, x1=W):
    w = draw.textlength(text, font=fnt)
    draw.text(((x0 + x1 - w) / 2, y), text, font=fnt, fill=fill)
    return y + fnt.size + 4


def rule(draw, y, x0=MARGIN, x1=W - MARGIN, width=2):
    draw.line([(x0, y), (x1, y)], fill=RULE, width=width)
    return y + width


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # Outer frame.
    d.rectangle([10, 10, W - 11, H - 11], outline=INK, width=3)
    d.rectangle([16, 16, W - 17, H - 17], outline=INK, width=1)

    y = 30

    # ---- Masthead ----
    y = draw_centered(d, y, "THE WORLD TODAY", SERIF_B(68))
    y = draw_centered(
        d, y + 2, "THURSDAY, 3 DECEMBER 2026  ·  ONE PAGE, THE WHOLE WORLD",
        SANS_B(17), fill=SOFT_INK)
    y = rule(d, y + 8, width=4)
    y = rule(d, y + 3, width=1)

    # ---- Lead story ----
    y += 10
    d.text((MARGIN, y), "LEAD STORY", font=SANS_B(16), fill=RED)
    y += 24
    for line in wrap(d, "KIM IN BEIJING", SERIF_B(64), W - 2 * MARGIN):
        d.text((MARGIN, y), line, font=SERIF_B(64), fill=INK)
        y += 70
    deck = ("Kim Jong Un arrives by armoured train on his first state visit "
            "to China in 15 years, as Beijing rolls out the red carpet.")
    for line in wrap(d, deck, SERIF(24), W - 2 * MARGIN):
        d.text((MARGIN, y), line, font=SERIF(24), fill=SOFT_INK)
        y += 32
    y += 6

    # Drawn scene: skyline behind an armoured train.
    scene_x0, scene_x1 = MARGIN, W - MARGIN
    scene_y0, scene_y1 = y, y + 132
    d.rectangle([scene_x0, scene_y0, scene_x1, scene_y1], fill=SKY,
                outline=INK, width=2)
    # Skyline blocks.
    base = scene_y1
    for bx, bw, bh in [(52, 70, 62), (140, 46, 88), (204, 84, 52),
                       (640, 60, 78), (716, 88, 56), (820, 52, 92)]:
        d.rectangle([scene_x0 + bx, base - bh, scene_x0 + bx + bw, base],
                    fill=(58, 74, 88))
        for wx in range(scene_x0 + bx + 8, scene_x0 + bx + bw - 6, 16):
            for wy in range(base - bh + 8, base - 10, 16):
                d.rectangle([wx, wy, wx + 6, wy + 8], fill=(240, 220, 130))
    # Train: dark green armoured cars on a track.
    ty0, ty1 = base - 46, base - 8
    for cx in (300, 420, 540):
        d.rectangle([cx, ty0, cx + 108, ty1], fill=(38, 68, 48),
                    outline=INK, width=2)
        for wx in range(cx + 12, cx + 100, 26):
            d.rectangle([wx, ty0 + 10, wx + 16, ty0 + 24],
                        fill=(240, 220, 130))
    d.rectangle([scene_x0 + 8, ty1, scene_x1 - 8, ty1 + 4], fill=INK)
    for wx in range(scene_x0 + 40, scene_x1 - 40, 48):
        d.ellipse([wx, ty1 - 6, wx + 12, ty1 + 6], fill=INK)
    d.text((scene_x0 + 12, scene_y0 + 8), "THE ARMOURED TRAIN ARRIVES",
           font=SANS_B(15), fill=(40, 50, 60))
    y = scene_y1 + 14
    y = rule(d, y, width=1)

    # ---- Stat strip: four numbers we can label truthfully ----
    y += 10
    stats = [
        ("$1.5tn", "US defence budget sought"),
        ("15 yrs", "since Kim's last state visit"),
        ("96 & 93", "Buffett & Caine, same day"),
        ("2°C", "November warming, a first"),
    ]
    col_w = (W - 2 * MARGIN) // 4
    for i, (num, label) in enumerate(stats):
        cx0 = MARGIN + i * col_w
        cx1 = cx0 + col_w
        if i:
            d.line([(cx0, y), (cx0, y + 52)], fill=SOFT_INK, width=1)
        d.text(((cx0 + cx1 - d.textlength(num, font=SERIF_B(30))) / 2, y),
               num, font=SERIF_B(30), fill=RED)
        d.text(((cx0 + cx1 - d.textlength(label, font=SANS(13))) / 2,
                y + 36), label, font=SANS(13), fill=SOFT_INK)
    y += 58
    y = rule(d, y, width=1)

    # ---- Six story cards, 2 columns x 3 rows ----
    cards = [
        ("SPACE", "China tests a space weapon",
         "Beijing's latest orbital test draws warnings from rivals."),
        ("WASHINGTON", "Trump seeks $1.5tn defence budget",
         "The largest US military budget request ever tabled."),
        ("OBITUARIES", "Buffett, 96, and Caine, 93, die on the same day",
         "Two giants of money and the movies go within hours."),
        ("CLIMATE", "November is the first month past 2°C",
         "Global warming crosses a symbolic line."),
        ("MIGRATION", "Mauritania boat disaster",
         "A migrant boat capsizes off the Mauritanian coast."),
        ("WEATHER", "California floods force evacuations",
         "An atmospheric river soaks the state."),
    ]
    y += 12
    card_w = (W - 2 * MARGIN - 16) // 2
    card_h = 110
    for row in range(3):
        row_y = y + row * (card_h + 10)
        for col in range(2):
            kicker, head, deck = cards[row * 2 + col]
            x0 = MARGIN + col * (card_w + 16)
            x1 = x0 + card_w
            d.rectangle([x0, row_y, x1, row_y + card_h], fill=CARD_BG,
                        outline=INK, width=1)
            d.text((x0 + 12, row_y + 10), kicker, font=SANS_B(14), fill=RED)
            hy = row_y + 32
            for line in wrap(d, head, SERIF_B(20), card_w - 24):
                d.text((x0 + 12, hy), line, font=SERIF_B(20), fill=INK)
                hy += 25
            for line in wrap(d, deck, SANS(14), card_w - 24):
                d.text((x0 + 12, hy + 2), line, font=SANS(14), fill=SOFT_INK)
                hy += 18
    y += 3 * (card_h + 10) + 4

    # ---- Footer furniture ----
    y = rule(d, y, width=1)
    y += 8
    y = draw_centered(
        d, y, "INSIDE: SPACE · WASHINGTON · OBITUARIES · CLIMATE · "
              "MIGRATION · WEATHER",
        SANS_B(14), fill=SOFT_INK)
    y = draw_centered(
        d, y + 2, "All stories checked against wire reports, 3 December 2026  ·  "
                  "THE WORLD TODAY",
        SANS(13), fill=SOFT_INK)

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "poster.png")
    img.save(out, format="PNG")
    print("wrote", out)


if __name__ == "__main__":
    main()
