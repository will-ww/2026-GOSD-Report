"""Check the chapter against its frozen data, its printed folios and its clickable navigation."""
import argparse
import csv
import hashlib
import json
import unicodedata
from collections import Counter
from pathlib import Path

import fitz
import numpy as np

ROOT = Path(__file__).resolve().parent
MM = 72 / 25.4


def table(path):
    with (ROOT / path).open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


def data(path):
    return table('data/' + path + '.csv')


def flat(value):
    value = ''.join(unicodedata.normalize('NFKC', value).split())
    return value.replace('‐', '-').replace('‑', '-')


def check_tables():
    for item in table('evidence/数据指纹.csv'):
        assert hashlib.sha256((ROOT / item['本包路径']).read_bytes()).hexdigest() == item['SHA-256'], item
    agents = data('4.1-pilot/landscape157')
    assert len(agents) == len({(r['主平台'], r['主仓标识']) for r in agents}) == 157
    assert len({r['编码'] for r in agents}) == 26
    assert Counter(r['技术大类'] for r in agents) == {'智能体应用与工具': 90, '模型基础设施': 67}
    assert Counter(r['主平台'] for r in agents) == {'GitHub': 146, 'AtomGit': 11}
    assert sum(r['主平台'] == 'GitHub' and r['有值月数'] not in ('', '0') for r in agents) == 144
    ubmc = next(r for r in agents if 'openubmc' in r['主仓标识'].lower())
    assert (ubmc['编码'], int(ubmc['有值月数']), float(ubmc['本平台累计分'])) == ('M14', 12, 274.51)

    models = data('4.2/六月任务图册')
    accounts = data('4.2/六月发布账户')
    assert len(models) == len({r['模型仓库 ID'] for r in models}) == 94
    assert len({r['任务域'] for r in models}) == 6 and len({r['细分任务代码'] for r in models}) == 27
    assert sum(bool(r['本版尺寸代码']) for r in models) == 84
    totals = Counter()
    for r in models:
        totals[r['发布账户']] += int(r['配对近 30 天下载'])
    assert totals == {r['发布账户']: int(r['配对近 30 天下载']) for r in accounts}
    assert len(accounts) == 35 and sum(totals.values()) == 492107512

    cloud = data('4.3/02_托管项目')
    assert len(cloud) == 225 and Counter(r['全景页'] for r in cloud) == {'1': 108, '2': 117}
    assert len({r['技术子类'] for r in cloud}) == 28
    assert sum(r['有值月数'] == '12' for r in data('4.3/03_主仓月值')) == 137
    assert sum(r['可比样本'] == '是' for r in data('4.3/13_双指标覆盖')) == 93
    assert Counter(r['发起沿革'] for r in cloud) == {'中国发起': 34, '共同发起': 3, '未核实为中国发起': 188}

    databases = data('4.4/01_样本与月值')
    assert len(databases) == 93 and sum(r['有值月数'] == '12' for r in databases) == 86
    quadrant = data('4.4/09_四象限点位')
    assert len(quadrant) == 62 and sum(r['纳入中位数'] == '是' for r in quadrant) == 61
    ref = json.loads((ROOT / 'data/4.4/PG估计参数.json').read_text())
    assert round(ref['openrank_high_estimate'], 1) == 139.4 and not ref['eligible_in_measured_quadrant_statistics']
    assert (ref['official_master_commits'], ref['commitfest_first_registrations'], ref['calibration_projects'], ref['upper_reference_level']) == (2990, 1081, 57, 0.95)
    cn = next(r for r in data('4.4/11_PG贡献者所在地') if r['国家或地区'] == '中国')
    assert [int(cn[k]) for k in ('开发人次', '评审人次', '合计人次')] == [264, 439, 703]

    catalogue = data('4.5/02_官方技术目录188')
    tech = data('4.5/04_报告技术底稿156')
    assert Counter(r['图页'] for r in catalogue) == {'1': 90, '2': 98}
    assert len({r['ID'] for r in tech}) == 156
    groups = Counter(r['治理判定'] for r in tech)
    assert groups['生态项目'] == 114 and groups['官方协作仓'] == 2 and sum(groups.values()) - 116 == 40
    repos = data('4.5/07_专用仓月分')
    assert Counter(r['年度比较'] for r in repos) == {'入榜': 15, '缺月': 59, '未获公开数列': 13}
    assert round(max(float(r['已记录月累计']) for r in repos if r['年度比较'] == '入榜'), 2) == 895.80

    torch = data('4.6/06_75仓月分')
    assert len(torch) == 75 and len(data('4.6/03_托管六仓')) == 6
    assert Counter(r['核验状态'] for r in torch) == {'全年可比': 36, '缺月': 35, '迁名数据待核': 4}
    assert len(data('4.6/07_21个技术子类')) == 21
    prs = data('4.6/08_75仓中美PR')
    assert [sum(int(r[c]) for r in prs) for c in ('观测 PR', '可定位 PR')] == [32104, 10522]
    return [r[0] for r in totals.most_common(6)]


