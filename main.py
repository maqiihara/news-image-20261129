#!/usr/bin/env python3
"""THE WORLD - Sunday 29 November 2026. One-day front page, stdlib only.

Draws a dense newspaper front page (1024x1024 PNG) summing up 49 real
stories first reported on Sunday 29 November 2026, then writes it to
$MAKEFUN_OUTPUT_DIR/entry.png (or /output/entry.png).
"""
import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (246, 241, 231)
INK = (20, 20, 20)
RED = (176, 42, 32)
NAVY = (31, 58, 95)
GREEN = (30, 107, 58)
PURPLE = (91, 45, 142)
TEAL = (15, 107, 107)
ORANGE = (178, 90, 0)
MAGENTA = (142, 45, 91)
GREY = (110, 108, 100)
LIGHT = (255, 255, 255)

# ---------------------------------------------------------------- font: 5x7
# Each glyph is 7 rows of 5 chars ('#' = ink, '.' = blank). Uppercase only.
FONT = {
    'A': ("..#..", ".#.#.", "#...#", "#####", "#...#", "#...#", "#...#"),
    'B': ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    'C': (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    'D': ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    'E': ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    'F': ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    'G': (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    'H': ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'I': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    'J': ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    'K': ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    'L': ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    'M': ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    'N': ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    'O': (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'P': ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    'Q': (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    'R': ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    'S': (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    'T': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    'U': ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'V': ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'W': ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    'X': ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    'Y': ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    'Z': ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    '0': (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    '1': ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    '2': (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    '3': ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    '4': ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    '5': ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    '6': (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    '7': ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    '8': (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    '9': (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    ' ': (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    '.': (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ',': (".....", ".....", ".....", ".....", ".....", ".##..", "#...."),
    ':': (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ';': (".....", ".##..", ".##..", ".....", ".##..", ".#...", "#...."),
    "'": ("..#..", "..#..", ".....", ".....", ".....", ".....", "....."),
    '-': (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    '(': ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ')': (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    '/': ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    '&': (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    '%': ("##..#", "##.#.", "....#", "...#.", "..#..", ".#.##", "#..##"),
    '+': (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    '?': (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    '!': ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    '=': (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    '$': ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
}

# ---------------------------------------------------------------- canvas
px = bytearray(PAPER[0] * 1 for _ in range(0))  # placeholder, replaced below
buf = bytearray(W * H * 3)
for i in range(W * H):
    buf[i * 3] = PAPER[0]
    buf[i * 3 + 1] = PAPER[1]
    buf[i * 3 + 2] = PAPER[2]


def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i] = c[0]
        buf[i + 1] = c[1]
        buf[i + 2] = c[2]


def rect(x, y, w, h, c):
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            set_px(xx, yy, c)


def hline(x, y, w, c, t=1):
    rect(x, y, w, t, c)


def vline(x, y, h, c, t=1):
    rect(x, y, t, h, c)


def draw_char(ch, x, y, scale, c):
    g = FONT.get(ch.upper(), FONT[' '])
    for r in range(7):
        row = g[r]
        for col in range(5):
            if row[col] == '#':
                for dy in range(scale):
                    for dx in range(scale):
                        set_px(x + col * scale + dx, y + r * scale + dy, c)


def text_width(s, scale):
    return len(s) * 5 * scale


def draw_text(s, x, y, scale, c, center=None):
    if center is not None:
        x = center - text_width(s, scale) // 2
    for ch in s:
        draw_char(ch, x, y, scale, c)
        x += 5 * scale
    return x


def wrap(s, max_chars):
    words = s.split(' ')
    lines, cur = [], ''
    for wd in words:
        trial = wd if not cur else cur + ' ' + wd
        if len(trial) <= max_chars:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- content
# (category, colour, headline) -- 49 stories, all first reported 29 Nov 2026.
LEADS = [
    ("SPAIN VOTES", RED,
     "SPAIN VOTES: SANCHEZ FIGHTS TO SURVIVE"),
    ("AFGHANISTAN", RED,
     "BLAST AT AFGHAN SCHOOL KILLS 10, INJURES 100"),
    ("CALIFORNIA", RED,
     "5.0 QUAKE OFF CALIFORNIA SHAKES LOS ANGELES"),
]

GRID = [
    ("NEW ZEALAND", NAVY, "NZ DEADLOCK: KINGMAKER TO DECIDE GOVT"),
    ("ISRAEL", NAVY, "NETANYAHU OFFERS UNITY GOVT, RIVAL PM FIRST"),
    ("SAUDI ARABIA", NAVY, "SAUDI INTERCEPTS HOUTHI MISSILES OVER RIYADH"),
    ("TURKEY", NAVY, "TURKEY FLAGS CONCERN AT UN OVER BRAHMOS SALE"),
    ("RUSSIA", NAVY, "BRAZILIANS DUPED INTO FIGHTING FOR RUSSIA"),
    ("FRANCE", NAVY, "FAR-RIGHT VIGILANTES INFLAME FRANCE UNREST"),
    ("UKRAINE", NAVY, "UKRAINE DEEP STRIKES GROW ACROSS RUSSIA"),
    ("SYRIA", NAVY, "FREED FROM SYRIAN PRISON, STILL TRAPPED"),
    ("VENEZUELA", NAVY, "VENEZUELA'S CAPITULATION TO U.S."),
    ("TAIWAN", NAVY, "TAIWAN VOTES AMID CHINA PRESSURE"),
    ("BRITAIN", NAVY, "UK NET MIGRATION FALLS TO LOWEST SINCE 1997"),
    ("DEFENCE", NAVY, "ERDOGAN APPROVES MECCA DEFENCE PACT"),
    ("CHINA", NAVY, "CHINA TESTS TAIWAN LANDING TACTICS"),
    ("IRAN", NAVY, "IRAN BLAMES EUROPE ROLE AFTER ITALIANS KILLED"),
    ("INDIA", GREEN, "DELIMITATION: SEATS OF 97 MPS CHANGE"),
    ("INDIA", GREEN, "J&K GETS NATIONAL LAW UNIVERSITY IN BUDGAM"),
    ("INDIA", GREEN, "HARYANA GANG HONEYTRAP: INDIA TO TAP THAI COPS"),
    ("INDIA", GREEN, "DENMARK EXPLORES DEFENCE TIES WITH INDIA"),
    ("INDIA", GREEN, "INDIA SET TO GAIN FROM SHIP RECYCLING SURGE"),
    ("INDIA", GREEN, "DELHI AIR STAYS VERY POOR AS FOG GRIPS NORTH"),
    ("UNITED STATES", GREEN, "THANKSGIVING STORMS CUT POWER TO 900,000"),
    ("BUSINESS", GREEN, "NVIDIA PAUSES SE ASIA SHIPMENTS"),
    ("BUSINESS", GREEN, "MEITUAN BACK IN PROFIT AS PRICE WAR COOLS"),
    ("JAPAN", GREEN, "JAPAN EYES 56.3TN YEN DEFENCE SPEND"),
    ("CHINA", GREEN, "CHINA FACTORY PROFITS SURGE 20.1% IN OCTOBER"),
    ("CHINA", GREEN, "CHINA VOWS SUPPORT FOR CAPITAL MARKETS"),
    ("AUTOS", GREEN, "MERCEDES TO BUILD PARTS VENTURE WITH BAIC"),
    ("INDIA", GREEN, "PENSION FUNDS URGED INTO INDIA VC"),
    ("TECH", PURPLE, "AI RUMOURED TO HAVE CRACKED CODE MATHS"),
    ("TECH", PURPLE, "DUROV WARNS IPHONE USERS OVER IOS HACKS"),
    ("SPACE", PURPLE, "HERA SEES DART ASTEROID CRATER UP CLOSE AT LAST"),
    ("SPACE", PURPLE, "ASTRONOMERS WATCH RED GIANT DEVOUR ITS STAR"),
    ("SCIENCE", PURPLE, "DINOSAURS MAY HAVE EATEN PREY DIFFERENTLY"),
    ("TECH", PURPLE, "RETAILER LEAKS APPLE HOMEPOD MINI 2"),
    ("GAMING", PURPLE, "UNOFFICIAL GTA 6 PC PORT ADVANCES FAST"),
    ("TECH", PURPLE, "MACBOOK PRO 16 GETS M5 PRO AND TOUCH OLED"),
    ("SHOPPING", PURPLE, "BLACK FRIDAY: MACBOOKS UP TO $300 OFF"),
    ("DAVIS CUP", TEAL, "ALCARAZ POWERS SPAIN INTO DAVIS CUP FINAL"),
    ("CHESS", TEAL, "GUKESH-SINDAROV DRAW AGAIN; WORLD TITLE 2-2"),
    ("CRICKET", TEAL, "PANT PASSES STOKES AS TOP WTC SIX-HITTER"),
    ("FORMULA 1", TEAL, "RUSSELL ON POLE FOR TODAY'S QATAR GP"),
    ("CRICKET", TEAL, "LYON DROPPED AFTER 13 YEARS AS AUSSIE SPINNER"),
    ("CRICKET", TEAL, "KAPIL DEV QUESTIONS SIRAJ TEST SNUB"),
    ("CINEMA", MAGENTA, "RAJINI-KAMAL FILM EYES PONGAL 2028"),
    ("MUSIC", MAGENTA, "GRAMMY CHOIR SINGS ANNAMACHARYA ABROAD"),
    ("CULTURE", MAGENTA, "BHUPEN HAZARIKA: VOICE OF PHILOSOPHY"),
]

assert len(LEADS) + len(GRID) == 49, len(LEADS) + len(GRID)

# ---------------------------------------------------------------- masthead
hline(0, 0, W, INK, 6)
draw_text("THE WORLD", 0, 14, 7, INK, center=W // 2)
# date band
rect(24, 66, W - 48, 30, RED)
draw_text("SUNDAY 29 NOVEMBER 2026", 0, 73, 3, LIGHT, center=W // 2)
draw_text("ONE DAY IN WORLD NEWS - 49 STORIES, EVERY REGION, EVERY BEAT",
          0, 104, 2, INK, center=W // 2)
hline(24, 122, W - 48, INK, 2)

# ---------------------------------------------------------------- lead strip
lead_y, lead_h = 130, 122
lead_w = 322
for i, (cat, col, head) in enumerate(LEADS):
    x = 24 + i * (lead_w + 10)
    rect(x, lead_y, lead_w, lead_h, (255, 255, 255))
    rect(x, lead_y, lead_w, 4, col)
    rect(x, lead_y + 4, lead_w, 1, INK)
    # category chip
    chip = " " + cat + " "
    cw = text_width(chip, 1)
    rect(x + 10, lead_y + 14, cw + 6, 16, col)
    draw_text(chip, x + 13, lead_y + 17, 1, LIGHT)
    lines = wrap(head, 19)
    yy = lead_y + 38
    for ln in lines[:3]:
        draw_text(ln, x + 10, yy, 3, INK)
        yy += 26
    hline(x, lead_y + lead_h - 2, lead_w, INK, 2)

# ---------------------------------------------------------------- grid
grid_y0 = 262
rows = 12
cols = 4
cell_w = 244
cell_h = 58
for idx, (cat, col, head) in enumerate(GRID):
    r, c = divmod(idx, cols)
    x = 24 + c * (cell_w + 10)
    y = grid_y0 + r * (cell_h + 1)
    rect(x, y + 2, 10, 10, col)
    draw_text(cat, x + 16, y + 3, 1, col)
    lines = wrap(head, 23)
    yy = y + 16
    for ln in lines[:2]:
        draw_text(ln, x, yy, 2, INK)
        yy += 17
    if r < rows - 1:
        hline(x, y + cell_h, cell_w, (200, 194, 178), 1)

# ---------------------------------------------------------------- footer
fy = grid_y0 + rows * (cell_h + 1) + 6
hline(24, fy, W - 48, INK, 2)
draw_text("49 STORIES - SUNDAY 29 NOVEMBER 2026 - THE WORLD IN ONE DAY",
          0, fy + 10, 2, INK, center=W // 2)
draw_text("SOURCES: BBC, REUTERS, NYT, THE HINDU, WSJ, NPR, AL JAZEERA, THE ECONOMIST",
          0, fy + 32, 1, GREY, center=W // 2)
hline(0, H - 6, W, INK, 6)


# ---------------------------------------------------------------- PNG write
def chunk(typ, data):
    c = struct.pack(">I", len(data)) + typ + data
    return c + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += buf[y * W * 3:(y + 1) * W * 3]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, "entry.png")
    n = write_png(path)
    print(f"wrote {path} ({n} bytes, {W}x{H})")


if __name__ == "__main__":
    main()
