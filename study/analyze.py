"""Frozen aggregation and finite-scenario resampling; no parameter search."""
import hashlib,json,random,statistics
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
p=ROOT/'results/runs.json';target=ROOT/'results/analysis.json';assert not target.exists()
runs=json.loads(p.read_text())['runs'];assert len(runs)==3456
summaries=[]
for noise in (0.,.05,.15):
 for arm in ('binary','safe','majority5'):
  rows=[r for r in runs if r['noise']==noise and r['arm']==arm];assert len(rows)==384
  summaries.append({'noise':noise,'arm':arm,'runs':len(rows),'mean_expected_regret':statistics.mean(r['expected_regret'] for r in rows),'mean_actual_reward':statistics.mean(r['actual_reward'] for r in rows),'exclusions':sum(r['true_alpha_excluded'] for r in rows),'mean_high_observations':statistics.mean(r['high_observations'] for r in rows),'mean_updates':statistics.mean(r['updates'] for r in rows),'committed_runs':sum(r['commit_round'] is not None for r in rows),'curve':[[t,statistics.mean(r['checkpoints'][i][1] for r in rows)] for i,t in enumerate(range(128,2049,128))]})
lookup={(r['scenario'],r['seed'],r['arm']):r for r in runs if r['noise']==.15};differences=[lookup[(scenario,seed,'majority5')]['expected_regret']-lookup[(scenario,seed,'safe')]['expected_regret'] for scenario in range(12) for seed in range(32)]
clusters=[statistics.mean(differences[i*32:(i+1)*32]) for i in range(12)];rng=random.Random(20261213);draws=sorted(statistics.mean(clusters[rng.randrange(12)] for _ in range(12)) for _ in range(2000))
result={'runs_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'summaries':summaries,'primary':{'noise':.15,'contrast':'majority5 minus safe; negative better','mean_expected_regret_difference':statistics.mean(differences),'scenario_bootstrap_95':[draws[49],draws[1949]],'bootstrap_draws':draws,'scenario_mean_differences':clusters,'wins':sum(d<0 for d in differences),'losses':sum(d>0 for d in differences),'ties':sum(d==0 for d in differences),'scope':'12 authored environments; scenario-resampling interval not human generalization'}}
target.write_text(json.dumps(result,separators=(',',':'))+'\n');print(json.dumps({k:v for k,v in result['primary'].items() if k!='bootstrap_draws'},indent=2))
