"""Source-reading fixtures and exact timing checks for the nine-bar pilot."""
import copy
import argparse
from fractions import Fraction as F
from pathlib import Path
import subprocess
import sys
import unittest
import xml.etree.ElementTree as E

from prepare_pilot import DIVISIONS, HERE, load_source, make_xml, parse_note, pulse_events

PROOF_DIR = HERE.parents[1]/'scratch/film-repertoire-readiness/superman-pilot/build-v3'

class SupermanPilot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load_source()
        cls.events = pulse_events(cls.data)
        cls.by_id = {e['id']: e for e in cls.events}

    def event(self, part, bar, note):
        return self.by_id[f'sm-{part}-b{bar}-n{note}']

    def test_original_pdf_identity_and_coverage(self):
        from pypdf import PdfReader
        pdf = PdfReader(HERE / self.data['source_file'])
        self.assertEqual(len(pdf.pages), 143)
        self.assertEqual(self.data['scope'], dict(first_bar=41, last_bar=49, shared_pulses_per_bar=4))
        self.assertEqual([p['id'] for p in self.data['parts']], ['flute1', 'horn1'])
        self.assertEqual(len(self.by_id), 117)
        self.assertEqual(sum(e['attack'] for e in self.events), 84)

    def test_local_meter_changes_match_printed_horn_part(self):
        horn = self.data['parts'][1]['measures']
        self.assertEqual([(m['bar'], m['meter']) for m in horn],
            [(41,[12,8]), (42,[12,8]), (43,[4,4]), (44,[4,4]),
             (45,[4,4]), (46,[4,4]), (47,[4,4]), (48,[4,4]), (49,[12,8])])
        # The earlier inventory's statement that Horn I changes at 35 was wrong.
        self.assertTrue(all(e['pulses_per_local_quarter'] == '2/3'
                            for e in self.events if e['part'] == 'flute1'))

    def test_critical_pitch_readings_and_accidental_carry(self):
        # Re-read from the scanned staff lines, including the final A-flat in 48.
        self.assertEqual([self.event('flute1', 41, i)['written_pitch'] for i in range(1,5)], [72,74,86,74])
        self.assertEqual(self.event('flute1',42,1)['written_pitch'], 68)  # A-flat4, not B-flat4.
        self.assertEqual(self.event('flute1',42,4)['written_pitch'], 91)  # G6, four ledger lines.
        self.assertEqual([self.event('flute1',48,i)['written_pitch'] for i in range(4,21)],
                         [72,74,75,77,79,80,82,84,82,80,79,77,75,74,72,77,80])
        self.assertEqual([self.event('horn1',46,i)['written_pitch'] for i in [1,3,4,5,6,8,9,10]],
                         [76,72,69,74,74,67,67,67])
        self.assertEqual(self.event('horn1',45,6)['sounding_pitch'], 71)  # F-sharp5 minus perfect fifth.
        self.assertEqual(self.event('horn1',43,1)['sounding_pitch'], 62)  # written A4 -> D4.

    def test_all_measures_end_together_in_shared_pulses(self):
        for part in ['flute1','horn1']:
            for bar in range(41,50):
                stream = [e for e in self.events if e['part']==part and e['source_measure']==bar]
                self.assertEqual(F(stream[0]['pulse_onset']), (bar-41)*4)
                self.assertEqual(sum(F(e['pulse_duration']) for e in stream), 4)
                self.assertEqual(F(stream[-1]['pulse_onset'])+F(stream[-1]['pulse_duration']), (bar-40)*4)
        # Compound eighths and explicit simple-time triplets share the same pulse.
        for flute_index, horn_index in [(10,5),(12,7)]:
            self.assertEqual(self.event('flute1',44,flute_index)['pulse_onset'],
                             self.event('horn1',44,horn_index)['pulse_onset'])
        self.assertEqual(self.event('flute1',44,2)['pulse_onset'], '13')
        self.assertEqual(self.event('horn1',44,4)['pulse_onset'], '13')

    def test_true_tuplets_retain_exact_notated_and_pulse_values(self):
        for index in range(4,18):
            event = self.event('flute1',48,index)
            self.assertEqual(event['local_duration'], '3/14')
            self.assertEqual(event['pulse_duration'], '1/7')
        self.assertEqual([self.event('horn1',46,i)['local_duration'] for i in range(1,5)],
                         ['1/3','1/6','1/6','1/3'])
        self.assertEqual(sum(F(self.event('horn1',46,i)['pulse_duration']) for i in range(1,5)), 1)

    def test_real_ties_suppress_only_their_continuation_attacks(self):
        stops = {(e['part'],e['source_measure'],e['source_note']) for e in self.events if e['tie_stop']}
        self.assertEqual(stops, {('flute1',42,8),('flute1',46,1),('flute1',48,1),('flute1',49,5),
                                ('horn1',45,5),('horn1',46,6),('horn1',48,5)})
        self.assertTrue(all(not e['attack'] for e in self.events if e['rest'] or e['tie_stop']))
        self.assertTrue(self.event('horn1',43,2)['attack'])  # Slur stop is a fresh note, not a tie.
        self.assertEqual(F(self.event('flute1',45,1)['pulse_duration']) +
                         F(self.event('flute1',46,1)['pulse_duration']), F(13,3))

    def test_source_musicxml_preserves_local_durations_and_addresses(self):
        root = make_xml(self.data)
        seen = set()
        for part in root.findall('part'):
            for measure in part.findall('measure'):
                total = F(0)
                for node in measure.findall('note'):
                    event = self.by_id[node.get('id')]
                    seen.add(node.get('id'))
                    duration = F(node.findtext('duration'))/DIVISIONS
                    self.assertEqual(duration, F(event['local_duration']))
                    total += duration
                    self.assertEqual(int(measure.get('number')), event['source_measure'])
                    self.assertEqual(part.get('id'), 'P-'+event['part'])
                    if not event['rest']:
                        pitch = node.find('pitch')
                        midi = (int(pitch.findtext('octave'))+1)*12 + dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11)[pitch.findtext('step')] + int(pitch.findtext('alter','0'))
                        self.assertEqual(midi, event['written_pitch'])
                expected = 4 if part.get('id') == 'P-horn1' and 43 <= int(measure.get('number')) <= 48 else 6
                self.assertEqual(total, expected)
        self.assertEqual(seen, set(self.by_id))
        self.assertEqual(root.findtext("part[@id='P-horn1']/measure/attributes/transpose/chromatic"), '-7')
        self.assertEqual(root.find(".//note[@id='sm-flute1-b48-n20']/accidental"), None)

    def test_rejects_incomplete_bar_and_broken_tie(self):
        bad = copy.deepcopy(self.data)
        bad['parts'][0]['measures'][0]['notes'].pop()
        with self.assertRaisesRegex(ValueError, 'flute1 bar 41'):
            pulse_events(bad)
        bad = copy.deepcopy(self.data)
        bad['parts'][0]['measures'][5]['notes'][0] = 'D6:e'
        with self.assertRaisesRegex(ValueError, 'Unmatched or non-contiguous tie'):
            pulse_events(bad)

    def test_rendered_source_note_coverage_when_build_exists(self):
        out = PROOF_DIR
        if not (out/'source-flute1-1.svg').exists():
            self.skipTest('Run prepare_pilot.py first for actual engraving coverage')
        for part in ['flute1','horn1']:
            note_ids = set()
            for file in out.glob(f'source-{part}-*.svg'):
                svg = E.parse(file).getroot()
                note_ids.update(n.get('id') for n in svg.iter() if n.get('class') == 'note')
            self.assertEqual(note_ids, {e['id'] for e in self.events if e['part']==part and not e['rest']})

    def test_cli_rejects_production_or_nonempty_output(self):
        for destination, expected in [(HERE.parents[1]/'app', 'new directory under scratch/'),
                                       (HERE.parents[1]/'scratch', 'new directory under scratch/'),
                                       (PROOF_DIR, 'new or empty output directory')]:
            if destination == PROOF_DIR and not PROOF_DIR.exists():
                continue
            result = subprocess.run([sys.executable, str(HERE/'prepare_pilot.py'), '--output', str(destination)],
                                    capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(expected, result.stderr)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--proof-dir', type=Path, default=PROOF_DIR)
    args, remaining = parser.parse_known_args()
    PROOF_DIR = args.proof_dir.resolve()
    unittest.main(argv=[sys.argv[0], *remaining], verbosity=2)
