"""Recompute the December 1 annual project tables from the two public OpenShare snapshots."""
from pathlib import Path
from collections import Counter
from decimal import Decimal,ROUND_HALF_UP
import csv,json
ROOT=Path(__file__).resolve().parent
BASE=ROOT/'data/annual-2026-1201'

def csvread(path):
    with path.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))

def csvwrite(filename,keys,records):
    with (BASE/filename).open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,keys,extrasaction='ignore');writer.writeheader();writer.writerows(records)

def read_json(path):return json.loads(path.read_text(encoding='utf-8'))
def percentage(part,whole):return sum(Decimal(str(z['openrank'])) for z in part)*100/sum(Decimal(str(z['openrank'])) for z in whole)
def rounded(x):return str(x.quantize(Decimal('0.1'),rounding=ROUND_HALF_UP))
def make():
    provenance=read_json(BASE/'provenance.json')
    full_global=read_json(BASE/'raw/global.json')['data'];full_china=read_json(BASE/'raw/china.json')['data']
    for table in [full_global,full_china]:
        assert [p['rank'] for p in table]==list(range(1,len(table)+1))
        assert len({p['id'] for p in table})==len(table)
    geo={z['id']:z for z in csvread(BASE/'entity-evidence.csv')}
    marks={z['project_id']:z['file'] for z in read_json(BASE/'logos.json')}
    purposes={z['project']:z['purpose'] for z in csvread(ROOT/'data/annual-2026-1126/global-top20.csv')}
    purposes['Hermes Agent']='持续记忆与自动化智能体'
    global_by_id={z['id']:z for z in full_global};china_by_id={z['id']:z for z in full_china}
    for z in full_china[:100]:
        g=global_by_id.get(z['id'])
        if g:assert (g['openrank'],g['participants'])==(z['openrank'],z['participants']),z['id']
    G=full_global[:100];C=full_china[:100]
    intersect={x['id'] for x in G}&{x['id'] for x in C}
    other_countries={geo[z['id']]['country'] for z in G}-{'美国','中国','荷兰','德国','未识别'};other=f'其他 {len(other_countries)} 国'
    group_order=['美国','中国','荷兰','德国',other,'未识别']
    def mark(z):
        name=marks.get(z['id'],'')
        return name.replace('.svg','.pdf') if name.endswith('.svg') else name
    def row(z,scope):
        info=geo[z['id']];return {**z,'project':info['display_name'],'id':z['id'],'country':info['country'],'organization':info['organization'],'org_country_group':other if info['country'] in other_countries else info['country'],'openrank':format(Decimal(str(z['openrank'])),'.2f'),'score_display':rounded(Decimal(str(z['openrank']))),'global_rank':global_by_id[z['id']]['rank'] if z['id'] in global_by_id else '', 'china_rank':china_by_id[z['id']]['rank'] if z['id'] in china_by_id else '', 'in_both_100':int(z['id'] in intersect),'logo':mark(z),'purpose':purposes.get(z['name'],''),'url':info['scope_link_'+scope]}
    gl=[row(z,'global') for z in G];cn=[row(z,'china') for z in C]
    fields=['rank','project','id','openrank','score_display','participants','global_rank','china_rank','in_both_100','org_country_group','country','organization','purpose','logo','url']
    csvwrite('global-top100.csv',fields,gl);csvwrite('china-top100.csv',fields,cn)
    csvwrite('china-top20-in-global.csv',fields,cn[:20])
    tiers=[G[:10],G[10:30],G[30:]]
    matrix=[]
    for group in group_order:
        counts=[sum(z['org_country_group']==group for z in subset) for subset in (gl[:10],gl[10:30],gl[30:])]
        matrix.append(dict(zip(('org_country_group','ranks_1_10','ranks_11_30','ranks_31_100','total'),(group,*counts,sum(counts)))))
    csvwrite('global-seat-matrix.csv',list(matrix[0]),matrix)
    organizations=Counter(z['organization'] for z in cn);assert '' not in organizations
    org_groups=[[v for v in organizations.values() if v==1],[v for v in organizations.values() if 2<=v<=4],[v for v in organizations.values() if v>=5]]
    cn_prev=csvread(ROOT/'data/annual-2026-1126/china-top100.csv');current={z['project'] for z in cn};previous={z['project'] for z in cn_prev}
    snap={'view':'2026 年年度项目榜','as_of':provenance['published_at'],'retrieved_at':provenance['retrieved_at'],'raw_coverage':{'global':len(full_global),'china':len(full_china)},'global_tier_percentages':[str(percentage(t,G)) for t in tiers],'global_tier_display':[rounded(percentage(t,G)) for t in tiers],'china_top10_percentage':rounded(percentage(C[:10],C)),'intersection':len(intersect),'china_org_seats':sum(z['country']=='中国' for z in gl),'organizations':len(organizations),'organization_groups':[[len(a),sum(a)] for a in org_groups],'org_project_counts':dict(organizations.most_common()),'other_countries':sorted(other_countries),'china_top100_membership_changes_from_nov26':{'added':sorted(current-previous),'removed':sorted(previous-current)},'urls':{s:'https://open-share.com/insight/open-leaderboard?scope='+s+'&unit=Project&timeType=year&time=2026' for s in ['Global','China']},'statistics_window':'年度 2026；公开榜表仅披露筛选与更新时间，未列逐日统计起止。'}
    (BASE/'summary.json').write_text(json.dumps(snap,ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':make()
