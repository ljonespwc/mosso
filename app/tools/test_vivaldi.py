"""Regression coverage for real Vivaldi part ownership, ties, and source repairs."""
from pathlib import Path
import hashlib
import json
import sys
import tempfile
import unittest
import xml.etree.ElementTree as E

from import_musicxml import read_score
from prepare_piece import validate_source

ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'source/vivaldi-summer'
sys.path.insert(0,str(SOURCE))
sys.path.insert(0,str(ROOT/'source/mendelssohn-octet'))
from adapter_vivaldi import import_score
from expand_repetitions import expand_score


class Vivaldi(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp=tempfile.TemporaryDirectory()
        cls.destination=Path(cls.temp.name)
        cls.piece=json.loads((SOURCE/'recipe.json').read_text())['piece']
        import_score(cls.destination,SOURCE,cls.piece)
        cls.assets=cls.destination/'assets'
        cls.events=json.loads((cls.assets/'source-events.json').read_text())
        cls.rests=json.loads((cls.assets/'rests.json').read_text())
        cls.xml=E.parse(cls.assets/'source-score.musicxml').getroot()
        _,cls.played,_=expand_score(cls.xml,cls.events)

    @classmethod
    def tearDownClass(cls):cls.temp.cleanup()

    def test_complete_score_and_preserved_original(self):
        r=validate_source(self.assets,self.piece)
        self.assertEqual((r['parts'],r['bars'],r['events']),(5,130,5423))
        self.assertEqual(hashlib.sha256((SOURCE/'summer-3.mxl').read_bytes()).hexdigest(),
                         '112a0b39f767c204f251e6c01b23fb3089c7547cb9506cc3a5d2119189782ddb')
        self.assertEqual(len(self.events),5172)

    def test_every_note_has_an_original_address_and_only_reviewed_pitches_change(self):
        source=read_score(SOURCE/'summer-3.mxl')
        originals={}
        for part in source.findall('part'):
            for bar,m in enumerate(part.findall('measure'),1):
                for ordinal,n in enumerate(m.findall('note'),1):
                    p=n.find('pitch')
                    if p is None:continue
                    pitch=(int(p.findtext('octave'))+1)*12+dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11)[p.findtext('step')]+int(p.findtext('alter','0'))
                    originals[(part.get('id'),bar,ordinal)]=pitch
        addresses=[(e['source_part'],e['source_measure'],e['source_note']) for e in self.events]
        self.assertEqual(len(set(addresses)),len(self.events))
        self.assertEqual(set(addresses),set(originals))
        changed={(e['source_part'],e['source_measure'],e['source_note']) for e in self.events
                 if originals[(e['source_part'],e['source_measure'],e['source_note'])]!=e['pitch']}
        repairs=json.loads((SOURCE/'notation-corrections.json').read_text())['pitches']
        self.assertEqual(changed,{('P'+str(r['part']),r['bar'],r['note']) for r in repairs})

    def test_double_stops_belong_to_soloist_and_orchestral_violin_rests(self):
        for bar in [51,52,53,54,74,75,76,77,78]:
            solo=[n for n in self.events if n['part']==0 and n['measure']==bar]
            self.assertEqual({n['voice'] for n in solo},{'1','2'})
            self.assertFalse([n for n in self.events if n['part']==1 and n['measure']==bar])
            held=[n for n in solo if n['duration']==3]
            self.assertEqual(len(held),1)
            self.assertEqual(held[0]['source_part'],'P2')
            rest=[n for n in self.rests if n['part']==1 and n['measure']==bar]
            self.assertEqual(len(rest),1)
            self.assertEqual(rest[0]['duration'],3)

    def test_sustained_drone_and_cello_have_one_attack_each(self):
        for part,voice,bars,pitch in [(0,'2',range(51,55),62),(4,'1',range(97,102),50)]:
            notes=[n for n in self.played if n['part']==part and n['voice']==voice and n['measure'] in bars]
            self.assertEqual(len(notes),len(bars))
            self.assertEqual([n['attack'] for n in notes],[True]+[False]*(len(bars)-1))
            self.assertEqual({n['pitch'] for n in notes},{pitch})
        self.assertEqual(sum(n['attack'] for n in self.played),5165)

    def test_opening_metronome_has_a_drawable_symbol_without_an_installed_music_font(self):
        from prepare_notation import prepare
        from prepare_assets import outline_metronome
        (self.assets/'piece.json').write_text(json.dumps(self.piece))
        prepare(self.assets)
        svg=E.parse(self.assets/'continuous.svg').getroot()
        tempo=next(g for g in svg.iter() if g.get('class')=='tempo')
        before=''.join(tempo.itertext())
        self.assertIn('\ueca5',before)
        outline_metronome(tempo)
        self.assertNotIn('\ueca5',''.join(tempo.itertext()))
        self.assertIn('140',''.join(tempo.itertext()))
        self.assertIsNotNone(tempo.find('.//{*}path'))
        # Drawing the actual annotation must succeed without font installation.
        import cairosvg
        svg=E.Element('{http://www.w3.org/2000/svg}svg',viewBox='1000 200 1800 1000')
        svg.append(tempo)
        self.assertGreater(len(cairosvg.svg2png(bytestring=E.tostring(svg))),1000)


if __name__=='__main__':unittest.main(verbosity=2)
