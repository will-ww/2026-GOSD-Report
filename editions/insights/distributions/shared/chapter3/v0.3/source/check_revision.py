"""Validate the fixed November plates and the participation form against the actual print output."""
import csv,json,ctypes,ctypes.util
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
import fitz
from PIL import Image
R=Path(__file__).resolve().parent
MM=72/25.4
A=R/'data/annual-2026-1201'
FORM='https://github.com/X-lab2017/open-digger/issues/new?template=submit_label_data.yml'
def rows(path):
    with path.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def normalized(string):
    import unicodedata
    return ''.join(unicodedata.normalize('NFKC',string).split()).replace('‐','-').replace('‑','-')
def rect(x,y,w,h):return fitz.Rect(x*MM,y*MM,(x+w)*MM,(y+h)*MM)
def decode_qr(im):
    lib=ctypes.CDLL(ctypes.util.find_library('zbar') or 'libzbar.so.0')
    ptr=ctypes.c_void_p;integer=ctypes.c_int;ulong=ctypes.c_ulong
    for name,out,types in [('zbar_image_scanner_create',ptr,[]),('zbar_image_create',ptr,[]),('zbar_image_set_format',None,[ptr,ulong]),('zbar_image_set_size',None,[ptr,ctypes.c_uint,ctypes.c_uint]),('zbar_image_set_data',None,[ptr,ptr,ulong,ptr]),('zbar_scan_image',integer,[ptr,ptr]),('zbar_image_first_symbol',ptr,[ptr]),('zbar_symbol_get_data',ctypes.c_char_p,[ptr]),('zbar_image_destroy',None,[ptr]),('zbar_image_scanner_destroy',None,[ptr])]:
        call=getattr(lib,name);call.argtypes=types;call.restype=out
    gray=im.convert('L');data=ctypes.create_string_buffer(gray.tobytes());scanner=lib.zbar_image_scanner_create();image=lib.zbar_image_create()
    try:
        lib.zbar_image_set_format(image,int.from_bytes(b'Y800','little'));lib.zbar_image_set_size(image,*gray.size)
        lib.zbar_image_set_data(image,ctypes.cast(data,ptr),len(gray.tobytes()),None)
        if lib.zbar_scan_image(scanner,image)<1:return ''
        return lib.zbar_symbol_get_data(lib.zbar_image_first_symbol(image)).decode()
    finally:
        lib.zbar_image_destroy(image);lib.zbar_image_scanner_destroy(scanner)

