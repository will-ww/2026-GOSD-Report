"""Build the Chinese chapter on its original folios and attach local and external references."""
from pathlib import Path
import fitz
from typeset import R,B,dump,compile_pages
from prepare import prepare
from rankings import normal,opener,P,SEC
from methods import guide
from navigation import closing
FILE='GOSD_2026_第三章_全球开源影响力排行榜_评审稿_v0.3.pdf'
M=72/25.4

def build():
    prepare()
    pages=[opener(),guide()]+[normal(n) for n in range(37,57)]+[closing()]
    native=compile_pages(pages)
    titles={35:'第三章　全球开源影响力排行榜',36:'读榜方法　同一个名次，比较的是什么',57:'第三章回望　从影响力排行，走向技术分工'}
    titles.update({int(k):v['title'] for k,v in P.items()})
    dst=R/'output';dst.mkdir(exist_ok=True)
    with fitz.open(R/'inputs/COSSI-v1.7-ch3.pdf') as base,fitz.open(native) as overlay,fitz.open() as out:
        out.insert_pdf(base,from_page=0,to_page=0,links=False);out[0].show_pdf_page(out[0].rect,overlay,0)
        out.insert_pdf(overlay,from_page=1,to_page=len(pages)-1,links=False)
        for i,pg in enumerate(pages):
            for a in pg.links:
                link={'from':fitz.Rect([v*M for v in a['rect']])};target=a['target']
                if target.startswith('p:'):link.update(kind=fitz.LINK_GOTO,page=int(target[2:])-35,to=fitz.Point(0,0))
                else:link.update(kind=fitz.LINK_URI,uri=target)
                out[i].insert_link(link)
        toc=[[1 if n==35 else 2 if n in (36,37,40,44,47,51,54,57) else 3,titles[n],n-34] for n in range(35,58)]
        out.set_toc(toc);out.set_page_labels([{'startpage':0,'prefix':'','style':'D','firstpagenum':35}])
        out.set_metadata({'title':'2026 全球开源发展报告 · 第三章 全球开源影响力排行榜 · v0.3 评审稿','author':'全球开源发展报告编写组','subject':'COSSI 中文 v1.7 正文回写；依据发布系列 10—15、3.4 样张 v0.3 与主期归档。年度项目榜按 12 月 1 日快照单列。2026 年 12 月 5 日。'})
        out.save(dst/FILE,garbage=4,deflate=True,no_new_id=True)
    dump(B/'page-index.json',{'folios':list(range(35,58)),'titles':titles})
    print(dst/FILE)
if __name__=='__main__':build()
