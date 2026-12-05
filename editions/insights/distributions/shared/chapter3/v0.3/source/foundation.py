"""Data-driven print figures for the foundation ranking and the AAIF case."""
from collections import Counter
from rankings import rows,load,D,block,label,logo,source,arrow

FOUNDATION_LOGOS=['linux-foundation','openatom-foundation','apache-software-foundation','stichting-nixos-foundation','rust-foundation','python-software-foundation','godot-foundation','ruby-official','duckdb-foundation','connectivity-standards-alliance','php-foundation','bevy-foundation','gentoo-foundation','trino-foundation','zig-software-foundation','openinfra-foundation','free-ebook-foundation','farama','anoma-foundation','eclipse-foundation']
SUBGROUPS=[('CNCF','cncf'),('PyTorch','pytorch'),('OpenJS','openjs'),('LF AI & Data','lf-ai-data'),('AAIF','aaif'),('RISC-V','riscv'),('OpenSSF','openssf'),('Hyperledger¹','lfdt'),('LF Edge','lf-edge'),('Presto','presto'),('O3DF','o3df'),('LF Networking','lf-networking'),('FinOps','finops')]
AGENTS={'AGENTS.md':'agents-md.png','MCP':'model-context-protocol.png','goose':'goose.png','agentgateway':'agentgateway.pdf','A2A':'agent2agent-protocol.png','Agent Router':'agent-router.png','Agent Skills':'agent-skills.png','Open Responses':'open-responses-symbol.pdf','OpenSandbox':'opensandbox.pdf','OpenEnv':None}
def foundation(p):
    rec=rows(12,'F_Ranking_Top20_v1.0.csv'); label(p,16,57,1,'全球基金会前 20 项')
    block(p,16,61,110,6.6,'lavish')
    for x,st,e in [(17,'名次',False),(31,'基金会 / 原榜标签',False),(99,'OpenRank',True),(125,'项目活跃开发者',True)]:
        p.text(x,65.7,st,7.1,'deepgray',True,anchor='east' if e else 'west')
    for i,a in enumerate(rec):
        yy=72+i*5.75; hot=i<3
        if i%2==1:block(p,16,yy-3.6,110,5.75,'fog')
        p.text(18,yy,f'{i+1:02d}',7.55,'rank' if hot else 'deepgray',hot);logo(p,'f-'+FOUNDATION_LOGOS[i]+'.png',23.9,yy-3.3,5.1,4.6)
        name=a['基金会'].replace('*','¹')
        p.text(31,yy,name,7.95,'ink3',hot,limit=44)
        p.text(99,yy,f"{float(a['OpenRank']):,.2f}",7.9,'ink3',hot,anchor='east')
        p.text(125,yy,f"{int(a['项目活跃开发者_人']):,}",7.8,'ink3',anchor='east')
    p.text(16,189.8,'¹ Ruby 为原榜标签，归集 Ruby 与 Rails 项目。',7.45,'deepgray')
    p.line(129.3,53.8,129.3,193.5,c='line3',lw=.46)
    label(p,133,57,2,'入榜机构所在地')
    counts=Counter(x['机构所在地'] for x in rec)
    for i,(k,v) in enumerate(counts.most_common()):
        y=67+i*5.5;p.text(133,y,k,8.2,'deepgray');block(p,148,y-2.5,33*v/13,2.2,'mid' if i<2 else 'lavmid');p.text(191.5,y,str(v),8.3,'ink3',True,anchor='east')
    label(p,133,109,3,'从机构找到项目')
    for i,(k,v) in enumerate([('LF 标签族',181),('开放原子',41),('Apache',25)]):
        y=119+i*6;p.text(133,y,k,8.4,'deepgray');p.text(191.5,y,f'{v} 项',8.7,'ink3',True,anchor='east')
    p.line(133,136,193.5,c='line3',lw=.4)
    label(p,133,145,4,'再看仓库覆盖')
    for i,(k,v) in enumerate([('开放原子',19043),('LF 去重后',2981),('Apache',1322)]):
        y=155+i*7;p.text(133,y,k,8.4,'deepgray');p.text(191.5,y,f'{v:,} 仓',8.7,'ink3',True,anchor='east')
    p.paragraph(133,182,59,'一个项目可以有多个仓库，同一仓库也能关联多个标签。',8.1,4.4,'deepgray','sans',3)
