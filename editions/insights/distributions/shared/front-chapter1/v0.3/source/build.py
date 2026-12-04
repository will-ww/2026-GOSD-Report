"""Assemble front matter and Chapter 1 and, when given the pinned inputs, a navigation copy of the whole book."""
import argparse,io,zipfile
import fitz
from typeset import R,E,load,compile_pages
from front import toc1,toc2,executive,action,at,f
from print_finish import apply_print_finish
from model_reuse import model_page
from chapter import hero,governance,pillars,closing
from patches import notes_page,inherited,masks,roman,mask_background
MM=72/25.4
OUTPUT=R/'output';OUTPUT.mkdir(exist_ok=True)
FOCUS='GOSD_2026_封面至第一章_清洁印刷版_v0.3.pdf'; FULL='GOSD_2026_COSSI_Print_Companion_v0.3.pdf'
PILOT_KEYS=[f(k) for k in [71,72,73,74,85,86,87]]+['pilot:63A',f(88)]
CHANGES={9:toc1,'toc2':toc2,10:executive,12:action,26:hero,29:model_page,30:governance,31:pillars,36:closing}
def newseq():
 out=[]
 for n in range(1,145):
  if n==24:continue
  out.append(f(n))
  if n==9:out.append('new:toc2')
  if n==87:out.append('pilot:63A')
 return out
BOOK=newseq();EXCERPT=BOOK[:36]
def label(key):
 if key=='new:toc2':return 'viii'
 if key=='pilot:63A':return '63A'
 n=int(key[2:])
 if n in (1,2,143,144):return {1:'Cover',2:'Inside cover',143:'Inside back cover',144:'Back cover'}[n]
 if n<=8:return ['i','ii','iii','iv','v','vi'][n-3]
 if n<=23:return roman[n]
 return str(n-24)
def collect(doc):
 rows={}
 for i,p in enumerate(doc):
  data=[]
  for l in p.get_links():
   kind=l['kind']
   if kind==fitz.LINK_GOTO:target=f(l['page']+1) if l.get('page',-1)>=0 else None
   elif kind==fitz.LINK_URI:target=l.get('uri')
   else:target=None
   if target:data.append({'rect':[v/MM for v in l['from']],'target':target})
  rows[str(i+1)]=data
 return rows
def default_links(k):
 if k==3:return [([18,200,190,258],f(9))]
 if k==11:return [([17,75,194,120],at(15)),([17,135,194,181],at(18)),([17,194,194,244],at(22))]
 if k==15:return [([16,65,192,95],at(7)),([16,99,191,247],at(9))]
 if k==21:return [([16,24,193,51],f(22))]
 if k==22:return [([16,24,193,51],f(23))]
 if k==23:return [([16,249,194,269],f(25))]
 return []
def compile_native():
 pages=[]
 for k,fn in CHANGES.items():
  p=fn()
  pages.append(p)
 for k in [27,28,32,34,35]:pages.append(notes_page(k))
 for k in [11,13,14,15,16,17,18,19,20,21,22,23,137,138,140]:pages.append(inherited(k))
 return pages,compile_pages(pages)
def make_attach():
 data=io.BytesIO()
 with zipfile.ZipFile(data,'w',zipfile.ZIP_DEFLATED) as z:
  for name in ['inputs.json','chart-data.json','annual-comparison.json','changes.json','section-refs.csv','revision-v02.json','revision-v03.json','5.2_千问与英伟达_固定模型卡.csv','monthly-update-provenance.json']:
   z.write(E/name,name)
  for nm in ['toc.json','goals.json','indicators.json','reading-notes.json']:
   z.write(R/'content'/nm,'content/'+nm)
 return data.getvalue()
def full_toc():
 out=[]
 for level,title,page in load(E/'base-outline.json'):
  if page==24:continue
  if title=='目录':title='目录（上）　前置内容、第一至第三章'
  out.append((level,title,f(page)))
  if page==9:out.append((2,'目录（续）　第四至第六章、附录与致谢','new:toc2'))
  if page==25 and level==1:out.append((2,'本章导读 · AI 重塑开源，开源塑造 AI',f(26)))
  if page==32 and level==2:
   out.extend([(3,'29 项候选指标与观察问题',f(33)),(3,'参与、贡献与影响力',f(34)),(3,'从观察到行动',f(35)),(2,'章末回望与六张生态地图',f(36))])
  if page==87:out.append((3,'4.1 项目与功能类别的影响力排名（续）','pilot:63A'))
 return out
