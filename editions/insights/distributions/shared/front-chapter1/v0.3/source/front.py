from typeset import Page,load,C,width
chapters=load(C/'toc.json')
def at(printed):return 'f:'+str(24+printed)
def f(physical):return 'f:'+str(physical)

def chapter_rows(p,c,y):
 tone=['blue','teal','violet','gold','teal','blue'][c-1];r=chapters[c-1];p.rect(16,y,178,8.5,'paper')
 p.text(18.5,y+5.95,r['label'],10.9,tone,True)
 p.text(38.5,y+6.0,r['title'],11.4,'ink',True,'serif')
 p.text(191.3,y+5.9,r['p'],9.65,tone,True,anchor='east');p.link(16,y,178,8.5,at(r['p']))
 yy=y+14.4
 for idx,name,num in r['sections']:
  p.text(20,yy,idx,9.3,tone,True);p.text(33,yy,name,10,'ink');p.text(191.0,yy,num,9.5,'muted',anchor='east');p.link(18,yy-3.75,175,5.9,at(num));yy+=6.1
 return yy
def toc1():
 p=Page(9);p.shell('vii',True);p.title('全书目录　/　上','目录','前置内容、第一章至第三章')
 p.label(16,67,'前置内容','teal')
 front=[('关于本报告、编委会','i—ii',3),('专委会介绍与国际合作','iii—iv',5),('序言','v—vi',7),('执行摘要、证据速览、行动','ix—xi',10),('全球开源的八大变化','xii—xiii',13),('研究框架与方法采用','xiv—xv',15),('标准化基础与在研进展','xvi—xvii',17),('阅读路径与综合图指南','xviii—xix',19),('开源人工智能国际合作宣言','xx—xxii',21)]
 for j,(name,lab,physical) in enumerate(front):
  col,row=divmod(j,3);x=16+col*60;y=75.4+row*7.05
  p.text(x,y,name,8.55,'ink',limit=44);p.text(x+56,y,lab,7.9,'teal',anchor='east');p.link(x,y-3.4,56.5,5.7,f(physical))
 for c,y in [(1,100.5),(2,139.5),(3,197.8)]:chapter_rows(p,c,y)
 p.sources([('目录续页：第四至第六章、附录与致谢','new:toc2'),('全书结构与阅读路径',f(19))]);return p
def toc2():
 p=Page('toc2');p.shell('viii',True);p.title('全书目录　/　下','目录（续）','第四章至第六章、附录与致谢')
 for c,y in [(4,62),(5,117),(6,154.5)]:chapter_rows(p,c,y)
 p.label(16,197,'附录与致谢','teal')
 rows=[('附录　指标、方法与数据来源',97),('核心概念、OpenRank 与候选指标',99),('统计期、归属与术语',104),('生态地图与历史情景的计算口径',107),('排行榜、技术全景与模型生态的核验范围',112),('八大变化的证据与比较口径',116),('致谢　/　Acknowledgements',117)]
 for i,(title,pg) in enumerate(rows):
  y=207+i*7.1;p.text(19,y,title,9.8,'ink',i in (0,6));p.text(191,y,pg,9.7,'muted',anchor='east');p.link(17,y-3.9,176,5.8,at(pg))
 p.sources([('目录上页：前置内容、第一至第三章',f(9)),('如何读懂一页综合图',f(20))]);return p
