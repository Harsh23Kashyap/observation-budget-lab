"""Independent state-machine replay and complete physical-round accounting."""
import hashlib,json,math,random,statistics
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
p=ROOT/'results/runs.json';a=ROOT/'results/analysis.json'
runs=json.loads(p.read_text())['runs'];analysis=json.loads(a.read_text());assert len(runs)==3456
assert analysis['runs_sha256']==hashlib.sha256(p.read_bytes()).hexdigest()
assert len({(r['scenario'],r['noise'],r['seed'],r['arm']) for r in runs})==3456
checked_rounds=0;inspection=[]
for record in runs:
 mu,alpha,noise,arm=record['mu'],record['alpha'],record['noise'],record['arm'];T=2048;q=mu+.4*(1-mu)
 expected_scenario=[(m,a) for m in (.1,.25,.5) for a in (.45,.6,.75,.9)].index((mu,alpha));assert record['scenario']==expected_scenario
 rng=random.Random(202612120000+expected_scenario*1000+record['seed']);lower,upper,step=.4,1.,.5;last_accepted=lower;candidate=.7 if arm=='binary' else .9
 tally=[];updates=0;commit=None;events=[];checkpoints=[];intervals=[];regret=0.;reward=0;observed=0
 oracle=mu/(mu+(q-mu)/alpha)
 for t in range(1,T+1):
  state_draw,signal_draw,noise_draw=[rng.random() for _ in range(3)]
  if commit is None:
   if arm!='binary':
    while candidate>upper and upper-lower>1/T:
     lower=last_accepted;step=step**2;last_accepted=lower;candidate=lower+step;assert step>0
   if upper-lower<=1/T or (arm=='binary' and updates>=22):commit=t
  probe=lower if commit else candidate;posterior=mu+(q-mu)/probe
  conditional=mu*(1-posterior)/(posterior*(1-mu));assert -1e-12<=conditional<=1+1e-12
  conditional=max(0.,min(1.,conditional));marginal=mu+(1-mu)*conditional
  assert abs(marginal*posterior-mu)<1e-12 and abs(marginal-mu/posterior)<1e-12
  high=state_draw<mu or signal_draw<conditional
  distortion=(1-alpha)*mu+alpha*posterior;actual=probe<=alpha
  assert actual==(distortion>=q) or abs(distortion-q)<1e-12
  regret+=oracle-(mu/posterior if actual else 0.)
  if high:
   reward+=actual;observed+=1
   if commit is None:
    tally.append(actual!=(noise_draw<noise))
    if len(tally)==(5 if arm=='majority5' else 1):
     accepted=sum(tally)>len(tally)/2;tally=[];previous_candidate=candidate
     if arm=='binary':
      if accepted:lower=candidate
      else:upper=candidate
      candidate=(lower+upper)/2
     elif accepted:last_accepted=candidate;candidate+=step
     else:lower,upper=last_accepted,candidate;step=step**2;last_accepted=lower;candidate=lower+step
     updates+=1;events.append([t,previous_candidate,int(accepted),lower,upper])
  if t%128==0:checkpoints.append([t,regret]);intervals.append([lower,upper])
 assert record['events']==events and record['checkpoints']==checkpoints
 assert record['actual_reward']==reward and record['high_observations']==observed and record['updates']==updates and record['commit_round']==commit
 assert record['expected_regret']==regret and record['final_interval']==[lower,upper] and record['true_alpha_excluded']==(not lower<=alpha<=upper)
 checked_rounds+=T
 inspection.append({'scenario':record['scenario'],'noise':noise,'seed':record['seed'],'arm':arm,'intervals':intervals})
for summary in analysis['summaries']:
 selected=[r for r in runs if r['noise']==summary['noise'] and r['arm']==summary['arm']];assert len(selected)==384
 for key,field in [('mean_expected_regret','expected_regret'),('mean_actual_reward','actual_reward'),('mean_high_observations','high_observations'),('mean_updates','updates')]:assert summary[key]==statistics.mean(r[field] for r in selected)
 assert summary['exclusions']==sum(r['true_alpha_excluded'] for r in selected)
 assert summary['committed_runs']==sum(r['commit_round'] is not None for r in selected)
 for i,(t,value) in enumerate(summary['curve']):assert t==(i+1)*128 and value==statistics.mean(r['checkpoints'][i][1] for r in selected)
lookup={(r['scenario'],r['seed'],r['arm']):r for r in runs if r['noise']==.15};d=[lookup[(s,k,'majority5')]['expected_regret']-lookup[(s,k,'safe')]['expected_regret'] for s in range(12) for k in range(32)];clusters=[statistics.mean(d[s*32:(s+1)*32]) for s in range(12)];rng=random.Random(20261213);draws=sorted(statistics.mean(clusters[rng.randrange(12)] for _ in range(12)) for _ in range(2000));primary=analysis['primary'];assert primary['bootstrap_draws']==draws and primary['scenario_bootstrap_95']==[draws[49],draws[1949]] and primary['mean_expected_regret_difference']==statistics.mean(d)
assert [primary['wins'],primary['losses'],primary['ties']]==[sum(x<0 for x in d),sum(x>0 for x in d),sum(x==0 for x in d)]
(ROOT/'results/inspection-states.json').write_text(json.dumps(inspection,separators=(',',':'))+'\n')
result={'state':'pass','runs':len(runs),'physical_rounds_independently_replayed':checked_rounds,'all_updates_rewards_regrets_intervals_curves_checked':True,'bootstrap_draws_checked':2000,'runs_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'analysis_sha256':hashlib.sha256(a.read_bytes()).hexdigest()};(ROOT/'results/validation.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
