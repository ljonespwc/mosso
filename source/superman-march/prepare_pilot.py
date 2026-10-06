"""Reproduce a bounded, manually checked Superman notation pilot.

This is not an OMR program or a production importer. Source MusicXML keeps each
part's own notated duration units. A separate rational pulse map synchronizes
the 12/8 and 4/4 bars without rewriting their printed values. No audio is made.
"""
from __future__ import annotations

import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import re
import xml.etree.ElementTree as E

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DIVISIONS = 168  # Exact quarters, triplet 16ths, and 7:6 16ths.
TYPES = {'w': ('whole', Fraction(4)), 'h': ('half', Fraction(2)),
         'q': ('quarter', Fraction(1)), 'e': ('eighth', Fraction(1, 2)),
         's': ('16th', Fraction(1, 4))}
PITCH_CLASS = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)


def parse_note(token):
    match = re.fullmatch(r'(R|[A-G][b#]?\d):([whqes])(\.)?(?:@(\d+):(\d+))?', token)
    if not match:
        raise ValueError(f'Unsupported manual note token: {token}')
    pitch, short_type, dotted, actual, normal = match.groups()
    note_type, duration = TYPES[short_type]
    if dotted:
        duration *= Fraction(3, 2)
    ratio = (int(actual), int(normal)) if actual else None
    if ratio:
        duration *= Fraction(ratio[1], ratio[0])
    if pitch == 'R':
        step, alter, octave, midi = None, None, None, None
    else:
        step, accidental, octave = re.fullmatch(r'([A-G])([b#]?)(\d)', pitch).groups()
        octave = int(octave)
        alter = {'': 0, 'b': -1, '#': 1}[accidental]
        midi = (octave + 1) * 12 + PITCH_CLASS[step] + alter
    return dict(pitch=pitch, step=step, alter=alter, octave=octave,
                written_midi=midi, type=note_type, duration=duration,
                dots=int(bool(dotted)), ratio=ratio)


def child(parent, tag, value=None, **attrs):
    node = E.SubElement(parent, tag, {k.replace('_', '-'): str(v) for k, v in attrs.items()})
    if value is not None:
        node.text = str(value)
    return node


def load_source(path=HERE / 'pilot-notes.json'):
    data = json.loads(path.read_text())
    source = HERE / data['source_file']
    actual_hash = hashlib.sha256(source.read_bytes()).hexdigest()
    if actual_hash != data['source_sha256']:
        raise ValueError('The original PDF no longer matches the audited source')
    return data


def pulse_events(data):
    """Derive common musical pulses while retaining all local notation units."""
    first, last = data['scope']['first_bar'], data['scope']['last_bar']
    pulses = Fraction(data['scope']['shared_pulses_per_bar'])
    result = []
    for part in data['parts']:
        if [m['bar'] for m in part['measures']] != list(range(first, last + 1)):
            raise ValueError(f'Pilot coverage is incomplete for {part["id"]}')
        for measure in part['measures']:
            local_total = Fraction(measure['meter'][0] * 4, measure['meter'][1])
            scale = pulses / local_total
            local_onset = Fraction(0)
            for ordinal, token in enumerate(measure['notes'], 1):
                note = parse_note(token)
                ties = [kind for index, kind in measure.get('ties', []) if index == ordinal]
                onset = (measure['bar'] - first) * pulses + local_onset * scale
                duration = note['duration'] * scale
                result.append(dict(
                    id=f'sm-{part["id"]}-b{measure["bar"]}-n{ordinal}',
                    part=part['id'], source_measure=measure['bar'], source_note=ordinal,
                    source_pdf_page=measure['pdf_page'], source_system=measure['system'],
                    source_sha256=data['source_sha256'], token=token,
                    local_meter=measure['meter'], local_onset=str(local_onset),
                    local_duration=str(note['duration']), pulses_per_local_quarter=str(scale),
                    pulse_onset=str(onset), pulse_duration=str(duration),
                    written_pitch=note['written_midi'],
                    sounding_pitch=(note['written_midi'] + part['transpose_chromatic'])
                    if note['written_midi'] is not None else None,
                    rest=note['pitch'] == 'R', tie_start='start' in ties,
                    tie_stop='stop' in ties,
                    attack=note['pitch'] != 'R' and 'stop' not in ties))
                local_onset += note['duration']
            if local_onset != local_total:
                raise ValueError(f'{part["id"]} bar {measure["bar"]}: {local_onset}, expected {local_total}')
    # Validate real tie endpoints, including across a barline, rather than merely
    # treating every stop flag as permission to suppress an attack.
    for part in data['parts']:
        pending = None
        for event in (e for e in result if e['part'] == part['id']):
            if event['tie_stop']:
                if (pending is None or pending['sounding_pitch'] != event['sounding_pitch'] or
                        Fraction(pending['pulse_onset']) + Fraction(pending['pulse_duration']) != Fraction(event['pulse_onset'])):
                    raise ValueError(f'Unmatched or non-contiguous tie at {event["id"]}')
                pending = None
            elif pending is not None:
                raise ValueError(f'Missing tie continuation before {event["id"]}')
            if event['tie_start']:
                pending = event
        if pending is not None:
            raise ValueError(f'Open tie at pilot boundary: {pending["id"]}')
    return result