def linux(p):
    rec=load(D/'12/lf-subgroups.json');label(p,16,57,1,'Linux 基金会的 13 个子标签')
    block(p,16,62,100,7,'lavish')
    for x,k,an in [(18,'位','west'),(32,'子标签','west'),(91,'OpenRank','east'),(114,'仓库数','east')]:p.text(x,67,k,7.55,'deepgray',True,anchor=an)
    for i,(a,(short,icon)) in enumerate(zip(rec,SUBGROUPS)):
        y=75+i*8.15
        if i%2:block(p,16,y-4.8,100,7.7,'fog')
        p.text(18,y,f'{i+1:02d}',7.8,'rank' if i<3 else 'deepgray',i<3)
        logo(p,'f-'+icon+'.png',24,y-4.5,6.2,5.6);p.text(32,y,short,8.2,'ink3',i<3,limit=36)
        block(p,64.2,y-2.4,10.5*a['openrank']/rec[0]['openrank'],1.8,'lavmid');p.text(91,y,f"{a['openrank']:,.1f}",8.2,'ink3',i<3,anchor='east');p.text(114,y,f"{int(a['repositories']):,}",8.0,'ink3',anchor='east')
    p.paragraph(16,184.6,99,'¹ Hyperledger 沿用原榜标签，标识对应 Linux Foundation Decentralized Trust。',7.35,3.9,'deepgray','sans',3)
    p.line(119,53,119,193,c='line3',lw=.48)
    from collections import defaultdict
    from rankings import dot
    label(p,123,57,2,'中位三组的月度名次')
    mon=load(D/'12/foundation-monthly.json')['data'];groups=defaultdict(list)
    for row in mon:
        if row['id'].startswith(':foundations/linux_foundation/'):groups[row['month']].append(row)
    months=sorted(groups)
    for rank in (6,7,8):
        y=66+(rank-6)*9;p.text(124,y+.7,str(rank),7.2,'deepgray');p.line(130,y,191.5,c='line3',lw=.4)
    palette=[('riscv','RISC-V','goldmid'),('openssf','OpenSSF','lake'),('hyperledger','Hyperledger','mid')]
    for j,(key,short,tone) in enumerate(palette):
        points=[]
        for i,month in enumerate(months):
            order=sorted(groups[month],key=lambda a:-a['openrank']);rank=next(h+1 for h,a in enumerate(order) if a['id'].endswith('/'+key))
            points.append((130+61.5*i/(len(months)-1),66+(rank-6)*9))
        for q,v in zip(points,points[1:]):p.line(*q,*v,c=tone,lw=.8)
        for x,y in points:dot(p,x,y,.5,tone)
        xp=123+j*23;p.line(xp,97.3,xp+4.1,c=tone,lw=1.1);p.text(xp+5,98.2,short,6.9,'deepgray')
    p.text(130,91.3,'2025.07',7.2,'deepgray');p.text(191,91.3,'2026.06',7.2,'deepgray',anchor='east')
    label(p,123,110.3,3,'核心仓库占多少分值')
    top=load(D/'12/foundation-top-repos-raw.json')['data']
    for i,(key,name) in enumerate([('cncf','CNCF'),('pytorch','PyTorch'),('openjs','OpenJS'),('lfai','LF AI & Data'),('aaif','AAIF')]):
        z=next(a for a in rec if a['id'].endswith('/'+key));rr=[a for a in top if a['id']==z['id']];tot=z['openrank']
        x=146;y=117+i*5.1;p.text(123,y,name,7.45,'ink3');block(p,x,y-2.5,31,2.2,'line3')
        first=31*rr[0]['openrank']/tot;next2=31*sum(a['openrank'] for a in rr[1:3])/tot
        block(p,x,y-2.5,first,2.2,'mid');block(p,x+first,y-2.5,next2,2.2,'seagreen')
        p.text(192,y,f'{100*(first+next2)/31:.1f}%',7.45,'deepgray',anchor='east')
    p.text(123,145,'紫色 首仓　青色 第 2—3 仓　右列 前三仓合计',7.1,'deepgray',limit=70)
    label(p,123,156.4,4,'从项目追到仓库')
    for i,(key,name) in enumerate([('cncf','CNCF'),('openjs','OpenJS'),('lfai','LF AI & Data'),('pytorch','PyTorch'),('aaif','AAIF')]):
        z=next(a for a in rec if a['id'].endswith('/'+key));y=164.9+i*6.1
        p.text(123,y,name,7.85,'ink3');p.text(165,y,str(z['projects'])+' 项',7.8,'deepgray',anchor='east')
        p.text(192,y,f"{int(z['repositories']):,} 仓",7.8,'ink3',True,anchor='east')
