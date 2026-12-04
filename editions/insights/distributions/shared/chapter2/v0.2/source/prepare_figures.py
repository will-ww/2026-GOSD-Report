"""Extract the approved vector panels and register the centers of the printed markers."""
from pathlib import Path
from shutil import copyfile
import hashlib,json,subprocess
import fitz
from map_assets import generate

R=Path(__file__).resolve().parent
M=72/25.4
A=R/'assets'
DATA=R/'data'
def load(p):return json.loads(p.read_text(encoding='utf8'))
def points(rect):return fitz.Rect(*(v*M for v in rect))
def cut(doc,index,rect,filename,erasures=(),text_only=()):
    with fitz.open() as out:
        out.insert_pdf(doc,from_page=index,to_page=index,links=False)
        p=out[0]
        for box in erasures:
            p.add_redact_annot(box,fill=(1,1,1),cross_out=False)
        for box in text_only:
            p.add_redact_annot(box,fill=False,cross_out=False)
        if erasures or text_only:
            p.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE,graphics=fitz.PDF_REDACT_LINE_ART_NONE)
        box=points(rect)
        p.clip_to_rect(box);p.set_cropbox(box);p.clean_contents()
        out.save(A/filename,garbage=4,deflate=True)
def build():
    src=R/'inputs/COSSI_v1.7_ch2.pdf'
    if hashlib.sha256(src.read_bytes()).hexdigest()!=load(R/'evidence/input-manifest.json')['底稿']['分章提取SHA256']:
        raise ValueError('COSSI chapter input fingerprint changed')
    generate()
    for f in sorted(A.glob('*.svg')):
        subprocess.run(['inkscape',str(f),'--export-type=pdf','--export-filename='+str(f.with_suffix('.pdf'))],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
    out={}
    with fitz.open(src) as doc:
        for n in range(15,34):
            if n in (21,24):continue
            x=19 if n%2 else 11
            box=(x-.15,51.7,x+180.15,198.35)
            p=doc[n-13]; drawings=p.get_drawings()
            circles=[d['rect'] for d in drawings if d['fill'] and 4.1<d['rect'].width/M<4.5 and abs(d['rect'].width-d['rect'].height)<.4]
            marks=[];erasures=[]
            for block in p.get_text('dict')['blocks']:
                if block['type']:continue
                for line in block['lines']:
                    for s in line['spans']:
                        if not (s['text'] in ('1','2','3','4') and 8.1<s['size']<8.2 and s['color']==16777215 and 'Bold' in s['font']):continue
                        bb=fitz.Rect(s['bbox']);p0=fitz.Point((bb.x0+bb.x1)/2,(bb.y0+bb.y1)/2)
                        circle=next((c for c in circles if p0 in c),None)
                        if circle is None:continue
                        cx=(circle.x0+circle.x1)/2/M;cy=(circle.y0+circle.y1)/2/M
                        if not box[1]<cy<box[3]:continue
                        marks.append({'id':int(s['text']),'x':cx-box[0],'y':cy-box[1]})
                        # Erase just the old figure and digit, retaining the adjacent heading text.
                        erasures.append(fitz.Rect(circle.x0-.3,circle.y0-.3,circle.x1+.3,circle.y1+.3))
            assert len(marks)==len(load(DATA/'prose.json')[str(n)]['notes']), (n,marks)
            text_only=[]
            if n==27:
                for block in p.get_text('dict')['blocks']:
                    for line in block.get('lines',[]):
                        for span in line['spans']:
                            x0,baseline=span['origin']
                            if 101*M<x0<111*M and 90*M<baseline<102*M and span['text'] in ('中国','模型6,017','数据 1,338'):
                                x0,_,x1,_=span['bbox']
                                text_only.append(fitz.Rect(x0,baseline-4.1,x1,baseline-3.5))
                assert len(text_only)==3
            cut(doc,n-13,box,f'board-{n}.pdf',erasures,text_only)
            out[str(n)]=dict(w=box[2]-box[0],h=box[3]-box[1],marks=marks)

    (R/'.build').mkdir(exist_ok=True)
    (R/'.build/board-index.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
if __name__=='__main__':build()
