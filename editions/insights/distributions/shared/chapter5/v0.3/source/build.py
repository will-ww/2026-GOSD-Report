"""Typeset an A4 book from structured text and editable SVG charts."""
from __future__ import annotations
import argparse
import base64
import collections
import io
import json
import os
import re
import subprocess
import tempfile
import unicodedata
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from html import escape
from pathlib import Path

import fitz
from PIL import ImageFont
from lxml import etree as ET

ROOT=Path(__file__).resolve().parent
SVG="http://www.w3.org/2000/svg"
XLINK="http://www.w3.org/1999/xlink"
W,H=1000.,1000.*297/210
LEFT,RIGHT=70.,930.
INK="#183045";MUT="#536978";TEAL="#006F6A";PURPLE="#863C88";LINE="#CFDADF";BLUE="#235D8F"
FONT="Noto Sans CJK SC";SERIF="Noto Serif CJK SC";NUM="Liberation Sans, Noto Sans CJK SC"
TITLE="全球开源大模型发展洞察"
FONTPATH=Path("/usr/share/fonts/opentype/noto")
ROWS=json.loads((ROOT/"pages.json").read_text())
REFS=json.loads((ROOT/"data/source-links.json").read_text())
SECTIONS={"5.1":"供给与贡献","5.2":"网络与影响力","5.3":"开源开放与分级体系"}
MEASURE=[]

@lru_cache(None)
def font(family,bold):
    if family==NUM:
        p=Path("/usr/share/fonts/truetype/liberation2")/("LiberationSans-Bold.ttf" if bold else "LiberationSans-Regular.ttf")
        if p.exists():return ImageFont.truetype(str(p),120)
    face="Serif" if family==SERIF else "Sans"
    p=FONTPATH/f"Noto{face}CJK-{'Bold' if bold else 'Regular'}.ttc"
    return ImageFont.truetype(str(p),120,index=2)
def width(string,size,family=FONT,bold=False):
    return font(family,bold).getlength(str(string))*size/120
def splitlines(t,size,maxwidth,family=SERIF,bold=False,keep_words=False):
    tokens=re.findall(r'[A-Za-z0-9]+(?:[./+%–—-][A-Za-z0-9]+)*(?:[%])?|[ ]+|.',t)
    lines=[];line=""
    closing="，。！？；：、）】》〉」”’％%…"
    opening="（《〈「“‘【"
    for tok in tokens:
        test=(line+tok).rstrip()
        if width(test,size,family,bold)<=maxwidth or not line:
            line+=tok;continue
        if tok in closing and width(test,size,family,bold)<=maxwidth+size*.55:
            line+=tok;continue
        if tok in closing and len(line.strip())>1:
            word = re.search(r"[A-Za-z0-9]+(?:[./+%–—-][A-Za-z0-9]+)*%?$", line) if keep_words else None
            carry_from = word.start() if word and word.start() else len(line)-1
            carry=line[carry_from:];line=line[:carry_from];lines.append(line.strip());line=carry+tok
        elif line and line[-1] in opening:
            carry=line[-1];lines.append(line[:-1].strip());line=carry+tok.lstrip()
        else:
            lines.append(line.strip());line=tok.lstrip()
    if line.strip():lines.append(line.strip())
    return lines

def attr(t):return escape(str(t),quote=True)
def norm(t):return unicodedata.normalize('NFKC',t)

