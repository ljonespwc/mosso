"""Real-edition regression checks for the new transposing orchestral import."""
from pathlib import Path
from copy import deepcopy
from collections import defaultdict
from fractions import Fraction
import hashlib
import json
import tempfile
import sys
import unittest
import xml.etree.ElementTree as E

from import_musicxml import import_score, read_score
from prepare_piece import validate_source, load_recipe

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT/'source/beethoven-symphony-5'
sys.path.insert(0,str(ROOT/'source/mendelssohn-octet'))
from expand_repetitions import expand_score


class MusicXML(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.destination = Path(cls.temp.name)
        cls.piece = json.loads((SOURCE/'recipe.json').read_text())['piece']
        cls.original = (SOURCE/'Beethoven_Op.67_1.mxl').read_bytes()
        cls.events, cls.rests = import_score(SOURCE/'Beethoven_Op.67_1.mxl',
            [m-1 for m in cls.piece['source_measures']], cls.destination, cls.piece)
        cls.assets = cls.destination/'assets'
        cls.xml = E.parse(cls.assets/'source-score.musicxml').getroot()
        cls.display, cls.played, cls.groups = expand_score(cls.xml,cls.events)

    @classmethod
    def tearDownClass(cls): cls.temp.cleanup()

    def test_full_source_and_all_parts_survive_import(self):
        report = validate_source(self.assets, self.piece)
        self.assertEqual((report['parts'],report['bars'],report['events']), (18,626,18971))
        self.assertEqual(self.original, (SOURCE/'Beethoven_Op.67_1.mxl').read_bytes())
        self.assertEqual(hashlib.sha256(self.original).hexdigest(),
                         '62b72bb1ab6ea50f6ed6ba4be990164722f720b85b7148e033f754a8b34906e2')

    def test_transposing_instruments_keep_notation_and_sounding_pitches(self):
        for part, interval in [(4,-2),(5,-2),(8,-9),(9,-9),(17,-12),(2,0)]:
            notes = [n for n in self.events if n['part']==part]
            self.assertTrue(notes)
            self.assertTrue(all(n['pitch']-n['written_pitch']==interval for n in notes))
        self.assertEqual(min(n['pitch'] for n in self.events),26)

    def test_repeat_has_unique_ids_and_identical_musical_content(self):
        for part in range(18):
            a = [n for n in self.events if n['part']==part and n['measure']<=124]
            b = [n for n in self.events if n['part']==part and 125<=n['measure']<=248]
            self.assertEqual(len(a),len(b))
            for first,second in zip(a,b):
                self.assertNotEqual(first['id'],second['id'])
                self.assertEqual(first['source_measure'],second['source_measure'])
                self.assertEqual(first['pitch'],second['pitch'])
                self.assertEqual(first['duration'],second['duration'])
                self.assertEqual(first['beat']+248,second['beat'])

    def test_cadenza_extends_one_bar_without_shifting_later_notation(self):
        oboe = [n for n in self.events if n['part']==2 and n['source_measure']==268]
        self.assertEqual([n['pitch'] for n in oboe],[79,77,75,74,75,74,72,74,77,75,74])
        self.assertEqual((oboe[0]['beat'],oboe[-1]['beat']+oboe[-1]['duration']), (782,792))
        next_bar = [n for n in self.events+self.rests if n['measure']==393]
        self.assertEqual(min(n['beat'] for n in next_bar),792)
        self.assertEqual(self.piece['bar_beats'][-1],1260)

    def test_measured_ties_preserve_the_continuation_then_repeat(self):
        tied = [n for n in self.events if n['tie_stop'] and n['tremolo']]
        self.assertTrue(tied)
        by_source = defaultdict(list)
        for n in self.played: by_source[n['source_id']].append(n)
        for n in tied:
            repeated = by_source[n['id']]
            self.assertEqual(len(repeated),4)
            self.assertEqual([r['attack'] for r in repeated],[False,True,True,True])
            self.assertEqual([r['tie_stop'] for r in repeated],[True,False,False,False])

    def test_every_expanded_pitch_exactly_covers_its_source_duration(self):
        by_source = defaultdict(list)
        for n in self.played: by_source[n['source_id']].append(n)
        self.assertEqual(set(by_source),{n['id'] for n in self.events})
        self.assertEqual(len({n['id'] for n in self.played}),len(self.played))
        for old in self.events:
            cursor = Fraction(str(old['beat']))
            for n in by_source[old['id']]:
                self.assertEqual(n['pitch'],old['pitch'])
                self.assertEqual(Fraction(str(n['beat'])),cursor)
                cursor += Fraction(str(n['duration']))
            self.assertEqual(cursor,Fraction(str(old['beat']))+Fraction(str(old['duration'])))
        self.assertEqual(len(self.groups),217)
        # Validate the engraved XML cursor, source spelling and sounding pitches
        # against expanded events too: chord tails must not advance the cursor.
        expanded = self.destination/'expanded';expanded.mkdir(exist_ok=True)
        (expanded/'source-score.musicxml').write_bytes(E.tostring(self.display))
        (expanded/'source-events.json').write_text(json.dumps(self.played))
        (expanded/'rests.json').write_text(json.dumps(self.rests))
        validate_source(expanded,self.piece)

    def test_free_roll_and_trills_stay_written(self):
        xml = self.xml
        self.assertTrue(xml.findall('.//fermata'))
        self.assertTrue(xml.findall('.//trill-mark'))
        self.assertTrue(xml.findall('.//tied'))
        self.assertFalse(xml.findall('.//lyric'))
        self.assertFalse(xml.findall('.//repeat'))
        retained = self.display.findall('.//tremolo')
        self.assertEqual(len(retained),1)
        self.assertEqual(retained[0].text,'4')
        self.assertEqual(len(self.display.findall('.//trill-mark')),len(xml.findall('.//trill-mark')))

    def test_bad_cadenza_boundary_stops_import(self):
        bad = deepcopy(self.piece)
        bad.pop('bar_beats')
        with self.assertRaisesRegex(ValueError,'Incomplete measure 268'):
            import_score(SOURCE/'Beethoven_Op.67_1.mxl', [m-1 for m in bad['source_measures']],
                         self.destination/'invalid',bad)


if __name__ == '__main__': unittest.main(verbosity=2)
