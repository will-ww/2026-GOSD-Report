"""Retouch the numbered keys and type in inherited vector figures without flattening them.

The overlay contains only live font subsets and vector paths. To survive later text
extraction, the previous letters and numbers are removed from their text operators.
Physical positions and page keys match the bilingual baseline's Chinese page plan.
"""
from pathlib import Path
from collections import defaultdict
import re
import fitz
from fontTools import subset
from fontTools.ttLib import TTFont
from optics import ink
from typeset import B, dump

MM=72/25.4
WHITE=(1,1,1)
NAVY=(.075,.145,.235)
BLUE=(.125,.357,.533)
TEAL=(.09,.42,.385)
VIOLET=(.39,.285,.48)
GOLD=(.48,.315,.10)
COLORS=[BLUE,TEAL,VIOLET,GOLD]
LIGHT_GRAY=(.95,.96,.97)
FONT_DIR=B/'fonts'

def rgb(hexadecimal):
    return tuple(int(hexadecimal[i:i+2],16)/255 for i in (0,2,4))

def contrast_light(color):
    def linear(x): return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
    return .2126*linear(color[0])+.7152*linear(color[1])+.0722*linear(color[2])>.28

def typeface(bold=True):
    return FONT_DIR/('NotoSansCJKsc-'+('Bold' if bold else 'Regular')+'.otf')

def prepare_overlay_fonts(page):
    # Limit the CID map to the glyphs that can occur on these overlays; the full
    # SC typefaces remain available for optical metrics and future source edits.
    letters=Path(__file__).read_text(encoding='utf-8')+page.get_text()+''.join(chr(i) for i in range(32,127))
    directory=B/'print-fonts'
    directory.mkdir(exist_ok=True)
    for bold in (True,False):
        target=directory/typeface(bold).name
        options=subset.Options()
        # CFF CID numbers are embedded in the source font. Preserve their positions for PDF viewers.
        options.retain_gids=True
        options.layout_features=[]
        options.recalc_timestamp=False
        job=subset.Subsetter(options=options)
        job.populate(text=letters)
        font=TTFont(str(typeface(bold)),recalcTimestamp=False)
        job.subset(font)
        font.save(target)
        font.close()

def rectmm(x0,y0,x1,y1):
    return fitz.Rect(x0*MM,y0*MM,x1*MM,y1*MM)

def mid(rect):
    return (rect.tl+rect.br)*.5

class Retouch:
    def __init__(self,page,canvas):
        self.page=page
        self.canvas=canvas
        self.texts=[sp for block in page.get_text('dict',flags=3)['blocks']
                    for line in block.get('lines',[]) for sp in line['spans'] if sp['text'].strip()]
        self.shapes=page.get_drawings()
        self.redactions=[]
        self.audit=[]
        self.active=False

    def remove(self,span):
        # The middle of each glyph rather than its global line box. Some source-font
        # ascenders overlap their neighbours in closely spaced rows of the index.
        x0,_,x1,_=span['bbox']
        y=span['origin'][1]-.31*span['size']
        self.redactions.append(fitz.Rect(x0+.15,y-.13,x1-.15,y+.13))

    def label(self,x,y,label,size=10,color=NAVY,bold=True):
        self.active=True
        self.canvas.insert_text((x*MM,y*MM),label,fontname='GSb' if bold else 'GSr',
                                fontfile=str(B/'print-fonts'/typeface(bold).name),fontsize=size,color=color)

    def centre(self,x,y,label,size,color,bold=True):
        left,bottom,right,top,_=ink(typeface(bold),label)
        self.label(x-(left+right)*size/(2*MM),y+(top+bottom)*size/(2*MM),label,size,color,bold)

    def card(self,x0,y0,x1,y1,fill):
        self.canvas.draw_rect(rectmm(x0,y0,x1,y1),color=None,fill=fill,width=0)
        self.active=True

    def badge(self,x,y,r,label,sz,tone,filled=True,square=False,role='编号',label_color=None):
        pt=fitz.Point(x*MM,y*MM)
        fill=tone if filled else WHITE
        path=self.canvas.new_shape()
        if square:path.draw_rect(rectmm(x-r,y-r,x+r,y+r))
        else:path.draw_circle(pt,r*MM)
        path.finish(color=None if filled else tone,fill=fill,width=0 if filled else .76)
        path.commit()
        color=label_color or ((NAVY if contrast_light(tone) else WHITE) if filled else tone)
        self.centre(x,y,label,sz,color)
        self.audit.append(dict(x=round(x,3),y=round(y,3),r=round(r,3),text=label,size=round(sz,2),
                               tone=[round(z,4) for z in tone],ink=[round(z,4) for z in color],
                               filled=filled,square=square,role=role))

    def exact(self,label):
        return [s for s in self.texts if s['text'].strip()==label]

    def actual_shape(self,span,square=False,minr=.65,maxr=16):
        # get_drawings includes older, covered artwork. The topmost matching filled
        # path is the published visible node; use its actual, transformed bounds.
        x=(span['bbox'][0]+span['bbox'][2])/2
        y=span['origin'][1]-span['size']*.34
        hits=[]
        for shape in self.shapes:
            r=shape['rect']
            if not shape['fill'] or r.width<=0 or not .92<r.height/r.width<1.08 or not minr<=r.width/MM/2<=maxr:continue
            if fitz.Point(x,y) not in r:continue
            k=[i[0] for i in shape['items']]
            if square:
                if not (k==['re'] or len(k) in (3,4) and all(z=='l' for z in k)):continue
            elif len(k) not in (3,4) or not all(z=='c' for z in k):continue
            hits.append(shape)
        return max(hits,key=lambda a:a['seqno']) if hits else None

    def current_background(self,x,y):
        point=fitz.Point(x*MM,y*MM)
        matching=[s for s in self.shapes if s['fill'] and point in s['rect'] and s['rect'].width>20*MM and s['rect'].height>5*MM]
        return matching[-1]['fill'] if matching else WHITE

    def recenter(self,span,*,override=None,filled=True,tone=None,square=False,role='编号',r_min=.65,r_max=16,foreground=None):
        s=self.actual_shape(span,square,r_min,r_max)
        if not s:raise RuntimeError(f"No visible node for {span['text']} on {self.page.number+1} at {span['origin']}")
        box=s['rect'];c=mid(box);cx=c.x/MM;cy=c.y/MM;r=box.width/(2*MM)
        self.remove(span)
        # A white cover over the old outline is required when a solid marker becomes an outline.
        if not filled:self.canvas.draw_circle(c,r*MM+.4,width=0,color=None,fill=WHITE)
        # Retain the source outline on semantic group nodes by covering its interior only.
        if role=='用途':r-=.07
        self.badge(cx,cy,r,override or span['text'].strip(),span['size'],tone or s['fill'],
                   filled,square,role,foreground)

    def clean(self):
        if self.redactions:
            for rect in self.redactions:self.page.add_redact_annot(rect,fill=False,cross_out=False)
            self.page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE,graphics=fitz.PDF_REDACT_LINE_ART_NONE,
                                       text=fitz.PDF_REDACT_TEXT_REMOVE)

