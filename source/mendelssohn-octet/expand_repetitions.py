"""Expand explicitly measured note/chord repeats, independent of work or part count.

The importer must supply repeat_unit_beats from explicit source notation. This layer
does not guess a rhythm from an ornament name or from the mixed audio.
"""
from pathlib import Path
from fractions import Fraction
import copy,json,xml.etree.ElementTree as E
import numpy as np

TYPES={Fraction(1,2):'eighth',Fraction(1,4):'16th',Fraction(1,8):'32nd',Fraction(1,16):'64th'}
def expand_note(note,event,divisions):
 unit=event.get('repeat_unit_beats')
 if unit is None:
  return [(copy.deepcopy(note),dict(event,source_id=event['id'],repetition_index=0,repetition_count=1,attack=not event.get('tie_stop',False) and not event.get('grace',False)))]
 ornament=note.find('./notations/ornaments/tremolo')
 if ornament is None or ornament.get('type','single')!='single':
  raise ValueError('An explicit repeat rate requires measured single-note notation: '+event['id'])
 if note.find('chord') is not None:
  raise ValueError('Chord tails need grouped expansion: '+event['id'])
 if any(t.get('type') not in ('start','stop') for t in note.findall('tie')+note.findall('./notations/tied')):
  raise ValueError('Unsupported tie on measured repeat: '+event['id'])
 unit=Fraction(str(unit));duration=Fraction(str(event['duration']))
 tm=note.find('time-modification')
 if tm is not None and (tm.find('normal-notes') is None or tm.find('actual-notes') is None):
  raise ValueError('A measured tuplet requires an explicit ratio: '+event['id'])
 ratio=Fraction(int(note.findtext('time-modification/normal-notes','1')),int(note.findtext('time-modification/actual-notes','1')))
 nominal=unit/ratio
 if unit<=0 or duration<=0 or Fraction(note.findtext('duration'))/divisions!=duration:
  raise ValueError('Repeat needs positive units and matching source durations: '+event['id'])
 count=duration/unit
 if nominal not in TYPES or count.denominator!=1 or count<1 or (unit*divisions).denominator!=1:
  raise ValueError('Repeat subdivision does not exactly cover the source duration: '+event['id'])
 count=int(count);results=[]
 for i in range(count):
  n=copy.deepcopy(note);nid=f'{event["id"]}r{i+1}';n.set('id',nid)
  n.find('duration').text=str(int(unit*divisions));n.find('type').text=TYPES[nominal]
  tm=n.find('time-modification')
  if tm is not None:
   tm.find('actual-notes').text=str(ratio.denominator);tm.find('normal-notes').text=str(ratio.numerator)
  for tag in ['dot','beam','stem']:
   for child in n.findall(tag):n.remove(child)
  for parent in n.iter():
   for child in list(parent):
    if child.tag in ('tremolo','tuplet'):parent.remove(child)
    # Keep the actual source tie at its boundary, never between repeats.
    elif child.tag in ('tie','tied') and not ((child.get('type')=='stop' and i==0) or (child.get('type')=='start' and i==count-1)):
     parent.remove(child)
  # Redundant accidentals are not copied to every repetition. Pitch spelling stays.
  if i:
   for accidental in n.findall('accidental'):n.remove(accidental)
  for parent in list(n.iter())[::-1]:
   for child in list(parent):
    if child.tag in ['ornaments','notations'] and len(child)==0:parent.remove(child)
  if ratio!=1 and (i%ratio.denominator==0 or (i+1)%ratio.denominator==0):
   notation=n.find('notations')
   if notation is None:notation=E.SubElement(n,'notations')
   E.SubElement(notation,'tuplet',type='start' if i%ratio.denominator==0 else 'stop',bracket='no')
  flags={'eighth':1,'16th':2,'32nd':3,'64th':4}[TYPES[nominal]]
  if count>1:
   for b in range(1,flags+1):
    beam=E.Element('beam',number=str(b));beam.text='begin' if i==0 else 'end' if i==count-1 else 'continue'
    notations=n.find('notations');idx=list(n).index(notations) if notations is not None else len(n);n.insert(idx,beam)
  tied_in=bool(event.get('tie_stop')) and i==0
  ev=dict(event,id=nid,source_id=event['id'],beat=float(Fraction(str(event['beat']))+i*unit),duration=float(unit),tremolo=False,repetition_index=i,repetition_count=count,tie_stop=tied_in,tie_start=bool(event.get('tie_start')) and i==count-1,attack=not tied_in)
  results.append((n,ev))
 return results

