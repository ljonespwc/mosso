"""Pinned S3 finale: 24 independent parts, source-preserving corrections."""
from pathlib import Path
from fractions import Fraction
import hashlib
import copy
import json
import xml.etree.ElementTree as E
from import_musicxml import import_score as import_xml, read_score

SHA256 = 'c000fce48720291a25ba0aebdf68a46da26226816e98a161d67635fb7bd7abbf'


def inputs(directory):
    return [directory/'Dvorak_Op95_4.musicxml']


def validate(piece):
    if (piece['bars'], piece['beats_per_bar'], len(piece['parts'])) != (348, 4, 24):
        raise ValueError('The complete finale requires 348 bars, 4/4, and 24 independent parts')


def import_score(destination, directory, piece):
    source = directory/'Dvorak_Op95_4.musicxml'
    if hashlib.sha256(source.read_bytes()).hexdigest() != SHA256:
        raise ValueError('S3 edition changed; review the pinned source and corrections')
    score = read_score(source)
    for part in score.findall('part'):
        if [m.get('number') for m in part.findall('measure')] != [str(i) for i in range(1,349)]:
            raise ValueError('Expected every written measure in every instrumental part')
        if part.find('.//repeat') is not None:
            raise ValueError('Unexpected repeat structure; review performance order')
    assets = destination/'assets'; assets.mkdir(parents=True, exist_ok=True)
    corrections = []
    # The S3 export moves low B and G timpani notes up an octave. Simrock's
    # bass-clef notation and the independent mike320 transcription agree below.
    for measure in score.findall('part')[17].findall('measure'):
        for ordinal,note in enumerate(measure.findall('note'),1):
            p = note.find('pitch')
            if p is not None and p.findtext('octave') == '3' and p.findtext('step') in ('B','G'):
                corrections.append(dict(part='P18', measure=int(measure.get('number')), note=ordinal,
                    fromPitch=p.findtext('step')+'3', toPitch=p.findtext('step')+'2'))
                p.find('octave').text = '2'
    if len(corrections) != 138:
        raise ValueError('Timpani correction coverage changed')
    # Simrock p. 240, third bar (91): the continuing a2 indication gives both
    # flutes one whole-note D6 trill. S3's first part is one octave too high;
    # its second contains overlapping, impossible durations totalling 5.25 beats.
    flute1=score.findall('part')[0].findall('measure')[90]
    trill=flute1.find('note')
    if (trill.findtext('pitch/step'),trill.findtext('pitch/octave'),trill.findtext('duration')) != ('D','7','48'):
        raise ValueError('Flute correction source changed')
    trill.find('pitch/octave').text='6'
    flute2=score.findall('part')[1].findall('measure')[90]
    for node in list(flute2):
        if node.tag in ('note','backup','forward'):flute2.remove(node)
    shared=copy.deepcopy(trill)
    shared.set('data-source-notes','[1,2,3,4]')
    flute2.append(shared)
    corrections.append(dict(parts=['P1','P2'],measure=91,action='Restore printed a2 D6 whole-note trill; Simrock p. 240'))
    normalized = assets/'corrected-source.musicxml'
    normalized.write_bytes(E.tostring(score,encoding='utf-8',xml_declaration=True))
    events, rests = import_xml(normalized, list(range(348)), destination, piece)
    imported = E.parse(assets/'source-score.musicxml').getroot()
    notes = {n.get('id'):n for n in imported.findall('.//note')}
    measured_eighths = []
    rolls = []
    for event in events:
        note=notes[event['id']]; tremolo=note.find('notations/ornaments/tremolo')
        if event['part'] == 17 and tremolo is not None:
            event.pop('repeat_unit_beats',None)
            rolls.append(event['id'])
        elif (tremolo is not None and tremolo.get('type','single') == 'single'
              and tremolo.text == '1' and note.findtext('type') == 'eighth'):
            ratio=Fraction(int(note.findtext('time-modification/normal-notes','1')),
                           int(note.findtext('time-modification/actual-notes','1')))
            unit=Fraction(1,4)*ratio
            event['repeat_unit_beats']=float(unit) if ratio==1 else str(unit)
            measured_eighths.append(event['id'])
    (assets/'source-events.json').write_text(json.dumps(events,indent=2)+'\n')
    report=json.loads((assets/'import-report.json').read_text())
    report.update(source=source.name, sourceSha256=SHA256,
        sourceCorrections=corrections, measuredEighthShorthand=measured_eighths,
        timpaniRollsRetained=rolls, independentParts=24)
    expanded=set(measured_eighths)
    report['retainedTremolosForReview']=[item for item in report['retainedTremolosForReview'] if item['id'] not in expanded]
    for nid in rolls:
        if not any(item['id']==nid for item in report['retainedTremolosForReview']):
            event=next(e for e in events if e['id']==nid)
            report['retainedTremolosForReview'].append(dict(id=nid,part=17,sourceMeasure=event['source_measure'],reason='Unmeasured timpani roll: retain the printed roll, do not invent attacks'))
    (assets/'import-report.json').write_text(json.dumps(report,indent=2)+'\n')
