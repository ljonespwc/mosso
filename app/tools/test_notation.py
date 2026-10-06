"""Meter-aware engraving checks for the complete Four Seasons sources."""
import unittest
from fractions import Fraction
import xml.etree.ElementTree as E
from prepare_notation import beam_notes, print_accidentals
import verovio

class IndependentWrittenClocks(unittest.TestCase):
    def test_polymetric_parts_do_not_average_different_playback_positions(self):
        from prepare_assets import engraving_warps
        events=[dict(part=p,oldx=x,dx=d,pulses_per_local_quarter=scale)
                for p,d,scale in [(0,100,'2/3'),(1,400,'1')]
                for x in (1000,2000)]
        warps=engraving_warps(events,2)
        self.assertEqual(warps[0][0](1000),1100)
        self.assertEqual(warps[1][0](1000),1400)
        self.assertEqual(warps[0][1](1001),100)
        self.assertEqual(warps[1][1](1001),400)

    def test_existing_score_interpolation_is_unchanged(self):
        from prepare_assets import engraving_warps
        events=[dict(part=p,oldx=x,dx=d)
                for p,d in [(0,100),(1,400)] for x in (1000,2000)]
        warps=engraving_warps(events,3)
        self.assertIs(warps[0],warps[1])
        self.assertIs(warps[1],warps[2])
        self.assertEqual(warps[0][0](1000),1250)

    def test_silent_parts_have_a_finite_fallback_and_grace_is_not_an_anchor(self):
        from prepare_assets import engraving_warps
        events=[dict(part=0,oldx=1000,dx=100,pulses_per_local_quarter='2/3'),
                dict(part=1,oldx=1000,dx=9999,grace=True,pulses_per_local_quarter='1')]
        warps=engraving_warps(events,3)
        self.assertEqual(warps[1][0](1000),1100)
        self.assertEqual(warps[2][0](1000),1100)

class GlissandoGeometry(unittest.TestCase):
    def test_cross_staff_gliss_endpoint_follows_new_staff_spacing(self):
        from prepare_assets import retime_glissando
        events={'a':dict(oldx=100,oldy=600,dx=400),'b':dict(oldx=300,oldy=200,dx=800)}
        annotation=E.fromstring('<gliss startid="#a" endid="#b"/>')
        result=retime_glissando(E.Element('g'),annotation,events,
                               lambda event:600 if event is events['a'] else 400)
        self.assertEqual(result.get('transform'),'matrix(3.0,1,0,1,200.0,-100)')

    def test_arpeggio_resolves_chord_and_preserves_vertical_rotation(self):
        from prepare_assets import annotation_event, translate_engraving
        chord=E.fromstring('<chord><note xml:id="harp1"/><note xml:id="harp2"/></chord>')
        event=dict(part=24,staff=1,dx=230)
        annotation=E.fromstring('<arpeg plist="#chord1"/>')
        self.assertIs(annotation_event(annotation,{'chord1':chord},{'harp1':event}),event)
        group=E.fromstring('<g transform="rotate(-90 100,200)"><use href="#EAA9"/></g>')
        result=translate_engraving(group,event['dx'])
        self.assertEqual(result.get('transform'),'translate(230,0)')
        self.assertEqual(E.tostring(result[0]),E.tostring(group))

    def test_rotated_gliss_preserves_glyphs_and_maps_both_note_endpoints(self):
        from prepare_assets import retime_glissando
        group=E.fromstring('<g transform="rotate(-27.9 100,200)"><use href="#EAAF"/></g>')
        before=E.tostring(group)
        annotation=E.fromstring('<gliss startid="#a" endid="#b"/>')
        events={'a':dict(oldx=100,dx=400),'b':dict(oldx=300,dx=800)}
        result=retime_glissando(group,annotation,events)
        self.assertEqual(result.get('transform'),'matrix(3.0,0,0,1,200.0,0)')
        self.assertEqual(E.tostring(result[0]),before)
        self.assertEqual(E.tostring(group),before)

    def test_unclosed_gliss_moves_with_start_without_inventing_end(self):
        from prepare_assets import retime_glissando
        result=retime_glissando(E.Element('g'),E.fromstring('<gliss startid="#a"/>'),
                               {'a':dict(oldx=100,dx=400)})
        self.assertEqual(result.get('transform'),'matrix(1.0,0,0,1,400.0,0)')
        with self.assertRaises(ValueError):
            retime_glissando(E.Element('g'),E.fromstring('<gliss startid="#a" endid="#missing"/>'),
                            {'a':dict(oldx=100,dx=400)})

