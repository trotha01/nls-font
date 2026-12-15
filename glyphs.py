"""Stroke definitions for the NLS 1968 display character set.

Grid: x 0..4 (glyph box), y 0..6 (cap height), descenders to -1.5.
Each glyph is a list of strokes; each stroke is a list of (x, y) points.
Source of each shape (table / traced / guessed) is recorded in SOURCE and NOTES.md.
"""
import math

UNIT = 100        # font units per grid step (UPM 1000)
ADVANCE = 6       # grid steps per character cell (monospaced), before XSCALE
XSCALE = 1.05     # measured 2026-12-15 against the SHOPLIST shot (1.15 was about 12% too wide)
LSB = 100         # font units before the glyph box
CAPHEIGHT = 6
XHEIGHT = 6       # the 1968 generator had no lower case; lower case maps to capitals
WEIGHT = 130      # stroke width in font units (Regular); about 1.5x the first build, matched to ink coverage in the SHOPLIST shot

c = 0.6  # corner chamfer used for the rounded-rectangle look of the CRT strokes


def arc(cx, cy, rx, ry, a0, a1, n=10):
    """Points on an elliptical arc from angle a0 to a1 (degrees, CCW)."""
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def rrect(x0, y0, x1, y1, r=c):
    return [(x0 + r, y0), (x1 - r, y0), (x1, y0 + r), (x1, y1 - r), (x1 - r, y1),
            (x0 + r, y1), (x0, y1 - r), (x0, y0 + r), (x0 + r, y0)]


