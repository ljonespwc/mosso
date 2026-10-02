"""Complete-finale source coverage and independent MusicXML timing checks."""
from pathlib import Path
from collections import Counter, defaultdict
import contextlib
import io
import json
import tempfile
import unittest
import xml.etree.ElementTree as E

from import_finale import write_score
from expand_repetitions import expand_score


class CompleteFinale(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        with contextlib.redirect_stdout(io.StringIO()): write_score(Path(cls.temp.name))
        assets = Path(cls.temp.name)/'assets'
        cls.source = E.parse(assets/'source-score.musicxml').getroot()
        cls.events = json.loads((assets/'source-events.json').read_text())
        cls.rests = json.loads((assets/'rests.json').read_text())
        cls.display, cls.played, cls.groups = expand_score(cls.source,cls.events)

    @classmethod
    def tearDownClass(cls): cls.temp.cleanup()

    def test_every_bar_and_part_present(self):
        self.assertEqual(len(self.source.findall('part')),8)
        for part in self.source.findall('part'):
            self.assertEqual([int(m.get('number')) for m in part.findall('measure')],list(range(1,430)))
            self.assertEqual(part.findall('measure')[-1].findtext('barline/bar-style'),'light-heavy')

    def test_xml_timing_matches_events_including_polyphony_and_graces(self):
        expected = {e['id']:e for e in self.events+self.rests}
        seen = set()
        for pi,part in enumerate(self.source.findall('part')):
            divisions = None
            for mi,measure in enumerate(part.findall('measure')):
                divisions = int(measure.findtext('attributes/divisions',divisions))
                cursor = mi*4; onset = cursor
                for node in measure:
                    duration = int(node.findtext('duration','0'))/divisions
                    if node.tag=='backup': cursor-=duration
                    elif node.tag=='forward': cursor+=duration
                    elif node.tag=='note':
                        if node.find('chord') is None: onset=cursor
                        event=expected[node.get('id')];seen.add(event['id'])
                        self.assertEqual((onset,duration,pi),(event['beat'],event['duration'],event['part']))
                        if node.find('pitch') is not None:
                            p=node.find('pitch');pitch=(int(p.findtext('octave'))+1)*12+{'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}[p.findtext('step')]+int(p.findtext('alter','0'))
                            self.assertEqual(pitch,event['pitch'])
                        if node.find('chord') is None: cursor+=duration
        self.assertEqual(seen,set(expected))

    def test_all_derived_events_trace_to_source_and_preserve_coverage(self):
        by_source=defaultdict(list)
        for e in self.played: by_source[e['source_id']].append(e)
        self.assertEqual(set(by_source),{e['id'] for e in self.events})
        self.assertEqual(len({e['id'] for e in self.played}),len(self.played))
        for old in self.events:
            new=by_source[old['id']];cursor=old['beat']
            for e in new:
                self.assertEqual(e['beat'],cursor);cursor+=e['duration']
                self.assertEqual((e['pitch'],e['part'],e['source_file'],e['source_line']),
                                 (old['pitch'],old['part'],old['source_file'],old['source_line']))
            self.assertEqual(cursor,old['beat']+old['duration'])
        self.assertEqual(len(self.played),10910)
        self.assertEqual(len(self.groups),368)

    def test_graces_and_trills_do_not_invent_attacks(self):
        graces=[e for e in self.played if e['grace']]
        self.assertEqual(len(graces),44)
        self.assertTrue(all(e['duration']==0 and not e['attack'] for e in graces))
        self.assertTrue(all(not e['attack'] for e in self.played if e['tie_stop']))
        self.assertEqual(len(self.source.findall('.//trill-mark')),35)
        self.assertEqual(len(self.source.findall('.//delayed-turn')),2)
        self.assertEqual(len(self.display.findall('.//trill-mark')),35)
        self.assertEqual(Counter(n.text for n in self.source.findall('.//accidental-mark')),
                         Counter({'flat':5,'natural':3}))

    def test_explicit_alternation_is_fully_expanded(self):
        alternations=[e for e in self.events if e.get('alternation')]
        self.assertEqual(len(alternations),48)
        groups=defaultdict(list)
        for e in alternations:groups[(e['source_file'],e['source_line'],int(e['beat']//2))].append(e)
        self.assertEqual(len(groups),6)
        for group in groups.values():
            self.assertEqual(len(group),8)
            self.assertTrue(all(e['duration']==.25 for e in group))
            self.assertEqual([e['pitch'] for e in group],[e['pitch'] for e in group[:2]]*4)


if __name__=='__main__':unittest.main(verbosity=2)
