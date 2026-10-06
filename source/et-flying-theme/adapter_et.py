"""Checked E.T. source and printed-reference player preparation."""
from collections import Counter
from fractions import Fraction
from pathlib import Path
import argparse
import hashlib
import json
import sys
import xml.etree.ElementTree as E

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'app/tools'))
from import_musicxml import import_score as import_xml, read_score

SHA256 = '61a1d1f09bfd29be283b3fea0b36125cd558b26475bde960104c63cbd3058650'
SOURCE_NAME = 'Flying_Theme.mxl'
TUPLET_COUNTS = {('P1', 62): 9, ('P2', 62): 9, ('P6', 62): 9,
                ('P8', 35): 7, ('P8', 37): 7, ('P24', 70): 14,
                ('P29', 35): 7, ('P29', 37): 7, ('P29', 39): 7, ('P29', 41): 7}


def inputs(directory):
    return [directory/SOURCE_NAME, Path(__file__), directory/'player_assignments.py',
            directory/'player-assignments.md', directory/'reference/conductor/provenance.json',
            *sorted((directory/'reference/conductor').glob('page-*.jpg'))]


def validate(piece):
    expected = [0]
    for bar in range(1, 90):
        expected.append(expected[-1] + (4 if bar <= 8 or 79 <= bar <= 82 else 6))
    part_count = 36 if piece.get('player_assignments_checked') else 30
    if ((piece.get('bars'), len(piece.get('parts', []))) != (89, part_count)
            or piece.get('bar_beats') != expected or piece.get('musicxml_variable_meter') is not True):
        raise ValueError('E.T. requires all 89 bars, the checked part roster, and changing-meter bounds')


def normalize_tuplets(score):
    """Restore exact 7/9-tuplets from explicit notation, preserving other durations.

    MuseScore 3.6 rounded septuplet durations to 69 ticks and nonuplets to 53
    at 480 divisions. Multiplying divisions and every tick quantity by 63
    permits both exact ratios. The affected notes are explicitly pinned;
    unexpected spelling, counts, or rounding fail instead of being guessed.
    """
    changes, counts = [], Counter()
    for part in score.findall('part'):
        for measure in part.findall('measure'):
            divisions = measure.find('attributes/divisions')
            if divisions is not None:
                if divisions.text != '480':
                    raise ValueError('E.T. source divisions changed')
                divisions.text = str(480*63)
            # Offsets as well as durations are MusicXML division units.
            for ticks in measure.findall('.//duration') + measure.findall('.//offset'):
                ticks.text = str(int(ticks.text)*63)
            for ordinal, note in enumerate(measure.findall('note'), 1):
                ratio = note.find('time-modification')
                if ratio is None or ratio.findtext('actual-notes') not in ('7', '9'):
                    continue
                address = (part.get('id'), int(measure.get('number')))
                actual = int(ratio.findtext('actual-notes'))
                expected_ticks = 69 if actual == 7 else 53
                if (address not in TUPLET_COUNTS or note.findtext('type') != '16th'
                        or note.findall('dot') or ratio.findtext('normal-notes') != '4'
                        or note.findtext('duration') != str(expected_ticks*63)):
                    raise ValueError(f'Unexpected E.T. tuplet at {address}, note {ordinal}')
                corrected = Fraction(480*63, actual)
                if corrected.denominator != 1:
                    raise ValueError('Tuplet normalization is not integral')
                note.find('duration').text = str(int(corrected))
                counts[address] += 1
                changes.append(dict(source_part=address[0], source_measure=address[1], source_note=ordinal,
                                    fromQuarterBeats=str(Fraction(expected_ticks, 480)),
                                    toQuarterBeats=str(Fraction(1, actual)),
                                    reason='Exact ratio explicitly notated in MusicXML'))
    if dict(counts) != TUPLET_COUNTS:
        raise ValueError('E.T. tuplet normalization coverage changed')
    return changes


