"""Print layouts for the six ecosystem maps. Distances are in mm, type sizes in bp."""
from pathlib import Path
from typeset import Page, R, B, A, load, dump, colors, pos, width, wrap
import csv, json, math, re

colors.update(atlas='006D70', atlas2='165D77', atlasdark='143643', jade='21685F', amber='8A622C',
              mist='EFF6F5', paleblue='EBF3F7', palegold='F8F2E7', grid='CDDBDD',
              dimink='45616C', lavender='EDEAF5', active='477DA5', impact='95672F',
              ice='B9D9DD', softgold='D3AF73', slate='516C81', faint='F4F7F7',
              hilite='225F64', softgray='CFDADD')
D=R/'data'
PROSE=load(D/'prose.json')
SEC=[(15,17,'2.1','V-Map','活跃'),(18,21,'2.2','C-Map','贡献'),(22,24,'2.3','I-Map','项目影响'),
     (25,26,'2.4','T-Map','人才'),(27,30,'2.5','A-Map','资产'),(31,33,'2.6','Industry-Map','行业')]
U={'open':'https://open-digger.cn/','network':'https://open-digger.cn/docs/user-docs/metrics/global-openrank','community':'https://open-digger.cn/docs/user-docs/metrics/community-openrank','code':'https://innovationgraph.github.com/global-metrics/repositories','hf':'https://huggingface.co/blog/state-of-open-models-summer-2026','hfdata':'https://huggingface.co/docs/hub/datasets-download-stats','industry':'https://github.com/will-ww/2026-GOSD-Report/tree/32451a5b6252e1bd29f34ab9ea8f8b07b330dea3/reports/print-v1.1/upstream-source/GOSD_2026_Chapter2_Merged_v0.1_Source/GOSD_2026_Chapter2_Merged_v0.1/upstream/2.6'}
def where(folio):
    n=int(re.match(r'\d+',str(folio)).group())
    return next((s for s in SEC if s[0]<=n<=s[1]),(0,0,'','GOSO','生态'))
def frame(p):
    _,_,sec,code,section=where(p.n)
    p.image(16,7,6.8,6.8,'osdgs-symbol-compact.pdf')
    p.text(25,12,'GOSD 2026　全球开源发展报告 · 精要版',7.7,'dimink')
    p.text(194,12,'第二章　全球开源生态地图',7.7,'dimink',anchor='east')
    p.line(16,15.7,194,c='grid',lw=.5);p.line(16,15.7,31,c='atlas',lw=1.85)
    for i in range(10):p.line(132+i*6.28,15.7,136.8+i*6.28,c=f'trail{i}',lw=1.0)
    p.line(16,279.8,194,c='grid',lw=.5)
    p.text(16,287,'GOSD 2026　·　全球开源发展报告',7.2,'dimink')
    p.text(194,287,p.n,9.2,'atlas',True,anchor='east')
def lead(p,title,tag,when,intro):
    _,_,_,code,section=where(p.n)
    p.text(16,22,f'GOSO   /   {code}   ·   {tag}' if code!='GOSO' else 'GOSO   /   '+tag,7.65,'atlas',True)
    p.text(194,22,when,7.6,'amber' if ('期后' in when or '情景' in when or '待核' in when) else 'dimink',anchor='east',limit=92)
    p.text(16,34,title,19,'ink',True,'serif',limit=178)
    p.paragraph(16,41.9,178,intro,10.1,5.4,'ink','serif',2)
def sph(p,x,y,r,c):
    p.ops.append(r'\fill[g'+c+'] '+pos(x,y)+f' circle[radius={r}mm];')
def hd(p,x,y,k,title,limit=88):
    p.badge(x+2.4,y-1.35,k,'atlas',True,2.35,8.1)
    p.text(x+6.6,y,title,10.1,'ink',True,limit=limit-6.6)
