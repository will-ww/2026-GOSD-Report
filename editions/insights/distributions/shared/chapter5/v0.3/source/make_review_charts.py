"""Rebuild the chapter 5.3 figures and the illustrated chapter transition."""
from __future__ import annotations

import base64
import csv
import math
import re
from collections import Counter
from functools import lru_cache
from html import escape
from pathlib import Path

from lxml import etree as ET

from make_charts import BLUE, BRONZE, DATA, FONT, INK, LINE, MUT, NUMFONT, OUT, PALE, ROOT, SOFT, TEAL, VIOLET, Plate, load, records

ASSETS = ROOT / "assets"
SERIF = "Noto Serif CJK SC, serif"
SAGE = "#85B3A8"
OCHRE = "#AC7343"
GOLD_PALE = "#FAF3E9"
PAPER_TEAL = "#EDF5F3"
PAPER_VIOLET = "#F4F1F6"
PANEL_BLUE = "#EFF4F8"
DEEP_TEAL = "#125F60"
BRASS = "#885323"
GROUP_COLORS = ["#096D69", "#94C7BA", "#819AAF", "#E4E9EB"]
BINS = [("#EDF1F3","未覆盖"),("#E3D7C7","有样本、0 个"),("#C6DFD8","1–9"),("#7EB4A6","10–49"),("#38837F","50–199"),("#0B5D61","200 及以上")]

# Names in the verified version table have a few English aliases for the map.
COUNTRY_IDS = {
    "Australia":"AU","Austria":"AT","Canada":"CA","China":"CN","Czech Republic":"CZ",
    "Finland":"FI","France":"FR","Germany":"DE","India":"IN","Israel":"IL","Italy":"IT",
    "Japan":"JP","Kyrgyzstan":"KG","Latvia":"LV","Lithuania":"LT","Portugal":"PT",
    "Russia":"RU","Singapore":"SG","South Korea":"KR","Spain":"ES","Switzerland":"CH",
    "Turkey":"TR","United Arab Emirates":"AE","United Kingdom":"GB","United States of America":"US"
}

@lru_cache(None)
def versions():
    return load("rating-889.json")["data"]

def tally(rows):
    total = len(rows)
    open_n = sum(r["openness_num"] >= 2 for r in rows)
    complete_n = sum(r["strict_completeness_num"] >= 3 for r in rows)
    both = sum(r["openness_num"] >= 2 and r["strict_completeness_num"] >= 3 for r in rows)
    return total, open_n, complete_n, both

def countries():
    groups = {}
    for row in versions():
        name = row["country"]
        groups.setdefault(name, []).append(row)
    return groups

def pct(a,b):
    return f"{100*a/b:.1f}%"

def band_color(sample, high):
    if not sample:
        return BINS[0][0]
    if not high:
        return BINS[1][0]
    if high < 10:
        return BINS[2][0]
    if high < 50:
        return BINS[3][0]
    if high < 200:
        return BINS[4][0]
    return BINS[5][0]

def brand(p, filename, x,y,w,h):
    path = ASSETS / filename
    if path.suffix == ".svg":
        root = ET.parse(str(path)).getroot()
        for attr,val in dict(x=x,y=y,width=w,height=h).items():
            root.set(attr,str(val))
        root.set("preserveAspectRatio","xMidYMid meet")
        p.items.append(ET.tostring(root,encoding="unicode"))
    else:
        encoded = base64.b64encode(path.read_bytes()).decode("ascii")
        p.items.append(f'<image xmlns:xlink="http://www.w3.org/1999/xlink" x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid meet" xlink:href="data:image/png;base64,{encoded}"/>')

def world(p,x,y,w,h, by_id):
    shapes = [g for g in load("geography.json")["world"] if g["id"] != "AQ"]
    xs,ys = [],[]
    for g in shapes:
        coords = [float(v) for v in re.findall(r'-?[0-9]+(?:\.[0-9]+)?',g["d"])]
        xs.extend(coords[::2]);ys.extend(coords[1::2])
    xmin,xmax = min(xs),max(xs)
    ymin,ymax = min(ys),max(ys)
    scale = min(w/(xmax-xmin), h/(ymax-ymin))
    dx = x+(w-(xmax-xmin)*scale)/2-xmin*scale
    dy = y+(h-(ymax-ymin)*scale)/2-ymin*scale
    centers={}
    p.items.append(f'<g id="world-geometry" transform="translate({dx:.4f} {dy:.4f}) scale({scale:.8f})">')
    for g in shapes:
        iso = "CN" if g["id"] in {"CN","TW","HK","MO"} else g["id"]
        total,opened=by_id.get(iso,(0,0))
        p.path(g["d"],band_color(total,opened),"#A4B5B8",.55/scale)
        if g.get("center"):
            centers[g["id"]]=(dx+scale*g["center"][0],dy+scale*g["center"][1])
    p.items.append('</g>')
    return centers