def glyph_offset(page, mark):
    scale = 300 / 72
    x, y, r = [mark[k] * MM for k in ('x', 'y', 'r')]
    pix = page.get_pixmap(matrix=fitz.Matrix(scale, scale), clip=fitz.Rect(x-r-1, y-r-1, x+r+1, y+r+1), colorspace=fitz.csGRAY, alpha=False, annots=False)
    pixels = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width)
    yy, xx = np.indices(pixels.shape)
    dx = xx + pix.x + 0.5 - x * scale
    dy = yy + pix.y + 0.5 - y * scale
    inside = dx * dx + dy * dy < (0.82 * r * scale) ** 2
    lo, hi = int(pixels[inside].min()), int(pixels[inside].max())
    assert hi - lo > 40
    ink = inside & ((pixels > (lo + hi) / 2) if mark['filled'] else (pixels < (lo + hi) / 2))
    return [max(abs(float(coord[ink].min() + coord[ink].max()) / (2 * scale * MM)), 0) for coord in (dx, dy)]


def evidence_json(generated, frozen):
    source = ROOT / '.build' / generated
    if not source.is_file():
        source = ROOT / 'evidence' / frozen
    return json.loads(source.read_text())


def check_pg_printed_tables(page):
    """Read each printed row across the page and compare it with the frozen references."""
    tables = [
        (12, 103, '4.4/10_PG贡献机构', '机构'),
        (106, 198, '4.4/11_PG贡献者所在地', '国家或地区'),
    ]
    aliases = {'Highgo Software':'瀚高软件', 'Fujitsu':'富士通'}
    for left,right,source,label in tables:
        area = fitz.Rect(left*MM,111*MM,right*MM,211*MM)
        lines = {}
        for block in page.get_text('dict',clip=area)['blocks']:
            for line in block.get('lines', []):
                for span in line['spans']:
                    x, y = span['origin']
                    lines.setdefault(round(y/MM,1), []).append((x,flat(span['text'])))
        assert len(lines) == 10, (source,len(lines))
        for y,row in zip(sorted(lines),data(source)[:10]):
            name = row[label]
            expected = [f"{int(row['名次']):02d}",aliases.get(name,name)]
            if '已识别人数' in row:
                expected.append(row['已识别人数'])
            expected += [f"{int(row[key]):,}" for key in ('开发人次','评审人次','合计人次')]
            actual = ''.join(value for _,value in sorted(lines[y]))
            assert actual == flat(''.join(expected)), (source,row,actual)


def table_spans(page, top, bottom):
    area=fitz.Rect(10*MM,top*MM,200*MM,bottom*MM)
    spans=[]
    for block in page.get_text('dict',clip=area)['blocks']:
        for line in block.get('lines',[]):
            for span in line['spans']:
                x,y=span['origin']
                spans.append((x/MM,y/MM,flat(span['text'])))
    return spans


def check_printed_row(spans, key, lo, hi, expected, tolerance):
    baselines=[y for x,y,text in spans if lo<x<hi and text==flat(key)]
    assert len(baselines)==1,(key,baselines)
    line=[(x,text) for x,y,text in spans if abs(y-baselines[0])<tolerance]
    actual=''.join(text for _,text in sorted(line))
    assert actual==flat(''.join(expected)), (key,actual,expected)
    return baselines[0]


