"""Frozen physical-round simulation; observed actions may differ from actual actions."""
import hashlib,json,math,random,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
T=2048
class Policy:
 def __init__(self,arm):
  self.arm=arm;self.lo=.4;self.hi=1.;self.eps=.5;self.prev=self.lo;self.m=(self.lo+self.hi)/2 if arm=='binary' else self.lo+self.eps;self.votes=[];self.updates=0;self.committed=False;self.commit_round=None;self.events=[]
 def probe(self,t):
  if not self.committed:
   if self.arm!='binary':
    while self.m>self.hi and self.hi-self.lo>1/T:
     self.lo=self.prev;self.eps*=self.eps;self.prev=self.lo;self.m=self.lo+self.eps
     assert self.eps>0
   if self.hi-self.lo<=1/T or (self.arm=='binary' and self.updates>=math.ceil(2*math.log2(T))):
    self.committed=True;self.commit_round=t
  return self.lo if self.committed else self.m
 def observe(self,t,accepted):
  if self.committed:return
  self.votes.append(accepted)
  needed=5 if self.arm=='majority5' else 1
  if len(self.votes)<needed:return
  decision=sum(self.votes)>needed/2;self.votes=[];old=self.m
  if self.arm=='binary':
   if decision:self.lo=self.m
   else:self.hi=self.m
   self.m=(self.lo+self.hi)/2
  elif decision:
   self.prev=self.m;self.m+=self.eps
  else:
   self.lo,self.hi=self.prev,self.m;self.eps*=self.eps;self.prev=self.lo;self.m=self.lo+self.eps
  self.updates+=1;self.events.append([t,old,int(decision),self.lo,self.hi])
def simulate(scenario,mu,alpha,noise,seed,arm):
 rng=random.Random(202612120000+scenario*1000+seed);policy=Policy(arm);q=mu+.4*(1-mu);vstar=mu+(q-mu)/alpha;oracle=mu/vstar;regret=0.;reward=0;highs=0;checkpoints=[]
 for t in range(1,T+1):
  state_u,signal_u,flip_u=rng.random(),rng.random(),rng.random()
  m=policy.probe(t);v=mu+(q-mu)/m;raw_high0=mu*(1-v)/(v*(1-mu))
  assert -1e-12<=raw_high0<=1+1e-12
  high0=max(0.,min(1.,raw_high0));high=state_u<mu or signal_u<high0
  actual=m<=alpha
  regret+=oracle-(mu/v if actual else 0.)
  if high:
   highs+=1;reward+=int(actual);policy.observe(t,actual!=(flip_u<noise))
  if t%128==0:checkpoints.append([t,regret])
 return {'scenario':scenario,'mu':mu,'q':q,'alpha':alpha,'noise':noise,'seed':seed,'arm':arm,'physical_rounds':T,'expected_regret':regret,'actual_reward':reward,'high_observations':highs,'updates':policy.updates,'commit_round':policy.commit_round,'final_interval':[policy.lo,policy.hi],'true_alpha_excluded':not(policy.lo<=alpha<=policy.hi),'checkpoints':checkpoints,'events':policy.events}
def main():
 out=ROOT/'results/runs.json';assert not out.exists(),'Refusing to overwrite first outputs'
 rows=[];scenario=0
 for mu in (.1,.25,.5):
  for alpha in (.45,.6,.75,.9):
   for noise in (0.,.05,.15):
    for seed in range(32):
     for arm in ('binary','safe','majority5'):rows.append(simulate(scenario,mu,alpha,noise,seed,arm))
   print('Completed scenario',scenario,flush=True);scenario+=1
 out.write_text(json.dumps({'scope':'Authored binary simulator; corruption of observed action only; no human outcomes','protocol_commit':'e2befbc','execution_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),'runs':rows},separators=(',',':'))+'\n');print('Saved3456runs/7077888physicalrounds',flush=True)
if __name__=='__main__':main()
