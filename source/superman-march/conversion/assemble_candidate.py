"""Assemble source-addressed notation; candidate stays in ignored scratch."""
from pathlib import Path
from fractions import Fraction as F
from copy import deepcopy
import json,re,difflib,hashlib
from mapped_source import tracked
B=Path(__file__).parent; ROOT=B.parents[1]; SRC=ROOT/'source/superman-march'
SECS=json.loads((B/'inventory.json').read_text()); SECMAP={s['bar']:s for s in SECS}
AUDIT=json.loads((B/'section-trials/audit.json').read_text()); KAUDIT=json.loads((B/'keyboard-trials/audit.json').read_text())
MANUAL=json.loads((SRC/'missing-printed-bars.json').read_text())
DURS={'w':F(1),'h':F(1,2),'q':F(1,4),'e':F(1,8),'s':F(1,16),'t':F(1,32)}
PITCH='CDEFGAB'; ART={8:'staccato',9:'staccatissimo',10:'detached-legato',11:'tenuto',12:'accent'}
def printed(b):return b if b<9 else b+2 if b<15 else b+3

def manual_measure(m, staff_override=None):
    voices=[]
    for si,st in enumerate(m.get('staves',[m])):
        staff=staff_override or st.get('staff',1); notes=[];cursor=F(0)
        for i,event in enumerate(st['notes'],1):
            chord=event if isinstance(event,list)else[event]
            for ci,tok in enumerate(chord):
                a=re.fullmatch(r'(R|U|[A-G][b#]*\d):([whqest])(\.)?(?:@(\d+):(\d+))?',tok)
                if not a:raise ValueError(tok)
                p,t,d,actual,normal=a.groups();typ=DURS[t];factor=F(int(normal),int(actual))if actual else F(1);dur=typ*(F(3,2)if d else 1)*factor
                n=dict(start=str(cursor),duration=str(dur),type=str(typ),factor=str(factor),dots=int(bool(d)),staff=staff,source='printed',sourcePdfPage=m.get('pdf_page'),sourceSystem=m.get('system'),sourceMeasureColumn=m.get('measure_column'),sourceNote=i,articulations=[],slurs=[],ties=[])
                if len(chord)>1:n.update(chord=True,chordIndex=ci)
                if p=='R':n['rest']=True;n['wholeMeasure']=st.get('whole_measure_rest',False);n['implicit']=i in st.get('implicit_rest_events',[])
                elif p=='U':n['unpitched']=True
                else:
                    step,acc,oct=re.fullmatch(r'([A-G])([b#]*)(\d)',p).groups();n.update(step=PITCH.index(step),octave=int(oct),alter=acc.count('#')-acc.count('b'))
                    shifts=st.get('octave_shift_semitones',[])
                    shift=next((v for j,v in shifts if j==i),st.get('active_octave_shift_semitones',0)) if isinstance(shifts,list)else shifts.get(str(i),0)
                    if shift:n['printedOctave']=n['octave'];n['octave']+=int(shift)//12;n['printedOctaveShift']=shift
                for key in ['articulations','slurs','ties','dynamics','wedges','glissandi','tremolos']:
                    n[key]=[x[1:]for x in st.get(key,[])if x[0]==i]
                n['wedges']=[(['stop',w[1],'end']if w[0]=='stop_after'else w)for w in n['wedges']]
                n['tie']=any(x[0]=='start'for x in n['ties'])
                n['laissezVibrer']=i in st.get('laissez_vibrer',[])
                if m.get('measure_repeat_from'):n['measureRepeatFrom']=m['measure_repeat_from']
                notes.append(n)
            cursor+=dur
        if cursor!=F(m['meter'][0],m['meter'][1]):raise ValueError(('manual bar length',m['bar'],staff,cursor))
        voices.append(notes)
    return dict(number=m['bar'],meter=m['meter'],key=m.get('fifths'),voices=voices,manualSource=m)

