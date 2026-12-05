"""Print and screen paths for the public OpenDigger project-label form."""
from reportlab.graphics.barcode import qrencoder
from rankings import block,source,arrow,MONTH
from typeset import colors
ISSUE='https://github.com/X-lab2017/open-digger/issues/new?template=submit_label_data.yml'
PINOT='https://github.com/X-lab2017/open-digger/blob/e33bb4e00acd03a4fa07dd1f7ca9d5d971944a8b/labeled_data/companies/linkedin/pinot.yml'
colors.update(qrblack='15171A')
def qr(p,x,y,side):
    code=qrencoder.QRCode(None,qrencoder.QRErrorCorrectLevel.M)
    code.addData(ISSUE);code.make();n=code.getModuleCount();u=side/(n+8)
    block(p,x,y,side,side,'wh')
    for i in range(n):
        j=0
        while j<n:
            if not code.isDark(i,j):j+=1;continue
            start=j
            while j<n and code.isDark(i,j):j+=1
            block(p,x+(4+start)*u,y+(4+i)*u,(j-start)*u+.012,u+.013,'qrblack')
    source(p,x,y,side,side,ISSUE)

def community(p):
    p.line(16,198.35,194,c='line3',lw=.42)
    p.text(16,202.4,'图 3-14　主期六仓同月高活跃账号交集与适配案例。资料为主期样本、verl 及昇腾 PyTorch 扩展文档。',7.55,'deepgray')
    pairs=[(1,'谁同时参与两个项目','vLLM 和 SGLang 有 21 个同月重叠账号。'),(2,'同一账号出现了几个月','PyTorch 的 369 个样本账号中，36 个出现了 9—12 个月。'),(3,'训练和生成如何配合','verl 文档列有训练工具 FSDP 和生成引擎 vLLM、SGLang。'),(4,'适配落实到具体版本','昇腾扩展记录了 PyTorch 2.9.0 与 CANN 8.5.0 的对应关系。')]
    for i,(number,title,reading) in enumerate(pairs):
        x=16+91.2*(i%2);y=210.4+13.9*(i//2)
        p.note_head(x,y,number,title,'rank',9.5)
        p.text(x,y+5.6,reading,7.7,'ink3',face='serif',limit=86.7)
    block(p,16,233.8,178,42.8,'mint3')
    p.text(18.6,240.7,'没有在榜单里找到自己的项目？',12.1,'lake',True)
    p.text(18.6,246.2,'项目标签由社区共同维护。可以申请新增项目、补录仓库，也可以纠正归属。',8.55,'ink3')
    for j,t in enumerate(['apache/pinot','apache/pinot-docs','apache/pinot-site']):
        yy=251.4+4.3*j;p.text(19,yy,t,7.35,'deepgray');p.line(45,yy-1,49.5,254.5,c='seagreen',lw=.65)
    arrow(p,49.5,254.5,53.6,254.5,'lake');p.text(55,255.5,'Apache Pinot',8.2,'lake',True)
    source(p,18,247.4,59.7,13.9,PINOT)
    p.line(77,249.6,77,263,c='line3',lw=.6)
    p.text(80,252,'在 GitHub 选择 Submit Label Data',8.65,'lake',True)
    p.text(80,257.0,'Label 填项目名，Type 填 Project。',7.8,'ink3')
    p.text(80,262.1,'Repos/Orgs/Users 逐行填写，如 - apache/pinot。',7.5,'ink3')
    p.text(18.6,267.5,'核对已有标签后提交，附官网或仓库迁移说明。标签补齐后，名次仍按当期 OpenRank 排定。',7.75,'deepgray')
    p.text(18.6,273.3,'github.com/X-lab2017/open-digger  →  Issues  →  New issue  →  Submit Label Data',7.4,'lake',True)
    source(p,18.5,269,143,6.7,ISSUE)
    qr(p,165.7,242.9,26.1)
    p.text(178.7,273.6,'扫码或点击填表',7.55,'lake',True,anchor='center')
