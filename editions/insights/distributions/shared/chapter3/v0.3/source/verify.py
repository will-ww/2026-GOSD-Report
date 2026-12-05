"""Compare actual printed figures, frozen source tables, links, font embedding and optical centring."""
import argparse,csv,hashlib,json,re,unicodedata
from collections import Counter
from pathlib import Path
from check_revision import check
import fitz
import numpy as np
R=Path(__file__).resolve().parent;MM=72/25.4
def read(p):return json.loads((R/p).read_text())
def rows(p):return list(csv.DictReader((R/p).open(encoding='utf-8-sig')))
def flat(t):return ''.join(unicodedata.normalize('NFKC',t).split()).replace('‑','-').replace('‐','-')
def glyph_centres(page,mark):
    scale=300/72;x,y,r=[mark[k]*MM for k in ('x','y','r')]
    pix=page.get_pixmap(matrix=fitz.Matrix(scale,scale),clip=fitz.Rect(x-r-1,y-r-1,x+r+1,y+r+1),colorspace=fitz.csGRAY,alpha=False,annots=False)
    a=np.frombuffer(pix.samples,dtype=np.uint8).reshape(pix.height,pix.width);yy,xx=np.indices(a.shape)
    dx=xx+pix.x+.5-x*scale;dy=yy+pix.y+.5-y*scale
    inside=dx*dx+dy*dy<(.82*r*scale)**2;lo,hi=int(a[inside].min()),int(a[inside].max());assert hi-lo>40
    glyph=inside&((a>(lo+hi)/2) if mark['filled'] else (a<(lo+hi)/2))
    return [round(float(z[glyph].min()+z[glyph].max())/(2*scale*MM),3) for z in (dx,dy)]

def compare_panels():
    counts={}
    with fitz.open(R/'inputs/COSSI-v1.7-ch3.pdf') as base,fitz.open(R/'inputs/3.4-v0.3.pdf') as pilot:
        for n in range(37,57):
            if n in (44,45,46,47,48):continue
            pg=pilot[n-47] if 47<=n<=50 else base[n-35]
            spans=[s for b in pg.get_text('dict')['blocks'] for l in b.get('lines',[]) for s in l['spans'] if 51.7<s['origin'][1]/MM<198.25]
            kept=[s['text'] for s in spans if not (s['text'].strip() in ('1','2','3','4') and s['color']==16777215 and 7.9<s['size']<8.4)]
            with fitz.open(R/'assets'/f'panel-{n}.pdf') as art:
                actual=flat(art[0].get_text());expect=flat(''.join(kept))
                assert Counter(expect)==Counter(actual),(n,Counter(expect)-Counter(actual),Counter(actual)-Counter(expect))
            counts[n]=len(expect)
    return counts