def expand_chord(notes,events,divisions):
 """Interleave repetitions by onset, keeping every chord pitch simultaneous."""
 head=events[0];ornament=notes[0].find('./notations/ornaments/tremolo');voices=[]
 for index,(note,event) in enumerate(zip(notes,events)):
  if any(event[key]!=head[key] for key in ('beat','duration','part','measure','voice') if key in head):
   raise ValueError('Measured chord pitches must share timing and voice: '+event['id'])
  if event.get('repeat_unit_beats',head['repeat_unit_beats'])!=head['repeat_unit_beats']:
   raise ValueError('Conflicting measured rates in chord: '+event['id'])
  n=copy.deepcopy(note)
  for chord in n.findall('chord'):n.remove(chord)
  if n.find('./notations/ornaments/tremolo') is None:
   notations=n.find('notations')
   if notations is None:notations=E.SubElement(n,'notations')
   ornaments=notations.find('ornaments')
   if ornaments is None:ornaments=E.SubElement(notations,'ornaments')
   ornaments.append(copy.deepcopy(ornament))
  pairs=expand_note(n,dict(event,repeat_unit_beats=head['repeat_unit_beats']),divisions)
  for n,ev in pairs:
   ev['chord']=index>0
   if index:
    n.insert(0,E.Element('chord'))
    for beam in n.findall('beam'):n.remove(beam)
  voices.append(pairs)
 return [voice[i] for i in range(len(voices[0])) for voice in voices]

def expand_score(source,events):
 display=copy.deepcopy(source);lookup={e['id']:e for e in events};output=[];expanded=[]
 for part in display.findall('part'):
  divisions=None
  for measure in part.findall('measure'):
   attr=measure.find('attributes/divisions')
   if attr is not None:divisions=int(attr.text)
   assert divisions
   processed=set()
   for note in list(measure):
    if note.tag!='note' or note.find('rest') is not None:continue
    if note.get('id') in processed:continue
    source_event=lookup[note.get('id')]
    if source_event.get('repeat_unit_beats') is not None:
     siblings=list(measure);idx=siblings.index(note)
     group=[note]
     for sibling in siblings[idx+1:]:
      if sibling.tag!='note' or sibling.find('chord') is None:break
      group.append(sibling)
     pairs=expand_chord(group,[lookup[n.get('id')] for n in group],divisions) if len(group)>1 else expand_note(note,source_event,divisions)
     for n in group:processed.add(n.get('id'));measure.remove(n)
     for offset,(new_note,ev) in enumerate(pairs):measure.insert(idx+offset,new_note)
     report={'source_id':source_event['id'],'part':source_event['part'],'measure':source_event['measure'],'count':len(pairs)//len(group),'unit_beats':source_event['repeat_unit_beats']}
     if len(group)>1:report['source_ids']=[n.get('id') for n in group]
     expanded.append(report)
    else:pairs=expand_note(note,source_event,divisions)
    output.extend(ev for _,ev in pairs)
 return display,output,expanded

def prepare_visual_score(assets):
 import verovio
 assets=Path(assets);source=E.parse(assets/'source-score.musicxml').getroot();events=json.loads((assets/'source-events.json').read_text())
 display,played,expanded=expand_score(source,events)
 (assets/'excerpt.musicxml').write_bytes(E.tostring(display,encoding='utf-8',xml_declaration=True))
 anchors=json.loads((assets/'alignment.json').read_text());beats=[a['beat'] for a in anchors];times=[a['time'] for a in anchors]
 for ev in played:
  ev['start']=float(np.interp(ev['beat'],beats,times));ev['end']=float(np.interp(ev['beat']+ev['duration'],beats,times))
 (assets/'timed-notes.json').write_text(json.dumps(played,indent=2));(assets/'score-events.json').write_text(json.dumps(played,indent=2))
 report={'source_symbols':len(events),'visual_note_events':len(played),'measured_repeat_groups':len(expanded),'additional_visible_notes':len(played)-len(events),'groups':expanded}
 (assets/'expansion-report.json').write_text(json.dumps(report,indent=2))
 tk=verovio.toolkit();tk.setOptions({'breaks':'none','pageWidth':60000,'pageHeight':5000,'adjustPageHeight':True,'header':'none','footer':'none','svgViewBox':True,'scale':40,'spacingStaff':12,'spacingSystem':0,'mnumInterval':0})
 assert tk.loadFile(str(assets/'excerpt.musicxml'))
 (assets/'continuous.svg').write_text(tk.renderToSVG(1));(assets/'continuous.mei').write_text(tk.getMEI())
 print(f'Expanded {len(expanded)} measured repeat groups into {len(played)} visual notes; {len(played)-len(events)} additional visible notes.',flush=True)

if __name__=='__main__':prepare_visual_score(Path(__file__).parent/'assets')