def map_label(p, center, x,y, label,width):
    cx,cy = center
    p.line(cx,cy,x,y-7,"#526D76",1.4)
    p.circle(cx,cy,2.5,"white",DEEP_TEAL,1.1)
    p.rect(x-width/2,y-16,width,21,"white","#C4D3D4",.8,2)
    p.text(x,y,label,15.5,INK,700,"middle")

def rating_map():
    p = Plate("许可高开放模型的地理分布与发布主体")
    buckets = countries()
    all_n,high,_,_ = tally(versions())
    unknown_n,unknown_high,_,_=tally(buckets["Unknown"])
    by_id={COUNTRY_IDS[c]:tally(g)[:2] for c,g in buckets.items() if c!="Unknown"}
    p.kpis([(str(all_n),"受评模型版本"),(str(high),"许可高开放 · O2–O4"),(str(high-unknown_high),"高开放且能定位发布地"),(str(unknown_high),"高开放但发布地待补")])
    p.head(0,125,1,"哪些地方发布了高开放版本？")
    p.stamp(1000,125,"OpenGauge　·　2026.11.11　·　25 个国家和地区有样本")
    centers=world(p,4,151,677,303,by_id)
    for iso,name,dx,dy,ww in [("US","美国",-12,34,76),("CN","中国",-18,-30,78),("FR","法国",-22,-29,71),("KR","韩国",39,12,69),("SG","新加坡",24,24,80),("AU","澳大利亚",10,30,98)]:
        cx,cy=centers[iso]
        map_label(p,(cx,cy),cx+dx,cy+dy,f"{name} {by_id[iso][1]}",ww)
    for x,(col,label) in zip([3,93,241,315,406,514],BINS):
        p.rect(x,474,14,12,col,"#A9B9BB",.7)
        p.text(x+20,486,label,14.6,MUT)
    p.line(704,151,704,494)
    p.text(721,175,"同一发布地的两种计数",19,INK,700)
    p.text(721,209,"发布地",15,MUT);p.text(874,209,"全部入样",15,MUT,500,"end");p.text(993,209,"高开放",15,DEEP_TEAL,600,"end")
    selected=[('中国','CN'),('美国','US'),('法国','FR'),('韩国','KR'),('新加坡','SG'),('澳大利亚','AU')]
    for i,(name,iso) in enumerate(selected):
        yy=246+i*37
        a,o=by_id[iso]
        p.text(721,yy,name,18,INK,600 if i<2 else 400)
        p.text(870,yy,str(a),20,MUT,500,"end",NUMFONT)
        p.text(992,yy,str(o),21,DEEP_TEAL,700,"end",NUMFONT)
        p.line(721,yy+11,994,yy+11,LINE,.7)
    p.text(721,486,"表中选列地图标注的六地。",14.6,MUT)
    p.line(0,515,1000,515)
    p.head(0,558,2,"哪些发布者贡献了这些版本？")
    p.text(0,595,"发布主体",15,MUT)
    for x,t in [(345,"全部入样"),(471,"许可高开放"),(598,"材料、许可双高")]:
        p.text(x,595,t,15,MUT,400,"end")
    categories=[("企业",{"company"}),("个人",{"user"}),("高校与非营利机构",{"university","non-profit"}),("社区",{"community"})]
    for i,(name,types) in enumerate(categories):
        yy=632+i*39
        total,opened,_,dual=tally([r for r in versions() if r["org_type"] in types])
        p.text(3,yy,name,18,INK);p.rect(170,yy-10,103*total/728,7,"#B4C8CF")
        for x,value,col in [(345,total,INK),(471,opened,TEAL),(598,dual,VIOLET)]:
            p.text(x,yy,f"{value:,}",21,col,700,"end",NUMFONT)
        p.line(2,yy+11,600,yy+11,LINE,.7)
    p.line(627,569,627,783,LINE,1)
    p.text(649,596,"许可高开放的版本中",18,MUT)
    p.text(649,650,f"{pct(high-unknown_high,high)}",43,TEAL,700,font=NUMFONT)
    p.text(649,681,"可以定位到具体发布地",20,INK,700)
    w=329;p.rect(650,700,w,10,SOFT);p.rect(650,700,w*(high-unknown_high)/high,10,TEAL)
    p.text(649,747,f"{high-unknown_high} 个可定位，{unknown_high} 个归属待补。",17,MUT)
    p.text(649,775,f"全部 {all_n} 个版本中，{unknown_n} 个归属待补。",16,MUT)
    p.write("rating-map")

