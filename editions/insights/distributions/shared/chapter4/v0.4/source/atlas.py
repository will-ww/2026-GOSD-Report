"""Chinese A4 body and source metadata for six technology landscapes."""
import csv
from pathlib import Path
from typeset import Page, R, A, B, pos, width, wrap, load, colors
from PIL import Image
import fitz
from pairing import (READINGS, TONES, RADIUS, SIZE, LEFT, RIGHT, WIDTH, FIG_TOP, BODY, LEADING, layout, note_layout, native_xy)

colors.update({'pine':'175D54','pine2':'2C7461','char':'213B3D','ash':'4A625F','edge':'C8D9D2','mist':'EDF4F0','mist2':'E2EEE8','lagoon':'23667B','slate':'335568','warm':'825D29','lightgold':'F7F1E4','stone':'F2F5F3','plum':'6A527F','inkgreen':'123F37'})
with (R/'editorial/全景简称.csv').open(encoding='utf-8', newline='') as stream:
 SUB={i:(row['名称'],row['简称'],int(row['起页']),int(row['止页']),row['代表图形'],row['规模'],row['统计范围']) for i,row in enumerate(csv.DictReader(stream),1)}
src={
 'ch5':('第五章阅读入口','https://www.x-lab.info/2026-Global-Open-Source-Development-Report/2026/zh/chapters/05/'),
 'agent':('智能体固定名录','https://github.com/antgroup/agentic-ai-landscape/blob/e330d75ea4ca314bc81f6868df63425c8acca5e3/data/agentic-ai-projects.csv'),
 'jiu':('九问 Core 主仓','https://gitcode.com/openJiuwen/agent-core'),
 'ub':('openUBMC 固件集成仓','https://atomgit.com/openUBMC/manifest'),
 'or':('OpenRank 方法','https://open-digger.cn/docs/user_docs/metrics/global_openrank'),
 'geo':('冻结地域底表','https://github.com/will-ww/2026-GOSD-Report/blob/cf424104f5b9b677b16faf4f38a188edf072687e/reports/print-v1.1/upstream-source/GOSD_2026_Chapter_4_Integrated_Source_v0.1/GOSD_2026_Chapter_4_v0.1/data/43/country-public-subset.json'),
 'hf':('模型卡与版本','https://huggingface.co/docs/hub/model-cards'),
 'bge':('BGE-M3 模型卡','https://huggingface.co/BAAI/bge-m3'),
 'minilm':('MiniLM 模型卡','https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2'),
 'smol':('SmolVLA 模型卡','https://huggingface.co/lerobot/smolvla_base'),
 'flux':('FLUX.1-dev 模型卡','https://huggingface.co/black-forest-labs/FLUX.1-dev'),
 'qwen':('Qwen 发布记录','https://huggingface.co/Qwen'),
 'hfdown':('下载计数方法','https://huggingface.co/docs/hub/models-download-stats'),
 'cncf':('CNCF 期末目录','https://github.com/cncf/landscape/blob/5cef32577c8afd3cbb9dd10b53a211988237a4b4/landscape.yml'),
 'sang':('深信服案例','https://www.cncf.io/case-studies/sangfor/'),
 'kube':('Kubernetes 主仓','https://github.com/kubernetes/kubernetes'),
 'vol':('Volcano 主仓','https://github.com/volcano-sh/volcano'),
 'spider':('Spiderpool 主仓','https://github.com/spidernet-io/spiderpool'),
 'tikv':('TiKV 项目案例','https://www.cncf.io/blog/2019/11/26/case-study-tikv-in-jd-cloud/'),
 'dbcat':('期末数据库名录','https://github.com/X-lab2017/open-digger/tree/ead4515179ae93a3bcbb151707a90fe7e1750f49/labeled_data/technology/database'),
 'db':('DB-Engines 方法','https://db-engines.com/en/ranking_definition'),
 'hist':('关注度历史月表','https://pg.center/ecosystem/db-engines/'),
 'pg':('PostgreSQL 社区','https://www.postgresql.org/community/'),
 'pgc':('CommitFest 提案','https://commitfest.postgresql.org/'),
 'pglab':('开发与评审记录','https://percona-lab.github.io/percona-pg-activity/'),
 'spark':('Spark 起源记录','https://spark.apache.org/history.html'),
 'rvc':('RISC-V 期末目录','https://github.com/riscv-admin/riscv-landscape/blob/4c0077134c2b91d6b40efc8326aa0caebfb89618/landscape.yml'),
 'sbi':('OpenSBI 主仓','https://github.com/riscv-software-src/opensbi'),
 'sail':('Sail 参考模型','https://github.com/riscv/sail-riscv'),
 'ot':('OpenTitan 治理','https://opentitan.org/book/doc/project_governance/lowRISC.html'),
 'xs':('香山主仓','https://github.com/OpenXiangShan/XiangShan'),
 'linux':('Linux 架构目录','https://github.com/torvalds/linux/tree/master/arch/riscv'),
 'ruyi':('如意系统发布','https://www.cas.cn/yx/202603/t20260327_5105256.shtml'),
 'duo':('Milk-V Duo 规格','https://milkv.io/zh/docs/duo/overview'),
 'diff':('香山验证文档','https://docs.xiangshan.cc/zh-cn/latest/tools/difftest/'),
 'ptcat':('PyTorch 期末目录','https://github.com/pytorch-fdn/landscape/blob/e0b1e6b32cdfe37e7176383af0f4529a37d749eb/landscape.yml'),
 'eco':('生态收录流程','https://github.com/pytorch-fdn/tac/blob/main/docs/governance/PyTorch_Ecosystem_Process.md'),
 'host':('正式托管流程','https://github.com/pytorch-fdn/foundation-hosted/blob/main/governance/foundation-hosted-project-process.md'),
 'gh':('GitHub 公开事件','https://clickhouse.com/docs/getting-started/example-datasets/github-events'),
 'gov':('PyTorch 技术治理','https://docs.pytorch.org/docs/stable/community/governance'),
 'credit':('云资源计划','https://pytorch.org/credits/'),
 'qmath':('Qwen 基础模型','https://huggingface.co/Qwen/Qwen2.5-Math-7B'),
 'ds':('DeepSeek 模型卡','https://huggingface.co/deepseek-ai/DeepSeek-R1-Distill-Qwen-7B'),
 'vllm':('vLLM 服务文档','https://docs.vllm.ai/en/stable/serving/openai_compatible_server/')}
