"""Convert the frozen report and pilot artwork to PDF panels and register callout coordinates."""
from pathlib import Path
import json,hashlib,subprocess
import fitz
from PIL import Image
R=Path(__file__).resolve().parent
A=R/'assets'
B=R/'.build'
M=72/25.4
def prepare():
    B.mkdir(exist_ok=True)
    records=json.loads((R/'evidence/inputs.json').read_text())['报告']
    for rec in records:
        if hashlib.sha256((R/'inputs'/rec['输入']).read_bytes()).hexdigest()!=rec['SHA256']:raise ValueError(rec['输入'])
    for svg in A.glob('*.svg'):
        subprocess.run(['inkscape',str(svg),'--export-type=pdf','--export-filename='+str(svg.with_suffix('.pdf'))],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
    info={}
    with fitz.open(R/'inputs/COSSI-v1.7-ch3.pdf') as book,fitz.open(R/'inputs/3.4-v0.3.pdf') as pilot:
        for n in range(37,57):
            if n in (44,45,46,47,48):continue
            is_pilot=47<=n<=50
            src=pilot if is_pilot else book
            index=n-(47 if is_pilot else 35)
            with fitz.open() as part:
                part.insert_pdf(src,from_page=index,to_page=index,links=False)
                p=part[0]
                drawings=p.get_drawings()
                back=next(z['rect'] for z in drawings if z['fill'] and abs(z['rect'].width/M-180)<.45 and 51<z['rect'].y0/M<55 and z['rect'].height/M>135)
                box=fitz.Rect(back.x0-.12*M,51.7*M,back.x0+180.12*M,198.22*M)
                marks=[];disks=[]
                for item in drawings:
                    cr=item['rect']
                    fill=item['fill']
                    if not fill or not (4.16<cr.width/M<4.52 and abs(cr.width-cr.height)<.4 and box.contains(cr)):continue
                    center=fitz.Point((cr.x0+cr.x1)/2,(cr.y0+cr.y1)/2)
                    # Each native panel number is a small white numeral inside a coloured disk.
                    spans=[s for b in p.get_text('dict',clip=cr+(-2,-3,2,3))['blocks'] if 'lines'in b for ln in b['lines'] for s in ln['spans'] if s['color']==16777215 and 7.9<s['size']<8.4 and s['text'].strip() in ('1','2','3','4')]
                    if not spans:continue
                    sid=int(spans[0]['text']);marks.append(dict(id=sid,x=(center.x-box.x0)/M,y=(center.y-box.y0)/M))
                    disks.append(cr)
                    p.add_redact_annot(fitz.Rect(center.x-.20,center.y-.20,center.x+.20,center.y+.20),fill=False,cross_out=False)
                if sorted(m['id'] for m in marks)!=[1,2,3,4]:raise ValueError((n,marks))
                p.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE,graphics=fitz.PDF_REDACT_LINE_ART_NONE)
                for disk in disks:
                    p.draw_rect(disk+(-.4,-.4,.4,.4),color=None,fill=(1,1,1),overlay=True)
                p.clip_to_rect(box);p.set_cropbox(box);p.clean_contents()
                part.save(A/f'panel-{n}.pdf',garbage=4,deflate=True,no_new_id=True)
                info[str(n)]=dict(w=box.width/M,h=box.height/M,marks=marks)
    (B/'panels.json').write_text(json.dumps(info,ensure_ascii=False))
if __name__=='__main__':prepare()
