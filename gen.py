#!/usr/bin/env python3
"""Render the 5 December 2026 world-news sheet (1024x1024) as entry.png."""
import math
import textwrap

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
CREAM = (244, 236, 216)
PAPER = (250, 246, 232)
INK = (24, 28, 38)
NAVY = (14, 32, 56)
TEAL = (10, 74, 78)
RED = (178, 34, 34)
GOLD = (214, 154, 44)
MUTED = (96, 92, 80)
WHITE = (252, 250, 244)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANSB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, xy, text, fnt, fill, width, leading, max_lines=9):
    x, y = xy
    for line in wrap(draw, text, fnt, width)[:max_lines]:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def badge(draw, x, y, num, fill=RED):
    draw.ellipse([x, y, x + 30, y + 30], fill=fill)
    f = font(SANSB, 16)
    s = str(num)
    draw.text((x + 15 - draw.textlength(s, font=f) / 2, y + 6), s, font=f, fill=WHITE)


def pill(draw, x, y, label, fill):
    f = font(SANSB, 10)
    w = draw.textlength(label, font=f) + 14
    draw.rounded_rectangle([x, y, x + w, y + 18], 9, fill=fill)
    draw.text((x + 7, y + 3), label, font=f, fill=WHITE)
    return x + w


# --- little scene pictograms, one motif per pictured story -----------------
def scene(img, box, kind, sky):
    x0, y0, x1, y1 = box
    tile = Image.new("RGB", (x1 - x0, y1 - y0), sky)
    motif(ImageDraw.Draw(tile), (0, 0, x1 - x0, y1 - y0), kind, sky)
    img.paste(tile, (x0, y0))