def annotate(notes, info, sourcepart):
    raw=(info['raw'] if 'raw' in info else SECMAP[info['bar']]['parts'].get(sourcepart,{}).get('raw',''))or''
    s=info.get('normalized','');original,mapped=tracked(raw,sourcepart,info['bar'])
    if raw and mapped.text!=s:raise ValueError(('annotation normalization differs',sourcepart,info['bar'],mapped.text,s))
    mapping={i:pos for i,pos in enumerate(mapped.positions)if pos is not None}
    positions=[]
    for n in notes:
        col=n.get('sourceColumn',3)-3
        pos=mapping.get(col)
        if pos is None:
            pos=next((mapping[x]for x in sorted(mapping)if x>=col),len(original))
        n['rawColumn']=pos+1;n['rawSource']=raw
        n['articulations']=[[ART[a]]for a in n.get('articulations',[])if a in ART]
        n['slurs']=([['start',1]]if n.get('slurMember')==1 else[['stop',1]]if n.get('slurMember')==3 else[])
        n['ties']=[];n['tie']=n.get('tie',False)or n.get('allTied',False)
        positions.append((pos,n))
    if not notes:return
    bases=[(pos,n)for pos,n in positions if n.get('chordIndex',0)==0]
    def owns(position):
        boundaries=[0]+[m.end()for m in re.finditer(r'<>',original)]+[len(original)+1]
        left=max(v for v in boundaries if v<=position)
        right=min(v for v in boundaries if v>position)
        return any(left<=pos<right for pos,_ in bases)
    for match in re.finditer(r'>(ppp|pp|p|mp|mf|fff|ff|f|sffz|sfz|sf|fp|c|d|3|4)(?![a-z])',original):
        if not owns(match.start()):continue
        eligible=[(pos,n)for pos,n in bases if pos>=match.end()]
        target=min(eligible,key=lambda x:(x[0],F(x[1]['start'])))[1]if eligible else bases[-1][1]
        mark=match[1]
        if mark in['c','d','3','4']:
            target.setdefault('wedges',[]).append([{'c':'crescendo','d':'diminuendo','3':'stop','4':'stop'}[mark],1 if mark in['c','3']else 2,'end'if not eligible and mark in['3','4']else'start'])
        else:target.setdefault('dynamics',[]).append([mark])
    for match in re.finditer(r';8|<l|\^[bl1]+',original):
        if not owns(match.start()):continue
        if match[0]=='<l':
            prev=[(pos,n)for pos,n in bases if pos<match.start()and not n.get('rest')]
            if prev:max(prev,key=lambda x:x[0])[1]['fermata']=True
            continue
        if match[0]==';8':
            targetlist=[(pos,n)for pos,n in bases if pos>=match.end()]
            if targetlist:min(targetlist,key=lambda x:(x[0],F(x[1]['start'])))[1].setdefault('articulations',[]).append(['strong-accent'])
        else:
            # NIM repetition cells are postfix. In particular the single cell
            # on the last note closes a preceding doubled-cell passage.
            previous=[(pos,n)for pos,n in bases if pos<match.start()and not n.get('rest')]
            if not previous:continue # mark belongs to another in-accord voice
            position=max(pos for pos,_ in previous)
            for pos,target in previous:
                if pos!=position:continue
                target['tremolo']={'strokes':{'b':1,'l':2,'1':3}[match[0][1]],'type':'single'}
                target['rawTremoloMark']=match[0]
                target['rawTremoloColumn']=match.start()+1
    for match in re.finditer(r';b|\^2',original):
        if not owns(match.start()):continue
        candidates=[(pos,n)for pos,n in bases if not n.get('rest') and (pos>=match.end() if match[0]==';b' else pos<match.start())]
        if candidates:
            target=(min(candidates,key=lambda x:x[0])if match[0]==';b'else max(candidates,key=lambda x:x[0]))[1]
            target.setdefault('slurs',[]).append(['start'if match[0]==';b'else'stop',2])
    # Double tremolos keep printed endpoint types; actual duration is half each.
    for match in re.finditer(r'\.1',original):
        if not owns(match.start()):continue
        left=[(pos,n)for pos,n in bases if pos<match.start()];right=[(pos,n)for pos,n in bases if pos>match.end()-1]
        if not left or not right:continue
        a=max(left,key=lambda x:x[0])[1];z=min(right,key=lambda x:x[0])[1]
        for endpoint,kind in[(a,'start'),(z,'stop')]:
            onset=endpoint['start']
            for n in notes:
                if n.get('rawColumn')==endpoint.get('rawColumn') and not n.get('grace'):
                    n['type']=str(F(n['type'])*2);n['factor']=str(F(n.get('factor','1'))/2);n['tremolo']={'strokes':3,'type':kind}
    # Inline keyboard hand changes are source staff assignments, not pitches.
    for pos,n in positions:
        hands=list(re.finditer(r'[._]>',original[:pos+1]))
        if hands:n['staff']=1 if hands[-1][0]=='.>'else 2

