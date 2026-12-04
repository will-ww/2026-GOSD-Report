from typeset import Page,load,C,E
from front import at,f
GH=load(E/'chart-data.json')['github']['source']
NVIDIA='https://developer.nvidia.com/blog/build-custom-reasoning-models-with-advanced-open-post-training-datasets/'
DS='https://github.com/deepseek-ai/open-infra-index'
SDG='https://sdgs.un.org/goals';DPG='https://github.com/DPGAlliance/dpg-standard'
WAIC='https://un.china-mission.gov.cn/chn/zgyw/202607/t20260717_11984707.htm'
OR='https://open-digger.cn/docs/user_docs/metrics/global_openrank'
def hero():
 p=Page(26);p.shell('2');p.title('第一章导读　/　从任务到资源','AI 重塑开源，开源塑造 AI','从一次代码修改入手，可以同时看到两种变化。开发者把起草和测试交给智能体，其他团队又从开放的代码、模型和数据中，获得继续改进它的材料。')
 p.image(16,69,178,90,'ai-ring.pdf');p.optical(60.5,114.0,'人工智能',16,'white',True,'serif');p.optical(150.5,114.0,'开源协作',16,'white',True,'serif')
 p.text(105,78,'任务执行　→',9.7,'white',True,anchor='center');p.text(105,153,'←　开放材料',9.7,'white',True,anchor='center')
 p.label(16,173,'一项成果，下一位使用者能接手什么？')
 for i,(h,txt,pn) in enumerate([('代码','能查看实现、修改程序，并把修订送回原项目。',4),('模型','能调用已有能力，也可能在许可范围内调整模型。',5),('数据','能取得训练或评测材料，核对来源及适用任务。',5)]):
  x=16+i*60;p.rect(x,181,57.6,32,'bgl' if i==0 else 'mint' if i==1 else 'lav');p.text(x+3,189,h,11,['blue','teal','violet'][i],True);p.paragraph(x+3,198,51,txt,9.1,5.2,'ink','sans',3);p.link(x,181,57,32,at(pn))
 p.paragraph(16,229,176,'本章先看协作怎样改变，再问开放成果在什么条件下能成为公共能力，最后说明怎样用数据和案例观察进展。任务的提出、修改的采纳、发布后的维护，都能留下可以查证的记录。',10.9,6.2,'ink','serif',4)
 p.sources([('1.1 开源协作',at(3)),('1.2 发展目标',at(6)),('1.3 观察方法',at(8))]);return p
def analysis_notes(p,left=16):
 data=load(C/'reading-notes.json')[str(p.n)]
 positions=[(left,212.2,86.3,'blue'),(left+93,212.2,86.3,'teal'),(left,246.3,179.3,'violet')]
 for i,(x,y,w,tone) in enumerate(positions):
  p.note_head(x,y,i+1,data['heads'][i],tone,10.6,limit=w-7.4)
  last=p.paragraph(x,y+7,w,data['bodies'][i],10.05,4.85,'ink','serif',5 if i<2 else 3)
  assert last<(242.8 if i<2 else 266.2),(p.n,last)