def direction(measure, kind, value=None, number=1):
    node = child(measure, 'direction', placement='below' if kind != 'rehearsal' else 'above')
    dt = child(node, 'direction-type')
    if kind == 'dynamic':
        child(child(dt, 'dynamics'), value)
    elif kind == 'rehearsal':
        child(dt, 'rehearsal', value)
    else:
        child(dt, 'wedge', type=kind, number=number)


def make_xml(data, selected_parts=None):
    root = E.Element('score-partwise', version='4.0')
    child(child(root, 'work'), 'work-title', data['title'])
    ident = child(root, 'identification')
    child(ident, 'creator', data['composer'], type='composer')
    child(ident, 'rights', 'Original score: ©1978 Warner-Tamerlane Publishing Corp. All rights reserved. Local transcription study only.')
    child(ident, 'source', data['source_url'])
    misc = child(ident, 'miscellaneous')
    for key, value in [('source-sha256', data['source_sha256']),
                       ('scope', 'Two parts only; bars 41–49; manually entered from the scanned separate parts'),
                       ('duration-basis', 'Local notated quarters per part. Use pulse-events.json for synchronized musical pulses; do not infer a shared quarter clock.')]:
        child(misc, 'miscellaneous-field', value, name=key)
    plist = child(root, 'part-list')
    parts = [p for p in data['parts'] if selected_parts is None or p['id'] in selected_parts]
    for part in parts:
        sp = child(plist, 'score-part', id=f'P-{part["id"]}')
        child(sp, 'part-name', part['name'])
        child(sp, 'part-abbreviation', 'Fl. I' if part['id'] == 'flute1' else 'Hn. I')
    for part in parts:
        target = child(root, 'part', id=f'P-{part["id"]}')
        previous_meter = None
        for mi, measure in enumerate(part['measures']):
            tm = child(target, 'measure', number=measure['bar'])
            if mi == 0 or measure['meter'] != previous_meter:
                attr = child(tm, 'attributes')
                if mi == 0:
                    child(attr, 'divisions', DIVISIONS)
                    child(child(attr, 'key'), 'fifths', part['fifths'])
                time = child(attr, 'time')
                child(time, 'beats', measure['meter'][0]); child(time, 'beat-type', measure['meter'][1])
                if mi == 0:
                    clef = child(attr, 'clef'); child(clef, 'sign', 'G'); child(clef, 'line', 2)
                    if part['transpose_chromatic']:
                        tr = child(attr, 'transpose')
                        child(tr, 'diatonic', -4); child(tr, 'chromatic', part['transpose_chromatic'])
            previous_meter = measure['meter']
            if 'rehearsal' in measure:
                direction(tm, 'rehearsal', measure['rehearsal'])
            parsed = [parse_note(token) for token in measure['notes']]
            accidental_state = {}
            for ordinal, note in enumerate(parsed, 1):
                for index, dyn in measure.get('dynamics', []):
                    if ordinal == index:
                        direction(tm, 'dynamic', dyn)
                for index, kind, number in measure.get('wedges', []):
                    if ordinal == index and kind != 'stop_after':
                        direction(tm, kind, number=number)
                n = child(tm, 'note', id=f'sm-{part["id"]}-b{measure["bar"]}-n{ordinal}')
                if note['pitch'] == 'R':
                    child(n, 'rest', **({'measure': 'yes'} if measure.get('whole_measure_rest') else {}))
                else:
                    p = child(n, 'pitch'); child(p, 'step', note['step'])
                    if note['alter']:
                        child(p, 'alter', note['alter'])
                    child(p, 'octave', note['octave'])
                duration = note['duration'] * DIVISIONS
                if duration.denominator != 1:
                    raise ValueError('Divisions do not exactly represent a source duration')
                child(n, 'duration', int(duration))
                ties = [kind for index, kind in measure.get('ties', []) if index == ordinal]
                for kind in ties:
                    child(n, 'tie', type=kind)
                child(n, 'voice', 1)
                if not measure.get('whole_measure_rest'):
                    child(n, 'type', note['type'])
                    for _ in range(note['dots']):
                        child(n, 'dot')
                if note['pitch'] != 'R':
                    key_alter = 1 if part['fifths'] == 1 and note['step'] == 'F' else 0
                    prior = accidental_state.get((note['step'], note['octave']), key_alter)
                    if note['alter'] != prior:
                        child(n, 'accidental', {-1: 'flat', 0: 'natural', 1: 'sharp'}[note['alter']])
                    accidental_state[(note['step'], note['octave'])] = note['alter']
                if note['ratio']:
                    mod = child(n, 'time-modification')
                    child(mod, 'actual-notes', note['ratio'][0]); child(mod, 'normal-notes', note['ratio'][1])
                for first, last in measure.get('beams', []):
                    if first <= ordinal <= last and note['pitch'] != 'R':
                        pitched = [i for i in range(first, last + 1) if parsed[i - 1]['pitch'] != 'R']
                        state = 'begin' if ordinal == pitched[0] else 'end' if ordinal == pitched[-1] else 'continue'
                        child(n, 'beam', state, number=1)
                        if note['type'] == '16th':
                            prev16 = ordinal > first and parsed[ordinal - 2]['type'] == '16th' and parsed[ordinal - 2]['pitch'] != 'R'
                            next16 = ordinal < last and parsed[ordinal]['type'] == '16th' and parsed[ordinal]['pitch'] != 'R'
                            second = ('continue' if prev16 and next16 else 'end' if prev16 else 'begin' if next16 else 'backward hook')
                            child(n, 'beam', second, number=2)
                notations = E.Element('notations')
                for kind in ties:
                    child(notations, 'tied', type=kind)
                for index, kind, number in measure.get('slurs', []):
                    if ordinal == index:
                        child(notations, 'slur', type=kind, number=number,
                              placement='below' if part['id'] == 'horn1' else 'above')
                for first, last in measure.get('tuplets', []):
                    if ordinal == first:
                        child(notations, 'tuplet', type='start', number=1, bracket='no', show_number='actual')
                    if ordinal == last:
                        child(notations, 'tuplet', type='stop', number=1)
                arts = [kind for index, kind in measure.get('articulations', []) if index == ordinal]
                if arts:
                    group = child(notations, 'articulations')
                    for kind in arts:
                        child(group, kind, **({'type': 'up'} if kind == 'strong-accent' else {}))
                if len(notations):
                    n.append(notations)
                for index, kind, number in measure.get('wedges', []):
                    if ordinal == index and kind == 'stop_after':
                        direction(tm, 'stop', number=number)
            if mi == len(part['measures']) - 1:
                # A normal barline, not an invented final ending for this excerpt.
                child(child(tm, 'barline', location='right'), 'bar-style', 'regular')
    E.indent(root)
    return root


