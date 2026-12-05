"""Three ways to arrive at a rank. Published examples and a clearly labelled fictional company sum."""
from rankings import Page,lead,block,label,logo,source,arrow,dot,SEC,OPEN

def guide():
    p=Page('36')
    lead(p,'读榜方法　同一个名次，比较的是什么','六类榜单','方法与统计口径',
         '看到“第 1 名”，先问排的是谁。地区汇总账号分值，企业汇总仓库分值，模型沿版本之间的复用关系计分。下列三个例子展示一条记录怎样进入榜单。')
    nav=[('3.1 地区','一个州、省或地区'),('3.2 企业','一家企业'),('3.3 基金会','一个机构或标签组合'),('3.4 项目','一个项目标签'),('3.5 新势力','仓库或项目分榜'),('3.6 模型','一个发布版本')]
    for i,(title,unit) in enumerate(nav):
        x=16+60*(i%3);y=51.1+(i//3)*7.2
        block(p,x,y,58,6.6,'lavish' if i<3 else 'fog')
        p.text(x+1.8,y+4.7,title,8,'rank',True)
        p.text(x+22.5,y+4.7,unit,7.6,'deepgray')
        source(p,x,y,58,6.6,'p:'+str(SEC[i][0]))
    label(p,16,73.6,1,'地区榜　把开发者的协作影响归到所在地','rank',11.3)
    block(p,16,77.2,178,48,'lavish')
    group=[(21,89,'地区 A',[(34,88,'A1'),(34,98,'A2')]),(21,115,'地区 C',[(34,109,'C1'),(34,119,'C2')]),(87,101,'地区 B',[(84,93,'B1'),(84,107,'B2')])]
    edges=[(34,88,57,90),(34,98,57,90),(34,98,65,106),(34,109,57,90),(34,119,65,106),(84,93,57,90),(84,93,65,106),(84,107,65,106)]
    for x,y,xx,yy in edges:p.line(x,y,xx,yy,c='lavmid',lw=.86)
    for x,y,title,people in group:
        p.text(x,y,title,7.6,'rank',True)
        for xx,yy,person in people:
            dot(p,xx,yy,3.05,'lake');p.optical(xx,yy,person,6.95,'wh')
    for xx,yy,project in [(57,90,'P'),(65,106,'Q')]:
        block(p,xx-3.5,yy-3.1,7,6.2,'mid');p.optical(xx,yy,project,8.2,'wh')
    p.text(21,82.4,'圆点为账号，方块为项目，连线为公开参与。',7.3,'deepgray')
    p.line(103,81,103,121,c='line3',lw=.5)
    p.text(108,86,'同一项目可以连接多个地区',9.4,'rank',True)
    p.paragraph(108,93,81,'A2 同时参与 P 和 Q。提交修改、讨论和评审把账号与项目连接起来，OpenRank 根据协作关系与历史积累计算分值。',8.65,4.2,'ink3','sans',4)
    p.paragraph(108,108.5,82,'地区分值取当地可定位账号在统计期内的最近月分值之和。即使人数相同，协作对象不同，地区分值也可能不同。',8.65,4.2,'ink3','sans',4)
    source(p,16,77.2,178,48,OPEN)
    label(p,16,134.2,2,'企业榜　先算仓库，再按项目归属相加','rank',11.3)
    block(p,16,138.2,178,47.2,'fog')
    p.text(20,144.2,'示意分值　·　假设三个仓库的本期分值已算出',7.55,'deepgray')
    p.text(20,151,'协作账号',7.65,'rank',True);p.text(49,151,'仓库累计分',7.65,'rank',True);p.text(83,151,'归属与企业分值',7.65,'rank',True)
    for (x,y,xx,yy) in [(24,158,49,157),(24,158,49,166),(35,164,49,157),(35,164,49,173),(24,173,49,166)]:
        p.line(x,y,xx,yy,c='lavmid',lw=.8)
    for xx,yy in [(24,158),(35,164),(24,173)]:dot(p,xx,yy,1.65,'mid')
    for j,(name,v) in enumerate([('P1',20),('P2',10),('P3',25)]):
        yy=157+8*j;block(p,49,yy-3.8,21,6.2,'lavish');p.text(51,yy+.7,name,7.9,'deepgray',True);p.text(68,yy+.7,v,8.3,'rank',True,anchor='east')
        p.line(70,yy-.3,81,159 if j<2 else 173,c='mid',lw=.8)
    for yy,name,score in [(159,'企业甲','20 + 10 = 30'),(173,'企业乙','25')]:
        p.text(83,yy,name,8.1,'deepgray',True);p.text(97,yy,score,8.85,'rank',True)
    p.line(122,144,122,180,c='line3',lw=.5)
    p.text(126,151,'贡献者可以来自企业之外',9.0,'rank',True)
    p.paragraph(126,159,63,'企业榜把归属该企业的仓库逐月累计。同一位开发者可以给多家企业的项目作贡献。',8.7,4.3,'ink3','sans',4)
    p.text(20,182,'读数时核对观测平台、统计时间和归属标签。未公开的工作或缺失的标签，会影响可见范围。',7.8,'deepgray')
    label(p,16,195.6,3,'模型榜　追踪后续版本沿用了谁的权重','lake',11.3)
    block(p,16,200,178,31,'mint3')
    for i,(image,head,name,why) in enumerate([('Qwen.png','全球第 3 · Qwen','Qwen2.5-7B','供后续开发的基础版'),('Qwen.png','全球第 6 · Qwen','Qwen2.5-7B-Instruct','训练后能按指令回答'),('unsloth.png','全球第 10 · Unsloth','Qwen2.5-7B-Instruct','直接沿用指令版权重')]):
        x=19+60*i;logo(p,image,x,202.7,6.3,6.3);p.text(x+8,207.4,head,7.95,'lake',True)
        p.text(x,216,name,8.5,'ink3',True);p.text(x,223.2,why,8.1,'deepgray')
        if i<2:arrow(p,x+45.5,214.8,x+55.5,214.8,'lake')
    p.text(19,228.8,'箭头从原版指向后续版本。名次取自 2026 年 6 月全球模型榜。',7,'lake')
    source(p,16,200,178,31,'https://huggingface.co/unsloth/Qwen2.5-7B-Instruct')
    p.paragraph(16,238,178,'ModelRank 沿模型卡声明的关系，把部分影响传回上游。复用方式、版本下载与点赞、上月积累都会影响分值。未声明的复用可能遗漏。',8.95,4.3,'ink3','serif',2)
    block(p,16,247.4,178,21,'fog')
    p.text(19,253,'下载相近时，谁有更多后续版本？',9.1,'ink3',True)
    p.text(19,259,'2026 年 2 月，37,108 个模型近 30 天下载 8—16 次。',7.8,'deepgray')
    p.text(19,264.7,'按 ModelRank 中位数分组，统计直接与间接衍生版本的均值。',7.4,'deepgray')
    for i,(h,v,colour) in enumerate([('高分组',8.77,'lake'),('低分组',.86,'mid')]):
        yy=255.0+7*i;p.text(121,yy,h,7.8,'deepgray');block(p,134,yy-2.6,35*v/8.77,2.6,colour);p.text(191,yy,f'{v:.2f} 个',8.45,colour,True,anchor='east')
    p.text(16,275,'方法来源　OpenDigger 全域 OpenRank、地区与企业归属计算、Hugging Face 模型卡、ModelRank 研究手稿第 4 节与表 9。',7.1,'deepgray',limit=178)
    return p
