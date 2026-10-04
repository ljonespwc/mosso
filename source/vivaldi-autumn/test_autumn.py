"""Independent source coverage regressions for all three Autumn movements."""
from pathlib import Path
import collections
import hashlib
import json
import sys
import tempfile
import unittest
import zipfile
import xml.etree.ElementTree as E

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(ROOT.parents[1]/'app/tools'))
from adapter_autumn import import_score
from midi_reference import midi
from prepare_piece import validate_source

class AutumnSourceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory()
        cls.assets={}
        for m in [1,2,3]:
            p=Path(cls.tmp.name)/str(m)
            piece=json.loads((ROOT/f'recipe-{m}.json').read_text())['piece']
            import_score(p,ROOT,piece)
            validate_source(p/'assets',piece)
            cls.assets[m]=p/'assets'
    @classmethod
    def tearDownClass(cls):cls.tmp.cleanup()

    def test_original_archives_and_lilypond_unchanged(self):
        provenance=json.loads((ROOT/'provenance.json').read_text())
        for name,digest in provenance['sha256'].items():
            self.assertEqual(hashlib.sha256((ROOT/name).read_bytes()).hexdigest(),digest,name)
        with zipfile.ZipFile(ROOT/'reference/autumn-lys.zip') as archive:
            for name in archive.namelist():
                if name.endswith('.ly'):
                    self.assertEqual(archive.read(name),(ROOT/'lilypond'/Path(name).name).read_bytes(),name)

    def test_all_fifteen_parts_match_published_midi(self):
        files={1:'autumn-score.mid',2:'autumn-score-1.mid',3:'autumn-score-2.mid'}
        signature=lambda e:(round(e[0]*384),round(e[1]*384),e[2])
        with zipfile.ZipFile(ROOT/'reference/autumn-mids.zip') as archive:
            for m,name in files.items():
                notes=json.loads((self.assets[m]/'source-events.json').read_text())
                ref=[t for t in midi(archive.read(name)) if t['notes']]
                self.assertEqual(len(ref),5)
                for pi,track in enumerate(ref):
                    converted=[];pending={}
                    for e in sorted((e for e in notes if e['part']==pi),key=lambda e:e['beat']):
                        key=e['voice'],e['pitch']
                        if e['tie_stop']:
                            note=pending.pop(key);note[1]+=e['duration']
                        else:
                            note=[e['beat'],e['duration'],e['pitch']];converted.append(note)
                        if e['tie_start']:pending[key]=note
                    self.assertFalse(pending)
                    self.assertEqual(collections.Counter(map(signature,converted)),collections.Counter(map(signature,track['notes'])),(m,pi))

    def test_complete_separate_parts_and_source_addresses(self):
        for m,bars in [(1,115),(2,45),(3,157)]:
            score=E.parse(self.assets[m]/'source-score.musicxml')
            self.assertEqual(len(score.findall('part')),5)
            self.assertTrue(all(len(p.findall('measure'))==bars for p in score.findall('part')))
            notes=json.loads((self.assets[m]/'source-events.json').read_text())
            self.assertEqual({e['part'] for e in notes},set(range(5)))
            self.assertTrue(all((ROOT/'lilypond'/e['source_file']).is_file() and e['source_line']>0 for e in notes))

    def test_explicit_tremolo_rate_and_no_trill_guesses(self):
        notes=json.loads((self.assets[3]/'source-events.json').read_text())
        tremolos=[e for e in notes if e['tremolo']]
        self.assertEqual(len(tremolos),36)
        self.assertEqual({e['repeat_unit_beats'] for e in tremolos},{.125})
        score=E.parse(self.assets[1]/'source-score.musicxml')
        self.assertEqual(len(score.findall('.//trill-mark')),8)
        self.assertFalse(any('repeat_unit_beats'in e for e in json.loads((self.assets[1]/'source-events.json').read_text())))

if __name__=='__main__':unittest.main()
