from pathlib import Path
import json,subprocess
from extract import sections
BASE=Path(__file__).parent;OUT=BASE/'fullpart-trials'
audit=json.loads((BASE/'keyboard-trials/audit.json').read_text())
for part in ['pno']:
 for staff in [1,2]:
  key='';meter='#d4';lines=[meter];addresses=[]
  for sec in sections:
   r=next((r for r in audit if r['part']==part and r['bar']==sec['bar'] and (1 if r['raw'].startswith('.>')else 2)==staff),None)
   if r:assert r['status']=='duration-candidate',r
   mk=r['key']if r else key;mt='#d4'if sec['bar']<8 else'#ab8'
   if mk!=key or mt!=meter:key=mk;meter=mt;lines.append(key+meter)
   s=r['trialInput']if r else' '.join(['m']*sec['count'])
   lines.append('  '+s);addresses.append({'line':len(lines),'bar':sec['bar'],'count':sec['count'],'meter':meter,'key':key,'raw':r['raw']if r else None})
  lines[-1]+='<k';p=OUT/f'{part}-staff{staff}';p.with_suffix('.brf').write_text('\n'.join(lines).upper()+'\n')
  c=subprocess.run([str(BASE/'bmc-decode'),str(p.with_suffix('.brf')),'json'],capture_output=True,text=True);print(part,staff,c.returncode)
  p.with_suffix('.log').write_text(c.stderr)
  if c.returncode==0:p.with_suffix('.json').write_text(c.stdout)
  p.with_suffix('.addresses.json').write_text(json.dumps(addresses,indent=2))