def grade_matrix(p,x,y,cellw,cellh,rows,highlight=None):
    mat=Counter((r["strict_completeness_num"],r["openness_num"]) for r in rows)
    maximum=max(mat.values())
    for i in range(4):
        p.text(x+(i+.5)*cellw,y-12,f"O{i+1}",16.4,MUT,600,"middle",NUMFONT)
    for j,lvl in enumerate(range(5,0,-1)):
        top=y+j*cellh
        p.text(x-9,top+.70*cellh,f"L{lvl}",15.8,MUT,600,"end",NUMFONT)
        for i in range(4):
            val=mat[lvl,i+1]
            if highlight==(lvl,i+1):
                col = DEEP_TEAL
            elif not val:
                col = "#F1F4F5"
            elif val >= maximum*.35:
                col = "#73ABA5"
            elif val >= maximum*.1:
                col = "#B7D6CE"
            else:
                col = "#E1EEE9"
            xx=x+i*cellw
            p.rect(xx,top,cellw-3,cellh-3,col)
            p.text(xx+(cellw-3)/2,top+cellh*.68,str(val),16.5,
                   "white" if highlight==(lvl,i+1) else (INK if val else "#6D7B84"),
                   700 if val else 400,"middle",NUMFONT)

def rating_world():
    p=Plate("中国在高开放版本中的全球份额、各地组内比例与全球等级矩阵")
    groups=countries()
    total,opened,complete,both=tally(versions())
    cn,cn_open,_,cn_both=tally(groups["China"])
    p.head(0,29,1,"逐步收紧条件，中国占全球样本多少？")
    p.stamp(1000,29,"同一批版本　·　按各阶段通过的版本数绘制带宽")
    axes=[(82,total,cn,"全部受评"),(500,opened,cn_open,"许可高开放"),(918,both,cn_both,"许可、材料双高")]
    for x,global_n,chinese,lab in axes:
        p.text(x,81,lab,20,INK,700,"middle")
        p.text(x,126,f"{global_n:,}",39,INK,700,"middle",NUMFONT)
    middle,unit=239,.181
    def levels(total,china):
        top=middle-total*unit/2
        return top,top+china*unit,top+total*unit
    for (x1,n1,c1,_),(x2,n2,c2,_) in zip(axes,axes[1:]):
        a=levels(n1,c1);b=levels(n2,c2)
        q1=x1+(x2-x1)*.54;q2=x2-(x2-x1)*.54
        for j,fill in enumerate([OCHRE,SAGE]):
            p.path(f"M{x1},{a[j]} C{q1},{a[j]} {q2},{b[j]} {x2},{b[j]} V{b[j+1]} C{q2},{b[j+1]} {q1},{a[j+1]} {x1},{a[j+1]} Z",fill,"white",1.05)
    for x,n,c,_ in axes:
        a,b,d=levels(n,c)
        p.rect(x-3,a,6,b-a,BRASS);p.rect(x-3,b,6,d-b,"#5A8D85")
        p.line(x,139,x,a-4,"#A6B6BB",1,"3 4")
        p.line(x,d+5,x,329,"#A6B6BB",1,"3 4")
        p.text(x,356,f"中国 {c} 个",20,INK,700,"middle")
        p.text(x,392,pct(c,n),32,BRASS,700,"middle",NUMFONT)
    p.rect(16,420,13,13,OCHRE);p.text(36,431,"中国发布者",16,MUT)
    p.rect(183,420,13,13,SAGE);p.text(203,431,"其余发布者及归属待补",16,MUT)
    p.text(996,431,"百分比的分母为本列全部版本。",16,MUT,400,"end")
    p.line(0,454,1000,454)
    p.head(0,499,2,"看各地自身样本，有多少版本达标？")
    p.head(649,499,3,"全球版本落在哪一格？")
    p.line(627,484,627,789)
    for x,col,s in [(3,GROUP_COLORS[0],"双高"),(100,GROUP_COLORS[1],"仅许可高"),(240,GROUP_COLORS[2],"仅材料高"),(383,GROUP_COLORS[3],"两项均低")]:
        p.rect(x,523,13,13,col);p.text(x+19,535,s,15.5,MUT)
    p.text(0,577,"地区",15,MUT);p.text(116,577,"入样",15,MUT,400,"end");p.text(461,577,"高开放",15,MUT,400,"end");p.text(596,577,"双高",15,MUT,400,"end")
    eu=[v for v in versions() if v['region']=='Europe' and v["country"]!="Unknown"]
    for i,(lab,rr) in enumerate([("中国",groups["China"]),("美国",groups["United States of America"]),("欧洲",eu)]):
        yy=618+i*46;n,o,c,b=tally(rr)
        p.text(1,yy,lab,20,INK,700);p.text(116,yy,str(n),20,MUT,600,"end",NUMFONT)
        x=131
        for k,col in zip([b,o-b,c-b,n-o-c+b],GROUP_COLORS):
            w=233*k/n;p.rect(x,yy-15,w,19,col,"white",.55);x+=w
        p.text(461,yy,pct(o,n),22,TEAL,700,"end",NUMFONT);p.text(596,yy,pct(b,n),22,INK,700,"end",NUMFONT)
    p.text(1,764,"欧洲按可定位到具体国家的版本合计。",16,MUT)
    p.text(1,789,"高开放为 O2–O4，双高还须达到 L3–L5。",16,MUT)
    grade_matrix(p,692,564,75,33,versions(),(2,3))
    p.text(661,764,"L2O3 有 438 个，占 49.3%。",18,DEEP_TEAL,700)
    p.text(661,790,f"高完整共 {complete} 个，占全部版本的 {pct(complete,total)}。",15.2,MUT)
    p.write("rating-world")

