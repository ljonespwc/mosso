"""Acquired E.T. transcription: exact tuplets, changing meter, and source trace."""
from collections import Counter
from copy import deepcopy
from fractions import Fraction
from pathlib import Path
import hashlib
import json
import sys
import tempfile
import unittest
import xml.etree.ElementTree as E

from import_musicxml import import_score, read_score
from prepare_piece import validate_source
from prepare_notation import expand_score

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT/'source/et-flying-theme'
sys.path.insert(0, str(SOURCE))
import adapter_et


class ETSource(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.destination = Path(cls.temp.name)
        cls.piece = json.loads((SOURCE/'preparation.json').read_text())['piece']
        cls.events, cls.rests = adapter_et.import_score(cls.destination, SOURCE, cls.piece)
        cls.assets = cls.destination/'assets'
        cls.source = read_score(SOURCE/adapter_et.SOURCE_NAME)
        cls.xml = E.parse(cls.assets/'source-score.musicxml').getroot()
        cls.report = json.loads((cls.assets/'import-report.json').read_text())

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def test_complete_transcription_and_original_preserved(self):
        checked = validate_source(self.assets, self.piece)
        self.assertEqual((checked['parts'], checked['bars'], checked['events']), (30, 89, 10977))
        self.assertEqual((len(self.events), len(self.rests)), (8437, 2540))
        self.assertEqual(hashlib.sha256((SOURCE/adapter_et.SOURCE_NAME).read_bytes()).hexdigest(), adapter_et.SHA256)
        self.assertEqual(self.piece['bar_beats'][-1], 510)
        self.assertEqual(sum(len(p.get('staff_clefs', [p['clef']])) for p in self.piece['parts']), 33)
        self.assertFalse(self.report['independentPlayersVerified'])
        self.assertFalse(self.report['recordingAligned'])

    def test_every_event_keeps_original_note_identity_pitch_voice_staff_and_ties(self):
        originals = {}
        for part in self.source.findall('part'):
            for measure in part.findall('measure'):
                for ordinal, note in enumerate(measure.findall('note'), 1):
                    originals[(part.get('id'), int(measure.get('number')), ordinal)] = note
        corrected = {(c['source_part'], c['source_measure'], c['source_note']): Fraction(c['toQuarterBeats'])
                     for c in self.report['normalization']}
        seen = set()
        for event in self.events+self.rests:
            address = event['source_part'], event['source_measure'], event['source_note']
            self.assertNotIn(address, seen)
            seen.add(address)
            original = originals[address]
            self.assertEqual(event['staff'], int(original.findtext('staff', '1')))
            self.assertEqual(event['voice'], original.findtext('voice', '1'))
            duration = corrected.get(address, Fraction(original.findtext('duration', '0'))/480)
            self.assertAlmostEqual(event['duration'], float(duration), places=12)
            pitch = original.find('pitch')
            if pitch is not None:
                written = 12*(int(pitch.findtext('octave'))+1)+dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11)[pitch.findtext('step')]+int(pitch.findtext('alter','0'))
                self.assertEqual(event['written_pitch'], written)
                self.assertEqual(event['tie_start'], original.find('tie[@type="start"]') is not None)
                self.assertEqual(event['tie_stop'], original.find('tie[@type="stop"]') is not None)
        self.assertEqual(seen, set(originals))

    def test_tuplets_are_exact_and_only_documented_notes_are_changed(self):
        corrections = self.report['normalization']
        self.assertEqual(len(corrections), 83)
        self.assertEqual(dict(Counter((c['source_part'], c['source_measure']) for c in corrections)), adapter_et.TUPLET_COUNTS)
        notes = {(e['source_part'],e['source_measure'],e['source_note']): e for e in self.events}
        by_id = {n.get('id'): n for n in self.xml.findall('.//note')}
        for correction in corrections:
            key = correction['source_part'], correction['source_measure'], correction['source_note']
            note = by_id[notes[key]['id']]
            exact = Fraction(note.findtext('duration'))/30240
            self.assertEqual(exact, Fraction(correction['toQuarterBeats']))
            self.assertIn(exact, [Fraction(1,7), Fraction(1,9)])
        # These are structural bar checks, not merely total score duration.
        for part in self.xml.findall('part'):
            for mi, measure in enumerate(part.findall('measure')):
                cursor = onset = maximum = Fraction(0)
                for node in measure:
                    duration = Fraction(node.findtext('duration','0'))/30240
                    if node.tag == 'backup': cursor -= duration
                    elif node.tag == 'forward': cursor += duration
                    elif node.tag == 'note':
                        if node.find('chord') is None: onset = cursor
                        maximum = max(maximum, onset+duration)
                        if node.find('chord') is None: cursor += duration
                self.assertEqual(maximum, self.piece['bar_beats'][mi+1]-self.piece['bar_beats'][mi])

    def test_unpitched_grace_and_unmeasured_notation_are_not_fabricated(self):
        unpitched = [n for n in self.events if n.get('unpitched')]
        self.assertEqual(len(unpitched), 11)
        self.assertTrue(all(n['pitch'] is None and n['written_pitch'] is None for n in unpitched))
        self.assertEqual(sum(bool(n.get('grace')) for n in self.events), 7)
        self.assertEqual(sum('repeat_unit_beats' in n for n in self.events), 480)
        self.assertEqual(len(self.xml.findall('.//tremolo')), len(self.source.findall('.//tremolo')))
        self.assertEqual(len(self.xml.findall('.//glissando')), len(self.source.findall('.//glissando')))

    def test_printed_measured_eighth_shorthand_expands_without_inventing_rolls(self):
        display, played, groups = expand_score(self.xml, self.events)
        by_source = {}
        for note in played:
            by_source.setdefault(note['source_id'], []).append(note)
        self.assertEqual(set(by_source), {n['id'] for n in self.events})
        for old in self.events:
            notes = by_source[old['id']]
            if 'repeat_unit_beats' in old:
                self.assertEqual(len(notes), 2)
                self.assertTrue(all(n['duration']==.25 and n['pitch']==old['pitch'] for n in notes))
                self.assertEqual([n['beat'] for n in notes], [old['beat'], old['beat']+.25])
            else:
                self.assertEqual(len(notes), 1)
            self.assertAlmostEqual(sum(n['duration'] for n in notes),old['duration'])
        self.assertEqual(len(played), 8917)
        self.assertEqual(len(display.findall('.//tremolo')), len(self.xml.findall('.//tremolo'))-480)

    def test_transposing_instruments_keep_sounding_and_written_pitch(self):
        for pi, interval in [(2,12),(5,-2),(6,-2),(9,-7),(10,-7),(11,-2),(12,-2),(17,24),(23,12),(29,-12)]:
            notes = [n for n in self.events if n['part']==pi]
            self.assertTrue(notes)
            self.assertTrue(all(n['pitch']-n['written_pitch']==interval for n in notes))

    def test_default_constant_meter_still_rejects_changes(self):
        piece = deepcopy(self.piece)
        piece.pop('musicxml_variable_meter')
        with self.assertRaisesRegex(ValueError, 'Unsupported meter in part 1, bar 9'):
            import_score(self.assets/'normalized-source.musicxml', list(range(89)), self.destination/'constant', piece)

    def test_variable_meter_requires_checked_boundaries(self):
        piece = deepcopy(self.piece)
        piece.pop('bar_beats')
        with self.assertRaisesRegex(ValueError, 'requires explicit increasing measure boundaries'):
            import_score(self.assets/'normalized-source.musicxml', list(range(89)), self.destination/'missing', piece)
        piece = deepcopy(self.piece)
        piece['bar_beats'][9] -= 1
        with self.assertRaisesRegex(ValueError, 'Meter differs from measure boundary in part 1, bar 9'):
            import_score(self.assets/'normalized-source.musicxml', list(range(89)), self.destination/'mismatch', piece)

    def test_each_parts_meter_is_checked_and_local_polymeter_is_rejected(self):
        xml = E.parse(self.assets/'normalized-source.musicxml').getroot()
        time = xml.findall('part')[1].findall('measure')[8].find('attributes/time')
        time.find('beats').text = '2'
        altered = self.destination/'altered-meter.musicxml'
        altered.write_bytes(E.tostring(xml))
        with self.assertRaisesRegex(ValueError, 'Meter differs from measure boundary in part 2, bar 9'):
            import_score(altered, list(range(89)), self.destination/'different-part', self.piece)
        time.set('number','1')
        altered.write_bytes(E.tostring(xml))
        with self.assertRaisesRegex(ValueError, 'Staff-specific MusicXML meters'):
            import_score(altered, list(range(89)), self.destination/'polymeter', self.piece)

    def test_unexpected_tuplet_notation_is_not_silently_fixed(self):
        xml = deepcopy(self.source)
        xml.findall('part')[0].findall('measure')[61].find('note/time-modification/normal-notes').text = '3'
        with self.assertRaisesRegex(ValueError, 'Unexpected E.T. tuplet'):
            adapter_et.normalize_tuplets(xml)


