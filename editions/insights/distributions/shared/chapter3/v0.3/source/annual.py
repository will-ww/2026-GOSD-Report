"""The two frozen OpenShare annual-view plates. All labels, numbers and seat cells are editable."""
import csv
from rankings import Page,lead,block,label,logo,source,D,MONTH
from typeset import load,colors,width,pos
from decimal import Decimal
from datetime import datetime
BASE=D/'annual-2026-1201'
SNAP=load(BASE/'summary.json')
YEAR='报告主期 2025.07—2026.06　/　本页另用年度快照'
colors.update(seatUS='DDD1EE',seatCN='A6DCCB',seatNL='AFD6F0',seatDE='F2D59C',seatOTH='EAC4C0',seatUNK='D8DDE1')
SEATS={'美国':'seatUS','中国':'seatCN','荷兰':'seatNL','德国':'seatDE','其他 8 国':'seatOTH','未识别':'seatUNK'}

def table(name):
    with (BASE/name).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))

def stamp(p):
    block(p,16,50.3,178,7.8,'lavish')
    p.text(18.1,55.6,'年度特别榜',8.45,'rank',True)
    p.text(41,55.6,'年度筛选 2026，原榜未列逐日起止日',7.7,'ink3')
    p.text(192,55.6,'数据更新时间　'+datetime.fromisoformat(SNAP['as_of']).strftime('%Y.%m.%d %H:%M')+'（北京时间）',7.9,'deepgray',anchor='east')