class Sheet:
    def __init__(self,number):
        self.n=number;self.links=[];self.measures=[]
        self.svg=[f'<svg xmlns="{SVG}" xmlns:xlink="{XLINK}" width="210mm" height="297mm" viewBox="0 0 {W} {H:.6f}"><title>第 {number} 页</title>']
        self.rect(0,0,W,H,"white")
    def rect(self,x,y,w,h,col,stroke="none",sw=0):
        self.svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{col}" stroke="{stroke}" stroke-width="{sw}"/>')
    def line(self,x,y,xx,yy,col=LINE,sw=1):
        self.svg.append(f'<line x1="{x}" y1="{y}" x2="{xx}" y2="{yy}" stroke="{col}" stroke-width="{sw}"/>')
    def circle(self,x,y,r,fill,stroke="none",sw=0):
        self.svg.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
    def text(self,x,y,txt,size=18,col=INK,bold=False,face=FONT,align="start"):
        self.svg.append(f'<text x="{x}" y="{y}" font-family="{face}" font-size="{size}" fill="{col}" font-weight="{700 if bold else 400}" text-anchor="{align}">{escape(str(txt))}</text>')
    def para(self,x,y,txt,sz,w,leading,face=SERIF,col=INK,bold=False):
        lines=splitlines(txt,sz,w,face,bold,keep_words=self.n>=105)
        for i,line in enumerate(lines):self.text(x,y+leading*i,line,sz,col,bold,face)
        return y+leading*(len(lines)-1)
    def asset(self,path,x,y,w,h):
        doc=ET.parse(str(path)).getroot();doc.set('x',str(x));doc.set('y',str(y));doc.set('width',str(w));doc.set('height',str(h))
        self.svg.append(ET.tostring(doc,encoding='unicode'))
    def raster(self,path):
        b64=base64.b64encode(path.read_bytes()).decode()
        self.svg.append(f'<image x="0" y="0" width="{W}" height="{H:.5f}" preserveAspectRatio="none" xlink:href="data:image/jpeg;base64,{b64}"/>')
    def click(self,box,target):self.links.append([box,target])
    def save(self,path):
        root = ET.fromstring(("".join(self.svg) + "</svg>").encode("utf-8"))
        for label in root.iter(f"{{{SVG}}}text"):
            value = label.text
            if not value or len(label) or not re.search(r"[A-Za-z0-9]", value):
                continue
            family = "Liberation Serif" if "Serif" in label.get("font-family", "") else "Liberation Sans"
            # Explicit lining numerals keep the PDF's searchable text and its
            # CJK/Latin typesetting in agreement in all supported PDF readers.
            label.text = None
            label.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
            for run in re.findall(r"[\x20-\x7E]+|[^\x20-\x7E]+", value):
                span = ET.SubElement(label, f"{{{SVG}}}tspan")
                span.text = run
                if run.isascii() and re.search(r"[A-Za-z0-9]", run):
                    span.set("font-family", family)
        ET.ElementTree(root).write(str(path), encoding="utf-8", xml_declaration=True)
        return self.links

def header(p):
    p.asset(ROOT/"assets/osdgs.svg",LEFT,36,37,37)
    p.text(117,62,"GOSD 2026",15,"#2B455C",True,NUM)
    p.text(208,62,"全球开源发展报告 · 精要版",13.3,MUT)
    p.text(RIGHT,62,"第五章　"+TITLE,13.3,MUT,align="end")
    p.line(LEFT,100,RIGHT,100,LINE,1.15);p.rect(LEFT,98.5,58,3.2,PURPLE)
    for i,c in enumerate(["#3490AB","#329AB6","#429F87","#76A973","#9BB35E","#B7AB52","#D39A54","#CA7C79","#A76CA2","#846DA3"]):
        p.rect(657+i*27.8,99.2,23.8,1.7,c)
def footer(p):
    p.line(LEFT,1353,RIGHT,1353);p.text(LEFT,1381,"GOSD 2026　·　全球开源发展报告",12.8,MUT)
    p.text(RIGHT,1383,p.n,19.5,INK,True,NUM,align="end")

def cover():
    p=Sheet(95);p.raster(ROOT/"assets/chapter-background.jpg")
    p.text(80,66,"GOSD",24,INK,True,SERIF);p.text(222,65,"2026 全球开源发展报告 · 精要版",15,MUT);p.line(80,88,920,88,"#CAD5E1",1)
    p.text(920,65,"正文评审稿 v0.3　·　2026.12.05",15,MUT,align="end")
    p.asset(ROOT/"assets/osdgs.svg",80,133,135,135);p.text(148,213,"GOSD",22,INK,True,SERIF,"middle")
    p.text(259,155,"第五章 / CHAPTER 05",20,PURPLE,True);p.text(255,218,TITLE,42,INK,True,SERIF);p.text(259,264,"Global Open Model Ecosystem",22,INK,False,SERIF)
    p.text(82,428,"从开放供给，走向全球协作与公共能力",27,"#77427D",True,SERIF)
    p.para(82,480,"第四章梳理了训练、部署模型所依赖的技术。本章跟随一个模型从发布到再开发的过程，观察谁提供模型和数据，谁沿用它做出下一版，以及哪些材料和权利使后来的团队能够继续开发和维护。",20.2,833,35,SERIF)
    p.text(82,630,"本章阅读路径",17,PURPLE,True)
    rows=[("5.1","供给与贡献","HF 资源从哪里来？谁在发布模型和数据集？",96,99),("5.2","网络与影响力","沿着版本声明，追踪后来的团队怎样接着开发。",100,103),("5.3","开源开放与分级体系","核对材料与许可，判断第三方能使用、验证和再创造到哪一步。",104,108)]
    for i,(num,title,sub,a,b) in enumerate(rows):
        y=658+i*125;p.rect(82,y,838,106,"#FFFFFF");p.rect(82,y,4,106,"#984F99")
        p.text(100,y+43,num,26,PURPLE,True,NUM);p.text(187,y+43,title,23,INK,True)
        p.text(188,y+77,sub,16.7,MUT);p.text(900,y+52,f"{a}–{b}",19,INK,True,NUM,'end')
        p.click([82,y,920,y+106],a)
    p.para(82,1159,"主统计期为 2025 年 7 月 1 日至 2026 年 6 月 30 日。各图分别标明年度新增、期后快照与版本评价的取数时间。",16.5,833,27,SERIF,MUT)
    p.text(82,1231,"第五章回望与第六章预告见第 109 页。",16.5,TEAL);p.click([80,1206,476,1239],109)
    footer(p);return p