def call(p,x,y,text,size=8,c='dimink'):p.text(x,y,text,size,c)
def url(p,x,y,w,target):p.link(x,y-3.1,w,4.9,target)
def inside(p,x,y,w,target):url(p,x,y,w,'p:'+str(target))
def caption_notes(p,cap,notes,fig,ref,after=199.0):
    p.line(16,after-2.0,194,c='grid',lw=.4)
    full=f'图 2-{fig}　'+cap
    p.paragraph(16,after+1.6,178,full,7.85,3.8,'dimink','sans',2)
    if ref:url(p,16,after+2.8,178,ref)
    n=len(notes)
    if n==2:
        regions=[(16,213,178),(16,243,178)]
    elif n==3:
        regions=[(16,213,86),(107.5,213,86.5),(16,247,178)]
    else:
        regions=[(16,213,86),(107.5,213,86.5),(16,246.5,86),(107.5,246.5,86.5)]
    for k,((title,body),(x,y,w)) in enumerate(zip(notes,regions),1):
        p.note_head(x,y,k,title,'atlas',10.5,limit=w-7.5)
        end=p.paragraph(x,y+7,w,body,10.05,5.25,'ink','serif',5 if n!=2 else 3)
        if end>274.5:raise ValueError((p.n,k,end))
    if n==2:p.line(16,235.4,194,c='grid',lw=.36)
def preserve(p):
    f=load(B/'board-index.json')[str(p.n)]
    scale=178/f['w'];top=51.55
    p.image(16,top,178,f['h']*scale,f'board-{p.n}.pdf')
    for k in f['marks']:
        p.badge(16+k['x']*scale,top+k['y']*scale,k['id'],'atlas',True,2.12,7.95)
def panelbg(p,x,y,w,h,fill='mist'):
    p.rect(x,y,w,h,fill)
def source_for(n):return U['industry'] if n>=31 else U['hf'] if n in (29,30) else U['code'] if n in (27,28) else U['network'] if n in (18,19,20,21,22,23,24,25,26) else U['open']

colors.update(copper='A3562A', warm='BB8046', burnt='AB552D', deepsea='17627C',
              leaf='047A75', lilac='74548F', china='E5BC64', usa='356A91', other='5D9B83',
              unknown='D5DBDE', atom='A24266', hub='95A2AC', pool='EDF3F5', dusk='253C54',
              lavender2='F3EEF6', amberbg='F8F1DF', inkblue='205C7E')
TABS=[('2.1','活跃度','V-Map','15'),('2.2','贡献度','C-Map','18'),
      ('2.3','项目影响力','I-Map','22'),('2.4','人才','T-Map','25')]
STD3='https://www.ttbz.org.cn/Home/PdfFileStreamGet/c3QsMTAxNjk5'
STD5='https://www.ttbz.org.cn/Home/PdfFileStreamGet/c3QsMTAxNzA0'
P4209='https://standards.ieee.org/ieee/4209/12744/'
P4210='https://standards.ieee.org/ieee/4210/12745/'
MONTH='https://open-share.com/insight/open-leaderboard?scope=China&unit=Project&timeType=month&time=2026-11&search=&page=1'

def opener_overlay():
    p=Page('13')
    p.text(190,144.4,'读图指南　四种指标　14',8.5,'atlas',True,anchor='east')
    p.link(126,137.1,68,10,'p:14')
    for i,(first,last,sec,code,name) in enumerate(SEC):
        y=158.1+i*17.01
        p.text(167.8,y,code,8.1,'atlas',True,anchor='east')
        p.link(19,y-8,174,15.8,'p:'+str(first))
    return p

def make_regular(n):
    row=PROSE[str(n)]
    p=Page(str(n));frame(p)
    lead(p,row['title'],row['eyebrow'],row['when'],row['intro'])
    if n==24:
        projects(p,row)
        return p
    if n==21:crossborder(p)
    else:preserve(p)
    if n==27:
        scale=178/180.3
        for yy,lab,tone,bold in [(94.22,'中国','ink',True),(97.64,'模型 6,017','violet',False),(100.88,'数据 1,338','atlas',False)]:
            p.text(16+(108.65-18.85)*scale,51.55+(yy-51.7)*scale,lab,8.10,tone,bold,anchor='center')
    caption_notes(p,row['caption'],row['notes'],str(n-14),source_for(n))
    if n in (15,18,22,25):
        p.link(16,37,178,12,'p:14')
    return p

