import json,sys
from fractions import Fraction
from pathlib import Path
sys.path.insert(0,str(Path('source/superman-march').resolve()))
from prepare_pilot import parse_note
src=json.load(open('source/superman-march/pilot-notes.json'))
def collapse(seq):
 out=[]
 for pitch,start,dur in seq:
  if pitch=='R' and out and out[-1][0]=='R' and out[-1][1]+out[-1][2]==start:out[-1]=(pitch,out[-1][1],out[-1][2]+dur)
  else:out.append((pitch,start,dur))
 return out
for part in src['parts']:
 id={'flute1':'fl1','horn1':'hn1'}[part['id']]
 for bar in part['measures']:
  cursor=Fraction();want=[]
  for token in bar['notes']:
   n=parse_note(token);d=n['duration']/4;want.append((n['pitch'],cursor,d));cursor+=d
  p=Path(f"scratch/superman-braille/section-trials/{id}/{bar['bar']-3:03}.json")
  got=[]
  if p.exists():
   for n in json.load(open(p))[0]['voices'][0]:
    pitch='R'if n.get('rest')else'CDEFGAB'[n['step']]+{-1:'b',0:'',1:'#'}[n['alter']]+str(n['octave'])
    got.append((pitch,Fraction(n['start']),Fraction(n['duration'])))
  else:got=[('R',Fraction(),cursor)]
  print(id,bar['bar'],collapse(want)==collapse(got))
  if collapse(want)!=collapse(got):print('want',want,'got',got)
