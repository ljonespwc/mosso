"""Regression checks for source fidelity, exact expansion and attack behavior."""
import unittest,copy,json,xml.etree.ElementTree as E
from pathlib import Path
from collections import defaultdict,Counter
from fractions import Fraction
from expand_repetitions import expand_note,expand_score
from motion import attack_envelope,particle_paths
A=Path(__file__).parent/'assets'

def fixture(duration=2,unit=.5):
 note=E.fromstring(f'<note id="example"><pitch><step>B</step><alter>-1</alter><octave>5</octave></pitch><duration>{int(duration*8)}</duration><voice>1</voice><type>half</type><accidental>flat</accidental><notations><ornaments><tremolo type="single">1</tremolo></ornaments></notations></note>')
 event={'id':'example','part':0,'measure':1,'beat':8.,'duration':duration,'pitch':82,'tremolo':True,'tie_stop':False,'repeat_unit_beats':unit}
 return note,event

class Interpretation(unittest.TestCase):
 def test_half_note_eighths(self):
  n,e=fixture();before=E.tostring(n);original=copy.deepcopy(e);pairs=expand_note(n,e,8)
  self.assertEqual(len(pairs),4);self.assertEqual(E.tostring(n),before);self.assertEqual(e,original)
  self.assertEqual([v['beat'] for _,v in pairs],[8.,8.5,9.,9.5])
  self.assertEqual([v['duration'] for _,v in pairs],[.5]*4)
  self.assertEqual([v['attack'] for _,v in pairs],[True]*4)
  self.assertEqual([v['source_id'] for _,v in pairs],['example']*4)
  self.assertEqual([n.findtext('beam') for n,_ in pairs],['begin','continue','continue','end'])
  self.assertEqual([n.findtext('accidental') for n,_ in pairs],['flat',None,None,None])
  self.assertTrue(all(n.find('.//tremolo') is None for n,_ in pairs))
 def test_quarter_note_sixteenths(self):
  n,e=fixture(1,.25);pairs=expand_note(n,e,8)
  self.assertEqual(len(pairs),4)
  self.assertTrue(all(n.findtext('type')=='16th' and len(n.findall('beam'))==2 for n,_ in pairs))
 def test_unknown_tremolo_rate_stays_written(self):
  n,e=fixture();del e['repeat_unit_beats'];n.find('.//tremolo').set('type','unmeasured')
  pairs=expand_note(n,e,8)
  self.assertEqual(len(pairs),1);self.assertEqual(E.tostring(pairs[0][0]),E.tostring(n))
 def test_tied_continuation_does_not_hit(self):
  n,e=fixture();del e['repeat_unit_beats'];e['tie_stop']=True
  self.assertFalse(expand_note(n,e,8)[0][1]['attack'])
 def test_measured_ties_remain_only_on_boundary_subdivisions(self):
  n,e=fixture();e.update(tie_stop=True,tie_start=True)
  for kind in ('stop','start'):
   E.SubElement(n,'tie',type=kind);E.SubElement(n.find('notations'),'tied',type=kind)
  pairs=expand_note(n,e,8)
  self.assertEqual([v['attack'] for _,v in pairs],[False,True,True,True])
  self.assertEqual([v['tie_stop'] for _,v in pairs],[True,False,False,False])
  self.assertEqual([v['tie_start'] for _,v in pairs],[False,False,False,True])
  for tag in ('tie','notations/tied'):
   self.assertEqual([[t.get('type') for t in n.findall(tag)] for n,_ in pairs],[['stop'],[],[],['start']])
 def test_repeated_chord_pitches_share_each_onset(self):
  n,e=fixture();tail=copy.deepcopy(n);tail.set('id','upper');tail.insert(0,E.Element('chord'))
  tail.find('pitch/octave').text='6';tail.find('notations/ornaments').remove(tail.find('.//tremolo'))
  t=dict(e,id='upper',pitch=94,chord=True);del t['repeat_unit_beats']
  source=E.fromstring('<score-partwise><part><measure><attributes><divisions>8</divisions></attributes></measure></part></score-partwise>')
  measure=source.find('.//measure');measure.extend([n,tail])
  display,events,groups=expand_score(source,[e,t]);notes=display.findall('.//note')
  self.assertEqual([(v['beat'],v['pitch']) for v in events],[(b,p) for b in (8,8.5,9,9.5) for p in (82,94)])
  self.assertEqual([n.find('chord') is not None for n in notes],[False,True]*4)
  self.assertEqual(sum(int(n.findtext('duration')) for n in notes if n.find('chord') is None),16)
  self.assertEqual(groups[0]['source_ids'],['example','upper'])
 def test_invalid_subdivisions_rejected(self):
  for unit in [0,-.5,.3,.0625]:
   with self.subTest(unit=unit),self.assertRaises(ValueError):
    n,e=fixture(unit=unit);expand_note(n,e,8)
  n,e=fixture();e['duration']=1
  with self.assertRaises(ValueError):expand_note(n,e,8)
 def test_no_guessed_chord_tie_tuplet_or_unmeasured_expansion(self):
  for tag in ['chord','tie','time-modification']:
   n,e=fixture();E.SubElement(n,tag)
   with self.subTest(tag=tag),self.assertRaises(ValueError):expand_note(n,e,8)
  n,e=fixture();n.find('.//tremolo').set('type','unmeasured')
  with self.assertRaises(ValueError):expand_note(n,e,8)
 def test_attack_feedback_is_short_and_seek_stable(self):
  self.assertEqual(attack_envelope(-.01),0);self.assertEqual(attack_envelope(.24),0)
  self.assertGreater(attack_envelope(0),attack_envelope(.08))
  self.assertGreater(attack_envelope(.08),attack_envelope(.16))
  self.assertEqual(particle_paths('n1',.12),particle_paths('n1',.12))
  self.assertNotEqual(particle_paths('n1',.12),particle_paths('n2',.12))
  self.assertEqual(particle_paths('n1',-.1),[]);self.assertEqual(particle_paths('n1',.27),[])
 def test_all_eight_parts_preserve_pitch_and_coverage(self):
  source=E.parse(A/'source-score.musicxml').getroot();before=E.tostring(source)
  original=json.loads((A/'source-events.json').read_text());display,events,groups=expand_score(source,original)
  self.assertEqual(E.tostring(source),before)
  self.assertEqual(len(original),1120);self.assertEqual(len(events),1426);self.assertEqual(len(groups),102)
  self.assertEqual(sum(g['count'] for g in groups),408)
  self.assertEqual(len({e['id'] for e in events}),1426)
  self.assertEqual(sum(not e['attack'] for e in events),8)
  by_source=defaultdict(list)
  for ev in events:by_source[ev['source_id']].append(ev)
  self.assertEqual(set(by_source),{e['id'] for e in original})
  for old in original:
   new=by_source[old['id']];cursor=Fraction(str(old['beat']))
   for e in new:
    self.assertEqual(e['pitch'],old['pitch']);self.assertEqual(e['part'],old['part'])
    self.assertEqual(Fraction(str(e['beat'])),cursor);cursor+=Fraction(str(e['duration']))
   self.assertEqual(cursor,Fraction(str(old['beat']))+Fraction(str(old['duration'])))
   self.assertEqual(len(new),4 if old.get('repeat_unit_beats') else 1)
  for p in range(4):
   for m in range(43,48):
    phrase=[e for e in events if e['part']==p and e['measure']==m]
    self.assertEqual(len(phrase),8)
    self.assertTrue(all(e['duration']==.5 and e['attack'] for e in phrase))
  self.assertEqual(len(display.findall('.//tremolo')),0)
  self.assertEqual(len(source.findall('.//tremolo')),102)
  for part in display.findall('part'):
   self.assertEqual(len(part.findall('measure')),51)
   for measure in part.findall('measure'):
    self.assertEqual(sum(int(n.findtext('duration')) for n in measure.findall('note') if n.find('chord') is None),32)

if __name__=='__main__':unittest.main(verbosity=2)