REFS={
 'p61':'agent or','p62':'agent ub','p63':'or agent','p64':'or ub','p65':'geo or',
 '21':'hf bge minilm','22':'hf smol','23':'hf qwen','24':'hfdown flux','25':'hfdown minilm','26':'hf qwen',
 '31':'cncf kube','32':'cncf','33':'cncf or kube','34':'cncf or','35':'cncf spider','36':'cncf vol',
 '41':'dbcat tikv','42':'dbcat or','43':'db hist or','43p':'pg pgc pglab','44':'dbcat',
 '51':'rvc','52':'rvc sbi','53':'rvc sail ot','54':'xs linux ruyi','55':'xs linux or','56':'duo diff ruyi',
 '61':'ptcat eco host','62':'ptcat or','63':'ptcat or','64':'ptcat or','65':'ptcat gh','66':'ptcat gov credit','org':'eco host credit','close':'qmath ds vllm'}
WINDOW={'p61':'2026.09 固定名录及期后增补','p62':'2026.09 固定名录及期后增补','p63':'主期累计 · 两平台各自排序','p64':'主期累计 · 按技术子类归集','p65':'期后 · 2026.11.10 滚动年度样本',
 '2':'2026.06 ModelRank · 07.01 读取近 30 日下载','3':'主期 2025.07.01—2026.06.30','32':'CNCF 期末名录 · 截至 2026.06.30','4':'主期 2025.07.01—2026.06.30','43p':'主期贡献记录 · 2026.11 复核公开所在地','44':'期后 · 2026.11.10 滚动年度样本','5':'2026.06 期末名录与主期记录','6':'主期 2025.07.01—2026.06.30','61':'期末项目目录 · 另列 2026.11 治理流程','66':'主期修改提案 · 另列 2026.11 治理资料','62':'主期得分 · 另列截至 11.29 的 52 周提交','org':'2026.11 期后治理资料','close':'主期及各节单列的独立快照'}