def guide():
    p=Page('14');frame(p)
    lead(p,'读图指南｜四种指标怎样看开源协作','生态地图读图指南','方法与标准',
         '同一次协作，可以按行为、开发者或项目来观察。读一张地图前，先确认它记录谁、怎样计算，以及把结果归到哪里。')
    boxes=[(16,52,'active','paleblue','这个月做了多少协作？','区分人数与参与强度',
            '同一账号发起议题、评论并提交修改，活跃人数只计一个。活跃度看五类协作事件，在开发者、仓库和月份内加权求和后开平方根。','统计方法参照　第 5 部分 §8.3.1',STD5),
           (107.5,52,'leaf','mist','一次协作给开发者计多少贡献？','先在仓库内分，再跨仓库相加',
            '示例中，小陈在两个仓库共获 30 分。仓内份额由社区 OpenRank 归一化计算，部分仓库采用活跃度份额。分配后按开发者所在地汇总。','网络方法参照　第 5 部分 §8.3.2',STD5),
           (16,128.1,'copper','palegold','哪些项目把不同参与者连接起来？','在整个协作网络中看项目',
            '全域 OpenRank 结合协作对象、联系强度和历史积累。仓库的影响归到所属项目，再按项目归属地汇总。','方法示例　第 3 部分附录 C',STD3),
           (107.5,128.1,'lilac','lavender2','哪些参与者值得进一步了解？','在个人排序中取前 5%',
            '报告按个人全域 OpenRank 选取高影响力样本，再统计地域分布。寻找合作伙伴时，还要考察项目经验、维护职责和持续参与。','前 5% 为本报告选样阈值',U['network'])]
    for i,(x,y,tone,paper,question,sub,body,ref,target) in enumerate(boxes):
        sec,name,code,folio=TABS[i]
        p.rect(x,y,86.5,73.4,paper);p.rect(x,y,.85,73.4,tone)
        p.badge(x+5.5,y+6.5,i+1,tone,True,2.45,8.35)
        p.text(x+10,y+8.0,name,12.3,'ink',True)
        p.text(x+83.0,y+8.0,sec+'　'+code,7.6,tone,True,anchor='east')
        p.link(x+47,y+1.5,37,11,'p:'+folio)
        p.text(x+4,y+15.7,question,9.25,tone,True)
        if i==0:
            for j,lab in enumerate(['发议题','写评论','提修改','做评审','被合入']):
                xx=x+4+j*15.8
                p.rect(xx,y+22.1,14.5,8.6,'white');p.text(xx+7.25,y+27.85,lab,7.7,'ink',True,anchor='center')
            p.text(x+4,y+36.6,'五类协作事件　→　按权重合计　→　开平方根',8.2,tone,True)
        elif i==1:
            for j,(nm,val,share,res) in enumerate([('甲仓库','60','1/3','20'),('乙仓库','40','1/4','10')]):
                yy=y+21.8+j*9;p.rect(x+4,yy,77.8,7.1,'white')
                p.text(x+6,yy+5.0,nm,8.1,'ink',True)
                p.text(x+25,yy+5.0,val+' 分 × '+share,8.45,'ink')
                p.text(x+79,yy+5.0,'小陈得 '+res+' 分',8.65,tone,True,anchor='east')
        elif i==2:
            nodes=[(9,24),(9,34),(35,23),(35,35),(60,25)]
            for u,v in [(0,2),(1,2),(1,3),(2,4),(3,4)]:
                ux,uy=nodes[u];vx,vy=nodes[v];p.line(x+ux,y+uy,x+vx,y+vy,'warm',.89)
            for j,(xx,yy) in enumerate(nodes):
                if j in (2,3):p.rect(x+xx-2.6,y+yy-2.6,5.2,5.2,'copper')
                else:sph(p,x+xx,y+yy,2,'active')
            p.text(x+66,y+24.8,'圆为人',7.5,'ink');p.text(x+66,y+33.0,'方为仓库',7.5,'ink')
        else:
            for j in range(100):
                row,col=divmod(j,20);sph(p,x+5.0+col*2.0,y+21.6+row*3.45,.78,'lilac' if j<5 else 'softgray')
            p.text(x+49,y+27.9,'5 / 100',14.0,tone,True)
            p.text(x+49,y+35.0,'每个点为一个位置',7.6,'ink')
        p.line(x+4,y+40.6,x+82.7,c='grid',lw=.42)
        p.badge(x+5.7,y+46.2,i+1,tone,False,2.06,7.45)
        p.text(x+10,y+47.6,sub,9.05,'ink',True)
        p.paragraph(x+4,y+54.1,78.7,body,8.4,4.2,'ink','serif',3)
        p.text(x+4,y+69.9,ref,7.6,tone,True);url(p,x+3,y+70.2,79,target)
    p.text(16,211,'这些方法有哪些标准依据？',12.1,'ink',True,'serif')
    p.text(194,211,'国内团体标准　／　期后国际研制进展',8.0,'dimink',anchor='east')
    p.line(16,214.1,194,c='grid',lw=.6)
    p.rect(16,218.5,25.6,25.3,'atlasdark');p.image(22.4,220.3,12.8,12.8,'cesi-white.pdf')
    p.text(28.8,240.6,'参与起草',7.3,'white',anchor='center')
    p.text(45.5,223,'T/CESA 1270.5—2023　开源贡献者评估模型',9.2,'atlas',True)
    p.text(45.5,229.0,'T/CESA 1270.3—2023　社区治理框架',9.2,'atlas',True)
    p.paragraph(45.5,235.3,148,'《信息技术 开源治理》系列团体标准，由中国电子工业标准化技术协会发布，中国电子技术标准化研究院参与起草。第 3 部分附录 C 为资料性示例。',8.5,4.2,'ink','serif',2)
    url(p,45.5,223.4,131,STD5);url(p,45.5,229.4,131,STD3)
    p.rect(16,247.3,25.6,19.3,'dusk');p.image(18.2,253.15,21.2,7.54,'ieee-white.pdf')
    p.text(45.5,252.2,'IEEE P4209　开源项目评价模型',9.05,'lilac',True)
    p.text(45.5,258.1,'IEEE P4210　开源贡献者评估模型',9.05,'lilac',True)
    p.text(45.5,264.7,'两项均于 2026 年 9 月 25 日获批立项，处于研制阶段（Active PAR）。',8.45,'ink')
    url(p,45.5,252.5,116,P4209);url(p,45.5,258.4,116,P4210)
    p.text(16,273,'资料据上述团体标准、IEEE SA 项目登记、OpenDigger 方法文档及本报告附录 A。图中分值与百点图为方法示意。',7.35,'dimink')
    return p

