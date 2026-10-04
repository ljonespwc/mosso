"""Checked Mutopia Vivaldi LilyPond conversion, reusing the Octet reader pattern.

This is a bounded notation reader, not arbitrary LilyPond execution. Every note
keeps its original source file/line. Unknown musical constructs fail closed.
"""
from pathlib import Path
from fractions import Fraction as F
from collections import defaultdict, Counter
from bisect import bisect_right
import hashlib, json, math, re
import xml.etree.ElementTree as E
import ly.document, ly.music
from ly.music import items as I
from ly.pitch.rel2abs import rel2abs

DIVISIONS=384

def el(parent,tag,text=None,**attrs):
    n=E.SubElement(parent,tag,{k:str(v) for k,v in attrs.items()})
    if text is not None:n.text=str(text)
    return n

def notation(n):
    child=n.find('notations')
    return child if child is not None else el(n,'notations')

def read_part(path):
    path=Path(path);original=path.read_text()
    document=ly.document.Document(original.replace('\\repeat "tremolo"','\\repeat tremolo'))
    rel2abs(ly.document.Cursor(document));absolute=document.plaintext()
    music=next(n.value() for n in ly.music.document(document) if isinstance(n,I.Assignment))
    records=[];directions=[];attributes=[];pipes=[];last={};voice_ids={};voice_counter=[1];partial=[F(0)]
    tremolo_units={};cadenzas=[];cadenza_start=[None];tuplet_stack=[];tuplet_span=[None]
    def loc(n):return dict(source_file=path.name,source_line=absolute.count('\n',0,n.position)+1)
    def attach(n,v,k,val):
        if v not in last:raise ValueError(('Unattached notation',k,loc(n)))
        last[v].setdefault(k,[]).append(val)
    def walk(n,beat=F(0),voice=1,scale=F(1),grace=False):
        token=str(getattr(n,'token',''))
        if isinstance(n,(I.Note,I.Chord,I.Rest,I.Skip)):
            dur=n.length()*4*scale
            ps=[x for x in (list(n) if isinstance(n,I.Chord) else [n]) if isinstance(x,I.Note)]
            r=dict(loc(n),beat=beat,duration=F(0) if grace else dur,written=n.duration[0]*4,
                   voice=voice,grace=grace,rest=isinstance(n,I.Rest),skip=isinstance(n,I.Skip),
                   whole=token=='R',scale=scale,tuplet_ratio=tuplet_stack[-1] if tuplet_stack else None,
                   tuplet_span=tuplet_span[0],pitches=[])
            for x in ps:
                p=x.pitch;alter=int(p.alter*2);octave=p.octave+3
                r['pitches'].append(dict(step='CDEFGAB'[p.note],alter=alter,octave=octave,
                    pitch=12*(octave+1)+[0,2,4,5,7,9,11][p.note]+alter,forced=bool(x.accidental_token)))
            records.append(r);last[voice]=r;return beat+r['duration']
        if isinstance(n,I.Scaler):
            if tuplet_stack:raise ValueError(('Nested tuplets require explicit support',loc(n)))
            ratio=(n.numerator,n.denominator) if token=='\\times' else (n.denominator,n.numerator)
            tuplet_stack.append(ratio)
            for c in n:
                if isinstance(c,(I.Music,I.Durable)):beat=walk(c,beat,voice,scale*n.scaling,grace)
            tuplet_stack.pop()
            return beat
        if isinstance(n,I.Grace):
            for c in n:walk(c,beat,voice,scale,True)
            return beat
        if isinstance(n,I.Repeat):
            if n.specifier()!='tremolo':raise ValueError(('Performance repeat needs explicit order',loc(n)))
            children=[c for c in n if isinstance(c,(I.Music,I.Durable))]
            for _ in range(n.repeat_count()):
                for c in children:beat=walk(c,beat,voice,scale,grace)
            return beat
        if isinstance(n,I.Context):
            name=(n._context_id.plaintext() if hasattr(n._context_id,'plaintext') else str(n._context_id)) if n._context_id is not None else None
            if name:
                if name not in voice_ids:voice_counter[0]+=1;voice_ids[name]=voice_counter[0]
                voice=voice_ids[name]
            for c in n:
                if isinstance(c,(I.Music,I.Durable)):beat=walk(c,beat,voice,scale,grace)
            return beat
        if isinstance(n,I.MusicList):
            if n.simultaneous:
                ends=[];v=voice
                for c in n:
                    if isinstance(c,(I.Music,I.Durable)):
                        v=voice
                        if ends:voice_counter[0]+=1;v=voice_counter[0]
                        ends.append(walk(c,beat,v,scale,grace))
                    else:
                        # A bare sustained note may have a tie/postfix next to
                        # it before another parallel voice starts.
                        walk(c,beat,v,scale,grace)
                return max(ends,default=beat)
            for c in n:beat=walk(c,beat,voice,scale,grace)
            return beat
        if isinstance(n,I.PipeSymbol):pipes.append((beat,loc(n)))
        elif isinstance(n,I.Partial):
            if beat:raise ValueError(('Mid-score partial unsupported',loc(n)))
            partial[0]=n.partial_length()*4
        elif isinstance(n,I.TimeSignature):attributes.append(dict(beat=beat,time=(n._num,n._fraction.denominator),**loc(n)))
        elif isinstance(n,I.KeySignature):
            p=n.pitch();fifths=[0,2,4,-1,1,3,5][p.note]+int(p.alter*2)*7
            if n.mode()=='minor':fifths-=3
            elif n.mode()!='major':raise ValueError(('Unsupported mode',n.mode(),loc(n)))
            attributes.append(dict(beat=beat,key=fifths,mode=n.mode(),**loc(n)))
        elif isinstance(n,I.Tie):attach(n,voice,'ties',True)
        elif isinstance(n,I.Tremolo):
            unit=n.duration[0]*4 or tremolo_units.get(voice)
            if not unit:raise ValueError(('Tremolo has no inherited unit',loc(n)))
            tremolo_units[voice]=unit;attach(n,voice,'repeat_units',unit)
        elif isinstance(n,(I.Slur,I.PhrasingSlur)):attach(n,voice,'slurs',('start' if '(' in token else 'stop',2 if isinstance(n,I.PhrasingSlur) else 1))
        elif isinstance(n,I.Articulation):attach(n,voice,'articulations',token.lstrip('\\'))
        elif isinstance(n,I.Dynamic):directions.append(dict(beat=last[voice]['beat'] if voice in last else beat,dynamic=token[1:],**loc(n)))
        elif isinstance(n,I.Postfix):
            for c in n:
                if isinstance(c,I.String):directions.append(dict(beat=last[voice]['beat'] if voice in last else beat,words=c.plaintext(),**loc(c)))
                else:walk(c,beat,voice,scale,grace)
        elif isinstance(n,I.Markup):
            text=n.plaintext().strip()
            if text:directions.append(dict(beat=last[voice]['beat'] if voice in last else beat,words=text,**loc(n)))
        elif isinstance(n,I.Command):
            if token=='\\cadenzaOn':cadenza_start[0]=beat
            elif token=='\\cadenzaOff':
                if cadenza_start[0] is None:raise ValueError(('Unopened cadenza',loc(n)))
                cadenzas.append((cadenza_start[0],beat));cadenza_start[0]=None
            elif token not in ('\\bar','\\mark','\\stemUp','\\stemDown','\\stemNeutral','\\slurUp','\\slurDown','\\slurNeutral','\\tieUp','\\tieDown','\\tieNeutral','\\oneVoice','\\voiceOne','\\voiceTwo','\\newSpacingSection','\\noBreak','\\break'):
                raise ValueError(('Unknown command',token,loc(n)))
        elif isinstance(n,I.Set):
            text=absolute[n.position:n.end_position()]
            if 'tupletSpannerDuration' in text:
                match=re.search(r'ly:make-moment\s+(\d+)\s+(\d+)',text)
                if not match:raise ValueError(('Unknown tuplet span',loc(n)))
                tuplet_span[0]=F(int(match[1])*4,int(match[2]))
        elif isinstance(n,(I.Clef,I.Override,I.Revert,I.Keyword,I.VoiceSeparator,I.String,I.Beam,I.Scheme)):
            pass # Layout-only source directives; Scheme is never executed.
        else:raise ValueError(('Unknown construct',type(n).__name__,token,loc(n)))
        return beat
    end=walk(music)
    times=sorted({(a['beat'],a['time']) for a in attributes if 'time'in a})
    if not times or times[0][0]!=0:raise ValueError('Missing opening meter')
    bounds=[F(0)];b=F(0)
    if partial[0]:b=partial[0];bounds.append(b)
    while b<end:
        num,den=next(t for pos,t in reversed(times) if pos<=b)
        upcoming=[pos for pos,t in times if b<pos<b+F(num*4,den)]
        if upcoming:raise ValueError(('Meter change inside measure',path.name,upcoming))
        b+=F(num*4,den)
        for a,z in cadenzas:
            if a<=b<z:b=z
        bounds.append(b)
    if b!=end:raise ValueError(('Incomplete final measure',path.name,end,b))
    for b,l in pipes:
        if b not in bounds:raise ValueError(('Incomplete source bar',l,b))
    return records,directions,dict(file=path.name,sha256=hashlib.sha256(original.encode()).hexdigest(),
        bars=len(bounds)-1,bar_beats=bounds,attributes=attributes,checked_barlines=len(pipes),end=end)

