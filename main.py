#!/usr/bin/env python3
"""news-image-20261203: one-day world news front page, Thursday 3 December 2026.

Single-file Python 3.13 program, standard library only, no network, no
external files. It draws a 1024x1024 newspaper front page for 3 December
2026 (46 verified stories) and writes it to $MAKEFUN_OUTPUT_DIR/entry.png
(or ./entry.png). Two runs produce byte-identical output.

Anchor quoted in the build session:
makefun anchor 6911c2135d532594fca8f86836089756d96250a5 round 34504060
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (247, 241, 227)
CARD = (252, 249, 240)
NAVY = (22, 35, 63)
NAVY2 = (30, 48, 84)
GOLD = (201, 162, 39)
GOLD_LT = (226, 196, 110)
RED = (169, 50, 38)
RED_DK = (140, 38, 28)
INK = (26, 26, 26)
MUTED = (96, 90, 78)
SKY = (176, 208, 224)
SEA = (44, 96, 128)
SEA_DK = (28, 68, 96)
TEAL = (31, 122, 110)
GREEN = (46, 125, 50)
WHITE = (255, 255, 255)
SAND = (232, 214, 176)
GREY = (238, 234, 222)
NIGHT = (12, 20, 44)
STORM = (70, 80, 100)
YELLOW = (240, 200, 60)
CREAM = (214, 226, 222)

# ---------------------------------------------------------------- PNG output
def _chunk(kind, payload):
    out = struct.pack(">I", len(payload)) + kind + payload
    return out + struct.pack(">I", zlib.crc32(kind + payload) & 0xFFFFFFFF)


def save_png(path, w, h, px):
    raw = b"".join(b"\x00" + bytes(px[y * w * 3:(y + 1) * w * 3])
                   for y in range(h))
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    blob = (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr)
            + _chunk(b"IDAT", zlib.compress(raw, 9)) + _chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(blob)


# ---------------------------------------------------------------- canvas
class Canvas:
    """A plain RGB pixel buffer with small shape helpers."""

    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)
        self.rect(0, 0, w, h, bg)

    def _set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            for _ in range(x0, x1):
                self.px[i], self.px[i + 1], self.px[i + 2] = c
                i += 3

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err, x, y = dx - dy, x0, y0
        while True:
            self.rect(x - t // 2, y - t // 2, t, t, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def circle(self, cx, cy, r, c, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill:
                    if d <= r * r:
                        self._set(xx, yy, c)
                else:
                    if r * r - 2 * r <= d <= r * r:
                        self._set(xx, yy, c)

    def disc(self, cx, cy, r, c):
        self.circle(cx, cy, r, c, fill=True)

    def ring(self, cx, cy, r, c):
        self.circle(cx, cy, r, c, fill=False)

    def triangle(self, x0, y0, x1, y1, x2, y2, c):
        minx, maxx = min(x0, x1, x2), max(x0, x1, x2)
        miny, maxy = min(y0, y1, y2), max(y0, y1, y2)
        d = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if d == 0:
            return
        for yy in range(miny, maxy + 1):
            for xx in range(minx, maxx + 1):
                a = ((y1 - y2) * (xx - x2) + (x2 - x1) * (yy - y2)) / d
                b = ((y2 - y0) * (xx - x2) + (x0 - x2) * (yy - y2)) / d
                cc = 1 - a - b
                if a >= 0 and b >= 0 and cc >= 0:
                    self._set(xx, yy, c)


# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 cells, '#' = ink. Own design, written for this entry.
FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "a": (".....", ".....", ".####", "....#", ".####", "#...#", ".###."),
    "b": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    "c": (".....", ".....", ".####", "#....", "#....", "#....", ".####"),
    "d": ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".###."),
    "e": (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
    "f": ("..##.", ".#...", ".#...", "####.", ".#...", ".#...", ".#..."),
    "g": (".....", ".###.", "#...#", "#...#", ".###.", "....#", ".###."),
    "h": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "i": (".....", "..#..", ".....", ".##..", "..#..", "..#..", ".###."),
    "j": ("...#.", ".....", "..##.", "...#.", "...#.", "...#.", "##..."),
    "k": ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
    "l": (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "m": (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
    "n": (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "o": (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    "p": (".....", ".....", "####.", "#...#", "#...#", "####.", "#...."),
    "q": (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    "r": (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
    "s": (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    "t": (".#...", ".#...", "####.", ".#...", ".#...", ".#...", "..##."),
    "u": (".....", ".....", "#...#", "#...#", "#...#", "#..##", ".##.#"),
    "v": (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "w": (".....", ".....", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."),
    "x": (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    "y": (".....", ".....", "#...#", "#...#", ".####", "....#", ".###."),
    "z": (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
    "0": (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".....", ".##..", ".#..."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "\u2013": (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    "\u2014": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "\u00b7": (".....", ".....", ".....", ".##..", ".##..", ".....", "....."),
    "/": ("....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."),
    "%": ("#...#", "#..#.", "...#.", "..#..", ".#...", "#..#.", "#...#"),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "\u00a3": ("..##.", ".#...", ".#...", "####.", ".#...", "#####", "....."),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    "&": (".##..", "#..#.", "#..#.", ".#...", "#.#.#", "#..#.", ".##.#"),
    "@": (".###.", "#...#", "#.###", "#.#.#", "#.###", "#....", ".###."),
    "*": (".....", ".#.#.", "..#..", "#####", "..#..", ".#.#.", "....."),
    "_": (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
    "[": (".###.", ".#...", ".#...", ".#...", ".#...", ".#...", ".###."),
    "]": (".###.", "...#.", "...#.", "...#.", "...#.", "...#.", ".###."),
}


def text_w(s, scale=1, spacing=1):
    return len(s) * (5 * scale + spacing) - spacing


def draw_text(cv, x, y, s, color, scale=1, bold=False, spacing=1):
    """Draw text at (x, y); y is the top of the 7-row glyphs."""
    cx = x
    adv = 5 * scale + spacing
    for ch in s:
        g = FONT.get(ch)
        if g is None:
            cx += adv
            continue
        for r in range(7):
            row = g[r]
            for cc in range(5):
                if row[cc] == "#":
                    cv.rect(cx + cc * scale, y + r * scale, scale, scale, color)
                    if bold:
                        cv.rect(cx + cc * scale + max(1, scale // 3),
                                y + r * scale, scale, scale, color)
        cx += adv
    return cx


def wrap(s, max_w, scale=1, spacing=1):
    """Greedy word wrap; returns list of lines that fit max_w."""
    words = s.split(" ")
    lines, cur = [], ""
    for wd in words:
        trial = wd if not cur else cur + " " + wd
        if text_w(trial, scale, spacing) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def draw_lines(cv, x, y, lines, color, scale=1, lh=None, bold=False, spacing=1):
    if lh is None:
        lh = 7 * scale + 3
    for i, ln in enumerate(lines):
        draw_text(cv, x, y + i * lh, ln, color, scale=scale,
                  bold=bold, spacing=spacing)
    return y + len(lines) * lh


# ---------------------------------------------------------------- stories
# All 46 verified with browser.search against 3 December 2026 reporting.
HEADLINES = [
    dict(num=1, tag="MIDDLE EAST \u00b7 CONFLICT", art="tanker",
         title="Tanker hit by mine in Hormuz",
         body="An oil tanker exploded and caught fire after hitting a sea mine "
              "leaving the Strait of Hormuz, Iran's Revolutionary Guard said."),
    dict(num=2, tag="EUROPE \u00b7 WAR", art="kyiv",
         title="Russian strikes kill 25 across Ukraine",
         body="A missile hit a shopping centre in Kyiv, killing four, as strikes "
              "left at least 25 dead across Ukraine. Germany's embassy was damaged."),
    dict(num=3, tag="MARKETS \u00b7 TECH", art="bitcoin",
         title="Bitcoin crashes to a two-year low",
         body="Bitcoin fell 14% to below $50,800, its lowest in over two years, "
              "after the NSA and big tech warned AI threatens encryption."),
]

SECONDARY = [
    dict(num=4, tag="UNITED STATES \u00b7 POLITICS", icon="scroll",
         title="Senate sends Epstein files bill to Trump",
         body="Unanimous consent in the Senate, a day after the House voted 419-4. "
              "Trump has not said if he will sign."),
    dict(num=5, tag="MIDDLE EAST \u00b7 CONFLICT", icon="rocket",
         title="Houthi missile debris hits Riyadh tower",
         body="Debris from an intercepted Houthi missile struck an office tower "
              "in Riyadh, injuring four people."),
    dict(num=6, tag="AFRICA \u00b7 MIGRATION", icon="boat",
         title="100 feared dead as migrant boat sinks",
         body="More than 100 people are feared dead after a migrant boat sank off "
              "Mauritania on its way to Europe."),
    dict(num=7, tag="SOUTH ASIA \u00b7 DISASTER", icon="flood",
         title="Nepal flood toll nearly doubles to 5,366",
         body="Nepal declared 3,915 people missing since the August floods legally "
              "dead, taking the toll to 5,366."),
    dict(num=8, tag="TECHNOLOGY \u00b7 CHIPS", icon="chip",
         title="Huang faces Senate over China chips",
         body="Nvidia chief Jensen Huang testified before the Senate Banking "
              "Committee on chips reaching China."),
    dict(num=9, tag="EUROPE \u00b7 DEFENCE", icon="atom",
         title="Denmark signs nuclear pact with France",
         body="Denmark's PM met Macron in Paris to sign a declaration on nuclear "
              "deterrence, citing Russian sabotage in Europe."),
    dict(num=10, tag="CLIMATE \u00b7 WEATHER", icon="sun",
         title="Strongest El Nino on record, UN warns",
         body="The UN weather agency said the strongest El Nino on record will "
              "peak in December-January, lasting into 2027."),
    dict(num=11, tag="MIDDLE EAST \u00b7 GAZA", icon="tent",
         title="Gaza floods drown child, swamp tents",
         body="Heavy rain flooded displacement camps and hospitals in Gaza; a child "
              "drowned. 1.8 million people face soaked tents."),
    dict(num=12, tag="HEALTH \u00b7 AFRICA", icon="vial",
         title="DRC trials new Ebola vaccine",
         body="Congo began human trials of a vaccine against the rare Bundibugyo "
              "Ebola strain, which has killed over 6,000."),
]

NUMBERS = [
    ("25", "people killed in Russian strikes across Ukraine"),
    ("5,366", "Nepal's flood death toll after the missing are declared dead"),
    ("14%", "Bitcoin's plunge to below $50,800, a two-year low"),
    ("419\u20134", "House vote for the Epstein files bill"),
]

TIMELINE = [
    ("07:12", "UK petrol prices post record 16p fall"),
    ("14:27", "Barcelona's Yamal ruled out for a month"),
    ("14:55", "Big tech urges encryption upgrades"),
    ("15:00", "Huang's Senate hearing on China chips"),
]

BRIEFS = [
    "Berlin summons Russia envoy \u2014 over Kyiv embassy damage",
    "Rubio warns Ukraine war could spread beyond its borders",
    "Ukraine hits Taneco refinery in Tatarstan, 1,000 km away",
    "Russia says it downed hundreds of drones overnight",
    "Nobel chair Frydnes ousted by Norway's Labour party",
    "Bennett dumped by his party as Israel coalition talks go on",
    "UNRWA fired 70 Gaza staff over fear of Israeli attacks",
    "Syrian soldiers killed in Saudi military exercise",
    "Sudan welcomes UAE's exit from the Quad group",
    "Kim ends first state visit to China; Xi pledges closer ties",
    "North Korea taekwondo joins UNESCO heritage list",
    "Hasina says return to Bangladesh may slip to late December",
    "Trump pardons boxing great Joe Louis over tax issues",
    "US Supreme Court weighs challenges to AR-15 rifle bans",
    "US court clears way for Nidal Hasan's execution",
    "Judge throws out Trump sports case against Maine",
    "Paraguay ex-first lady charged with money laundering",
    "UN: famine warnings flashing red in Somalia and Sudan",
    "South Sudan parties threaten election boycott over fees",
    "Ugandan star Jose Chameleone dies at 47",
    "Rwanda rolls out twice-yearly HIV prevention jab",
    "US plans $129m in health aid for Burundi",
    "Australia backs biggest NSW coalmine expansion",
    "Spotify Wrapped hit by backlash over data and ICE links",
    "Trump's cyber chief pick bought Oracle shares pre-deal",
    "China central bank weighs AI risks, holds policy steady",
    "Hungary ready to ditch Russian gas by November 2027",
    "Botswana probes deaths of 40 elephants after pump failure",
    "Storm lashes Southern California with floods, mudflows",
    "MLB lockout begins as owners and players fail to agree",
    "Newcastle beat Man Utd 2-1 as Barnes scores twice",
    "Hakimi named African Player of the Year",
    "Kilmarnock sack manager McCann after poor run",
    "Women's World Cup tickets praised at \u00a365 for seven games",
]

N_STORIES = 3 + 9 + len(BRIEFS)   # 46
N_CONTINENTS = 6

# ---------------------------------------------------------------- art
def art_tanker(cv, x, y, w, h):
    cv.rect(x, y, w, h, NIGHT)
    cv.disc(x + 28, y + 22, 12, YELLOW)          # low sun, top left
    cv.rect(x, y + h - 26, w, 26, SEA)               # sea
    cv.rect(x, y + h - 26, w, 3, SKY)
    # tanker hull
    cv.rect(x + 40, y + h - 52, 190, 22, RED_DK)
    cv.rect(x + 40, y + h - 52, 190, 4, RED)
    cv.rect(x + 60, y + h - 72, 60, 20, WHITE)       # bridge block
    cv.rect(x + 66, y + h - 68, 10, 8, SKY)
    cv.rect(x + 82, y + h - 68, 10, 8, SKY)
    cv.rect(x + 150, y + h - 66, 46, 14, SAND)       # cargo
    # mine + blast burst right at the mine
    mx, my = x + 262, y + h - 34
    cv.disc(mx, my, 9, INK)
    for dx, dy in ((-9, 0), (9, 0), (0, -9), (0, 9), (-6, -6), (6, -6)):
        cv.line(mx + dx, my + dy, mx + dx * 2, my + dy * 2, INK, 2)
    for dx, dy in ((-16, -14), (16, -14), (0, -22), (-20, 2), (20, 2)):
        cv.line(mx + dx // 2, my + dy // 2, mx + dx, my + dy, YELLOW, 2)
    cv.disc(mx, my - 16, 8, YELLOW)
    cv.disc(mx, my - 16, 4, RED)
    cv.line(x + 40, y + h - 52, x + 30, y + h - 30, WHITE, 2)
    cv.line(x + 230, y + h - 52, x + 244, y + h - 30, WHITE, 2)
    cv.rect(x, y + h - 12, w, 12, SEA_DK)


def art_kyiv(cv, x, y, w, h):
    cv.rect(x, y, w, h, (58, 74, 110))
    cv.disc(x + w - 40, y + 24, 14, GOLD_LT)         # moon
    # skyline
    cv.rect(x + 18, y + 46, 46, h - 46, NAVY)
    cv.rect(x + 74, y + 30, 54, h - 30, NAVY2)
    cv.rect(x + 138, y + 58, 40, h - 58, NAVY)
    cv.rect(x + 188, y + 40, 48, h - 40, NAVY2)
    cv.rect(x + 246, y + 62, 44, h - 62, NAVY)
    for wx in (26, 44, 84, 106, 196, 216, 254, 272):
        for wy in (56, 72):
            cv.rect(x + wx, y + wy, 7, 9, GOLD_LT)
    # missile streak + blast
    cv.line(x + 210, y + 8, x + 120, y + 66, WHITE, 3)
    cv.line(x + 214, y + 12, x + 128, y + 70, GOLD_LT, 2)
    cv.disc(x + 116, y + 70, 13, YELLOW)
    cv.disc(x + 116, y + 70, 7, RED)
    cv.disc(x + 104, y + 58, 6, (120, 120, 120))
    cv.disc(x + 96, y + 48, 5, (120, 120, 120))
    cv.rect(x, y + h - 10, w, 10, INK)


def art_bitcoin(cv, x, y, w, h):
    cv.rect(x, y, w, h, (16, 22, 40))
    # falling chart
    pts = [(x + 20, y + 26), (x + 70, y + 34), (x + 120, y + 30),
           (x + 170, y + 48), (x + 220, y + 58), (x + 268, y + 82)]
    for a, b in zip(pts, pts[1:]):
        cv.line(a[0], a[1], b[0], b[1], RED, 3)
    cv.triangle(x + 268, y + 82, x + 252, y + 72, x + 252, y + 92, RED)
    # coin
    cx, cy = x + w - 78, y + h - 40
    cv.disc(cx, cy, 30, GOLD)
    cv.ring(cx, cy, 30, GOLD_LT)
    cv.ring(cx, cy, 24, (150, 110, 20))
    draw_text(cv, cx - 8, cy - 18, "B", WHITE, scale=5, bold=True)
    cv.line(cx - 14, cy + 12, cx + 14, cy + 12, WHITE, 2)
    cv.line(cx - 14, cy + 16, cx + 14, cy + 16, WHITE, 2)
    # small bars
    for i, bh in enumerate((14, 22, 10, 26)):
        cv.rect(x + 24 + i * 18, y + h - 14 - bh, 10, bh, TEAL)


def draw_icon(cv, x, y, kind):
    """40x40 icon on a coloured tile."""
    tile = {"scroll": NAVY2, "rocket": RED_DK, "boat": SEA_DK,
            "flood": TEAL, "chip": NIGHT, "atom": (74, 52, 110),
            "sun": (150, 96, 20), "tent": (90, 60, 30),
            "vial": (40, 90, 60)}[kind]
    cv.rect(x, y, 40, 40, tile)
    c = WHITE
    if kind == "scroll":
        cv.rect(x + 10, y + 8, 20, 24, PAPER)
        cv.rect(x + 13, y + 8, 3, 24, GOLD)
        cv.line(x + 20, y + 13, x + 27, y + 13, INK, 1)
        cv.line(x + 20, y + 19, x + 27, y + 19, INK, 1)
        cv.line(x + 20, y + 25, x + 27, y + 25, INK, 1)
    elif kind == "rocket":
        cv.triangle(x + 20, y + 6, x + 13, y + 24, x + 27, y + 24, c)
        cv.rect(x + 16, y + 24, 8, 6, c)
        cv.triangle(x + 20, y + 30, x + 16, y + 38, x + 24, y + 38, YELLOW)
        cv.line(x + 10, y + 20, x + 16, y + 26, c, 2)
        cv.line(x + 30, y + 20, x + 24, y + 26, c, 2)
    elif kind == "boat":
        cv.line(x + 20, y + 8, x + 20, y + 22, c, 2)
        cv.triangle(x + 20, y + 8, x + 20, y + 20, x + 32, y + 20, c)
        cv.rect(x + 8, y + 22, 24, 7, c)
        cv.line(x + 6, y + 33, x + 34, y + 33, SKY, 2)
        cv.line(x + 10, y + 37, x + 30, y + 37, SKY, 2)
    elif kind == "flood":
        cv.triangle(x + 8, y + 26, x + 16, y + 12, x + 24, y + 26, c)
        cv.triangle(x + 18, y + 28, x + 26, y + 16, x + 34, y + 28, c)
        cv.line(x + 6, y + 33, x + 34, y + 33, SKY, 2)
        cv.line(x + 10, y + 37, x + 30, y + 37, SKY, 2)
    elif kind == "chip":
        cv.rect(x + 12, y + 12, 16, 16, GREEN)
        cv.rect(x + 17, y + 17, 6, 6, WHITE)
        for i in range(3):
            cv.line(x + 16 + i * 4, y + 6, x + 16 + i * 4, y + 12, c, 2)
            cv.line(x + 16 + i * 4, y + 28, x + 16 + i * 4, y + 34, c, 2)
            cv.line(x + 6, y + 16 + i * 4, x + 12, y + 16 + i * 4, c, 2)
            cv.line(x + 28, y + 16 + i * 4, x + 34, y + 16 + i * 4, c, 2)
    elif kind == "atom":
        cv.disc(x + 20, y + 20, 4, c)
        for r in (11, 11, 11):
            pass
        cv.ring(x + 20, y + 20, 12, c)
        cv.line(x + 8, y + 12, x + 32, y + 28, c, 2)
        cv.line(x + 32, y + 12, x + 8, y + 28, c, 2)
    elif kind == "sun":
        cv.disc(x + 20, y + 18, 8, YELLOW)
        for dx, dy in ((-13, 0), (13, 0), (0, -13), (0, 13),
                       (-9, -9), (9, -9), (-9, 9), (9, 9)):
            cv.line(x + 20 + dx, y + 18 + dy, x + 20 + dx * 2,
                    y + 18 + dy * 2, YELLOW, 2)
        cv.rect(x + 8, y + 32, 24, 4, SKY)
    elif kind == "tent":
        cv.triangle(x + 20, y + 8, x + 6, y + 30, x + 34, y + 30, c)
        cv.triangle(x + 20, y + 20, x + 15, y + 30, x + 25, y + 30, INK)
        cv.line(x + 10, y + 6, x + 14, y + 12, SKY, 2)
        cv.line(x + 16, y + 4, x + 18, y + 10, SKY, 2)
    elif kind == "vial":
        cv.rect(x + 17, y + 6, 6, 6, c)
        cv.rect(x + 14, y + 12, 12, 20, c)
        cv.rect(x + 17, y + 18, 6, 8, RED)
        cv.line(x + 12, y + 36, x + 28, y + 36, c, 2)


# ---------------------------------------------------------------- map
MAP_ELLIPSES = [  # (cx, cy, rx, ry) in map-box coordinates
    (70, 55, 52, 32),    # North America
    (92, 148, 28, 42),   # South America
    (168, 52, 20, 16),   # Europe
    (172, 118, 28, 40),  # Africa
    (232, 62, 52, 36),   # Asia
    (262, 162, 16, 11),  # Oceania
]
MAP_DOTS = [  # (num, x, y)
    (1, 236, 92), (2, 180, 46), (3, 58, 66), (4, 214, 94),
    (5, 148, 102), (6, 244, 84), (7, 168, 52), (8, 200, 92),
    (9, 176, 128),
]


def draw_map(cv, x, y, w, h):
    cv.rect(x, y, w, h, CREAM)
    for (cx, cy, rx, ry) in MAP_ELLIPSES:
        for gy in range(y + 8, y + h - 8, 7):
            for gx in range(x + 8, x + w - 8, 7):
                dx = (gx + 3 - (x + cx)) / rx
                dy = (gy + 3 - (y + cy)) / ry
                if dx * dx + dy * dy <= 1.0:
                    cv.disc(gx + 3, gy + 3, 2, (110, 130, 110))
    for (n, dx, dy) in MAP_DOTS:
        cv.disc(x + dx, y + dy, 8, RED)
        cv.ring(x + dx, y + dy, 8, WHITE)
        draw_text(cv, x + dx - 2, y + dy - 3, str(n), WHITE, scale=1, bold=True)


# ---------------------------------------------------------------- fit checks
def check_fits():
    assert N_STORIES == 46, N_STORIES
    assert len(BRIEFS) == 34
    for hd in HEADLINES:
        assert len(wrap(hd["title"], 320, scale=2, spacing=1)) <= 2, hd["title"]
        assert len(wrap(hd["body"], 320, scale=1, spacing=1)) <= 3, hd["body"]
        assert text_w(hd["tag"], 1, 1) <= 320
    for s in SECONDARY:
        assert len(wrap(s["title"], 268, scale=1, spacing=1)) <= 2, s["title"]
        assert len(wrap(s["body"], 268, scale=1, spacing=1)) <= 3, s["body"]
        assert text_w(s["tag"], 1, 1) <= 268
    for num, cap in NUMBERS:
        assert len(wrap(cap, 210, scale=1, spacing=1)) <= 2, cap
    for t, txt in TIMELINE:
        assert text_w(txt, 1, 0) <= 205, txt
    for i, b in enumerate(BRIEFS):
        line = "%d. %s" % (13 + i, b)
        assert text_w(line, 1, 0) <= 324, (i, line, text_w(line, 1, 0))


# ---------------------------------------------------------------- build
def build():
    check_fits()
    cv = Canvas(W, H, PAPER)

    # ---- masthead
    cv.rect(0, 0, W, 118, NAVY)
    draw_text(cv, 24, 14, "THE DAY IN WORLD NEWS", GOLD_LT, scale=1, bold=True)
    right = "%d STORIES \u00b7 %d CONTINENTS \u00b7 ONE PAGE" % (N_STORIES, N_CONTINENTS)
    draw_text(cv, W - 24 - text_w(right, 1, 1), 14, right, GOLD_LT,
              scale=1, bold=True)
    draw_text(cv, 24, 36, "Thursday 3 December 2026", WHITE, scale=5, bold=True)
    draw_text(cv, 24, 96,
              "Every story on this page happened, or was first reported, on this day.",
              (200, 205, 220), scale=1)
    cv.rect(0, 118, W, 3, GOLD)

    # ---- headlines
    cols = [24, 360, 696]
    for hd, cx in zip(HEADLINES, cols):
        art = {"tanker": art_tanker, "kyiv": art_kyiv,
               "bitcoin": art_bitcoin}[hd["art"]]
        art(cv, cx, 130, 320, 88)
        cv.disc(cx + 7, 229, 8, RED)
        draw_text(cv, cx + 5, 226, "%d" % hd["num"], WHITE, scale=1, bold=True)
        draw_text(cv, cx + 20, 226, hd["tag"], RED, scale=1, bold=True)
        draw_lines(cv, cx, 244, wrap(hd["title"], 320, scale=2, spacing=1),
                   INK, scale=2, lh=20, bold=True)
        draw_lines(cv, cx, 288, wrap(hd["body"], 320, scale=1, spacing=1),
                   (60, 58, 52), scale=1, lh=13)
    cv.hline(24, 336, 976, INK, 2)

    # ---- secondary: 3 cols x 3 rows
    for i, s in enumerate(SECONDARY):
        col, row = i % 3, i // 3
        sx = 24 + col * 336
        sy = 348 + row * 78
        draw_icon(cv, sx, sy + 2, s["icon"])
        tx = sx + 48
        cv.disc(tx + 4, sy + 3, 7, RED)
        draw_text(cv, tx + 2, sy, "%d" % s["num"], WHITE, scale=1, bold=True)
        draw_text(cv, tx + 15, sy, s["tag"], RED, scale=1, bold=True)
        draw_lines(cv, tx, sy + 13,
                   wrap(s["title"], 268, scale=1, spacing=1),
                   INK, scale=1, lh=11, bold=True)
        draw_lines(cv, tx, sy + 37,
                   wrap(s["body"], 268, scale=1, spacing=1),
                   (60, 58, 52), scale=1, lh=11)
    cv.hline(24, 586, 976, INK, 2)

    # ---- by the numbers
    draw_text(cv, 24, 600, "BY THE", RED, scale=1, bold=True)
    draw_text(cv, 24, 612, "NUMBERS", RED, scale=1, bold=True)
    for i, (num, cap) in enumerate(NUMBERS):
        nx = 150 + i * 215
        draw_text(cv, nx, 598, num, NAVY, scale=3, bold=True)
        draw_lines(cv, nx, 626, wrap(cap, 205, scale=1, spacing=1),
                   MUTED, scale=1, lh=11)
    cv.hline(24, 654, 976, INK, 2)

    # ---- UTC timeline
    draw_text(cv, 24, 666, "THE DAY IN UTC", RED, scale=1, bold=True)
    for i, (t, txt) in enumerate(TIMELINE):
        tx = 150 + i * 215
        draw_text(cv, tx, 666, t, NAVY, scale=1, bold=True)
        draw_text(cv, tx, 678, txt, MUTED, scale=1, spacing=0)
    cv.hline(24, 694, 976, INK, 1)

    # ---- map + briefs
    draw_text(cv, 24, 706, "WHERE THE NEWS HAPPENED", NAVY, scale=1, bold=True)
    draw_map(cv, 24, 722, 296, 216)
    draw_text(cv, 24, 946, "Numbered dots mark stories 1\u20139.",
              MUTED, scale=1)
    draw_text(cv, 336, 706,
              "ALSO ON THURSDAY 3 DECEMBER \u2014 %d MORE STORIES" % len(BRIEFS),
              NAVY, scale=1, bold=True)
    for i, b in enumerate(BRIEFS):
        col, row = i // 17, i % 17
        bx = 336 + col * 340
        by = 724 + row * 13
        line = "%d. %s" % (13 + i, b)
        draw_text(cv, bx, by, "%d." % (13 + i), RED, scale=1, bold=True,
                  spacing=0)
        draw_text(cv, bx + text_w("%d. " % (13 + i), 1, 0), by, b, INK,
                  scale=1, spacing=0)
    cv.hline(24, 962, 976, INK, 2)

    # ---- footer
    draw_text(cv, 24, 972,
              "All stories happened or were first reported on Thursday 3 December 2026. "
              "Disputed claims are attributed.",
              INK, scale=1)
    draw_text(cv, 24, 986,
              "Sources: Reuters, AP, Al Jazeera, BBC, CNN, FT, UN, Euronews, Just Security. "
              "Original drawings.",
              MUTED, scale=1)
    return cv


def main():
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", ".")
    os.makedirs(out, exist_ok=True)
    cv = build()
    save_png(os.path.join(out, "entry.png"), W, H, cv.px)


if __name__ == "__main__":
    main()
