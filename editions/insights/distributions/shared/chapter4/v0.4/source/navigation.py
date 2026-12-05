"""Print opener and two-chapter transition, using measured counts for every miniature."""
from atlas import SUB,Page,frame,image_fit,src,RADIUS,SIZE
from math import hypot
from typeset import pos,colors
colors.update({'panel':'F1F5F2','paleviolet':'F3F0F5','track':'D9E5E0','celadon':'71A797','chalk':'CBDAD6','lightplum':'B8A6C4','coral':'AD7054'})
SYMBOLS=['symbol-agent.pdf','symbol-model.pdf','symbol-cloud.pdf','symbol-database.pdf','symbol-risc.pdf','symbol-torch.pdf']
SHORT=['智能体','开源模型','云基础设施','数据库','RISC-V','PyTorch']
def symbol(p,i,x,y,size):
    image_fit(p,x,y,size,size,SYMBOLS[i-1])

def open_chapter(p):
    p.image(0,0,210,77,'chapter-header.pdf')
    p.text(16,87.6,'看清技术分工，理解共同维护',17.7,'pine',True,'serif')
    p.paragraph(16,97.,178,'从一项开发任务出发，按用途找到项目，再看谁提供技术、谁参与维护。六幅全景各有观察对象和统计单位。',10.25,5.2,'char','serif',2)
    p.text(16,111,'GOSL　六幅技术全景',10.9,'pine',True)
    p.text(194,111,'主统计期　2025.07.01—2026.06.30',8.1,'ash',anchor='east')
    questions=['应用与工具 90 仓，模型基础设施 67 仓。','六类任务，84 仓可核整模参数量。','137 仓有全年分值，93 仓可比较地域。','86 仓有全年分值，61 项实测指标可配对。','对照 188 条官方记录，追到 87 个专用仓。','生态收录 69 项，基金会正式托管 6 项。']
    for i,(name,abbr,first,last,icon,unit,scope) in SUB.items():
        y=115.3+(i-1)*21.0
        p.rect(16,y,178,19.5,'mist' if i%2 else 'stone');p.rect(16,y,1,19.5,'pine' if i!=6 else 'coral')
        symbol(p,i,19.1,y+2.8,13.6)
        p.text(36.5,y+8.0,'4.'+str(i)+'　'+name,11.5,'char',True,limit=63)
        p.text(36.5,y+15.6,abbr,9.0,'pine',True)
        p.line(99,y+3.3,99,y+16.2,'edge',.4)
        p.text(102.5,y+7.7,unit,10.45,'char',True)
        p.text(102.5,y+15.0,questions[i-1],8.05,'ash',limit=71.5)
        p.text(191,y+11.6,f'{first}—{last}',9.5,'pine',True,anchor='east')
        p.link(16,y,178,19.5,'p:'+str(first))
    p.line(16,246,194,c='edge')
    p.badge(18.6,252.7,1,'pine',True,RADIUS,SIZE)
    p.line(21.8,252.7,27.5,c='celadon',lw=.7)
    p.badge(30.6,252.7,1,'pine',False,RADIUS,SIZE)
    p.text(36.5,254.2,'图内实心号与图下空心号配对。点页首图号可查数据来源。',8.9,'char',True)
    p.paragraph(16,264.4,178,'OpenRank 衡量公开开发协作，ModelRank 追踪模型版本的复用关系。六月模型榜、7 月 1 日读取的近 30 日下载和 11 月地域快照，各在对应页标明时间。',8.8,4.65,'ash','serif',2)
    p.line(16,279.7,194,c='edge');p.text(16,287,'GOSD 2026　·　全球开源发展报告',7.3,'ash');p.text(194,287,p.n,9.1,'pine',True,anchor='east')

def arrow(p,x,y,xx,yy,tone='pine'):
    p.ops.append(r'\draw[->,draw=g'+tone+',line width=0.75bp] '+pos(x,y)+' -- '+pos(xx,yy)+';')