KEYS=['p61','p62','p63','p64','p65','21','22','23','24','25','26','31','32','33','34','35','36','41','42','43','43p','44','51','52','53','54','55','56','61','62','63','64','65','66','close']
FOLIO={k:n for n,k in enumerate(KEYS,60)}
PIL=load(R/'editorial/pilot.json');CROPS=load(R/'evidence/art-crops.json');LINKS=load(R/'evidence/figure-links.json')
with (R/'editorial/chapter.tsv').open() as f: EDIT={v['key']:v for v in csv.DictReader(f,delimiter='\t')}
def tone_window(key):return WINDOW[key] if key in WINDOW else WINDOW[key[0]]
def image_fit(p,x,y,w,h,file):
 if file.endswith('.pdf'):
  with fitz.open(A/file) as d:rw,rh=d[0].rect.width,d[0].rect.height
 else:
  with Image.open(A/file) as im:rw,rh=im.size
 k=min(w/rw,h/rh);p.image(x+(w-rw*k)/2,y+(h-rh*k)/2,round(k*rw,4),round(k*rh,4),file)
def frame(p):
    p.image(LEFT,6.7,6.7,6.7,'osdgs-symbol-compact.pdf')
    p.text(LEFT+9,11.7,'GOSD 2026　全球开源发展报告 · 精要版',7.7,'ash')
    p.text(RIGHT,11.7,'第四章　全球开源技术全景洞察',7.7,'ash',anchor='east')
    p.line(LEFT,15.2,RIGHT,c='edge')
    p.line(LEFT,15.2,LEFT+19,c='pine',lw=1.8)
    for i in range(10):p.line(RIGHT-63+i*6.28,15.2,RIGHT-58.2+i*6.28,c=f'trail{i}',lw=.95)
    p.line(LEFT,280.0,RIGHT,c='edge')
    p.text(LEFT,286.7,'GOSD 2026　·　全球开源发展报告',7.3,'ash')
    p.text(RIGHT,286.7,p.n,9.2,'pine',True,anchor='east')
    p.link(RIGHT-16,281,16,8,'p:59')


def head(p, sec, key):
    frame(p)
    row=EDIT[key]
    section=f'GOSL  /  4.{sec} {SUB[sec][1]}'
    p.text(LEFT,20.8,section,8.55,'pine',True)
    cursor=LEFT+width(section,8.55,'sans',True)+3.0
    p.line(cursor,18.15,cursor,21.0,'edge',lw=.65)
    fig='图 '+row['图号']
    p.text(cursor+2.8,20.8,fig,8.05,'pine',True)
    p.link(cursor+1.5,17.15,width(fig,8.05,'sans',True)+2.9,5.1,src[REFS[key].split()[0]][1])
    outside=key in ('p61','p62','p65','43p','44','61','62','66')
    p.text(RIGHT,20.8,tone_window(key),7.65,'warm' if outside else 'ash',anchor='east',limit=89)
    p.text(LEFT,31.45,f'4.{sec}　'+row['标题'],18.5,'char',True,'serif',limit=WIDTH)
    last=p.paragraph(LEFT,38.2,WIDTH,row['导语'],10.05,4.5,'char','serif',2)
    if last>43:raise ValueError((key,last))


def fig_badge(page,index,cx,cy):
    tone=TONES[index-1]
    page.ops.append(r'\fill[gwhite] '+pos(cx,cy)+' circle[radius=2.55mm];')
    page.badge(cx,cy,index,tone,True,RADIUS,SIZE)
    page.pairs.setdefault(index,{})['figure']=(cx,cy)

def paired_notes(page,key):
    top, notes=note_layout(key)
    page.line(LEFT,top,RIGHT,c='edge',lw=.5)
    note_boxes=[]
    for i,note in enumerate(notes,1):
        x=note.x
        tone=TONES[i-1]
        cy=note.heading_y-1.28
        page.badge(x+2.26,cy,i,tone,False,RADIUS,SIZE)
        tag_size=10.15
        sub_size=9.05
        text_x=x+5.9
        tag_end=text_x+width(note.tag,tag_size,'sans',True)
        sub_x=tag_end+1.8
        space=x+note.width-sub_x-.3
        page.text(text_x,note.heading_y,note.tag,tag_size,tone,True)
        page.text(sub_x,note.heading_y,note.subtitle,sub_size,'char',True,limit=space)
        for line_i,line in enumerate(note.lines):
            page.text(x,note.body_y+line_i*LEADING,line,BODY,'char',face='serif')
        page.pairs[i]['note']=(x+2.26,cy)
        note_boxes.append({'序号':i,'区域':[round(x-.18,3), round(note.body_y-3.6,3), round(x+note.width+.18,3), round(note.body_y+(len(note.lines)-1)*LEADING+1.4,3)],'行数':len(note.lines)})
    if len(notes)==3:
        bottom=max(n.body_y+(len(n.lines)-1)*LEADING for n in notes)+1.1
        for n in notes[1:]:
            page.line(n.x-2.3,top+2.55,n.x-2.3,bottom,'edge',lw=.35)
    page.note_boxes=note_boxes
    for idx,points in page.pairs.items():
        for side,other in [('figure','note'),('note','figure')]:
            x,y=points[side];tx,ty=points[other]
            page.link(x-2.45,y-2.45,4.9,4.9,'p:'+str(page.n))
            page.links[-1].update(focus=[max(0,tx-38),max(0,ty-15)],pair=[idx,side])