def full_strand(id):
    data=json.loads((B/f'fullpart-trials/{id}.json').read_text());addresses=json.loads((B/f'fullpart-trials/{id}.addresses.json').read_text())
    rows=(B/f'fullpart-trials/{id}.brf').read_text().lower().splitlines()
    for a in addresses:a['normalized']=rows[a['line']-1][2:];a['normalized']=a['normalized'].replace('<k','')
    byline={a['line']:a for a in addresses};bybar={a['bar']+i:a for a in addresses for i in range(a['count'])}
    sourcepart=id.split('-staff')[0];staff=int(id[-1])if '-staff'in id else 1
    result=[]
    assert len(data)==121,(id,len(data))
    # A BRF line may contain several measures. Resolve each direction against
    # its whole source line once, rather than forcing it into every measure.
    groups={}
    for b,m in enumerate(data,1):
        info=bybar[b]
        for vi,v in enumerate(m['voices']):
            for n in v:
                n['staff']=staff
                line=n.get('sourceLine',info['line'])
                groups.setdefault((line,vi),[]).append(n)
    for (line,vi),ns in groups.items():annotate(ns,byline[line],sourcepart)
    for b,m in enumerate(data,1):
        info=bybar[b];meter=[4,4]if info['meter']=='#d4'else[12,8];local=F(*meter)
        for v in m['voices']:
            for n in v:n['staff']=staff
            for n in v:
                n.update(source='braille',sourcePart=sourcepart,brailleBar=b,sourceBrailleLine=SECMAP[info['bar']]['parts'].get(sourcepart,{}).get('line',SECMAP[info['bar']]['line']))
            length=max((F(n['start'])+F(n['duration'])for n in v),default=F(0))
            if length!=local:raise ValueError((id,b,length,local))
        result.append(dict(number=printed(b),meter=meter,key=info['key'].count('%')-info['key'].count('<'),voices=m['voices'],brailleBar=b))
    return result

def keyboard_harp():
    result=[]
    for sec in SECS:
        rows=[r for r in KAUDIT if r['part']=='hp'and r['bar']==sec['bar']]
        if not rows:
            for i in range(sec['count']):result.append(dict(number=printed(sec['bar']+i),meter=[4,4]if sec['bar']<8 else[12,8],key=0,voices=[[dict(start='0',duration='1'if sec['bar']<8 else'3/2',type='1',factor='1',dots=0,rest=True,wholeMeasure=True,staff=1,source='braille-silent')]]))
            continue
        blocks=[]
        for r in rows:
            if r['status']!='duration-candidate':continue # all failures replaced from print below
            data=json.loads((B/f"keyboard-trials/hp-{r['voice']}/{r['bar']:03}.json").read_text())
            for m in data:
                for v in m['voices']:
                    for n in v:n['staff']=1 if r['raw'].startswith('.>')else 2
                    annotate(v,dict(bar=r['bar'],raw=r['raw'],normalized=r['trialInput']), 'hp')
                    for n in v:n.update(source='braille',sourcePart='hp',brailleBar=r['bar'],sourceBrailleLine=r['sourceLine'])
            blocks.append((r,data))
        for i in range(sec['count']):
            voices=[v for _,d in blocks if i<len(d)for v in d[i]['voices']]
            result.append(dict(number=printed(sec['bar']+i),meter=[12,8],key=0,voices=voices,brailleBar=sec['bar']+i))
    return result

