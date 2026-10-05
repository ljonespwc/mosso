"""Complete finale, documented source corrections, and real unpitched notation."""
from pathlib import Path
from collections import defaultdict
from fractions import Fraction
import json
import sys
import tempfile
import unittest
import xml.etree.ElementTree as E
import numpy as np
from prepare_piece import load_recipe, validate_source
from prepare_notation import expand_score
from align_score import score_features

ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'source/dvorak-symphony-9'
sys.path.insert(0,str(SOURCE))
import adapter_dvorak


class Dvorak(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp=tempfile.TemporaryDirectory()
        cls.destination=Path(cls.temp.name)
        cls.piece=load_recipe(SOURCE/'recipe.json')[0]['piece']
        cls.original=(SOURCE/'Dvorak_Op95_4.musicxml').read_bytes()
        adapter_dvorak.validate(cls.piece)
        adapter_dvorak.import_score(cls.destination,SOURCE,cls.piece)
        cls.assets=cls.destination/'assets'
        cls.events=json.loads((cls.assets/'source-events.json').read_text())
        cls.xml=E.parse(cls.assets/'source-score.musicxml').getroot()
        cls.display,cls.played,cls.groups=expand_score(cls.xml,cls.events)

    @classmethod
    def tearDownClass(cls):cls.temp.cleanup()

    def test_complete_independent_parts_and_original_preserved(self):
        report=validate_source(self.assets,self.piece)
        self.assertEqual((report['parts'],report['bars']),(24,348))
        self.assertEqual(self.original,(SOURCE/'Dvorak_Op95_4.musicxml').read_bytes())
        self.assertEqual({e['part'] for e in self.events},set(range(24)))
        for pi,p in enumerate(self.xml.findall('part')):
            self.assertEqual(len(p.findall('measure')),348)
            self.assertTrue(all(e['source_part']==f'P{pi+1}' for e in self.events if e['part']==pi))

    def test_printed_timpani_octaves_and_no_invented_roll_attacks(self):
        drums=[n for n in self.played if n['part']==17]
        self.assertEqual(set(n['pitch'] for n in drums),{43,47,50,51,52})
        self.assertTrue(any(n['tremolo'] for n in drums))
        self.assertTrue(all(n['repetition_count']==1 for n in drums))
        opening=next(n for n in drums if n['measure']==9)
        self.assertEqual((opening['pitch'],opening['duration']),(47,4))

    def test_shared_flute_trill_is_one_written_note_per_player(self):
        for pi in (0,1):
            notes=[n for n in self.played if n['part']==pi and n['measure']==91]
            self.assertEqual(len(notes),1)
            self.assertEqual((notes[0]['pitch'],notes[0]['duration']),(86,4))
            source=self.display.findall('part')[pi].findall('measure')[90]
            self.assertIsNotNone(source.find('note/notations/ornaments/trill-mark'))

    def test_cymbal_tie_is_one_attack_without_fake_pitch(self):
        notes=[n for n in self.played if n['part']==18]
        self.assertEqual([n['measure'] for n in notes],[64,65,66])
        self.assertEqual([n['attack'] for n in notes],[True,False,False])
        self.assertTrue(all(n['unpitched'] and n['pitch'] is None and n['written_pitch'] is None for n in notes))
        self.assertEqual(sum(n['duration'] for n in notes),7)
        features,beats=score_features(notes,1392,np.arange(24,101))
        self.assertEqual(np.count_nonzero(features),0)
        # Unpitched staff placement is independently validated, not ignored.
        changed=json.loads((self.assets/'source-events.json').read_text())
        next(n for n in changed if n['part']==18)['pitch']=60
        bad=self.destination/'bad';bad.mkdir()
        (bad/'source-score.musicxml').write_bytes(E.tostring(self.xml))
        (bad/'source-events.json').write_text(json.dumps(changed))
        (bad/'rests.json').write_bytes((self.assets/'rests.json').read_bytes())
        with self.assertRaisesRegex(ValueError,'fabricated pitch'):validate_source(bad,self.piece)

    def test_repetitions_preserve_each_source_interval(self):
        grouped=defaultdict(list)
        for note in self.played:grouped[note['source_id']].append(note)
        self.assertEqual(set(grouped),{n['id'] for n in self.events})
        for old in self.events:
            cursor=Fraction(str(old['beat']))
            for note in grouped[old['id']]:
                self.assertAlmostEqual(note['beat'],float(cursor),places=8)
                self.assertEqual(note['pitch'],old['pitch'])
                cursor+=Fraction(str(note['duration']))
            self.assertAlmostEqual(float(cursor),old['beat']+old['duration'],places=8)
        eighths=json.loads((self.assets/'import-report.json').read_text())['measuredEighthShorthand']
        self.assertEqual(len(eighths),584)
        for nid in eighths:
            self.assertEqual(len(grouped[nid]),2)
            self.assertTrue(all(n['duration']==.25 for n in grouped[nid]))


if __name__=='__main__':unittest.main(verbosity=2)
