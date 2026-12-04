"""Validate both review PDFs against the printed contents and, optionally, the two input editions."""
import argparse
import csv
import hashlib
import io
import json
import re
import unicodedata
import zipfile
from collections import Counter
from pathlib import Path
import fitz

ROOT = Path(__file__).resolve().parent
MM = 72 / 25.4
FOCUS = 'GOSD_2026_封面至第一章_清洁印刷版_v0.3.pdf'
FULL = 'GOSD_2026_COSSI_Print_Companion_v0.3.pdf'

def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))

def normalized(text):
    return re.sub(r'\s+', '', unicodedata.normalize('NFKC', text)).replace('‑', '-').replace('‐', '-')

def require(condition, description):
    if not condition:
        raise ValueError(description)

def contains(page, phrase):
    require(normalized(phrase) in normalized(page.get_text()), f'{page.get_label()} 缺少 {phrase}')

def digest_page(page, section=None):
    pixmap = page.get_pixmap(matrix=fitz.Matrix(.56, .56), clip=section, alpha=False, annots=False)
    return hashlib.sha256(pixmap.samples).hexdigest()

def destination(doc, full, item):
    if item['kind'] == fitz.LINK_GOTO:
        require(0 <= item['page'] < len(doc), str(item))
        return doc[item['page']].get_label()
    if item['kind'] == fitz.LINK_GOTOR:
        require(item['file'] == FULL and 0 <= item['page'] < len(full), str(item))
        return full[item['page']].get_label()
    raise ValueError(item)

def check_table(doc, full):
    chapters = read_json(ROOT / 'content/toc.json')
    checked = []
    for chapter, y in zip(chapters, [100.5, 139.5, 197.8, 62, 117, 154.5]):
        page = doc[8 if len(checked) < 15 else 9]
        contains(page, chapter['title'])
        for i, (index, title, page_label) in enumerate(chapter['sections']):
            baseline = y + 14.4 + i * 6.1
            row_point = fitz.Point(62 * MM, (baseline - 1.3) * MM)
            items = [link for link in page.get_links() if row_point in link['from']]
            require(len(items) == 1, f'目录可点击区域 {index} {items}')
            require(destination(doc, full, items[0]) == str(page_label), f'目录目标 {index}')
            line = page.get_textbox(fitz.Rect(17 * MM, (baseline - 4.5) * MM, 193 * MM, (baseline + 1.2) * MM))
            for component in [index, title, str(page_label)]:
                require(normalized(component) in normalized(line), f'目录行 {index} {component} {line}')
            checked.append(index)
    require(len(checked) == len(set(checked)) == 27 and checked[-1] == '6.3', '二级目录')
    return checked

def all_links(doc, full):
    counts = Counter()
    for page in doc:
        for item in page.get_links():
            if item['kind'] in [fitz.LINK_GOTO, fitz.LINK_GOTOR]:
                destination(doc, full, item)
            elif item['kind'] == fitz.LINK_URI:
                require(item.get('uri','').startswith(('https://','http://','mailto:')), str(item))
            else:
                raise ValueError(item)
            require(not (item['from'] & page.rect).is_empty, '链接在页面之外')
            counts[{fitz.LINK_GOTO:'书内跳转',fitz.LINK_GOTOR:'配套文件跳转',fitz.LINK_URI:'外部来源'}[item['kind']]] += 1
    for level,title,number in doc.get_toc():
        require(1 <= number <= len(doc) and level >= 1, title)
    return dict(counts)

