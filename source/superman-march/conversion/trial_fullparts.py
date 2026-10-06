from pathlib import Path
import json,subprocess,collections
from fractions import Fraction
BASE=Path(__file__).parent
out=BASE/'fullpart-trials';out.mkdir(exist_ok=True)
audit=json.loads((BASE/'section-trials/audit.json').read_text())
report=[]
for part in dict.fromkeys(r['part']for r in audit):
 rows=[r for r in audit if r['part']==part and 0<r['bar']<=121]
 if any(r['status']not in['duration-candidate','silent-omission']for r in rows):continue
 key='%%'if part.startswith(('tpt','cl','bcl'))else'%'if part.startswith('hn')else''
 meter='#d4';lines=[key+meter];addresses=[]
 for r in rows:
  if r['bar']==8:meter='#ab8';lines.append(key+meter)
  rm=r.get('meter',meter);rk=r.get('key',key)
  if rm!=meter or rk!=key:
   meter=rm;key=rk;lines.append(key+meter)
  s=r.get('trialInput') or ' '.join(['m']*r['count'])
  lines.append('  '+s);addresses.append({'line':len(lines),'bar':r['bar'],'count':r['count'],'meter':meter,'key':key})
 lines[-1]+='<k'
 p=out/part;p.with_suffix('.brf').write_text('\n'.join(lines).upper()+'\n')
 try:c=subprocess.run([str(BASE/'bmc-decode'),str(p.with_suffix('.brf')),'json'],capture_output=True,text=True,timeout=30)
 except subprocess.TimeoutExpired:print(part,'timeout',flush=True);continue
 p.with_suffix('.log').write_text(c.stderr)
 if c.returncode==0:p.with_suffix('.json').write_text(c.stdout)
 p.with_suffix('.addresses.json').write_text(json.dumps(addresses,indent=2))
 count=sum(m['count']for m in json.loads(c.stdout))if c.returncode==0 else None
 report.append({'part':part,'returncode':c.returncode,'bars':count})
 print(part,c.returncode,count,flush=True)
(out/'audit.json').write_text(json.dumps(report,indent=2))