def executive():
 p=Page(10);p.shell('ix',True)
 p.title('年度发现与期后观察','执行摘要','本报告沿参与、供给、复用、治理与公共价值五段主线，观察不同地区怎样参与开源、哪些成果被跨境使用，以及开放资源怎样支撑当地的长期服务。')
 p.rect(16,66,178,59,'bgl');p.rect(16,66,1.1,59,'blue')
 p.badge(22.55,72.6,1);p.text(27,74,'中国开发者活跃在全球和本土平台',11,'blue',True)
 p.text(20,93,'约 370 万',23,'blue',True)
 p.text(20,103,'中国跨平台活跃开发者估计',9,'ink',True)
 p.text(20,111,'主期　2025.07—2026.06',8.4,'muted')
 p.text(88,84,'GitHub 观察',8.65,'blue',True);p.text(189,84,'国内平台去重补充',8.65,'teal',True,anchor='east')
 length=101;github=250.48;domestic=120;split=length*github/(github+domestic)
 p.rect(88,88,split,3.4,'blue');p.rect(88+split,88,length-split,3.4,'teal')
 p.text(88,98,'250.48 万',11,'blue',True);p.text(189,98,'约 120 万',11,'teal',True,anchor='east')
 p.paragraph(88,107,101,'在同一 GitHub 口径下，美国 494.14 万、印度 285.09 万、中国 250.48 万。国内平台新增覆盖的参与者另作去重估计。',9.3,4.9,'ink','sans',3)
 p.link(17,67,176,57,at(15))
 p.rect(16,132,178,47,'mint');p.rect(16,132,1.1,47,'teal')
 p.badge(22.55,138.6,2,'teal');p.text(27,140,'中国开放模型如何进入跨国再开发',11,'teal',True)
 p.text(20,157,'53.8%',22,'teal',True);p.text(20,166,'跨国关系中的中国基座来源',8.8,'ink')
 p.text(20,174,'期后快照　2026.09.13',8.15,'muted')
 p.paragraph(88,148,101,'在基座和派生发布地均可识别的 10,943 对跨国关系中，53.8% 的基座来自中国，68.7% 的派生版本发布于美国。前者追踪模型来源，后者追踪团队在哪里继续开发。',9.9,5.25,'ink','sans',5)
 p.link(17,133,176,44,at(81))
 p.badge(18.55,191.6,3,'violet');p.text(23.5,193,'开放资源怎样成为当地可持续使用的公共能力',10.65,'violet',True)
 for i,(h,t) in enumerate([('可获得','材料和使用权利'),('可复用','设备和语言适配'),('可维护','更新、响应与交接'),('有成效','成本、质量与覆盖')]):
  x=16+i*45;p.rect(x,201,42.7,18,'paper');p.text(x+2.8,208.6,h,10.2,'violet',True);p.text(x+2.8,215.7,t,8.65,'muted')
 p.paragraph(16,231,176,'以本地语言服务为例，公开模型后，当地团队还要测试语言表现、承担推理费用并安排更新。连续记录服务质量、受益人群和实际支出，才能判断公共投入带来了什么。',11,6.3,'ink','serif',4)
 p.sources([('图 2-1　平台覆盖',at(15)),('图 5-5　跨国派生关系',at(81)),('图 1-4　公共能力条件',at(6)),('附录　生态地图口径',at(107))]);return p

def action():
 p=Page(12);p.shell('xi',True);p.title('四项行动主张','从发现到行动','各方可以先选一个共同任务，约定要留下哪些记录，再回到同一批证据检查进展。')
 rows=[('共同试用评价方法','政府、企业、社区','先选一个具体项目，写明统计对象、期间、平台与指标。请另一团队用同一底表复算，并记录产生差异的环节。','可交付：一份可复算的指标表。',at(8)),
       ('围绕真实复用共同维护','项目维护者、技术伙伴','沿代码、模型或数据的实际使用关系，找出需要共同维护的接口、版本或测试资料，明确谁负责后续更新。','可交付：适配清单、版本记录和维护联系人。',at(50)),
       ('由当地伙伴确定需求','公共机构、资助方','请使用服务的人共同选择语言和任务。项目启动时记录原有质量与成本，运行后用同样的样例复测。','可交付：本地评测样例与持续运行预算。',at(83)),
       ('把人才培养接到持续服务','高校、基金会、社区','让学习者在真实项目中提出问题、评审修改并承担交接。观察哪些维护工作在支持期结束后仍能完成。','可交付：任务、交接人及后续服务记录。',at(96))]
 for i,(h,who,b,last,link) in enumerate(rows):
  y=66+i*47.5;tone=['blue','teal','violet','gold'][i];p.line(16,y,194,c='rule');p.badge(19.25,y+7.4,i+1,tone,False,3.15,10.1)
  p.text(27,y+9,h,12,'ink',True);p.text(193,y+8.8,who,8.7,tone,anchor='east')
  p.paragraph(27,y+18.5,164,b,10.05,5.3,'ink','serif',3)
  p.text(27,y+36.1,last,9.2,tone,True);p.link(16,y+1,176,12,link)
 p.sources([('研究方法',at(8)),('项目协作案例',at(50)),('十大战略建议',at(96))]);return p