GLYPHS = {
    " ": [],
    # ---- punctuation and symbols (codes 001-017, 032-040, 073-077)
    "!": [[(2, 6), (2, 2)], [(2, 0)]],
    '"': [[(1.3, 6), (1.3, 4.6)], [(2.7, 6), (2.7, 4.6)]],
    "#": [[(1.2, 6), (1.2, 0)], [(2.8, 6), (2.8, 0)], [(0, 4.2), (4, 4.2)], [(0, 1.8), (4, 1.8)]],
    "$": [[(4, 5), (3.4, 5.5), (0.6, 5.5), (0, 4.9), (0, 3.6), (0.6, 3), (3.4, 3), (4, 2.4),
           (4, 1.1), (3.4, 0.5), (0.6, 0.5), (0, 1)], [(2, 6.3), (2, -0.3)]],
    "%": [[(0, 0), (4, 6)], rrect(0, 4.4, 1.4, 6, 0.4), rrect(2.6, 0, 4, 1.6, 0.4)],
    "&": [[(4, 0), (1, 4.4), (1, 5.4), (1.6, 6), (2.4, 6), (3, 5.4), (3, 4.6), (0, 2.2), (0, 0.6),
           (0.6, 0), (2.4, 0), (4, 2)]],
    "'": [[(2, 6), (2, 4.6)]],
    "(": [[(3, 6.2), (2, 5.2), (2, 0.8), (3, -0.2)]],
    ")": [[(1, 6.2), (2, 5.2), (2, 0.8), (1, -0.2)]],
    "*": [[(2, 5), (2, 1)], [(0.4, 4), (3.6, 2)], [(0.4, 2), (3.6, 4)]],
    "+": [[(2, 4.8), (2, 1.2)], [(0.2, 3), (3.8, 3)]],
    ",": [[(2, 0.4), (2, -0.4), (1.3, -1.2)]],
    "-": [[(0.6, 3), (3.4, 3)]],
    ".": [[(2, 0)]],
    "/": [[(0, 0), (4, 6)]],
    ":": [[(2, 4)], [(2, 0.6)]],
    ";": [[(2, 4)], [(2, 0.6), (2, -0.4), (1.3, -1.2)]],
    "<": [[(3.6, 5.6), (0.4, 3), (3.6, 0.4)]],
    "=": [[(0.2, 4), (3.8, 4)], [(0.2, 2), (3.8, 2)]],
    ">": [[(0.4, 5.6), (3.6, 3), (0.4, 0.4)]],
    "?": [[(0, 5), (0.8, 6), (3.2, 6), (4, 5.2), (4, 4.2), (2, 2.8), (2, 2)], [(2, 0)]],
    "@": [[(2.8, 2.2), (1.4, 2.2), (1.2, 3.8), (2.8, 3.8), (2.8, 1.6), (4, 1.6), (4, 5.2),
           (3.2, 6), (0.8, 6), (0, 5.2), (0, 0.8), (0.8, 0), (3.6, 0)]],
    "[": [[(3, 6.2), (1.4, 6.2), (1.4, -0.2), (3, -0.2)]],
    "\\": [[(0, 6), (4, 0)]],
    "]": [[(1, 6.2), (2.6, 6.2), (2.6, -0.2), (1, -0.2)]],
    # code 076: up arrow (shown where ASCII-1967 later put ^) and 077: left arrow (later _)
    "↑": [[(2, 0), (2, 6)], [(0.4, 4.2), (2, 6), (3.6, 4.2)]],
    "←": [[(4, 3), (0, 3)], [(1.8, 4.6), (0, 3), (1.8, 1.4)]],
    # ---- digits
    "0": [rrect(0, 0, 4, 6, 1.0)],
    "1": [[(1, 4.8), (2.2, 6), (2.2, 0)], [(1, 0), (3.4, 0)]],
    "2": [[(0, 5), (0.8, 6), (3.2, 6), (4, 5.2), (4, 4), (0, 0), (4, 0)]],
    "3": [[(0, 6), (4, 6), (1.8, 3.6), (3.2, 3.6), (4, 2.8), (4, 0.8), (3.2, 0), (0.8, 0), (0, 0.8)]],
    "4": [[(3, 0), (3, 6), (0, 2), (4, 2)]],
    "5": [[(4, 6), (0.4, 6), (0, 3.4), (3.2, 3.8), (4, 3), (4, 0.8), (3.2, 0), (0.8, 0), (0, 0.8)]],
    "6": [[(3.6, 6), (1.6, 6), (0, 4), (0, 0.8), (0.8, 0), (3.2, 0), (4, 0.8), (4, 2.6), (3.2, 3.4),
           (0.8, 3.4), (0, 2.6)]],
    "7": [[(0, 6), (4, 6), (4, 5.2), (1.4, 0)]],
    "8": [[(0.8, 3.2), (0.2, 3.8), (0.2, 5.4), (0.8, 6), (3.2, 6), (3.8, 5.4), (3.8, 3.8), (3.2, 3.2),
           (0.8, 3.2), (0, 2.4), (0, 0.8), (0.8, 0), (3.2, 0), (4, 0.8), (4, 2.4), (3.2, 3.2)]],
    "9": [[(0.4, 0), (2.4, 0), (4, 2), (4, 5.2), (3.2, 6), (0.8, 6), (0, 5.2), (0, 3.4), (0.8, 2.6),
           (3.2, 2.6), (4, 3.4)]],
    # ---- capitals (codes 041-072)
    "A": [[(0, 0), (0, 3.6), (2, 6), (4, 3.6), (4, 0)], [(0, 2.4), (4, 2.4)]],
    "B": [[(0, 0), (0, 6), (3.2, 6), (3.8, 5.4), (3.8, 3.8), (3.2, 3.2), (0, 3.2)],
          [(3.2, 3.2), (4, 2.4), (4, 0.8), (3.2, 0), (0, 0)]],
    "C": [[(4, 5.2), (3.2, 6), (0.8, 6), (0, 5.2), (0, 0.8), (0.8, 0), (3.2, 0), (4, 0.8)]],
    "D": [[(0, 0), (0, 6), (2.8, 6), (4, 4.8), (4, 1.2), (2.8, 0), (0, 0)]],
    "E": [[(4, 6), (0, 6), (0, 0), (4, 0)], [(0, 3.2), (2.8, 3.2)]],
    "F": [[(4, 6), (0, 6), (0, 0)], [(0, 3.2), (2.8, 3.2)]],
    # G was drawn like a 6 with an inward bar (traced, see NOTES.md)
    "G": [[(4, 5.2), (3.2, 6), (0.8, 6), (0, 5.2), (0, 0.8), (0.8, 0), (3.2, 0), (4, 0.8), (4, 2.4),
           (3.2, 3.2), (1.8, 3.2)]],
    "H": [[(0, 0), (0, 6)], [(4, 0), (4, 6)], [(0, 3.8), (4, 3.8)]],
    "I": [[(1, 6), (3, 6)], [(2, 6), (2, 0)], [(1, 0), (3, 0)]],
    "J": [[(4, 6), (4, 0.8), (3.2, 0), (0.8, 0), (0, 0.8), (0, 1.8)]],
    "K": [[(0, 0), (0, 6)], [(4, 6), (0, 2.4)], [(1.4, 3.6), (4, 0)]],
    "L": [[(0, 6), (0, 0), (4, 0)]],
    # M: narrow middle vee to about half height (traced)
    "M": [[(0, 0), (0, 6), (2, 2.8), (4, 6), (4, 0)]],
    "N": [[(0, 0), (0, 6), (4, 0), (4, 6)]],
    "O": [rrect(0, 0, 4, 6, 0.8)],
    "P": [[(0, 0), (0, 6), (3.2, 6), (4, 5.2), (4, 4.2), (3.2, 3.4), (0, 3.4)]],
    "Q": [rrect(0, 0, 4, 6, 0.8), [(2.4, 1.6), (4.2, -0.4)]],
    "R": [[(0, 0), (0, 6), (3.2, 6), (4, 5.2), (4, 3.6), (3.2, 2.8), (0, 2.8)], [(1.8, 2.8), (4, 0)]],
    "S": [[(4, 5.2), (3.2, 6), (0.8, 6), (0, 5.2), (0, 4), (0.8, 3.2), (3.2, 3.2), (4, 2.4), (4, 0.8),
           (3.2, 0), (0.8, 0), (0, 0.8)]],
    # T: stem left of centre, right end of the bar turned down (traced)
    "T": [[(0, 6), (4, 6), (4, 5.2)], [(1.2, 6), (1.2, 0)]],
    "U": [[(0, 6), (0, 0.8), (0.8, 0), (3.2, 0), (4, 0.8), (4, 6)]],
    "V": [[(0, 6), (2, 0), (4, 6)]],
    # W: like an inverted M, middle stroke only to mid height (traced)
    "W": [[(0, 6), (0, 0.8), (0.8, 0), (2, 2.4), (3.2, 0), (4, 0.8), (4, 6)], [(2, 2.4), (2, 3.6)]],
    "X": [[(0, 6), (4, 0)], [(0, 0), (4, 6)]],
    "Y": [[(0, 6), (2, 3), (4, 6)], [(2, 3), (2, 0)]],
    "Z": [[(0, 6), (4, 6), (0, 0), (4, 0)]],
    # ---- special display characters from the 1968 table
    "·": [[(2, 3)]],                                   # 100 center dot (statement marker)
    "‾": [[(-0.6, 7.2), (4.6, 7.2)]],                  # 133 overbar, outside cell, no advance in HW
    "_": [[(-0.6, -1.4), (4.6, -1.4)]],                     # 134 underline, outside cell
    "⇥": [[(0, 3), (4, 3)], [(4, 5), (4, 1)], [(2.4, 4.4), (4, 3), (2.4, 1.6)]],  # 151 tab
    "↲": [[(4, 5.5), (4, 2), (0, 2)], [(1.4, 3.4), (0, 2), (1.4, 0.6)]],         # 155 carriage return
    "␣": [[(0, 1.2), (0, 0), (4, 0), (4, 1.2)]],       # 000 visible space mark
    "◇": [[(2, 5.4), (3.8, 3), (2, 0.6), (0.2, 3), (2, 5.4)]],  # 136 command delete plot char
    "|": [[(2, 6.2), (2, -0.2)]],                          # 135 alternate-mode plot char
}