def check_account_panel(page):
    accounts=data('4.2/六月发布账户')
    models=data('4.2/六月任务图册')
    downloads='配对近 30 天下载'
    top=sorted(accounts,key=lambda r:-int(r[downloads]))[:6]
    total=sum(int(r[downloads]) for r in accounts)
    sample_size=sum(int(r['入图仓数']) for r in top)
    share=sum(int(r[downloads]) for r in top)/total
    assert (total,sample_size,f'{share:.1%}')==(492107512,46,'93.9%')
    spans=table_spans(page,162,250)
    annotations=page.get_links()
    for j,row in enumerate(top,1):
        account=row['发布账户']
        sample=[m for m in models if m['发布账户']==account]
        best=max(sample,key=lambda r:int(r[downloads]))
        subtotal=sum(int(r[downloads]) for r in sample)
        assert subtotal==int(row[downloads]) and len(sample)==int(row['入图仓数'])
        model=best['模型仓库 ID'].split('/',1)[1]
        expected=[f'{j:02d}',account,str(len(sample)),f'{subtotal/10000:,.1f}',f'{subtotal/total:.1%}',
                  model,f'{int(best[downloads])/subtotal:.1%}']
        y=check_printed_row(spans,account,28,31,expected,1.8)
        for x,target in [(32,row['账户资料']),(140,best['模型卡'])]:
            point=fitz.Point(x*MM,y*MM)
            assert any(a.get('uri')==target and a['from'].contains(point) for a in annotations),(account,target)


def check_cloud_classes(page):
    from decimal import Decimal
    rows=[r for r in data('4.3/04_技术子类') if int(r['满期主仓'])]
    rows.sort(key=lambda r:-Decimal(r['满期分合计']))
    all_score=sum(Decimal(r['满期分合计']) for r in rows)
    top_score=sum(Decimal(r['满期分合计']) for r in rows[:3])
    assert len(rows)==23 and sum(int(r['满期主仓']) for r in rows)==137
    assert sum(int(r['满期主仓']) for r in rows[:3])==49
    assert (all_score,top_score,f'{top_score/all_score:.1%}')==(Decimal('39544.13'),Decimal('14605.99'),'36.9%')
    spans=table_spans(page,72,248)
    for i,r in enumerate(rows,1):
        expected=[f'{i:02d}',r['位置'],r['技术子类'],r['满期主仓']+'/'+r['托管项目'],
                  f"{Decimal(r['满期分合计']):,.2f}",r['类内首位项目'],f"{float(r['首位占本类']):.1%}"]
        check_printed_row(spans,r['位置'],23,28,expected,.5)


def check_scoped_edits(page,n,words):
    removed={72:['深信服','GPU共享实践','单卡可运行至少8个','2026.09'],
             74:['另有5个子类缺少全年主仓得分','首位占比还要看有多少主仓可比','尚缺全年记录'],
             81:['发起地与贡献来源可以分别观察','美国加州大学伯克利分校'],
             93:['协作得分还考虑开发者在议题和提案中的协作关系','两项占比都只计算作者地区已知的部分']}
    for phrase in removed.get(n,[]):
        assert flat(phrase) not in words,(n,phrase)
    if n==70:
        check_account_panel(page)
    elif n==72:
        repos={r['主仓链接'].lower().rstrip('/') for r in data('4.3/02_托管项目') if r['全景页']=='2'}
        links={a['uri'].lower().rstrip('/') for a in page.get_links() if a['kind']==fitz.LINK_URI}
        assert len(repos)==117 and repos<=links
        assert all('case-studies/sangfor' not in uri for uri in links)
    elif n==74:
        check_cloud_classes(page)
    elif n==81:
        assert all(a.get('uri')!='https://spark.apache.org/history.html' for a in page.get_links())