class ETPlayers(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.destination = Path(cls.temp.name)
        cls.piece = json.loads((SOURCE/'recipe-local.json').read_text())['piece']
        cls.events, cls.rests = adapter_et.import_score(cls.destination, SOURCE, cls.piece)
        cls.original_piece = json.loads((SOURCE/'preparation.json').read_text())['piece']
        cls.original, _ = adapter_et.import_score(cls.destination/'original', SOURCE, cls.original_piece)
        cls.names = [p['name'] for p in cls.piece['parts']]
        cls.report = json.loads((cls.destination/'assets/import-report.json').read_text())

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    @classmethod
    def notes(cls, name, bar):
        return [e for e in cls.events if cls.names[e['part']]==name and e['measure']==bar]

    def test_all_original_notes_survive_with_only_documented_piccolo_pitch_correction(self):
        key = lambda n: (n['source_part'],n['source_measure'],n['source_note'])
        originals = {key(e):e for e in self.original}
        seen = Counter()
        for note in self.events:
            source = originals[key(note)]
            seen[key(note)] += 1
            for field in ('beat','duration','written_pitch','tie_start','tie_stop','staff'):
                self.assertEqual(note[field],source[field],(key(note),field))
            correction = 12 if source['source_part']=='P2' and source['measure'] in (62,63) else 0
            if note['pitch'] is not None:
                self.assertEqual(note['pitch'],source['pitch']+correction)
        self.assertEqual(set(seen),set(originals))
        self.assertEqual(Counter(seen.values()),{1:7798,2:639})
        self.assertEqual(len(self.report['playerAssignments']),2848)

    def test_roster_bar_coverage_and_independent_players(self):
        checked = validate_source(self.destination/'assets',self.piece)
        self.assertEqual((checked['parts'],checked['bars'],checked['events']),(36,89,11920))
        self.assertEqual(sum(len(p.get('staff_clefs',[p['clef']])) for p in self.piece['parts']),39)
        self.assertTrue(self.report['independentPlayersVerified'])
        self.assertFalse(self.report['recordingAligned'])
        for pi in range(22):
            notes=sorted((e for e in self.events if e['part']==pi),key=lambda e:e['beat'])
            for left,right in zip(notes,notes[1:]):
                self.assertLessEqual(left['beat']+left['duration'],right['beat']+1e-9,self.names[pi])
        self.assertEqual(len(self.report['generatedRests']),sum(e['source_note']==0 for e in self.rests))

    def test_flute_solos_doubling_and_no_duplicate_second_flute(self):
        for bar in (2,3,4,6,7,8,30,31):
            self.assertTrue(self.notes('Flute I',bar))
            self.assertFalse(self.notes('Flute II',bar))
        self.assertEqual(len(self.notes('Flute III',10)),16)
        self.assertFalse(self.notes('Flute III',62))
        self.assertFalse(self.notes('Flute III',63))
        self.assertFalse(self.notes('Flute III',68))
        for label in ('Flute I','Flute II','Piccolo'):
            self.assertEqual(len(self.notes(label,68)),6)
        self.assertEqual(len(self.notes('Piccolo',62)),9)
        self.assertEqual(self.notes('Piccolo',63)[0]['pitch'],96)

    def test_bassoon_staff_transfer_retains_independent_rhythms(self):
        for bar in (35,37):
            self.assertEqual(len(self.notes('Bassoon I',bar)),8)
            self.assertFalse(self.notes('Bassoon II',bar))
        two=self.notes('Bassoon II',62); three=self.notes('Bassoon III',62)
        self.assertEqual([(e['beat'],e['duration'],e['pitch']) for e in two],[(350,4,43),(354,2,43)])
        self.assertEqual([(e['beat'],e['duration'],e['pitch']) for e in three],[(350,4,36),(354,1,36),(355,1,43)])

    def test_horn_solo_and_rejoining_unison(self):
        for bar in (55,56,57):
            self.assertEqual(len(self.notes('Horn III',bar)),11)
            self.assertFalse(self.notes('Horn IV',bar))
        for bar in (58,59,60):
            self.assertEqual(len(self.notes('Horn III',bar)),11)
            self.assertEqual(len(self.notes('Horn IV',bar)),11)

    def test_trumpet_solos_and_crossing_follow_printed_voices(self):
        for bar in range(63,68):
            self.assertFalse(self.notes('Trumpet I',bar))
            self.assertTrue(self.notes('Trumpet II',bar))
        for bar in (77,78):
            self.assertTrue(self.notes('Trumpet I',bar))
            self.assertFalse(self.notes('Trumpet II',bar))
        one=self.notes('Trumpet I',68);two=self.notes('Trumpet II',68)
        self.assertEqual([e['written_pitch'] for e in one[:2]],[65,65])
        self.assertEqual([e['written_pitch'] for e in two[:2]],[65,77])
        self.assertEqual(len(one),6);self.assertEqual(len(two),6)

    def test_trombone_different_durations_do_not_duplicate_sustains(self):
        self.assertEqual([e['duration'] for e in self.notes('Trombone I',78)],[2,2,2])
        self.assertEqual([e['duration'] for e in self.notes('Trombone II',78)],[4,2])

    def test_split_ties_keep_attack_semantics_and_chord_beams(self):
        xml=E.parse(self.destination/'assets/source-score.musicxml').getroot()
        _,played,_=expand_score(xml,self.events)
        source={e['id']:e for e in self.events}
        tied=0
        for note in played:
            old=source[note['source_id']]
            if old['part']<22:
                self.assertEqual(note['attack'],not old['tie_stop'])
                self.assertEqual(note['duration'],old['duration'])
                tied+=old['tie_stop']
        self.assertGreater(tied,10)
        # Flute I is the upper chord tone: its original MusicXML note had no
        # beam of its own. Both players must inherit the shared printed beam.
        for pi in (0,1):
            measure=xml.findall('part')[pi].findall('measure')[17]
            self.assertGreater(len(measure.findall('note/beam')),0)

    def test_annotation_endpoints_are_explicit_and_keep_their_source_time(self):
        xml=E.parse(self.destination/'assets/source-score.musicxml').getroot()
        directions=xml.findall('.//direction-type/dashes/..')
        self.assertEqual(len(directions),26)
        for part in xml.findall('part'):
            cursor=0
            for node in part.findall('measure')[52]:
                if node.tag=='note' and node.find('chord') is None:
                    cursor+=int(node.findtext('duration','0'))
                elif node.tag=='backup':cursor-=int(node.findtext('duration'))
                elif node.tag=='direction' and node.find('direction-type/dashes') is not None:
                    self.assertEqual(node.findtext('staff'),'1')
                    if node.find('direction-type/dashes').get('type')=='stop':
                        self.assertEqual(cursor+int(node.findtext('offset','0')),6*30240)
        high=next(e for e in self.events if e['source_part']=='P25' and e['source_measure']==16 and e['source_note']==3)
        harp=xml.find(f'.//note[@id="{high["id"]}"]')
        self.assertIsNotNone(harp.find('notations/glissando[@type="stop"][@number="2"]'))
        self.assertEqual(len(self.report['annotationCorrections']),23)

    def test_percussion_instrument_references_retain_their_source_declarations(self):
        xml=E.parse(self.destination/'assets/source-score.musicxml').getroot()
        entries={p.get('id'):p for p in xml.findall('part-list/score-part')}
        declarations=xml.findall('part-list/score-part/score-instrument')
        self.assertEqual(len(declarations),len({i.get('id') for i in declarations}))
        references=0
        for part in xml.findall('part'):
            entry=entries[part.get('id')]
            declared={i.get('id') for i in entry.findall('score-instrument')}
            for instrument in part.findall('.//note/instrument'):
                self.assertIn(instrument.get('id'),declared)
                references+=1
            self.assertTrue({i.get('id') for i in entry.findall('midi-instrument')}<=declared)
        self.assertEqual(references,11)


if __name__ == '__main__':
    unittest.main(verbosity=2)