def rating_china():
    p=Plate("中国双高版本的发布团队、分级结构与任务分布")
    china=countries()["China"]
    total,opened,complete,both=tally(china)
    dual=[r for r in china if r["openness_num"]>=2 and r["strict_completeness_num"]>=3]
    orgs=Counter(r['story_org'] for r in dual)
    top=orgs.most_common(5)
    top_total=sum(n for _,n in top)
    p.kpis([(str(total),"中国入样版本"),(str(opened),"许可高开放 · O2–O4"),
            (str(complete),"材料高完整 · L3–L5"),(str(both),"材料和许可均达高等级")])
    p.head(0,127,1,"中国的双高版本由哪些团队发布？")
    p.stamp(1000,127,f"每点代表 1 个版本　·　前五家 {top_total}/{both}（{pct(top_total,both)}）")
    groups=top+[("其余团队",both-top_total)]
    labels={"Alibaba":("阿里巴巴","Alibaba"),"InternLM":("书生","InternLM"),
            "inclusionAI":("inclusionAI",""),"OpenBMB":("OpenBMB",""),
            "BAAI":("北京智源","BAAI"),"其余团队":("其余团队",f"{len(orgs)-5} 家合计")}
    for i,(name,n) in enumerate(groups):
        x=i*167
        if i:p.line(x-5,161,x-5,300)
        a,b=labels[name];col=[BRONZE,TEAL,TEAL,TEAL,TEAL,"#758999"][i]
        p.text(x+5,187,a,20,INK,700)
        if b:p.text(x+5,211,b,15,MUT)
        p.text(x+5,277,str(n),38,col,700,font=NUMFONT)
        for j in range(n):
            p.circle(x+75+(j%4)*15,245+(j//4)*14.0,5.2,col)
    p.line(0,324,1000,324)
    p.head(0,371,2,"团队的发布规模与双高数量")
    p.head(614,371,3,"中国版本的分级矩阵")
    p.line(593,349,593,645)
    for x,t in [(3,"发布团队（选列）"),(295,"入样"),(438,"高开放"),(565,"双高")]:
        p.text(x,415,t,15.5,MUT,400,"start" if x==3 else "end")
    for i,(name,display) in enumerate([("Alibaba","阿里巴巴"),("inclusionAI","inclusionAI"),("Tencent","腾讯"),("DeepSeek","DeepSeek"),("InternLM","书生")]):
        rr=[r for r in china if r['story_org']==name]
        n,o,_,b=tally(rr)
        yy=458+i*40
        p.text(3,yy,display,19,INK,600)
        p.rect(156,yy-10,64*n/113,7,"#ADBDC7")
        for x,v,col in [(295,n,INK),(438,o,TEAL),(565,b,BRASS)]:
            p.text(x,yy,str(v),21,col,700,"end",NUMFONT)
        p.line(2,yy+11,565,yy+11,LINE,.7)
    grade_matrix(p,661,425,83,35,china,(2,3))
    p.text(626,638,"L2O3 最多，共 287 个。",18,DEEP_TEAL,700)
    p.line(0,660,1000,660)
    p.head(0,703,4,"这些版本面向哪些任务？")
    cat=Counter(r['task_category'] for r in china)
    items=[("语言文本","Text/NLP",TEAL),("多模态对话","Multimodal Chat",BLUE),
           ("视觉视频与三维","Vision/Video/3D","#8A789E"),("语音音频","Speech/Audio",BRONZE),
           ("嵌入检索","Embedding/Retrieval","#7898A7"),("其他","Other","#A8B2B8")]
    xx=1
    for lab,name,col in items:
        ww=996*cat[name]/total;p.rect(xx,725,ww,23,col,"white",.6);xx+=ww
    xx=1
    for (lab,key,col),advance in zip(items,[157,179,215,155,148,119]):
        p.rect(xx,774,12,12,col);p.text(xx+18,786,f"{lab} {cat[key]}",16,INK,500);xx+=advance
    p.write("rating-china")

def arc_ring(p,cx,cy,r,share,main,minor,sw):
    p.circle(cx,cy,r,"none",minor,sw)
    theta=-math.pi/2+2*math.pi*share
    x=cx+r*math.cos(theta);y=cy+r*math.sin(theta)
    # Butt ends preserve a 0.2% slice even in a small ring.
    p.items.append(f'<path d="M{cx:.2f},{cy-r:.2f} A{r},{r} 0 {int(share>.5)} 1 {x:.3f},{y:.3f}" fill="none" stroke="{main}" stroke-width="{sw}" stroke-linecap="butt"/>')

def cases():
    p=Plate("DeepSeek、Open R1 与千问如何完成一次第三方训练")
    ev=load("evidence-case.json")
    case=ev["deepseek"]
    grades=load("rating-grid.json")
    upstream=next(r for r in grades if r["model_id"]==case["source_model"])
    p.head(0,30,1,"谁提供解法、训练题和模型权重？")
    brand(p,"huggingface.png",707,3,32,32)
    p.text(750,28,"Hugging Face · Open R1",15.5,MUT,600,font=NUMFONT)
    p.text(1000,28,"2025.02",16,MUT,400,"end",NUMFONT)
    # The two routes are different: DeepSeek supplies demonstrations, Qwen supplies weights.
    p.rect(0,60,251,142,PANEL_BLUE);p.rect(0,60,3,142,BLUE)
    brand(p,"deepseek.svg",13,75,119,25)
    p.text(14,134,"原版 R1 示范解题",18.5,INK,700)
    p.text(14,171,"每题生成 2 或 4 份解法",18,BLUE,700)
    p.rect(0,224,251,108,PAPER_VIOLET);p.rect(0,224,3,108,VIOLET)
    brand(p,"qwen.svg",13,238,32,32);p.text(56,262,"千问提供训练起点",18.3,INK,700)
    p.text(13,303,"Qwen2.5-Math-7B-Instruct",15,MUT,550,font=NUMFONT)
    p.arrow(257,135,311,135,"#689395",2.5)
    p.rect(321,60,309,142,PAPER_TEAL);p.rect(321,60,3,142,TEAL)
    p.text(335,96,"Open R1 团队核对最终答案",18.5,INK,700)
    p.text(335,145,f"{case['default_questions']:,} 道",35,TEAL,700,font=NUMFONT)
    p.text(335,168,"默认子集保留的数学题",15.7,MUT)
    p.text(335,191,"OpenR1-Math-220k / default",15.8,TEAL,550,font=NUMFONT)
    p.arrow(634,135,688,135,"#689395",2.5)
    p.line(251,281,660,281,"#927BA2",2.6)
    p.line(660,281,660,235,"#927BA2",2.6);p.arrow(660,235,688,235,"#927BA2",2.6)
    p.text(454,267,"从已有权重继续训练",16.5,VIOLET,600,"middle")
    p.rect(696,60,304,272,"#EDF4F3");p.rect(696,60,4,272,DEEP_TEAL)
    p.text(712,99,"Open R1 公开新模型",19,INK,700)
    p.text(712,139,"OpenR1-Qwen-7B",24,DEEP_TEAL,700,font=NUMFONT)
    p.text(712,172,f"基于千问数学模型训练 {case['epochs']} 轮。",17,MUT)
    p.line(711,192,980,192,"#BBCFCB",1)
    p.text(712,245,f"{case['student_math500_reported_pct']:.1f}%",40,TEAL,700,font=NUMFONT)
    p.text(712,279,"MATH-500 数学题正确率",18.5,INK,600)
    p.text(712,307,"项目团队自报，测试集为 500 题。",16,MUT)
    p.rect(0,357,1000,87,"#F2F5F7");p.rect(0,357,4,87,BLUE)
    p.text(15,390,"原版 DeepSeek-R1",19,INK,700)
    p.text(15,422,"11 月版本评级",15,MUT)
    p.text(268,413,upstream["strict_final_grade"],35,BLUE,700,font=NUMFONT)
    p.line(411,371,411,430,"#BBCCD5")
    p.text(432,391,"L2　原始训练代码与数据，平台均记为“部分可得”。",18,INK,600)
    p.text(432,424,"O3　原版模型卡允许用其输出训练其他模型。",18,INK,600)
    p.line(0,471,1000,471)
    p.head(0,516,2,"谁把千问转换为本地运行格式？")
    p.head(522,516,3,"哪些团队的基座被直接改编？")
    p.line(496,502,496,795)
    p.text(2,552,"HF 夏季报告　·　2026.08.14　·　GGUF 转换版本",16,MUT)
    p.text(525,552,"HF 秋季报告原图　·　2026.12.01　·　按基座账号",16,MUT)
    fmt=ev["hf_summer"];third=fmt["other_accounts"];total=fmt["qwen_gguf"]
    arc_ring(p,92,662,62,third/total,TEAL,BRONZE,13)
    p.text(92,660,pct(third,total),27,TEAL,700,"middle",NUMFONT)
    p.text(92,686,"其他账号",15,MUT,500,"middle")
    p.text(192,622,f"{third:,} 个",30,DEEP_TEAL,700,font=NUMFONT)
    p.text(193,650,"由千问账号以外的发布者转换",16.6,INK)
    p.text(192,695,f"{fmt['qwen_official']} 个",26,BRASS,700,font=NUMFONT)
    p.text(193,722,"由千问账号发布",16.6,INK)
    p.text(3,774,f"共 {total:,} 个转换版本，计数单位是格式转换件。",15.5,MUT)
    ranked=[(r["发布者或基座归属"],int(r["数量"])) for r in records("format-reuse.csv") if r["资料"]=="HF 秋季报告原图"]
    for i,(name,n) in enumerate(ranked):
        yy=604+i*53;col=[TEAL,"#7099B6","#9A8AA8"][i]
        p.text(526,yy,name if name!="google" else "Google",18,INK,650,font=NUMFONT)
        p.text(996,yy,f"{n:,}",23,col,700,"end",NUMFONT)
        p.rect(526,yy+9,465,7,"#EBF0F2");p.rect(526,yy+9,465*n/ranked[0][1],7,col)
    p.text(525,774,"一个版本声明多个基座时，各基座分别计一次。",15.5,MUT)
    p.write("cases")

def crest(p,kind,x,y,col):
    # Small editorial pictograms for connection, materials and the actions in 6.3.
    if kind=="network":
        pts=[(0,12),(13,1),(14,23),(30,12)]
        for a,b in [(0,1),(0,2),(1,3),(2,3)]:
            p.line(x+pts[a][0],y+pts[a][1],x+pts[b][0],y+pts[b][1],col,1.8)
        for i,(xx,yy) in enumerate(pts):
            p.circle(x+xx,y+yy,3.7,"white" if i in (1,2) else col,col,1.5)
    elif kind=="layers":
        for j in range(3):
            yy=y+7*j
            p.poly([(x,yy+6),(x+14,yy),(x+28,yy+6),(x+14,yy+12)],"white",col,1.5)
    elif kind=="fund":
        p.poly([(x,y+8),(x+15,y),(x+30,y+8)],"none",col,1.8)
        for dx in [4,12,20,27]:
            p.line(x+dx,y+11,x+dx,y+24,col,2)
        p.line(x,y+27,x+30,y+27,col,2)
    elif kind=="test":
        for j in [0,12]:
            p.rect(x,y+j,30,9,"none",col,1.7,2)
            p.circle(x+6,y+j+4.5,1.5,col);p.line(x+12,y+j+4.5,x+23,y+j+4.5,col,1.5)
        p.line(x+15,y+21,x+15,y+28,col,1.7);p.line(x+6,y+28,x+24,y+28,col,1.7)
    elif kind=="learn":
        p.path(f"M{x+15} {y+6} Q{x+7} {y+1} {x} {y+4} V{y+23} Q{x+7} {y+21} {x+15} {y+27} Q{x+23} {y+21} {x+30} {y+23} V{y+4} Q{x+23} {y+1} {x+15} {y+6} V{y+27}",stroke=col,sw=1.8)

def transition():
    p=Plate("第五章回望与第六章预告，从模型复用走向长期维护",1385)
    outline=load("chapter6-outline.json")
    n,op,_,dual=tally(versions())
    annual=records("supply-year.csv")[:3]
    annual_counts=[int(r["2025-07-01至2026-06-30新增仓库"]) for r in annual]
    directed={(r["source"],r["target"]):int(r["weight"]) for r in records("flow-all.csv")}
    cn_us,us_cn=directed["CN","US"],directed["US","CN"]
    p.text(0,30,"第五章回望　·　第六章预告",20,VIOLET,700)
    p.text(1000,30,"GOSM   /   05 → 06",18,MUT,600,"end",NUMFONT)
    p.text(0,96,"从模型复用，走向长期维护",46,INK,700,font=SERIF)
    p.text(0,143,"一个模型发布之后，新的团队可以接着训练、转换和维护。第五章留下了三组可追踪的证据。",20.5,MUT,400,font=SERIF)
    for x,col,bg in [(0,TEAL,PAPER_TEAL),(345,BLUE,PANEL_BLUE),(689,VIOLET,PAPER_VIOLET)]:
        p.rect(x,188,311,306,bg)
        p.rect(x,188,311,3,col)
    brand(p,"huggingface.png",13,207,32,32);p.text(58,232,"5.1　供给与贡献",21,INK,700)
    crest(p,"network",360,210,BLUE);p.text(403,232,"5.2　网络与影响力",21,INK,700)
    crest(p,"layers",702,207,VIOLET);p.text(745,232,"5.3　开源开放分级",21,INK,700)
    for x,question,note,num,col in [
        (0,"发布了什么？","新增模型仓库",f"{annual_counts[0]/10000:.2f} 万",TEAL),
        (345,"谁在接着开发？","中国基座 → 美国发布的新版本",f"{cn_us:,} 对",BLUE),
        (689,"后来者能做到哪一步？","许可和材料均达高等级",f"{dual} 个",VIOLET)]:
        p.text(x+13,276,question,22,INK,700,font=SERIF)
        p.text(x+12,326,num,38,col,700,font=NUMFONT)
        p.text(x+13,354,note,16,MUT)
    for i,(lab,num) in enumerate(zip(["模型","数据集","应用空间"],annual_counts)):
        y=387+i*26;p.text(12,y,lab,15,INK);p.rect(87,y-9,118*num/annual_counts[0],7,[TEAL,"#75AAA4","#A4C9C1"][i])
        p.text(297,y,f"{num/10000:.2f}",17,TEAL,600,"end",NUMFONT)
    for i,(lab,num) in enumerate([("中 → 美",cn_us),("美 → 中",us_cn)]):
        y=391+i*32;p.text(358,y,lab,16,INK);p.rect(432,y-10,119*num/cn_us,9,[BLUE,"#839BA9"][i]);p.text(641,y,f"{num:,}",18,BLUE,650,"end",NUMFONT)
    p.text(357,457,f"占已识别跨国关系的 {pct(cn_us,sum(directed.values()))}。",15,MUT)
    for i,(lab,num) in enumerate([("全部受评",n),("高开放",op),("双高",dual)]):
        y=387+i*26;p.text(702,y,lab,15,INK);p.rect(783,y-9,126*num/n,7,["#C3B7C9","#9A82A4",VIOLET][i]);p.text(987,y,str(num),17,VIOLET,650,"end",NUMFONT)
    p.text(12,479,"报告期新增　·　单位为万个",14.7,MUT)
    p.text(358,479,"2026.09.13　·　10,943 对可识别关系",14.7,MUT)
    p.text(702,479,"2026.11.11　·　双高占高开放版本的 19.0%",14.7,MUT)
    p.rect(0,530,1000,88,"#EAF2F1");p.rect(0,530,5,88,TEAL)
    p.text(17,558,"接下来要问",17,TEAL,700)
    p.text(17,595,"谁来维护模型、数据和工具，让更多地方的团队也用得起、改得动？",25,INK,700,font=SERIF)
    p.text(0,681,"第六章　关键洞察、前瞻与战略建议",35,INK,700,font=SERIF)
    p.text(998,679,"精要版阅读顺序",16,MUT,400,"end")
    p.line(0,707,1000,707,LINE,1.1)
    def block(num,headline,guide,y):
        p.text(0,y,num,23,VIOLET,700,font=NUMFONT)
        p.text(0,y+41,headline,27,INK,700,font=SERIF)
        p.text(0,y+75,guide,16.5,MUT)
    block("6.1","十二项关键洞察","四组发现，每组三项",757)
    shades=[BLUE,BRONZE,TEAL,VIOLET]
    for i,group in enumerate(outline['insights']):
        xx=310+351*(i%2);yy=758+64*(i//2)
        for j in range(len(group["items"])):p.circle(xx+5+j*11,yy-7,3.5,shades[i])
        p.text(xx+44,yy,group['theme'],17.4,INK,650)
        lo,hi=group["items"][0][0],group["items"][-1][0]
        p.text(xx+45,yy+23,f"洞察 {lo}–{hi}",14.5,MUT)
    p.line(0,875,1000,875,LINE,1.1)
    block("6.2","十大前瞻","沿三个时间尺度阅读",925)
    horizons=Counter(r['horizon'] for r in outline['outlooks'])
    p.line(330,950,950,950,"#A4B9C0",2)
    for i,(key,label,note) in enumerate([("近期","近期  6–12 个月","数据、评审与设备适配"),("中期","中期  1–3 年","跨团队协作与长期维护"),("2030","长期  至 2030 年","本地团队的自主能力")]):
        xx=342+i*241;nc=horizons[key];cc=shades[(i+1)%4]
        p.text(xx,929,label,21,INK,700);p.circle(xx+7,950,6.5,"white",cc,2.5)
        p.text(xx,982,f"{nc} 项",16.5,cc,700)
        for j in range(nc):p.rect(xx+48+j*12,973,8,8,cc)
        p.text(xx,1012,note,16.5,MUT)
    p.line(0,1044,1000,1044,LINE,1.1)
    block("6.3","十大战略建议","从中选看三项公共工作",1098)
    for i,(icon,name,act,col) in enumerate([("fund","政府与资助机构","为长期维护提供经费",TEAL),("test","企业与基金会","共建测试设施",BLUE),("learn","高校与社区","培养本地维护团队",VIOLET)]):
        xx=325+i*234
        crest(p,icon,xx,1084,col)
        p.text(xx,1148,name,19,INK,700)
        p.text(xx,1181,act,17,col,550)
    p.line(0,1217,1000,1217,LINE)
    p.rect(0,1250,1000,91,"#F3F5F6")
    p.text(15,1284,"附录 A　指标、方法与数据来源",21,INK,700)
    p.text(15,1319,"按指标查定义、样本和统计期。",17,MUT)
    p.line(560,1265,560,1328,"#C8D4D8")
    p.text(582,1284,"中英文致谢与封底",21,INK,700)
    p.text(582,1319,"查阅参与编制和支持报告的团队。",17,MUT)
    p.write("chapter-transition")

def write_comparison_table():
    grouped = countries()
    china = grouped["China"]
    entries = [("全球","全部受评版本",versions()),
               ("区域比较","欧洲（能识别具体发布国）",[r for r in versions() if r["region"]=="Europe" and r["country"]!="Unknown"])]
    entries.extend(("发布地",key,rr) for key,rr in sorted(grouped.items()))
    categories = [("企业",{"company"}),("个人",{"user"}),("高校与非营利机构",{"university","non-profit"}),("社区",{"community"})]
    entries.extend(("全球发布主体",lab,[r for r in versions() if r["org_type"] in codes]) for lab,codes in categories)
    entries.extend(("中国发布团队",team,[r for r in china if r["story_org"]==team]) for team in sorted({r["story_org"] for r in china}))
    with (DATA/"开放分级_地区与发布团队复算表.csv").open("w",encoding="utf-8-sig",newline="") as stream:
        writer=csv.writer(stream)
        writer.writerow(["类别","组名","入样版本","许可高开放","材料高完整","双高","组内高开放率","组内双高率"])
        for basis,label,rows in entries:
            count,opened,complete,both=tally(rows)
            writer.writerow([basis,label,count,opened,complete,both,pct(opened,count),pct(both,count)])

if __name__=="__main__":
    OUT.mkdir(parents=True,exist_ok=True)
    write_comparison_table()
    for draw in (rating_map,rating_world,rating_china,cases,transition):
        draw()