def governance():
 p=Page(30);p.shell('6')
 p.title('1.2　开源发展目标','开源发展目标：从开放资源到公共能力','公共能力，是当地机构和社区能用开放资源回应需求，并且长期提供服务。先看希望改善什么、资源是否具备开放条件，再看当地能否持续运行、谁能受益。')
 goals=load(C/'goals.json')
 p.rect(16,62,88,70.8,'paper');p.rect(106,62,88,70.8,'mint')
 p.badge(21.4,67.9,1,'blue',True,2.4,8.5);p.text(25.6,69.2,'联合国可持续发展目标',10.9,'blue',True);p.text(101,69.2,'17 项',8.6,'blue',True,anchor='east')
 p.image(19,73.5,15.8,15.8,'sdg-wheel.png')
 p.paragraph(38.5,79,61,'共同目标为判断教育、健康、就业等领域需要改善什么提供参照。',8.65,4.9,'muted','sans',3)
 for i,g in enumerate(goals['goals']):
  col,row=divmod(i,9);x=19+col*43;y=94+row*4.44
  p.text(x,y,f"{g['id']:02}",7.5,'blue',True);p.text(x+5.7,y,g['name'],8.02,'ink',limit=34.9)
 p.badge(111.5,67.9,2,'teal',True,2.4,8.5);p.text(115.7,69.2,'数字公共品标准',10.9,'teal',True);p.text(191,69.2,'9 项',8.6,'teal',True,anchor='east')
 details=['说明对应的发展目标','查许可允许哪些用途','确认权属与责任主体','核对关键依赖和替代方案','查使用与维护说明','查看非个人数据的导出机制','核对隐私保护与适用法律','说明采用的标准与实践','查隐私、安全、内容与用户保护']
 for i,g in enumerate(goals['standards']):
  y=78+i*6.12
  p.text(109,y,g['id'],7.85,'teal',True);p.text(115,y,g['name'],8.5,'ink',True,limit=31)
  p.text(148.2,y,details[i],7.65,'muted',limit=42)
 p.badge(18.55,140.2,3,'violet');p.text(23.2,141.6,'开放资源成为可持续公共能力，需要共同检验四项条件',10.6,'ink',True)
 p.image(16,143.1,178,50.1,'public-capability-original.pdf')
 p.paragraph(16,198.7,178,'图 1-4　虚线表示需要用实施记录检验的关系。参照联合国可持续发展目标、数字公共品标准和联合国大学等 2026 年 6 月研究。数字公共品标准中文概述依 CC BY-SA 4.0 使用。',8.05,4.4,'muted','sans',2)
 for i,(head,body) in enumerate([
  ('由使用者界定需求','以本地语言教学为例，先请师生选定教材、语言和典型问题，记录原有正确率与覆盖人数，再判断哪些开放材料适合该任务。'),
  ('让本地团队接得住','核查许可和文档后，请接手团队在当地设备上复现服务。记录硬件和日常运行费用，明确谁负责更新、响应故障和交接。')]):
  x=16+i*91;p.note_head(x,211.7,i+1,head,'blue' if i==0 else 'teal',10.4)
  p.paragraph(x,218,85.9,body,9.6,4.45,'ink','serif',4)
 p.note_head(16,238.2,3,'把服务效果与开放条件分别验证','violet',10.45)
 p.paragraph(16,244.5,178,'资源条件可逐项核对。投入运行后，还要按同一任务复测服务质量、单位成本与受益覆盖，查看故障能否及时修复。这些记录才说明开放投入给当地带来了哪些改善。',9.55,4.6,'ink','serif',2)
 p.rect(16,254,178,12.6,'sand');p.text(18.4,261.4,'期后观察　2026.07.17',8.75,'gold',True)
 p.paragraph(59,259.2,132,'世界人工智能大会主席声明提出负责任地建设开源生态，尊重企业自主选择、保护知识产权。',8.4,4.25,'ink','sans',2)
 p.sources([('联合国 SDGs',SDG),('数字公共品标准',DPG),('AI 公共品研究','https://unu.edu/publication/ai-systems-digital-public-goods'),('大会主席声明',WAIC),('四个发展支柱',at(7))]);return p

