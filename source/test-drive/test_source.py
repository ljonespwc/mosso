"""Real acquired-file coverage and conservative source-only preparation tests."""
from pathlib import Path
import hashlib
import json
import tempfile
import unittest
import xml.etree.ElementTree as E
import prepare_source as prep
import adapter_test_drive as adapter
from notation_corrections import apply_corrections
import copy


class TestDriveSource(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        base = prep.ROOT / 'scratch/test-drive-tests'
        base.mkdir(parents=True, exist_ok=True)
        cls.temp = tempfile.TemporaryDirectory(dir=base)
        cls.output = Path(cls.temp.name) / 'review'
        cls.report = prep.prepare(cls.output)
        cls.original, cls.piece, cls.roster = prep.inspect_source()
        cls.events = json.loads((cls.output / 'assets/source-events.json').read_text())
        cls.rests = json.loads((cls.output / 'assets/rests.json').read_text())

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def test_source_preserved_and_all_bars_present(self):
        self.assertEqual(hashlib.sha256(prep.SOURCE.read_bytes()).hexdigest(), prep.SHA256)
        self.assertEqual((len(self.piece['parts']), self.piece['bars']), (36, 71))
        self.assertEqual(sum(len(p.get('staff_clefs', [p['clef']])) for p in self.piece['parts']), 38)
        self.assertEqual((len(self.events), len(self.rests)), (7811, 2002))

    def test_every_original_note_has_exactly_one_source_reference(self):
        parts = {p.get('id'): p for p in self.original.findall('part')}
        seen = set()
        for event in self.events + self.rests:
            key = (event['source_part'], event['source_measure'], event['source_note'])
            self.assertNotIn(key, seen)
            seen.add(key)
            note = parts[key[0]].findall('measure')[key[1] - 1].findall('note')[key[2] - 1]
            self.assertEqual(event['voice'], note.findtext('voice', '1'))
            self.assertEqual(event['staff'], int(note.findtext('staff', '1')))
        self.assertEqual(len(seen), len(self.original.findall('part/measure/note')))

    def test_source_groups_remain_unresolved_not_fake_individuals(self):
        grouped = [p for p in self.roster if p['playerAssignment'] == 'unresolved-combined-staff']
        self.assertEqual({p['sourcePart'] for p in grouped}, set(prep.GROUPED))
        self.assertTrue(all(p['independentPlayerMap'] is None for p in self.roster))
        self.assertFalse(self.report['listeningPreview'])
        self.assertEqual(self.report['scoreCorrections'], [])

    def test_unpitched_notes_do_not_receive_fictional_pitch(self):
        percussion = [e for e in self.events if e.get('unpitched')]
        self.assertEqual(len(percussion), 1001)
        self.assertTrue(all(e['pitch'] is None and e['written_pitch'] is None for e in percussion))
        self.assertTrue(all(e['display_step'] and e['display_octave'] for e in percussion))

    def test_ambiguous_woodwind_notes_remain_unchanged(self):
        excerpt = prep.source_excerpt(self.original, ['P1', 'P2', 'P3'], 39, 44)
        for part in excerpt.findall('part'):
            original = self.original.find(f"part[@id='{part.get('id')}']")
            for measure in part.findall('measure'):
                reference = original.findall('measure')[int(measure.get('number')) - 1]
                self.assertEqual([E.tostring(n) for n in measure.findall('note')],
                                 [E.tostring(n) for n in reference.findall('note')])
        bar40 = excerpt.findall('part')[0].find("measure[@number='40']")
        self.assertEqual(len(bar40.findall('note')), 2)
        self.assertIsNotNone(bar40.find('note/chord'))
        self.assertIsNone(bar40.find('.//trill-mark'))

    def test_rejects_active_app_and_nonempty_output(self):
        with self.assertRaisesRegex(ValueError, 'scratch'):
            prep.prepare(prep.ROOT / 'app')
        with self.assertRaisesRegex(ValueError, 'empty'):
            prep.prepare(self.output)

    def test_diagnostic_preserves_source_events_except_verified_ornament_auxiliaries(self):
        piece = json.loads((prep.HERE / 'recipe.json').read_text())['piece']
        target = Path(self.temp.name) / 'diagnostic'
        adapter.import_score(target, prep.HERE, piece)
        actual = json.loads((target / 'assets/source-events.json').read_text())
        raw = {(e['source_part'], e['source_measure'], e['source_note']): e for e in self.events}
        self.assertEqual(len(actual), len(raw) - 4)
        covered = set()
        for event in actual:
            original = raw[(event['source_part'], event['source_measure'], event['source_note'])]
            self.assertAlmostEqual(event['beat'], original['beat'] - 6)
            for key in ('pitch', 'written_pitch', 'duration', 'voice', 'staff', 'tie_start', 'tie_stop'):
                self.assertEqual(event.get(key), original.get(key))
            for ordinal in event.get('source_notes', [event['source_note']]):
                covered.add((event['source_part'], event['source_measure'], ordinal))
        self.assertEqual(covered, set(raw))
        report = json.loads((target / 'assets/import-report.json').read_text())
        self.assertFalse(report['independentPlayerAssignment'])
        self.assertEqual(report['silentLeadIn']['omittedSoundingEvents'], 0)
        self.assertEqual(len(report['silentLeadIn']['removedPickupRests']), 3)
        self.assertEqual(len(report['silentLeadIn']['shortenedPickupRests']), 35)
        self.assertEqual(len(report['retainedTremolosForReview']), 154)
        self.assertEqual(len(report['sourceCorrections']), 8)
        marks = [n for n in self.original.findall('part')[32].findall('measure/note')
                 if n.findtext('notations/ornaments/tremolo') == '1']
        self.assertEqual(len(marks), 28)
        self.assertTrue(all(n.findtext('type') == '16th' for n in marks))

    def test_printed_repairs_do_not_invent_ornament_attacks_or_change_unreviewed_passages(self):
        corrected = copy.deepcopy(self.original)
        changes = apply_corrections(corrected)
        self.assertTrue(all(c['inventedAttacks'] == 0 for c in changes))
        for pid in ('P1', 'P2'):
            for bar in (40, 41):
                measure = corrected.find(f"part[@id='{pid}']/measure[@number='{bar}']")
                self.assertEqual(len(measure.findall('note')), 1)
                note = measure.find('note')
                self.assertEqual(note.findtext('duration'), '96')
                self.assertIsNone(note.find('notations/ornaments/tremolo'))
                self.assertEqual(json.loads(note.get('data-source-notes')), [1, 2])
                self.assertEqual(note.find('tie').get('type'), 'start' if bar == 40 else 'stop')
                if bar == 40:
                    self.assertIsNotNone(note.find('notations/ornaments/trill-mark'))
        for measure in corrected.find("part[@id='P33']").findall('measure'):
            if 17 <= int(measure.get('number')) <= 20:
                self.assertFalse(measure.findall('.//tremolo'))
        # An uncertain lower-flute accidental is not silently corrected.
        original = self.original.find("part[@id='P3']/measure[@number='40']")
        unchanged = corrected.find("part[@id='P3']/measure[@number='40']")
        self.assertEqual(len(unchanged.findall('note')), len(original.findall('note')))
        self.assertEqual(unchanged.findtext('.//tremolo'), '3')

    def test_diagnostic_cannot_claim_independent_or_reduced_orchestra(self):
        piece = json.loads((prep.HERE / 'recipe.json').read_text())['piece']
        adapter.validate(piece)
        piece['source_staff_diagnostic'] = False
        with self.assertRaisesRegex(ValueError, 'diagnostic'):
            adapter.validate(piece)
        piece['parts'].pop()
        with self.assertRaisesRegex(ValueError, '36 source'):
            adapter.validate(piece)

    def test_real_recording_and_present_portrait_assets(self):
        recording = prep.HERE / 'recording.flac'
        self.assertEqual(hashlib.sha256(recording.read_bytes()).hexdigest(),
                         'e2d6012e8d8782f99d16ffe38111bfd2d7d521e2212267e61cd29e6b4cb6572c')
        parts = json.loads((prep.HERE / 'recipe.json').read_text())['piece']['parts']
        self.assertEqual(sum(len(p.get('staff_clefs', [p['clef']])) for p in parts), 38)
        self.assertTrue(all(bool(p.get('portrait_missing')) == (p['portrait'] == 'blank') for p in parts))
        self.assertTrue(all(p['portrait'] != 'blank' for p in parts))
        for part in parts:
            self.assertTrue((prep.HERE / 'portraits' / (part['portrait'] + '.png')).is_file())


if __name__ == '__main__':
    unittest.main(verbosity=2)
