"""第一章第 5 页。带来源的独立案例，中文文字和矢量图可分别编辑。"""
from typeset import Page, C, load
from front import at
from chapter import NVIDIA

MATH_CARD='https://huggingface.co/Qwen/Qwen2.5-Math-7B/blob/b101308fe89651ea5ce025f25317fea6fc07e96e/README.md'
OPENMATH_CARD='https://huggingface.co/nvidia/OpenMath-Nemotron-7B/blob/ae96272a10a973161ce1e9940d10b920ced87da1/README.md'
HF='https://huggingface.co/blog/state-of-open-models-summer-2026'

def model_page():
    p=Page(29)
    p.shell('5')
    p.title('1.1　人工智能时代的开源协作','中国开放模型，进入全球再创造',
            '英伟达怎样用上中国团队的模型？有时，它把模型生成的解答整理成教材；有时，它直接从已有模型开始训练。两种做法各留下了不同的记录。')
    # The bar chart counts records attributed to three source models, exactly as in Table 2.
    p.rect(16,65,178,61,'bgl')
    p.badge(21.2,71.8,1,'blue')
    p.text(26,73.2,'用模型的回答，教另一个模型解题',12,'ink',True)
    p.text(190,73.0,'历史案例　2025.05',8.2,'muted',anchor='east')
    p.text(20,82.2,'英伟达公布的训练材料中，以下三种模型各生成了多少条样本？',9.15,'ink')
    for i,(name,num) in enumerate([('千问数学模型',19840970),('千问代码模型',8917167),('DeepSeek-R1',1212994)]):
        y=91.3+8.8*i
        p.text(20,y+1.3,name,9.4,'ink',True)
        p.rect(56.5,y-2.2,77*num/19840970,3.25,'blue' if i<2 else 'teal')
        p.text(162.8,y+1.3,f'{num:,}',9.65,'ink',True,anchor='east')
        p.text(166,y+1.3,'条',8.8,'muted')
    p.text(20,120.2,'一条样本是一条训练记录。同一道题可以有多份回答。',8.65,'muted')
    p.link(16,65,178,61,NVIDIA)
    p.rect(16,130,178,51,'mint')
    p.badge(21.2,136.7,2,'teal')
    p.text(26,138.2,'用已有的数学模型，训练出新版本',12,'ink',True)
    p.text(190,138,'模型说明页所列的来源',8.15,'muted',anchor='east')
    for i,(head,model,act,link) in enumerate([
        ('千问团队','Qwen2.5-7B','发布通用基础版',MATH_CARD),
        ('千问团队','Qwen2.5-Math-7B','继续训练，强化数学能力',MATH_CARD),
        ('英伟达','OpenMath-Nemotron-7B','在数学版上继续训练',OPENMATH_CARD)]):
        x=[19.5,79.0,138.5][i]
        p.rect(x,145.0,51.8,25.8,'white')
        p.text(x+2.2,152.0,head,9.15,'teal',True)
        p.text(x+2.2,159.0,act,9.0,'ink',True)
        p.text(x+2.2,166.3,model,8.25,'muted',limit=48.1)
        p.link(x,145,51.8,25.8,link)
        if i<2:p.text(x+55.8,159.8,'→',11,'teal',True,anchor='center')
    p.text(20,176.9,'箭头从原模型指向在它基础上训练出的版本。',8.65,'muted')
    p.rect(16,185,178,31,'lav')
    p.badge(21.2,191.7,3,'violet')
    p.text(26,193.2,'有多少个仓库发布了千问的衍生版本？',11.75,'ink',True)
    p.text(190,193.2,'期后快照　2026.08',8.3,'muted',anchor='east')
    p.text(20,207.1,'151,448',19.2,'violet',True)
    p.text(49.5,207.1,'个仓库',9.8,'ink',True)
    p.paragraph(73.5,201.7,115,'Hugging Face 汇总了基于千问继续开发的公开仓库，其中也包括把模型转换成另一种运行格式的版本。',9.15,5.0,'ink','sans',2)
    p.link(16,185,178,31,HF)
    p.text(16,221.8,'图 1-3　模型回答与模型版本的两种复用方式。来源为英伟达训练数据表 2、两份模型说明页及 Hugging Face 夏季报告。',7.85,'muted',limit=178)
    notes=load(C/'reading-notes.json')['29']
    for i,(x,y,w,co) in enumerate([(16,233,86.5,'blue'),(107.5,233,86.5,'teal'),(16,256.4,178,'violet')]):
        p.note_head(x,y,i+1,notes['heads'][i],co,10.4,limit=w-7.2)
        p.paragraph(x,y+6.3,w,notes['bodies'][i],9.55,4.65,'ink','serif',3 if i<2 else 2)
    p.sources([('英伟达训练数据表 2',NVIDIA),('千问数学版模型卡',MATH_CARD),('英伟达数学版模型卡',OPENMATH_CARD),('HF 夏季报告',HF),('5.2 网络与影响力（第 80 页）',at(80))])
    return p
