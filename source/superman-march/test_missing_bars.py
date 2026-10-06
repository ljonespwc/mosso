"""Bounded integrity tests for the three independently read printed measures."""
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import re
import unittest

HERE = Path(__file__).resolve().parent
DATA = json.loads((HERE / 'missing-printed-bars.json').read_text())
PARTS = {part['id']: part for part in DATA['parts']}
DURATION = {'w': Fraction(4), 'h': Fraction(2), 'q': Fraction(1), 'e': Fraction(1, 2), 's': Fraction(1, 4)}
TOKEN = re.compile(r'^(R|U|[A-G](?:b|#)?-?\d+):([whqes])(\.)?$')


def duration(token):
    match = TOKEN.fullmatch(token)
    if not match:
        raise ValueError(f'Invalid explicit source token: {token}')
    return DURATION[match[2]] * (Fraction(3, 2) if match[3] else 1)


def event_duration(event):
    chord = event if isinstance(event, list) else [event]
    values = [duration(token) for token in chord]
    if not values or len(set(values)) != 1:
        raise ValueError(f'Unequal/empty chord: {event}')
    return values[0]


def m(part, bar):
    return next(x for x in PARTS[part]['measures'] if x['bar'] == bar)


class MissingBarsTests(unittest.TestCase):
    def test_bar22_appended_suffixes_finish_the_printed_meter(self):
        corrections = json.loads((HERE / 'source-corrections.json').read_text())
        count = 0
        for part in corrections['parts']:
            for bar in part['measures']:
                self.assertEqual((bar['bar'], bar['braille_bar']), (22, 19))
                self.assertEqual(bar['operation'], 'append_missing_ending')
                onset = Fraction(bar['onset_local_quarters'])
                for staff in bar.get('staves', [bar]):
                    length = sum((event_duration(e) for e in staff['notes']), Fraction())
                    self.assertEqual(length, Fraction(3, 2))
                    self.assertEqual(onset + length, 6)
                    self.assertEqual(staff['notes'][1:], ['R:e', 'R:e'])
                    count += 1
        self.assertEqual(count, 9)
        corrections_by_id = {p['id']: p['measures'][0] for p in corrections['parts']}
        self.assertEqual(corrections_by_id['cym']['ties'], [[1, 'stop']])
        self.assertEqual(corrections_by_id['cl1']['notes'][0], 'F#5:e')
        self.assertEqual(corrections_by_id['pno']['staves'][0]['active_octave_shift_semitones'], 12)
        self.assertEqual(corrections_by_id['pno']['verified_unchanged_lower_staff']['notes'][0], 'D5:e')

    def test_unchanged_printed_source(self):
        self.assertEqual(hashlib.sha256((HERE / DATA['source_file']).read_bytes()).hexdigest(), DATA['source_sha256'])

    def test_complete_individual_player_inventory(self):
        expected = 'picc fl1 fl2 ob1 ob2 cl1 cl2 bcl bsn1 bsn2 hn1 hn2 hn3 hn4 tpt1 tpt2 tpt3 tpt4 tbn1 tbn2 btbn tuba timp sdr cym glk pno hp vln1 vln2 vla vc db'.split()
        self.assertEqual(set(PARTS), set(expected))
        self.assertEqual(len(DATA['parts']), 33)
        for part in PARTS.values():
            self.assertEqual([v['bar'] for v in part['measures']], [9, 10, 17])

    def test_all_106_staff_bars_have_exact_local_and_common_lengths(self):
        staff_bars = 0
        for part in PARTS.values():
            for bar in part['measures']:
                self.assertEqual(bar['meter'], [12, 8])
                for staff in bar.get('staves', [bar]):
                    with self.subTest(part=part['id'], bar=bar['bar'], staff=staff.get('staff', 1)):
                        length = sum((event_duration(e) for e in staff['notes']), Fraction())
                        self.assertEqual(length, 6)
                        self.assertEqual(length * Fraction(2, 3), 4)
                        staff_bars += 1
        self.assertEqual(staff_bars, 106)

    def test_every_measure_has_a_printed_address(self):
        for part in PARTS.values():
            for bar in part['measures']:
                self.assertEqual(bar['pdf_page'], 4 if bar['bar'] in [9, 10] else 6)
                self.assertEqual(bar['system'], 1)
                self.assertEqual(bar['measure_column'], 3 if bar['bar'] == 10 else 2)

    def test_articulations_and_beams_address_existing_events(self):
        for part in PARTS.values():
            for bar in part['measures']:
                for staff in bar.get('staves', [bar]):
                    count = len(staff['notes'])
                    for key in ['articulations', 'slurs', 'ties', 'wedges', 'dynamics', 'glissandi']:
                        for record in staff.get(key, []):
                            self.assertTrue(1 <= record[0] <= count, (part['id'], bar['bar'], key, record))
                    for start, end in staff.get('beams', []):
                        self.assertTrue(1 <= start < end <= count)
                    self.assertNotIn('ties', staff, 'No printed ties occur in these three bars; curves are slurs or open resonance marks.')

    def test_independent_player_pitch_fixtures(self):
        expected = {'cl1': 'E6', 'cl2': 'D6', 'hn1': 'D5', 'hn2': 'G4', 'hn3': 'D5', 'hn4': 'A4', 'tpt3': 'A4', 'tpt4': 'E4', 'tbn1': 'D4', 'tbn2': 'C4'}
        for part, pitch in expected.items():
            self.assertEqual(m(part, 17)['notes'][0], pitch + ':e.')
        self.assertEqual(m('tpt1', 17)['notes'], ['R:w.'])
        self.assertEqual(m('tpt2', 17)['notes'], ['R:w.'])

    def test_multi_staff_and_percussion_semantics(self):
        self.assertEqual(len(m('vla', 17)['staves']), 2)
        self.assertEqual(m('vla', 17)['staves'][0]['notes'][0], ['D4:e.', 'G4:e.'])
        self.assertEqual(m('vla', 17)['staves'][1]['notes'][0], ['G3:e.', 'C4:e.'])
        self.assertEqual(m('pno', 17)['staves'][1]['clef'], {'sign': 'G', 'line': 2})
        self.assertEqual(m('pno', 17)['staves'][1]['notes'][0], 'G4:e.')
        self.assertEqual(m('hp', 17)['staves'][0]['notes'], ['G6:q', 'R:e', 'R:q.', 'R:h.'])
        for part in ['sdr', 'cym']:
            bar = m(part, 17)
            self.assertEqual(bar['measure_repeat_from'], 16)
            self.assertTrue(bar['unpitched'])
            self.assertTrue(all(t.startswith(('U:', 'R:')) for t in bar['notes']))

    def test_cello_repeated_pitch_curves_are_slurs(self):
        for part in ['vc', 'db']:
            for bar in [9, 10]:
                value = m(part, bar)
                self.assertEqual(value['slurs'], [[1, 'start', 1], [2, 'stop', 1], [4, 'start', 2], [5, 'stop', 2], [11, 'start', 3], [12, 'stop', 3]])
                self.assertNotIn('ties', value)
        self.assertEqual(m('timp', 9)['notes'], ['C3:q.', 'C3:q.', 'R:q.', 'C3:q.'])
        self.assertEqual(m('timp', 10)['notes'], ['C3:e', 'R:e', 'R:e', 'C3:q.', 'R:q.', 'C3:q.'])


if __name__ == '__main__':
    unittest.main()