def pilot(page,key):
    i=int(key[1:])-61;d=PIL[i]
    head(page,1,key)
    page.ops.append(r'\input{.build/typeset-figures/'+d['figure']+'}')
    for link in LINKS[key]:
        x,y,xx,yy=link['rect'];off=4 if d['folio']%2==1 else 0
        x1,y1=native_xy(key,x-off,y);x2,y2=native_xy(key,xx-off,yy)
        target=link['target']
        if target.startswith('p:'):target='p:'+str(int(target.split(':')[1])-1)
        page.link(x1,y1,x2-x1,y2-y1,target)
    for idx,(cx,cy) in load(B/'figure-anchors.json')[key].items():
        fig_badge(page,int(idx),cx,cy)
    paired_notes(page,key)


def art(page,key):
    x,y,k,(x0,y0,x1,y1)=layout(key)
    page.image(x,y,(x1-x0)*k,(y1-y0)*k,'chart-'+key+'.pdf')
    page.art=(x,y,k,(x0,y0,x1,y1))
    for link in LINKS[key]:
        a,b,c,d=link['rect'];target=link['target']
        if target.startswith('chart:'):
            dest=target.split(':',1)[1]
            if dest=='43' and link.get('view'):
                _,vy,_,vh=map(float,link['view'].split(','))
                if (1275-vy-vh/2)/.75>=CROPS['43p'][1]:dest='43p'
            if dest not in FOLIO or (dest==key and not link.get('view')):continue
            target='p:'+str(FOLIO[dest])
        if c>a and d>b:
            page.link(x+(a-x0)*k,y+(b-y0)*k,(c-a)*k,(d-b)*k,target)
            if link.get('view') and target.startswith('p:'):page.links[-1]['view']=link['view']
    for idx,(cx,cy) in load(B/'figure-anchors.json')[key].items():fig_badge(page,int(idx),cx,cy)


def normal(page,key):
    head(page,int(key[0]),key)
    if key=='43p':
        pg_support(page)
    else:
        art(page,key)
        companions={'26':publishers,'43':rank_estimate,'61':entry}
        if key in companions:
            companions[key](page,key)
    paired_notes(page,key)


def art_bottom(page):
    _,y,scale,(_,top,_,bottom)=page.art
    return y+(bottom-top)*scale


