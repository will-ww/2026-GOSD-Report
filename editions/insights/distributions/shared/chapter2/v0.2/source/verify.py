"""Verify the review PDF against the chapter's archived observations and printed geometry."""
import argparse
import hashlib
import csv
import json
import re
import unicodedata
from collections import Counter
from pathlib import Path

import fitz
import numpy as np

ROOT = Path(__file__).resolve().parent
MM = 72 / 25.4
FOLIOS = [str(n) for n in range(13,35)]
STARTS = ["15", "18", "22", "25", "27", "31"]


def load(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def plain(text):
    text = unicodedata.normalize("NFKC", text).replace("‑", "-").replace("‐", "-")
    return re.sub(r"\s+", "", text)


def check_values(texts):
    participation = load("data/participation.json")["china"]
    assert round(participation["active"][-1] / 10000, 2) == 250.48
    assert round((participation["active"][-1] + participation["domestic_dedup_supplement_approx"]) / 100000) * 100000 == participation["cross_platform_approx"] == 3700000
    flows = load("data/contribution.json")
    origins = {r["developer_country"] for r in flows["flow_records"]}
    pairs = {(r["developer_country"], r["project_country"]): r["openrank"] for r in flows["flow_records"]}
    assert (len(pairs), len(origins)) == (20, 14)
    assert (pairs["China", "United States"], pairs["United States", "China"]) == (24420.69, 1980.46)
    for s in flows["flow_summary"].values():
        assert abs(sum(s[k] for k in ("local_share_pct", "listed_foreign_share_pct", "unlisted_unknown_share_pct")) - 100) < 0.001
    source = load("data/impact.json")["china_archive_sample"]
    projects = source["projects"]
    assert len(projects) == 30
    assert projects == sorted(projects, key=lambda r: -r["openrank"])
    assert round(sum(x["openrank"] for x in projects[:2]) / sum(x["openrank"] for x in projects) * 100, 1) == 53.7
    assert round(sum(x["openrank"] for x in projects[:10]) / sum(x["openrank"] for x in projects) * 100, 1) == 84.3
    rank = {p["project"]: (p["participant_rank_in_sample"], p["rank"]) for p in projects}
    assert rank["PaddlePaddle"] == (10, 6) and rank["openGauss"] == (19, 9)
    for item in projects[:20]:
        assert plain(item["project"]) in texts["24"] and f"{item['openrank']:,.2f}" in texts["24"]
    talent = load("data/talent.json")
    assert next(r["count"] for r in talent["global_snapshot"]["countries"] if r["iso3"] == "CHN") == 12653
    assert next(r for r in talent["regions_annual"]["series"] if r["name"] == "中国")["2026"] == 13100
    cities = talent["cities_annual"]
    assert cities["summary_displayed"]["2026_total"] == 3590
    assert 3590 - cities["summary_derived"]["2022_total"] == 722 and 3590 - cities["summary_derived"]["2025_total"] == 348
    asset = load("data/assets.json")
    assert (asset["hf_platform"]["models_aug2026"],asset["hf_platform"]["datasets_aug2026"]) == (2960000,1000000)
    assert "位次" not in texts["27"] and "排名" not in texts["27"] and "名次" not in texts["27"]
    for kind in ("models","datasets"):
        sample=asset["publisher_sample"][kind]
        for code in ("US","CN","IN","BR","DE","FR","JP","GB","CA","SG"):
            match=next((r for r in sample["countries"] if r["id"]==code),None)
            if match:
                assert f'{match["count"]/sample["total"]*100:.1f}%' in texts["27"]
    with (ROOT/'data/annual-china-project-top30.csv').open(encoding='utf-8-sig') as f: annual=list(csv.DictReader(f))
    assert len(annual)==30
    for a,b in zip(annual,projects):
        assert (int(a['rank']),a['project'],float(a['openrank']),int(a['active_developers']))==(b['rank'],b['project'],b['openrank'],b['active_developers'])
    prov=load('data/monthly-update-provenance.json')
    for scope in ('china','global'):
        name=f'openshare-{scope}-project-202611.json'
        assert hashlib.sha256((ROOT/'data'/name).read_bytes()).hexdigest()==prov['原始JSON哈希'][name]
    local=load('data/openshare-china-project-202611.json')['data']
    world={a['id']:a for a in load('data/openshare-global-project-202611.json')['data']}
    assert len(local)==287 and len(world)==300
    with (ROOT/'data/2026-11中国项目月榜前十.csv').open(encoding='utf-8-sig') as f: month=list(csv.DictReader(f))
    monthly_text=texts['24'].split('期后观察11月中国项目月榜前十')[-1]
    for a,b in zip(month,local[:10]):
        assert (int(a['中国月榜名次']),a['项目'],float(a['当月OpenRank']),int(a['参与者']))==(b['rank'],b['name'],b['openrank'],b['participants'])
        assert int(a['全球月榜名次'])==world[b['id']]['rank']
        assert plain(a['中文名称']) in monthly_text and f"{b['openrank']:,.2f}" in monthly_text and f"{b['participants']:,}" in monthly_text
    assert [(a['name'],a['rank']) for a in local[4:6]]==[('openJiuwen',5),('openUBMC',6)]
    with (ROOT / "data/sector_ai_mentions_2025.csv").open(encoding="utf-8-sig") as stream:
        sector = list(csv.DictReader(stream))
    sums = lambda rows: tuple(sum(int(r[k]) for r in rows) for k in ("count", "sum"))
    assert len(sector) == 19 and sums(sector) == (3461, 836)
    group = [r for r in sector if r["code"] in ("54", "51", "52")]
    assert sums(group) == (1276, 435)
    meta = load("data/industry-metadata.json")
    assert meta["total_english_sample"] == 18086 and meta["retrieval_date"] == "2026-11-09"
    signatures={"14":["T/CESA1270.5","T/CESA1270.3","§8.3.1","§8.3.2","附录C","P4209","P4210",
                           "ActivePAR","前5%","活跃度","贡献度","项目影响力","人才","60分×1/3","40分×1/4","共获30分"],
                "15":["250.48","370万"],"21":["24,420.69","1,980.46","7.78%","6.22%","79.22%","22.06%","87.03%","52.93%"],
                "24":["53.7%","84.3%","1,022.94","696.75","749","389"],"25":["12,653","13,100","982"],
                "26":["3,590","722","348"],"27":["4.54亿","296万","100万","6,017","1,338"],
                "33":["1,276","435","836","36.9%","52.0%","38.5","33.6"],"34":["OpenClaw","FLUX.1-dev","604","427","393","ModelRank"]}
    for n, terms in signatures.items():
        for s in terms:
            assert s in texts[n], (n,s)
    return {"跨平台活跃账号估计":3700000,"跨境来源国数":len(origins),"跨境记录数":len(pairs),
            "项目归档标签数":len(projects),"资产表数量份额列":3,"十一月中国榜全表行数":len(local),"十一月榜列示行数":len(month),
            "十城期末_五年净增_最近一年净增":[3590,722,348],"行业创建组_提及AI":[3461,836],
            "专业科技服务_信息_金融保险合计_其中提及AI":[1276,435]}


def measure_mark(page, mark):
    scale = 300 / 72
    x,y,r = [mark[k] * MM for k in ("x", "y", "r")]
    crop = fitz.Rect(x-r-1,y-r-1,x+r+1,y+r+1)
    pix = page.get_pixmap(matrix=fitz.Matrix(scale,scale), clip=crop,
                          colorspace=fitz.csGRAY, alpha=False, annots=False)
    shade = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height,pix.width)
    yy,xx = np.indices(shade.shape)
    dx = xx + pix.x + .5 - x*scale
    dy = yy + pix.y + .5 - y*scale
    interior = dx*dx + dy*dy < (.82*r*scale)**2
    lo,hi = float(shade[interior].min()), float(shade[interior].max())
    assert hi - lo > 40
    glyph = interior & ((shade > (lo+hi)/2) if mark["filled"] else (shade < (lo+hi)/2))
    return tuple(round(float(delta[glyph].min()+delta[glyph].max()) / (2*scale*MM), 3) for delta in (dx,dy))