def crossborder(p):
    from map_assets import point
    data=load(D/'contribution.json');flow=data['flow_records']
    obs={(r['developer_country'],r['project_country']):r for r in flow}
    hd(p,16,55.8,1,'沿着箭头，从开发者读到项目',173)
    mapx,mapy,mapw=16,59,86.0
    p.image(mapx,mapy,mapw,mapw*307/628,'crossing.pdf')
    for country,label,dy in [('US','美国',6.4),('CN','中国',6.4)]:
        xx,yy=point(country,628,307)
        p.text(mapx+mapw*xx/628,mapy+mapw*yy/628+dy,label,7.8,'ink',True,anchor='center')
    for j,(origin,dest,title,tone,paper) in enumerate([
            ('China','United States','中国开发者 → 美国项目','deepsea','paleblue'),
            ('United States','China','美国开发者 → 中国项目','copper','palegold')]):
        row=obs[origin,dest];y=59.6+j*21.5
        p.rect(105.5,y,88.5,19.6,paper);p.rect(105.5,y,1,19.6,tone)
        p.text(109.3,y+6.1,title,9.5,tone,True)
        p.text(109.3,y+15.0,f"{row['openrank']:,.2f}",15,'ink',True)
        p.text(191,y+14.8,'占该组贡献 '+f"{row['share_pct']:.2f}%",8.4,tone,anchor='east')
    p.text(16,104.2,'颜色区分流向。右侧读数的单位为 OpenRank。',7.65,'dimink')
    p.line(16,108.4,194,c='grid',lw=.55)
    hd(p,16,115,2,'把每组项目收到的全部贡献看作 100%',172)
    cols=['deepsea','warm','softgray'];leg=['与项目同国的开发者','表中列出的境外开发者','其余来源']
    for x,c,t in zip([16,65,139],cols,leg):
        p.rect(x,118.8,3.0,2.8,c);p.text(x+4.7,121.3,t,8,'dimink')
    for i,(key,nm) in enumerate([('China','中国项目'),('United States','美国项目')]):
        s=data['flow_summary'][key];parts=[s[k] for k in ('local_share_pct','listed_foreign_share_pct','unlisted_unknown_share_pct')]
        y=125.6+i*10.0;x=43
        p.text(16,y+4.3,nm,9.05,'ink',True)
        for j,v in enumerate(parts):
            w=151*v/100;p.rect(x,y,w,6.3,cols[j]);p.text(x+w/2,y+4.7,f'{v:.2f}%',7.9,'white' if j==0 else 'ink',True,anchor='center');x+=w
    p.text(16,148.2,'“其余来源”是前十个来源未覆盖的份额。每行单独加总至 100%。',7.75,'dimink')
    p.line(16,152.0,194,c='grid',lw=.55)
    hd(p,16,158.8,3,'先看哪几个来源？每组列出前三位',172)
    country={'China':'中国','United States':'美国','Canada':'加拿大','Germany':'德国'}
    for col,(key,title) in enumerate([('China','中国项目收到的贡献'),('United States','美国项目收到的贡献')]):
        x=16+90.8*col;p.rect(x,162.4,87,6.1,'pool');p.text(x+2,166.8,title,8.6,'ink',True)
        p.text(x+85,166.8,'组内份额',7.5,'dimink',anchor='east')
        for j,row in enumerate([a for a in flow if a['project_country']==key][:3]):
            y=174.2+j*6.1
            p.text(x+1.8,y,country[row['developer_country']],8.4,'ink')
            p.rect(x+17.1,y-2.5,46,2.6,'faint')
            p.rect(x+17.1,y-2.5,46*row['share_pct']/100,2.6,'deepsea' if j==0 else 'warm')
            p.text(x+85,y,f"{row['share_pct']:.2f}%",8.4,'ink',True,anchor='east')
        p.text(x+1.8,194.0,'前三个来源合计',7.85,'dimink');p.text(x+85,194.0,f"{data['flow_summary'][key]['top3_share_pct']:.2f}%",9.5,'atlas',True,anchor='east')

