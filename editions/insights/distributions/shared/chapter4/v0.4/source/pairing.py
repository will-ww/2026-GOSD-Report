"""Book geometry shared by charts, readable text, callouts and their link targets (mm)."""
import csv
import re
from dataclasses import dataclass
from functools import lru_cache
from lxml import etree as ET

from typeset import R, B, load, dump, width, wrap

with (R/'editorial/图文对照.tsv').open(encoding='utf-8', newline='') as stream:
    READINGS = {}
    for row in csv.DictReader(stream, delimiter='\t'):
        READINGS.setdefault(row['小节图键'], []).append((row['定位'], row['解读标题'], row['解读正文']))

CROPS = load(R/'evidence/art-crops.json')
TONES = ['pine', 'lagoon', 'plum', 'warm']
RADIUS, SIZE = 2.26, 8.0
LEFT, RIGHT = 13.0, 197.0
WIDTH = RIGHT - LEFT
FIG_TOP = 47.0
NOTE_BOTTOM = 275.6
ORIGINAL = ['4-1', '4-2', '4-3a', '4-3b', '4-4']
FIGROOT = B/'typeset-figures'
FIGROOT.mkdir(parents=True, exist_ok=True)


@dataclass(frozen=True)
class Note:
    x: float
    heading_y: float
    body_y: float
    width: float
    lines: tuple
    tag: str
    subtitle: str


BODY = 9.25
LEADING = 4.40


@lru_cache(None)
def note_layout(key):
    entries = READINGS[key]
    columns = 2 if len(entries) == 4 else len(entries)
    gap = 5.0 if columns == 2 else 4.6
    cell = (WIDTH-(columns-1)*gap)/columns
    lines = [tuple(wrap(body, cell-.65, BODY, 'serif')) for _, _, body in entries]
    heading_y = 5.25
    notes = []
    for first in range(0, len(entries), columns):
        base = heading_y + 5.0
        row_max = base
        for j, (_, title, _) in enumerate(entries[first:first+columns], first):
            tag, subtitle = title.split('｜', 1)
            notes.append(Note(LEFT+(j%columns)*(cell+gap), heading_y, base, cell, lines[j], tag, subtitle))
            row_max = max(row_max, base+(len(lines[j])-1)*LEADING)
        # The next pair follows the last printed line of the taller of the two columns.
        heading_y = row_max + 6.7
    cap = {'22':240.0, '33':240.0, '43':239.0}.get(key,253.0)
    top = min(cap, NOTE_BOTTOM-row_max)
    if not 238.0 < top < 255:
        raise ValueError((key, 'notes outside the common grid', top))
    return top, tuple(Note(n.x, n.heading_y+top, n.body_y+top, n.width, n.lines, n.tag, n.subtitle) for n in notes)


def layout(key):
    """Translate and uniformly scale source-coordinate artwork into its target rectangle."""
    end = note_layout(key)[0] - 3.35
    top = FIG_TOP
    if key == '26':
        end -= 86.0
    if key == '43':
        top, end = 53.0, 197.0
    if key == '61':
        end -= 15.0
    x0, y0, x1, y1 = CROPS[key]
    max_width = 179.2 if key in ('22','26','33','43') else WIDTH
    # Leave a small optical gutter for headings whose callout sits on the left.
    if any(loc.startswith('g:') for loc,_,_ in READINGS[key]) and key!='43':
        max_width = min(max_width,180.0)
    scale = min(max_width/(x1-x0), (end-top)/(y1-y0))
    w, h = (x1-x0)*scale, (y1-y0)*scale
    # Small unused fractions of a line can be balanced. Wider panoramas begin
    # at the same baseline; the lower interval is used for their companion figure.
    gap = end-top-h
    y = top if key in ('26','61') else top + max(0,gap)*.50
    return (105-w/2, y, scale, list(CROPS[key]))


NATIVE_BOTTOM = {'p61':221.4, 'p62':221.4, 'p63':215.1, 'p64':215.5, 'p65':219.8}
POSITION = re.compile(r'\\Pos\{([\d.]+)\}\{([\d.]+)\}')
FONT = re.compile(r'\\fontsize\{([\d.]+)bp\}\{([\d.]+)bp\}')
GRAPHIC = re.compile(r'(width|height)=([\d.]+)mm')


