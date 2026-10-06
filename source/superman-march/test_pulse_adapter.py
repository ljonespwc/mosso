"""Actual printed-passage regressions for Superman's independent written meters."""
from copy import deepcopy
from fractions import Fraction
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import xml.etree.ElementTree as E

from prepare_pilot import load_source, make_xml, pulse_events
from pulse_adapter import anchor_hairpin_endpoints, import_pulse_score, prepare_notation, validate_source, write


class ExactHairpinEndpoints(unittest.TestCase):
    def fixture(self):
        source=E.fromstring('''<score-partwise><part id="a">
          <measure><attributes><divisions>2</divisions><time><beats>12</beats><beat-type>8</beat-type></time></attributes>
            <note id="a-rest"><rest/><duration>6</duration></note>
            <note id="a-start"><pitch/><duration>3</duration></note>
            <note id="a-end"><rest/><duration>3</duration></note></measure>
          <measure><attributes><time><beats>4</beats><beat-type>4</beat-type></time></attributes>
            <note id="a-next"><rest/><duration>8</duration></note></measure></part>
          <part id="b"><measure><attributes><divisions>2</divisions><time><beats>4</beats><beat-type>4</beat-type></time></attributes>
            <note id="b-rest"><rest/><duration>4</duration></note>
            <note id="b-start"><pitch/><duration>2</duration></note>
            <note id="b-end"><rest/><duration>2</duration></note></measure>
          <measure><note id="b-next"><rest/><duration>8</duration></note></measure></part></score-partwise>''')
        mei=E.fromstring('''<mei xmlns="http://www.music-encoding.org/ns/mei"><measure>
          <rest xml:id="a-rest"/><note xml:id="a-start"/><rest xml:id="a-end"/>
          <rest xml:id="b-rest"/><note xml:id="b-start"/><rest xml:id="b-end"/>
          <hairpin xml:id="a" staff="1" tstamp="7" tstamp2="0m+10"/>
          <hairpin xml:id="b" staff="2" tstamp="3" tstamp2="0m+4"/>
          </measure><measure><rest xml:id="a-next"/><rest xml:id="b-next"/></measure></mei>''')
        return source,mei,mei.findall('.//{http://www.music-encoding.org/ns/mei}hairpin')

    def test_denominator_units_resolve_to_each_parts_exact_notes_and_rests(self):
        source,mei,marks=self.fixture()
        self.assertEqual(anchor_hairpin_endpoints(mei,source),2)
        self.assertEqual([(h.get('startid'),h.get('endid')) for h in marks],
                         [('#a-start','#a-end'),('#b-start','#b-end')])
        self.assertTrue(all('tstamp' not in h.attrib and 'tstamp2' not in h.attrib for h in marks))

    def test_exact_bar_end_can_use_next_bar_onset_despite_meter_change(self):
        source,mei,marks=self.fixture();marks[0].set('tstamp2','0m+13')
        anchor_hairpin_endpoints(mei,source)
        self.assertEqual(marks[0].get('endid'),'#a-next')

    def test_cross_staff_stop_requires_the_sources_explicit_staff(self):
        source,mei,marks=self.fixture()
        source.remove(source.findall('part')[1])
        part=source.find('part');attrs=part.find('measure/attributes')
        E.SubElement(attrs,'staves').text='2'
        for note in part.findall('measure/note'):E.SubElement(note,'staff').text='2'
        part.find('.//note[@id="a-end"]/staff').text='1'
        measure=part.find('measure');stop=E.fromstring('''<direction><direction-type><wedge type="stop"/></direction-type><staff>1</staff></direction>''')
        measure.insert(list(measure).index(measure.find('note[@id="a-end"]')),stop)
        marks[0].set('staff','2');mei.find('{http://www.music-encoding.org/ns/mei}measure').remove(marks[1])
        anchor_hairpin_endpoints(mei,source)
        self.assertEqual((marks[0].get('startid'),marks[0].get('endid')),('#a-start','#a-end'))
        # The other staff's coincident note is not an acceptable guess when
        # the source does not say that the span crosses to that staff.
        marks[0].attrib.pop('startid');marks[0].attrib.pop('endid')
        marks[0].set('tstamp','7');marks[0].set('tstamp2','0m+10');measure.remove(stop)
        with self.assertRaisesRegex(ValueError,'exact existing note/rest endpoint'):
            anchor_hairpin_endpoints(mei,source)

    def test_unresolvable_or_zero_span_fails_before_mutating_any_annotation(self):
        for end,reason in [('0m+3.5','exact existing note/rest endpoint'),('0m+3','zero-length')]:
            source,mei,marks=self.fixture();marks[1].set('tstamp2',end)
            before=E.tostring(mei)
            with self.assertRaisesRegex(ValueError,reason):anchor_hairpin_endpoints(mei,source)
            self.assertEqual(E.tostring(mei),before)