def publishers(p,key):
    """Show which repositories account for the downloads attributed to each publisher."""
    folder=R/'data/4.2'
    with (folder/'六月发布账户.csv').open(encoding='utf-8-sig',newline='') as stream:
        accounts=list(csv.DictReader(stream))
    with (folder/'六月任务图册.csv').open(encoding='utf-8-sig',newline='') as stream:
        models=list(csv.DictReader(stream))
    downloads='配对近 30 天下载'
    leaders=sorted(accounts,key=lambda row:-int(row[downloads]))[:6]
    total=sum(int(row[downloads]) for row in accounts)
    top_downloads=sum(int(row[downloads]) for row in leaders)
    top_repos=sum(int(row['入图仓数']) for row in leaders)
    left=LEFT
    y=art_bottom(p)+4.2
    end=note_layout(key)[0]-3.45
    fig_badge(p,3,left+2.35,y+2.2)
    p.text(left+6.6,y+3.55,'样本内下载量前六的发布账户',11.15,'pine',True)
    p.text(RIGHT,y+3.55,f'{top_repos} 个入图仓　·　占样本下载的 {top_downloads/total:.1%}',8.65,'pine',True,anchor='east')
    top=y+7.2
    header=8.0
    p.rect(left,top,WIDTH,header,'mist2')
    for dx,label,anchor in [
        (2,'发布账户','west'),(59.3,'入图仓数','east'),(87.1,'下载量（万次）','east'),
        (111.7,'占 94 仓下载','east'),(116.0,'账户内下载最多的样本模型','west'),(182.4,'占账户样本下载','east')]:
        p.text(left+dx,top+5.45,label,8.35,'char',True,anchor=anchor)
    start=top+header
    row_height=(end-start)/len(leaders)
    for j,row in enumerate(leaders):
        name=row['发布账户']
        account_total=int(row[downloads])
        best=max((m for m in models if m['发布账户']==name),key=lambda m:int(m[downloads]))
        best_name=best['模型仓库 ID'].split('/',1)[1]
        yy=start+j*row_height
        center=yy+row_height/2
        baseline=center+1.25
        if j%2==0:p.rect(left,yy,WIDTH,row_height,'stone')
        p.line(left,yy+row_height,RIGHT,c='edge',lw=.35)
        p.text(left+1.25,baseline,f'{j+1:02d}',8.1,'ash',True)
        image_fit(p,left+7.3,center-3.75,7.5,7.5,'publisher-'+name+'.png')
        p.text(left+16.2,baseline,name,9.1,'char',True,limit=36.6)
        p.text(left+59.3,baseline,row['入图仓数'],9.15,'char',anchor='east')
        p.text(left+87.1,baseline,f'{account_total/1e4:,.1f}',9.5,'pine',True,anchor='east')
        p.text(left+111.7,center-.2,f'{account_total/total:.1%}',8.6,'char',True,anchor='east')
        bar_x=left+93.1;bar_w=18.6
        p.rect(bar_x,center+2.2,bar_w,1.35,'edge')
        p.rect(bar_x,center+2.2,bar_w*account_total/total,1.35,'pine2')
        p.text(left+116.0,baseline,best_name,8.85,'char',limit=46.6)
        p.text(left+182.4,baseline,f'{int(best[downloads])/account_total:.1%}',9.05,'lagoon',True,anchor='east')
        p.link(left,yy,53.5,row_height,row['账户资料'])
        p.link(left+114.2,yy,WIDTH-114.2,row_height,best['模型卡'])


def entry(p,key):
    y=note_layout(key)[0]-14.7
    if y<art_bottom(p)+1.8:raise ValueError((key,'entry',y,art_bottom(p)))
    p.rect(LEFT,y,WIDTH,11.9,'mist')
    fig_badge(p,4,LEFT+4.6,y+5.95)
    p.text(LEFT+9.0,y+7.35,'加入生态',9.7,'pine',True)
    p.line(LEFT+34,y+2.3,LEFT+34,y+9.6,'edge',lw=.55)
    p.text(LEFT+37,y+7.35,'生态收录　→　生态工作组评审',9.0,'char',True)
    p.text(LEFT+108,y+7.35,'正式托管　→　技术咨询委员会审议',9.0,'char',True)
    p.link(LEFT+35,y,69,11.9,src['eco'][1]);p.link(LEFT+106,y,WIDTH-106,11.9,src['host'][1])


def rank_estimate(p,key):
    y=(art_bottom(p)+note_layout(key)[0])/2-5.7
    p.rect(LEFT,y,WIDTH,11.4,'mist')
    p.text(LEFT+3.2,y+7.3,'空心菱形　PostgreSQL',9.25,'plum',True)
    p.text(LEFT+46,y+7.3,'协作分估计 139.4。第 80 页列出参照仓、提交与评审记录。',8.9,'char')
    p.link(LEFT,y,WIDTH,11.4,'p:80')


