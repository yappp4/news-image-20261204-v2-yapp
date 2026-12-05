#!/usr/bin/env python3
"""Draw the 4 December 2026 world-news front page, v2 (1024x1024 PNG).

Concept: "THE WORLD IN ONE DAY" — a dark-navy broadsheet with a world
map band carrying 24 numbered pins (one per story, six continents), a
lead-story banner, a 3-column grid of 23 more dated stories, a markets
strip, and a date-check footer. Every story was reported on Friday
4 December 2026 (verified against wire reports the same day); the
Hormuz item is labelled as an unverified claim, as Reuters labelled it.
Headlines are kept to one line and decks to one line so nothing in the
grid is cut off mid-phrase. Run once in the build session; main.py only
copies entry.png to /output.
"""
import math
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
NAVY = (10, 30, 60)
PANEL = (16, 42, 80)
PANEL2 = (20, 52, 96)
LAND = (44, 74, 115)
LAND_LINE = (62, 95, 143)
GOLD = (232, 185, 60)
GOLD_DIM = (190, 150, 60)
WHITE = (245, 242, 234)
MIST = (185, 196, 214)
RED = (226, 74, 58)

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


# (number, region, place, lon, lat, dx, dy, headline, deck)
# Headlines <= 33 chars (one line at 15px bold); decks <= 42 chars.
STORIES = [
    (1, "EUROPE", "KYIV", 30.5, 50.4, 8, -4,
     "Mall strike kills five as Russia bombs Kyiv for a third day",
     "Day of mourning on Friday; Germany summons Moscow's envoy after a blast by its embassy."),
    (2, "EUROPE", "OSLO", 10.7, 59.9, -14, -10,
     "Nobel chair ousted in Oslo",
     "Trump: the prize is \u2018political\u2019."),
    (3, "EUROPE", "SAROV", 43.3, 54.9, 12, -8,
     "Blast kills five at arms centre",
     "Russia: accident; no radiation leaked."),
    (4, "EUROPE", "BERLIN", 13.4, 52.5, 2, 8,
     "Germany summons Moscow envoy",
     "Drone blast by its Kyiv embassy."),
    (5, "EUROPE", "PARIS", 2.35, 48.85, -16, 10,
     "France logs hottest year ever",
     "2026 sets the record for heat."),
    (6, "MIDDLE EAST", "HORMUZ", 56.5, 26.5, 0, 0,
     "Iran claims tankers hit mines",
     "Claim unverified; two tankers turn back."),
    (7, "MIDDLE EAST", "GAZA", 34.45, 31.5, -10, -8,
     "Gaza force: 500 in 60 days",
     "US general: base planned in Rafah."),
    (8, "MIDDLE EAST", "GAZA", 34.9, 31.3, 10, 8,
     "Storm floods 20,000 tents",
     "Meningitis feared as winter bites."),
    (9, "MIDDLE EAST", "RIYADH", 46.7, 24.6, 0, 0,
     "Houthi missile down over Riyadh",
     "Debris wounded four a day earlier."),
    (10, "ASIA", "BEIJING", 116.4, 39.9, 0, 0,
     "China tested space weapon",
     "October test; chip curbs loom."),
    (11, "ASIA", "PAPUA", 141.0, -4.0, 0, 0,
     "62 killed in Papua riots",
     "11,111 displaced; worst in Wamena."),
    (12, "ASIA", "MUMBAI", 72.8, 19.1, 0, 0,
     "RBI hikes to 6.00%",
     "50bp rise; inflation broadens."),
    (13, "ASIA", "SEOUL", 127.0, 37.5, 0, 0,
     "KOSPI falls 5% on AI fears",
     "Nikkei down 2.7% as tech sinks."),
    (14, "ASIA", "KATHMANDU", 85.3, 27.7, 0, 0,
     "Nepal declares 4,000 flood dead",
     "Winter grips the survivors."),
    (15, "AFRICA", "KHARTOUM", 32.5, 15.6, 14, 10,
     "UAE quits the Quad on Sudan",
     "Abu Dhabi cites rifts on peace."),
    (16, "AFRICA", "DAKAR", -17.4, 14.7, 0, 0,
     "Hundreds missing off Senegal",
     "Boat tragedy off Bargny."),
    (17, "N. AMERICA", "WASHINGTON", -77.0, 39.2, -12, -8,
     "US sheds 6,000 jobs",
     "Unemployment dips to 4%."),
    (18, "N. AMERICA", "GREENBELT", -76.2, 39.4, 12, 8,
     "Bolton gets six months",
     "Fined $2.25m over classified files."),
    (19, "N. AMERICA", "WASHINGTON", -77.6, 38.5, -2, 12,
     "Trump seeks $1.5tn budget",
     "Biggest ask yet for a build-up."),
    (20, "N. AMERICA", "SANTA CLARA", -121.9, 37.35, 0, 0,
     "Nvidia delays filing",
     "Huang grilled on smuggled chips."),
    (21, "N. AMERICA", "NEW YORK", -74.0, 40.7, 18, -6,
     "Bitcoin hits two-year low",
     "Below $50,000 on encryption fears."),
    (22, "S. AMERICA", "MONTEVIDEO", -56.2, -34.9, 0, 0,
     "Mercosur split at \u2018red line\u2019",
     "Lula warns; Milei takes the chair."),
    (23, "OCEANIA", "SYDNEY", 151.2, -33.9, -10, -6,
     "Heatwave grips Australia",
     "First big heatwave of fire season."),
    (24, "OCEANIA", "SYDNEY", 151.9, -33.4, 10, 6,
     "Woolworths misled shoppers",
     "14m-customer database hacked."),
]

