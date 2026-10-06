"""Complete, source-addressed Superman transcription on four common pulses."""
from pathlib import Path
import hashlib
import json
import xml.etree.ElementTree as E
from pulse_adapter import import_pulse_score, validate_source, prepare_notation

HERE = Path(__file__).resolve().parent


def inputs(directory):
    return [directory / name for name in (
        'superman-march.musicxml', 'full-source-status.json',
        'adapter_superman.py', 'pulse_adapter.py')]


def validate(piece):
    if (piece['bars'], piece['beats_per_bar'], len(piece['parts'])) != (124, 4, 35):
        raise ValueError('Superman requires all 124 bars, 35 instrument parts, and 4 common pulses/bar')
    status = json.loads((HERE / 'full-source-status.json').read_text())
    source = HERE / 'superman-march.musicxml'
    if hashlib.sha256(source.read_bytes()).hexdigest() != status['source_xml_sha256']:
        raise ValueError('Superman editable source changed; review and update its source-status hash')
    score = E.parse(source).getroot()
    for expected, part in zip(piece['parts'], score.findall('part')):
        if expected.get('source_part') != part.get('id').removeprefix('P-'):
            raise ValueError('Superman recipe part order differs from the source')
        clefs = [c.findtext('sign') for c in part.findall('measure/attributes/clef')]
        if expected.get('staff_clefs', [expected['clef']]) != clefs:
            raise ValueError('Superman recipe staff clefs differ from the source')
    if sum(len(p.get('staff_clefs', [p['clef']])) for p in piece['parts']) != 37:
        raise ValueError('Keep both piano and harp staves')


def import_score(destination, directory, piece):
    validate(piece)
    result = import_pulse_score(directory / 'superman-march.musicxml', destination, piece)
    path = destination / 'assets/import-report.json'
    report = json.loads(path.read_text())
    report.update(sourceStatus=json.loads((directory / 'full-source-status.json').read_text()),
                  source='superman-march.musicxml', completeWrittenScore=True,
                  independentFullNoteAudit=False, sourcePerformerIdentities=33,
                  separateInstrumentParts=35, sourceStaves=37,
                  restoredPrintedBars=[9, 10, 17], sourceHarpGlissandi=21,
                  sourcePolicy='Illustrative harp scales carry no invented timed attacks; 8va retained as equivalent ledger pitches.')
    path.write_text(json.dumps(report, indent=2) + '\n')
    return result