class PulseAdapterTests(unittest.TestCase):
    def setUp(self):
        self.tmp=TemporaryDirectory()
        self.root=Path(self.tmp.name)
        self.data=load_source()
        self.xml=make_xml(self.data)
        self.path=self.root/'pilot.musicxml'
        self.path.write_bytes(E.tostring(self.xml))
        self.piece=dict(title='Superman checked pulse fixture',bars=9,beats_per_bar=4,
                       parts=[dict(name='Flute I',clef='G'),dict(name='Horn I',clef='G')])
        self.dest=self.root/'prepared'

    def tearDown(self):
        self.tmp.cleanup()

    def build(self):
        return import_pulse_score(self.path,self.dest,self.piece)

    def test_every_checked_source_event_preserves_exact_common_pulse(self):
        notes,rests=self.build()
        expected={(e['part'],e['source_measure'],e['source_note']):e for e in pulse_events(self.data)}
        self.assertEqual(len(notes)+len(rests),117)
        for event in notes+rests:
            e=expected[(event['source_part'].removeprefix('P-'),event['source_measure'],event['source_note'])]
            self.assertEqual(Fraction(event['local_onset']),Fraction(e['local_onset']))
            self.assertEqual(Fraction(event['local_duration']),Fraction(e['local_duration']))
            self.assertAlmostEqual(event['beat'],float(Fraction(e['pulse_onset'])),places=10)
            self.assertAlmostEqual(event['duration'],float(Fraction(e['pulse_duration'])),places=10)
            self.assertEqual(event.get('pitch'),e['sounding_pitch'])
            if 'pitch' in event:
                self.assertEqual(event['tie_start'],e['tie_start'])
                self.assertEqual(event['tie_stop'],e['tie_stop'])
        self.assertEqual(validate_source(self.dest/'assets',self.piece)['events'],117)

    def test_written_values_tuplets_and_local_meters_are_unchanged(self):
        self.build()
        output=E.parse(self.dest/'assets/source-score.musicxml').getroot()
        for source_part,target in zip(self.xml.findall('part'),output.findall('part')):
            for src,dst in zip(source_part.findall('measure'),target.findall('measure')):
                self.assertEqual(src.findtext('attributes/time/beats'),dst.findtext('attributes/time/beats'))
                self.assertEqual(src.findtext('attributes/time/beat-type'),dst.findtext('attributes/time/beat-type'))
                for a,b in zip(src.findall('note'),dst.findall('note')):
                    for tag in ('duration','type','time-modification/actual-notes','time-modification/normal-notes'):
                        self.assertEqual(a.findtext(tag),b.findtext(tag))
                    self.assertEqual(len(a.findall('dot')),len(b.findall('dot')))

    def test_complete_engraving_keeps_tie_attacks_and_source_timing(self):
        notes,rests=self.build()
        assets=self.dest/'assets'
        before=(assets/'source-events.json').read_bytes()
        prepare_notation(assets)
        self.assertEqual((assets/'source-events.json').read_bytes(),before)
        played=json.loads((assets/'score-events.json').read_text())
        self.assertEqual(len(played),91)
        self.assertEqual(sum(e['attack'] for e in played),84)
        original={e['id']:e for e in notes}
        svg=E.parse(assets/'continuous.svg').getroot()
        ids={n.get('id') for n in svg.iter()}
        for event in played:
            self.assertIn(event['id'],ids)
            self.assertAlmostEqual(event['beat'],original[event['id']]['beat'],places=10)
            self.assertAlmostEqual(event['duration'],original[event['id']]['duration'],places=10)
        ns={'s':'http://www.w3.org/2000/svg'}
        measures=svg.findall('.//s:g[@class="measure"]',ns)
        self.assertEqual([len(s.findall('.//s:g[@class="meterSig"]',ns))
                          for s in measures[2].findall('s:g[@class="staff"]',ns)],[0,1])
        self.assertEqual([len(s.findall('.//s:g[@class="meterSig"]',ns))
                          for s in measures[8].findall('s:g[@class="staff"]',ns)],[0,1])

    def test_corrupt_common_timing_and_meter_scale_are_rejected(self):
        notes,rests=self.build()
        assets=self.dest/'assets'
        changed=deepcopy(notes);changed[0]['beat']+=.25
        write(assets/'source-events.json',changed)
        with self.assertRaisesRegex(ValueError,'common-pulse mismatch'):
            validate_source(assets,self.piece)
        changed=deepcopy(notes);changed[0]['pulses_per_local_quarter']='1'
        write(assets/'source-events.json',changed)
        with self.assertRaisesRegex(ValueError,'meter scale'):
            validate_source(assets,self.piece)

    def test_unreviewed_meter_and_incomplete_part_are_rejected(self):
        self.xml.find('part/measure/attributes/time/beats').text='9'
        self.path.write_bytes(E.tostring(self.xml))
        with self.assertRaisesRegex(ValueError,'Unreviewed Superman meter'):
            self.build()
        self.xml=make_xml(self.data)
        part=self.xml.find('part');part.remove(part.findall('measure')[-1])
        self.path.write_bytes(E.tostring(self.xml))
        with self.assertRaisesRegex(ValueError,'incomplete measure coverage'):
            self.build()

    def test_measured_repeat_uses_written_eighths_and_common_thirds(self):
        # A synthetic notation fixture checks the same 12/8 clock with explicit
        # one-stroke shorthand. It makes no claim about an untranscribed bar.
        score=deepcopy(self.xml)
        for part in score.findall('part')[1:]: score.remove(part)
        plist=score.find('part-list')
        for item in list(plist)[1:]: plist.remove(item)
        part=score.find('part')
        for measure in part.findall('measure')[1:]: part.remove(measure)
        measure=part.find('measure')
        for node in list(measure):
            if node.tag!='attributes': measure.remove(node)
        note=E.SubElement(measure,'note');pitch=E.SubElement(note,'pitch')
        E.SubElement(pitch,'step').text='C';E.SubElement(pitch,'octave').text='5'
        E.SubElement(note,'duration').text='1008'
        E.SubElement(note,'type').text='whole';E.SubElement(note,'dot')
        ornaments=E.SubElement(E.SubElement(note,'notations'),'ornaments')
        E.SubElement(ornaments,'tremolo',type='single').text='1'
        self.path.write_bytes(E.tostring(score))
        piece=dict(self.piece,bars=1,parts=self.piece['parts'][:1])
        import_pulse_score(self.path,self.dest,piece)
        prepare_notation(self.dest/'assets')
        played=json.loads((self.dest/'assets/score-events.json').read_text())
        self.assertEqual(len(played),12)
        self.assertAlmostEqual(played[-1]['beat']+played[-1]['duration'],4,places=10)
        self.assertTrue(all(abs(n['duration']-1/3)<1e-10 for n in played))
        display=E.parse(self.dest/'assets/display.musicxml').getroot()
        self.assertTrue(all(n.findtext('type')=='eighth' and n.findtext('duration')=='84'
                            for n in display.findall('part/measure/note')))


if __name__=='__main__': unittest.main()