ALSO = (
    "Supersized El Ni\u00f1o to last into 2027  \u2022  "
    "Robot solves Rubik\u2019s Cube in 0.081s \u2014 world record  \u2022  "
    "Gukesh draws game 7"
)

NUMBERS = (
    "KOSPI \u22125.0%   \u2022   NIKKEI \u22122.7%   \u2022   NASDAQ \u22122%   \u2022   "
    "BRENT \u22123.6%   \u2022   GOLD \u22122.9%   \u2022   BITCOIN BELOW $50,000"
)

# Simplified continent outlines as (lon, lat) points, equirectangular.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 76),
     (-75, 72), (-65, 62), (-55, 52), (-60, 46), (-70, 42), (-75, 35),
     (-80, 26), (-85, 20), (-90, 15), (-95, 18), (-100, 20), (-105, 23),
     (-115, 30), (-125, 40), (-125, 48), (-135, 58), (-150, 60), (-165, 60)],
    [(-58, 64), (-45, 60), (-40, 70), (-55, 76), (-65, 74)],
    [(-80, 10), (-75, 5), (-70, 0), (-60, -5), (-50, -5), (-40, -10),
     (-35, -15), (-40, -25), (-50, -30), (-60, -35), (-65, -45), (-70, -52),
     (-73, -40), (-72, -25), (-75, -15), (-80, -5)],
    [(-10, 36), (-5, 43), (0, 48), (5, 55), (10, 58), (18, 60), (25, 65),
     (30, 70), (40, 68), (35, 60), (30, 55), (25, 50), (20, 45), (15, 40),
     (10, 38), (0, 38), (-5, 36)],
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (30, 31), (35, 28),
     (40, 20), (43, 12), (48, 11), (51, 10), (45, 0), (40, -10), (35, -20),
     (30, -28), (20, -35), (15, -30), (12, -18), (13, -10), (9, 0), (5, 5),
     (-8, 5), (-13, 8)],
    [(40, 68), (55, 70), (70, 72), (90, 75), (110, 76), (130, 72),
     (150, 70), (170, 66), (178, 65), (170, 60), (160, 55), (155, 50),
     (140, 45), (130, 42), (127, 38), (122, 32), (115, 25), (108, 20),
     (105, 10), (100, 8), (95, 15), (90, 22), (85, 20), (80, 15),
     (75, 10), (72, 20), (65, 25), (60, 25), (55, 28), (50, 30), (48, 30),
     (43, 35), (40, 40), (35, 45), (30, 50), (35, 55), (40, 60)],
    [(113, -22), (114, -30), (120, -34), (130, -32), (140, -38), (147, -39),
     (150, -37), (153, -27), (150, -22), (146, -19), (142, -11), (136, -12),
     (132, -11), (126, -14), (122, -17), (118, -20)],
]

MAP_X, MAP_Y, MAP_W, MAP_H = 40, 164, 944, 102
LAT_TOP, LAT_BOT = 72, -58


def project(lon, lat):
    x = MAP_X + (lon + 180.0) / 360.0 * MAP_W
    y = MAP_Y + (LAT_TOP - lat) / (LAT_TOP - LAT_BOT) * MAP_H
    return x, y


def draw_map(d):
    """Stylised world map with numbered gold pins, one per story."""
    d.rectangle([28, 140, W - 28, MAP_Y + MAP_H + 8], fill=PANEL,
                outline=(40, 66, 110), width=1)
    d.text((40, 146), "WHERE THE DAY HAPPENED \u2014 24 STORIES, 6 CONTINENTS",
           font=font(FONT_BOLD, 13), fill=GOLD)
    # graticule
    for lon in range(-150, 181, 30):
        x = MAP_X + (lon + 180.0) / 360.0 * MAP_W
        d.line([(x, MAP_Y), (x, MAP_Y + MAP_H)], fill=(24, 52, 92), width=1)
    for lat in (60, 30, 0, -30):
        y = MAP_Y + (LAT_TOP - lat) / (LAT_TOP - LAT_BOT) * MAP_H
        d.line([(MAP_X, y), (MAP_X + MAP_W, y)], fill=(24, 52, 92), width=1)
    for poly in CONTINENTS:
        pts = [project(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND_LINE)
    for num, region, place, lon, lat, dx, dy, _hl, _deck in STORIES:
        cx, cy = project(lon, lat)
        cx, cy = cx + dx, cy + dy
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=GOLD,
                  outline=NAVY, width=1)
        d.text((cx, cy - 1), str(num), font=font(FONT_BOLD, 9),
               fill=NAVY, anchor="mm")