def global_page():
    p=Page('47')
    lead(p,'3.4 全球开源项目影响力排行榜','P-Ranking   ·   全球百强',YEAR,
         'OpenHarmony、CANN 与 OpenClaw 居前三。OpenRank 衡量项目在公开协作网络中的影响，参与账号数单列，便于对照协作规模。')
    stamp(p)
    label(p,16,66,1,'全球百强席位图','rank',10.65)
    p.text(83,66,'按发起或托管组织的国别标签归类',8.5,'deepgray',True)
    seats=table('global-top100.csv');tiers=table('global-seat-matrix.csv')
    for j,s in enumerate(seats):
        xx=16+(j%10)*5.88;yy=69.2+(j//10)*5.26
        block(p,xx,yy,5.48,4.78,SEATS[s['org_country_group']])
        if s['project'] in ('openUBMC','开源九问'):
            p.ops.append(r'\draw[gseagreen,line width=.8bp] '+pos(xx+.12,yy+.12)+' rectangle '+pos(xx+5.36,yy+4.66)+';')
        p.optical(xx+2.74,yy+2.39,s['rank'],6.95,'ink3',s['org_country_group']=='中国')
        source(p,xx,yy,5.48,4.78,s['url'])
    p.text(16,126,'每格一席，可点击查看项目。',7.65,'deepgray')
    p.text(16,131.3,'描边两席　29 openUBMC　30 开源九问',7.2,'lake',True)
    for x,t in [(122.1,'1—10 名'),(143.2,'11—30 名'),(167,'31—100 名'),(191.4,'合计')]:
        p.text(x,73.3,t,7.1,'deepgray',True,anchor='east')
    for j,s in enumerate(tiers):
        yy=80+j*6.62;n=s['org_country_group']
        if j%2==0:block(p,81.5,yy-4.35,112.5,6.2,'fog')
        block(p,83,yy-3,3.7,3.65,SEATS[n]);p.text(89,yy,n,8.05,'ink3',n=='中国')
        for x,k in zip([122,143,167,191.5],['ranks_1_10','ranks_11_30','ranks_31_100','total']):
            p.text(x,yy,s[k],8.15,'lake' if n=='中国' else 'ink3',k=='total' or n=='中国',anchor='east')
    p.text(82,122.5,'各名次段占百强总分的比例（四舍五入）',7.9,'rank',True)
    x=82
    for fraction,display,col in zip(SNAP['global_tier_percentages'],SNAP['global_tier_display'],['seatUS','seatNL','seatDE']):
        w=112*float(fraction)/100;block(p,x,125,w-.4,5.5,col);p.optical(x+w/2,127.75,display+'%',7.35,'ink3');x+=w
    for x,t in zip([104,140,174],['1—10 名','11—30 名','31—100 名']):p.text(x,134.1,t,6.9,'deepgray',anchor='center')
    label(p,16,143,2,'全球前二十　项目的用途与参与规模','rank',10.65)
    G=seats[:20]
    for side in range(2):
        x=16+90*side
        block(p,x,146,88,6.3,'deep')
        for q,t in [(1.4,'名次 / 项目'),(67.2,'OpenRank'),(86.6,'参与账号')]:p.text(x+q,150.5,t,7.35,'wh',True,anchor='east' if q>60 else 'west')
        for j,entry in enumerate(G[side*10:side*10+10]):
            yy=153.2+8.72*j;k=int(entry['rank']);tone='lake' if seats[k-1]['org_country_group']=='中国' else 'ink3'
            if j%2==0:block(p,x,yy-.1,88,8.5,'fog')
            block(p,x,yy+.6,.55,6.9,SEATS[seats[k-1]['org_country_group']])
            p.text(x+5.6,yy+3.8,str(k),7.65,'deepgray',True,anchor='east')
            logo(p,entry['logo'],x+6.8,yy+.75,6.2,6.2)
            p.text(x+14,yy+3.5,entry['project'],8.65,tone,True,limit=32)
            p.text(x+14,yy+7.25,entry['purpose'],6.9,'deepgray',limit=40)
            p.text(x+67.1,yy+5.1,f"{Decimal(entry['score_display']):,.1f}",8.5,tone,True,anchor='east')
            p.text(x+86.7,yy+5.1,f"{int(entry['participants']):,}",7.95,'deepgray',anchor='east')
    p.line(16,242.2,194,c='line3')
    p.note_head(16,250,1,'openUBMC 与开源九问在全球榜相邻','rank',9.65)
    p.paragraph(16,256,85,'按发起或托管组织归类，全球百强有 10 席归为中国，其中 4 席进入前十。openUBMC 排第 29，开源九问排第 30。',8.65,4.25,'ink3','serif',4)
    p.note_head(107,250,2,'从项目分值看协作关系','rank',9.65)
    p.paragraph(107,256,87,'vLLM 有 11,216 个参与账号，排第 7。PyTorch 有 4,588 个，排第 8。OpenRank 还考虑开发者参与哪些项目、彼此联系有多紧密。',8.65,4.25,'ink3','serif',4)
    p.text(16,274.8,'图 3-11　OpenShare 2026 年度全球项目榜。组织国别据 GOSD 与 OpenDigger 标签。报告主期分析见第 49—50 页。',7.25,'deepgray',limit=178)
    source(p,16,269.5,178,7.5,SNAP['urls']['Global'])
    return p

def china_page():
    p=Page('48')
    lead(p,'3.4.1 中国项目：从基础软件到 AI 工具','P-Ranking   ·   中国百强',YEAR,
         'openUBMC 得 5,507.52 分，有 696 个参与账号。开源九问得 5,490.41 分，有 1,680 个参与账号。两者相差 17.11 分，分列中国第 5、第 6。')
    stamp(p)
    label(p,16,65.5,1,'中国榜前二十　各自在全球排第几？','rank',10.65)
    p.text(194,65.5,'按中国名次排列　·　卡内数字为全球名次',7.6,'deepgray',anchor='east')
    rows=table('china-top100.csv')
    for j,item in enumerate(rows[:20]):
        x=16+17.87*(j%10);y=68.35+13.35*(j//10)
        member=item['in_both_100']=='1'
        background,tone=('mint3','lake') if member else ('fog','deepgray')
        block(p,x,y,17.32,12.55,background)
        if item['project'] in ('openUBMC','开源九问'):
            p.line(x,y,x+17.32,c='seagreen',lw=1.25)
        logo(p,item['logo'],x+.9,y+1.0,4.7,4.7)
        p.text(x+15.95,y+5.5,item['global_rank'],9.55,tone,True,anchor='east')
        name=item['project'];size=7.55
        while width(name,size,'sans',True)>16.6:size-=.12
        p.text(x+8.66,y+10.45,name,size,'ink3',True,anchor='center')
        source(p,x,y,17.32,12.55,item['url'])
    p.badge(18.2,98.1,1,'rank',False,1.92,6.9)
    p.text(22.3,99.2,'上排 10 项同时进入全球百强。下排是中国第 11—20 名，全球名次从 Milvus 的第 101 到 OpenViking 的第 155。',7.8,'deepgray',limit=171)
    label(p,16,107.3,2,'中国项目百强全名单','rank',10.55)
    p.text(194,107.3,'每栏从上往下读　·　分值保留一位小数',7.55,'deepgray',anchor='east')
    multiline={'Apache ShardingSphere':('Apache','ShardingSphere'),'DaoCloud Public Image Mirror':('DaoCloud Public','Image Mirror'),'Open Cluster Management':('Open Cluster','Management'),'Apache DolphinScheduler':('Apache','DolphinScheduler')}
    for col in range(4):
        x=16+44.82*col
        block(p,x,110.0,43.45,5.7,'deep')
        p.text(x+1.05,114.2,f'{col*25+1}—{col*25+25} 名',7.3,'wh',True)
        p.text(x+42.6,114.2,'OpenRank',6.95,'wh',True,anchor='east')
        for j,item in enumerate(rows[col*25:col*25+25]):
            y=117.1+j*5.08;k=int(item['rank']);name=item['project']
            if j//5%2==1:block(p,x,y-1.0,43.45,5.10,'fog')
            if j%5==0:p.line(x,y-1.0,x+43.45,c='line3',lw=.37)
            p.text(x+4.9,y+2.72,str(k),6.8,'deepgray',anchor='east')
            tone='lake' if k<=10 else 'ink3'
            if name in multiline:
                for l,t in enumerate(multiline[name]):p.text(x+6.2,y+1.24+l*2.37,t,6.65,tone)
            else:
                size=8.05
                while width(name,size,'sans',k<=10)>25.15:size-=.1
                p.text(x+6.2,y+2.89,name,size,tone,k<=10)
            p.text(x+42.6,y+2.9,f"{Decimal(item['score_display']):,.1f}",7.6,tone,k<=10,anchor='east')
    bands=SNAP['organization_groups']
    p.note_head(16,250.6,2,f"{SNAP['organizations']} 家组织里，有 {bands[0][0]} 家各有一个项目入榜",'rank',9.65)
    for j,(desc,(orgs,items)) in enumerate(zip(['各 1 项','各 2—4 项','各 5 项及以上'],bands)):
        amount=f'{orgs} 家 / {items} 项'
        x=16+59.95*j;block(p,x,254.1,58.1,8.6,'lavish');p.text(x+2,259.8,desc,7.55,'deepgray')
        p.text(x+56.25,259.8,amount,8.55,'rank',True,anchor='east')
    p.text(16,267.8,f"前十项合计占中国百强总分的 {SNAP['china_top10_percentage']}%。openUBMC 面向服务器硬件管理，开源九问提供智能体开发工具。",7.85,'ink3',limit=178)
    p.text(16,274.8,'图 3-12　OpenShare 2026 年度中国项目榜与同版全球榜。组织按项目标签匹配，每个项目计一次。',7.3,'deepgray',limit=178)
    source(p,16,269.5,178,7.5,SNAP['urls']['China'])
    return p