def dot(p,x,y,r,tone):
    p.ops.append(r'\fill[g'+tone+'] '+pos(x,y)+' circle[radius='+str(r)+'mm];')
def stack(p,x,y,w,items):
    scale=w/sum(v for v,c in items);offset=x
    for val,col in items:
        span=scale*val;p.rect(offset,y,max(.25,span-.17),3.15,col);offset+=span

def summary_tile(p,i,x,y):
    name,abbr,first,last,icon,unit,scope=SUB[i];w=58.0
    p.rect(x,y,w,33.0,'panel' if i%2 else 'mist')
    symbol(p,i,x+2.3,y+1.7,6.5)
    p.text(x+10.0,y+6.3,'4.'+str(i)+'　'+SHORT[i-1],9.1,'char',True)
    p.text(x+w-2.3,y+6.25,abbr,6.75,'pine',True,anchor='east')
    p.text(x+2.8,y+13.75,unit,10.25,'pine',True)
    if i==4:
        for j,(v,c) in enumerate([(93,'pine'),(86,'lagoon'),(61,'celadon')]):
            p.rect(x+3,y+17.2+1.7*j,51*v/93,1.2,c)
    else:
        groups={1:[(90,'pine'),(67,'celadon')],2:[(84,'pine'),(10,'chalk')],3:[(153,'celadon'),(36,'lagoon'),(36,'pine')],5:[(40,'pine'),(2,'warm'),(114,'celadon')],6:[(69,'celadon'),(6,'pine')]}
        stack(p,x+3,y+18.4,51.6,groups[i])
    labels=['应用工具 90　/　模型设施 67','参数规模　已核 84　/　待核 10','沙箱 153　/　孵化 36　/　毕业 36','目录 93　/　全年 86　/　配对 61','协会 40　/　上游 2　/　独立 114','生态收录 69　/　正式托管 6']
    p.text(x+2.8,y+29.1,labels[i-1],7.25,'ash',limit=w-5.5)
    p.link(x,y,w,33,'p:'+str(first))

def preview(p):
    sections=[('5.1','供给与贡献','主期 · 2025.07—2026.06','模型仓增长与数据供给','比较同一统计期内，全球新增了多少模型仓和数据集仓。'),
              ('5.2','网络与影响力','期后 · 2026.10.16','追到下一个版本','5,777 个样本版本声明了 5,111 条基础与衍生关系。连线示意复用方向。'),
              ('5.3','开源开放分级','期后 · 2026.09.14','区分许可与材料','在 870 个受评版本中，600 个许可达高等级，117 个同时具备高完整度材料。')]
    for j,(sec,title,date,cap,why) in enumerate(sections):
        x=15+j*61; y=201.7;w=58;col=['pine','lagoon','plum'][j]
        p.rect(x,y,w,65.5,'panel' if j!=2 else 'paleviolet');p.rect(x,y,w,.75,col)
        p.badge(x+4,y+5.9,j+1,col,True,RADIUS,SIZE)
        p.text(x+8.3,y+7.2,sec+'　'+title,9.55,'char',True,limit=47)
        p.text(x+2.6,y+12.8,date,7.05,'ash')
        if j==0:
            for a,(label,v) in enumerate([('模型仓',112.67),('数据集仓',52.04)]):
                yy=y+19+a*6.7;p.text(x+2.6,yy,label,7.35,'char');p.rect(x+16,yy-2.2,18.6*v/112.67,2.3,col if a==0 else 'celadon')
                p.text(x+55.6,yy,f'{v:.2f} 万',7.85,col,True,anchor='east')
            p.text(x+2.6,y+31.6,'Hugging Face 新增仓库数',7.0,'ash')
        elif j==1:
            for x1,y1,x2,y2 in [(8,22,25,18),(8,22,25,26),(25,18,45,23),(25,26,45,23)]:
                dx,dy=x2-x1,y2-y1
                fraction=1.95/hypot(dx,dy)
                arrow(p,x+x1+fraction*dx,y+y1+fraction*dy,x+x2-fraction*dx,y+y2-fraction*dy,'lagoon')
            for xx,yy,c in [(8,22,'pine'),(25,18,'lagoon'),(25,26,'lagoon'),(45,23,'plum')]:dot(p,x+xx,y+yy,1.6,c)
            p.text(x+2.6,y+31.6,'基础模型　→　后续版本',7.15,'ash')
        else:
            for a,(label,v) in enumerate([('受评',870),('高开放',600),('双高',117)]):
                yy=y+18.1+a*5.45;p.text(x+2.6,yy,label,7.15,'char')
                p.rect(x+14,yy-1.8,27*(v/870),1.85,['lightplum','plum','pine'][a])
                p.text(x+55.4,yy,str(v),7.8,col,True,anchor='east')
        p.line(x+2.7,y+34,x+55.3,c='edge',lw=.45)
        p.badge(x+4,y+39.6,j+1,col,False,RADIUS,SIZE)
        p.text(x+8.2,y+40.95,cap,8.6,col,True,limit=47.2)
        p.paragraph(x+2.6,y+47.5,52.6,why,8.7,4.55,'char','serif',4)
        url=src['ch5'][1]+'#ch05-s0'+str(j+1);p.link(x,y,w,65.5,url)

