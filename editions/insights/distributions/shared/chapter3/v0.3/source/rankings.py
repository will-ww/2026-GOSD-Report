"""Chapter 3 print layout. Units are millimetres and type sizes are bp."""
from pathlib import Path
from collections import Counter
import csv,re,math
from PIL import Image
from typeset import Page,R,A,B,colors,width,pos,wrap,load
D=R/'data';P=load(D/'page-prose.json')
colors.update(rank='684594',deep='403260',mid='7356A0',lavish='F1EDF7',lilac='E3DCEA',line3='D6D3DF',deepgray='4A5869',fog='F3F5F7',mint3='E9F3F0',lake='276C70',gold3='805627',sand3='F8F0E4',goldmid='AA7639',blue3='476F96',cool='EAF0F7',ink3='172D40',wh='FFFFFF',lavmid='B5A1CA',seagreen='4B827C')
SEC=[(37,39,'3.1','R-Ranking','行政区划'),(40,43,'3.2','C-Ranking','企业'),(44,46,'3.3','F-Ranking','基金会'),(47,50,'3.4','P-Ranking','项目'),(51,53,'3.5','E-Ranking','新势力'),(54,56,'3.6','M-Ranking','模型')]
WINDOW={37:'地区榜原档 · 统计窗口待核',38:'影响力前 30 地区内比较 · 原档窗口待核',39:'省级榜与城市榜分别排序 · 原档窗口待核',40:'主期　2025.07—2026.06',41:'历史年度标签与主期月榜分别列示',42:'历史年度标签与主期月榜分别列示',43:'主期企业榜 · 总部为 11 月核对资料',44:'主期　2025.07—2026.06',45:'主期活动 · 2026.11 标签回溯',46:'主期加入与期后加入 · 11 月 25 日项目快照',47:'年度筛选 2026 · 12 月 1 日快照',48:'年度筛选 2026 · 12 月 1 日快照',49:'主期　2025.07—2026.06',50:'主期　2025.07—2026.06',51:'主期榜 · 创建与迁移资格待核',52:'主期榜 · 两组各取前 30',53:'主期 68 仓 · 7—10 月为期后',54:'期末快照　2026.06',55:'期末快照　2026.06',56:'六月榜 · ATOM 4 月 / HF 夏季报告'}
MAIN='https://github.com/will-ww/2026-GOSD-Report/tree/5ede243c4d024b63b85d7bfc06dcdd962eacade2/reports/print-v1.1/upstream-source/GOSD_2026_Chapter3_Merged_v0.1_Source/GOSD_2026_Chapter3_Merged_v0.1/upstream/'
OPEN='https://open-digger.cn/docs/user-docs/metrics/global-openrank'
MONTH='https://open-share.com/insight/open-leaderboard?scope=China&unit=Project&timeType=month&time=2026-11&search=&page=1'
def rows(n,filename):return list(csv.DictReader((D/str(n)/filename).open(encoding='utf-8-sig')))
def block(p,x,y,w,h,c='fog'):p.rect(x,y,w,h,c)
def label(p,x,y,k,title,tone='rank',size=10.3):
    p.badge(x+2.45,y-1.25,k,tone,True,2.2,7.7)
    p.text(x+6.5,y,title,size,'ink3',True)
def source(p,x,y,w,h,target):p.link(x,y,w,h,target)
def arrow(p,x,y,xx,yy,c='mid',lw=.95):
    p.ops.append(r'\draw[->,draw=g'+c+',line width='+str(lw)+'bp] '+pos(x,y)+' -- '+pos(xx,yy)+';')
def dot(p,x,y,r,c):
    p.ops.append(r'\fill[g'+c+'] '+pos(x,y)+f' circle[radius={r}mm];')
def logo(p,fn,x,y,w,h):
    f=A/fn
    if not f.exists():raise FileNotFoundError(f)
    if f.suffix=='.png':
        with Image.open(f) as im: a,b=im.size
    else:
        import fitz
        with fitz.open(f) as doc: a,b=doc[0].rect.width,doc[0].rect.height
    z=min(w/a,h/b);p.image(x+(w-a*z)/2,y+(h-b*z)/2,a*z,b*z,fn)
def frame(p):
    p.image(16,7,6.8,6.8,'osdgs-symbol-compact.pdf')
    p.text(25,12,'GOSD 2026　全球开源发展报告 · 精要版',7.7,'deepgray')
    p.text(194,12,'第三章　全球开源影响力排行榜',7.7,'deepgray',anchor='east')
    p.line(16,15.7,194,c='line3',lw=.55);p.line(16,15.7,31,c='rank',lw=1.85)
    for i in range(10):p.line(132+i*6.28,15.7,136.8+i*6.28,c=f'trail{i}',lw=1)
    p.line(16,279.8,194,c='line3',lw=.5);p.text(16,287,'GOSD 2026　·　全球开源发展报告',7.2,'deepgray')
    p.text(194,287,p.n,9.2,'rank',True,anchor='east')
