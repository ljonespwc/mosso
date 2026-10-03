"""Complete PDMX/MuseScore Andante; preserve the archive and expose its notation.

This edition includes hidden MIDI trill realizations and hidden segments of
visually sustained notes. The derived XML joins only explicitly tied hidden
segments, and retains written ornaments without their playback-only attacks.
"""
import copy
import hashlib
import json
import xml.etree.ElementTree as E
from fractions import Fraction
from import_musicxml import import_score as import_xml, read_score


def inputs(directory):
    return [directory/'Mozart_K467_2.mxl', directory/'provenance.json', directory/'notation-corrections.json',
            directory/'winds/conversion.json',
            *[directory/'winds'/f'{i:02}.{ext}' for i in range(2,8) for ext in ('md2','musicxml')]]


def validate(piece):
    if (piece['bars'], piece['beats_per_bar'], len(piece['parts'])) != (104,4,13):
        raise ValueError('This edition requires 104 bars, 4 quarter beats, and 13 instruments')


def notation_source(score):
    score = copy.deepcopy(score)
    changes = []
    for pi, part in enumerate(score.findall('part')):
        for measure in part.findall('measure'):
            previous = {}
            for ordinal, note in enumerate(measure.findall('note'), 1):
                note.set('data-source-note', str(ordinal))
            for node in list(measure):
                if node.tag != 'note': continue
                voice = node.findtext('voice','1')
                staff = node.findtext('staff','1')
                key = (staff, voice)
                hidden = node.get('print-object') == 'no'
                # Voice 2 on the piano is an editor's trill realization, with
                # visible small closing notes. Keep those closings as grace
                # notation; the human recording supplies their interpretation.
                realization = pi == 4 and voice == '2'
                if hidden and node.find('tie[@type="stop"]') is not None:
                    head = previous.get(key)
                    if (head is None or head.find('tie[@type="start"]') is None or
                        E.tostring(head.find('pitch')) != E.tostring(node.find('pitch'))):
                        raise ValueError('Hidden tie does not continue a visible note')
                    head.find('duration').text = str(int(head.findtext('duration'))+int(node.findtext('duration')))
                    dur = Fraction(int(head.findtext('duration')),24)
                    kind, dots = {Fraction(2):('half',0), Fraction(3):('half',1)}[dur]
                    head.find('type').text = kind
                    for tag in ('dot','notehead'):
                        for item in head.findall(tag): head.remove(item)
                    for _ in range(dots): head.insert(list(head).index(head.find('type'))+1,E.Element('dot'))
                    for parent, tag in [(head,'tie'),(head.find('notations'),'tied')]:
                        if parent is not None:
                            for tie in list(parent.findall(tag)):
                                if tie.get('type')=='start' and node.find('tie[@type="start"]') is None:
                                    parent.remove(tie)
                    sources=json.loads(head.get('data-source-notes', '['+head.get('data-source-note')+']'))
                    head.set('data-source-notes',json.dumps(sources+[int(node.get('data-source-note'))]))
                    measure.remove(node)
                    changes.append(dict(part=pi,bar=int(measure.get('number')),sourceNote=int(node.get('data-source-note')),action='Join explicitly tied hidden continuation'))
                elif hidden or realization:
                    index = list(measure).index(node)
                    forward = E.Element('forward')
                    for tag in ('duration','voice','staff'):
                        child=node.find(tag)
                        if child is not None: forward.append(copy.deepcopy(child))
                    if realization and not hidden:
                        node.insert(0,E.Element('grace'))
                        node.remove(node.find('duration'))
                        for beam in node.findall('beam'): node.remove(beam)
                        measure.insert(index+1,forward)
                    else:
                        measure.remove(node);measure.insert(index,forward)
                    changes.append(dict(part=pi,bar=int(measure.get('number')),sourceNote=int(node.get('data-source-note')),action='Grace closing' if not hidden else 'Omit hidden playback/spacing event'))
                elif node.find('pitch') is not None and node.find('grace') is None:
                    previous[key]=node
            # Dots and tuplet digits used as manually positioned text duplicate
            # proper MusicXML notation after the hidden ties are normalized.
            for direction in list(measure.findall('direction')):
                words=direction.find('direction-type/words')
                if words is not None and (words.text or '').strip() in ('.','3','6'):
                    measure.remove(direction)
    return score, changes


def import_score(destination, directory, piece):
    if hashlib.sha256((directory/'Mozart_K467_2.mxl').read_bytes()).hexdigest() != '17f303a05c98f1c937d7279dcb55e9234a3121545163266d35fc60dbe04cb5df':
        raise ValueError('Mozart edition changed; review notation normalizations before importing')
    score = read_score(directory/'Mozart_K467_2.mxl')
    if any(len(p.findall('measure'))!=104 for p in score.findall('part')):
        raise ValueError('Incomplete Mozart source')
    if score.findall('.//repeat'):
        raise ValueError('Unexpected repeat; review performance order')
    corrections=json.loads((directory/'notation-corrections.json').read_text())
    for correction in corrections:
        note=score.findall('part')[correction['part']-1].findall('measure')[correction['bar']-1].findall('note')[correction['note']-1]
        pitch=note.find('pitch')
        actual=[pitch.findtext('step'),int(pitch.findtext('alter','0')),int(pitch.findtext('octave'))]
        if actual!=correction['from']:raise ValueError('Notation correction no longer matches its source')
        step,alter,octave=correction['to']
        pitch.clear();E.SubElement(pitch,'step').text=step
        if alter:E.SubElement(pitch,'alter').text=str(alter)
        E.SubElement(pitch,'octave').text=str(octave)
        for accidental in note.findall('accidental'):note.remove(accidental)
    score, changes = notation_source(score)
    # Use explicitly separate source parts for the winds. A shared staff's
    # chord order is not reliable evidence of which player owns each note.
    manifest=json.loads((directory/'winds/conversion.json').read_text())
    wind_parts=[];wind_defs=[]
    for item in manifest['parts']:
        for filename,key in [(item['source'],'sourceSha256'),(item['musicxml'],'xmlSha256')]:
            if hashlib.sha256((directory/'winds'/filename).read_bytes()).hexdigest()!=item[key]:
                raise ValueError('Wind conversion input changed: '+filename)
        wind=E.parse(directory/'winds'/item['musicxml']).getroot()
        wind_parts.append(wind.find('part'));wind_defs.append(wind.find('part-list/score-part'))
    original_parts=score.findall('part');part_list=score.find('part-list')
    original_defs=part_list.findall('score-part')
    for part in original_parts:score.remove(part)
    part_list.clear()
    part_list.extend([original_defs[0],*wind_defs,*original_defs[4:]])
    score.extend([original_parts[0],*wind_parts,*original_parts[4:]])
    changes=[dict(change,part=change['part']+(3 if change['part']>=4 else 0))
             for change in changes if change['part'] not in (1,2,3)]
    destination.mkdir(parents=True,exist_ok=True)
    normalized=destination/'notation-source.musicxml'
    E.ElementTree(score).write(normalized,encoding='utf-8',xml_declaration=True)
    import_xml(normalized,list(range(104)),destination,piece)
    path=destination/'assets/import-report.json'
    report=json.loads(path.read_text());report['source']='Mozart_K467_2.mxl'
    report['notationNormalizations']=changes
    report['reviewedPitchCorrections']=corrections
    report['independentWindParts']=[dict(part=item['part'],source='winds/'+item['source'],
        musicxml='winds/'+item['musicxml'],notes=item['notes']) for item in manifest['parts']]
    report['editionReviewRequired']=True
    path.write_text(json.dumps(report,indent=2)+'\n')