# Characters the hardware drew outside the cell without advancing (table note b).
ZERO_ADVANCE = {"\u203e", "_"}

# ASCII code points that the 1968 set filled with a different glyph.
ALIASES = {"^": "↑"}
for _ch in "abcdefghijklmnopqrstuvwxyz":
    ALIASES[_ch] = _ch.upper()

NAMES = {
    "!": "exclam", '"': "quotedbl", "#": "numbersign", "$": "dollar", "%": "percent",
    "&": "ampersand", "'": "quotesingle", "(": "parenleft", ")": "parenright", "*": "asterisk",
    "+": "plus", ",": "comma", "-": "hyphen", ".": "period", "/": "slash", ":": "colon",
    ";": "semicolon", "<": "less", "=": "equal", ">": "greater", "?": "question", "@": "at",
    "[": "bracketleft", "\\": "backslash", "]": "bracketright", "_": "underscore", "|": "bar",
    "↑": "arrowup", "←": "arrowleft", "·": "periodcentered", "‾": "overline",
    "⇥": "tab", "↲": "carriagereturn", "␣": "visiblespace", "◇": "lozengewhite",
    "0": "zero", "1": "one", "2": "two", "3": "three", "4": "four", "5": "five", "6": "six",
    "7": "seven", "8": "eight", "9": "nine",
}
for _ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
    NAMES[_ch] = _ch

# Where each shape comes from: table = 1968 SRI character-set table (repertoire and special
# glyph forms); traced = shape read from demo frames / 1968 screen photos; guessed = not seen,
# drawn in the same style.
TRACED = set("ABCDEFGHIKLMNOPRSTUVWXY0123456789.,:-/()[]↑·‾")
TABLE = set("⇥↲␣◇|_←")
SOURCE = {ch: ("traced" if ch in TRACED else "table" if ch in TABLE else "guessed")
          for ch in GLYPHS if ch != " "}