def native_xy(key, x, y):
    # The two project catalogues already fill the text width. Preserve their
    # glyph and logo sizes. Redistribute vertical pitch to the freed space.
    if key in ('p61','p62'):
        return x, FIG_TOP+(y-51.6)*(note_layout(key)[0]-3.1-FIG_TOP)/(NATIVE_BOTTOM[key]-51.6)
    sx = WIDTH/180
    sy = (note_layout(key)[0]-3.1-FIG_TOP)/(NATIVE_BOTTOM[key]-51.6)
    return LEFT+(x-15)*sx, FIG_TOP+(y-51.6)*sy


def set_file(target, content):
    if not target.exists() or target.read_bytes() != content:
        target.write_bytes(content)


def reserve_native(key):
    source = R/'art'/(ORIGINAL[int(key[1:])-61]+'.tex')
    lines = source.read_text().splitlines()
    positions = {}
    chosen = {loc[2:]: idx for idx,(loc, _, _) in enumerate(READINGS[key],1)}
    # Width-constrained, already continuous tables. Increase row pitch and logo
    # size independently, retaining undistorted glyphs and replayable link rectangles.
    font_factor = 1.0 if key in ('p61','p62') else 1.045
    logo_factor = 1.0 if key in ('p61','p62') else 1.07
    out = []
    for line in lines:
        label = next((t for t in chosen if line.endswith('}'+t+'};')), None)
        if label:
            point = POSITION.search(line)
            ox, oy = map(float, point.groups())
            x, y = native_xy(key, ox, oy)
            sz = float(FONT.search(line)[1])*font_factor
            positions[chosen[label]] = (x+2.2, y-sz*.35278*.345)
        def mapped(m):
            x,y = native_xy(key,*map(float,m.groups()))
            return r'\Pos{'+f'{x+(5.75 if label else 0):.3f}'+'}{'+f'{y:.3f}'+'}'
        line = POSITION.sub(mapped, line)
        line = FONT.sub(lambda m: r'\fontsize{'+f'{float(m[1])*font_factor:.3f}'+'bp}{'+f'{float(m[2])*font_factor:.3f}'+'bp}', line)
        line = GRAPHIC.sub(lambda m:m[1]+'='+f'{float(m[2])*logo_factor:.3f}'+'mm',line)
        out.append(line)
    if len(positions) != len(chosen):
        raise ValueError((key, chosen, positions))
    set_file(FIGROOT/source.name, ('\n'.join(out)+'\n').encode())
    return positions


def reserve_svg(key):
    source = R/'art'/('chart-'+key+'.svg')
    doc = ET.parse(str(source))
    nodes = doc.xpath('//*[local-name()="text" and @x and @y]')
    fx, fy, scale, (left, top, right, bottom) = layout(key)
    positions = {}
    for i,(loc, _, _) in enumerate(READINGS[key],1):
        if loc.startswith('n:'):
            continue
        mode, coords = loc.split(':',1)
        x,y = map(float,coords.split(','))
        matches = [node for node in nodes if abs(float(node.get('x'))-x)<.91 and abs(float(node.get('y'))-y)<.81]
        if len(matches) != 1 or matches[0].get('text-anchor','start') != 'start':
            raise ValueError((key, loc, len(matches)))
        node = matches[0]
        x,y,size = float(node.get('x')),float(node.get('y')),float(node.get('font-size',18))
        cx = fx+(x-left)*scale
        if mode == 'g':
            cx -= RADIUS+1.05
        else:
            cx += RADIUS
            node.set('x', f'{x+5.7/scale:.3f}')
        cy = fy+(y-top-size*.345)*scale
        if not (8.7 < cx < 197 and fy-1 < cy < fy+(bottom-top)*scale+1):
            raise ValueError((key, loc,cx,cy))
        positions[i] = (cx,cy)
    set_file(FIGROOT/source.name, ET.tostring(doc, encoding='UTF-8', xml_declaration=True))
    return positions


def prepare_figures():
    anchors = {}
    for key in READINGS:
        if key.startswith('p'):
            positions = reserve_native(key)
        elif key=='43p':
            positions = {}
        else:
            positions = reserve_svg(key)
        anchors[key] = {str(i):[round(x,4),round(y,4)] for i,(x,y) in positions.items()}
    dump(B/'figure-anchors.json',anchors)