def content(row):
    p=Sheet(row['page']);header(p);footer(p)
    p.text(LEFT,161,row["section"],33.5,INK,True,NUM)
    p.text(159,161,row["title"],33,INK,True)
    lead_end=p.para(LEFT,201,row["lead"],19.25,860,27,SERIF,"#3C5160")
    if lead_end>231:raise ValueError(f"Lead in {p.n} reaches {lead_end}")
    p.asset(ROOT/"charts"/(row["chart"]+".svg"),LEFT,247,860,692.3)
    cap=p.para(LEFT,971,row['caption'],14.4,858,21,FONT,MUT)
    if cap>1000:raise ValueError(f"Caption in {p.n} reaches {cap}")
    notes=row["notes"];bounds=[]
    for i,(title,body) in enumerate(notes):
        x=LEFT+(i%2)*446 if len(notes)==4 or i<2 else LEFT
        y=1039 if i<2 else 1181
        w=408 if len(notes)==4 or i<2 else 857
        p.circle(x+9,y-6.3,8.2,"white",TEAL,1.2);p.text(x+9,y-1.4,str(i+1),14,TEAL,True,NUM,"middle")
        if width(title,19.1,FONT,True)>w-30:raise ValueError(f"Note title in {p.n}: {title}")
        p.text(x+25,y,title,19.1,TEAL,True)
        end=p.para(x,y+32,body,18.9,w,26.5,SERIF)
        bounds.append(round(end,1))
        if (i<2 and end>1158) or end>1306:raise ValueError(f"Note {i+1} of {p.n} reaches {end}: {body}")
    p.text(LEFT,1326,"数据与依据",13.3,MUT)
    x=LEFT+84
    for key in row["sources"]:
        label,link=REFS[key];wi=width(label,13.4,FONT)
        p.text(x,1326,label,13.4,TEAL);p.line(x,1330,x+wi,1330,"#8EB6B5",.7);p.click([x-1,1309,x+wi+2,1333],link);x+=wi+23
    MEASURE.append({"page":p.n,"lead_last_baseline":lead_end,"caption_last_baseline":cap,"note_last_baselines":bounds})
    return p

def closing():
    p = Sheet(109)
    header(p)
    footer(p)
    x, y, scale = LEFT, 122, .86
    p.asset(ROOT / "charts/chapter-transition.svg", x, y, 860, 1385 * scale)
    for left, dest in [(0, 97), (345, 101), (689, 106)]:
        p.click([x + left*scale, y + 190*scale, x + (left+311)*scale, y + 489*scale], dest)
    p.text(LEFT,1326,"数据与依据",13.3,MUT)
    xx=LEFT+84
    for key in ("asset","flow","rating","next","appendix"):
        label, url=REFS[key]
        wi=width(label,13.4,FONT)
        p.text(xx,1326,label,13.4,TEAL)
        p.line(xx,1330,xx+wi,1330,"#8EB6B5",.7)
        p.click([xx-1,1309,xx+wi+2,1333],url)
        xx+=wi+23
    return p

def export_pdf(svg):
    target=svg.with_suffix(".pdf")
    proc=subprocess.run(["inkscape",str(svg),"--export-type=pdf","--export-area-page","--export-filename="+str(target)],capture_output=True)
    if proc.returncode or not target.is_file():raise RuntimeError(proc.stderr.decode(errors="replace"))
    return target

