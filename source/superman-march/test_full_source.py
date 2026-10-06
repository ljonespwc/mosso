"""Bounded source/engraving gates; not a substitute for full listening review."""
from pathlib import Path
from fractions import Fraction as F
from copy import deepcopy
import argparse,gzip,hashlib,json,sys,unittest,xml.etree.ElementTree as E
HERE=Path(__file__).resolve().parent
from prepare_full_source import ties
ARGS=argparse.ArgumentParser();ARGS.add_argument('--assets',type=Path);OPTS,REST=ARGS.parse_known_args()

class FullSourceTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.data=json.loads(gzip.decompress((HERE/'structured-score.json.gz').read_bytes()))
  cls.parts={p['id']:p for p in cls.data['parts']}
  cls.xml=E.parse(HERE/'superman-march.musicxml').getroot()
 def notes(self,p,b):return [n for v in self.parts[p]['measures'][b-1]['voices']for n in v]
 def test_complete_exact_coverage(self):
  self.assertEqual(len(self.parts),35);self.assertEqual(sum(p['staves']for p in self.parts.values()),37)
  for p in self.parts.values():
   self.assertEqual([m['number']for m in p['measures']],list(range(1,125)))
   for m in p['measures']:
    for v in m['voices']:self.assertEqual(max(F(n['start'])+F(n['duration'])for n in v),F(*m['meter']))
 def test_source_hash(self):
  status=json.loads((HERE/'full-source-status.json').read_text())
  self.assertEqual(hashlib.sha256((HERE/'superman-march.musicxml').read_bytes()).hexdigest(),status['source_xml_sha256'])
 def test_real_ties(self):self.assertEqual(ties(deepcopy(self.data)),[])
 def test_restored_printed_bars(self):
  for p in self.parts.values():
   for b in (9,10,17):self.assertTrue(all(n['source']=='printed'for n in self.notes(p['id'],b)))
 def test_printed_closing_strings(self):
  # Conductor31 and individual string parts: sustain from122 beat3 through123.
  for p in ('vln1','vln2','vla','vc','db'):
   for b in (121,122,123,124):self.assertFalse(any(n.get('tremolo')for n in self.notes(p,b)))
   ns=[n for n in self.notes(p,123)if not n.get('rest')]
   self.assertTrue(any(n.get('fermata')for n in ns))
   self.assertTrue(all(F(n['duration'])==F(3,2)for n in ns))
  # Cello119 upper divisi is one moving pitch at a time, not inherited chords.
  upper=self.parts['vc']['measures'][118]['voices'][0]
  self.assertEqual(len(upper),12);self.assertFalse(any(n.get('chord')for n in upper))
  self.assertEqual([(n['step'],n['octave'])for n in self.notes('vc',123)],[(4,2)])
 def test_measured_eighth_slashes(self):
  # ViolinI PDF127: eleven slashed eighths after the opening octave at119;
  # twelve at120. The closing sign must not carry into121.
  for b,count in ((119,11),(120,12)):
   ns=[n for n in self.notes('vln1',b)if n.get('tremolo')and not n.get('chordIndex')]
   self.assertEqual(len(ns),count)
   self.assertTrue(all(n['tremolo']=={'strokes':1,'type':'single'}for n in ns))
 def test_independent_cello_chord_fixture(self):
  # PDF139 bar118: combined upper/lower divisi; independently read from print.
  ns=self.notes('vc',118)
  for at,expected in [(F(0),[(2,4,0),(0,4,0),(4,3,0)]),
                      (F(3,16),[(1,4,0),(5,3,0),(3,3,1)]),
                      (F(5,4),[(2,4,0),(1,4,0),(1,3,0)]),
                      (F(11,8),[(3,4,1),(1,4,0),(1,3,0)])]:
   actual=[(n['step'],n['octave'],n.get('alter',0))for n in ns if F(n['start'])==at and not n.get('rest')]
   self.assertEqual(actual,expected)
 def test_harp_glissandi_serialization(self):
  hp=self.xml.find("part[@id='P-hp']");starts=hp.findall(".//glissando[@type='start']");stops=hp.findall(".//glissando[@type='stop']")
  self.assertEqual(len(starts),21);self.assertEqual(len(stops),21)
  for b in (34,104):
   kinds=[g.get('type')for g in hp.find(f"measure[@number='{b}']").iter('glissando')]
   self.assertEqual(kinds,['start','stop'])
 def test_all_noteheads(self):
  if OPTS.assets is None:self.skipTest('Supply --assets to check a complete engraving')
  events=json.loads((OPTS.assets/'score-events.json').read_text());svg=E.parse(OPTS.assets/'continuous.svg').getroot()
  ids={n.get('id'):n for n in svg.iter()if n.get('id')}
  missing=[]
  for event in events:
   n=ids.get(event['id'])
   if n is None or not any('notehead'in g.get('class','').split()and any(x.tag.endswith('use')for x in g.iter())for g in n.iter()):missing.append(event['id'])
  self.assertEqual(missing,[])

if __name__=='__main__':unittest.main(argv=[sys.argv[0]]+REST)
