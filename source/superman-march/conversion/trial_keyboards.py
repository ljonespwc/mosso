from pathlib import Path
import json,re,subprocess
from fractions import Fraction
from extract import sections,cleaned
from normalize_trial import normalize
from trial_corrections import correct
BASE=Path(__file__).parent
OUT=BASE/'keyboard-trials';OUT.mkdir(exist_ok=True)
report=[]
for id in ['pno','hp']:
 key=''
 for sec in sections:
  raw=sec['parts'].get(id,{}).get('raw')
  if not raw:continue
  # A quoted newline continues a musical line. Other hand-prefixed lines
  # represent parallel staves; inline hand changes remain in the same voice.
  lines=raw.replace('"\n','').splitlines()
  chunks=[]
  for line in lines:
   if line.startswith(('.>','_>')) or not chunks:chunks.append(line)
   else:chunks[-1]+=line
  for i,line in enumerate(chunks):
   s=correct(id,sec['bar'],normalize(cleaned(line)))
   keymatch=re.match(r'^([%<*]+)(?=\s|#)',s)
   if keymatch:key=keymatch[1].replace('*','');s=s[keymatch.end():].lstrip()
   # All keyboard staves in this piece use12/8 after the opening.
   meter='#ab8' if sec['bar']>=8 else '#d4'
   s=s.replace("<k'",'').replace('<k','').strip()
   target=OUT/f"{id}-{i}";target.mkdir(exist_ok=True)
   p=target/f"{sec['bar']:03}"
   p.with_suffix('.brf').write_text((key+meter+'\n  '+s+'<k\n').upper())
   try:c=subprocess.run([str(BASE/'bmc-decode'),str(p.with_suffix('.brf')),'json'],capture_output=True,text=True,timeout=10)
   except subprocess.TimeoutExpired:c=None
   status='timeout' if c is None else 'rejected'
   if c is not None:
    p.with_suffix('.log').write_text(c.stderr)
    if c.returncode==0:
     data=json.loads(c.stdout);p.with_suffix('.json').write_text(json.dumps(data,indent=2)+'\n')
     durations=[max([Fraction(n['start'])+Fraction(n['duration'])for v in m['voices']for n in v],default=0)for m in data]
     status='duration-candidate'if sum(m['count']for m in data)==sec['count']and all(d==Fraction(3,2)for d in durations)else'duration-mismatch'
   report.append({'part':id,'voice':i,'bar':sec['bar'],'count':sec['count'],'status':status,'raw':line,'trialInput':s,'sourceLine':sec['parts'][id]['line'],'key':key,'meter':meter})
 print(id,{x:sum(r['status']==x for r in report if r['part']==id)for x in set(r['status']for r in report if r['part']==id)},flush=True)
(OUT/'audit.json').write_text(json.dumps(report,indent=2)+'\n')
