"""Shared measured-repetition expansion and continuous score engraving."""
from pathlib import Path
from collections import defaultdict
import json
import math
import sys
import xml.etree.ElementTree as E
import verovio

# Reuse the proven expansion implementation in its original location.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'source/mendelssohn-octet'))
from expand_repetitions import expand_score


def print_accidentals(score, events):
    """Spell sounding alterations visibly under each displayed key signature.

    MusicXML pitch/alter alone does not ask Verovio to draw an accidental.
    Track the printed convention per staff, octave, and measure; retain forced
    or courtesy accidentals and avoid new signs on unbroken tie continuations.
    """
    lookup = {event['id']: event for event in events}
    names = {-2:'flat-flat', -1:'flat', 0:'natural', 1:'sharp', 2:'double-sharp'}
    added = 0
    for part in score.findall('part'):
        keys = {1: 0}
        for measure in part.findall('measure'):
            for key in measure.findall('attributes/key'):
                keys[int(key.get('number','1'))] = int(key.findtext('fifths','0'))
            state = {}
            pitched = [n for n in measure.findall('note') if n.find('pitch') is not None]
            # Backups make XML document order differ from musical order.
            pitched.sort(key=lambda n: lookup[n.get('id')]['beat'])
            simultaneous = defaultdict(set)
            for n in pitched:
                ev=lookup[n.get('id')];p=n.find('pitch');staff=int(n.findtext('staff','1'))
                simultaneous[(ev['beat'],staff,p.findtext('step'),p.findtext('octave'))].add(int(p.findtext('alter','0')))
            for n in pitched:
                ev=lookup[n.get('id')];p=n.find('pitch');staff=int(n.findtext('staff','1'))
                step,octave=p.findtext('step'),p.findtext('octave');alter=int(p.findtext('alter','0'))
                if alter not in names:raise ValueError('Unsupported accidental alteration')
                key=keys.get(staff,keys.get(1,0));signature={s:(1 if key>0 else -1) for s in ('FCGDAEB' if key>0 else 'BEADGCF')[:abs(key)]}
                address=(staff,step,octave);prior=state.get(address,signature.get(step,0))
                forced=n.find('accidental') is not None
                tied=any(t.get('type')=='stop' for t in n.findall('tie'))
                conflict=len(simultaneous[(ev['beat'],staff,step,octave)])>1
                if not forced and not tied and (alter!=prior or conflict):
                    accidental=E.Element('accidental');accidental.text=names[alter]
                    following=next((c for c in n if c.tag in ('time-modification','stem','notehead','staff','beam','notations','lyric')),None)
                    n.insert(list(n).index(following) if following is not None else len(n),accidental)
                    added+=1
                if not tied or forced:state[address]=None if conflict else alter
    return added


def beam_notes(score, events):
    """Beam within the notated beat, retaining voices and measure boundaries."""
    lookup = {e['id']: e for e in events}
    for part in score.findall('./part'):
      meter = (2, 2)  # The original cut-time Octet retains its half-note groups.
      divisions = 1
      for measure in part.findall('measure'):
        time = measure.find('attributes/time')
        if time is not None:
            meter = (int(time.findtext('beats')), int(time.findtext('beat-type')))
        numerator, denominator = meter
        group_size = 1.5 if denominator == 8 and numerator % 3 == 0 else 4 / denominator
        timed = [lookup[n.get('id')] for n in measure.findall('note') if n.get('id') in lookup]
        # Rest-led measures must use their real start, not their first note.
        cursor = 0.; previous = 0.; measure_start = None
        for child in measure:
            if child.tag == 'attributes' and child.find('divisions') is not None:
                divisions = int(child.findtext('divisions'))
            elif child.tag in ('backup', 'forward'):
                cursor += (-1 if child.tag == 'backup' else 1) * float(child.findtext('duration')) / divisions
            elif child.tag == 'note':
                offset = previous if child.find('chord') is not None else cursor
                event = lookup.get(child.get('id'))
                if event is not None and measure_start is None: measure_start = event['beat'] - offset
                if child.find('chord') is None and child.find('grace') is None:
                    previous = cursor; cursor += float(child.findtext('duration', '0')) / divisions
        if not timed: continue
        measure_start = measure_start if measure_start is not None else min(e['beat'] for e in timed)
        groups = defaultdict(list)
        for note in measure.findall('note'):
            event = lookup.get(note.get('id'))
            if not event or event.get('grace') or event.get('chord'):
                continue
            for beam in note.findall('beam'): note.remove(beam)
            groups[(event.get('staff',1), event.get('voice',1), math.floor((event['beat']-measure_start+1e-8)/group_size))].append((note,event))
        for candidates in groups.values():
            run = []
            def flush():
                if len(run) < 2: return
                counts = [{'eighth':1,'16th':2,'32nd':3,'64th':4,'128th':5}.get(n.findtext('type'),0) for n,e in run]
                for i,(note,event) in enumerate(run):
                    count = counts[i]
                    for level in range(1,count+1):
                        beam = E.Element('beam',number=str(level))
                        before = i > 0 and counts[i-1] >= level
                        after = i+1 < len(run) and counts[i+1] >= level
                        beam.text = ('continue' if after else 'end') if before else ('begin' if after else 'forward hook' if i==0 else 'backward hook')
                        notation = note.find('notations')
                        note.insert(list(note).index(notation) if notation is not None else len(note),beam)
            for note,event in candidates:
                beamable = note.findtext('type') in ('eighth','16th','32nd','64th','128th')
                if not beamable or (run and not math.isclose(run[-1][1]['beat']+run[-1][1]['duration'], event['beat'], abs_tol=1e-8)):
                    flush();run=[]
                if beamable: run.append((note,event))
            flush()