def annual(t):
    for span in t.texts:
        if span['color']!=0xffffff or not re.fullmatch('[1-8]',span['text'].strip()):continue
        y=span['origin'][1]/MM
        # The small, embedded rank changes in panels 6 and 7 retain their chart colours and rank values.
        annotation=y>190
        major=span['size']>7
        tone=TEAL if major else None
        t.recenter(span,filled=not annotation,tone=tone,role='解读' if annotation else '图件' if major else '名次')

def annual_guide(t):
    for span in t.texts:
        key=span['text'].strip()
        if key in ['A','B','C','D'] and span['color']==0xffffff:
            t.recenter(span,override=str('ABCD'.index(key)+1),filled=False,role='阅读步骤')
        elif re.fullmatch('[1-4]',key) and span['color']==0xffffff:
            t.recenter(span,filled=span['origin'][1]/MM<200,role='版例图件' if span['origin'][1]/MM<200 else '版例解读')

def evidence_snapshot(t):
    for i,k in enumerate('ABC'):
        for s in t.exact(k):
            t.remove(s)
            t.badge(19.6,106.6+50*i,2.48,str(i+1),8.6,[BLUE,TEAL,GOLD][i],role='图件')

def architecture(t):
    labels=['第一章','第二章','第三章','第四章','第五章','第六章']
    titles=['从开放协作到公共价值','生态地图','影响力排行榜','技术全景','模型生态','关键洞察、前瞻与战略建议']
    # The thematic names used in this existing figure are preserved verbatim.
    positions=[(22,87.44),(33,115.05),(122,115.05),(33,188.05),(122,188.05),(22,261.30)]
    windows=[(21,82,151,89.3),(32,109.5,102,123.4),(121,109.5,191,123.4),
             (32,182.5,102,196.4),(121,182.5,191,196.4),(21,256,158,263.7)]
    for i,((x,y),w) in enumerate(zip(positions,windows)):
        zone=rectmm(*w)
        for sp in t.texts:
            if fitz.Point(*sp['origin']) in zone:
                if i==4 and abs(sp['origin'][1]/MM-y)<1.5:titles[i]=sp['text'].strip()
                t.remove(sp)
        bg=t.current_background(x+2,y+1)
        t.card(*w,bg)
        t.label(x,y,labels[i],10.9,NAVY)
        t.label(x+14.25,y,titles[i],10.9,NAVY)
        if i in (1,2,3,4):
            details=['GOSO　13—34','GOSR　35—57','GOSL　59—73','GOSM　75—87']
            t.label(x,y+6.1,details[i-1],8.4,rgb('485D72'),False)
    t.audit.append({'chapter_labels':labels,'font_size':10.9})

