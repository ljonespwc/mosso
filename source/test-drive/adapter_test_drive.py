"""Pinned cue transcription with narrow printed-reference repairs.

No orchestration reconstruction: unresolved group identities stay explicit.
The untouched source-only preparation remains separately reproducible.
"""
import json
import copy
import xml.etree.ElementTree as E
from prepare_source import inspect_source, SHA256, GROUPED
from import_musicxml import import_score as import_xml
from notation_corrections import apply_corrections


def inputs(directory):
    return [directory / 'test-drive-original.mxl', directory / 'prepare_source.py',
            directory / 'adapter_test_drive.py', directory / 'notation_corrections.py',
            directory / 'reference/manuscript-page-04.jpg', directory / 'reference/manuscript-page-09.jpg']


def validate(piece):
    if (piece['bars'], piece['beats_per_bar'], len(piece['parts'])) != (70, 4, 36):
        raise ValueError('Test Drive diagnostic requires 70 performed bars and 36 source parts')
    if piece.get('source_measures') != list(range(2, 72)) or piece.get('bar_beats') != [0] + list(range(2, 279, 4)):
        raise ValueError('Expected the documented two-quarter pickup and original bars 2–71')
    _, expected, _ = inspect_source()
    for actual, source in zip(piece['parts'], expected['parts']):
        if actual.get('staff_clefs', [actual['clef']]) != source.get('staff_clefs', [source['clef']]):
            raise ValueError('Keep all 38 original source staves')
    if not piece.get('source_staff_diagnostic'):
        raise ValueError('This edition has unresolved grouped players; diagnostic flag required')


def import_score(destination, directory, piece):
    validate(piece)
    score, _, roster = inspect_source()
    if score.find('.//repeat') is not None:
        raise ValueError('Unexpected repeat: review exact recorded performance order')
    # The acquired soundtrack starts during the transcription's silent lead-in.
    # Omit one completely empty bar and the next two empty quarters, never
    # compress them into an invented tempo. Keep original note addresses.
    score = copy.deepcopy(score)
    corrections = apply_corrections(score)
    removed = []
    clipped = []
    for part in score.findall('part'):
        first, pickup = part.findall('measure')[:2]
        if any(n.find('rest') is None for n in first.findall('note')):
            raise ValueError('Count-in bar contains musical notes')
        if first.findtext('attributes/divisions') != '24':
            raise ValueError('Pinned source divisions changed')
        for ordinal, note in enumerate(pickup.findall('note'), 1):
            note.set('data-source-note', str(ordinal))
        # Every source voice starts with either a full-bar rest or half rest.
        first_by_voice = {}
        for note in pickup.findall('note'):
            key = (note.findtext('staff', '1'), note.findtext('voice', '1'))
            first_by_voice.setdefault(key, note)
        for note in first_by_voice.values():
            if note.find('rest') is None or note.findtext('duration') not in ('48', '96'):
                raise ValueError('Opening two quarters must be wholly silent in every voice')
            address = dict(part=part.get('id'), sourceMeasure=2, sourceNote=int(note.get('data-source-note')))
            if note.findtext('duration') == '48':
                pickup.remove(note); removed.append(address)
            else:
                note.find('duration').text = '48'; clipped.append(address)
        for backup in pickup.findall('backup'):
            if backup.findtext('duration') != '96':
                raise ValueError('Unexpected opening voice cursor')
            backup.find('duration').text = '48'
        pickup.set('implicit', 'yes')
    assets = destination / 'assets'
    assets.mkdir(parents=True, exist_ok=True)
    normalized = assets / 'performed-source.musicxml'
    normalized.write_bytes(E.tostring(score, encoding='utf-8', xml_declaration=True))
    events, rests = import_xml(normalized, list(range(1, 71)), destination, piece)
    if (len(events), len(rests)) != (7807, 1961):
        raise ValueError('Pinned source event coverage changed')
    report = json.loads((assets / 'import-report.json').read_text())
    report.update(source='test-drive-original.mxl', sourceSha256=SHA256, sourceCorrections=corrections, sourceStaffDiagnostic=True,
                  independentPlayerAssignment=False, groupedSourceParts=list(GROUPED),
                  sourceStaves=38, omittedInstrument='electric guitar',
                  silentLeadIn=dict(omittedQuarterBeats=6, omittedWholeSourceBar=1,
                                   shortenedSourceBar=2, performedPickupQuarterBeats=2,
                                   removedPickupRests=removed, shortenedPickupRests=clipped,
                                   omittedFirstBarRestSymbols=38, omittedSoundingEvents=0),
                  correctedViolinIIShorthand='28 spurious strokes removed against manuscript page4, bars17–20',
                  originalNoteRecords=7811, derivedNoteRecords=7807,
                  auxiliaryNotesRepresentedAsTrill=4,
                  orchestrationReview='reference/README.md')
    (assets / 'import-report.json').write_text(json.dumps(report, indent=2) + '\n')
    (assets / 'source-roster-review.json').write_text(json.dumps(roster, indent=2) + '\n')