class MeterBeams(unittest.TestCase):
    def fixture(self, meters, notes, rests=None):
        root=E.Element('score-partwise');part=E.SubElement(root,'part');events=[];beat=Fraction(0)
        for index,(meter,types) in enumerate(zip(meters,notes)):
            m=E.SubElement(part,'measure');a=E.SubElement(m,'attributes')
            if index==0:E.SubElement(a,'divisions').text='384'
            t=E.SubElement(a,'time');E.SubElement(t,'beats').text=str(meter[0]);E.SubElement(t,'beat-type').text=str(meter[1])
            if rests and rests[index]:
                r=E.SubElement(m,'note');E.SubElement(r,'rest');E.SubElement(r,'duration').text=str(int(rests[index]*384));beat+=rests[index]
            for typ,dur in types:
                nid=f'n{len(events)}';n=E.SubElement(m,'note',id=nid);E.SubElement(n,'duration').text=str(int(dur*384));E.SubElement(n,'type').text=typ
                events.append(dict(id=nid,beat=float(beat),duration=float(dur)));beat+=dur
        beam_notes(root,events);return root.findall('.//note[@id]')
    def test_compound_meter_and_measure_start(self):
        notes=self.fixture([(12,8),(3,8)],[ [('eighth',Fraction(1,2))]*12, [('eighth',Fraction(1,2))]*3 ])
        self.assertEqual([n.findtext('beam') for n in notes],['begin','continue','end']*5)
    def test_rest_does_not_shift_beaming(self):
        ns=self.fixture([(4,4)],[ [('eighth',Fraction(1,2))]*7 ],[Fraction(1,2)])
        self.assertEqual([n.findtext('beam') for n in ns],[None,'begin','end','begin','end','begin','end'])
    def test_cut_time_and_tuplet_adjacency(self):
        ns=self.fixture([(2,2)],[ [('eighth',Fraction(1,3))]*12 ])
        self.assertEqual([n.findtext('beam') for n in ns],['begin']+['continue']*4+['end']+['begin']+['continue']*4+['end'])
    def test_mixed_values_use_hooks(self):
        ns=self.fixture([(3,8)],[[('eighth',Fraction(3,4)),('16th',Fraction(1,4)),('eighth',Fraction(1,2))]])
        self.assertEqual(ns[1].findtext('beam[@number="2"]'),'backward hook')

class Accidentals(unittest.TestCase):
    def fixture(self):
        score=E.fromstring('''<score-partwise version="4.0"><part-list><score-part id="P1"><part-name>Violin</part-name></score-part></part-list><part id="P1"><measure number="1"><attributes><divisions>1</divisions><key><fifths>1</fifths></key><time><beats>4</beats><beat-type>4</beat-type></time><clef><sign>G</sign><line>2</line></clef></attributes></measure><measure number="2"/></part></score-partwise>''')
        events=[]
        for mi,alters in enumerate([[0,0,1,1],[0,1,0,0]]):
            m=score.findall('part/measure')[mi]
            for i,alter in enumerate(alters):
                nid=f'm{mi}n{i}';n=E.SubElement(m,'note',id=nid);p=E.SubElement(n,'pitch')
                E.SubElement(p,'step').text='F';E.SubElement(p,'alter').text=str(alter);E.SubElement(p,'octave').text='4'
                E.SubElement(n,'duration').text='1';E.SubElement(n,'type').text='quarter';events.append(dict(id=nid,beat=mi*4+i))
        return score,events
    def test_signs_reset_per_measure_and_follow_the_fixed_key(self):
        score,events=self.fixture();print_accidentals(score,events)
        self.assertEqual([n.findtext('accidental') for n in score.findall('.//note')],['natural',None,'sharp',None,'natural','sharp','natural',None])
        before=E.tostring(score);self.assertEqual(print_accidentals(score,events),0);self.assertEqual(E.tostring(score),before)
    def test_tie_does_not_invent_a_new_accidental(self):
        score,events=self.fixture();n=score.findall('part/measure')[1].find('note');E.SubElement(n,'tie',type='stop')
        print_accidentals(score,events);self.assertIsNone(n.find('accidental'))
    def test_correct_signs_are_visible_in_engraved_svg(self):
        score,events=self.fixture();print_accidentals(score,events)
        tk=verovio.toolkit();tk.setOptions({'breaks':'none','header':'none','footer':'none'});tk.loadData(E.tostring(score,encoding='unicode'))
        svg=E.fromstring(tk.renderToSVG(1));ns={'s':'http://www.w3.org/2000/svg'}
        for nid in ['m0n0','m0n2','m1n0','m1n1','m1n2']:
            self.assertIsNotNone(svg.find(f'.//s:g[@id="{nid}"]/s:g[@class="accid"]/s:use',ns),nid)

if __name__=='__main__':unittest.main(verbosity=2)
