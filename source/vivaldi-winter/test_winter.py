"""Source preservation and independent published-MIDI coverage checks."""
from collections import Counter, defaultdict
from pathlib import Path
import io, json, struct, sys, tempfile, unittest, zipfile, hashlib
ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/'app/tools'), str(Path(__file__).parent)]
from adapter_winter import import_score, validate
SOURCE = Path(__file__).parent


def midi_tracks(data):
    f = io.BytesIO(data)
    assert f.read(4) == b'MThd'
    header = f.read(int.from_bytes(f.read(4), 'big'))
    fmt, count, ppq = struct.unpack('>HHH', header)
    assert not ppq & 0x8000
    def varint(t):
        n = 0
        while True:
            b = t.read(1)[0]; n = (n << 7) | (b & 127)
            if b < 128: return n
    output = []
    for _ in range(count):
        assert f.read(4) == b'MTrk'
        t = io.BytesIO(f.read(int.from_bytes(f.read(4), 'big')))
        tick = 0; status = None; active = defaultdict(list); notes = []; name = ''
        while t.tell() < len(t.getvalue()):
            tick += varint(t); b = t.read(1)[0]
            if b < 128:
                assert status is not None
                t.seek(-1, 1); b = status
            if b == 255:
                kind = t.read(1)[0]; v = t.read(varint(t))
                if kind == 3: name = v.decode(errors='replace')
                continue
            if b in (240, 247): t.read(varint(t)); continue
            status = b; kind = b & 240; ch = b & 15
            v = t.read(1 if kind in (192, 208) else 2)
            if kind == 144 and v[1]: active[(ch, v[0])].append(tick)
            elif kind == 128 or kind == 144:
                key = (ch, v[0])
                if active[key]:
                    start = active[key].pop(0)
                    notes.append((round(start/ppq, 6), round((tick-start)/ppq, 6), v[0]))
        assert not any(active.values())
        if notes: output.append((name, notes))
    return output


def source_spans(events):
    result = defaultdict(list); held = {}
    for e in sorted(events, key=lambda e: (e['beat'], e['part'], e['voice'])):
        if e.get('grace'): continue
        key = (e['part'], e['voice'], e['pitch']); unit = e.get('repeat_unit_beats')
        if e['tie_stop']:
            prior = held[key]; prior[1] += e['duration']
            if not e['tie_start']: result[e['part']].append(tuple(prior)); del held[key]
        elif e['tie_start']: held[key] = [e['beat'], e['duration'], e['pitch']]
        else: result[e['part']].append((e['beat'], e['duration'], e['pitch']))
    assert not held
    return {part: [(round(t,6),round(d,6),pitch) for t,d,pitch in spans] for part,spans in result.items()}


class WinterTests(unittest.TestCase):
    def test_recipes_require_generated_beams(self):
        for movement in (1, 2, 3):
            cfg = json.loads((SOURCE/f'movement-{movement}/recipe.json').read_text())['piece']
            validate(cfg)
            with self.assertRaisesRegex(ValueError, 'beam generation'):
                validate(dict(cfg, preserve_beams=True))

    def test_preserved_inputs(self):
        p = json.loads((SOURCE/'provenance.json').read_text())
        for name, digest in p['sha256'].items():
            self.assertEqual(hashlib.sha256((SOURCE/name).read_bytes()).hexdigest(), digest, name)

    def test_complete_imports_and_reference_midi(self):
        with zipfile.ZipFile(SOURCE/'reference/winter-mids.zip') as z, tempfile.TemporaryDirectory() as tmp:
            summary = []
            for movement, bars, midi in [(1, 63, 'winter-score.mid'), (2, 18, 'winter-score-1.mid'), (3, 153, 'winter-score-2.mid')]:
                cfg = json.loads((SOURCE/f'movement-{movement}/recipe.json').read_text())['piece']
                dst = Path(tmp)/str(movement); import_score(dst, SOURCE, cfg)
                events = json.loads((dst/'assets/source-events.json').read_text())
                rests = json.loads((dst/'assets/rests.json').read_text())
                self.assertEqual({e['part'] for e in events}, set(range(5)))
                self.assertTrue(all(e.get('source_file') and e.get('source_line') for e in events+rests))
                self.assertTrue(all(e['beat']+e['duration'] <= bars*cfg['beats_per_bar'] for e in events+rests))
                measured = [e for e in events if 'repeat_unit_beats' in e]
                self.assertEqual(len(measured), 46 if movement == 1 else 0)
                self.assertTrue(all(e['repeat_unit_beats'] == 0.125 for e in measured))
                tracks = midi_tracks(z.read(midi)); spans = source_spans(events)
                self.assertEqual(len(tracks), 5)
                for pi, (name, ref) in enumerate(tracks):
                    imported = Counter(spans[pi]); reference = Counter(ref)
                    self.assertEqual(imported, reference, f'Movement {movement}, part {pi+1}')
                    summary.append(dict(movement=movement, part=pi+1, name=name,
                        reference=len(ref), imported=sum(imported.values()),
                        only_imported=list((imported-reference).elements()),
                        only_reference=list((reference-imported).elements())))
            report = ROOT/'scratch/four-seasons/winter/midi-comparison.json'
            report.parent.mkdir(parents=True, exist_ok=True)
            report.write_text(json.dumps(summary, indent=2)+'\n')
            print('All 15 independent published MIDI tracks match onset, duration, and pitch exactly after six-decimal rounding.')

if __name__ == '__main__': unittest.main()
