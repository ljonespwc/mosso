"""Complete Summer I/II against independent published notation playback."""
from pathlib import Path
from collections import Counter
import hashlib,json,sys,tempfile,unittest,zipfile
ROOT=Path(__file__).resolve().parents[2];SOURCE=Path(__file__).parent
sys.path[:0]=[str(SOURCE),str(ROOT/'source/vivaldi-winter')]
from adapter_summer_movements import import_score
from test_winter import midi_tracks,source_spans

class SummerMovements(unittest.TestCase):
    def test_original_sources_and_recordings_preserved(self):
        p=json.loads((SOURCE/'remaining-movements-provenance.json').read_text())
        for name,digest in p['sha256'].items():self.assertEqual(hashlib.sha256((SOURCE/name).read_bytes()).hexdigest(),digest,name)
        for m in [1,2]:
            d=SOURCE/f'movement-{m}';p=json.loads((d/'recording-provenance.json').read_text())
            self.assertEqual(hashlib.sha256((d/p['original']).read_bytes()).hexdigest(),p['sha256'])
    def test_every_part_matches_reference_with_written_graces_preserved(self):
        with tempfile.TemporaryDirectory()as tmp,zipfile.ZipFile(SOURCE/'reference/summer-mids.zip')as z:
            for m,midi in [(1,'summer-score.mid'),(2,'summer-score-1.mid')]:
                cfg=json.loads((SOURCE/f'movement-{m}/recipe.json').read_text())['piece'];dst=Path(tmp)/str(m)
                import_score(dst,SOURCE,cfg);es=json.loads((dst/'assets/source-events.json').read_text());spans=source_spans(es)
                self.assertTrue(all(e['source_file'] and e['source_line'] for e in es))
                self.assertEqual({e['part']for e in es},set(range(5)))
                tracks=midi_tracks(z.read(midi))
                if m==1:
                    graces=[e for e in es if e.get('grace')];self.assertEqual(len(graces),4)
                    self.assertEqual(cfg['bar_beats'][-1],315);self.assertEqual(cfg['bar_beats'][-1]-cfg['bar_beats'][-2],4.5)
                    # Published MIDI steals time from the preceding note for
                    # four written grace notes. Keep zero-duration notation
                    # instead: do not copy those synthesized performance times.
                    ref=tracks[0][1]
                    for g in graces:
                        prior=next(n for n in spans[0] if abs(n[0]+n[1]-g['beat'])<1e-6)
                        shortened=next(n for n in ref if n[0]==prior[0] and n[2]==prior[2])
                        ornament=next(n for n in ref if prior[0]<n[0]<g['beat'] and n[2]==g['pitch'])
                        self.assertLess(shortened[1],prior[1]);ref.remove(shortened);ref.remove(ornament);ref.append(prior)
                else:
                    self.assertIn((75.75,12.25,79),spans[0])
                    self.assertFalse(next(e for e in es if e['id']=='n1m22i1')['tie_start'])
                    self.assertTrue(next(e for e in es if e['id']=='n1m22i1')['tie_stop'])
                for pi,(name,ref)in enumerate(tracks):self.assertEqual(Counter(spans[pi]),Counter(ref),f'Movement{m}, {name}')

if __name__=='__main__':unittest.main(verbosity=2)
