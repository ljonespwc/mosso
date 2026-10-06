"""Checked MusicXML import with explicit performance order and measure bounds.

Preserve the archive as the source of truth. The derived score has unique IDs
for each performance pass; pitches for alignment are sounding MIDI pitches,
while written pitches and transposition remain in the notation.
"""
from collections import Counter
from fractions import Fraction
from pathlib import Path
import copy
import json
import zipfile
import xml.etree.ElementTree as E


def read_score(path):
    if path.suffix == '.mxl':
        with zipfile.ZipFile(path) as archive:
            container = E.fromstring(archive.read('META-INF/container.xml'))
            name = next(n.get('full-path') for n in container.iter() if n.tag.endswith('rootfile'))
            return E.fromstring(archive.read(name))
    return E.parse(path).getroot()


def import_score(path, order, destination, piece):
    original = read_score(path)
    if original.tag != 'score-partwise':
        raise ValueError('Only score-partwise MusicXML is supported')
    parts = original.findall('part')
    if len(parts) != len(piece['parts']) or len(order) != piece['bars']:
        raise ValueError('Part count or performance order differs from recipe')
    score = copy.deepcopy(original)
    for part in score.findall('part'): score.remove(part)
    # These files carry analytical theme labels as lyrics, not sung text.
    removed = Counter()
    events, rests, deferred = [], [], []
    boundaries = piece.get('bar_beats', [i*piece['beats_per_bar'] for i in range(len(order)+1)])
    variable_meter = piece.get('musicxml_variable_meter', False)
    if not isinstance(variable_meter, bool):
        raise ValueError('musicxml_variable_meter must be a boolean')
    flagged_tremolos = piece.get('musicxml_flagged_tremolos', False)
    if not isinstance(flagged_tremolos, bool):
        raise ValueError('musicxml_flagged_tremolos must be a boolean')
    if variable_meter:
        if ('bar_beats' not in piece or len(boundaries) != len(order)+1
                or boundaries[0] != 0 or any(b <= a for a,b in zip(boundaries,boundaries[1:]))):
            raise ValueError('Variable MusicXML meter requires explicit increasing measure boundaries')
    for pi, source_part in enumerate(parts):
        source_measures = source_part.findall('measure')
        states, divisions, transpose, attributes = [], None, 0, {}
        for source_measure in source_measures:
            for attr in source_measure.findall('attributes/*'):
                if attr.tag == 'time' and attr.get('number') is not None:
                    raise ValueError('Staff-specific MusicXML meters require a separate checked adapter')
                key = attr.tag if not attr.get('number') else (attr.tag, attr.get('number'))
                attributes[key] = copy.deepcopy(attr)
            if 'divisions' in attributes: divisions = int(attributes['divisions'].text)
            if 'transpose' in attributes:
                tr = attributes['transpose']
                transpose = int(tr.findtext('chromatic', '0')) + 12*int(tr.findtext('octave-change', '0'))
            time = attributes.get('time')
            if time is None or (not variable_meter and Fraction(time.findtext('beats'))*4/int(time.findtext('beat-type')) != piece['beats_per_bar']):
                raise ValueError(f'Unsupported meter in part {pi+1}, bar {source_measure.get("number")}')
            staff_count = int(attributes.get('staves', E.Element('staves')).text or '1')
            if staff_count != len(piece['parts'][pi].get('staff_clefs', [piece['parts'][pi]['clef']])):
                raise ValueError(f'Staff count differs from recipe in part {pi+1}')
            states.append((divisions, transpose, copy.deepcopy(attributes)))
        target_part = E.SubElement(score, 'part', source_part.attrib)
        for mi, source_index in enumerate(order):
            if not 0 <= source_index < len(source_measures): raise ValueError('Invalid source measure index')
            measure = copy.deepcopy(source_measures[source_index])
            source_bar = measure.get('number')
            measure.set('number', str(mi+1))
            measure.attrib.pop('width', None)
            divisions, transpose, state = states[source_index]
            if not divisions: raise ValueError('Missing divisions')
            if variable_meter:
                time = state['time']
                meter_beats = Fraction(time.findtext('beats'))*4/int(time.findtext('beat-type'))
                expected_beats = Fraction(str(boundaries[mi+1]))-Fraction(str(boundaries[mi]))
                if meter_beats != expected_beats:
                    raise ValueError(f'Meter differs from measure boundary in part {pi+1}, bar {source_bar}')
            if mi == 0 or source_index != order[mi-1]+1:
                for attr in measure.findall('attributes'): measure.remove(attr)
                attr = E.Element('attributes')
                attr.extend(state.values()); measure.insert(0, attr)
            for parent in list(measure.iter()):
                for child in list(parent):
                    if child.tag in ('lyric', 'print'):
                        removed[child.tag] += 1; parent.remove(child)
                    elif child.tag == 'repeat': parent.remove(child)
                for key in list(parent.attrib):
                    if key in ('color','default-x','default-y','relative-x','relative-y'): del parent.attrib[key]
            cursor = onset = Fraction(0)
            maximum = Fraction(0)
            note_ordinal = 0
            for ni, node in enumerate(measure):
                duration = Fraction(node.findtext('duration', '0'))/divisions
                if node.tag == 'backup': cursor -= duration
                elif node.tag == 'forward': cursor += duration
                elif node.tag == 'note':
                    note_ordinal += 1
                    chord = node.find('chord') is not None
                    if not chord: onset = cursor
                    nid = f'n{pi+1}m{mi+1}i{ni+1}'
                    node.set('id', nid)
                    event = dict(id=nid, part=pi, measure=mi+1,
                                 beat=float(boundaries[mi]+onset), duration=float(duration),
                                 source_measure=int(source_bar), source_note=int(node.attrib.pop('data-source-note',note_ordinal)),
                                 source_part=node.attrib.pop('data-source-part',source_part.get('id')),
                                 voice=node.findtext('voice','1'))
                    event['staff'] = int(node.findtext('staff','1'))
                    if 'data-source-notes' in node.attrib:
                        event['source_notes'] = json.loads(node.attrib.pop('data-source-notes'))
                    if not 1 <= event['staff'] <= staff_count:
                        raise ValueError(f'Invalid staff on {nid}')
                    if node.find('notations/fermata') is not None: event['fermata'] = True
                    if node.find('rest') is not None:
                        event['whole'] = node.find('rest').get('measure') == 'yes' or node.find('type') is None
                        rests.append(event)
                    else:
                        pitch = node.find('pitch')
                        unpitched = node.find('unpitched')
                        if pitch is None and unpitched is None:
                            raise ValueError(f'Note has neither pitch nor unpitched notation: {nid}')
                        written = ((int(pitch.findtext('octave'))+1)*12 + dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11)[pitch.findtext('step')] + int(pitch.findtext('alter','0'))) if pitch is not None else None
                        tremolo = node.find('notations/ornaments/tremolo')
                        event.update(pitch=written+transpose if written is not None else None, written_pitch=written, transpose=transpose,
                                     tie_start=node.find('tie[@type="start"]') is not None,
                                     tie_stop=node.find('tie[@type="stop"]') is not None,
                                     chord=chord, tremolo=tremolo is not None)
                        if unpitched is not None:
                            event.update(unpitched=True, display_step=unpitched.findtext('display-step'),
                                         display_octave=int(unpitched.findtext('display-octave')))
                        if node.find('grace') is not None: event['grace'] = True
                        if tremolo is not None:
                            # MusicXML tremolo strokes exclude the note's existing
                            # flag/beam. Superman's printed Violin I 119–120 uses
                            # one extra slash on eighths: measured sixteenths.
                            # Chords expand together; ties keep their boundaries.
                            strokes = int(tremolo.text)
                            note_type = node.findtext('type')
                            # Flagged shorthand is opt-in after printed-source
                            # review, preserving existing editions on rebuild.
                            measured = (strokes in (1,2) and note_type in ('whole','half','quarter')) or (flagged_tremolos and strokes == 1 and note_type == 'eighth')
                            if tremolo.get('type','single') == 'single' and measured:
                                ratio = Fraction(int(node.findtext('time-modification/normal-notes','1')),
                                                 int(node.findtext('time-modification/actual-notes','1')))
                                flags = 1 if note_type == 'eighth' else 0
                                unit = Fraction(1,2**(strokes+flags))*ratio
                                event['repeat_unit_beats'] = float(unit) if ratio == 1 else str(unit)
                            else:
                                deferred.append(dict(id=nid, part=pi, sourceMeasure=int(source_bar),
                                    reason='Free or unsupported tremolo retained; no invented subdivision'))
                        events.append(event)
                    maximum = max(maximum, onset+duration)
                    if not chord: cursor += duration
            if maximum != boundaries[mi+1]-boundaries[mi]:
                raise ValueError(f'Incomplete measure {source_bar}, part {pi+1}: {maximum} quarter beats')
            target_part.append(measure)
    assets = destination/'assets'; assets.mkdir(parents=True, exist_ok=True)
    E.indent(score)
    (assets/'source-score.musicxml').write_bytes(E.tostring(score,encoding='utf-8',xml_declaration=True))
    for filename, value in [('source-events.json',events),('rests.json',rests),
                             ('import-report.json',dict(source=str(path.name), parts=len(parts),
                              writtenBars=len(parts[0].findall('measure')), performedBars=len(order),
                              measureMap=[i+1 for i in order], removedNonmusicalElements=dict(removed),
                              retainedTremolosForReview=deferred))]:
        (assets/filename).write_text(json.dumps(value,indent=2)+'\n')
    return events, rests
