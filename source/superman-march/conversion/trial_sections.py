from pathlib import Path
import json,re,subprocess
from fractions import Fraction
from extract import sections,cleaned
from normalize_trial import normalize
from trial_corrections import correct
BASE=Path(__file__).parent
OUT=BASE/'section-trials';OUT.mkdir(exist_ok=True)
ids=['vln1','vln2','vla','vla1','vla2','vc','db','db1','db2','glk','vib','trgl','cym','timp','sdr','hn1','hn2','hn3','hn4','tpt1','tpt2','tpt3','tpt4','tbn1','tbn2','btbn','fl1','fl2','picc','ob1','ob2','cl1','cl2','bcl','bsn1','bsn2','tuba']
report=[]
for id in ids:
    key='%%' if id.startswith(('tpt','cl','bcl')) else '%' if id.startswith('hn') else ''
    meter='#d4'
    target=OUT/id;target.mkdir(exist_ok=True)
    for sec in sections:
        bar=sec['bar']
        if bar==8:meter='#ab8'
        if id=='vc':
            if bar==32:meter='#d4'
            if bar==40:meter='#ab8'
        if id.startswith(('hn','cl','bcl','vln','vla')):
            if bar==40:meter='#d4'
            if bar==46:meter='#ab8'
        raw=sec['parts'].get(id,{}).get('raw')
        if not raw:
            report.append({'part':id,'bar':bar,'count':sec['count'],'status':'silent-omission','sourceLine':sec['line'],'meter':meter,'key':key});continue
        s=correct(id,bar,normalize(cleaned(raw)))
        keymatch=re.match(r'^([%<*]+)(?=\s|#)',s)
        if keymatch:key=keymatch[1].replace('*','');s=s[keymatch.end():].lstrip()
        if s.startswith('#'):
            m=re.match(r'(#(?:d4|ab8))',s)
            if m:meter=m[1];s=s[m.end():]
        # Internal printed double bars are nonrhythmic delimiters, not endings.
        s=s.replace('<k\'','').replace('<k','').strip()
        inp=target/f'{bar:03}.brf';inp.write_text((key+meter+'\n  '+s+'<k\n').upper())
        try:p=subprocess.run([str(BASE/'bmc-decode'),str(inp),'json'],capture_output=True,text=True,timeout=5)
        except subprocess.TimeoutExpired:
            report.append({'part':id,'bar':bar,'count':sec['count'],'status':'timeout','sourceLine':sec['parts'][id]['line']});continue
        (target/f'{bar:03}.log').write_text(p.stderr)
        status='rejected';data=None
        if p.returncode==0:
            data=json.loads(p.stdout)
            expected=Fraction(1 if meter=='#d4' else 3,1 if meter=='#d4' else 2)
            durations=[max([Fraction(n['start'])+Fraction(n['duration']) for v in m['voices'] for n in v],default=0) for m in data]
            status='duration-candidate' if sum(m['count'] for m in data)==sec['count'] and all(d==expected for d in durations) else 'duration-mismatch'
            (target/f'{bar:03}.json').write_text(json.dumps(data,indent=2)+'\n')
        report.append({'part':id,'bar':bar,'count':sec['count'],'status':status,'sourceLine':sec['parts'][id]['line'],'meter':meter,'key':key,'raw':raw,'trialInput':s,'exitCode':p.returncode})
    totals={x:sum(r['status']==x for r in report if r['part']==id) for x in set(r['status'] for r in report if r['part']==id)}
    print(id,totals,flush=True)
    (OUT/'audit.json').write_text(json.dumps(report,indent=2)+'\n')