def verify(file):
    all_records=rows('evidence/data-inventory.csv')
    external_reviews=[v for v in all_records if v['本包路径'].startswith('inputs/review-v02/') and not (R/v['本包路径']).exists()]
    recs=[v for v in all_records if v not in external_reviews]
    for v in recs:assert hashlib.sha256((R/v['本包路径']).read_bytes()).hexdigest()==v['SHA-256']
    regional=rows('data/10/country_seats.csv');assert len(regional)==32 and sum(int(r['entries_in_top100']) for r in regional)==100
    assert [a['province_zh'] for a in rows('data/10/global_divisions.csv')[:3]]==['加利福尼亚州','英格兰','纽约州']
    companies=read('data/11/company-top100-mainperiod.json');assert len(companies)==100 and [a['company_zh'] for a in companies[:3]]==['微软','华为','谷歌'] and len({a['country_zh'] for a in companies})==15
    foundation=rows('data/12/F_Ranking_Top20_v1.0.csv');assert len(foundation)==20 and len({a['机构所在地'] for a in foundation})==6
    projects=read('data/13/global100.json');assert len(projects)==100
    aaif=rows('data/12/AAIF_10_Projects_2026-11-25.csv');assert len(aaif)==10 and sum(a['加入AAIF']<='2026-06-30' for a in aaif)==4
    c=read('data/13/openshare-china-project-202611.json')['data'];g=read('data/13/openshare-global-project-202611.json')['data'];m=rows('data/13/2026-11中国项目月榜前十.csv')
    assert len(m)==10 and [v['中文名称'] for v in m[4:6]]==['开源九问','openUBMC']
    for a,china in zip(m,c):
        glob=g[int(a['全球月榜名次'])-1]
        assert china['id']==a['项目标签']==glob['id'] and int(china['rank'])==int(a['中国月榜名次'])
        assert float(china['openrank'])==float(a['当月OpenRank']) and int(china['participants'])==int(a['参与者'])
    newrepos=rows('data/14/新仓库前30.csv');newprojs=rows('data/14/新项目前30.csv')
    assert len(newrepos)==len(newprojs)==30 and Counter(a['平台'] for a in newrepos)=={'GitHub':10,'AtomGit':20}
    classes=rows('data/14/两榜统一用途分类.csv');assert all(sum(int(z[c]) for z in classes)==30 for c in ('新仓库前30席位','新项目前30席位'))
    assert [(int(z['新仓库前30席位']),int(z['新项目前30席位'])) for z in classes[:2]]==[(18,4),(4,25)]
    cann=read('data/14/case-data.json');assert [cann[k] for k in ['source_repo_count','project_rank_table_accounts','audit_accounts','multi_repo_accounts','at_least_three_months_accounts']]==[68,5460,5282,1868,1869]
    mods=rows('data/15/rankings_1000.csv');assert len(mods)==1000 and [int(m['global_rank']) for m in mods]==list(range(1,1001))
    assert [mods[i-1]['model_id'] for i in [3,6,10]]==['Qwen/Qwen2.5-7B','Qwen/Qwen2.5-7B-Instruct','unsloth/Qwen2.5-7B-Instruct']
    loc={a['publisher'].lower():a['country'] for a in read('data/15/publisher-geography.json')}
    found=Counter(loc.get(a['publisher'].lower(),'未识别') for a in mods[:100])
    assert len(found)==9 and (found['美国'],found['中国'],found['未识别'])==(50,37,6)
    assert mods[593]['model_id']=='cross-encoder/ms-marco-MiniLM-L12-v2' and mods[593]['task_rank']=='1'
    st=[a for a in mods if a['tag']=='text-generation'];by=[a for a in st if a['size_code']];assert [len(st),len(by)]==[462,313]
    assert len({a['size_code'] for a in by})==6 and sum(a['publisher']=='Qwen' and a['size_rank']=='1' for a in by)==5
    art=compare_panels();marks=read('.build/native-marks.json');offset=[];fonts=set();internal=[];external=[]
    with fitz.open(file) as pdf:
        assert len(pdf)==23 and [p.get_label() for p in pdf]==[str(n) for n in range(35,58)]
        assert len(pdf.get_toc())==23
        for n,p in enumerate(pdf,35):
            assert abs(p.rect.width/MM-210)<.03 and abs(p.rect.height/MM-297)<.03
            tx=flat(p.get_text());assert f'{n}' in tx
            assert '\ufffd' not in tx and '.notdef' not in tx
            for ft in p.get_fonts(full=True):
                xref=ft[0]
                if xref not in fonts:
                    _,_,_,blob=pdf.extract_font(xref);assert blob,(n,ft);fonts.add(xref)
            for link in p.get_links():
                if link['kind']==fitz.LINK_GOTO:
                    assert 0<=link['page']<len(pdf);internal.append((n,link['page']+35))
                elif link['kind']==fitz.LINK_URI:assert link['uri'].startswith('https://');external.append(link['uri'])
                else:raise AssertionError(link)
            for mark in marks.get(str(n),[]):offset.append(glyph_centres(p,mark))
            if 37<=n<=56:assert f'图3-{n-36}' in tx,(n,'图号')
            if n==44:
                for a in foundation:assert f"{float(a['OpenRank']):,.2f}" in tx and f"{int(a['项目活跃开发者_人']):,}" in tx
            if n==45:assert all(t in tx for t in ['OpenSSF','Hyperledger','73.5%','10.8%','1,339','13'])
            if n==46:
                for a in aaif:assert flat(a['图中简称']) in tx and a['加入AAIF'].replace('-','.') in tx and f"{int(a['贡献者_人']):,}" in tx
            if n==53:assert all(a in tx for a in ['14,719.47','5,460','5,282','1,868','1,869'])
            if n in (43,55):
                ds=p.get_drawings(); countries=[x for x in ds if x['fill'] and len(x['items'])==229];assert len(countries)==1
                mainland=countries[0];b=mainland['rect']
                islands=[x for x in ds if x['fill'] and (len(x['items']),round((x['rect'].x0-b.x0)/b.width,2)) in [(9,.57),(8,.76)]]
                assert len(islands)==2 and all(x['fill']==mainland['fill'] for x in islands),(n,len(islands))
        revision_check=check(pdf)
        must={37,40,44,47,51,54}
        assert all(must.issubset({dest for left,dest in internal if left==src}) for src in (35,36,57))
    maxima=[max(abs(a[i]) for a in offset) for i in (0,1)];assert max(maxima)<=.15,maxima
    return {'修订专项':revision_check,'页数':23,'书页':[35,57],'版式':'A4','逐页书签':23,'内部链接':len(internal),'外部来源链接':len(external),'嵌入字体子集':len(fonts),'与底稿逐字核对的矢量主图':len(art),'图中非空字符逐字计数':art,'重绘基金会图表页':[44,45,46],'全部圈号_300dpi灰度检查':len(offset),'圈内字形中心最大绝对偏差毫米_横纵':maxima,'国家轮廓中国内地台湾海南同色复核页':[43,55],'历史评审附图在外部单独归档':len(external_reviews),'数据索引通过指纹核对':len(recs),'核对的十一月中国项目月榜条数':len(m),'AAIF目录及主期加入数':[len(aaif),4],'主期新仓库和新项目席位':[len(newrepos),len(newprojs)],'六月千强中_文本生成_可核参数':[len(st),len(by)]}
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('pdf',type=Path);a.add_argument('--out',type=Path);args=a.parse_args()
    result=verify(args.pdf);s=json.dumps(result,indent=2,ensure_ascii=False)+'\n'
    if args.out:args.out.write_text(s)
    print(s)