def motif(draw, box, kind, sky):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=sky)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    ground = y1 - 14
    draw.rectangle([x0, ground, x1, y1], fill=(38, 44, 54))
    if kind == "barrage":
        for i, dx in enumerate((-70, -30, 15, 55)):
            draw.line([cx + dx, y0 + 8, cx + dx + 26, ground - 18], fill=(255, 190, 80), width=3)
            draw.ellipse([cx + dx + 18, ground - 30, cx + dx + 38, ground - 10], fill=(240, 110, 40))
        for dx in (-80, -45, 0, 45, 80):
            draw.rectangle([cx + dx, ground - 34, cx + dx + 22, ground], fill=(52, 60, 78))
    elif kind == "ballot":
        draw.rectangle([cx - 34, y0 + 8, cx + 34, cy + 6], fill=WHITE)
        draw.line([cx - 20, cy - 18, cx - 6, cy - 2], fill=TEAL, width=6)
        draw.line([cx - 6, cy - 2, cx + 22, y0 + 18], fill=TEAL, width=6)
        draw.rectangle([cx - 58, cy + 2, cx + 58, ground], fill=(146, 96, 44))
        draw.rectangle([cx - 34, cy - 4, cx + 34, cy + 4], fill=(30, 30, 30))
        for i, c in enumerate((RED, GOLD, TEAL, NAVY)):
            draw.ellipse([cx - 60 + i * 34, ground - 16, cx - 44 + i * 34, ground], fill=c)
    elif kind == "jet":
        draw.polygon([(cx - 78, cy + 16), (cx + 30, cy - 26), (cx + 82, cy - 34),
                      (cx + 40, cy + 2), (cx + 62, cy + 26), (cx + 18, cy + 18),
                      (cx - 30, cy + 30)], fill=(210, 218, 228))
        draw.polygon([(cx + 8, cy - 16), (cx + 44, cy - 24), (cx + 30, cy - 4)], fill=(70, 130, 190))
        draw.arc([cx - 90, cy - 30, cx + 10, cy + 60], 200, 330, fill=WHITE, width=3)
        draw.ellipse([cx - 96, cy + 34, cx - 78, cy + 52], fill=GOLD)
    elif kind == "missile":
        draw.arc([x0 + 14, y0 - 30, x1 - 30, y1 + 40], 180, 320, fill=(255, 210, 120), width=4)
        draw.polygon([(cx + 34, y0 + 16), (cx + 62, y0 + 34), (cx + 30, y0 + 40)], fill=WHITE)
        draw.ellipse([cx - 66, cy - 6, cx - 18, cy + 34], fill=(245, 140, 50))
        draw.rectangle([cx + 30, ground - 40, cx + 74, ground], fill=(64, 72, 92))
    elif kind == "gavel":
        draw.rectangle([cx - 70, ground - 12, cx + 70, ground], fill=(110, 72, 36))
        draw.line([cx - 56, y0 + 18, cx + 18, cy + 8], fill=(150, 100, 50), width=10)
        draw.rectangle([cx + 2, cy - 16, cx + 58, cy + 14], fill=(120, 78, 40))
        draw.text((cx - 58, y0 + 12), "1961", font=font(SERIF, 30), fill=WHITE)
    elif kind == "tunnel":
        draw.pieslice([cx - 86, y0 + 4, cx + 86, y1 + 60], 180, 360, fill=(70, 74, 84))
        draw.pieslice([cx - 58, y0 + 30, cx + 58, y1 + 44], 180, 360, fill=(26, 24, 28))
        for dx in (-34, 0, 34):
            draw.polygon([(cx + dx, ground), (cx + dx + 12, cy), (cx + dx + 24, ground)],
                         fill=(242, 120, 36))
    elif kind == "mine":
        draw.polygon([(x0 + 8, ground), (cx - 30, y0 + 16), (cx + 46, ground)], fill=(122, 96, 70))
        draw.polygon([(cx + 6, ground), (cx + 66, y0 + 34), (x1 - 8, ground)], fill=(96, 76, 58))
        draw.rectangle([cx - 16, cy + 8, cx + 16, ground], fill=(24, 22, 24))
        draw.line([cx, y0 + 12, cx, cy + 8], fill=GOLD, width=3)
    elif kind == "coin":
        draw.ellipse([cx - 44, y0 + 10, cx + 20, y0 + 74], fill=GOLD, outline=(160, 110, 20), width=4)
        draw.text((cx - 24, y0 + 24), "B", font=font(SERIF, 40), fill=(90, 60, 8))
        pts = [(x0 + 16, cy + 6), (cx - 20, cy - 8), (cx + 16, cy + 14), (x1 - 18, ground - 8)]
        draw.line(pts, fill=RED, width=5)
        draw.polygon([(x1 - 18, ground - 2), (x1 - 36, ground - 16), (x1 - 8, ground - 20)], fill=RED)
    elif kind == "power":
        draw.polygon([(cx + 6, y0 + 8), (cx - 26, cy + 8), (cx - 2, cy + 8),
                      (cx - 14, ground), (cx + 30, cy - 6), (cx + 4, cy - 6)], fill=(250, 205, 60))
        for dx in (-84, 52):
            draw.rectangle([cx + dx, ground - 46, cx + dx + 30, ground], fill=(52, 60, 78))
            draw.rectangle([cx + dx + 6, ground - 38, cx + dx + 13, ground - 30], fill=(90, 96, 110))
    elif kind == "forum":
        draw.pieslice([cx - 62, y0 + 6, cx + 62, cy + 44], 180, 360, fill=(196, 168, 110))
        for dx in (-56, -28, 0, 28, 56):
            draw.rectangle([cx + dx - 5, cy + 2, cx + dx + 5, ground - 4], fill=WHITE)
        draw.rectangle([cx - 72, ground - 10, cx + 72, ground], fill=(150, 126, 82))
    elif kind == "tanker":
        draw.polygon([(x0 + 16, cy + 18), (x1 - 16, cy + 18), (x1 - 40, ground), (x0 + 40, ground)],
                     fill=(44, 52, 68))
        draw.rectangle([cx - 58, cy - 6, cx + 34, cy + 18], fill=(150, 60, 44))
        draw.rectangle([cx + 40, cy - 26, cx + 62, cy + 18], fill=WHITE)
        for dx in (-40, -6, 24):
            draw.polygon([(cx + dx, cy - 4), (cx + dx + 10, cy - 34), (cx + dx + 20, cy - 4)],
                         fill=(242, 130, 40))
    elif kind == "atom":
        for ang in (0, 60, 120):
            pts = []
            for t in range(0, 361, 12):
                r = math.radians(t)
                ex, ey = 62 * math.cos(r), 24 * math.sin(r)
                a = math.radians(ang)
                pts.append((cx + ex * math.cos(a) - ey * math.sin(a),
                            cy + ex * math.sin(a) + ey * math.cos(a)))
            draw.line(pts, fill=(120, 220, 220), width=3)
        draw.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=(250, 220, 90))
    elif kind == "podium":
        draw.polygon([(cx - 40, ground), (cx - 26, cy + 6), (cx + 26, cy + 6), (cx + 40, ground)],
                     fill=(70, 48, 92))
        draw.ellipse([cx - 17, y0 + 14, cx + 17, y0 + 48], fill=(232, 190, 150))
        draw.line([cx + 22, cy - 16, cx + 8, cy + 8], fill=INK, width=4)
        draw.ellipse([cx + 16, cy - 26, cx + 30, cy - 12], fill=RED)