def check_values(focus):
    groups = read_json(ROOT / 'content/indicators.json')['groups']
    directions = [d for g in groups for d in g['dimensions']]
    indicators = [item for d in directions for item in d['indicators']]
    require((len(groups),len(directions),len(indicators)) == (4,10,29), 'OSDI 数量')
    for direction in directions:
        contains(focus[30], direction['name'])
    for row in indicators:
        contains(focus[32], row['name'])
    g = read_json(ROOT / 'content/goals.json')
    for row in g['goals'] + g['standards']:
        contains(focus[29], row['name'])
    for text in ['约 370 万','250.48 万','约 120 万','国内平台去重补充','10,943','53.8%','68.7%','2026.09.13']:
        contains(focus[10],text)
    for text in ['93.68','53.07','2.6','行业地图']:
        contains(focus[35],text)
    for text in ['如何采用本报告的方法','政府与地区','企业与机构','基金会与社区','问题与对象','期间与指标','来源与计算','解释与行动']:
        contains(focus[16],text)
    require('九问' not in focus[16].get_text() and 'openJiuwen' not in focus[16].get_text(),'方法页聚焦一般读者')
    for text in ['全书结构与阅读路径','参与','供给','复用','治理','公共价值','GOSO','GOSR','GOSL','GOSM','1—12']:
        contains(focus[19],text)
    for text in ['83%','90%','86%','2026 年 3 月','9 月']:
        contains(focus[26],text)
    for text in ['可获得','可复用','可维护','有成效','可持续','公共能力','使用规则与说明资料清楚','人员与资金持续支持','受益范围与质量可检验','期后观察']:
        contains(focus[29],text)
    for text in ['中国约 370 万','GitHub']:
        contains(focus[35],text)
    for text in ['19,840,970','8,917,167','1,212,994','151,448']:
        contains(focus[28],text)
    for text in ['55.8%','86 仓','90 仓','67 仓']:
        contains(focus[14],text)
    contains(focus[17],'已于 12 月 1 日实施')
    with (ROOT / 'evidence/landscape157.csv').open(encoding='utf-8-sig') as store:
        repos = list(csv.DictReader(store))
    counts = Counter(r['技术大类'] for r in repos)
    require(sorted(counts.values()) == [67,90] and len({r['编码'] for r in repos})==26,'全景底表范围')
    require(sum(int(r['有值月数'])>0 for r in repos)==155 and sum(int(r['有值月数'])==12 for r in repos)==109,'全景计分范围')
    return {'支柱':len(groups),'方向':len(directions),'候选指标':len(indicators),'SDG目标':len(g['goals']),'DPG条件':len(g['standards']),'全景主仓':len(repos),'全景子类':26}

def check_fonts(doc):
    entries = {row[0]:row for p in doc for row in p.get_fonts()}
    chinese = {i:r for i,r in entries.items() if 'CJK' in r[3] or re.search('Song|Hei|SimSun|Fandol|SourceHan',r[3],re.I)}
    require(bool(chinese), '缺少中文字体')
    for xref,record in chinese.items():
        require(len(doc.extract_font(xref)[3])>0, f'中文字体未内嵌 {record}')
    return len(chinese)

def source_protection(focus, original):
    exact = [1,3,4,6,7,8,25]
    for n in exact:
        require(digest_page(focus[n-1]) == digest_page(original[n-1]), f'原件视觉有差异 P{n}')
    # On these pages the main body stays untouched while the folio is updated.
    for old in [18,21,22,23]:
        a,b=original[old-1],focus[old]
        area=fitz.Rect(0,0,a.rect.width,274*MM)
        require(normalized(a.get_textbox(area)) == normalized(b.get_textbox(area)), f'原文有差异 P{old}')
        require(digest_page(a,area) == digest_page(b,area),f'原图有差异 P{old}')
    return {'逐页画面对照':exact,'仅页脚变动、主体比对的底稿物理页':[18,21,22,23]}

def optional_compare(full, base, pilot):
    # Baseline page numbers here are one-based physical positions.
    changed = {71,72,73,74,85,86,87,88,137,138,140}
    count=0
    for n in range(37,145):
        if n in changed:
            continue
        position = n-1 if n<88 else n
        if digest_page(base[n-1]) != digest_page(full[position]):
            raise ValueError(f'全书来源页面画面对照 P{n}')
        count+=1
    for i,n in enumerate([71,72,73,74,85,86,87,88,89]):
        require(digest_page(pilot[i]) == digest_page(full[n-1]), f'已评审样张 {i+1}')
    return {'第二章起沿用底稿的逐页画面对照':count,'3.4与4.1样张逐页画面对照':9,'附录联动印码':[113,114,116]}

