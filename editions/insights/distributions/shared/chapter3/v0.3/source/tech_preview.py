"""Miniature diagrams for the six technology landscapes. All positions are millimetres."""
from rankings import block,dot,arrow
from typeset import pos

def preview(p,index,x,y):
    def txt(dx,dy,st):p.text(x+dx,y+dy,st,7.25,'lake',True)
    def seg(a,b,c,d):p.line(x+a,y+b,x+c,y+d,c='seagreen',lw=.85)
    def point(a,b,r=1.05):dot(p,x+a,y+b,r,'lake')
    def tile(a,b,w,h):block(p,x+a,y+b,w,h,'wh')
    if index==0:
        tile(2.6,20.2,18,6.1);txt(4.0,24.6,'任务编排');point(22.5,23.1)
        for yy,name in [(20,'调用工具'),(26,'模型应答')]:
            seg(22.5,23.1,29,yy);point(29,yy,.75);txt(32,yy+.9,name)
    elif index==1:
        txt(2.7,24.25,'识别任务');seg(14.1,22.6,16.3,22.6);seg(16.3,18.7,16.3,26.6)
        for yy,word in [(18.7,'文字'),(22.6,'图像'),(26.6,'声音')]:
            seg(16.3,yy,20.3,yy);point(20.8,yy,.65);txt(23.3,yy+.9,word)
        txt(34.9,24.25,'匹配模型')
        arrow(p,x+30.8,y+22.6,x+34,y+22.6,'seagreen',.75)
    elif index==2:
        txt(2.7,23.15,'调度');point(12.5,22.2)
        seg(12.5,22.2,19.5,22.2);seg(19.5,19.5,19.5,25.5)
        for yy in (19.5,25.5):
            seg(19.5,yy,25,yy);tile(25,yy-1.35,3.35,2.7);point(26.7,yy,.57)
        txt(31.4,20.9,'计算节点 A');txt(31.4,26.5,'计算节点 B')
    elif index==3:
        txt(2.8,24.1,'写入');arrow(p,x+10.7,y+22.6,x+17.5,y+22.6,'seagreen',.8)
        for j in range(3):
            tile(19.1,18.7+j*2.7,11.8,2.0);seg(19.1,20.6+j*2.7,30.9,20.6+j*2.7)
        arrow(p,x+32.4,y+22.6,x+39,y+22.6,'seagreen',.8);txt(41.2,24.1,'检索')
    elif index==4:
        for j,(dx,name) in enumerate([(2.7,'规范'),(20.5,'实现'),(39,'工具')]):
            tile(dx,20,12.5,6.05);txt(dx+2.45,24.35,name)
            if j<2:arrow(p,x+dx+12.7,y+23,x+dx+17.2,y+23,'seagreen',.77)
    else:
        for yy,t in [(20.3,'训练库'),(26.1,'推理库')]:
            txt(2.85,yy+.9,t);seg(13.4,yy,20.3,23)
        tile(20.2,20.1,14,5.8);txt(22.35,24.2,'框架')
        arrow(p,x+34.8,y+22.9,x+40.6,y+22.9,'seagreen',.82);txt(42.1,24.2,'测试')
