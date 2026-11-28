#!/usr/bin/env python3
"""Build-time renderer for the advent-calendar news image.

Draws entry.png (1024x1024) with Pillow at build time. This script is NOT
run by the entrypoint: main.py is a pure-stdlib copier that ships the
rendered PNG. Run: python3 draw_calendar.py
"""
import textwrap

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = "entry.png"

CREAM = (247, 241, 227)
PAPER = (255, 252, 244)
RED = (122, 31, 31)
RED_DARK = (94, 22, 22)
GREEN = (30, 91, 62)
GREEN_DARK = (20, 66, 44)
GOLD = (217, 164, 65)
GOLD_DARK = (176, 124, 32)
INK = (28, 28, 28)
MUTED = (90, 80, 66)
WHITE = (255, 255, 255)
SLIP_BORDER = (200, 180, 140)

FONT_DIR = "/usr/share/fonts/truetype/dejavu/"
BOLD = FONT_DIR + "DejaVuSans-Bold.ttf"
REG = FONT_DIR + "DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    """Wrap text to fit pixel width, word by word."""
    lines = []
    for para in text.split("\n"):
        words = para.split()
        cur = ""
        for w in words:
            trial = (cur + " " + w).strip()
            if draw.textlength(trial, font=fnt) <= width:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
    return lines


def draw():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)

    # ---- Masthead -------------------------------------------------------
    d.rectangle([0, 0, W, 148], fill=RED)
    d.rectangle([0, 148, W, 154], fill=GOLD)
    f_title = font(BOLD, 62)
    title = "THE WORLD IN ONE IMAGE"
    tw = d.textlength(title, font=f_title)
    d.text(((W - tw) / 2, 22), title, font=f_title, fill=WHITE)
    f_date = font(BOLD, 34)
    date = "Friday 27 November 2026"
    tw = d.textlength(date, font=f_date)
    d.text(((W - tw) / 2, 96), date, font=f_date, fill=GOLD)

    # ---- Advent calendar grid -------------------------------------------
    grid_x0, grid_y0 = 122, 176
    cols, rows = 6, 5
    door_w, door_h = 120, 70
    gap_x, gap_y = 12, 10
    f_num = font(BOLD, 30)
    f_num_big = font(BOLD, 40)
    f_open = font(BOLD, 15)

    for n in range(1, 31):
        col = (n - 1) % cols
        row = (n - 1) // cols
        x = grid_x0 + col * (door_w + gap_x)
        y = grid_y0 + row * (door_h + gap_y)
        if n == 27:
            # Open, glowing door
            d.rectangle([x - 5, y - 5, x + door_w + 5, y + door_h + 5],
                        fill=GOLD_DARK)
            d.rectangle([x, y, x + door_w, y + door_h], fill=GOLD)
            d.rectangle([x, y, x + door_w, y + door_h], outline=WHITE, width=3)
            label = "27"
            tw = d.textlength(label, font=f_num_big)
            d.text((x + (door_w - tw) / 2, y + 8), label,
                   font=f_num_big, fill=RED_DARK)
            d.text((x + 8, y + door_h - 20), "OPEN", font=f_open,
                   fill=RED_DARK)
            # sparkle
            cx, cy = x + door_w - 18, y + 16
            d.line([cx - 8, cy, cx + 8, cy], fill=WHITE, width=3)
            d.line([cx, cy - 8, cx, cy + 8], fill=WHITE, width=3)
        else:
            d.rectangle([x, y, x + door_w, y + door_h], fill=GREEN)
            d.rectangle([x, y, x + door_w, y + door_h],
                        outline=GREEN_DARK, width=2)
            label = str(n)
            tw = d.textlength(label, font=f_num)
            d.text((x + (door_w - tw) / 2, y + 18), label,
                   font=f_num, fill=CREAM)

    # Caption under the calendar
    f_cap = font(REG, 22)
    cap = "Behind door 27: the stories of the day spill out"
    tw = d.textlength(cap, font=f_cap)
    d.text(((W - tw) / 2, grid_y0 + rows * door_h + (rows - 1) * gap_y + 8),
           cap, font=f_cap, fill=MUTED)

    # ---- Story slips -----------------------------------------------------
    stories = [
        ("EU BUDGET STALEMATE",
         "No deal on the 2028\u201334 budget after 12+ hours; 24 states back "
         "a \u20ac45bn loan."),
        ("GULF ATTACKS",
         "Houthi strike on Aramco's Jazan refinery kills one; Kuwait "
         "drone hit kills two."),
        ("RUSSIA'S DRONE BARRAGE",
         "155 drones at Ukraine overnight, 110 downed; 27 places hit; "
         "one killed."),
        ("KIM'S NUCLEAR PUSH",
         "Kim tours nuclear-material factories, urging wider tactical "
         "nuclear deployment."),
        ("GAZA: 10 KILLED",
         "Israeli strikes kill 10, including senior Hamas official "
         "Khaled Abu Nada."),
        ("UK ON WAR FOOTING",
         "100,000 reservists told to prepare for combat; migration "
         "falls to 77,000."),
    ]

    slip_y0 = 636
    slip_w, slip_h = 478, 100
    slip_gap_x, slip_gap_y = 14, 10
    slip_x0 = (W - (2 * slip_w + slip_gap_x)) // 2
    f_head = font(BOLD, 24)
    f_body = font(REG, 20)

    for i, (head, body) in enumerate(stories):
        col = i % 2
        row = i // 2
        x = slip_x0 + col * (slip_w + slip_gap_x)
        y = slip_y0 + row * (slip_h + slip_gap_y)
        d.rectangle([x, y, x + slip_w, y + slip_h], fill=PAPER,
                    outline=SLIP_BORDER, width=2)
        d.rectangle([x, y, x + 8, y + slip_h], fill=RED)
        d.text((x + 20, y + 8), head, font=f_head, fill=RED_DARK)
        lines = wrap(d, body, f_body, slip_w - 32)
        assert len(lines) <= 2, "story body overflows slip: %r -> %r" % (head, lines)
        ly = y + 38
        for line in lines[:2]:
            d.text((x + 20, ly), line, font=f_body, fill=INK)
            ly += 26

    # ---- Footer markets strip -------------------------------------------
    foot_y = 1000 - 24
    d.rectangle([0, 972, W, H], fill=GREEN_DARK)
    f_foot = font(BOLD, 20)
    foot = "MARKETS:  GOLD ~$3,565   \u00b7   BRENT ~$97.71   \u00b7   DOW FUTURES +683"
    tw = d.textlength(foot, font=f_foot)
    d.text(((W - tw) / 2, 980), foot, font=f_foot, fill=CREAM)

    img.save(OUT, format="PNG", optimize=True)
    print("wrote", OUT, img.size)


if __name__ == "__main__":
    draw()
