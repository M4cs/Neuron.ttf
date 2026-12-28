"""Small readable tables for the full matched comparison."""
import csv,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def read(p):return json.loads(p.read_bytes())
def write_csv(name,items):
    headers=list(dict.fromkeys(k for row in items for k in row))
    with (ROOT/name).open('w',encoding='utf8',newline='') as f:
        out=csv.DictWriter(f,headers,lineterminator='\n')
        out.writeheader();out.writerows(items)
names=['teacher','quantized','balanced','additive','style','focus-vq','focus-field','focus']
selected=['actor','action','object','pose','gesture','facing','color','design','setting','light','view','actor_light','gear_light',
          'contact','occlusion','controlled_contact','controlled_occlusion','controlled_physical','as_clean']
report=[];changes=[];checks={}
for k in names:
    folder=ROOT/'panels'/k
    data=read(folder/'results.json')
    checks[k]={f:data[f] for f in ('n','valid','failed','sources')}
    for s in [1,2]:
        region=read(folder/f'palm-{s}.json')['groups']
        if k.startswith('focus'):
            variant=read(folder/f'deltas-{s}.json')
            comparison={group:v['score'] for group,v in variant.items()}
            for group,v in variant.items():
                for m,d in v['vs_balanced'].items():
                    changes.append(dict(width=s*96,experiment=k,group=group,metric=m,after=v['score'][m],**d))
        elif k=='style':comparison={}
        else:comparison=read(ROOT/f'contrasts-{s}.json')['groups'][k]
        for group,v in data['groups'][str(s)].items():
            if group not in ['all','held','seen'] and not group.startswith(('pair/','action/','view/')):continue
            result=dict(width=s*96,experiment=k,group=group,n=v['n'])
            for m in selected:
                if m in v:result[m]=v[m]
            for m in ('two_peaks','paired_touch','local_span','local_hub','local_contact'):
                if m in region[group]:result[m]=region[group][m]
            if group in comparison:
                source=comparison[group]
                for m in ('ordered_collapse','ordered_pair_pck2','local_pair_pck2','both_evidence','both_center_ink','boss_evidence','boss_center_ink','ink_difference','hand_changed_r2','endpoint_changed_r2'):
                    if m in source:result[m]=source[m]
                if group.startswith('pair/robot/'):
                    if k.startswith('focus'):result['orange_center']=source['orange_center']
                    else:result['orange_center']=read(ROOT/f'marker-{s}.json')['stages'][k][group.split('/')[-1]]['paired_orange']
            report.append(result)
write_csv('results.csv',report)
write_csv('changes.csv',changes)
(ROOT/'sources.json').write_bytes((json.dumps(checks,indent=2,sort_keys=True)+'\n').encode())
print('summaries',len(report),len(changes))
for v in report:
    if v['group']=='held':
        print(v['width'],v['experiment'],*(f'{v[m]*100:.1f}' for m in ['controlled_contact','controlled_occlusion','gesture','view','actor_light','gear_light']))
