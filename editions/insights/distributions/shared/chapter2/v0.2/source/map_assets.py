"""Render the atlas miniatures using the projection and geographic paths in the reviewed poster."""
import json
import math
from pathlib import Path
from xml.sax.saxutils import quoteattr

ROOT = Path(__file__).resolve().parent
CENTERS = {"US":(-100,39),"CN":(104,35),"DE":(10,51),"IN":(79,23),"BR":(-52,-13),
           "GB":(-2,54),"FR":(2,47),"NL":(5,52)}
COLORS = {"2.1":"#347DAB","2.2":"#087C78","2.3":"#A36620","2.4":"#79649C"}

def point(country, w, h):
    lon,lat = map(math.radians,CENTERS[country])
    a1,a2,a3,a4 = 1.340264,-.081106,.000893,.003796
    t=math.asin(math.sqrt(3)/2*math.sin(lat))
    xx=2*math.sqrt(3)*lon*math.cos(t)/(3*(9*a4*t**8+7*a3*t**6+3*a2*t*t+a1))
    yy=t*(a1+a2*t*t+a3*t**6+a4*t**8)
    scale=min(w/5.44,h/2.4)
    return (w-5.44*scale)/2+(xx+2.72)*scale, (h-2.4*scale)/2+(1.32-yy)*scale

def generate():
    data=json.loads((ROOT/'data/world-code-geometries.json').read_text())
    transition=json.loads((ROOT/'data/transition.json').read_text())
    _,top,w,h = data["crop"]
    def body(colored=False):
        return ''.join(f'<path d={quoteattr(p["d"])} fill="{p["fill"] if colored else "#DCE6EB"}" stroke="white" stroke-width=".75" stroke-linejoin="round"/>' for p in data["paths"])
    def save(name,parts):
        (ROOT/'assets'/f'{name}.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 {top} {w} {h}">'+''.join(parts)+'</svg>')
    neutral=body()
    for item in transition["maps"][:4]:
        parts=[neutral];m=max(item["points"].values());tone=COLORS[item["section"]]
        for k,val in sorted(item["points"].items(),key=lambda s:-s[1]):
            x,y=point(k,w,h);radius=29*math.sqrt(val/m)
            parts.append(f'<circle cx="{x:.3f}" cy="{y+top:.3f}" r="{radius:.3f}" fill="{tone}" fill-opacity=".87" stroke="white" stroke-width="1.5"/>')
        save('mini-'+item["section"].replace('.',''),parts)
    save('mini-25',[body(True)])
    # The two arrows indicate direction only. Exact amounts are typeset next to the map.
    (usx,usy),(cnx,cny)=[(x,y+top) for x,y in (point(k,w,h) for k in ('US','CN'))]
    pieces=[neutral]
    for tag,color,start,end,peak in [('toUS','#166C82',(cnx,cny-4),(usx,usy-4),-44),
                                     ('toCN','#A05E2D',(usx,usy+3),(cnx,cny+3),54)]:
        sx,sy=start;ex,ey=end;mx=(sx+ex)/2;my=(sy+ey)/2+peak
        pieces.append(f'<defs><marker id="{tag}" markerWidth="7" markerHeight="7" refX="6.4" refY="3.5" orient="auto" markerUnits="strokeWidth"><path d="M0 0 L7 3.5 L0 7 L1.7 3.5 Z" fill="{color}"/></marker></defs>')
        pieces.append(f'<path d="M{sx:.2f} {sy:.2f} Q{mx:.2f} {my:.2f} {ex:.2f} {ey:.2f}" fill="none" stroke="{color}" stroke-width="3.2" marker-end="url(#{tag})"/>')
    for x,y in ((usx,usy),(cnx,cny)):pieces.append(f'<circle cx="{x}" cy="{y}" r="5" fill="#183D4C" stroke="white" stroke-width="1.6"/>')
    save('crossing',pieces)