HEROES = [
    (1, "EUROPE · WAR", "Russian barrage hits Kyiv and Kaniv", "barrage", (36, 44, 74),
     "123 drones and 25 cruise missiles overnight; 4 killed.", "CONFIRMED", RED,
     "WHY: heaviest strike of the night."),
    (2, "AFRICA · VOTE", "Gambia votes on Barrow term", "ballot", (22, 92, 74),
     "1.15M voters, 7 candidates, ballots cast as marbles.", "CONFIRMED", TEAL,
     "WHY: marble ballots test Barrow."),
    (3, "MIDDLE EAST · AIR", "US F-16 down off Oman", "jet", (58, 96, 140),
     "Near Hormuz; pilot rescued, cause disputed.", "CLAIM", GOLD,
     "WHY: claim at the oil chokepoint."),
]

CARDS = [
    (4, "GULF · MISSILES", "Houthi missile downed over Riyadh", "missile", (30, 34, 66),
     "Third night; Farasan pier hit, limited damage.", "REPORTED"),
    (5, "USA · JUSTICE", "Fort Hood execution set for 1pm CST", "gavel", (66, 52, 44),
     "Hasan firing squad; first since 1961.", "CONFIRMED"),
    (6, "CHINA · FIRE", "Fujian tunnel truck fire kills 26", "tunnel", (84, 44, 36),
     "Truck blaze inside a tunnel leaves 26 dead.", "CONFIRMED"),
    (7, "PAKISTAN · ATTACK", "Reko Diq mine attack: 5 killed", "mine", (110, 88, 58),
     "~24-30 hostages; 950+ secured.", "REPORTED"),
    (8, "MARKETS · CRYPTO", "Bitcoin slides below $50k", "coin", (40, 48, 84),
     "~$41-45k; quantum/AI fears.", "REPORTED"),
    (9, "UKRAINE · GRID", "All-day power cuts after grid strikes", "power", (34, 40, 62),
     "Homes face a full day without power.", "CONFIRMED"),
    (10, "QATAR · DIPLOMACY", "Doha Forum opens amid Iran-US stalemate", "forum", (96, 78, 52),
     "Araghchi attends as talks stay stuck.", "REPORTED"),
    (11, "UAE · SHIPPING", "Tankers hit and afire off Fujairah", "tanker", (44, 74, 96),
     "Fires reported near the Hormuz approaches.", "REPORTED"),
    (12, "RUSSIA · BLAST", "Sarov explosion kills 5", "atom", (26, 54, 66),
     "Radiation readings reported normal.", "REPORTED"),
    (13, "USA · WHITE HOUSE", "Waltz named press secretary", "podium", (74, 58, 96),
     "New face for the White House briefing room.", "REPORTED"),
]

ALSO = [
    (14, "Qassem protest campaign", "REPORTED"),
    (15, "Artex hack claim; China denies", "CLAIM"),
    (16, "Kaniv dam hit claim, road shut", "CLAIM"),
    (17, "Gambia: 7 chase Barrow", "CONFIRMED"),
    (18, "Marbles for 1.15M voters", "CONFIRMED"),
    (19, "Riyadh: third night of fire", "REPORTED"),
    (20, "Farasan pier: limited damage", "REPORTED"),
    (21, "First such execution since 1961", "CONFIRMED"),
    (22, "Hasan killed 13 in 2009", "CONFIRMED"),
    (23, "Reko Diq: 950+ secured", "REPORTED"),
    (24, "Foreigners among hostages", "REPORTED"),
    (25, "Bitcoin ~$41-45k intraday", "REPORTED"),
    (26, "Quantum/AI fears hit crypto", "REPORTED"),
    (27, "Araghchi, Iran-US stalemate", "REPORTED"),
    (28, "Tanker fires off Fujairah", "REPORTED"),
    (29, "Sarov radiation normal", "REPORTED"),
    (30, "Bolton 6 months — 4 Dec", "DATE CHECK"),
    (31, "US jobs -6,000 — 4 Dec", "DATE CHECK"),
    (32, "Tunisia 23 dead — 4 Dec", "DATE CHECK"),
    (33, "Iran: friendly-fire claim", "CLAIM"),
    (34, "US belief: SAM downed jet", "CLAIM"),
    (35, "Pilot rescued by drone boat", "REPORTED"),
    (36, "Kyiv/Kaniv toll: 4 killed", "CONFIRMED"),
]