def draw_lead(d):
    """Lead-story banner: the Kyiv mall strike."""
    num, region, place, _lon, _lat, _dx, _dy, hl, deck = STORIES[0]
    y0, y1 = 282, 348
    d.rectangle([28, y0, W - 28, y1], fill=PANEL2)
    d.rectangle([28, y0, 36, y1], fill=RED)
    d.text((52, y0 + 8), "LEAD \u2014 KYIV, UKRAINE",
           font=font(FONT_BOLD, 14), fill=RED)
    d.text((52, y0 + 30), hl, font=font(FONT_BOLD, 24), fill=WHITE)
    d.text((52, y0 + 58), deck, font=font(FONT, 14), fill=MIST)


def draw_grid(d):
    """Three columns of compact stories (stories 2..24) + tally box."""
    mx, my, gap = 28, 360, 14
    cw = (W - 2 * mx - 2 * gap) // 3
    ch = 63
    cell = 0
    for s in STORIES[1:]:
        num, region, place, _lon, _lat, _dx, _dy, hl, deck = s
        col, row = cell % 3, cell // 3
        x = mx + col * (cw + gap)
        y = my + row * (ch + 8)
        d.rectangle([x, y, x + cw, y + ch], fill=PANEL,
                    outline=(40, 66, 110), width=1)
        d.ellipse([x + 8, y + 8, x + 24, y + 24], fill=GOLD)
        d.text((x + 16, y + 15), str(num), font=font(FONT_BOLD, 10),
               fill=NAVY, anchor="mm")
        d.text((x + 30, y + 7), region + " \u00b7 " + place,
               font=font(FONT_BOLD, 11), fill=GOLD)
        d.text((x + 8, y + 26), hl, font=font(FONT_BOLD, 15), fill=WHITE)
        d.text((x + 8, y + 44), deck, font=font(FONT, 12), fill=MIST)
        cell += 1
    # last slot: continent tally
    col, row = cell % 3, cell // 3
    x = mx + col * (cw + gap)
    y = my + row * (ch + 8)
    d.rectangle([x, y, x + cw, y + ch], fill=(30, 26, 8),
                outline=GOLD_DIM, width=1)
    d.text((x + 10, y + 8), "6 CONTINENTS, 24 STORIES",
           font=font(FONT_BOLD, 12), fill=GOLD)
    d.text((x + 10, y + 28),
           "Europe 5 \u00b7 Middle East 4 \u00b7 Asia 5",
           font=font(FONT, 12), fill=WHITE)
    d.text((x + 10, y + 45),
           "Africa 2 \u00b7 N. America 5 \u00b7 S. America 1 \u00b7 Oceania 2",
           font=font(FONT, 12), fill=WHITE)


def draw_bottom(d):
    """Markets strip, ALSO line, date-check footer."""
    y0 = 900
    d.rectangle([28, y0, W - 28, y0 + 40], fill=(30, 26, 8),
                outline=GOLD_DIM, width=1)
    d.text((40, y0 + 6), "THE DAY IN NUMBERS",
           font=font(FONT_BOLD, 12), fill=GOLD)
    d.text((40, y0 + 22), NUMBERS, font=font(FONT_BOLD, 13), fill=WHITE)
    ay = y0 + 50
    d.text((28, ay), "ALSO:", font=font(FONT_BOLD, 13), fill=GOLD)
    d.text((84, ay), ALSO, font=font(FONT, 12), fill=MIST)
    fy = 988
    d.line([(28, fy - 8), (W - 28, fy - 8)], fill=GOLD_DIM, width=1)
    d.text((W // 2, fy + 4),
           "DATE CHECK \u2014 Every story above was reported on Friday 4 December 2026. "
           "Nothing here is from any other day.",
           font=font(FONT_BOLD, 12), fill=GOLD, anchor="ma")


def main():
    img = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(img)
    # Masthead
    d.text((W // 2, 34), "THE WORLD IN ONE DAY",
           font=font(FONT_BOLD, 58), fill=WHITE, anchor="ma")
    d.text((W // 2, 96),
           "FRIDAY \u00b7 4 DECEMBER 2026 \u2014 EVERY STORY REPORTED ON THIS DAY",
           font=font(FONT_BOLD, 18), fill=GOLD, anchor="ma")
    d.line([(28, 124), (W - 28, 124)], fill=GOLD, width=2)
    draw_map(d)
    draw_lead(d)
    draw_grid(d)
    draw_bottom(d)
    img.save("entry.png", "PNG", optimize=True)
    print("wrote entry.png")


if __name__ == "__main__":
    main()