def prepare(assets):
    source = E.parse(assets/'source-score.musicxml').getroot()
    events = json.loads((assets/'source-events.json').read_text())
    display, played, groups = expand_score(source,events)
    config = json.loads((assets/'piece.json').read_text()) if (assets/'piece.json').exists() else {}
    if not config.get('preserve_beams'):
        beam_notes(display,played)
    # The player has a fixed clef at the left of each lane. Re-engrave all
    # written pitches in that initial clef; preserve source clef changes in
    # source-score.musicxml rather than showing notes under the wrong clef.
    normalized_clefs = 0
    normalized_keys = 0
    for part in display.findall('part'):
        seen_clefs = set()
        seen_keys = set()
        for attributes in part.findall('measure/attributes'):
            for clef in attributes.findall('clef'):
                staff = clef.get('number','1')
                if staff in seen_clefs:
                    attributes.remove(clef); normalized_clefs += 1
                else: seen_clefs.add(staff)
            # The same fixed-signature contract applies to keys: engraving
            # subsequent pitches under the opening key prints the necessary
            # accidentals. All original modulations stay in source-score.
            for key in attributes.findall('key'):
                staff = key.get('number','1')
                if staff in seen_keys:
                    attributes.remove(key); normalized_keys += 1
                else: seen_keys.add(staff)
    printed_accidentals = print_accidentals(display, played)
    # Blank engraved part labels: the fixed portraits provide the names.
    for name in display.findall('./part-list/score-part/part-name'): name.text = ''
    E.indent(display)
    (assets/'display.musicxml').write_bytes(E.tostring(display,encoding='utf-8',xml_declaration=True))
    (assets/'score-events.json').write_text(json.dumps(played,indent=2)+'\n')
    report = dict(source_symbols=len(events),visual_note_events=len(played),
                  measured_repeat_groups=len(groups),groups=groups,
                  clefChangesReengraved=normalized_clefs,
                  keyChangesReengraved=normalized_keys,
                  accidentalsPrinted=printed_accidentals)
    (assets/'expansion-report.json').write_text(json.dumps(report,indent=2)+'\n')
    tk = verovio.toolkit()
    tk.setOptions({'breaks':'none','pageWidth':60000,'pageHeight':5000,'adjustPageHeight':True,
                   'header':'none','footer':'none','svgViewBox':True,'scale':40,
                   'spacingStaff':12,'spacingSystem':0,'mnumInterval':0})
    tk.resetXmlIdSeed(612)
    assert tk.loadFile(str(assets/'display.musicxml'))
    assert tk.getPageCount()==1
    (assets/'continuous.svg').write_text(tk.renderToSVG(1))
    (assets/'continuous.mei').write_text(tk.getMEI())
    print(f'Engraved {len(played)} viewing notes', flush=True)
