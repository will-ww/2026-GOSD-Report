"""Generate the six earlier editable plates from the chapter's frozen data."""
from __future__ import annotations

import csv
import gzip
import json
import math
import re
from collections import Counter
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
OUT = ROOT / "charts"
INK, MUT, LINE = "#172E44", "#526575", "#CDD9DF"
TEAL, BLUE, BRONZE, VIOLET = "#007973", "#245E94", "#9B582F", "#725783"
PALE, SOFT, GRAY = "#F2F6F8", "#E2EAED", "#8495A1"
TASK = ["#A76024", "#137F78", "#446D99", "#85849A"]
FONT = "Noto Sans CJK SC, sans-serif"
NUMFONT = "Liberation Sans, Noto Sans CJK SC, sans-serif"

def records(name):
    p = DATA / name
    opener = gzip.open if p.suffix == ".gz" else open
    with opener(p, "rt", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def load(name):
    return json.loads((DATA / name).read_text())

class Plate:
    def __init__(self, title, height=805):
        self.items = [f'<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="{height}" viewBox="0 0 1000 {height}" role="img"><title>{escape(title)}</title><rect width="1000" height="{height}" fill="white"/>']
    def text(self, x, y, label, size=18, color=INK, weight=400, anchor="start", font=FONT):
        self.items.append(f'<text x="{x:.2f}" y="{y:.2f}" font-family="{font}" font-size="{size}" font-weight="{weight}" fill="{color}" text-anchor="{anchor}">{escape(str(label))}</text>')
    def rect(self, x, y, w, h, color, stroke="none", sw=0, r=0):
        self.items.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{r}" fill="{color}" stroke="{stroke}" stroke-width="{sw}"/>')
    def line(self, x1,y1,x2,y2, color=LINE, sw=1, dash=""):
        extra = f' stroke-dasharray="{dash}"' if dash else ""
        self.items.append(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{color}" stroke-width="{sw}"{extra}/>')
    def circle(self, x,y,r,color, stroke="none", sw=0):
        self.items.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="{color}" stroke="{stroke}" stroke-width="{sw}"/>')
    def path(self, d, fill="none", stroke="none", sw=1, opacity=1):
        self.items.append(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" opacity="{opacity}" stroke-linecap="round" stroke-linejoin="round"/>')
    def head(self,x,y,n,title):
        self.circle(x+12,y-7,12,TEAL)
        self.text(x+12,y-1,n,16,"white",700,"middle",NUMFONT)
        self.text(x+32,y,title,22,INK,700)
    def stamp(self,x,y,t):
        self.text(x,y,t,15,MUT,400,"end")
    def kpis(self, items):
        self.rect(0,0,1000,75,PALE)
        for i,(val,lab) in enumerate(items):
            x=i*250
            if i:self.line(x,13,x,62)
            self.text(x+17,37,val,32,TEAL,700,font=NUMFONT)
            self.text(x+17,62,lab,15.5,MUT)
    def write(self,name):
        (OUT / f"{name}.svg").write_text("".join(self.items)+"</svg>")
    def poly(self,points,fill,stroke="none",sw=1):
        d="M"+" L".join(f"{x:.2f} {y:.2f}" for x,y in points)+" Z"
        self.path(d,fill,stroke,sw)
    def arrow(self,x1,y1,x2,y2,color=TEAL,sw=2):
        self.line(x1,y1,x2,y2,color,sw)
        angle=math.atan2(y2-y1,x2-x1)
        self.poly([(x2,y2),(x2-10*math.cos(angle-.43),y2-10*math.sin(angle-.43)),(x2-10*math.cos(angle+.43),y2-10*math.sin(angle+.43))],color)

def mix(c1,c2,t):
    a=bytes.fromhex(c1[1:]);b=bytes.fromhex(c2[1:])
    return "#"+''.join(f"{round(x+(y-x)*t):02x}" for x,y in zip(a,b))

def map_layer(p, x,y,w,h,counts):
    shapes=[g for g in load("geography.json")["world"] if g["id"]!="AQ"]
    bounds=[[],[]]
    for g in shapes:
        nums=[float(v) for v in re.findall(r'-?[0-9]+(?:\.[0-9]+)?',g["d"])]
        bounds[0].extend(nums[::2]);bounds[1].extend(nums[1::2])
    l,r=min(bounds[0]),max(bounds[0]); t,b=min(bounds[1]),max(bounds[1])
    s=min(w/(r-l),h/(b-t))
    dx=x+(w-(r-l)*s)/2-l*s;dy=y+(h-(b-t)*s)/2-t*s
    centers={}
    p.items.append(f'<g id="original-geography" transform="translate({dx:.5f} {dy:.5f}) scale({s:.8f})">')
    for g in shapes:
        code=g['id'];value=counts.get("CN" if code in {"CN","TW","HK","MO"} else code)
        if g.get('center'): centers[code]=(dx+s*g['center'][0],dy+s*g['center'][1])
        fill=mix("#E1EDF3","#1C609A",math.log1p(value)/math.log1p(max(counts.values()))) if value else "#EDF1F3"
        p.path(g['d'],fill if g.get('kind')!="line" else "none","#A1AFBA",.56/s)
    p.items.append("</g>")
    return centers

def supply():
    p=Plate("Hugging Face 四类公开资源与全球模型供给地图")
    snap=load("asset-counts.json")["snapshot"]
    regions=records("region-supply.csv")
    counts={r['发布组织地区代码']:int(r['模型仓库']) for r in regions if r['模型仓库'] and int(r['模型仓库'])>0}
    p.head(0,28,1,"HF 上有哪些公开资源？")
    p.stamp(1000,28,"仓库 2026.11.09   ·   论文 11.11")
    assets=[('模型仓库',f"{snap['models']/10000:.2f} 万",'Models  ·  获取权重和配置',BLUE),('数据集仓库',f"{snap['datasets']/10000:.2f} 万",'Datasets  ·  获取训练与评测数据',TEAL),('应用空间',f"{snap['spaces']/10000:.2f} 万",'Spaces  ·  试用应用和演示',VIOLET),('论文条目',f"{snap['papers']:,} 篇",'Papers  ·  查找研究文献',BRONZE)]
    for i,(lab,num,desc,col) in enumerate(assets):
        x=i*253
        p.rect(x,51,239,102,PALE);p.rect(x,51,239,3,col)
        p.text(x+12,78,lab,19,col,700);p.text(x+12,114,num,32,INK,700,font=NUMFONT);p.text(x+12,141,desc,14.2,MUT)
    p.head(0,201,2,"模型由哪些地方的组织发布？")
    p.stamp(1000,201,"2026.10.17 组织名录   ·   52 个国家和地区")
    centers=map_layer(p,0,238,655,322,counts)
    for code,label,ox,oy in [('US','美国 46,314',-16,15),('CN','中国 6,093',27,11),('FR','法国 3,186',-27,-32),('IN','印度 657',27,25),('BR','巴西 794',12,17)]:
        cx,cy=centers[code]; xx=cx+ox;yy=cy+oy;ww=92 if code=='US' else 83
        p.line(cx,cy,xx,yy-5,"#40596D",1.2);p.circle(cx,cy,2.2,INK)
        p.rect(xx-ww/2,yy-15,ww,21,"white",r=1);p.text(xx,yy,label,15.5,INK,700,"middle")
    for i in range(6):p.rect(14+21*i,567,21,9,mix("#E1EDF3","#1C609A",i/5))
    p.text(150,578,"模型数由低到高（对数色阶）",15,MUT);p.rect(420,566,13,11,"#EDF1F3","#A1AFBA",.5);p.text(441,578,"样本未覆盖",15,MUT)
    p.line(679,229,679,580)
    p.head(700,243,3,"样本模型仓库前六位")
    p.text(710,278,"发布地",15,MUT);p.text(990,278,"模型仓库",15,MUT,400,"end")
    for i,r in enumerate(sorted((r for r in regions if r['模型仓库']),key=lambda r:-int(r['模型仓库']))[:6]):
        yy=310+i*42;n=int(r['模型仓库']);p.text(711,yy,r['地区'],18,INK,700 if i<2 else 400);p.rect(788,yy-10,92*n/46314,7,BLUE)
        p.text(990,yy,f"{n:,}",20,BLUE,700,"end",NUMFONT);p.line(710,yy+13,990,yy+13)
    p.text(710,572,"按组织账号归属统计",15,MUT)
    p.line(0,609,1000,609)
    p.head(0,651,4,"同一批组织的模型与数据集")
    countries=[("US","美国",BLUE),("CN","中国",BRONZE),("FR","法国",TEAL),("other","其余","#8C9DB1")]
    for i,(_,name,col) in enumerate(countries):
        p.rect(440+i*115,638,13,11,col);p.text(459+i*115,650,name,16,MUT)
    for i,(key,label,total) in enumerate([('模型仓库','模型仓库',73088),('同批组织数据集仓库','数据集仓库',12502)]):
        yy=691+i*54;rmap={r['发布组织地区代码']:int(r[key] or 0) for r in regions}
        p.text(5,yy+18,label,19,INK,700);x=146
        for code,name,col in countries:
            amt=rmap[code] if code!="other" else total-sum(rmap[c] for c in ['US','CN','FR']);bw=665*amt/total
            p.rect(x,yy,bw,24,col)
            if bw>53:p.text(x+bw/2,yy+17,f"{amt/total:.1%}",14.5,'white',700,'middle',NUMFONT)
            x+=bw
        p.text(995,yy+19,f"{total:,} 个",21,INK,700,"end",NUMFONT)
    p.write("supply")

def growth():
    p=Plate("模型、数据集与应用空间的年度及周度新增")
    rows=records("supply-year.csv")[:3];weekly=records("supply-week.csv");colors=[BLUE,TEAL,VIOLET]
    p.head(0,29,1,"两个相邻年度，各新增多少仓库？");p.stamp(1000,29,"2025.07—2026.06 与上年同期   ·   万个")
    for x,t in [(12,"资源"),(685,"上年"),(836,"本年"),(995,"同比")]:p.text(x,76,t,16,MUT,400,"start" if x==12 else "end")
    left,right=152,551
    for v in [0,40,80,120]:
        x=left+(right-left)*v/120;p.line(x,85,x,224,LINE,.8);p.text(x,77,str(v),14,MUT,400,"middle",NUMFONT)
    for i,r in enumerate(rows):
        vals=list(r.values());a,b=float(vals[1])/10000,float(vals[2])/10000; y=111+i*48; col=colors[i]
        p.text(10,y+7,vals[0],20,INK,700);x1=left+(right-left)*a/120;x2=left+(right-left)*b/120
        p.line(x1,y,x2,y,col,4);p.circle(x1,y,5.1,"white",col,2);p.circle(x2,y,5.8,col)
        p.text(685,y+8,f"{a:.2f}",23,MUT,400,"end",NUMFONT);p.text(836,y+8,f"{b:.2f}",24,col,700,"end",NUMFONT)
        p.text(995,y+8,f"+{float(vals[4]):.1f}%",23,col,700,"end",NUMFONT)
    p.line(0,247,1000,247)
    p.head(0,288,2,"仓库与论文的周度记录");p.stamp(1000,288,"51 个完整周   ·   前三图共用刻度，论文另计")
    keys=list(weekly[0]);start=371;bottom=507
    series=[[int(a[keys[i+2]]) for a in weekly] for i in range(3)]
    papers=load("asset-counts.json")["assets"]["papers"]["weekly"]
    series.append([r['count'] for r in papers if "2025-07-06"<=r["week_start"] and r["week_end"]<="2026-06-30"])
    for i,(name,col,vals) in enumerate(zip(["模型","数据集","应用空间","论文条目"],colors+[BRONZE],series)):
        ox=i*252; x0=ox+35;x1=ox+236
        p.text(ox+2,330,name,19,col,700)
        p.text(ox+2,354,"单位：每周新增仓库数" if i<3 else "单位：每周论文记录数",14.4,MUT)
        vmax=40000 if i<3 else 1200
        for v in [0,vmax/2,vmax]:
            yy=bottom-(bottom-start)*v/vmax;p.line(x0,yy,x1,yy,LINE,.8)
            label=("0" if not v else f"{int(v/10000)}万") if i<3 else f"{int(v):,}"
            p.text(x0-5,yy+4,label,12.5,MUT,400,'end',NUMFONT)
        sections=[];section=[]
        for j,v in enumerate(vals):
            if v is None:
                if section:sections.append(section);section=[]
                continue
            section.append((x0+j*(x1-x0)/(len(vals)-1),bottom-(bottom-start)*v/vmax))
        if section:sections.append(section)
        for seg in sections:
            d="M"+" L".join(f"{x:.2f},{y:.2f}" for x,y in seg)
            p.path(d+f" L{seg[-1][0]},{bottom} L{seg[0][0]},{bottom} Z",col,opacity=.09);p.path(d,stroke=col,sw=2.15)
        peak=max(range(len(vals)),key=lambda j:vals[j] or 0)
        px=x0+peak*(x1-x0)/(len(vals)-1);py=bottom-(bottom-start)*vals[peak]/vmax;p.circle(px,py,3.4,col,"white",1.2)
        p.text(x0,532,"2025.07",14,MUT,font=NUMFONT);p.text(x1,532,"2026.06",14,MUT,400,'end',NUMFONT)
        p.text(ox+2,570,f"单周峰值  {vals[peak]:,}" if i<3 else "3 月缺失 19 天，留白。",16,col,600)
    p.line(0,593,1000,593);p.head(0,636,3,"比上年多发布的 89.05 万个仓库从哪里来？")
    x=3
    for i,r in enumerate(rows):
        vals=list(r.values()); frac=float(vals[5])/100;w=994*frac;p.rect(x,660,w,32,colors[i]);p.text(x+w/2,682,f"{frac:.1%}",17,"white",700,'middle',NUMFONT);x+=w
    for i,r in enumerate(rows):
        vals=list(r.values());x=i*336;p.rect(x+3,722,13,13,colors[i]);p.text(x+24,736,vals[0],20,INK,700)
        p.text(x+24,774,f"多 {int(vals[3])/10000:.2f} 万个",23,colors[i],700)
    p.write("growth")

def network():
    p=Plate("Hugging Face 模型派生网络及后续开发路径")
    nodes=records("network-nodes.csv.gz");edges=records("network-edges.csv.gz")
    middle=sum(int(n["upstreamCount"])>0 and int(n["downstreamCount"])>0 for n in nodes)
    multi=sum(int(n["upstreamCount"])>1 for n in nodes)
    p.kpis([(f'{len(nodes):,}','模型版本'),(f'{len(edges):,}','模型卡声明的派生关系'),(str(middle),'同时有上游和下游的版本'),(str(multi),'声明多个上游的版本')])
    p.head(0,119,1,"模型之间如何连接");p.stamp(1000,119,"样本快照 2026.10.16   ·   圆越大，直接下游越多")
    x0,x1,y0,y1=13,760,152,509
    xs=[float(r['x']) for r in nodes];ys=[float(r['y']) for r in nodes]
    xmin,xmax=min(xs),max(xs);ymin,ymax=min(ys),max(ys)
    positions={n['id']:(x0+(x-xmin)*(x1-x0)/(xmax-xmin),y0+(y-ymin)*(y1-y0)/(ymax-ymin)) for x,y,n in zip(xs,ys,nodes)}
    def task(s):
        return 0 if s in ('text-generation','text2text-generation') else 1 if s=='image-text-to-text' else 3 if s=='unspecified-model' else 2
    types={n['id']:task(n['task']) for n in nodes}
    edgepaths=[[] for _ in TASK]
    for e in edges:
        x,y=positions[e['source']];a,b=positions[e['target']]
        edgepaths[types[e['source']]].append(f'M{x:.2f},{y:.2f}L{a:.2f},{b:.2f}')
    for col,d in zip(TASK,edgepaths):p.path(''.join(d),stroke=col,sw=.86,opacity=.34)
    for n in sorted(nodes,key=lambda n:int(n['downstreamCount'])):
        x,y=positions[n['id']];deg=int(n['downstreamCount']);cc=TASK[types[n['id']]]
        radius=1.18 if deg<3 else math.sqrt(1.15+.32*deg)
        p.circle(x,y,radius,cc,("white" if deg<3 else "#344B60"),(.21 if deg<3 else .55))
    leaders=sorted(nodes,key=lambda n:-int(n['downstreamCount']))[:3]
    offsets=[(-28,-31),(-30,-21),(38,21)]
    for i,(n,(dx,dy)) in enumerate(zip(leaders,offsets)):
        x,y=positions[n['id']];p.circle(x,y,12.5,"none",BRONZE,2);p.line(x+dx*.32,y+dy*.32,x+dx,y+dy,BRONZE,1.8)
        p.circle(x+dx,y+dy,11,"#FFF1D7",BRONZE,1.4);p.text(x+dx,y+dy+5,chr(65+i),15,INK,700,"middle",NUMFONT)
    p.line(779,143,779,520)
    p.head(786,168,2,"哪些节点下游多？")
    for i,n in enumerate(leaders):
        y=206+91*i;p.circle(805,y-6,10,"#F6E8CF");p.text(805,y-1,chr(65+i),15,BRONZE,700,"middle",NUMFONT)
        p.text(823,y,n['name'],15.5,INK,700,font=NUMFONT)
        p.text(822,y+33,f"{n['downstreamCount']} 个",26,TASK[types[n['id']]],700,font=NUMFONT)
    p.text(792,473,"计数限于本图样本。",15,MUT)
    for i,tag in enumerate(["文本生成","图文转文本","其他任务","任务未标注"]):
        x=i*185+6;p.circle(x,550,5,TASK[i]);p.text(x+13,555,tag,16,MUT)
    p.line(0,582,1000,582);p.head(0,625,3,"沿模型卡声明，读出三代模型");p.stamp(1000,625,"箭头由基座指向后续版本")
    raw=records("model-family.csv");names=[raw[0]['基座ID'],raw[0]['派生ID'],raw[1]['派生ID']]
    for i,(name,lab) in enumerate(zip(names,["千问发布通用基础版","千问训练数学版","英伟达继续开发数学模型"])):
        x=[24,352,681][i]
        p.circle(x+8,681,8,TEAL if i!=2 else BLUE)
        if i<2:p.arrow(x+21,681,x+317,681,"#82A9AE",2.4)
        p.text(x,725,lab,20,INK,700)
        p.text(x,757,name.split('/')[1],20,TEAL if i!=2 else BLUE,700,font=NUMFONT)
    p.text(0,797,"通用版被数学版沿用，数学版又成为另一个团队的起点。两步关系分别见后续版本的模型卡。",16,MUT)
    p.write("network")

def flows():
    p=Plate("跨国模型派生桑基图及不同地区的供给与接续")
    rows=records("flow-all.csv");raw={(r['source'],r['target']):int(r['weight']) for r in rows};total=sum(raw.values())
    bases=Counter();ends=Counter()
    for (s,t),n in raw.items():bases[s]+=n;ends[t]+=n
    p.kpis([(f"{total:,}","可识别的跨国派生关系"),(str(len(set(bases)|set(ends))),"个国家和地区"),(str(len(rows)),"种有向地理组合"),(f"{raw['CN','US']/total:.1%}","中国基座 → 美国派生占比")])
    p.head(0,121,1,"基座发布地与后续版本发布地");p.stamp(1000,121,"2026.09.13   ·   单位为关系对")
    ln=["CN","US","DE","FR","XX"];rn=["US","DE","FR","CN","XX"]
    names={"CN":"中国","US":"美国","DE":"德国","FR":"法国","XX":"其他地区","GB":"英国","IN":"印度","ID":"印度尼西亚","BR":"巴西"}
    cs={"CN":BRONZE,"US":TEAL,"DE":"#527798","FR":"#80668D","XX":"#899AA7"}
    p.text(3,166,"谁先发布基座",18,BRONZE,700);p.text(997,166,"谁发布派生版本",18,TEAL,700,"end")
    arr=Counter()
    for (s,t),n in raw.items():arr[s if s in ln[:-1] else 'XX',t if t in rn[:-1] else 'XX']+=n
    scale=260/total;gap=18;st=185
    def bounds(keys,side):
        coords={};y=st
        for k in keys:
            n=sum(v for ab,v in arr.items() if ab[side]==k);coords[k]=(y,n);y+=n*scale+gap
        return coords
    left,right=bounds(ln,0),bounds(rn,1);yL={k:y for k,(y,n) in left.items()};yR={k:y for k,(y,n) in right.items()}
    for a in ln:
        for b in rn:
            n=arr[a,b];h=n*scale
            if not n:continue
            ya,yb=yL[a],yR[b]; yL[a]+=h;yR[b]+=h
            d=f'M200 {ya:.3f} C402 {ya:.3f} 593 {yb:.3f} 803 {yb:.3f} V{yb+h:.3f} C593 {yb+h:.3f} 402 {ya+h:.3f} 200 {ya+h:.3f} Z'
            p.path(d,cs[a],"white",.30,.79 if (a,b)==('CN','US') else .43)
    for side,coords,order in [(0,left,ln),(1,right,rn)]:
        for k in order:
            yy,n=coords[k];hh=n*scale;mid=yy+hh/2+6
            p.rect(192 if side==0 else 803,yy,8,hh,cs[k] if not side else "#5C7381")
            p.text(5 if not side else 824,mid,names[k],19,INK,700)
            p.text(174 if not side else 999,mid,f"{n:,}",23,cs[k] if not side else INK,700,"end",NUMFONT)
    cy=st+raw['CN','US']*scale/2;p.rect(360,cy-17,287,36,"#FCF9F4",r=2)
    p.text(503,cy+8,"中国 → 美国   4,639 对",24,"#74431F",700,"middle")
    p.text(1,550,"带宽与关系对数成正比。两端分别归并地理位置，“其他地区”涵盖其余已识别国家和地区。",16,MUT)
    p.line(0,578,1000,578);p.head(0,621,2,"另外四个主要方向");p.head(528,621,3,"同一地区可以承担两种角色")
    p.text(0,654,"基座 → 派生",15,MUT);p.text(473,654,"关系对数",15,MUT,400,"end")
    ranked=sorted(raw.items(),key=lambda x:-x[1])[1:5]
    for i,((a,b),n) in enumerate(ranked):
        y=686+i*31;p.text(3,y,f"{names[a]} → {names[b]}",17,INK)
        p.rect(159,y-9,217*n/ranked[0][1],7,cs.get(a,GRAY));p.text(473,y,f"{n:,}",19,INK,700,"end",NUMFONT)
    p.line(500,607,500,792);p.text(531,654,"发布地",15,MUT);p.text(795,654,"基座来源",15,MUT,400,"end");p.text(995,654,"派生发布",15,MUT,400,"end")
    for i,co in enumerate(["GB","IN","BR","ID"]):
        y=686+i*31;p.text(531,y,names[co],17);p.text(795,y,f"{bases[co]:,}",19,BRONZE,700,"end",NUMFONT);p.text(995,y,f"{ends[co]:,}",19,TEAL,700,"end",NUMFONT)
    p.write("flows")

def scoring():
    p=Plate("ModelRank 版本计分示意与千问基础版和指令版的六月榜单")
    p.head(0,30,1,"同一月榜里的两个千问版本");p.stamp(1000,30,"2026.06   ·   一行是一个模型版本")
    xs=[18,516,778,985]
    for x,t in zip(xs,["模型版本","月表派生数","ModelRank 分值","六月名次"]):p.text(x,76,t,17,MUT,600,'start' if x==18 else 'end')
    p.line(0,90,1000,90)
    wanted=['Qwen/Qwen2.5-7B','Qwen/Qwen2.5-7B-Instruct'];entries={r['完整模型ID']:r for r in records('rank-june.csv')}
    for i,mid in enumerate(wanted):
        r=entries[mid];yy=131+79*i;c=BLUE if i==0 else TEAL
        if i==0:p.rect(0,92,1000,78,PALE)
        p.text(18,yy,'通用基础版' if i==0 else '指令版',21,INK,700);p.text(18,yy+25,mid,17,MUT,font=NUMFONT)
        p.text(516,yy+10,f"{int(r['月表衍生数']):,}",33,c,700,'end',NUMFONT)
        p.text(778,yy+10,f"{float(r['当月归一化 ModelRank 分值']):,.2f}",28,INK,500,'end',NUMFONT)
        p.text(985,yy+10,f"第 {r['名次']} 名",26,c,700,'end')
    p.line(0,258,1000,258);p.head(0,306,2,"为什么派生更多的版本，名次会靠后？")
    p.text(2,346,"影响分沿复用关系回到前作",18,TEAL,700);p.text(538,346,"影响分还考虑哪些信息",18,TEAL,700)
    base=(81,454);child=(237,402);later=(402,396);child2=(238,510)
    for (sx,sy),(tx,ty) in [(later,child),(child,base),(child2,base)]:
        dx,dy=tx-sx,ty-sy;d=math.hypot(dx,dy)
        p.arrow(sx+dx/d*16,sy+dy/d*16,tx-dx/d*23,ty-dy/d*23,TEAL,2.8)
    for (x,y),r,lab,col in [(base,14,'基座版本',BRONZE),(child,11,'派生版本',TEAL),(later,10,'再下一代',BLUE),(child2,10,'另一派生版本',TEAL)]:
        p.circle(x,y,r+4,'white',col,1);p.circle(x,y,r,col);p.text(x,y+38,lab,17,INK,600,'middle')
    p.text(4,579,"示意图的箭头表示影响分回传的方向。",15,MUT)
    p.line(499,332,499,586)
    for i,(a,b) in enumerate([("下游受到多少关注","综合下游版本的下载量和点赞数。"),("开发者做了哪些改动","区分微调、量化等改造方式，并考虑基座规模。"),("有没有后续接力","下游再次被沿用，前作仍可获得影响分。")]):
        yy=399+75*i;p.text(537,yy,a,20,INK,700);p.text(537,yy+26,b,17,MUT)
    p.line(0,613,1000,613);p.head(0,661,3,"换到发布账号，计数单位也会改变");p.stamp(1000,661,"HF 秋季观察   ·   2026.12.01")
    counts = [(r["发布者或基座归属"], int(r["数量"])) for r in records("format-reuse.csv") if r["资料"] == "HF 秋季报告原图"]
    counts.sort(key=lambda entry: entry[1], reverse=True)
    largest = counts[0][1]
    for i,(label,value) in enumerate(counts):
        x=i*335;p.text(x+3,716,label,21,INK,700,font=NUMFONT)
        p.rect(x+4,735,275,8,SOFT);p.rect(x+4,735,275*value/largest,8,[TEAL,BLUE,VIOLET][i])
        p.text(x+3,780,f"{value:,}",28,[TEAL,BLUE,VIOLET][i],700,font=NUMFONT)
    p.write("scoring")

def icon(p, typ, x, y):
    """Small line icons for the five successive material checks."""
    c=TEAL
    if typ==0:
        p.rect(x-14,y-11,28,18,"none",c,1.7,1);p.line(x-7,y+12,x+7,y+12,c,1.7);p.line(x,y+7,x,y+12,c,1.7);p.poly([(x-3,y-7),(x+6,y-2),(x-3,y+3)],"none",c,1.5)
    elif typ==1:
        p.path(f"M{x},{y-6} Q{x-7},{y-13} {x-16},{y-9} V{y+9} Q{x-6},{y+5} {x},{y+12} Q{x+6},{y+5} {x+16},{y+9} V{y-9} Q{x+7},{y-13} {x},{y-6} V{y+12}",stroke=c,sw=1.7)
    elif typ==2:
        p.path(f"M{x-11},{y-2} A12,12 0 0 1 {x+11},{y-5} M{x+11},{y-13} v8 h-8 M{x+11},{y+2} A12,12 0 0 1 {x-11},{y+5} M{x-11},{y+13} v-8 h8",stroke=c,sw=1.9)
    elif typ==3:
        p.rect(x-14,y-14,20,26,"none",c,1.7,1);p.line(x-10,y-7,x-2,y-7,c,1.6);p.line(x-10,y-2,x-2,y-2,c,1.6);p.circle(x+6,y+6,9,"white",c,1.7);p.path(f"M{x+1},{y+6}l4,4l6,-8",stroke=c,sw=1.7)
    else:
        p.poly([(x-15,y-4),(x,y-12),(x+15,y-4),(x,y+4)],"none",c,1.8)
        p.path(f"M{x-15},{y+2}l15,8l15,-8 M{x-15},{y+8}l15,8l15,-8",stroke=c,sw=1.7)

def levels():
    p=Plate("面向具体模型版本的材料完整性阶梯与许可开放性矩阵")
    p.head(0,28,1,"材料完整性 L");p.stamp(1000,28,"逐级累进   ·   每上一级都要满足此前各级的要求")
    p.text(2,79,"拿到一份公开权重，下一步能做什么？",24,INK,700)
    p.text(2,112,"权重是训练得到的参数。再训练还需要代码、环境和数据依据。",17,MUT)
    names=["能运行","能读懂原理","能再训练","能独立验证","能从头复现"]
    material=[["权重、配置和分词器","推理脚本与运行环境"],["原理与训练过程","测试结果与适用范围"],["训练代码与环境","训练数据或完整来源","及处理规则"],["测试代码、数据与环境","训练和测试数据","无重叠的说明"],["数据准备与清洗脚本","完整训练配方","全流程复现指南"]]
    front=["#EAF1F2","#DDEAE8","#286D6B","#D4E3DF","#C4DAD4"]
    topc=["#F4F8F7","#EDF4F1","#8DB6AC","#E4EFEB","#D9E8E2"]
    x0=9;w=191;bot=334;depth=24;rise=15
    for i in range(5):
        x=x0+i*w;yy=254-i*34;hi=i==2;tcolor="white" if hi else INK
        p.poly([(x,yy),(x+depth,yy-rise),(x+w+depth,yy-rise),(x+w,yy)],topc[i],"#94AAA3",1.1)
        p.poly([(x,yy),(x+w,yy),(x+w,bot),(x,bot)],front[i],"#94AAA3",1.1)
        if i==4:p.poly([(x+w,yy),(x+w+depth,yy-rise),(x+w+depth,bot-rise),(x+w,bot)],"#ACC6BE","#94AAA3",1.1)
        cx=x+w*.56;icon(p,i,cx,yy-43);p.line(cx,yy-23,cx,yy-16,"#6F918A",1.2,"2 3")
        p.text(x+12,yy+28,"L"+str(i+1),23,"white" if hi else TEAL,700,font=NUMFONT);p.text(x+12,yy+59,names[i],23,tcolor,700)
        if i:p.line(x,352,x,424,LINE,.9)
        for j,t in enumerate(material[i]):p.text(x+6,371+j*23,t,16,MUT)
    p.line(0,448,1000,448);p.head(0,492,2,"许可开放性 O");p.stamp(1000,492,"矩阵用于读等级组合   ·   单元格不表示版本数量")
    gx,gy,cw,ch=62,551,93,37
    for j in range(4):p.text(gx+(j+.5)*cw,536,"O"+str(j+1),20,BRONZE if j==0 else MUT,700,"middle",NUMFONT)
    for i in range(5):
        row=5-i;p.text(gx-14,gy+i*ch+24,"L"+str(row),20,TEAL if row==3 else MUT,700,"end",NUMFONT)
        for j in range(4):
            xx=gx+j*cw;yy=gy+i*ch;hit=(row==3 and j==0)
            fill=TEAL if hit else "#DCECE8" if row==3 else "#F3E7D4" if j==0 else PALE
            p.rect(xx,yy,cw-4,ch-4,fill,"#CDDBD8",.8,1)
            p.text(xx+(cw-4)/2,yy+22,f"L{row}O{j+1}",17,"white" if hit else (TEAL if row==3 else BRONZE if j==0 else MUT),700 if hit else 400,"middle",NUMFONT)
    opts=[("有限制","例如允许研究使用，商业用途另有条件。"),("互惠","再分发改进版时须沿用相同或兼容许可。"),("宽松","允许修改和商用，须保留规定的权利声明。"),("零义务","许可不附加合同义务，使用者仍须守法。")]
    for i,(name,desc) in enumerate(opts):
        yy=553+i*49;p.text(478,yy,"O"+str(i+1),20,BRONZE if i==0 else TEAL,700,font=NUMFONT)
        p.text(525,yy,name,20,INK,700);p.text(525,yy+22,desc,16,MUT)
    p.rect(0,759,1000,46,"#EBF3F1");p.rect(0,759,4,46,TEAL)
    p.circle(20,781,11,TEAL);p.text(20,786,"3",15,"white",700,"middle",NUMFONT);p.text(42,789,"示例  L3O1",22,TEAL,700);p.text(195,788,"材料足以再训练。若训练数据限于非商业用途，开发收费产品时须核对授权。",16.5,INK)
    p.write("levels")

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for draw in (supply, growth, network, flows, scoring, levels):
        draw()
