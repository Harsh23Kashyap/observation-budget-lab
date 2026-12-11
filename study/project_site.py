import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
read=lambda p:json.loads((ROOT/p).read_text())
hashfile=lambda p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
r=read('results/runs.json');a=read('results/analysis.json');v=read('results/validation.json')
assert v['state']=='pass' and v['runs_sha256']==hashfile('results/runs.json') and v['analysis_sha256']==hashfile('results/analysis.json')
states={(x['scenario'],x['noise'],x['seed'],x['arm']):x['intervals'] for x in read('results/inspection-states.json')}
site=ROOT/'website';(site/'conditions').mkdir(exist_ok=True);conditions=[]
for scenario in range(12):
 for n,noise in enumerate((0.,.05,.15)):
  rows=[{**row,'checkpoint_intervals':states[(row['scenario'],row['noise'],row['seed'],row['arm'])]} for row in r['runs'] if row['scenario']==scenario and row['noise']==noise];assert len(rows)==96
  name=f'conditions/{scenario}-{n}.json';body=json.dumps({'runs':rows},separators=(',',':'))+'\n';(site/name).write_text(body)
  conditions.append({'scenario':scenario,'noise':noise,'file':name,'sha256':hashlib.sha256(body.encode()).hexdigest(),'mu':rows[0]['mu'],'alpha':rows[0]['alpha']})
primary={k:value for k,value in a['primary'].items() if k!='bootstrap_draws'}
(site/'data.json').write_text(json.dumps({'scope':r['scope'],'source_paper':'https://bpb-us-e1.wpmucdn.com/sites.harvard.edu/dist/3/796/files/2026/11/12331_Learning_to_Persuade_a_B.pdf','runs_sha256':v['runs_sha256'],'analysis_sha256':v['analysis_sha256'],'primary':primary,'summaries':a['summaries'],'conditions':conditions},separators=(',',':'))+'\n')
print('Projected36conditions/3456savedruns; bound to validated science hashes')