def write_score(destination,source_directory,config,filenames):
    destination=Path(destination);assets=destination/'assets';assets.mkdir(parents=True,exist_ok=True)
    bounds=[F(str(b)) for b in config.get('bar_beats',[i*config['beats_per_bar'] for i in range(config['bars']+1)])]
    score=E.Element('score-partwise',version='4.0');el(el(score,'work'),'work-title',config['work']);el(score,'movement-title',config['movement'])
    ident=el(score,'identification');el(ident,'creator','Antonio Vivaldi',type='composer')
    el(ident,'rights','Mutopia Project, CC BY-SA 3.0. Derived from preserved LilyPond notation; no synthesized performance.')
    plist=el(score,'part-list');events=[];rests=[];reports=[]
    for pi,(filename,pc) in enumerate(zip(filenames,config['parts'])):
        records,directions,report=read_part(Path(source_directory)/filename)
        if report['bar_beats']!=bounds:raise ValueError(('Recipe/source boundaries differ',filename,report['bar_beats'],bounds))
        reports.append(report);definition=el(plist,'score-part',id=f'P{pi+1}');el(definition,'part-name',pc['name'])
        el(el(definition,'score-instrument',id=f'I{pi+1}'),'instrument-name',pc['name']);part=el(score,'part',id=f'P{pi+1}')
        bybar=defaultdict(list)
        for r in records:
            if r['skip']:continue
            mi=bisect_right(bounds,r['beat'])-1
            if r['whole']:
                end=r['beat']+r['duration'];b=r['beat']
                while b<end:
                    mi=bisect_right(bounds,b)-1;duration=bounds[mi+1]-b
                    if b!=bounds[mi] or b+duration>end:raise ValueError(('Invalid multirest',filename,b,end))
                    bybar[mi].append(dict(r,beat=b,duration=duration,written=duration));b+=duration
            else:bybar[mi].append(r)
        pending={};tuplet_spans={}
        for mi,(start,finish) in enumerate(zip(bounds,bounds[1:])):
            measure=el(part,'measure',number=mi+1)
            attrs=el(measure,'attributes') if mi==0 else None
            if mi==0:
                el(attrs,'divisions',DIVISIONS);clef=el(attrs,'clef');el(clef,'sign',pc['clef']);el(clef,'line',{'G':2,'C':3,'F':4}[pc['clef']])
            # Attributes can change halfway through a bar (Spring III key change).
            attrchanges=[a for a in report['attributes'] if start<=a['beat']<finish]
            for a in [a for a in attrchanges if a['beat']==start]:
                if attrs is None:attrs=el(measure,'attributes')
                if 'time'in a:
                    t=el(attrs,'time');el(t,'beats',a['time'][0]);el(t,'beat-type',a['time'][1])
                if 'key'in a:
                    k=el(attrs,'key');el(k,'fifths',a['key']);el(k,'mode',a['mode'])
            for d in directions:
                if not start<=d['beat']<finish:continue
                dr=el(measure,'direction',placement='below');typ=el(dr,'direction-type')
                if 'dynamic'in d:el(el(typ,'dynamics'),d['dynamic'])
                else:el(typ,'words',d['words'])
                el(dr,'offset',int((d['beat']-start)*DIVISIONS))
            cursor=start;coverage=[];ordinal=0;emitted_attrs=set()
            for r in bybar[mi]:
                beat,duration=r['beat'],r['duration']
                if beat!=cursor:el(el(measure,'backup' if beat<cursor else 'forward'),'duration',int(abs(beat-cursor)*DIVISIONS))
                cursor=beat
                for ai,a in enumerate(attrchanges):
                    if a['beat']==beat and beat!=start and ai not in emitted_attrs:
                        at=el(measure,'attributes');emitted_attrs.add(ai)
                        if 'key'in a:k=el(at,'key');el(k,'fifths',a['key']);el(k,'mode',a['mode'])
                        if 'time'in a:t=el(at,'time');el(t,'beats',a['time'][0]);el(t,'beat-type',a['time'][1])
                if duration:
                    if not start<=beat<beat+duration<=finish:raise ValueError(('Note crosses bar',filename,mi+1,r))
                    coverage.append((beat,beat+duration))
                for ci,pitch in enumerate(r['pitches'] or [None]):
                    ordinal+=1;nid=f'n{pi+1}m{mi+1}i{ordinal}';n=el(measure,'note',id=nid)
                    if r['grace']:el(n,'grace')
                    if ci:el(n,'chord')
                    if pitch:
                        pp=el(n,'pitch')
                        for k in ('step','alter','octave'):el(pp,k,pitch[k])
                    else:el(n,'rest',**({'measure':'yes'} if r['whole'] else {}))
                    if not r['grace']:el(n,'duration',int(duration*DIVISIONS))
                    key=(r['voice'],pitch['pitch']) if pitch else None
                    stop=key in pending if key else False
                    if stop:
                        if pending.pop(key)!=beat:raise ValueError(('Noncontiguous tie',filename,nid))
                        el(n,'tie',type='stop')
                    begin=bool(r.get('ties')) and bool(key)
                    if begin:pending[key]=beat+duration;el(n,'tie',type='start')
                    el(n,'voice',r['voice']);written=r['written']
                    if not r['whole']:
                        for denom,name in [(1,'whole'),(2,'half'),(4,'quarter'),(8,'eighth'),(16,'16th'),(32,'32nd'),(64,'64th'),(128,'128th')]:
                            base=F(4,denom);dots=next((i for i in range(4) if base*(2-F(1,2**i))==written),None)
                            if dots is not None:
                                el(n,'type',name)
                                for _ in range(dots):el(n,'dot')
                                break
                        else:raise ValueError(('Unsupported written duration',written,filename,nid))
                    if pitch and pitch['forced']:el(n,'accidental',{-2:'flat-flat',-1:'flat',0:'natural',1:'sharp',2:'double-sharp'}[pitch['alter']])
                    if r['scale']!=1:
                        normal,actual=r['tuplet_ratio']
                        tm=el(n,'time-modification');el(tm,'actual-notes',actual);el(tm,'normal-notes',normal)
                        tuplet_spans[nid]=r['tuplet_span'] or r['written']*normal
                    if stop:el(notation(n),'tied',type='stop')
                    if begin:el(notation(n),'tied',type='start')
                    if r.get('repeat_units'):
                        unit=r['repeat_units'][0];el(el(notation(n),'ornaments'),'tremolo',round(math.log2(4/float(unit)))-2,type='single')
                    if ci==0:
                        for typ,number in r.get('slurs',[]):el(notation(n),'slur',type=typ,number=number)
                        for art in r.get('articulations',[]):
                            if art in ('.','|','accent','tenuto','staccatissimo'):el(el(notation(n),'articulations'),{'.':'staccato','|':'staccatissimo'}.get(art,art))
                            elif art in ('trill','turn','mordent','prall'):el(el(notation(n),'ornaments'),{'trill':'trill-mark','prall':'inverted-mordent'}.get(art,art))
                            elif art in ('fermata','shortfermata','longfermata'):el(notation(n),'fermata')
                            else:raise ValueError(('Unknown articulation',art,filename,nid))
                    event=dict(id=nid,part=pi,measure=mi+1,beat=float(beat),duration=float(duration),voice=r['voice'],staff=1,
                        source_file=r['source_file'],source_line=r['source_line'],source_measure=mi+1,source_note=ordinal,source_part=f'P{pi+1}')
                    if 'fermata'in r.get('articulations',[]):event['fermata']=True
                    if pitch:
                        event.update(pitch=pitch['pitch'],written_pitch=pitch['pitch'],transpose=0,tie_stop=stop,tie_start=begin,tremolo=bool(r.get('repeat_units')),chord=ci>0,grace=r['grace'])
                        if r.get('repeat_units'):
                            unit=r['repeat_units'][0]
                            # LilyPond's numeric :32 is an explicit rate, unlike
                            # an ambiguous generic three-stroke MusicXML roll.
                            event['repeat_unit_beats']=float(unit)
                        events.append(event)
                    else:event['whole']=r['whole'];rests.append(event)
                cursor+=duration
            covered=start
            for a,b in sorted(coverage):
                if a>covered:raise ValueError(('Gap in bar',filename,mi+1,covered,a))
                covered=max(covered,b)
            if covered!=finish:raise ValueError(('Incomplete XML measure',filename,mi+1,covered,finish))
            if mi==config['bars']-1:el(el(measure,'barline',location='right'),'bar-style','light-heavy')
        if pending:raise ValueError(('Unclosed ties',filename,pending))
        # Verovio needs explicit tuplet boundaries as well as the timing ratio.
        # Respect the source's tupletSpannerDuration, including mixed values
        # and unreduced 6:4 groups. Refuse incomplete groups.
        voices=defaultdict(list)
        for n in part.findall('measure/note'):
            if n.find('chord') is None:voices[n.findtext('voice','1')].append(n)
        for notes in voices.values():
            group=[];signature=None;elapsed=F(0)
            for n in notes+[None]:
                tm=n.find('time-modification') if n is not None else None
                sig=(tm.findtext('actual-notes'),tm.findtext('normal-notes'),tuplet_spans[n.get('id')]) if tm is not None else None
                if group and sig!=signature:raise ValueError(('Incomplete tuplet group',filename,[x.get('id') for x in group]))
                if sig:
                    group.append(n);signature=sig
                    elapsed+=F(int(n.findtext('duration')),DIVISIONS)
                    if elapsed>sig[2]:raise ValueError(('Tuplet span overflow',filename,n.get('id')))
                    if elapsed==sig[2]:
                        el(notation(group[0]),'tuplet',type='start',number=1,bracket='no')
                        el(notation(group[-1]),'tuplet',type='stop',number=1)
                        group=[];signature=None;elapsed=F(0)
    E.indent(score);(assets/'source-score.musicxml').write_bytes(E.tostring(score,encoding='utf-8',xml_declaration=True))
    def serial(x):return float(x) if isinstance(x,F) else x
    report=dict(parts=reports,bars=config['bars'],source_notes=len(events),grace_notes=sum(e.get('grace',False) for e in events),original_source_unchanged=True)
    for name,obj in [('source-events.json',events),('rests.json',rests),('piece.json',config),('import-report.json',report)]:
        (assets/name).write_text(json.dumps(obj,indent=2,default=serial)+'\n')
    return report
