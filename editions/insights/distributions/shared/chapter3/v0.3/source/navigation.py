"""Reading guide and chapter transition. The miniatures reproduce the units of each source."""
from rankings import Page, lead, block,label,logo,source,arrow,dot,rows,load,D,SEC,OPEN,MAIN
from tech_preview import preview

def closing():
    p=Page('57')
    lead(p,'从影响力排行，走向技术分工','第三章回望　·　第四章预告','GOSR　→　技术全景','六类榜单帮我们找到值得追踪的主体。进入技术全景后，再沿一项具体任务看各个项目怎样接力，以及谁负责接口、适配和后续维护。')
    project_snapshot=load(D/'annual-2026-1201/summary.json')
    orgs=project_snapshot['organizations'];bands=project_snapshot['organization_groups']
    panel=[('3.1　行政区划','前十地区来自七国','4 席美国，另六国各 1 席。'),('3.2　企业','全球百强来自 15 国','三家企业的 OpenRank，单位为万分。'),('3.3　基金会','前 20 项覆盖六国','美国 13 项，荷兰 3 项，其余各 1 项。'),('3.4　项目',f'中国百强关联 {orgs} 家组织','年度项目榜'),('3.5　新势力','从 68 个仓库到 1 个项目','CANN 的 8 个组件入仓库前 30。'),('3.6　模型','总榜第 594，任务组第 1','MiniLM L12 在重排组居首。')]
    for i,(tag,h,cap) in enumerate(panel):
        x=16+i%3*60.1;y=52.3+i//3*40.8
        block(p,x,y,57.6,38.7,'fog' if i%2 else 'lavish')
        p.text(x+2.8,y+5.9,tag,8.6,'rank',True);p.text(x+2.8,y+12.8,h,8.9,'ink3',True,limit=52.2)
        if i==0:
            for j in range(10):dot(p,x+4.5+j*4.78,y+22.8,1.55,'mid' if j<4 else 'lavmid')
        if i==1:
            for j,(org,v,colour) in enumerate([('微软',167060,'mid'),('华为',141254,'lake'),('谷歌',82518,'blue3')]):
                yy=y+18+j*4.5;p.text(x+3,yy,org,7.1,'ink3');block(p,x+14,yy-2.05,24*v/167060,1.8,colour);p.text(x+54,yy,f'{v/10000:.2f}',7.1,'deepgray',anchor='east')
        if i==2:
            for j in range(20):block(p,x+3+(j%10)*3.3,y+18.2+(j//10)*4.1,2.55,2.55,'mid' if j<13 else 'lake' if j<16 else 'lavmid')
        if i==3:
            for j in range(orgs):block(p,x+3+(j%20)*2.50,y+18+(j//20)*4.3,1.99,2.75,'mid' if j<bands[0][0] else 'lake' if j<bands[0][0]+bands[1][0] else 'goldmid')
        if i==4:
            for j in range(68):dot(p,x+3.8+j%17*1.42,y+17.5+j//17*2.35,.53,'mid')
            arrow(p,x+31,y+21.1,x+41,y+21.1,'mid');block(p,x+44,y+18.4,5.3,5.3,'rank')
        if i==5:
            p.text(x+4,y+24.5,'594',13.0,'deepgray',True);arrow(p,x+17,y+21.8,x+32,y+21.8,'lake');p.text(x+37,y+24.5,'1',14,'lake',True)
        if i==3:
            p.text(x+2.8,y+30.8,'每家入榜　1 项 / 2—4 项 / 5 项以上',7.05,'deepgray')
            p.text(x+2.8,y+35.5,f"12.01 年度快照　{bands[0][0]} 家 / {bands[1][0]} 家 / {bands[2][0]} 家",7.05,'deepgray')
        else:p.text(x+2.8,y+34.2,cap,7.5,'deepgray',limit=52)
        source(p,x,y,57.6,38.5,'p:'+str(SEC[i][0]))
    p.text(16,141,'第四章　全球开源技术全景洞察',13.5,'lake',True,'serif')
    p.text(194,141,'沿着具体任务看项目分工',8.4,'deepgray',anchor='east')
    tech=[
        ('4.1　智能体','month-openJiuwen.png','开源九问','提出任务','调用工具','任务被怎样拆开、执行？','谁提供模型和运行工具？','https://github.com/openJiuwen'),
        ('4.2　开源模型','Qwen.png','Qwen','任务需求','模型选择','检索文本、识别声音，各需要','怎样的模型？','https://huggingface.co/Qwen'),
        ('4.3　云基础设施','tech-kubernetes.pdf','Kubernetes','调度任务','容器运行','服务分到不同机器后，谁安排','运行、连通网络和观察故障？','https://kubernetes.io/'),
        ('4.4　数据库系统','tech-postgresql.pdf','PostgreSQL','写入事务','存储检索','写入一条记录、统计一张表，','分别要哪些组件配合？','https://www.postgresql.org/'),
        ('4.5　RISC-V','f-riscv.png','RISC-V','指令规范','芯片实现','一份开放指令规范，怎样变成','可运行的芯片与软件工具？','https://riscv.org/'),
        ('4.6　PyTorch 生态','annual-global-07.png','PyTorch','训练框架','任务库','谁维护框架和训练工具，','谁把新版本测好、发布？','https://pytorch.org/')]
    for i,(tag,im,brand,stage,next_stage,q1,q2,url) in enumerate(tech):
        x=16+i%3*60.1;y=146+i//3*42.5
        block(p,x,y,57.6,40.5,'mint3' if i%2==0 else 'fog')
        p.line(x,y,x+57.6,c='seagreen',lw=1.15)
        p.text(x+2.4,y+6.65,tag,10.4,'ink3',True)
        if i==4:
            logo(p,im,x+2.4,y+7.0,21.5,13.7)
        else:
            logo(p,im,x+2.5,y+9.6,8.3,7.35)
            p.text(x+12.1,y+14.9,brand,8.3,'lake',True,limit=41.7)
        preview(p,i,x,y)
        p.text(x+2.45,y+32.2,q1,8.0,'ink3');p.text(x+2.45,y+37.2,q2,8.0,'ink3')
        source(p,x+1.2,y+8.1,55,10,url)
    label(p,16,239.3,1,'以启动一个容器为例，看三个环节如何接力','lake',10.45)
    block(p,16,243.8,178,20.4,'cool')
    for i,(name,role) in enumerate([('Kubernetes · kubelet','节点管理程序发出启动请求'),('CRI · 容器运行时接口','约定请求和响应的格式'),('containerd 或 CRI-O','接收请求，启动容器')]):
        x=18.5+i*60;p.text(x,251.2,name,9.1,'lake',True);p.text(x,258.8,role,8.05,'deepgray')
        if i<2:arrow(p,x+49.0,251.1,x+55,251.1,'lake')
    source(p,16,243.8,178,20.4,'https://kubernetes.io/docs/concepts/architecture/cri/')
    p.text(16,270.4,'循着一个项目往下读，可以找到它依赖的接口、与它配合的软件，以及下一次发布时负责维护的人。',8.7,'ink3',True,limit=178)
    p.text(16,275.7,'依据　发布系列 10—15、年度项目榜 12 月 1 日快照、第四章技术全景及 Kubernetes CRI 文档。标识为各节的项目或组织示例。',7.05,'deepgray',limit=178)
    return p
