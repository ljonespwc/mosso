"""Complete Summer finale, with explicit reference-checked edition repairs."""
import copy
import hashlib
import json
import xml.etree.ElementTree as E
from import_musicxml import import_score as import_xml, read_score


def inputs(directory):
    return [directory/'summer-3.mxl', directory/'notation-corrections.json',
            directory/'reference/summer-lys.zip']


def validate(piece):
    if (piece['bars'], piece['beats_per_bar'], len(piece['parts'])) != (130, 3, 5):
        raise ValueError('Summer III requires 130 bars in 3/4 and five separate string parts')


def notation_source(source, corrections):
    score = copy.deepcopy(source)
    parts = score.findall('part')
    for part in parts:
        for measure in part.findall('measure'):
            for ordinal, note in enumerate(measure.findall('note'), 1):
                note.set('data-source-note',str(ordinal))
                note.set('data-source-part',part.get('id'))
    for repair in corrections['pitches']:
        note = parts[repair['part']-1].findall('measure')[repair['bar']-1].findall('note')[repair['note']-1]
        pitch = note.find('pitch')
        before = [pitch.findtext('step'), int(pitch.findtext('alter','0')), int(pitch.findtext('octave'))]
        if before != repair['from']:
            raise ValueError(f'Pitch correction no longer matches its source: {repair}')
        for child in list(pitch): pitch.remove(child)
        step, alter, octave = repair['to']
        E.SubElement(pitch,'step').text = step
        if alter: E.SubElement(pitch,'alter').text = str(alter)
        E.SubElement(pitch,'octave').text = str(octave)
        for accidental in note.findall('accidental'): note.remove(accidental)
    # Restore the solo double-stops that this transcription assigned to Violin I.
    # Keep the original part/note address on each moved note for traceability.
    for bar in corrections['soloVoiceBars']:
        solo = parts[0].findall('measure')[bar-1]
        orchestral = parts[1].findall('measure')[bar-1]
        notes = orchestral.findall('note')
        if len(notes)!=1 or notes[0].findtext('duration')!='12' or notes[0].find('pitch') is None:
            raise ValueError(f'Unexpected double-stop source at bar {bar}')
        held = notes[0]
        orchestral.remove(held)
        rest = E.SubElement(orchestral,'note')
        E.SubElement(rest,'rest',measure='yes')
        E.SubElement(rest,'duration').text='12'
        E.SubElement(rest,'voice').text='1'
        low = bar < 55
        for note in solo.findall('note'):
            note.find('voice').text = '1' if low else '2'
            stem = note.find('stem')
            if stem is not None: stem.text = 'up' if low else 'down'
        held.find('voice').text='2' if low else '1'
        stem=held.find('stem')
        if stem is not None: stem.text='down' if low else 'up'
        backup=E.Element('backup');E.SubElement(backup,'duration').text='12'
        solo.extend([backup,held])
    for chain in corrections['ties']:
        for i, bar in enumerate(chain['bars']):
            measure=parts[chain['part']-1].findall('measure')[bar-1]
            note=next(n for n in measure.findall('note') if n.findtext('voice','1')==chain['voice'])
            if note.findall('tie'): raise ValueError('Tie correction already present')
            notation=note.find('notations')
            if notation is None: notation=E.SubElement(note,'notations')
            types=(['stop'] if i else [])+(['start'] if i<len(chain['bars'])-1 else [])
            for kind in types:
                note.insert(list(note).index(note.find('duration'))+1,E.Element('tie',type=kind))
                E.SubElement(notation,'tied',type=kind)
    return score


def import_score(destination, directory, piece):
    source=directory/'summer-3.mxl'
    if hashlib.sha256(source.read_bytes()).hexdigest()!='112a0b39f767c204f251e6c01b23fb3089c7547cb9506cc3a5d2119189782ddb':
        raise ValueError('Source edition changed; review its correction map')
    score=read_score(source)
    expected_names = ['Violon Principal', 'Premier Violon', 'Second Violon', 'Alto', 'Violoncelle']
    names = [' '.join(p.findtext('part-name', '').split()) for p in score.findall('part-list/score-part')]
    if names != expected_names:
        raise ValueError('Vivaldi source part identities changed; review the edition')
    for part in score.findall('part'):
        measures = part.findall('measure')
        if [m.get('number') for m in measures] != [str(i) for i in range(1, 131)]:
            raise ValueError('Expected all 130 written measures in every part')
        if part.findall('.//repeat') or part.findall('.//note[@print-object="no"]'):
            raise ValueError('Unexpected repeats or hidden notes; review performance order')
    corrections=json.loads((directory/'notation-corrections.json').read_text())
    corrected=notation_source(score,corrections)
    destination.mkdir(parents=True,exist_ok=True)
    path=destination/'checked-source.musicxml'
    E.indent(corrected)
    path.write_bytes(E.tostring(corrected,encoding='utf-8',xml_declaration=True))
    import_xml(path,list(range(130)),destination,piece)
    report_path=destination/'assets/import-report.json'
    report=json.loads(report_path.read_text())
    report.update(source=source.name, notationCorrections=corrections)
    report_path.write_text(json.dumps(report,indent=2)+'\n')