def build():
    strands={r['part']:full_strand(r['part'])for r in json.loads((B/'fullpart-trials/audit.json').read_text())if r['returncode']==0}
    pno1=full_strand('pno-staff1');pno2=full_strand('pno-staff2')
    out=[]
    for spec in MANUAL['parts']:
        id=spec['id'];p={k:deepcopy(v)for k,v in spec.items()if k!='measures'}
        p['staves']=2 if id in['pno','hp']else 1
        if id=='hp':base=keyboard_harp()
        elif id=='pno':
            base=deepcopy(pno1)
            for b,m in enumerate(base):m['voices']+=deepcopy(pno2[b]['voices'])
        elif id in['vla','db']:
            base=deepcopy(strands[id])
            for i,m in enumerate(base):
                src=SECMAP[max(k for k in SECMAP if k<=m['brailleBar'])]['parts']
                if id+'1'in src or id+'2'in src:
                    m['voices']=deepcopy(strands[id+'1'][i]['voices']+strands[id+'2'][i]['voices'])
                    m['meter']=strands[id+'1'][i]['meter']
                    m['key']=strands[id+'1'][i]['key']
        else:base=deepcopy(strands[id])
        p['measures']={m['number']:m for m in base}
        for m in spec['measures']:p['measures'][m['bar']]=manual_measure(m,1 if id=='vla'else None)
        out.append(p)
        if id in['cym','glk']:
            other='trgl'if id=='cym'else'vib';q=dict(id=other,name='Triangle'if other=='trgl'else'Vibraphone',fifths=0,transpose_chromatic=0,staves=1,sourcePerformer='Percussion II'if other=='trgl'else'Percussion III')
            if other=='trgl':q['unpitched']=True
            q['measures']={m['number']:deepcopy(m)for m in strands[other]}
            for bar in[9,10,17]:q['measures'][bar]=manual_measure(dict(bar=bar,meter=[12,8],notes=['R:w.'],whole_measure_rest=True,pdf_page=4 if bar<17 else 6))
            out.append(q)
    # Complete harp replacement endpoint measures are controlling over Braille.
    hp=next(p for p in out if p['id']=='hp')
    for m in json.loads((SRC/'harp-gliss-bars.json').read_text())['parts'][0]['measures']:hp['measures'][m['bar']]=manual_measure(m)
    for p in out:
        if sorted(p['measures'])!=list(range(1,125)):raise ValueError(('incomplete coverage',p['id']))
        p['measures']=[p['measures'][i]for i in range(1,125)]
        for m in p['measures']:
            if not m['voices']:raise ValueError(('empty unresolved',p['id'],m['number']))
            for v in m['voices']:
                if p.get('unpitched'):
                    for n in v:
                        if not n.get('rest'):n['unpitched']=True
                length=max(F(n['start'])+F(n['duration'])for n in v)
                if length!=F(*m['meter']):raise ValueError(('incomplete voice',p['id'],m['number'],length))
        # NIM doubling: a doubled tremolo cell applies through its single
        # closing cell. Replayed source signs are not new opening/closing marks.
        states={};seen=set()
        for m in p['measures']:
            for vi,v in enumerate(m['voices']):
                for n in v:
                    strand=n.get('sourcePart',p['id']);statekey=(strand,vi)
                    mark=n.get('rawTremoloMark');address=(strand,n.get('sourceBrailleLine'),n.get('rawTremoloColumn'))
                    closing=False
                    if mark and address not in seen:
                        seen.add(address);strokes={'b':1,'l':2,'1':3}[mark[1]]
                        if len(mark)>2:states[statekey]=strokes
                        elif statekey in states:closing=True
                    if statekey in states and not n.get('rest')and not n.get('grace'):
                        n['tremolo']={'strokes':states[statekey],'type':'single'}
                    if closing:states.pop(statekey,None)
        if states:raise ValueError(('unclosed doubled repetition',p['id'],states))
        # >c'7>3 surrounds one explicitly repeated dotted-quarter beat.
        # Its copied notes retain literal BRF columns; place directions at
        # the repeat's exact decoded boundaries, not after the source cell.
        repeat_bar=36 if p['id']in('fl1','ob1','bsn1','bsn2')else 42 if p['id']=='bcl'else None
        if repeat_bar:
            ns=[n for v in p['measures'][repeat_bar-1]['voices']for n in v if not n.get('chordIndex')]
            for n in ns:n['wedges']=[w for w in n.get('wedges',[])if w[1]!=1]
            for start,kind in((F(3,4),'crescendo'),(F(9,8),'stop')):
                next(n for n in ns if F(n['start'])==start).setdefault('wedges',[]).append([kind,1,'start'])
        # Printed conductor27, bar104: final-beat crescendo closes at105.
        # Piccolo52 has no swell in both the conductor14 and part33 editions.
        if p['id']=='picc':
            for v in p['measures'][51]['voices']:
                for n in v:n.pop('wedges',None)
        if p['id']in('picc','fl1','fl2','ob1','ob2','cl1','cl2','bcl','bsn1','bsn2','tpt1','tpt2','tpt3','tpt4','tbn1','tbn2','btbn','tuba','vln1','vln2','vla','vc','db'):
            for v in p['measures'][103]['voices']:
                if any(w[0]=='crescendo'for n in v for w in n.get('wedges',[])):
                    n=max((n for n in v if not n.get('chordIndex')),key=lambda n:F(n['start']))
                    n.setdefault('wedges',[]).append(['stop',1,'end'])
        # Conductor22 bar86 brass and conductor26 / snare111 bar99:
        # the printed crescendi end at the immediately following barline.
        end_bar=86 if p['id']in('hn1','hn2','hn3','hn4','tpt1','tpt2','tpt3','tpt4','tbn1','tbn2','btbn','tuba')else 99 if p['id']=='sdr'else None
        if end_bar:
            for v in p['measures'][end_bar-1]['voices']:
                if any(w[0]=='crescendo'for n in v for w in n.get('wedges',[])):
                    n=max((n for n in v if not n.get('chordIndex')),key=lambda n:F(n['start']))
                    n.setdefault('wedges',[]).append(['stop',1,'end'])
        # An explicit dynamic or opposite hairpin terminates the current
        # wedge at that exact source position. Braille need not repeat >3/>4.
        active_wedges={}
        for m in p['measures']:
            for vi,v in enumerate(m['voices']):
                for n in v:
                    if n.get('chordIndex'):continue
                    active=active_wedges.setdefault(vi,{})
                    marks=[list(w)for w in dict.fromkeys(tuple(w)for w in n.get('wedges',[]))]
                    if marks:n['wedges']=marks
                    close=set(active) if n.get('dynamics') else set()
                    for mark in marks:
                        if mark[0]in('crescendo','diminuendo'):
                            close.update(k for k in active if k!=mark[1])
                    if close:n['wedges']=[['stop',k,'start']for k in sorted(close)]+marks
                    for k in close:active.pop(k,None)
                    for mark in marks:
                        if mark[0]=='stop':active.pop(mark[1],None)
                        else:active[mark[1]]=m['number']
        for m in p['measures']:
            for v in m['voices']:
                for n in v:
                    trem=n.get('tremolo')
                    if trem and trem['type']=='single' and n.get('source')=='braille':
                        total=trem['strokes'];typ=F(n['type'])
                        flags=max(0,typ.denominator.bit_length()-3) if typ.numerator==1 else 0
                        n['brailleRepeatBeams']=total
                        # Three-beam percussion/string tremolos remain free rolls;
                        # one/two-beam signs give a precise eighth/sixteenth rate.
                        additional=total-flags
                        if additional<=0:raise ValueError(('invalid repetition unit',p['id'],m['number'],typ,total))
                        trem['strokes']=additional
    return dict(title='Superman March',composer='John Williams',bars=124,sourceSha256=MANUAL['source_sha256'],sourcePerformerCount=33,parts=out)
if __name__=='__main__':
    data=build();(B/'structured-candidate.json').write_text(json.dumps(data,indent=2)+'\n')
    print(len(data['parts']),'parts',sum(len(v)for p in data['parts']for m in p['measures']for v in m['voices']),'note/rest records')
