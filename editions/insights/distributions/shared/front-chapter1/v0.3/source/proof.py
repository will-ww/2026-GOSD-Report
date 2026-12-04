"""Render every page and measure the printed numerical and letter markers at 300 dpi."""
import json
from pathlib import Path
import fitz
import numpy as np
from PIL import Image,ImageChops,ImageDraw
B=Path(__file__).resolve().parent/'.build'
E=Path(__file__).resolve().parent/'evidence'
def mark_file(name):
    local=B/name
    return local if local.exists() else E/name

MM=72/25.4
DPI=300
SCALE=DPI/72
COLLATE={10:11,12:13}
def records():
    groups={}
    for key,values in json.loads(mark_file('print-marks.json').read_text()).items():
        groups[int(key)]=[v for v in values if 'r' in v]
    for key,values in json.loads(mark_file('native-marks.json').read_text()).items():
        k=int(key);groups.setdefault(COLLATE.get(k,k),[]).extend(values)
    return groups

def inspect_mark(pg,m):
    # Base the measurement on the glyph's actual bounding rectangle inside the ring.
    radius=m['r']*MM;cx=m['x']*MM;cy=m['y']*MM
    clip=fitz.Rect(cx-radius-1,cy-radius-1,cx+radius+1,cy+radius+1)
    pix=pg.get_pixmap(matrix=fitz.Matrix(SCALE,SCALE),clip=clip,colorspace=fitz.csGRAY,alpha=False,annots=False)
    a=np.frombuffer(pix.samples,dtype='uint8').reshape(pix.height,pix.width)
    yy,xx=np.indices(a.shape);X=xx+pix.x+.5-cx*SCALE;Y=yy+pix.y+.5-cy*SCALE
    rad=radius*SCALE
    inside=(X*X+Y*Y)<(.82*rad)**2
    if m['square']:inside=(abs(X)<.82*rad)&(abs(Y)<.82*rad)
    enough=a[inside]
    bright=sum(m['ink'])>2.80
    # Sampling the extrema of raster ink avoids assumptions about the source PDF colour profile.
    lo,hi=int(enough.min()),int(enough.max())
    chosen=inside&((a>(lo+hi)/2) if bright else (a<(lo+hi)/2))
    assert hi-lo>40 and np.any(chosen),(pg.number+1,m['text'],lo,hi)
    dx=float((X[chosen].max()+X[chosen].min())/2/(SCALE*MM))
    dy=float((Y[chosen].max()+Y[chosen].min())/2/(SCALE*MM))
    return round(dx,3),round(dy,3)

def render_review(doc,root):
    root.mkdir(exist_ok=True,parents=True)
    for gray in (False,True):
        sheets=[]
        for i,p in enumerate(doc):
            if i%12==0:sheets.append(Image.new('RGB',(4*222,3*328),(223,225,227)))
            pix=p.get_pixmap(matrix=fitz.Matrix(1.24,1.24),colorspace=fitz.csGRAY if gray else fitz.csRGB,alpha=False,annots=False)
            im=Image.frombytes('L' if gray else 'RGB',(pix.width,pix.height),pix.samples)
            if i+1 in (5,14,15,20,21,27,29,30,33,34,35):
                im.save(root/f'{i+1:02d}-{"gray" if gray else "color"}.png')
            im.thumbnail((216,305),Image.Resampling.LANCZOS)
            j=i%12;x=(j%4)*222+3;y=(j//4)*328+3
            sheets[-1].paste(im,(x,y));ImageDraw.Draw(sheets[-1]).text((x+4,y+307),f'{i+1}',fill='black')
        for k,im in enumerate(sheets):im.save(root/f'{"gray" if gray else "color"}-{k+1}.jpg',quality=89)

def print_test(doc):
    marks=records()
    measured=[]
    for n,batch in sorted(marks.items()):
        for m in batch:
            dx,dy=inspect_mark(doc[n-1],m)
            measured.append({'物理页':n,'文字':m['text'],'类型':m['role'],'圆心_毫米':[m['x'],m['y']],'偏移_毫米':[dx,dy]})
    return measured

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('pdf',type=Path);p.add_argument('destination',type=Path);args=p.parse_args()
    with fitz.open(args.pdf) as doc:
        render_review(doc,args.destination)
        r=print_test(doc)
        (args.destination/'markers.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
        print('Number of marks',len(r),'Largest offsets',sorted(r,key=lambda a:max(map(abs,a['偏移_毫米'])),reverse=True)[:6])