def pg_support(p):
    """Recompose the two source tables in type, with a shared scale for attribution counts."""
    import csv
    y=FIG_TOP
    fig_badge(p,1,LEFT+2.3,y+3.1);p.text(LEFT+6.7,y+4.6,'实测值与协作分估计',10.6,'pine',True)
    cards=[('669.50','行业关注度','DB-Engines 主期月均实测值'),('2,990 / 1,081','提交次数 / 首次登记提案数','主分支与 CommitFest 的原始记录'),('139.4','协作分上侧估计','57 个参照仓校准，取 95% 上侧参考')]
    w=(WIDTH-5)/3
    for i,(v,name,small) in enumerate(cards):
        x=LEFT+i*(w+2.5);yy=y+8
        p.rect(x,yy,w,29,'lightgold' if i==2 else 'mist')
        p.text(x+2.8,yy+6.45,name,8.9,'char',True,limit=w-5.6)
        p.text(x+2.8,yy+17.6,v,16.7,'warm' if i==2 else 'pine',True)
        p.text(x+2.8,yy+25.1,small,7.95,'ash',limit=w-5.6)
    def read(name):
        with (R/'data/4.4'/name).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))[:10]
    org=read('10_PG贡献机构.csv');countries=read('11_PG贡献者所在地.csv')
    names={'Highgo Software':'瀚高软件','Fujitsu':'富士通'}
    table_top=y+42;end=note_layout('43p')[0]-3.0
    box_top=end-25.3
    common=max(int(r['合计人次']) for r in org+countries)
    width_table=(WIDTH-4.5)/2
    for col,(rows,title,caption) in enumerate([(org,'贡献机构前十','49 家机构 · 已识别 5,752 人次（89.8%）'),(countries,'贡献者所在地前十','29 个国家和地区 · 已识别 5,371 人次（83.9%）')]):
        x=LEFT+col*(width_table+4.5);index=col+2
        fig_badge(p,index,x+2.4,table_top+2.4)
        p.text(x+6.6,table_top+3.85,title,10.75,'char',True)
        p.text(x,table_top+9.95,caption,8.15,'ash')
        yy=table_top+13.1;p.rect(x,yy,width_table,7.25,'mist')
        heads=[(1.1,'名次','west'),(10.1,'机构' if col==0 else '所在地','west')]
        if col:heads.append((36.7,'人数','east'))
        heads.extend([(61.0,'开发','east'),(73.7,'评审','east'),(width_table-1.2,'合计','east')])
        for dx,label,anchor in heads:p.text(x+dx,yy+5.0,label,8.0,'ash',True,anchor=anchor)
        start=yy+7.3;row_h=(box_top-6.8-start)/10
        for j,row in enumerate(rows):
            by=start+j*row_h
            if j%2==0:p.rect(x,by,width_table,row_h,'stone')
            name=row['机构'] if col==0 else row['国家或地区']
            ytext=by+row_h*.67
            p.text(x+1.1,ytext,f"{int(row['名次']):02d}",8.45,'ash')
            p.text(x+10.1,ytext,names.get(name,name),8.9,'char',True,limit=25 if col==0 else 19.0)
            if col:p.text(x+36.7,ytext,row['已识别人数'],8.45,'char',anchor='east')
            total=int(row['合计人次']);bar_x=x+(38.5 if col else 35.5);bar_max=(51.5 if col else 51.0)-(38.5 if col else 35.5)
            p.rect(bar_x,by+row_h*.48,bar_max,1.35,'edge');p.rect(bar_x,by+row_h*.48,bar_max*total/common,1.35,'lagoon' if col else 'pine2')
            for dx,field in [(61.0,'开发人次'),(73.7,'评审人次'),(width_table-1.2,'合计人次')]:
                p.text(x+dx,ytext,f'{int(row[field]):,}',8.7,'pine' if field=='合计人次' else 'char',field=='合计人次',anchor='east')
    p.text(LEFT,box_top-2.0,'按总署名人次排序，两榜色条使用同一刻度。每次开发和评审署名分别记一次。',8.0,'ash')
    p.rect(LEFT,box_top,WIDTH,end-box_top,'mist')
    fig_badge(p,4,LEFT+4.5,box_top+5.2)
    p.text(LEFT+9.0,box_top+6.6,'中国贡献者的 703 次署名',10.05,'pine',True)
    p.text(RIGHT-3,box_top+6.45,'公开所在地于 2026 年 11 月复核',8.1,'ash',anchor='east')
    bx=LEFT+3.5;bar=WIDTH-7
    p.rect(bx,box_top+11.1,bar,4.4,'lagoon');p.rect(bx,box_top+11.1,bar*264/703,4.4,'pine2')
    p.text(bx,box_top+21.0,'开发 264 次 · 37.6%',9.0,'pine',True)
    p.text(RIGHT-3.5,box_top+21,'评审 439 次 · 62.4%',9.0,'lagoon',True,anchor='east')