def ai_workflow(t):
    # Mark the two independent platform series and the mechanism separately; 1/2/3 now
    # point directly to the three interpretations below the figure.
    rows=[('A 平台观察：工作方式改变',24.2,73.8,101.3,'智能体先起草了多少修改请求？',1,BLUE),
          ('Copilot 月活用户使用智能体功能',24.2,146.8,103,'有多少 Copilot 用户使用智能体？',2,TEAL),
          ('B 协作机制：双向重塑',117.3,73.8,196,'从起草到采纳，谁来把关？',3,VIOLET)]
    for old,x,y,right,title,index,tone in rows:
        matches=t.exact(old)
        if len(matches)!=1:raise ValueError(old)
        t.remove(matches[0])
        bg=t.current_background(x+1,y+1)
        t.card(x-.6,y-4.4,right,y+1.55,bg)
        t.badge(x+1.8,y-1.1,2.48,str(index),8.65,tone,role='图件')
        t.label(x+6.0,y+.15,title,9.8,NAVY)
    for label in ['人工智能','开源协作']:
        sp=t.exact(label)[0];s=t.actual_shape(sp,minr=8,maxr=13);c=mid(s['rect'])/MM
        t.remove(sp)
        t.canvas.draw_circle(c*MM,9.1*MM,width=0,color=None,fill=s['fill'])
        t.centre(c.x,c.y,label,10.5,NAVY)
        t.audit.append({'node':label,'x':c.x,'y':c.y,'size':10.5})

def concept_graph(t,n):
    for sp in t.texts:
        label=sp['text'].strip();y=sp['origin'][1]/MM
        if not (63<y<186):continue
        if n==33 and label in ['核','诊','驱']:
            t.recenter(sp,role='用途',foreground=rgb('243B4C'))
        if n in (28,32,34,35) and sp['color']==0xffffff and re.fullmatch('[1-3]',label):
            t.recenter(sp,tone=COLORS[int(label)-1],role='图件')
        if n==34 and sp['color']==0xffffff and label in list('甲乙丙丁PQR'):
            t.recenter(sp,square=label in 'PQR',role='仓库' if label in 'PQR' else '开发者')
    if n==33:
        # The catalogue continues below the conceptual figures' regular lower bound.
        for sp in t.texts:
            if sp['origin'][1]/MM>=186 and sp['text'].strip() in ['核','诊','驱']:
                t.recenter(sp,role='用途',foreground=rgb('243B4C'))
    if n==35:
        # The third interpretation retraces a result to its evidence. Put the same
        # pointer alongside the existing figure source, outside the two action panels.
        old=next(sp for sp in t.texts if sp['text'].startswith('附录A：保存指标定义'))
        t.remove(old)
        t.badge(21.4,187.5,2.35,'3',8.3,VIOLET,role='图件')
        t.label(25.4,188.65,'循图注查附录 A：核对指标定义、时间窗口、对象归属与复核方法。',8.55,VIOLET)


def two_lines(t,first,second,x,y,color,sz,step):
    for txt in [first,second]:
        for sp in t.exact(txt):t.remove(sp)
    t.centre(x,y-step/2,first,sz,color)
    t.centre(x,y+step/2,second,sz,color)
    t.audit.append({'node':first+second,'x':x,'y':y,'size':sz,'line_spacing_mm':step})

def organization(t):
    s=t.exact('秘书处')[0];node=t.actual_shape(s,minr=7,maxr=10)
    c=mid(node['rect'])/MM
    t.remove(s);t.centre(c.x,c.y,'秘书处',10,WHITE)
    for a,b in [('智库与政策','研究组'),('数字公共品','推进组'),('标准与国际','合作组')]:
        node=t.actual_shape(t.exact(b)[0],minr=8,maxr=12);c=mid(node['rect'])/MM
        two_lines(t,a,b,c.x,c.y,NAVY,8.2,4.05)

def public_capacity(t):
    s=t.exact('公共能力')
    sp=next(sp for sp in s if 161<sp['origin'][1]/MM<178)
    node=t.actual_shape(sp,minr=12,maxr=16)
    c=mid(node['rect'])/MM
    two_lines(t,'可持续','公共能力',c.x,c.y,BLUE,12.8,6.3)

def apply_print_finish(book):
    prepare_overlay_fonts(book[19])
    overlay=fitz.open()
    selected=[]; audit={}
    for n in (5,12,14,15,20,21,27,28,30,32,33,34,35):
        page=book[n-1];canvas=overlay.new_page(width=page.rect.width,height=page.rect.height)
        job=Retouch(page,canvas)
        if n==5:organization(job)
        elif n==12:evidence_snapshot(job)
        elif n in (14,15):annual(job)
        elif n==20:architecture(job)
        elif n==21:annual_guide(job)
        elif n==27:ai_workflow(job)
        elif n==30:public_capacity(job)
        else:concept_graph(job,n)
        job.clean()
        audit[str(n)]=job.audit
        selected.append(n)
    for i,n in enumerate(selected):
        page=book[n-1]
        page.show_pdf_page(page.rect,overlay,i)
    overlay.close()
    dump(B/'print-marks.json',audit)
