"""Editable A4 Chinese typesetting primitives. Coordinates use millimetres, origin at the upper left."""
from pathlib import Path
from functools import lru_cache
import json,re,os,shutil,subprocess
from PIL import ImageFont
from optics import ink
from fontTools.ttLib import TTFont
R=Path(__file__).resolve().parent;A=R/'assets';C=R/'content';E=R/'evidence';B=R/'.build';N=R/'native'
for folder in [B,B/'fonts',N]:folder.mkdir(parents=True,exist_ok=True)
def load(p):return json.loads(p.read_text(encoding='utf-8'))
def dump(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def fonts():
 for name,face in [(a,b) for a in ['NotoSansCJK','NotoSerifCJK'] for b in ['Regular','Bold']]:
  out=B/'fonts'/(name+'sc-'+face+'.otf')
  if out.is_file():continue
  local=Path(os.environ.get('GOSD_FONT_DIR','/nonexistent'))/out.name
  if local.is_file():shutil.copyfile(local,out);continue
  t=TTFont(Path('/usr/share/fonts/opentype/noto')/(name+'-'+face+'.ttc'),fontNumber=2)
  # Noto shares a CFF name across its collection. Name the emitted SC program after its selected face.
  t['CFF '].cff.fontNames[0]=t['name'].getDebugName(6)
  t.save(out);t.close()
fonts()
colors={'ink':'182F47','blue':'205B88','cyan':'237C96','teal':'17776C','muted':'4B6575','light':'E7EDF1','paper':'F2F6F7','bgl':'EAF2F8','mint':'EAF4F1','violet':'725380','lav':'F2EEF6','gold':'906326','sand':'F8F1E4','white':'FFFFFF','dim':'617986','night':'101F3B','pale':'C7E2EB','rule':'CEDBDF','strong':'154766','black':'142B39'}
chapter_colors=['155FA8','087C99','007D78','267D4E','537D25','8E6500','AD4E22','B53863','943B9A','6146A5']
colors.update({f'trail{n}':v for n,v in enumerate(chapter_colors)})
def esc(s):return ''.join({'%':r'\%','&':r'\&','#':r'\#','_':r'\_','$':r'\$','{':r'\{','}':r'\}','~':r'\textasciitilde{}','^':r'\textasciicircum{}'}.get(c,c) for c in str(s))
@lru_cache(500)
def font(size,face,bold):
 fam='NotoSerifCJKsc' if face=='serif' else 'NotoSansCJKsc'
 return ImageFont.truetype(str(B/'fonts'/(fam+'-'+('Bold' if bold else 'Regular')+'.otf')),round(size*8))
@lru_cache(9000)
def width(s,sz=10,face='sans',bold=False):return font(sz,face,bold).getlength(str(s))/8*25.4/72
def wrap(s,w,sz,face='sans',bold=False):
 parts=re.findall(r"[0-9]+(?:,[0-9]{3})+(?:\.[0-9]+)?%?|[A-Za-z0-9]+(?:[./_%+–—-][A-Za-z0-9]+)*%?|\s+|.",s);lines=[];buf=''
 for u in parts:
  if buf and width(buf+u,sz,face,bold)>w*.983 and u not in '，。！？、）》」”％；：':
   lines.append(buf.rstrip());buf=u.lstrip()
  else:buf+=u
 if buf.strip():lines.append(buf.rstrip())
 return lines
def pos(x,y):return '([xshift='+f'{x:.3f}mm,yshift=-{y:.3f}mm'+']current page.north west)'
class Page:
 def __init__(self,n):self.n=n;self.ops=[];self.links=[];self.marks=[]
 def text(self,x,y,s,sz=10,c='ink',bold=False,face='sans',anchor='west',limit=None):
  s=str(s)
  if limit:
   orig=sz
   while width(s,sz,face,bold)>limit and sz>orig-1.7:sz-=.12
   if width(s,sz,face,bold)>limit+.3:raise ValueError((self.n,s,width(s,sz,face,bold),limit))
  an='base' if anchor=='center' else 'base '+anchor;fw=r'\bfseries' if bold else r'\mdseries';ff=r'\rmfamily' if face=='serif' else r'\sffamily'
  self.ops.append(r'\node[anchor='+an+r',inner sep=0pt,outer sep=0pt] at '+pos(x,y)+'{'+ff+fw+r'\fontsize{'+f'{sz:.2f}bp'+'}{'+f'{sz*1.31:.2f}bp'+r'}\selectfont\color{g'+c+'}'+esc(s)+'};')
 def optical(self,x,y,s,sz=9,c='ink',bold=True,face='sans'):
  family='NotoSerifCJKsc' if face=='serif' else 'NotoSansCJKsc'
  path=B/'fonts'/(family+'-'+('Bold' if bold else 'Regular')+'.otf')
  x0,y0,x1,y1,advance=ink(path,str(s))
  unit=sz*25.4/72
  self.text(x+(advance-x0-x1)*unit/2,y+(y0+y1)*unit/2,s,sz,c,bold,face,anchor='center')
 def badge(self,x,y,index,tone='blue',filled=True,r=2.55,sz=8.85):
  coords=pos(x,y)+' circle[radius='+f'{r:.3f}mm'+'];'
  if filled:self.ops.append(r'\fill[g'+tone+'] '+coords)
  else:self.ops.append(r'\draw[draw=g'+tone+r',fill=gwhite,line width=.73bp] '+coords)
  self.optical(x,y,str(index),sz,'white' if filled else tone)
  rgb=lambda name:[round(int(colors[name][i:i+2],16)/255,4) for i in (0,2,4)]
  self.marks.append(dict(x=round(x,3),y=round(y,3),r=r,text=str(index),size=sz,tone=rgb(tone),ink=rgb('white' if filled else tone),filled=filled,square=False,role='图件' if filled else '解读'))
 def note_head(self,x,y,number,title,tone='blue',size=10.65,limit=None):
  self.badge(x+2.55,y-1.36,number,tone,False)
  self.text(x+7.15,y,title,size,tone,True,limit=limit)
 def paragraph(self,x,y,w,s,sz=10,step=5.7,c='ink',face='serif',limit=None):
  ls=wrap(s,w,sz,face)
  if limit is not None and len(ls)>limit:raise ValueError(('lines',self.n,len(ls),limit,s))
  for i,line in enumerate(ls):self.text(x,y+i*step,line,sz,c,face=face)
  return y+(len(ls)-1)*step
 def rect(self,x,y,w,h,c):self.ops.append(r'\fill[g'+c+'] '+pos(x,y)+' rectangle '+pos(x+w,y+h)+';')
 def line(self,x,y,xx,yy=None,c='rule',lw=.5):
  self.ops.append(r'\draw[g'+c+',line width='+str(lw)+'bp] '+pos(x,y)+' -- '+pos(xx,y if yy is None else yy)+';')
 def image(self,x,y,w,h,path):
  self.ops.append(r'\node[anchor=north west,inner sep=0pt,outer sep=0pt] at '+pos(x,y)+r'{\includegraphics[width='+str(w)+'mm,height='+str(h)+'mm]{assets/'+path+'}};')
 def link(self,x,y,w,h,target):self.links.append({'rect':[x,y,x+w,y+h],'target':target})
 def stamp(self,label):self.text(192,286.5,label,10,'ink',face='serif',anchor='east')
 def shell(self,label,front=False):
  if front:
   self.text(16,12,'GOSD',10,'strong',True,'serif');self.text(32,12,'2026 全球开源发展报告  /  精要版',7.7,'muted')
  else:
   self.image(16,6.8,7,7,'osdgs-symbol-compact.pdf')
   self.text(25,12,'GOSD 2026　全球开源发展报告 · 精要版',7.7,'muted')
  self.text(194,12,'开源共创智能未来' if front else '第一章 · 共同目标与观察方法',7.7,'muted',anchor='east')
  self.line(16,15.7,194,c='rule',lw=.45)
  if front:
   for n,c in enumerate(['blue','teal','cyan','gold','violet']):self.line(165+n*6,15.7,170.1+n*6,c=c,lw=1.75)
  else:
   self.line(16,15.7,28,c='trail0',lw=1.9)
   for n in range(10):self.line(131.5+n*6.35,15.7,136.5+n*6.35,c=f'trail{n}',lw=1.1)
  if front:self.image(0,276,210,6.5,'front-wave.png');self.text(16,286.6,'OPEN SOURCE / A SHARED INTELLIGENT FUTURE',6.3,'muted');self.stamp(label)
  else:self.line(16,279,194,c='rule',lw=.4);self.text(16,287.2,'GOSD 2026  ·  全球开源发展报告',7.3,'muted');self.text(194,287.2,label,9.2,'blue',True,anchor='east')
 def title(self,tag,title,lead=None):
  self.text(16,26,tag,8.5,'teal',True)
  self.text(16,40,title,22,'ink',True,'serif',limit=178)
  if lead:self.paragraph(16,51.5,177,lead,10,5.5,'muted','sans',3)
 def label(self,x,y,s,tone='blue'):self.rect(x,y-3.5,1.05,4.0,tone);self.text(x+3.1,y,s,10.6,tone,True)
 def sources(self,items):
  self.line(16,269.7,194,c='rule',lw=.35);self.text(16,274.6,'参阅',7.4,'muted',True);x=25
  numbered=[]
  roman={9:'vii',10:'ix',11:'x',12:'xi',13:'xii',14:'xiii',15:'xiv',16:'xv',17:'xvi',18:'xvii',19:'xviii',20:'xix'}
  for title,target in items:
   label=''
   if target=='new:toc2':label='viii'
   if target.startswith('f:'):
    k=int(target[2:]);label=str(k-24) if k>=25 else roman.get(k,'')
   if label and not re.search(r'第\s*[0-9]+[A-Z]?\s*页',title):title=title+'（'+label+'）'
   numbered.append((title,target))
  sz=7.65
  while sum(width(t,sz,'sans',True)+4.1 for t,_ in numbered)>172 and sz>7.1:sz-=.1
  for title,target in numbered:
   w=width(title,sz,'sans',True)+1.1;self.text(x,274.6,title,sz,'blue',True);self.link(x,271.2,w,4.5,target);x+=w+3
  assert x<201,(self.n,x)
 def note(self,x,y,w,title,body,c='blue'):
  self.label(x,y,title,c);return self.paragraph(x,y+8.0,w,body,10.15,5.5,'ink','serif')
def compile_pages(pages):
 head=(R/'preamble.tex').read_text(encoding='utf-8').splitlines()
 head += [r'\definecolor{g'+c+'}{HTML}{'+v+'}' for c,v in colors.items()]
 head.append(r'\begin{document}')
 for i,page in enumerate(pages):
  if i:head.append(r'\newpage')
  (N/f'page-{page.n}.tex').write_text('\n'.join(page.ops)+'\n')
  head.extend([r'\null\begin{tikzpicture}[remember picture,overlay]',r'\input{native/page-'+str(page.n)+'}',r'\end{tikzpicture}'])
 dump(B/'native-marks.json',{str(p.n):p.marks for p in pages if p.marks})
 head.append(r'\end{document}');(R/'section.tex').write_text('\n'.join(head));dump(B/'page-links.json',{p.n:p.links for p in pages})
 for i in range(2):
  a=subprocess.run(['xelatex','-no-shell-escape','-halt-on-error','-interaction=nonstopmode','-output-directory=.build','section.tex'],cwd=R,capture_output=True)
  log=a.stdout.decode(errors='replace');(B/f'xelatex-{i+1}.log').write_text(log)
  if a.returncode:raise RuntimeError(log[-1500:])
 if 'Missing character:' in log or 'Overfull \\hbox' in log:raise ValueError('XeLaTeX reported a missing glyph or overfull line')
 return B/'section.pdf'
