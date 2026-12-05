"""Actual ink bounds in source-font ems, independent of ascent and line-box conventions."""
from functools import lru_cache
from fontTools.ttLib import TTFont
from fontTools.pens.boundsPen import BoundsPen

@lru_cache(maxsize=8)
def face_metrics(path):
    font = TTFont(str(path), lazy=True)
    return font.getBestCmap(), font.getGlyphSet(), font['hmtx'], font['head'].unitsPerEm

@lru_cache(maxsize=2048)
def ink(path, text):
    charmap, glyphs, metrics, em = face_metrics(path)
    xmin, ymin, xmax, ymax = float('inf'), float('inf'), -float('inf'), -float('inf')
    advance = 0
    for ch in str(text):
        name = charmap[ord(ch)]
        pen = BoundsPen(glyphs)
        glyphs[name].draw(pen)
        if pen.bounds:
            x0, y0, x1, y1 = pen.bounds
            xmin, xmax = min(xmin, advance + x0), max(xmax, advance + x1)
            ymin, ymax = min(ymin, y0), max(ymax, y1)
        advance += metrics[name][0]
    return tuple(v/em for v in (xmin,ymin,xmax,ymax,advance))