def map_color(page,clip=None):
    # The archived vector outline's bounding box is invariant under each page's projection placement.
    art = [d for d in page.get_drawings() if d["fill"] and (clip is None or d["rect"] in clip)]
    mainland, = [d for d in art if len(d["items"]) == 229]
    b = mainland["rect"]
    colors = [mainland["fill"]]
    for x0,y0,x1,y1 in [(497.442,277.852,501.29,282.172),(514.138,266.215,516.455,273.637)]:
        box = fitz.Rect(b.x0+(x0-427.652)/85.473*b.width, b.y0+(y0-209.5)/67.942*b.height,
                        b.x0+(x1-427.652)/85.473*b.width, b.y0+(y1-209.5)/67.942*b.height)
        distance = lambda d: max(abs(u-v) for u,v in zip(d["rect"],box))
        chosen = min(art,key=distance)
        assert distance(chosen) < .03
        colors.append(chosen["fill"])
    assert colors[0] == colors[1] == colors[2]
    return "#" + "".join(f"{round(c*255):02X}" for c in colors[0])


def verify(pdf):
    with fitz.open(pdf) as doc:
        assert [p.get_label() for p in doc] == FOLIOS
        for page in doc:
            assert "18A" not in page.get_text() and "25A" not in page.get_text()
        guide_marks=[d for d in doc[1].get_drawings() if d['fill'] and abs(d['rect'].width/MM-1.56)<.02 and abs(d['rect'].height/MM-1.56)<.02]
        assert len(guide_marks)==100
        assert sorted(Counter(tuple(round(c*255) for c in m['fill']) for m in guide_marks).values()) == [5,95]
        transition=load('data/transition.json')
        ink={'美国':'356A91','中国':'E5BC64','其他':'5D9B83','未识别':'D5DBDE','AtomGit':'A24266','GitHub':'95A2AC'}
        cells=[d for d in doc[-1].get_drawings() if d['fill'] and abs(d['rect'].width/MM-1.3)<.015 and abs(d['rect'].height/MM-1.3)<.015]
        assert len(cells)==450
        for i,item in enumerate(transition['rankings']):
            x=16+i%3*60.2;y=171.2+(i//3)*38.25
            table=fitz.Rect(x*MM,y*MM,(x+58)*MM,(y+38)*MM)
            observed=[d for d in cells if d['rect'] in table]
            count=Counter(''.join(f'{round(c*255):02X}' for c in d['fill']) for d in observed)
            assert len(observed)==item['n'] and count==Counter({ink[k]:n for k,n in item['groups']})
            for name,_ in item['top3']:assert plain(name) in plain(doc[-1].get_text(clip=table))
        assert len(doc[FOLIOS.index('24')].get_image_info())>=30
        colors={}
        expected={FOLIOS.index(k) for k in STARTS}
        internal=[];external=[]
        for p in doc:
            assert abs(p.rect.width/MM-210)<.05 and abs(p.rect.height/MM-297)<.05
            for l in p.get_links():
                if l["kind"] == fitz.LINK_GOTO:
                    assert 0 <= l["page"] < len(doc)
                    internal.append((p.number,l["page"]))
                else:
                    assert l["kind"] == fitz.LINK_URI and l["uri"].startswith("https://")
                    external.append(l["uri"])
            if p.get_label() in ("27","28","29","30"):
                colors[p.get_label()] = map_color(p)
        assert expected <= {t for s,t in internal if s==0}
        assert expected == {t for s,t in internal if s==len(doc)-1}
        assert expected|{1} == {t for s,t in internal if s==0}
        assert set(FOLIOS.index(k) for k in STARTS[:4]) == {t for s,t in internal if s==1}
        colors["34资产缩览"] = map_color(doc[-1],fitz.Rect(77*MM,107*MM,135*MM,140*MM))
        assert set(STARTS) <= {FOLIOS[n-1] for lvl,_,n in doc.get_toc() if lvl==2}
        assert len(doc.get_toc()) == 22
        refs={font[0] for page in doc for font in page.get_fonts()}
        assert all(doc.extract_font(ref)[3] for ref in refs)
        texts={p.get_label():plain(p.get_text()) for p in doc}
        totals=check_values(texts)
        marks=load(".build/native-marks.json");offsets=[]
        for n, items in marks.items():
            keys=lambda fill:Counter(m["text"] for m in items if m["filled"] == fill)
            assert keys(True)==keys(False) and all(i==1 for i in keys(True).values()),n
            for m in items:
                offsets.append(measure_mark(doc[FOLIOS.index(n)],m))
        maxima=[max(abs(r[i]) for r in offsets) for i in (0,1)]
        assert max(maxima) <= .15,maxima
        return {"页数":len(doc),"书页顺序":FOLIOS,"A4毫米":[210,297],"四指标指南":14,"人才点阵_总数_高亮":[100,5],"章末格阵各榜条目":[item["n"] for item in transition["rankings"]],"书签":len(doc.get_toc()),
                "内部链接":len(internal),"引用链接":len(external),"嵌入字体子集":len(refs),
                "图件与解读圈号总数":len(offsets),"光学复核DPI":300,"字形最大绝对偏移_横纵毫米":maxima,
                "国家尺度资产地图_内地台湾海南同色":colors,"归档与成品读数抽核":totals}


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("pdf",type=Path);parser.add_argument("--out",type=Path)
    args=parser.parse_args();result=verify(args.pdf)
    content=json.dumps(result,ensure_ascii=False,indent=2)+"\n"
    if args.out: args.out.write_text(content,encoding="utf-8")
    print(content)
