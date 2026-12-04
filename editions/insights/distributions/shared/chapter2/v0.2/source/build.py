"""Assemble a continuous 22-page chapter from the approved opener and native typeset pages."""
from pathlib import Path
import fitz
from prepare_figures import build as build_assets
from typeset import R,B,dump,compile_pages
from atlas import opener_overlay,guide,make_regular,closing,PROSE
M=72/25.4
FILE='GOSD_2026_第二章_全球开源生态地图_评审稿_v0.2.pdf'

def build():
    build_assets()
    pages=[opener_overlay(),guide()]+[make_regular(n) for n in range(15,34)]+[closing()]
    seq=[p.n for p in pages]
    assert seq==[str(n) for n in range(13,35)]
    native=compile_pages(pages);outdir=R/'output';outdir.mkdir(exist_ok=True)
    titles={'13':'第二章　全球开源生态地图','14':'读图指南｜四种指标怎样看开源协作','34':'第二章回望｜从全球地图，走向关键主体'}
    titles.update({n:d['title'] for n,d in PROSE.items()})
    with fitz.open(R/'inputs/COSSI_v1.7_ch2.pdf') as master,fitz.open(native) as tex,fitz.open() as out:
        out.insert_pdf(master,from_page=0,to_page=0,links=False)
        out[0].show_pdf_page(out[0].rect,tex,0)
        out.insert_pdf(tex,from_page=1,to_page=len(pages)-1,links=False)
        for i,p in enumerate(pages):
            for link in p.links:
                target=link['target'];rect=fitz.Rect([v*M for v in link['rect']])
                if target.startswith('p:'):out[i].insert_link({'kind':fitz.LINK_GOTO,'from':rect,'page':seq.index(target[2:]),'to':fitz.Point(0,0)})
                else:out[i].insert_link({'kind':fitz.LINK_URI,'from':rect,'uri':target})
        toc=[[1 if n=='13' else 2 if n in ('14','15','18','22','25','27','31','34') else 3,titles[n],i+1] for i,n in enumerate(seq)]
        out.set_toc(toc);out.set_page_labels([dict(startpage=0,prefix='',style='D',firstpagenum=13)])
        out.set_metadata({'title':'2026 全球开源发展报告 · 第二章 全球开源生态地图 · v0.2 评审稿','author':'全球开源发展报告编写组','subject':'基于 COSSI 中文 v1.7、第二章评审意见、生态地图海报及第 3.4 节项目榜。2026 年 12 月 4 日。'})
        out.save(outdir/FILE,garbage=4,deflate=True)
    dump(B/'page-index.json',{'folios':seq,'bookmarks':toc});print(outdir/FILE,flush=True)
if __name__=='__main__':build()
