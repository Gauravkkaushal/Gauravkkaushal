"""Turn text into SVG paths so the profile images look the same everywhere.

GitHub shows README images through <img>, which cannot load web fonts, so every
word in the banner, cards and stats card is drawn as outlines from the fonts in
scripts/fonts (all SIL Open Font License).
"""

from __future__ import annotations

import io
from functools import lru_cache
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

FONT_DIR = Path(__file__).parent / "fonts"

FONTS = {
    "display": "bricolage-grotesque-latin-800-normal.woff2",
    "display-bold": "bricolage-grotesque-latin-700-normal.woff2",
    "sans": "instrument-sans-latin-400-normal.woff2",
    "sans-medium": "instrument-sans-latin-500-normal.woff2",
    "sans-semibold": "instrument-sans-latin-600-normal.woff2",
    "mono": "jetbrains-mono-latin-400-normal.woff2",
    "mono-medium": "jetbrains-mono-latin-500-normal.woff2",
}


def _num(v: float) -> str:
    s = f"{v:.1f}"
    return s[:-2] if s.endswith(".0") else s


class Font:
    def __init__(self, path: Path):
        tt = TTFont(path)
        tt.flavor = None
        buf = io.BytesIO()
        tt.save(buf)
        self.tt = TTFont(io.BytesIO(buf.getvalue()))
        self.hb_font = hb.Font(hb.Face(buf.getvalue()))
        self.upem = self.tt["head"].unitsPerEm
        self.glyphs = self.tt.getGlyphSet()
        self.order = self.tt.getGlyphOrder()

    def _shape(self, text: str):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.hb_font, buf, {"kern": True, "liga": False, "calt": False})
        return buf.glyph_infos, buf.glyph_positions

    def width(self, text: str, size: float, tracking: float = 0) -> float:
        _, pos = self._shape(text)
        scale = size / self.upem
        return sum(p.x_advance for p in pos) * scale + tracking * max(len(pos) - 1, 0)

    def path(self, text: str, size: float, x: float, y: float,
             anchor: str = "start", tracking: float = 0) -> str:
        infos, pos = self._shape(text)
        scale = size / self.upem
        w = self.width(text, size, tracking)
        if anchor == "middle":
            x -= w / 2
        elif anchor == "end":
            x -= w
        pen = SVGPathPen(self.glyphs, ntos=_num)
        cursor = 0.0
        for info, p in zip(infos, pos):
            name = self.order[info.codepoint]
            gx = x + (cursor + p.x_offset) * scale
            tp = TransformPen(pen, (scale, 0, 0, -scale, gx, y - p.y_offset * scale))
            self.glyphs[name].draw(tp)
            cursor += p.x_advance + tracking / scale
        return pen.getCommands()


@lru_cache(maxsize=None)
def font(kind: str) -> Font:
    return Font(FONT_DIR / FONTS[kind])


def text(s: str, kind: str, size: float, x: float, y: float, fill: str,
         anchor: str = "start", tracking: float = 0, extra: str = "") -> str:
    d = font(kind).path(s, size, x, y, anchor, tracking)
    return f'<path d="{d}" fill="{fill}"{(" " + extra) if extra else ""}/>'


def width(s: str, kind: str, size: float, tracking: float = 0) -> float:
    return font(kind).width(s, size, tracking)


def wrap(s: str, kind: str, size: float, max_width: float) -> list[str]:
    lines, line = [], ""
    for word in s.split():
        trial = f"{line} {word}".strip()
        if line and width(trial, kind, size) > max_width:
            lines.append(line)
            line = word
        else:
            line = trial
    if line:
        lines.append(line)
    return lines