def write_xml(root, path):
    path.write_bytes(E.tostring(root, encoding='utf-8', xml_declaration=True))


def render(xml_path, output):
    import cairosvg
    import verovio
    toolkit = verovio.toolkit()
    toolkit.setOptions(dict(pageWidth=2100, pageHeight=6000, scale=55,
                           adjustPageHeight=True, header='none', footer='none',
                           svgViewBox=True, mnumInterval=1, breaks='auto',
                           spacingSystem=12, spacingStaff=14))
    if not toolkit.loadFile(str(xml_path)):
        raise ValueError(f'Verovio could not load {xml_path}')
    for page in range(1, toolkit.getPageCount() + 1):
        svg = toolkit.renderToSVG(page)
        svg_path = output / f'{xml_path.stem}-{page}.svg'
        svg_path.write_text(svg)
        cairosvg.svg2png(bytestring=svg.encode(), write_to=str(svg_path.with_suffix('.png')),
                        output_width=1800, background_color='white')
    (output / f'{xml_path.stem}.mei').write_text(toolkit.getMEI())
    return toolkit.getLog()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    output = args.output.resolve()
    scratch = (ROOT / 'scratch').resolve()
    if output == scratch or not output.is_relative_to(scratch):
        raise ValueError('Generated source review must use a new directory under scratch/')
    if output.exists() and (not output.is_dir() or any(output.iterdir())):
        raise ValueError('Use a new or empty output directory')
    data = load_source()
    events = pulse_events(data)
    output.mkdir(parents=True, exist_ok=True)
    write_xml(make_xml(data), output / 'source-pilot.musicxml')
    logs = {}
    for part in data['parts']:
        path = output / f'source-{part["id"]}.musicxml'
        write_xml(make_xml(data, [part['id']]), path)
        logs[part['id']] = render(path, output)
    (output / 'pulse-events.json').write_text(json.dumps(events, indent=2) + '\n')
    report = dict(source_sha256=data['source_sha256'], scope=data['scope'],
                  method='Manual entry, source visual comparison, rational pulse mapping, independent part engraving',
                  complete_piece=False, human_audio_acquired=(HERE / 'recording.flac').is_file(), production_importer_changed=False,
                  part_count=len(data['parts']), source_records=len(events),
                  pitched_records=sum(not e['rest'] for e in events),
                  attacks=sum(e['attack'] for e in events),
                  transposition={'flute1': 0, 'horn1': -7},
                  local_meter_changes={'flute1': [[41, '12/8']], 'horn1': [[41, '12/8'], [43, '4/4'], [49, '12/8']]},
                  verovio_logs=logs,
                  limitations=['Nine bars and two instrumental parts only; not the full march.',
                    'Source MusicXML stores part-local durations; synchronized events use the separate explicit pulse map.',
                    'This notation build does not include recording alignment, full-player integration, or complete orchestral conversion.'])
    (output / 'review.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({k: report[k] for k in ('part_count', 'source_records', 'pitched_records', 'attacks', 'scope')}, indent=2))


if __name__ == '__main__':
    main()