def normalize_annotations(score):
    """Close explicit source spans without changing event timing or pitches."""
    directions=[]
    for part in score.findall('part'):
        for measure in part.findall('measure'):
            for direction in measure.findall('direction'):
                if direction.find('direction-type/dashes') is None: continue
                if (measure.get('number')!='53' or direction.find('staff') is not None
                        or part.find('measure/attributes/staves') is not None):
                    raise ValueError('E.T. dash direction shape changed')
                # MusicXML's implicit staff 1 is correct, but Verovio's dash
                # stop lookup needs it explicit once the part has an offset.
                E.SubElement(direction,'staff').text='1'
                directions.append(dict(sourcePart=part.get('id'),sourceMeasure=53,
                    kind='explicit-direction-staff',staff=1))
    if len(directions)!=22: raise ValueError('E.T. dash direction count changed')
    harp_measure=score.findall('part')[24].findall('measure')[15]
    harp=harp_measure.findall('note')
    high,low=harp[2],harp[11]
    if (high.findtext('pitch/step')!='G' or high.findtext('pitch/octave')!='6'
            or low.findtext('pitch/step')!='F' or low.findtext('pitch/octave')!='4'
            or low.find('notations/glissando[@number="2"][@type="start"]') is None
            or high.find('notations/glissando[@number="2"]') is not None):
        raise ValueError('E.T. printed harp endpoint shape changed')
    # Conductor page 6, bar 16: lower-staff upward gliss reaches the
    # existing G6 before the subsequent downward gliss. Only close that line.
    high.find('notations').insert(0,E.Element('glissando',{'type':'stop','number':'2','line-type':'wavy'}))
    # This source serializes the upper voice before the lower one. Verovio
    # does not resolve a gliss stop encountered before its start, so put the
    # lower voice first while retaining the same full-bar backup and timing.
    for ordinal,note in enumerate(harp,1):
        note.set('data-source-part','P25');note.set('data-source-note',str(ordinal))
    layout=harp_measure.findall('print')
    nodes=[n for n in harp_measure if n.tag!='print']
    if (len(nodes)!=14 or nodes[3].tag!='backup'
            or nodes[3].findtext('duration')!=str(6*30240)
            or any(n.tag!='note' for i,n in enumerate(nodes) if i!=3)):
        raise ValueError('E.T. harp voice serialization changed')
    harp_measure[:]=layout+nodes[4:]+[nodes[3]]+nodes[:3]
    return directions+[dict(sourcePart='P25',sourceMeasure=16,sourceNote=3,
        kind='printed-glissando-stop',number=2,voiceSerialization=[2,1],
        reference='conductor/page-06.jpg')]


