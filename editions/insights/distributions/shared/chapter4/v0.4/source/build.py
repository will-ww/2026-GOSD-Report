"""Typeset the A4 chapter, assign book folios and connect figures, notes and sources."""
from pathlib import Path
from tempfile import TemporaryDirectory

import fitz

from atlas import EDIT, FOLIO, SUB, Page, normal, pilot
from navigation import closing, open_chapter
from prepare import prepare
from typeset import B, R, compile_pages, dump

MM = 72 / 25.4
FIRST, LAST = 59, 94
FILENAME = 'GOSD_2026_第四章_全球开源技术全景洞察_评审稿_v0.4.pdf'


def compose():
    pages = [Page(n) for n in range(FIRST, LAST + 1)]
    for page in pages:
        page.pairs = {}
    titles = {FIRST: '第四章　全球开源技术全景洞察', LAST: '第四章回望　从技术分工，走向模型复用'}
    open_chapter(pages[0])
    for key, n in FOLIO.items():
        page = pages[n - FIRST]
        if key == 'close':
            closing(page)
        elif key.startswith('p'):
            pilot(page, key)
            titles[n] = '4.1　' + EDIT[key]['标题']
        else:
            normal(page, key)
            titles[n] = '4.' + key[0] + '　' + EDIT[key]['标题']
    dump(B / 'pairs.json', {p.n: p.pairs for p in pages if p.pairs})
    dump(B / 'titles.json', titles)
    dump(B / 'note-boxes.json', {p.n:p.note_boxes for p in pages if p.pairs})
    return pages, titles


def add_link(pdfpage, pages, ann):
    box = fitz.Rect([v * MM for v in ann['rect']])
    target = ann['target']
    if not target.startswith('p:'):
        if not target.startswith('https://'):
            raise ValueError(target)
        pdfpage.insert_link({'kind': fitz.LINK_URI, 'uri': target, 'from': box})
        return
    folio = int(target[2:])
    if not FIRST <= folio <= LAST:
        raise ValueError(folio)
    dest = pages[folio - FIRST]
    point, zoom = fitz.Point(0, 0), 0
    if ann.get('focus'):
        point = fitz.Point(*(v * MM for v in ann['focus']))
        zoom = 1.6
    elif ann.get('view') and hasattr(dest, 'art'):
        vx, vy, vw, vh = map(float, ann['view'].split(','))
        ax, ay, scale, (left, top, right, bottom) = dest.art
        cx, cy = (vx + vw / 2) / .75, (1275 - vy - vh / 2) / .75
        if left <= cx <= right and top <= cy <= bottom:
            point = fitz.Point(max(0, (ax + (cx-left)*scale-36)*MM), max(0, (ay + (cy-top)*scale-18)*MM))
            zoom = 1.9
    pdfpage.insert_link({'kind': fitz.LINK_GOTO, 'from': box, 'page': folio-FIRST, 'to': point, 'zoom': zoom})


def main():
    prepare()
    pages, titles = compose()
    out = R / 'output'
    out.mkdir(exist_ok=True)
    with fitz.open(compile_pages(pages)) as doc:
        doc.set_metadata({'title': '2026 全球开源发展报告 · 第四章 全球开源技术全景洞察 · 评审稿 v0.4',
                          'author': '全球开源发展报告编写组',
                          'subject': 'COSSI 中文 v1.7、系列 16—21 技术全景及系列 22—24 预告。2026-12-05。'})
        for p in pages:
            printed = doc[p.n-FIRST]
            for annotation in p.links:
                add_link(printed, pages, annotation)
        source_index = R / 'evidence' / '页码与来源.csv'
        doc.embfile_add('chapter4-sources.csv',source_index.read_bytes(),filename='chapter4-sources.csv',
                        ufilename='第四章_图号与来源.csv',desc='按书页和图号查询统计窗口、冻结数据表与原始链接')
        starts = {s[2]: (i, s[0], s[1]) for i, s in SUB.items()}
        toc = []
        for n, title in sorted(titles.items()):
            level = 1 if n == FIRST else 2 if n in starts or n == LAST else 3
            if n in starts:
                i, subject, abbr = starts[n]
                title = f'4.{i}　{subject}　{abbr}'
            toc.append([level, title, n-FIRST+1])
        doc.set_toc(toc)
        doc.set_page_labels([{'startpage': 0, 'prefix': '', 'style': 'D', 'firstpagenum': FIRST}])
        with TemporaryDirectory(dir=out) as staging:
            temporary_pdf = Path(staging) / FILENAME
            doc.save(temporary_pdf, garbage=4, deflate=True, no_new_id=True)
            temporary_pdf.replace(out / FILENAME)
    print(out / FILENAME)


if __name__ == '__main__':
    main()