KPIS = [("1.15M", "Gambia voters"), ("123", "drones on Kyiv"),
        ("25", "cruise missiles"), ("26", "dead in Fujian"),
        ("5 + ~30", "Reko Diq dead/hostages"), ("1961", "last US military execution"),
        ("3rd", "night over Riyadh")]

PINS = [(1, 31, 50), (2, -16, 13), (3, 57, 26), (4, 47, 25), (5, -98, 31),
        (6, 118, 26), (7, 62, 29), (9, 32, 49), (10, 51, 25), (11, 56, 25),
        (12, 43, 55), (13, -77, 39)]


def draw_map(draw, box):
    x0, y0, x1, y1 = box
    draw.rounded_rectangle(box, 10, fill=(16, 52, 66))
    # dotted continents from coarse lon/lat blobs
    blobs = [(-168, 66, -52, 72), (-125, 49, -66, 24), (-80, 10, -35, -38),
             (-17, 35, 32, -35), (-10, 60, 40, 36), (40, 66, 180, 42),
             (68, 36, 97, 8), (95, 28, 122, 5), (113, -12, 154, -39)]
    for lon0, lat0, lon1, lat1 in blobs:
        lon = lon0
        while lon <= lon1:
            lat = lat1
            while lat <= lat0:
                px = x0 + (lon + 180) / 360 * (x1 - x0)
                py = y0 + (84 - lat) / 150 * (y1 - y0)
                if (int(lon * 7 + lat * 13) % 5) != 0:
                    draw.ellipse([px, py, px + 3, py + 3], fill=(120, 170, 160))
                lat += 7
            lon += 7
    for num, lon, lat in PINS:
        px = x0 + (lon + 180) / 360 * (x1 - x0)
        py = y0 + (84 - lat) / 150 * (y1 - y0)
        draw.ellipse([px - 10, py - 10, px + 10, py + 10], fill=RED, outline=WHITE, width=2)
        f = font(SANSB, 11)
        s = str(num)
        draw.text((px - draw.textlength(s, font=f) / 2, py - 7), s, font=f, fill=WHITE)
    draw.text((x0 + 12, y1 - 26), "WHERE IT HAPPENED · pin = story no.",
              font=font(SANSB, 12), fill=(190, 225, 215))


