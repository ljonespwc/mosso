"""Expand explicitly measured single-note repeats, independent of work or part count.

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
 if note.find('chord') is not None or note.find('tie') is not None or note.find('time-modification') is not None:
  raise ValueError('Repeating chords, tied repeats and tuplets need dedicated interpretation: '+event['id'])
 unit=Fraction(str(unit));duration=Fraction(str(event['duration']))
 if unit<=0 or duration<=0 or Fraction(note.findtext('duration'))/divisions!=duration:
  raise ValueError('Repeat needs positive units and matching source durations: '+event['id'])
 count=duration/unit
 if unit not in TYPES or count.denominator!=1 or count<1 or (unit*divisions).denominator!=1:
  raise ValueError('Repeat subdivision does not exactly cover the source duration: '+event['id'])
 count=int(count);results=[]
 for i in range(count):
  n=copy.deepcopy(note);nid=f'{event["id"]}r{i+1}';n.set('id',nid)
  n.find('duration').text=str(int(unit*divisions));n.find('type').text=TYPES[unit]
  for tag in ['dot','beam','stem']:
   for child in n.findall(tag):n.remove(child)
  for parent in n.iter():
   for child in list(parent):
    if child.tag=='tremolo':parent.remove(child)
  # Redundant accidentals are not copied to every repetition. Pitch spelling stays.
  if i:
   for accidental in n.findall('accidental'):n.remove(accidental)
  for parent in list(n.iter())[::-1]:
   for child in list(parent):
    if child.tag in ['ornaments','notations'] and len(child)==0:parent.remove(child)
  flags={'eighth':1,'16th':2,'32nd':3,'64th':4}[TYPES[unit]]
  if count>1:
   for b in range(1,flags+1):
    beam=E.Element('beam',number=str(b));beam.text='begin' if i==0 else 'end' if i==count-1 else 'continue'
    notations=n.find('notations');idx=list(n).index(notations) if notations is not None else len(n);n.insert(idx,beam)
  ev=dict(event,id=nid,source_id=event['id'],beat=float(Fraction(str(event['beat']))+i*unit),duration=float(unit),tremolo=False,repetition_index=i,repetition_count=count,attack=True)
  results.append((n,ev))
 return results

def expand_score(source,events):
 display=copy.deepcopy(source);lookup={e['id']:e for e in events};output=[];expanded=[]
 for part in display.findall('part'):
  divisions=None
  for measure in part.findall('measure'):
   attr=measure.find('attributes/divisions')
   if attr is not None:divisions=int(attr.text)
   assert divisions
   for note in list(measure):
    if note.tag!='note' or note.find('rest') is not None:continue
    source_event=lookup[note.get('id')]
    pairs=expand_note(note,source_event,divisions)
    # A repeated chord head would otherwise be interleaved at the wrong time.
    if source_event.get('repeat_unit_beats') is not None:
     siblings=list(measure);idx=siblings.index(note)
     if idx+1<len(siblings) and siblings[idx+1].tag=='note' and siblings[idx+1].find('chord') is not None:
      raise ValueError('Measured chord repeat requires grouped expansion')
     measure.remove(note)
     for offset,(new_note,ev) in enumerate(pairs):measure.insert(idx+offset,new_note)
     expanded.append({'source_id':source_event['id'],'part':source_event['part'],'measure':source_event['measure'],'count':len(pairs),'unit_beats':source_event['repeat_unit_beats']})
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
