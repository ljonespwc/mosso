"""Real-edition checks for independent winds and the piano grand staff."""
from collections import defaultdict
from pathlib import Path
import hashlib
import json
import sys
import tempfile
import unittest
import xml.etree.ElementTree as E

from prepare_piece import validate_source
from prepare_notation import prepare
from prepare_assets import staff_layout
ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'source/mozart-piano-concerto-21'
sys.path.insert(0,str(SOURCE))
from adapter_mozart import import_score


class Mozart(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp=tempfile.TemporaryDirectory();cls.dest=Path(cls.temp.name)
        cls.piece=json.loads((SOURCE/'recipe.json').read_text())['piece']
        import_score(cls.dest,SOURCE,cls.piece)
        cls.assets=cls.dest/'assets'
        (cls.assets/'piece.json').write_text(json.dumps(cls.piece))
        cls.events=json.loads((cls.assets/'source-events.json').read_text())
        cls.xml=E.parse(cls.assets/'source-score.musicxml').getroot()
        prepare(cls.assets)
        cls.played=json.loads((cls.assets/'score-events.json').read_text())

    @classmethod
    def tearDownClass(cls):cls.temp.cleanup()

    def test_complete_source_and_individual_instruments(self):
        report=validate_source(self.assets,self.piece)
        self.assertEqual((report['parts'],report['bars']),(13,104))
        self.assertEqual([p['name'] for p in self.piece['parts'][1:7]],
            ['Oboe I','Oboe II','Bassoon I','Bassoon II','Horn I','Horn II'])
        self.assertEqual(hashlib.sha256((SOURCE/'Mozart_K467_2.mxl').read_bytes()).hexdigest(),
            '17f303a05c98f1c937d7279dcb55e9234a3121545163266d35fc60dbe04cb5df')

    def test_independent_winds_match_complete_conversion_events(self):
        manifest=json.loads((SOURCE/'winds/conversion.json').read_text())
        for part,item in enumerate(manifest['parts'],1):
            actual=[]
            for n in self.events:
                if n['part']!=part:continue
                ties=('continue' if n['tie_start'] and n['tie_stop'] else
                      'start' if n['tie_start'] else 'stop' if n['tie_stop'] else None)
                actual.append([n['measure'],n['beat']-(n['measure']-1)*4,n['duration'],n['pitch'],ties])
            self.assertEqual(len(actual),item['notes'])
            for found,want in zip(actual,item['events']):
                self.assertEqual((found[0],found[3:]),(want[0],want[3:]))
                self.assertAlmostEqual(found[1],want[1]);self.assertAlmostEqual(found[2],want[2])
        for a,b in [(1,2),(3,4),(5,6)]:
            # Independent pitches and rests; no duplicated combined row.
            self.assertNotEqual([(n['beat'],n['pitch']) for n in self.events if n['part']==a],
                                [(n['beat'],n['pitch']) for n in self.events if n['part']==b])
        self.assertTrue(all(n['pitch']==n['written_pitch']-7 for n in self.events if n['part'] in (5,6)))
        self.assertEqual(sum(bool(n.get('grace')) for n in self.events if 1<=n['part']<=6),7)

    def test_piano_keeps_staff_voice_and_its_two_initial_clefs(self):
        piano=[n for n in self.events if n['part']==7 and not n.get('grace')]
        self.assertEqual({(n['staff'],n['voice']) for n in piano},{(1,'1'),(2,'5'),(2,'6')})
        self.assertEqual([min(n['measure'] for n in piano if n['staff']==s) for s in (1,2)],[24,23])
        display=E.parse(self.assets/'display.musicxml').getroot().findall('part')[7]
        self.assertEqual([(c.get('number'),c.findtext('sign')) for c in display.findall('measure/attributes/clef')],[('1','G'),('2','F')])
        self.assertGreater(len(self.xml.findall('part')[7].findall('measure/attributes/clef')),2)
        starts=defaultdict(set)
        for n in piano:starts[n['beat']].add(n['staff'])
        self.assertTrue(any(staves=={1,2} for staves in starts.values()))

    def test_hidden_playback_is_omitted_without_inventing_trill_attacks(self):
        self.assertFalse(self.xml.findall('.//note[@print-object="no"]'))
        self.assertTrue(self.xml.findall('.//trill-mark'))
        self.assertTrue(self.xml.findall('.//turn'))
        self.assertTrue([n for n in self.events if len(n.get('source_notes',[]))>1])
        self.assertTrue(all(n['grace'] for n in self.events if n['part']==7 and n['voice']=='2'))
        self.assertTrue(all(not n['attack'] for n in self.played if n.get('grace')))

    def test_reviewed_pitch_corrections_stay_traceable_to_original_notes(self):
        for part,bar,ordinal,pitch in [(7,66,3,75),(7,87,12,46),(8,40,2,64),
                                       (9,19,2,65),(9,19,3,65),(9,19,4,67)]:
            note=next(n for n in self.events if (n['part'],n['measure'],n['source_note'])==(part,bar,ordinal))
            self.assertEqual(note['written_pitch'],pitch)

    def test_measured_tuplets_preserve_duration_pitch_staff_and_trace(self):
        groups=defaultdict(list)
        for n in self.played:groups[n['source_id']].append(n)
        count=0
        for old in self.events:
            if old.get('repeat_unit_beats')!='1/3':continue
            count+=1;notes=groups[old['id']]
            self.assertAlmostEqual(sum(n['duration'] for n in notes),old['duration'])
            for i,n in enumerate(notes):
                self.assertAlmostEqual(n['beat'],old['beat']+i/3)
                self.assertEqual((n['pitch'],n['staff'],n['voice'],n['source_note']),
                                 (old['pitch'],old['staff'],old['voice'],old['source_note']))
        self.assertGreater(count,0)

    def test_geometry_has_thirteen_instruments_and_fourteen_staves(self):
        staves,lane,centers,bounds=staff_layout(self.piece['parts'])
        self.assertEqual((len(bounds),len(staves)),(13,14))
        self.assertEqual(staves[7:9],[(7,1),(7,2)])
        self.assertAlmostEqual(bounds[7][1]-bounds[7][0],lane*2)
        self.assertAlmostEqual(sum(bounds[7])/2,sum(centers[7:9])/2)
        for count in (8,18):
            _,pitch,cy,blocks=staff_layout([{'clef':'G'}]*count)
            for i in range(count):
                self.assertAlmostEqual(cy[i],183+(992-183)/count*(i+.5))
                self.assertAlmostEqual(sum(blocks[i])/2,cy[i])


if __name__=='__main__':unittest.main(verbosity=2)
