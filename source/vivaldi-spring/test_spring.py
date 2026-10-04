"""Source preservation and independent published-MIDI coverage checks."""
from collections import Counter, defaultdict
from pathlib import Path
import io, json, struct, sys, tempfile, unittest, zipfile, hashlib
ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/'app/tools'), str(Path(__file__).parent)]
from adapter_spring import import_score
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


class SpringTests(unittest.TestCase):
    def test_preserved_inputs(self):
        manifest=json.loads((SOURCE/'provenance.json').read_text())
        for name,sha in manifest['sourceSha256'].items():
            self.assertEqual(hashlib.sha256((SOURCE/name).read_bytes()).hexdigest(),sha,name)
        for record in manifest['recordings']:
            self.assertEqual(hashlib.sha256((SOURCE/record['file']).read_bytes()).hexdigest(),record['sha256'])

    def test_all_source_attacks_match_independent_reference(self):
        with zipfile.ZipFile(SOURCE/'reference/spring-mids.zip') as z,tempfile.TemporaryDirectory() as tmp:
            summary=[]
            for m,bars,mid in [(1,83,'spring-score.mid'),(2,39,'spring-score-1.mid'),(3,89,'spring-score-2.mid')]:
                cfg=json.loads((SOURCE/f'movement-{m}/recipe.json').read_text())['piece'];dst=Path(tmp)/str(m)
                import_score(dst,SOURCE,cfg)
                events=json.loads((dst/'assets/source-events.json').read_text());rests=json.loads((dst/'assets/rests.json').read_text())
                end=cfg.get('bar_beats',[bars*cfg['beats_per_bar']])[-1]
                self.assertTrue(all(e['source_file'] and e['source_line']>0 for e in events+rests))
                self.assertTrue(all(e['beat']+e['duration']<=end+1e-7 for e in events+rests))
                self.assertEqual({e['measure'] for e in events+rests},set(range(1,bars+1)))
                tracks=midi_tracks(z.read(mid));spans=source_spans(events)
                self.assertEqual(len(tracks),4 if m==2 else 5)
                if m==2:
                    self.assertFalse([e for e in events if e['part']==4]);self.assertEqual(len([e for e in rests if e['part']==4]),39)
                for pi,(name,ref) in enumerate(tracks):
                    self.assertEqual(Counter(spans[pi]),Counter(ref),f'Movement {m}, part {pi+1}')
                    summary.append(dict(movement=m,part=pi+1,matchedSpans=len(ref)))
                xml=__import__('xml.etree.ElementTree',fromlist=['ElementTree']).parse(dst/'assets/source-score.musicxml')
                notes={n.get('id'):n for n in xml.findall('.//note')}
                self.assertEqual(len(notes),len(events)+len(rests))
                for e in events:
                    pitch=notes[e['id']].find('pitch');actual=(int(pitch.findtext('octave'))+1)*12+dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11)[pitch.findtext('step')]+int(pitch.findtext('alter','0'))
                    self.assertEqual(e['pitch'],actual)
            print('All 14 sounding reference tracks match every pitch, onset, and tied duration; the fifteenth track is correctly tacet.')

if __name__=='__main__':unittest.main()
