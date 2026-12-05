"""Export the 20 numbered charts, the ranking guide and the chapter transition as SVGs with editable text."""
import argparse
import re
from pathlib import Path
from xml.etree import ElementTree

import fitz

ROOT = Path(__file__).resolve().parent
MM = 72 / 25.4

def export(pdf, folder):
    folder.mkdir(exist_ok=True, parents=True)
    with fitz.open(pdf) as doc:
        for i, page in enumerate(doc):
            label = page.get_label()
            if label == "35":
                continue
            name={'36':'guide-ranking-methods','57':'chapter3-to-chapter4'}.get(label,f'fig-3-{int(label)-36:02}')
            with fitz.open() as one:
                one.insert_pdf(doc,from_page=i,to_page=i,links=False)
                art=one[0]
                coords=(15.65,18.2,194.35,275.4) if label in ('36','57') else (15.65,50.4,194.35,276.9 if label in ('47','48','50') else 196.9)
                box=fitz.Rect(*(v*MM for v in coords))
                art.clip_to_rect(box);art.set_cropbox(box);art.clean_contents()
                svg=art.get_svg_image(text_as_path=False)
            # Subset names vary across builds. In SVG editors, resolve text to its installed CJK family.
            def font(match):
                label=match.group(1)
                if "NotoSansCJK" in label.replace(" ",""):
                    return 'font-family="Noto Sans CJK SC, Source Han Sans SC, sans-serif"'
                if "NotoSerifCJK" in label.replace(" ",""):
                    return 'font-family="Noto Serif CJK SC, Source Han Serif SC, serif"'
                return match.group(0)
            svg=re.sub(r'font-family="([^"]+)"',font,svg)
            # PDF subsetting may encode weight only in the family string.
            # MuPDF normally emits a separate font-weight for these faces.
            out=folder/f"{name}.svg";out.write_text(svg,encoding="utf-8")
            xml=ElementTree.fromstring(svg)
            assert xml.findall(".//{http://www.w3.org/2000/svg}text"),label
            assert xml.findall(".//{http://www.w3.org/2000/svg}path"),label

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--out", type=Path, default=ROOT/"figures")
    args=parser.parse_args()
    export(args.pdf,args.out)