def closing(p):
    frame(p)
    p.text(15,21.8,'GOSL　/　第四章回望　·　第五章预告',8.65,'pine',True)
    p.text(195,21.8,'GOSL　→　GOSM',8.25,'plum',True,anchor='east')
    p.text(15,33.4,'从技术分工，走向模型复用',18.8,'char',True,'serif')
    p.paragraph(15,41.2,180,'全景图帮助我们找到完成任务的项目。顺着一项真实工作往下看，还可以追到谁发布了模型、谁接着训练，以及谁把新版本用起来。',9.95,4.9,'char','serif',2)
    p.text(15,54.4,'第四章　六幅技术全景',12.0,'pine',True,'serif')
    p.text(195,54.2,'条带按本节对象数绘制，数据库三条由上至下读',7.45,'ash',anchor='east')
    for i in range(1,7):
        summary_tile(p,i,15+61*((i-1)%3),58+35.0*((i-1)//3))
    p.rect(15,130.5,180,9.1,'inkgreen')
    p.text(18.5,136.8,'从「项目如何分工」',10,'white',True,'serif')
    p.text(105,136.8,'→',11.8,'white',anchor='center');p.text(191,136.8,'到「谁在接着开发」',10,'white',True,'serif',anchor='east')
    p.text(15,147.0,'同一个模型，沿三步找到项目与团队',11.3,'pine',True,'serif')
    stages=[('key-model.png','Qwen2.5-Math-7B','Qwen 发布数学基础模型','qmath'),('key-deepseek.png','R1-Distill-Qwen-7B','DeepSeek 用推理样本继续训练','ds'),('key-vllm.png','vLLM','加载新版本，响应应用请求','vllm')]
    for i,(logo,title,txt,ref) in enumerate(stages):
        x=15+63*i;p.rect(x,151,54,23.4,'mist' if i!=1 else 'lightgold')
        image_fit(p,x+2.5,153.5,8.1,8,logo);p.text(x+12,159.4,title,8.25,'char',True,limit=40.5)
        p.text(x+2.7,169.6,txt,7.75,'ash',limit=49)
        p.link(x,151,54,23.4,src[ref][1])
        if i<2:arrow(p,x+54.7,162.4,x+62.0,162.4,'pine')
    p.text(15,180.8,'前一条连线表示沿用已有权重继续训练，后一条表示用推理软件运行新模型。',8.15,'ash',limit=179)
    p.line(15,186.2,195,c='edge');p.text(15,195.2,'第五章　全球开源大模型发展洞察',12.0,'plum',True,'serif')
    preview(p)
    p.link(15,188.0,130,10.5,src['ch5'][1])