def external_or_local(pg,rec,targets):
 target=rec['target'];box=fitz.Rect([c*MM for c in rec['rect']])
 if target=='f:24':return
 if target.startswith(('f:','new:','pilot:')):
  if target in targets:link={'kind':fitz.LINK_GOTO,'page':targets[target],'to':fitz.Point(0,0)}
  else:link={'kind':fitz.LINK_GOTOR,'file':FULL,'page':BOOK.index(target),'to':fitz.Point(0,0)}
 elif target.startswith(('https://','http://','mailto:')):link={'kind':fitz.LINK_URI,'uri':target}
 else:return
 pg.insert_link({**link,'from':box})
def assemble(seq,base,orig_links,pilot,native,pages):
 out=fitz.open();lookup={p.n:(i,p) for i,p in enumerate(pages)};links=[]
 for key in seq:
  n='toc2' if key=='new:toc2' else '63A' if key=='pilot:63A' else int(key[2:]);ll=[]
  if n==2:
   out.new_page(width=base[0].rect.width,height=base[0].rect.height)
  elif key in PILOT_KEYS and pilot is not None:
   pi=PILOT_KEYS.index(key);out.insert_pdf(pilot,from_page=pi,to_page=pi,links=False,final=0)
   for l in pilot[pi].get_links():
    target=PILOT_KEYS[l['page']] if l['kind']==fitz.LINK_GOTO else l.get('uri')
    if target:ll.append({'rect':[c/MM for c in l['from']],'target':target})
  elif n in CHANGES:
   idx,pg=lookup[n];out.insert_pdf(native,from_page=idx,to_page=idx,links=False,final=0);ll+=pg.links
  else:
   out.insert_pdf(base,from_page=n-1,to_page=n-1,links=False,final=0);page=out[-1]
   if n in masks:
    for box in masks[n]:page.add_redact_annot(fitz.Rect([a*MM for a in box]),fill=mask_background(n,box),cross_out=False)
    page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE,graphics=fitz.PDF_REDACT_LINE_ART_NONE,text=fitz.PDF_REDACT_TEXT_REMOVE)
    ix,pg=lookup[n];page.show_pdf_page(page.rect,native,ix);ll+=pg.links
   for rec in orig_links.get(str(n),[]):
    if any(fitz.Rect(rec['rect']).intersects(fitz.Rect(mask)) for mask in masks.get(n,[])):continue
    ll.append(rec)
   for rect,tgt in default_links(n):ll.append({'rect':rect,'target':tgt})
  links.append(ll)
 apply_print_finish(out)
 targets={key:i for i,key in enumerate(seq)}
 for i,ll in enumerate(links):
  seen=set()
  for l in ll:
   k=(tuple(round(a,1) for a in l['rect']),l['target'])
   if k not in seen:external_or_local(out[i],l,targets);seen.add(k)
 out.set_toc([[level,title,targets[key]+1] for level,title,key in full_toc() if key in targets])
 out.set_page_labels([dict(startpage=i,prefix=label(k),style='',firstpagenum=1) for i,k in enumerate(seq)])
 full=len(seq)>36;filename=FULL if full else FOCUS
 out.set_metadata({'title':('2026 全球开源发展报告 · 全书合并本' if full else '2026 全球开源发展报告 · 封面至第一章')+' · 清洁印刷版 v0.3','author':'全球开源发展报告编写组','subject':'2026年12月4日。以 COSSI 中文 v1.7 及前置至第一章 v0.2 为底稿，吸收海报系列第 23 期的模型复用案例。','keywords':'GOSD, COSSI, OSDGs, OSDI, 开源, 公共价值, 第一章'})
 if not full:out.embfile_add('Evidence.zip',make_attach(),filename='Evidence.zip',desc='本轮来源、统计口径、目录和编辑记录')
 out.save(OUTPUT/filename,garbage=4,deflate=True);out.close()
 return filename
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base', required=True, type=type(R))
    parser.add_argument('--pilot', type=type(R))
    args = parser.parse_args()
    pages, native_path = compile_native()
    with fitz.open(native_path) as native, fitz.open(args.base) as base:
        links = collect(base)
        print(assemble(EXCERPT, base, links, None, native, pages), flush=True)
        if args.pilot:
            with fitz.open(args.pilot) as pilot:
                print(assemble(BOOK, base, links, pilot, native, pages), flush=True)


if __name__ == '__main__':
    main()
