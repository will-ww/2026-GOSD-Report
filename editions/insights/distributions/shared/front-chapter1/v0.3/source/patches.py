from typeset import Page,load,C
from front import at,f
from chapter import NVIDIA,DS,OR,GH,analysis_notes
hf='https://huggingface.co/blog/state-of-open-models-summer-2026'
def notes_page(k):
 p=Page(k);left=19 if k%2 else 11
 analysis_notes(p,left)
 urls={
  27:[('GitHub Octoverse 原文',GH),('DeepSeek 工具',at(4)),('参与、贡献与影响力',at(10))],
  28:[('DeepSeek 开源工具索引',DS),('V3.2 发布说明','https://api-docs.deepseek.com/news/news251201/'),('技术全景',at(61))],
  29:[('NVIDIA 原表 2',NVIDIA),('HF 夏季观察',hf),('模型派生网络',at(80))],
  32:[('参与和贡献的区分',at(10)),('附录　统计期与归属',at(104))],
  34:[('OpenRank 方法',OR),('六仓交集样本',at(50)),('附录　活跃度与贡献度',at(100))],
  35:[('六张生态地图',at(12)),('十大战略建议',at(96)),('附录　定义与方法',at(99))]}
 p.sources(urls[k]);return p

def mask_background(k,rect):
 if k==19 and rect[1]<95:return (234/255,239/255,245/255)
 if k==19 and 200<rect[1]<210:return (243/255,238/255,230/255)
 if k in roman and rect[1]>280:return False
 return (1,1,1)

roman={9:'vii',10:'ix',11:'x',12:'xi',13:'xii',14:'xiii',15:'xiv',16:'xv',17:'xvi',18:'xvii',19:'xviii',20:'xix',21:'xx',22:'xxi',23:'xxii'}
# Rectangle lists identify the white areas that were edited. The underlying old text is removed.
masks={k:[[9.0,204.8,201,277.3]] for k in [27,28,29,32,34,35]}
for k in [11,13,14,15,16,17,18,19,20,21,22,23]:
 masks.setdefault(k,[]).append([182.0,282.4,193.5,288.3])
masks[16]+=[[68.0,y,188.5,y+5.5] for y in (102.1,131.1,160.1)]
masks[16]+=[[58.2,y,188.5,y+5.5] for y in (196.9,211.9,226.9,241.9)]
masks[19]+=[[180,83.9,188.6,88.5],[40.4,203.3,77,208.2]]
masks[14]+=[[110.7,133.1,192.5,137.0],[107.7,241.2,193.0,265.4]]
masks[17]+=[[17.5,261.5,192,265.9]]
masks[137]=[[20,74.6,190.5,81.4]]
masks[138]=[[10.8,84.4,192.0,101.4]]
masks[140]=[[17.8,33.9,193,47],[25.6,212.4,193,223]]
def inherited(k):
 p=Page(k)
 if k in roman:p.stamp(roman[k])
 if k==16:
  p.text(18,82.4,'人才培养、技术选型和社区资助需要不同的证据。先写下要做的决定，再选相应的指标和材料。',9.7,'muted',face='serif',limit=170)
  audiences=[
   ('联读活跃地图和贡献地图，区分参与人数与协作贡献。','再按城市和技术领域查找人才缺口，判断培训和公共投入应放在哪里。',15),
   ('从产品依赖的关键组件入手，核对维护者、发布记录和响应情况。','把技术适配结果与依赖清单对照，明确需要共同维护的模块和接口。',61),
   ('把初次参与者与持续贡献者分开观察，检查外部团队能否接手使用。','核对许可、文档、发布与交接记录，据此安排维护支持。',44)]
  for i,(one,two,dst) in enumerate(audiences):
   y=105.4+i*29;p.text(69,y,one,9.45,'ink',limit=121);p.text(69,y+6.1,two,9.15,'muted',limit=121)
   p.link(22,y-13,166,23,at(dst))
  records=['写明要支持的决策，列出统计对象、平台、地区及归属依据。',
           '注明起止日期、分母、单位与指标版本，比较双方采用同一窗口。',
           '存底表和计算规则，说明怎样去重、处理缺失，让另一位读者能复算。',
           '记录发现和适用范围，明确由谁改进、用什么指标、何时再观察。']
  for i,txt in enumerate(records):p.text(59,201+i*15,txt,9.55,'ink',limit=131)
  p.link(22,260,56,11,at(3));p.link(78,260,104,11,at(99))
 if k==19:
  p.text(18,61.0,'第一章建立共同方法，第二至第五章提供四种证据，第六章把发现转化为行动。',8.55,'muted',limit=169)
  p.text(188,87,'1—12',8.15,'muted',anchor='east')
  p.text(41,207,'智能体技术全景',9.55,'ink')
  p.link(19,202.4,81,6.4,at(61))
  for x,y,w,h,t in [(18,81,172,9,1),(18,108,84,17,13),(107,108,84,17,35),(18,181,84,17,59),(107,181,84,17,75),(18,254,172,9,89)]:
   p.link(x,y,w,h,at(t))
 if k==17:
  p.text(18,264.4,'期后进展：SJ/T 12304—2026 已于 12 月 1 日实施。其余条目信息截至 11 月 12 日。',7.35,'muted',limit=175)
  p.link(18,261,145,5,'https://wap.miit.gov.cn/cms_files/filemanager/1226211233/attach/20268/30c01f53adfe417fb25bf86f4b8a20d0.pdf#page=134')
 if k==14:
  p.text(111.2,136,'2026.09 原始工具名录 · 期后快照',7.1,'muted')
  p.paragraph(108,245,83,'9 月原始工具名录的 86 仓中，48 仓创建于 2025 年以来，占 55.8%。第 4.1 节收录工具层 90 仓、基础设施层 67 仓。新增主仓包括九问 Core、Studio 和 openUBMC 固件集成仓。',8.65,4.6,'ink','serif',5)
  p.link(108,241,84,24,at(61))
 if k==137:
  p.text(21,79,'4.1 Agentic AI',9,'ink',True);p.text(70,79,'157 仓 / 26 类',9,'teal',True)
  p.text(112,79,'155 仓有主期记录，109 仓满 12 月。',9,'ink')
  p.link(20,74,173,8,at(61))
 if k==138:
  p.paragraph(11,88.2,180,'按可见成员范围去重后，4.1 有 96 个可比标签，涵盖 157 个主仓中的 96 个、26 个子类中的 24 个。4.3 有 37 个标签（37/86 项），4.4 有 62 个（65/93 项）。一个标签可以包含多个仓库。',9.45,5.3,'ink','serif',3)
  p.link(11,84.4,179,15,at(64))
 if k==140:
  p.paragraph(18,38.4,175,'对应前置专题 xii—xiii。八项观察包括年度变化、月榜交叉与本版新增视角。各图分别给出对象和时间窗口。',9.65,5.5,'ink','sans',2)
  p.paragraph(26.1,216.2,163,'原始工具层清单 e330d75（2026.09.27）共 86 仓，48 仓创建于 2025 年以来，占 55.8%。第 4.1 节的 157 仓包括两层、26 类。创建时间的比例仍按原始 86 仓计算。',8.2,4.6,'ink','sans',2)
  p.link(25.8,212,165,10,at(61))
 return p