def import_score(destination, directory, piece):
    validate(piece)
    source = directory/SOURCE_NAME
    if hashlib.sha256(source.read_bytes()).hexdigest() != SHA256:
        raise ValueError('E.T. transcription changed; recheck source and normalization')
    score = read_score(source)
    if (len(score.findall('part')), piece.get('bars')) != (30, 89):
        raise ValueError('E.T. proof requires all 30 encoded parts and 89 bars')
    for part in score.findall('part'):
        if [m.get('number') for m in part.findall('measure')] != [str(i) for i in range(1, 90)]:
            raise ValueError('E.T. source measure sequence changed')
        if part.find('.//repeat') is not None:
            raise ValueError('Unexpected repeat; performance order needs review')
    corrections = normalize_tuplets(score)
    assignments = None
    annotations=[]
    if piece.get('player_assignments_checked'):
        from player_assignments import split_players
        reference=json.loads((directory/'reference/conductor/provenance.json').read_text())
        for page in reference['pages']:
            path=directory/'reference/conductor'/page['file']
            if hashlib.sha256(path.read_bytes()).hexdigest()!=page['sha256']:
                raise ValueError(f'E.T. printed reference changed: {page["file"]}')
        annotations=normalize_annotations(score)
        score, assignments = split_players(score, piece)
    assets = destination/'assets'
    assets.mkdir(parents=True, exist_ok=True)
    normalized = assets/'normalized-source.musicxml'
    E.indent(score)
    normalized.write_bytes(E.tostring(score, encoding='utf-8', xml_declaration=True))
    events, rests = import_xml(normalized, list(range(89)), destination, piece)
    imported = E.parse(assets/'source-score.musicxml').getroot()
    notes = {n.get('id'): n for n in imported.findall('.//note')}
    measured = []
    for event in events:
        note = notes[event['id']]
        tremolo = note.find('notations/ornaments/tremolo')
        if (event['source_part'] in ('P26', 'P27', 'P28') and tremolo is not None
                and tremolo.get('type', 'single') == 'single' and tremolo.text == '1'
                and note.findtext('type') == 'eighth'):
            # Explicit one-stroke eighth shorthand means sixteenths. The
            # printed Violin II opening and bars 34ff confirm this edition.
            event['repeat_unit_beats'] = .25
            measured.append(event['id'])
    if len(measured) != 480:
        raise ValueError('E.T. measured eighth-note shorthand coverage changed')
    (assets/'source-events.json').write_text(json.dumps(events, indent=2)+'\n')
    report = json.loads((assets/'import-report.json').read_text())
    report['retainedTremolosForReview'] = [r for r in report['retainedTremolosForReview'] if r['id'] not in set(measured)]
    report.update(source=SOURCE_NAME, sourceSha256=SHA256,
                  status='printed-player-assignments' if assignments else 'transcription-proof',
                  normalization=corrections, independentPlayersVerified=bool(assignments),
                  measuredEighthShorthand=measured,
                  recordingAligned=False,
                  pendingReview=['Combined wind/brass source assignments',
                                 'Printed-edition pitch and ornament comparison',
                                 'Human recording alignment and listening review'])
    if assignments:
        report['playerAssignments'] = assignments
        report['annotationCorrections'] = annotations
        multiplicity=Counter((e['source_part'],e['source_measure'],e['source_note']) for e in events)
        report['playerAssignmentCounts'] = dict(originalSoundingEvents=len(multiplicity),
            outputSoundingEvents=len(events),
            explicitUnisonCopies=sum(n-1 for n in multiplicity.values()),
            sourceEventsRoutedByPrintedPlayerRules=len(assignments),
            piccoloOctaveCorrections=sum(bool(a['octaveCorrection']) for a in assignments),
            sourceEventMultiplicity=dict(Counter(multiplicity.values())))
        report['assignmentEvidence'] = 'player-assignments.md; reference/conductor/provenance.json'
        report['generatedRests'] = [r['id'] for r in rests if r['source_note']==0]
        report['pendingReview'].remove('Combined wind/brass source assignments')
    (assets/'import-report.json').write_text(json.dumps(report, indent=2)+'\n')
    (assets/'piece.json').write_text(json.dumps(piece, indent=2)+'\n')
    return events, rests


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--engrave', action='store_true', help='Also create untimed notation proof')
    args = parser.parse_args()
    output = args.output.resolve()
    if (not output.is_relative_to(ROOT/'scratch') or output.is_symlink()
            or (output.exists() and any(output.iterdir()))):
        parser.error('Use a new or empty directory under scratch/')
    descriptor = json.loads((Path(__file__).parent/'preparation.json').read_text())
    events, rests = import_score(output, Path(__file__).parent, descriptor['piece'])
    from prepare_piece import validate_source
    checked = validate_source(output/'assets', descriptor['piece'])
    if args.engrave:
        from prepare_notation import prepare
        prepare(output/'assets')
    (output/'review.json').write_text(json.dumps(dict(status='transcription-proof',
        recordingAligned=False, independentPlayersVerified=False, sourceCheck=checked), indent=2)+'\n')
    print(f'E.T. source proof: {len(events)} notes, {len(rests)} rests; no audio or playback timing.')


if __name__ == '__main__':
    main()