def check(pdf):
    global_rows=rows(A/'global-top100.csv');cn=rows(A/'china-top100.csv');cards=rows(A/'china-top20-in-global.csv')
    snap=json.loads((A/'summary.json').read_text());mat=rows(A/'global-seat-matrix.csv')
    cg=json.loads((A/'raw/global.json').read_text())['data'];cc=json.loads((A/'raw/china.json').read_text())['data']
    g_by_id={z['id']:z for z in cg}
    assert [len(cg),len(cc)]==[300,287] and len(cards)==20
    for prepared,original in [(global_rows,cg[:100]),(cn,cc[:100])]:
        assert len(prepared)==len(original)==100
        for r,s in zip(prepared,original):
            assert (r['id'],int(r['rank']),r['project'],Decimal(r['openrank']),int(r['participants']))==(s['id'],s['rank'],s['name_zh'],Decimal(str(s['openrank'])),s['participants'])
    common=set(z['id'] for z in cg[:100])&set(z['id'] for z in cc[:100])
    assert len(common)==10 and common=={z['id'] for z in cards[:10]}
    assert [int(z['global_rank']) for z in cards]==[1,2,4,6,29,30,36,43,67,87,101,118,133,135,143,147,149,152,154,155]
    for z in cards:assert int(z['global_rank'])==g_by_id[z['id']]['rank']
    assert [(z['project'],z['rank'],z['global_rank'],z['openrank'],z['participants']) for z in cards[4:6]]==[('openUBMC','5','29','5507.52','696'),('开源九问','6','30','5490.41','1680')]
    assert Decimal(cards[4]['openrank'])-Decimal(cards[5]['openrank'])==Decimal('17.11')
    def total(parts):return sum(Decimal(str(z['openrank'])) for z in parts)
    def pct(group,base):return str((100*total(group)/total(base)).quantize(Decimal('.1'),rounding=ROUND_HALF_UP))
    assert [pct(a,cg[:100]) for a in (cg[:10],cg[10:30],cg[30:100])]==snap['global_tier_display']==['39.1','25.5','35.3']
    assert pct(cc[:10],cc[:100])==snap['china_top10_percentage']=='76.8'
    for row in mat:
        group=row['org_country_group']
        assert [sum(v['org_country_group']==group for v in arr) for arr in (global_rows[:10],global_rows[10:30],global_rows[30:],global_rows)]==[int(row[k]) for k in ('ranks_1_10','ranks_11_30','ranks_31_100','total')]
    assert tuple(int(z['total']) for z in mat)==(62,10,4,3,9,12)
    orgs=Counter(z['organization'] for z in cn);assert len(orgs)==40 and '' not in orgs
    groups=[[v for v in orgs.values() if v==1],[v for v in orgs.values() if 2<=v<=4],[v for v in orgs.values() if v>=5]]
    assert [[len(a),sum(a)] for a in groups]==snap['organization_groups']==[[31,31],[4,9],[5,60]]
    p36,p47,p48,p49,p50,p57=[pdf[n-35] for n in (36,47,48,49,50,57)]
    for j,row in enumerate(global_rows[:20]):
        x=16+90*(j//10);y=153.2+8.72*(j%10)
        tx=normalized(p47.get_textbox(rect(x-.07,y-.35,88.14,8.99)))
        assert all(normalized(v) in tx for v in (row['project'],f"{Decimal(row['score_display']):,.1f}",f"{int(row['participants']):,}",row['purpose'])),(j,tx,row)
    for j,row in enumerate(cn):
        x=16+44.82*(j//25);y=117.1+5.08*(j%25)
        tx=normalized(p48.get_textbox(rect(x-.05,y-1.27,43.55,5.98)))
        assert normalized(row['project']) in tx and f"{Decimal(row['score_display']):,.1f}" in tx,(j,tx,row)
    links48={l.get('uri'):l['from'] for l in p48.get_links()}
    pictures=[fitz.Rect(i['bbox']) for i in p48.get_image_info()]
    for j,z in enumerate(cards):
        x=16+17.87*(j%10);y=68.35+13.35*(j//10)
        box=rect(x-.1,y-.1,17.52,12.75);st=normalized(p48.get_textbox(box))
        assert z['global_rank'] in st and normalized(z['project']) in st,(z['rank'],st)
        assert z['url'] in links48 and box.contains(links48[z['url']])
        assert sum(box.contains(b) for b in pictures)==1,(j,z['project'])
    printcolors={'美国':'DDD1EE','中国':'A6DCCB','荷兰':'AFD6F0','德国':'F2D59C','其他 8 国':'EAC4C0','未识别':'D8DDE1'}
    links47={l.get('uri'):l['from'] for l in p47.get_links()}
    for j,row in enumerate(global_rows):
        x=16+(j%10)*5.88;y=69.2+(j//10)*5.26
        pix=p47.get_pixmap(clip=rect(x+.58,y+.53,.43,.43),dpi=240);expected=bytes.fromhex(printcolors[row['org_country_group']])
        assert all(abs(a-b)<=4 for a,b in zip(pix.pixel(pix.width//2,pix.height//2),expected)),(j,expected)
        assert row['url'] in links47 and rect(x-.08,y-.08,5.64,4.94).contains(links47[row['url']])
    target_sets=[(p36,['20+10=30','8.77','0.86','37,108','最近月']), (p47,['39.1%','25.5%','35.3%','2026.12.0122:23','openUBMC','开源九问','HermesAgent','11,216','4,588']), (p48,['5,507.52','5,490.41','17.11','696','1,680','76.8%','Milvus','40家组织','2026.12.0122:23']), (p49,['11月中国月榜','开源九问第5','openUBMC第6']), (p50,['apache/pinot-docs','SubmitLabelData']), (p57,['Kubernetes','PostgreSQL','RISC-V','开源九问','Qwen','PyTorch','CRI','12.01年度快照','40家组织'])]
    for pg,claims in target_sets:
        txt=normalized(pg.get_text())
        for claim in claims:assert normalized(claim) in txt,(pg.get_label(),claim)
    for pg,key in [(p47,'Global'),(p48,'China')]:assert snap['urls'][key] in [l.get('uri') for l in pg.get_links()]
    for dpi in (150,300):
        pix=p50.get_pixmap(dpi=dpi,clip=rect(165,242,27.5,28),colorspace=fitz.csGRAY)
        assert decode_qr(Image.frombytes('L',(pix.width,pix.height),pix.samples))==FORM
    return {'数据更新时间':snap['as_of'],'全球与中国底表行数':[len(cg),len(cc)],'全球百强逐格核对名次链接与组织颜色':100,'全球前二十逐行用途分值账号':20,'中国百强逐行项目与分值':100,'中国前二十标识、同版全球名次和项目详情链接':len(cards),'两榜交集':len(common),'全球百强按组织归属计中国席位':snap['china_org_seats'],'二维码核查dpi':[150,300]}