def verify(file):
    accounts = check_tables()
    index = table('evidence/页码与来源.csv')
    assert [int(i['本稿书页']) for i in index] == list(range(59, 95))
    marks = evidence_json('native-marks.json', '排印圈号.json')
    pairs = evidence_json('pairs.json', '图文坐标.json')
    boxes = evidence_json('note-boxes.json', '解读文字区域.json')
    with (ROOT / 'editorial/图文对照.tsv').open(encoding='utf-8', newline='') as stream:
        readings = {}
        for row in csv.DictReader(stream, delimiter='\t'):
            readings.setdefault(row['小节图键'], []).append(row)
    by_key = {key:len(rows) for key,rows in readings.items()}
    by_page = dict(enumerate(readings.values(), 60))
    assert len(by_key) == len(pairs) == 34 and sum(by_key.values()) == 113
    assert Counter(by_key.values()) == {1: 1, 2: 1, 3: 18, 4: 14}
    assert [len(pairs[str(n)]) for n in range(60, 94)] == list(by_key.values())
    sections = table('editorial/全景简称.csv')
    starts = {int(row['起页']) for row in sections}
    required = {59: ['六幅技术全景','图内实心号','OpenRank','ModelRank'], 60: ['编程','交互','编排','执行','157','openJiuwen'],
                61: ['openUBMC','274.51','67'], 62: ['GitHub','AtomGit'], 64: ['2026.11.10','96'],
                66: ['SmolVLA'], 67: ['84','10'], 70: list(accounts), 71: ['225','108','Kubernetes'],
                72: ['117','KubeClipper','K3s','Flatcar','Prometheus'], 74: ['23','137','39,544.13','36.9%'], 73: ['137'], 75: ['93'], 76: ['Volcano','Spiderpool','Kube-OVN'],
                77: ['OpenQM','GridGain','PostgreSQL'], 79: ['61','YDB','Redis','PostgreSQL','139.4'],
                80: ['2,990','1,081','139.4','95%','703','439'], 82: ['188','90'], 83: ['98','WordPress'],
                84: ['114','lowRISC'], 85: ['114','ncnn'], 86: ['87','15','895.80'],
                88: ['69','6','75','生态工作组','技术咨询委员会'], 89: ['52','14,005'],
                92: ['32,104','10,522'], 81: ['Apache Doris','Apache IoTDB','Milvus','TiDB','ShardingSphere','openGauss'], 93: ['核心维护者','98.1%','96.8%','53.9%','64.3%'],
                94: ['Qwen2.5-Math-7B','R1-Distill-Qwen-7B','vLLM','5.1','5.2','5.3','112.67','52.04','5,777','5,111','870','600','117']}
    for row in sections:
        for n in [59, 94, *range(int(row['起页']), int(row['止页']) + 1)]:
            required.setdefault(n, []).append(row['简称'])
    fonts = set()
    links = Counter()
    destinations = {}
    offsets = []
    mutual_links = 0
    header_links = checked_paragraphs = 0
    with fitz.open(file) as doc:
        assert len(doc) == 36 and [b[2] for b in doc.get_toc()] == list(range(1, 37))
        assert doc.embfile_names() == ['chapter4-sources.csv']
        assert doc.embfile_get('chapter4-sources.csv') == (ROOT/'evidence/页码与来源.csv').read_bytes()
        assert 'https://pytorch.org/credits/' in index[93-59]['主要原始来源']
        for i, page in enumerate(doc):
            n = i + 59
            assert page.get_label() == str(n)
            assert abs(page.rect.width / MM - 210) < .05 and abs(page.rect.height / MM - 297) < .05
            words = flat(page.get_text())
            assert '\ufffd' not in words and '.notdef' not in words
            bottom = page.get_text(clip=fitz.Rect(8*MM,258*MM,202*MM,280*MM))
            assert all(flat(line) != '资料' for line in bottom.splitlines()), n
            for needle in required.get(n, []):
                assert flat(needle) in words, (n, needle)
            if n in (70,72,74,81,93):
                check_scoped_edits(page,n,words)
            if n == 80:
                check_pg_printed_tables(page)
            for font in page.get_fonts(full=True):
                if font[0] not in fonts:
                    assert doc.extract_font(font[0])[3], (n, font)
                    fonts.add(font[0])
            destinations[n] = set()
            annotations = page.get_links()
            for ann in annotations:
                assert not ann['from'].is_empty and page.rect.contains(ann['from']), (n, ann['from'])
                if ann['kind'] == fitz.LINK_GOTO:
                    dest = ann['page'] + 59
                    assert 59 <= dest <= 94
                    destinations[n].add(dest)
                    links['internal'] += 1
                else:
                    assert ann['kind'] == fitz.LINK_URI and ann['uri'].startswith('https://') and 'chatgpt.com' not in ann['uri']
                    links['external'] += 1
            digits = marks[str(n)]
            if 60 <= n <= 93:
                page_pairs = pairs[str(n)]
                assert set(page_pairs) == {str(j) for j in range(1, len(page_pairs) + 1)}
                assert len(digits) == len(page_pairs) * 2
                source = index[i]
                fig = flat('图'+source['图号'])
                header = page.get_text(clip=fitz.Rect(10*MM,15*MM,125*MM,24*MM))
                assert sum(flat(line) == fig for line in header.splitlines()) == 1, (n,fig)
                assert sum(flat(line) == fig for line in page.get_text().splitlines()) == 1, (n,fig)
                main_url = source['主要原始来源'].split(' | ')[0]
                assert any(a['kind'] == fitz.LINK_URI and a['uri'] == main_url
                           and a['from'].y1 < 24*MM and a['from'].y0 > 16*MM for a in annotations), (n,main_url)
                header_links += 1
                cells = boxes[str(n)]
                assert len(cells) == len(page_pairs) == len(by_page[n])
                for j,(cell,reading) in enumerate(zip(cells,by_page[n]), 1):
                    assert cell['序号'] == j
                    x,y,xx,yy = cell['区域']
                    area = fitz.Rect(x*MM,(y-.55)*MM,xx*MM,(yy+.15)*MM)
                    assert page.rect.contains(area) and yy < 278.8
                    assert flat(reading['解读正文']) in flat(page.get_text(clip=area)), (n,j)
                    checked_paragraphs += 1
                first_note = min(pts['note'][1] for pts in page_pairs.values())
                for number, points in page_pairs.items():
                    same = [m for m in digits if m['text'] == number]
                    assert len(same) == 2 and same[0]['tone'] == same[1]['tone']
                    assert 0 < points['figure'][1] < first_note-3 and points['note'][1] > 225
                    for side, other in [('figure','note'), ('note','figure')]:
                        m = next(m for m in same if m['filled'] == (side == 'figure'))
                        x, y = points[side]
                        assert abs(x-m['x']) < .002 and abs(y-m['y']) < .002
                        point = fitz.Point(x * MM, y * MM)
                        tx, ty = points[other]
                        focus = fitz.Point(max(0, tx-38) * MM, max(0, ty-15) * MM)
                        matches = [a for a in annotations if a['kind'] == fitz.LINK_GOTO and a['page'] == i
                                   and a['from'].contains(point) and abs(a['from'].width/MM-4.9) < .01
                                   and a['to'].distance_to(focus) < .05]
                        assert len(matches) == 1, (n, number, side, focus)
                        mutual_links += 1
            offsets += [glyph_offset(page, mark) for mark in digits]
        assert all(starts <= destinations[n] for n in (59, 94))
        assert 67 in destinations[65] and {65,66} <= destinations[67] and 80 in destinations[79]
    maximum = np.max(offsets, axis=0).round(3).tolist()
    assert max(maximum) <= .15, maximum
    assert mutual_links == 226 and len(offsets) == 234 and checked_paragraphs == 113 and header_links == 34
    return {'书页': [59,94], '连续 A4 页与书签': 36, '正文图页': 34, '正文图文编号对': 113,
            '图文双向跳转': mutual_links, '一组二组三组四组正文页数': [1,1,18,14],
            'PDF独立解读区逐段核对': checked_paragraphs, '页首图号与主来源跳转': header_links,
            '第70、74、80页逐行核对数': [6,23,20], '第72页主仓链接':117,
            '与源包逐字节相符的PDF内附索引': 'chapter4-sources.csv（36页）',
            '已校验数据文件': len(table('evidence/数据指纹.csv')), '资料链接与导航': dict(links),
            '嵌入字体子集': len(fonts), '原生排版圈号数_含导引和章末预告': len(offsets),
            '300dpi灰度实测圈内字形中心最大偏差_横纵毫米': maximum, '发布账户下载前六': accounts}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('pdf', type=Path, nargs='?')
    parser.add_argument('--out', type=Path)
    args = parser.parse_args()
    file = args.pdf or next((ROOT/'output').glob('*.pdf'))
    result = json.dumps(verify(file), indent=2, ensure_ascii=False) + '\n'
    if args.out:
        args.out.write_text(result)
    print(result)