def check_print(focus,full):
    from proof import print_test
    blank=focus[1]
    require(not blank.get_contents() and not blank.get_links() and not blank.get_images() and
            not blank.get_text().strip() and not blank.get_drawings(), '封二有印刷或交互内容')
    p=blank.get_pixmap(colorspace=fitz.csGRAY)
    require(min(p.samples)==255,'封二有非白色像素')
    require(all(page!=2 for _,_,page in focus.get_toc()),'封二留有书签')
    for p in focus:
        for unwanted in ['版本与阅读说明','中文修订评审稿','点击条目可跳转','点击节名','点击编号','本轮4.1']:
            require(normalized(unwanted) not in normalized(p.get_text()),f'{p.get_label()} {unwanted}')
    toc=read_json(ROOT/'content/toc.json')
    labels={str(row[-1]) for ch in toc for row in ch['sections']}
    for d in (focus,full):
        targets={destination(d,full,l) for l in d[19].get_links() if l['kind'] in (fitz.LINK_GOTO,fitz.LINK_GOTOR)}
        require(labels<=targets,f'结构图缺少小节 {labels-targets}')
    pages=[[8,0,3],[9,3,6],[19,0,6]]
    for num,start,stop in pages:
        spans=[sp for b in focus[num].get_text('dict',flags=3)['blocks'] for l in b.get('lines',[]) for sp in l['spans']]
        for ch in toc[start:stop]:
            actual=[sp for sp in spans if normalized(sp['text']).startswith(ch['label']) and abs(sp['size']-10.9)<.05]
            require(len(actual)==1, f'章名和字号 {num+1} {ch["label"]}')
    for txt in ['Qwen2.5-7B','Qwen2.5-Math-7B','OpenMath-Nemotron-7B','Llama-Nemotron','2025.05','2026.08','一条样本','个仓库']:
        contains(focus[28],txt)
    external=[l.get('uri','') for l in focus[28].get_links()]
    require(any('ae96272a10a973161ce1e9940d10b920ced87da1' in u for u in external) and
            any('b101308fe89651ea5ce025f25317fea6fc07e96e' in u for u in external),'模型卡固定版本')
    for txt in ['智能体先起草了多少修改请求','有多少 Copilot 用户使用智能体','从起草到采纳，谁来把关','17%','35%','55%']:
        contains(focus[26],txt)
    for old in ['A 平台观察','B 协作机制']:
        require(normalized(old) not in normalized(focus[26].get_text()),old)
    for txt in ['甲','乙','丙','丁','P','Q','R','OpenRank']:
        contains(focus[33],txt)
    r=print_test(focus)
    delta=max(max(abs(q) for q in item['偏移_毫米']) for item in r)
    require(delta<.23, f'字形中心偏移 {delta} mm')
    return {'封二':'零内容流、零链接和书签，灰度像素全白','六章章名字号_bp':10.9,'阅读路径图到达的二级小节':len(labels),
            '灰度圆标及方形节点数':len(r),'实测分辨率_dpi':300,'字形包围盒距图形中心最大偏移_mm':delta,
            '语义角色':dict(Counter(i['类型'] for i in r)),
            '模型源': '两个固定模型卡版本、NVIDIA 表 2、Hugging Face 2026 夏季报告；5.2 第 23 期图 1'}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pdf-dir', type=Path, default=ROOT/'output')
    parser.add_argument('--base',type=Path)
    parser.add_argument('--pilot',type=Path)
    parser.add_argument('--report',type=Path,default=ROOT/'evidence/validation.json')
    args=parser.parse_args()
    focus=fitz.open(args.pdf_dir/FOCUS)
    full=fitz.open(args.pdf_dir/FULL)
    require(len(focus)==36 and len(full)==145 and full[87].get_label()=='63A','套件页数与插页')
    require([p.get_label() for p in focus][24:] == list(map(str,range(1,13))), '第一章印码')
    require(full[36].get_label()=='13' and full[24].get_label()=='1','章节连贯')
    for p in full:
        require(abs(p.rect.width/MM-210)<.2 and abs(p.rect.height/MM-297)<.2, 'A4 页面')
    for i,p in enumerate(focus):
        require(p.get_label()==full[i].get_label() and p.get_text()==full[i].get_text() and digest_page(p)==digest_page(full[i]),f'两份文件的 P{i+1}')
    summary={'清洁印刷版':'2026-12-04 v0.3','页数':{'分册':len(focus),'全书对照本':len(full)}}
    summary['目录逐条核验']=check_table(focus,full)
    require(check_table(full,full)==summary['目录逐条核验'],'两份目录')
    maps={destination(full,full,item) for item in full[35].get_links() if item['kind']==1}
    require({'15','18','22','25','27','31'} <= maps,'六张地图')
    summary['分册链接']=all_links(focus,full)
    summary['全书链接']=all_links(full,full)
    summary['书签数']={'分册':len(focus.get_toc()),'全书':len(full.get_toc())}
    summary['嵌入中文字体子集数']={'分册':check_fonts(focus),'全书':check_fonts(full)}
    summary['正文与底表核验']=check_values(focus)
    summary['印前与内容核验']=check_print(focus,full)
    with fitz.open(ROOT/'assets/baseline-front.pdf') as baseline:
        summary['底稿核查']=source_protection(focus,baseline)
    if args.base and args.pilot:
        with fitz.open(args.base) as base,fitz.open(args.pilot) as pilot:
            summary['全书复核']=optional_compare(full,base,pilot)
    with zipfile.ZipFile(io.BytesIO(focus.embfile_get('Evidence.zip'))) as z:
        require(z.testzip() is None and 'section-refs.csv' in z.namelist(),'证据附件')
    args.report.write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(summary,ensure_ascii=False))
if __name__=='__main__':
    main()