def white_dot(p,x,y,r,c):
    p.ops.append(r'\draw[draw=g'+c+r',fill=gwhite,line width=.65bp] '+pos(x,y)+f' circle[radius={r}mm];')

def fit_logo(p,logo,x,y,w,h):
    scale=min(w/logo['width'],h/logo['height']);ww=scale*logo['width'];hh=scale*logo['height']
    p.image(x+(w-ww)/2,y+(h-hh)/2,ww,hh,logo['file'])

def projects(p,prose):
    src=load(D/'impact.json')['china_archive_sample'];archive=src['projects']
    with (D/'annual-china-project-top30.csv').open(encoding='utf-8-sig') as f:annual=list(csv.DictReader(f))
    with (D/'2026-11中国项目月榜前十.csv').open(encoding='utf-8-sig') as f:month=list(csv.DictReader(f))
    logos=load(R/'evidence/project-logo-sources.json')
    hd(p,16,54.3,1,'主统计期　中国项目影响力前二十',174)
    p.text(194,54.3,'2025.07—2026.06　／　OpenRank',7.8,'dimink',anchor='east')
    p.text(16,61,'项目',8,'dimink',True);p.text(99.5,61,'OpenRank',7.65,'dimink',anchor='east')
    for j,row in enumerate(annual[:20]):
        name=row['project'];val=float(row['openrank']);yy=65.6+j*3.12
        p.text(16,yy,f'{j+1:02}',7.45,'dimink')
        if name in logos:fit_logo(p,logos[name],22.5,yy-2.55,3.0,2.65)
        p.text(26.8,yy,name,7.45,'ink',j<2,limit=28.2)
        p.rect(56.2,yy-2.1,27.2,1.60,'pool')
        p.rect(56.2,yy-2.1,27.2*val/float(annual[0]['openrank']),1.60,'burnt' if j==0 else 'leaf')
        p.text(100.0,yy,f'{val:,.2f}',7.55,'ink' if j>1 else 'copper',j<2,anchor='east')
    p.text(107.5,61,'影响集中在哪些项目？',9.2,'ink',True)
    p.text(107.5,66.4,'面积为项目读数占30 项归档分值合计的份额。',7.6,'dimink')
    total=src['sum_label_values'];shares=[float(annual[0]['openrank'])/total,float(annual[1]['openrank'])/total]
    shares+=[sum(float(it['openrank']) for it in annual[2:10])/total,sum(float(it['openrank']) for it in annual[10:])/total]
    tx,ty,tw,th=107.5,69.0,86.5,33.4
    for j,(name,share,tone) in enumerate(zip(['OpenHarmony','openEuler','第 3—10 项','第 11—30 项'],shares,['burnt','warm','leaf','active'])):
        batch=shares[:2] if j<2 else shares[2:];bshare=sum(batch);hh=th*bshare;ww=tw*share/bshare
        xx=tx+(tw-ww if j%2 else 0);yy=ty+(th*(sum(shares[:2])) if j>=2 else 0)
        p.rect(xx+.18,yy+.18,ww-.36,hh-.36,tone)
        p.text(xx+ww/2,yy+hh/2-.05,name,7.8,'white',True,anchor='center',limit=ww-1.0)
        p.text(xx+ww/2,yy+hh/2+4.2,f'{100*share:.1f}%',9.35,'white',True,anchor='center')
    p.text(tx,109,'前两项',8.4,'dimink');p.text(tx+23,109,'53.7%',12.2,'copper',True)
    p.text(tx+46,109,'前十项',8.4,'dimink');p.text(194,109,'84.3%',12.2,'leaf',True,anchor='east')
    p.paragraph(tx,117.1,86.5,'面积按项目标签计算。部分标签覆盖的仓库可能重叠。',8.15,4.5,'dimink','sans',2)
    p.line(16,128.2,194,c='grid',lw=.55)
    p.text(16,134.8,'中国项目影响的五年变化',9.5,'ink',True)
    p.text(107.5,134.8,'同一项目，人数位次和影响位次有何不同？',9.05,'ink',True)
    p.text(16,140.4,'五域年度序列　／　万 OpenRank',7.55,'dimink')
    white_dot(p,109.2,139.6,.88,'active');p.text(111.5,140.65,'人数位次',7.35,'dimink')
    sph(p,133.4,139.6,.85,'leaf');p.text(135.9,140.65,'影响位次',7.35,'dimink')
    p.text(194,140.65,'30 项内比较',7.15,'dimink',anchor='east')
    years=[27.74,42.64,50.20,60.80,72.10]
    for val in [0,40,80]:
        y=169.0-val*.285;p.line(22,y,98.5,c='grid',lw=.4);p.text(20,y+.65,str(val),6.85,'dimink',anchor='east')
    points=[(24+i*18.15,169-v*.285) for i,v in enumerate(years)]
    for i,(x,y) in enumerate(points):
        if i:p.line(*points[i-1],x,y,'active',1.16)
        sph(p,x,y,.78,'deepsea');p.text(x,y-2.0,f'{years[i]:.2f}',7.05,'inkblue',True,anchor='center')
        p.text(x,173.7,str(2022+i),7.15,'dimink',anchor='center')
    p.text(16,180,'2022—2026 年累计增长 159.9%。',7.8,'deepsea',True)
    px=lambda rank:146+(rank-1)*2.22
    for rank in [1,5,10,15,20]:
        xx=px(rank);p.line(xx,143.1,xx,173.5,'grid',.35);p.text(xx,178.5,str(rank),6.85,'dimink',anchor='center')
    for j,row in enumerate(archive[:10]):
        yy=144.8+j*3.05
        a=px(row['participant_rank_in_sample']);b=px(row['rank'])
        p.text(107.5,yy+.72,row['project'],7.25,'ink',row['project'] in ['openGauss','PaddlePaddle'],limit=36)
        p.line(a,yy,b,yy,'active',.57);white_dot(p,a,yy,.82,'active');sph(p,b,yy,.61 if a==b else .81,'leaf')
    p.line(16,183.2,194,c='grid',lw=.55)
    p.rect(16,186,178,8.8,'palegold')
    p.badge(20.4,190.3,'2','copper',True,2.35,8.15);p.text(25,192.1,'期后观察　11 月中国项目月榜前十',10.0,'ink',True)
    p.text(191,192.0,'OpenShare　／　2026.11',8.0,'copper',True,anchor='east')
    for j,row in enumerate(month):
        i=j%5;x=16 if j<5 else 106.5
        if i==0:
            for dx,head,anchor in [(1,'名次','west'),(14,'项目','west'),(64.8,'OpenRank','east'),(86.2,'参与者','east')]:
                p.text(x+dx,199.5,head,7.35,'dimink',anchor=anchor)
        yy=205.5+i*5.32
        if row['项目'] in ('openJiuwen','openUBMC'):p.rect(x,yy-3.65,87.5,5.05,'palegold')
        p.text(x+1.1,yy,row['中国月榜名次'],8.0,'copper' if j in (4,5) else 'dimink',True)
        fit_logo(p,logos[row['项目']],x+8.4,yy-3.1,4.1,3.85)
        p.text(x+14.4,yy,row['中文名称'],8.45,'ink',j in (4,5),limit=30)
        p.text(x+64.8,yy,f"{float(row['当月OpenRank']):,.2f}",8.25,'ink',j in (4,5),anchor='east')
        p.text(x+86.2,yy,f"{int(row['参与者']):,}",8.1,'dimink',anchor='east')
    p.link(16,186,178,41,MONTH)
    p.line(16,230.6,194,c='grid',lw=.5)
    p.paragraph(16,235.0,178,'图 2-10　主期榜据第 3.4 节中国项目归档，趋势来自独立五域年度序列。11 月名次、分值和参与者均据同月 OpenShare 中国项目榜。',7.7,3.9,'dimink','sans',2)
    for k,(title,body) in enumerate(prose['notes']):
        x=16+91.0*k;tone='atlas' if k==0 else 'copper'
        p.note_head(x,247,k+1,title,tone,9.95,limit=79)
        p.paragraph(x,254,86,body,9.7,5.15,'ink','serif',4)