def lead(p,title,section,window,intro):
    frame(p);p.text(16,22,'GOSR   /   '+section,7.65,'rank',True)
    p.text(194,22,window,7.4,'gold3' if any(t in window for t in ['待核','期后','回溯','历史','夏季']) else 'deepgray',anchor='east',limit=90)
    p.text(16,34,title,19,'ink3',True,'serif',limit=178)
    p.paragraph(16,42,178,intro,10.05,5.2,'ink3','serif',2)
def show_board(p):
    v=load(B/'panels.json')[p.n];scale=178/v['w'];top=51.5
    p.image(16,top,178,v['h']*scale,'panel-'+p.n+'.pdf')
    for k in v['marks']:
        if p.n=='48' and k['id']>1:continue
        p.badge(16+k['x']*scale,top+k['y']*scale,k['id'],'rank',True,2.17,7.95)
def fig_no(n):return n-36
def notes(p,data):
    n=int(p.n);cap=data['caption'];after=238 if n==48 else 198.4
    p.line(16,after,194,c='line3',lw=.42)
    p.paragraph(16,after+4,178,'图 3-'+str(fig_no(n))+'　'+cap,7.75,3.8,'deepgray','sans',2)
    sect=next(s[2] for s in SEC if s[0]<=n<=s[1])
    source(p,16,after+.4,178,7.8,MAIN+sect.replace('.','') if n not in [46,48,54] else {46:'https://aaif.io/projects',48:MONTH,54:next(a['url'] for a in rows(15,'sources.csv') if a['source_id'].zfill(3)=='001')}[n])
    for i,(h,txt) in enumerate(data['notes']):
        x=16 if i%2==0 else 107.5;y=(252 if n==48 else 214)+(i//2)*32
        p.note_head(x,y,i+1,h,'rank',10.2,limit=80)
        if n==52 and i==2:
            p.text(x,y+6.0,'主要用途',7.9,'deepgray');p.text(x+62,y+6,'仓库榜',7.9,'lake',True,anchor='east');p.text(x+85,y+6,'项目榜',7.9,'rank',True,anchor='east')
            for j,(key,first,second) in enumerate([('AI 基础软件',18,4),('智能体与工具',4,25)]):
                yy=y+12+5.5*j;p.text(x,yy,key,8.8,'ink3');block(p,x+35,yy-2.2,12.8*first/30,1.8,'lake');block(p,x+65,yy-2.2,9.7*second/30,1.8,'mid');p.text(x+62,yy,str(first)+' 席',8.7,'lake',True,anchor='east');p.text(x+85,yy,str(second)+' 席',8.7,'rank',True,anchor='east')
            p.text(x,y+24.7,'两列各取 30 席，每项按主要用途归入一类。',7.55,'deepgray')
        else:
            ly=p.paragraph(x,y+6.6,86,txt,9.75,5.0,'ink3','serif',5)
            if ly>=278:raise ValueError((p.n,i,ly))
def opener():
    p=Page('35')
    p.text(194,143.4,'读榜方法　36 →',8.4,'rank',True,anchor='east')
    source(p,159,138,35,9,'p:36')
    for i,s in enumerate(SEC):source(p,15,150.5+17*i,180,14,'p:'+str(s[0]))
    return p
def normal(n):
    if n in (47,48):
        from annual import global_page,china_page
        return global_page() if n==47 else china_page()
    d=P[str(n)];sect=next(s for s in SEC if s[0]<=n<=s[1])
    p=Page(str(n));lead(p,d['title'],sect[3]+'   ·   '+sect[4],WINDOW[n],d['intro'])
    if n in (44,45,46):
        from foundation import foundation,linux,aaif
        {44:foundation,45:linux,46:aaif}[n](p)
    else:show_board(p)
    if n==50:
        from community import community
        community(p)
    else:
        notes(p,d)
    if n==49:
        block(p,16,269.6,178,7.8,'sand3')
        p.text(18.3,274.9,'期后　2026 年 11 月中国月榜',8.0,'gold3',True)
        p.text(66.7,274.9,'开源九问第 5（749 个参与账号）　·　openUBMC 第 6（389 个参与账号）',8.1,'ink3')
        source(p,16,269.6,178,7.8,MONTH)
    return p
