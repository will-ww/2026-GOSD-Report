"""Export the fourteen editable SVG pages and their in-document navigation.

Usage: python build.py [out.pdf]
Requires Inkscape and PyMuPDF. The SVGs embed their artwork and contain the final
typeset text. No network requests are made during export.
"""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import argparse
import json
import re
import subprocess
import tempfile
import unicodedata

import fitz

ROOT = Path(__file__).resolve().parent

def canonicalize_glyphs(doc):
    """Prefer the Chinese character when a font also maps a glyph to a radical."""
    radicals = {"⻓": "长", "⻬": "齐", "⻆": "角", "⻰": "龙"}
    aliases = {"戶": "户", "―": "—"}
    def canonical(ch):
        if 0x2E80 <= ord(ch) <= 0x2FDF or 0xF900 <= ord(ch) <= 0xFAFF:
            ch = radicals.get(ch, unicodedata.normalize("NFKC", ch))
        return aliases.get(ch, ch)
    def update_block(block):
        def pair(m):
            try:
                old = bytes.fromhex(m[2].decode()).decode("utf-16-be")
                new = "".join(map(canonical,old))
                if old != new:
                    return b"<"+m[1]+b"> <"+new.encode("utf-16-be").hex().encode()+b">"
            except (ValueError, UnicodeError):
                pass
            return m[0]
        return re.sub(rb"<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>",pair,block[0])
    for ref in range(1,doc.xref_length()):
        if not doc.xref_is_stream(ref) or "/Length" not in doc.xref_object(ref):
            continue
        raw=doc.xref_stream(ref)
        if b"begincmap" in raw and b"beginbfchar" in raw:
            fixed = re.sub(rb"\d+\s+beginbfchar.*?endbfchar",update_block,raw,flags=re.S)
            if fixed != raw:
                doc.update_stream(ref,fixed)

def export(page, stage):
    out = stage / f"{page['folio']}.pdf"
    source = ROOT/page["file"]
    cmd = ["inkscape",str(source),"--export-area-page","--export-type=pdf",
           "--export-filename="+str(out)]
    subprocess.run(cmd, check=True, capture_output=True, text=True)
    return out

def build(out):
    spec = json.loads((ROOT/"navigation.json").read_text(encoding="utf-8"))
    pages=spec["pages"]
    index = {p["folio"]:i for i,p in enumerate(pages)}
    out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp, fitz.open() as doc:
        stage=Path(tmp)
        with ThreadPoolExecutor(max_workers=3) as worker:
            singles=list(worker.map(lambda p:export(p,stage),pages))
        for single in singles:
            with fitz.open(single) as part:
                assert len(part)==1
                doc.insert_pdf(part,links=False)
        canonicalize_glyphs(doc)
        scale_x=doc[0].rect.width/spec["width"]
        scale_y=doc[0].rect.height/spec["height"]
        for page,drawing in zip(doc,pages,strict=True):
            for link in drawing["links"]:
                x,y,r,b=link["box"]
                page.insert_link({"kind":fitz.LINK_GOTO,"page":index[link["folio"]],
                    "from":fitz.Rect(x*scale_x,y*scale_y,r*scale_x,b*scale_y),
                    "to":fitz.Point(0,link["y"]*scale_y)})
        doc.set_toc([[e["level"],e["label"],index[e["folio"]]+1,e["y"]*scale_y]
                     for e in spec["outline"]],collapse=3)
        doc.set_page_labels([{"startpage":0,"prefix":"","style":"D","firstpagenum":pages[0]["folio"]}])
        doc.set_metadata({"title":spec["title"]+"｜"+spec["edition"],
                          "author":"《2026 全球开源发展报告》编制组",
                          "subject":f"第六章 · 书页 {pages[0]['folio']}–{pages[-1]['folio']} · 正文清洁版 v"+spec["version"],
                          "keywords":"全球开源发展报告, 十二项关键洞察, 十大前瞻预测, 十大政策建议, OSDI, 可持续发展目标, OpenRank, 全球南方, 开源模型, 开源人才"})
        # Supply checkable evidence without adding citations or workflow notes to printed pages.
        attachments = [
            ("outlook-methods.csv", "图表数据/十大前瞻预测_线索与核验.csv", "十大前瞻预测的基线、时间、统计范围与核验方法"),
            ("policy-actions.csv", "图表数据/十大政策建议_行动与交付.csv", "十大政策建议的牵头方、首项交付与核验办法"),
            ("methods-and-sources.md", "写作与政策依据.md", "报告证据、国际规则及重要术语的说明"),
        ]
        for key, relative_path, description in attachments:
            source = ROOT / relative_path
            doc.embfile_add(key, source.read_bytes(), filename=key, ufilename=source.name, desc=description)
        doc.set_language("zh-CN")
        doc.set_pagelayout("OneColumn")
        doc.save(out,garbage=4,deflate=True)

if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",nargs="?",type=Path,default=Path("GOSD_第六章_关键洞察、前瞻预测与政策建议.pdf"))
    build(parser.parse_args().output.resolve())