def pillars():
 p=Page(31);p.shell('7')
 p.title('1.2　开源发展目标','OSDGs：四个支柱共同支撑公共价值','开源发展目标（OSDGs）是本报告的研究框架。四个支柱把参与机会、资源供给、跨境复用和维护责任联系起来，十个方向分别提供可以查证的观察入口。')
 groups=load(C/'indicators.json')['groups']
 questions=['谁能进入协作？新人能否留下？','代码、模型和数据由谁持续供给？','哪些成果被外部团队接续和复用？','谁承担长期维护？哪些人真正受益？']
 for i,grp in enumerate(groups):
  y=64+i*28.6;t=['blue','teal','gold','violet'][i];bg=['bgl','mint','sand','lav'][i]
  p.rect(16,y,178,26.7,bg);p.rect(16,y,1.05,26.7,t)
  p.badge(20.5,y+5.7,[1,1,2,3][i],['blue','blue','teal','violet'][i],True,2.3,8.4);p.text(24.4,y+7,grp['id'],9.9,t,True);p.text(32.8,y+7,grp['name'],10.8,'ink',True)
  p.text(191,y+7,questions[i],8.7,'muted',anchor='east')
  for j,di in enumerate(grp['dimensions']):
   x=20+j*57;p.image(x,y+12.1,7.4,7.4,di['id']+'.pdf');p.text(x+9,y+14.5,di['id'],7.5,t,True);p.text(x+9,y+20,di['name'],9.1,'ink',True)
 p.text(16,185.9,'贯穿全书的五段主线',8.8,'ink',True)
 for i,(txt,col) in enumerate([('参与','blue'),('供给','teal'),('复用','gold'),('治理','violet'),('公共价值','blue')]):
  x=61+i*27.1;p.text(x,185.9,txt,9.2,col,True)
  if i<4:p.text(x+15.5,185.9,'→',8.3,'muted')
 p.paragraph(16,196.1,178,'图 1-5　四支柱和十方向由本报告提出。D01—D10 用于查找指标，每项的观察问题、用途与目标关联见表 1-1，可测条件见附录。',8.35,4.7,'muted','sans',2)
 analysis_notes(p)
 p.sources([('表 1-1　29 项候选指标',at(9)),('附录　候选指标目录',at(102))]);return p

def closing():
 p=Page(36);p.shell('12');p.title('第一章回望　/　第二章预告','从共同目标走进六张生态地图','第一章用 OSDGs 明确发展目标，用 OSDI 提出观察问题。第二章把这些问题放回具体地区、项目和资源，先辨认一个读数衡量什么，再决定怎样比较。')
 p.label(16,70,'同一个中国，三张主期图给出三个读数')
 for i,(n,unit,h,note,target) in enumerate([('250.48','万人','活跃参与','GitHub 活跃开发者',15),('93.68','万分','开发者贡献','所在地可识别的贡献估计',18),('53.07','万分','项目影响','按项目归属汇总 OpenRank',22)]):
  x=16+i*60;co=['blue','teal','gold'][i];p.rect(x,77,57.4,36,['bgl','mint','sand'][i]);p.text(x+3,85,h,9.5,co,True);p.text(x+3,98,n,16.5,co,True);p.text(x+35,98,unit,8.4,co);p.text(x+3,107,note,8,'muted',limit=52);p.link(x,77,57.4,36,at(target))
 p.paragraph(16,120.5,178,'三项读数均取主期，见图 2-1、2-4、2-8。此处的参与人数按 GitHub 比较，计入国内平台去重补充后，中国约 370 万。',8.65,4.7,'muted','sans',2)
 p.label(16,136,'带着六个问题进入第二章','teal')
 entries=[('2.1','活跃地图','谁在参与，增长发生在哪里？',15),('2.2','贡献地图','哪些地区在共同建设项目？',18),('2.3','项目影响地图','协作影响汇聚在哪些项目？',22),('2.4','人才地图','哪些城市积累了高影响力人才？',25),('2.5','资产地图','代码、模型和数据由谁供给？',27),('2.6','行业地图','开源资源与哪些行业发生联系？',31)]
 for i,(n,h,b,t) in enumerate(entries):
  col=i%2;row=i//2;x=16+col*90;y=146+row*24.8;p.line(x,y,x+86,c='rule');p.text(x,y+8,n,9.4,'teal',True);p.text(x+11,y+8,h,10.5,'ink',True);p.text(x+85,y+8,str(t),9,'muted',anchor='east');p.text(x,y+17,b,9.1,'muted');p.link(x,y,86,23.8,at(t))
 p.rect(16,231,178,21,'paper');p.paragraph(19,239,170,'行业地图含期后探索，按样本记录仓库与行业的联系。阅读时可先查图注中的时期和标签来源，再看各行业有多少项目。',9.7,5.4,'ink','sans',2)
 p.sources([('进入第二章',at(13)),('参与和贡献如何区分',at(10)),('附录：地图口径',at(107))]);return p