def aaif(p):
    rec=rows(12,'AAIF_10_Projects_2026-11-25.csv')
    rank_order=['AGENTS.md','MCP','goose','agentgateway','A2A','Agent Router','Agent Skills','Open Responses','OpenSandbox','OpenEnv']
    rec=sorted(rec,key=lambda a:rank_order.index(a['图中简称']))
    for i,(xx,w,num,h,sm,back,tone) in enumerate([(16,86,1,'主期内加入 4 项','截至 2026.06.30','mint3','lake'),(105,89,2,'期后另加入 6 项','2026.08—10','sand3','gold3')]):
        block(p,xx,52,w,15,back);label(p,xx+3,59.5,num,h,tone,10.1);p.text(xx+9.5,64.6,sm,7.7,'deepgray')
    block(p,16,70,178,7.6,'lavish')
    for x,t,an in [(18,'项目','west'),(52,'主要用途','west'),(107,'加入 AAIF','west'),(145,'贡献者 / 人','east'),(168,'贡献组织 / 家','east'),(192,'健康分','east')]:p.text(x,75.2,t,7.35,'deepgray',True,anchor=an)
    for i,a in enumerate(rec):
        name=a['图中简称'];y=83.6+i*8.85;hot=name=='MCP'
        if i%2 or hot:block(p,16,y-5.3,178,8.6,'lavish' if hot else 'fog')
        if i==4:p.line(16,y-5.7,194,c='goldmid',lw=.72)
        if AGENTS[name]:logo(p,'f-'+AGENTS[name],18,y-4.5,5.4,5.4)
        p.text(25,y,name,8.45,'rank' if hot else 'ink3',hot,limit=25.7)
        p.text(52,y,a['项目用途简述'],8,'ink3',limit=53)
        p.text(107,y,a['加入AAIF'].replace('-','.'),7.75,'lake' if i<4 else 'gold3')
        p.text(145,y,f"{int(a['贡献者_人']):,}",8.1,'ink3',hot,anchor='east');p.text(168,y,f"{int(a['贡献组织_家']):,}",8.1,'ink3',hot,anchor='east')
        block(p,172,y-2.2,11.5,1.8,'line3');block(p,172,y-2.2,11.5*int(a['健康分'])/100,1.8,'mid');p.text(192,y,a['健康分'],8.45,'rank',True,anchor='east')
        source(p,17,y-5,88,8,a['官网项目页'])
    label(p,16,178.7,3,'MCP 连接工具与数据','rank',9.7);p.paragraph(16,185.7,85,'模型上下文协议让不同的工具以约定的方式向应用提供能力。',8.5,4.1,'deepgray','sans',2)
    label(p,105,178.7,4,'各项分数取同一日快照','rank',9.7);p.paragraph(105,185.7,88,'贡献者、组织和健康分记录于 11 月 25 日。点击项目名称可核对项目页。',8.5,4.1,'deepgray','sans',2)
