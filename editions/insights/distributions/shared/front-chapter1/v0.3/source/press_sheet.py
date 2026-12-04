"""Two A4 sheets of 1:1 output crops for a colour / grayscale press check."""
from pathlib import Path
import argparse
import tempfile
import fitz
from fontTools import subset
from fontTools.ttLib import TTFont

MM=72/25.4
DPI=300
ZONES=[
    ('年度变化　图中编号与正文解读','xii',14,[(18,65.8,192,74.5),(18,198.5,192,205.1)]),
    ('全书结构与阅读路径　章序与图标','xviii',20,[(18,81,192,101.8),(18,108,192,122.8)]),
    ('人工智能与开源协作　图题与节点','3',27,[(19,66,199,77.0),(19,89.4,199,119.0)]),
    ('模型复用　千问到英伟达的两个开发步骤','5',29,[(16,130.5,194,179.3)]),
    ('参与、贡献与影响力　开发者与仓库','10',34,[(11,85.5,191,95.2),(11,106.7,191,160.0)])]
def make(source,destination,font_path):
    def box(x0,y0,x1,y1):return fitz.Rect(x0*MM,y0*MM,x1*MM,y1*MM)
    def write(page,xy,text,sz):
        page.insert_text((xy[0]*MM,xy[1]*MM),text,fontname='ProofSC',fontfile=str(font_path),fontsize=sz,color=(.12,.19,.25))
    with fitz.open(source) as doc,fitz.open() as out:
        for is_gray in (False,True):
            pg=out.new_page(width=210*MM,height=297*MM)
            write(pg,(15,16),'关键图件原尺寸校样',17)
            write(pg,(155,15),'灰度校样' if is_gray else '彩色校样',11.5)
            write(pg,(15,23.2),'A4 · 100% 原尺寸　取自本次印刷分册，括号内为书内页码。',8.5)
            y=32.5
            for title,folio,num,clips in ZONES:
                write(pg,(15,y),title+'（'+folio+'）',9.3)
                y+=3.3
                for x0,y0,x1,y1 in clips:
                    p=doc[num-1]
                    pix=p.get_pixmap(dpi=DPI,clip=box(x0,y0,x1,y1),colorspace=fitz.csGRAY if is_gray else fitz.csRGB,
                                     alpha=False,annots=False)
                    left=15 if x0<100 else 15+(x0-19)
                    pg.insert_image(box(left,y,left+(x1-x0),y+(y1-y0)),stream=pix.tobytes('png'),keep_proportion=False)
                    y+=y1-y0+.9
                y+=5
            assert y<292,y
        out.set_metadata({'title':'关键图件原尺寸校样 · GOSD 2026 · v0.3','author':'全球开源发展报告编写组'})
        out.save(destination,garbage=4,deflate=True)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('source',type=Path);ap.add_argument('destination',type=Path);a=ap.parse_args()
    src=Path(__file__).resolve().parent
    with tempfile.TemporaryDirectory() as tmp:
        f=TTFont(src/'.build/fonts/NotoSansCJKsc-Regular.otf',recalcTimestamp=False)
        opt=subset.Options();opt.retain_gids=True;opt.layout_features=[]
        cutter=subset.Subsetter(options=opt);cutter.populate(text=Path(__file__).read_text()+''.join(chr(i) for i in range(32,127)))
        cutter.subset(f);font_path=Path(tmp)/'proof.otf';f.save(font_path);f.close()
        make(a.source,a.destination,font_path)
if __name__=='__main__':main()