def tidy_unicode(doc):
    # Cairo sometimes chooses a Kangxi compatibility radical for a shared CJK glyph.
    # Correct only Unicode targets inside bfchar blocks. Leave glyph codes untouched.
    count=0
    shared_glyphs = {"⻓": "长", "⻬": "齐", "⻆": "角", "⻰": "龙"}
    def source_character(char):
        code = ord(char)
        if 0x2E80 <= code <= 0x2FDF or 0xF900 <= code <= 0xFAFF:
            return shared_glyphs.get(char, unicodedata.normalize("NFKC", char))
        return char
    def fixblock(m):
        def one(pair):
            nonlocal count
            raw=pair.group(2)
            try:
                st=bytes.fromhex(raw.decode()).decode("utf-16-be")
                new=''.join(source_character(c) for c in st)
                if st==new:return pair.group(0)
                count+=1;return b'<'+pair.group(1)+b'> <'+new.encode("utf-16-be").hex().encode()+b'>'
            except (ValueError,UnicodeError):return pair.group(0)
        return re.sub(rb'<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>',one,m.group(0))
    for i in range(1,doc.xref_length()):
        if not doc.xref_is_stream(i):continue
        if '/Length' not in doc.xref_object(i):continue
        src=doc.xref_stream(i)
        if not src or b'begincmap' not in src or b'beginbfchar' not in src:continue
        new=re.sub(rb'\d+\s+beginbfchar.*?endbfchar',fixblock,src,flags=re.S)
        if new!=src:doc.update_stream(i,new)
    return count

def main():
    parser=argparse.ArgumentParser();parser.add_argument("output",nargs="?",type=Path,default=ROOT/"GOSD_2026_第五章_全球开源大模型发展洞察_正文评审稿_v0.3.pdf")
    parser.add_argument("--work",type=Path);args=parser.parse_args()
    scratch=tempfile.TemporaryDirectory();work=(args.work or Path(scratch.name)).resolve();work.mkdir(exist_ok=True,parents=True)
    book=[cover()]+[content(r) for r in ROWS]+[closing()]
    all_links=[];arts=[]
    for sheet in book:
        fn=work/f"page-{sheet.n}.svg";all_links.append(sheet.save(fn));arts.append(fn)
    with ThreadPoolExecutor(max_workers=3) as pool:pdfs=list(pool.map(export_pdf,arts))
    bookpdf=fitz.open()
    for f in pdfs:
        with fitz.open(f) as src:bookpdf.insert_pdf(src,links=False)
    for i,links in enumerate(all_links):
        pg=bookpdf[i];sx=pg.rect.width/W;sy=pg.rect.height/H
        for box,dest in links:
            x,y,xx,yy=box;rect=fitz.Rect(x*sx,y*sy,xx*sx,yy*sy)
            link=({'kind':fitz.LINK_GOTO,'page':dest-95,'to':fitz.Point(0,0)} if isinstance(dest,int) else {'kind':fitz.LINK_URI,'uri':dest})
            pg.insert_link(dict(link,**{'from':rect}))
    toc=[[1,'第五章　'+TITLE,1]];current=None
    for row in ROWS:
        n=row['page']-94
        if current!=row['section']:
            current=row['section'];toc.append([2,current+'　'+SECTIONS[current],n])
        toc.append([3,row['title'],n])
    toc.append([2,'第五章回望与第六章预告｜从模型复用到长期维护',15]);bookpdf.set_toc(toc)
    bookpdf.set_page_labels([{'startpage':0,'prefix':'','style':'D','firstpagenum':95}])
    bookpdf.set_metadata({'title':'第五章 全球开源大模型发展洞察｜正文评审稿 v0.3','author':'《2026 全球开源发展报告》编制组','subject':'COSSI 中文精要版 · 第 95–109 页','keywords':'GOSD 2026, Hugging Face, ModelRank, 开源开放分级'})
    corrected=tidy_unicode(bookpdf)
    out=args.output.resolve();out.parent.mkdir(parents=True,exist_ok=True)
    bookpdf.save(out,garbage=4,deflate=True);bookpdf.close()
    if args.work:
        (work/"measure.json").write_text(json.dumps(MEASURE,indent=2));(work/"annotations.json").write_text(json.dumps(all_links,ensure_ascii=False,indent=2))
    print(f"{out.name} · {len(book)} pages · {sum(map(len,all_links))} links · {corrected} normalized mappings")
if __name__=="__main__":main()
