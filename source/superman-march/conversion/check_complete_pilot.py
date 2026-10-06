from pathlib import Path
import json,sys
from fractions import Fraction as F
B=Path(__file__).resolve().parent;R=B.parents[1];sys.path.insert(0,str(R/'source/superman-march'))
from prepare_pilot import load_source,pulse_events
x=json.loads((B/'structured-candidate.json').read_text());actual={p['id']:p for p in x['parts']}
y=load_source();pairs={'flute1':'fl1','horn1':'hn1'}
def norm(events):
 out=[]
 for p,t,d in events:
  if p is None and out and out[-1][0]is None and out[-1][1]+out[-1][2]==t:out[-1]=(None,out[-1][1],out[-1][2]+d)
  else:out.append((p,t,d))
 return out
for old,new in pairs.items():
 for bar in range(41,50):
  notes=[n for v in actual[new]['measures'][bar-1]['voices']for n in v]
  a=norm([(None if n.get('rest')else 12*(n['octave']+1)+[0,2,4,5,7,9,11][n['step']]+n.get('alter',0),F(n['start'])*4,F(n['duration'])*4)for n in notes])
  b=norm([(n['written_pitch'],F(n['local_onset']),F(n['local_duration']))for n in pulse_events(y)if n['part']==old and n['source_measure']==bar])
  assert a==b,(new,bar,a,b)
print('All18 complete-score pilot pitch/onset/duration comparisons pass')