def closing():
    p=Page('34');frame(p);d=load(D/'transition.json')
    lead(p,'从全球地图，走向关键主体','第二章回望 · 第三章预告','GOSO  →  GOSR',
         '同一位开发者可以参与境外项目，同一项资源也能被多个行业采用。先读不同活动的分布，再沿着地图寻找共同建设的地区、组织和项目。')
    p.text(16,54.2,'第二章　六张地图分别看什么？',12.2,'atlas',True,'serif')
    p.text(194,54.0,'气泡面积反映数值，各图独立比较',7.65,'dimink',anchor='east')
    p.line(16,57,194,c='atlas',lw=.8)
    tones=['deepsea','leaf','copper','lilac','active','burnt'];homes=[15,18,22,25,27,31]
    qs=['谁在参与，哪里增长？','哪些地区在贡献？','协作汇聚到哪些项目？',
        '高影响力参与者在哪里？','开放资源由谁供给？','仓库与哪些行业有关？']
    periods=['主期 · 活跃账号前五国','主期 · 开发者贡献前五国','主期 · 项目影响前五国',
             '2026.07 人才快照 · 期后','2026 Q2 公开代码仓库','2025 创建组 · 期后文本']
    for i,item in enumerate(d['maps']):
        x=16+i%3*60.2;y=59.1+(i//3)*43.2;w=57.6;tone=tones[i]
        p.text(x,y+4.9,item['section']+'  '+item['title'],10.0,'ink',True)
        p.text(x+w,y+4.8,item['alias'] if i!=5 else '',7.0,tone,True,anchor='east')
        p.text(x,y+10.0,periods[i],7.2,'dimink')
        if item['kind'] in ('bubble','asset'):
            p.image(x+4.65,y+10.75,47.8,23.37,'mini-'+item['section'].replace('.','')+'.pdf')
        else:
            for j,(name,num) in enumerate(item['bars']):
                yy=y+17.7+j*6.4
                p.text(x,yy,name,7.75,'ink')
                p.rect(x+20.8,yy-2.5,23.65*num/604,2.4,'burnt' if j==0 else 'warm')
                p.text(x+w,yy,str(num),8.05,tone,True,anchor='east')
        info=['美国 494.14 万个活跃账号','美国 332.10 万 OpenRank','美国 144.78 万 OpenRank','中国 12,653 人','全球 4.54 亿个公开代码仓库','单位为仓库数'][i]
        p.text(x+w,y+35.85,info,7.05,'dimink',anchor='east')
        p.text(x,y+40.25,qs[i],8.6,tone,True)
        p.link(x,y,w,42.1,'p:'+str(homes[i]))
    for x in (74.8,135.1):p.line(x,60,x,143.3,'grid',.38)
    p.line(16,101.5,194,c='grid',lw=.42)
    p.rect(16,147.3,178,9.6,'dusk')
    p.text(19.6,153.65,'从「分布在哪里」',11,'white',True,'serif')
    p.text(105,153.45,'→',13.3,'china',True,anchor='center')
    p.text(190.5,153.65,'到「谁在发挥作用」',11,'white',True,'serif',anchor='east')
    p.text(16,165.2,'第三章　六类影响力排行榜',12.2,'lilac',True,'serif')
    for x,key,col in [(120,'美国','usa'),(139,'中国','china'),(157.4,'其他','other'),(175.1,'未识别','unknown')]:
        p.rect(x,162.6,2.6,2.6,col);p.text(x+4.0,165.0,key,7.55,'dimink')
    p.line(16,168.2,194,c='lilac',lw=.8)
    group_color={'美国':'usa','中国':'china','其他':'other','未识别':'unknown','AtomGit':'atom','GitHub':'hub'}
    for i,item in enumerate(d['rankings']):
        x=16+i%3*60.2;y=171.2+(i//3)*38.25;w=57.55
        p.text(x,y+4.3,item['section']+'  '+item['title'],10.0,'ink',True)
        p.text(x+w,y+4.3,'第 '+str(item['source_page'])+' 页',7.1,'lilac',anchor='east')
        for j,(name,val) in enumerate(item['top3']):
            yy=y+11.0+j*6.15
            p.text(x,yy,str(j+1).zfill(2),6.9,'lilac',True)
            p.text(x+4.65,yy,name,7.65,'ink',limit=34)
            p.rect(x+4.65,yy+1.25,23.1*val/item['top3'][0][1],.55,'lilac')
        step=1.57;size=1.30;top=y+7.6+(10-math.ceil(item['n']/10))*step/2
        k=0
        for group,count in item['groups']:
            for j in range(count):
                rr,cc=divmod(k,10);p.rect(x+41.1+cc*step,top+rr*step,size,size,group_color[group]);k+=1
        assert k==item['n']
        p.text(x+w,y+26.9,str(k)+' 格',7.0,'lilac',True,anchor='east')
        cap=item['caption'].replace('个入榜地区',' 个地区').replace('家企业',' 家企业').replace('个榜单条目',' 个条目').replace('个项目',' 个项目').replace('个版本',' 个版本')
        p.text(x,y+32.65,cap,7.55,'dimink',limit=w)
        if item['section']=='3.5':
            for dx,lab,col in [(0,'AtomGit 20','atom'),(24.3,'GitHub 10','hub')]:
                p.rect(x+dx,y+34.2,2.0,2,col);p.text(x+dx+3.3,y+36.1,lab,6.8,'dimink')
        else:
            short={'美国':'美','中国':'中','其他':'其他','未识别':'未识别'}
            groups='　'.join(short[group]+' '+str(num) for group,num in item['groups'])
            p.text(x,y+36.1,groups,6.85,'dimink',limit=w)
    for x in (74.8,135.1):p.line(x,171,x,245.9,'grid',.38)
    p.line(16,209.05,194,c='grid',lw=.42)
    p.line(16,249.7,194,c='grid',lw=.55)
    p.text(16,256.0,'怎样读榜单缩览？',9.6,'ink',True)
    p.paragraph(16,262.0,178,'左侧为各榜前三，细线表示同榜内的相对分值。右侧每格代表一个入榜对象。新仓库按平台着色，其余按地域分组。模型采用 2026 年 6 月的 ModelRank，其余采用 OpenRank。',8.35,4.25,'ink','serif',2)
    p.text(16,274.0,'资料据 COSSI v1.7 及第 09 期章末海报。行政区划榜的统计窗口、新仓库的创建与迁移资格仍待核。',7.6,'dimink')
    return p