def main():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)

    # left rail: date, KPIs, date check
    d.rectangle([0, 0, 214, H], fill=NAVY)
    d.rectangle([214, 0, 220, H], fill=GOLD)
    d.text((22, 26), "SATURDAY", font=font(SANSB, 22), fill=GOLD)
    d.text((18, 58), "5 DEC", font=font(SERIF, 52), fill=WHITE)
    d.text((22, 122), "2026", font=font(SERIF, 42), fill=WHITE)
    d.text((22, 186), "THE WORLD IN\nONE DAY", font=font(SANSB, 19), fill=(180, 205, 235))
    d.text((22, 240), "36 STORIES · 13 SHOWN", font=font(SANSB, 13), fill=GOLD)
    y = 276
    for num, label in KPIS:
        d.text((22, y), num, font=font(SERIF, 27), fill=WHITE)
        d.text((22, y + 32), label, font=font(SANS, 13), fill=(175, 198, 226))
        y += 62
    d.rounded_rectangle([16, 716, 198, 856], 10, fill=(24, 48, 80), outline=GOLD, width=2)
    d.text((28, 728), "DATE CHECK", font=font(SANSB, 16), fill=GOLD)
    text_block(d, (28, 752),
               "Bolton sentence, US jobs and Tunisia toll are 4 Dec finals, "
               "kept out of the leads. Hormuz cause and Kaniv dam: CLAIM.",
               font(SANS, 13), WHITE, 158, 17)
    d.text((22, 880), "Sources: wire reports,\nstatus-labelled.\nCONFIRMED / REPORTED\n/ CLAIM on every story.",
           font=font(SANS, 13), fill=(175, 198, 226))
    d.text((22, 972), "b58 edition", font=font(SANSB, 13), fill=GOLD)

    # ticker
    d.rectangle([220, 0, W, 36], fill=RED)
    d.text((234, 9), "KYIV BARRAGE  •  GAMBIA VOTES  •  F-16 DOWN AT HORMUZ  •  BTC < $50K",
           font=font(SANSB, 15), fill=WHITE)

    # heroes, unequal widths
    widths = [292, 252, 236]
    x = 232
    for (num, kicker, head, kind, sky, deck, status, accent, why), wdt in zip(HEROES, widths):
        d.rounded_rectangle([x, 46, x + wdt, 336], 10, fill=PAPER, outline=(210, 198, 168), width=2)
        scene(img, (x + 8, 54, x + wdt - 8, 168), kind, sky)
        badge(d, x + 12, 176, num, accent)
        d.text((x + 50, 182), kicker, font=font(SANSB, 13), fill=RED)
        yy = text_block(d, (x + 14, 208), head, font(SERIF, 22), INK, wdt - 28, 25, 3)
        text_block(d, (x + 14, max(yy + 2, 258)), deck, font(SANS, 14), MUTED, wdt - 28, 17, 2)
        d.text((x + 14, 294), why, font=font(SANSB, 11), fill=TEAL)
        pill(d, x + 14, 310, status, accent if status != "CLAIM" else (150, 104, 16))
        x += wdt + 12

    # ten pictured cards, 5 x 2
    cw, ch = 152, 178
    for i, (num, kicker, head, kind, sky, deck, status) in enumerate(CARDS):
        cx = 232 + (i % 5) * (cw + 8)
        cy = 348 + (i // 5) * (ch + 8)
        d.rounded_rectangle([cx, cy, cx + cw, cy + ch], 8, fill=PAPER,
                            outline=(210, 198, 168), width=2)
        scene(img, (cx + 6, cy + 6, cx + cw - 6, cy + 56), kind, sky)
        badge(d, cx + 8, cy + 60, num, TEAL if num % 2 else NAVY)
        d.text((cx + 44, cy + 68), kicker.split(" · ")[0], font=font(SANSB, 11), fill=RED)
        yy = text_block(d, (cx + 10, cy + 94), head, font(SANSB, 14), INK, cw - 20, 17, 3)
        text_block(d, (cx + 10, max(yy + 1, cy + 146)), deck, font(SANS, 11), MUTED, cw - 20, 13, 2)

    # bottom: map left, also-rail right
    draw_map(d, (232, 722, 566, 1008))
    d.rounded_rectangle([578, 722, 1012, 1008], 10, fill=(30, 36, 52))
    d.text((594, 732), "ALSO TODAY · 14-36 · red dot = CLAIM", font=font(SANSB, 15), fill=GOLD)
    col_x = [594, 806]
    for i, (num, head, status) in enumerate(ALSO):
        cx = col_x[i // 12]
        cy = 760 + (i % 12) * 20
        if i >= 24:
            cx, cy = col_x[1], 760 + (i - 12) * 20
        d.ellipse([cx, cy, cx + 17, cy + 17], fill=RED if status == "CLAIM" else TEAL)
        f = font(SANSB, 10)
        s = str(num)
        d.text((cx + 8.5 - d.textlength(s, font=f) / 2, cy + 3), s, font=f, fill=WHITE)
        lines = wrap(d, head, font(SANS, 11), 178)
        d.text((cx + 22, cy + 1), lines[0], font=font(SANS, 11), fill=WHITE)
        if len(lines) > 1:
            d.text((cx + 22, cy + 12), lines[1][:34], font=font(SANS, 10), fill=(170, 182, 205))

    img.save("entry.png", optimize=True)
    print("wrote entry.png", img.size)


if __name__ == "__main__":
    main()
