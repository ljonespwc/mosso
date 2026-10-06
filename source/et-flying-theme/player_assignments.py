"""E.T.-specific player assignments checked against the preserved conductor score.

This is deliberately not a generic chord-splitting heuristic. The pinned source,
printed player numbers, solo/a2 markings, voice crossings, and staff changes are
documented in player-assignments.md. Each sounding output note keeps its original
MusicXML address. Derived rests only fill the explicitly assigned player's silence.
"""
from collections import defaultdict
from copy import deepcopy
import xml.etree.ElementTree as E

DIVISIONS = 30240
SPECS = [
    ('Flute I', 'P1'), ('Flute II', 'P1'), ('Flute III', 'P2'), ('Piccolo', 'P3'),
    ('Oboe I', 'P4'), ('Oboe II', 'P5'), ('Clarinet I', 'P6'), ('Clarinet II', 'P7'),
    ('Bassoon I', 'P8'), ('Bassoon II', 'P8'), ('Bassoon III', 'P9'),
    ('Horn I', 'P10'), ('Horn II', 'P10'), ('Horn III', 'P11'), ('Horn IV', 'P11'),
    ('Trumpet I', 'P12'), ('Trumpet II', 'P12'), ('Trumpet III', 'P13'),
    ('Trombone I', 'P14'), ('Trombone II', 'P14'), ('Bass trombone', 'P15'),
    ('Tuba', 'P16'), ('Timpani', 'P17'), ('Glockenspiel', 'P18'), ('Chimes', 'P19'),
    ('Triangle', 'P20'), ('Susp. cymbal', 'P21'), ('Crash cymbal', 'P22'),
    ('Piano', 'P23'), ('Celesta', 'P24'), ('Harp', 'P25'), ('Violin I', 'P26'),
    ('Violin II', 'P27'), ('Viola', 'P28'), ('Cello', 'P29'), ('Double bass', 'P30')]
SPLIT = {'P1','P2','P3','P8','P9','P10','P11','P12','P14'}


def pitch(note):
    return (12*(int(note.findtext('pitch/octave'))+1)
            + {'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}[note.findtext('pitch/step')]
            + int(note.findtext('pitch/alter','0')))


def timed_notes(measure, part_id):
    cursor = onset = ordinal = 0
    result = []
    for node in measure:
        duration = int(node.findtext('duration','0'))
        if node.tag == 'backup': cursor -= duration
        elif node.tag == 'forward': cursor += duration
        elif node.tag == 'note':
            ordinal += 1
            if node.find('chord') is None: onset = cursor
            note = deepcopy(node)
            note.set('data-source-part', part_id)
            note.set('data-source-note', str(ordinal))
            result.append((onset, duration, note))
            if node.find('chord') is None: cursor += duration
    return result


def destinations(pid, bar, onset, note, group, polyphonic):
    """Explicit edition rules; a single head is never globally assumed a2."""
    def pair(first, second):
        # Shared-stem dyads are explicitly the two numbered players. When
        # separately stemmed voices cross, preserve the source voice instead.
        chord_group = [n for n in group if n.findtext('voice','1') == note.findtext('voice','1')]
        if len(chord_group) == 2:
            ordered = sorted(chord_group, key=pitch, reverse=True)
            return [first if note is ordered[0] else second]
        if len(chord_group) != 1:
            raise ValueError(f'Unexpected E.T. chord at {pid}/{bar}/{onset}')
        if polyphonic:
            return [first if note.findtext('voice','1') == '1' else second]
        return [first, second]

    if pid == 'P1':
        if bar <= 8 or bar in (30,31,68): return ['Flute I']
        if (10 <= bar <= 28 or 33 <= bar <= 41 or 44 <= bar <= 67
                or 75 <= bar <= 79 or 87 <= bar <= 89):
            return pair('Flute I','Flute II')
    elif pid == 'P2':
        if bar in (62,63): return ['Piccolo']
        if bar == 68: return ['Flute II']
        if 10 <= bar <= 54: return ['Flute III']
    elif pid == 'P3': return ['Piccolo']
    elif pid == 'P8':
        if bar in (35,37) or 55 <= bar <= 68: return ['Bassoon I']
        if (20 <= bar <= 28 or 38 <= bar <= 46 or 76 <= bar <= 89):
            return pair('Bassoon I','Bassoon II')
    elif pid == 'P9':
        if 55 <= bar <= 68: return pair('Bassoon II','Bassoon III')
        return ['Bassoon III']
    elif pid == 'P10': return pair('Horn I','Horn II')
    elif pid == 'P11':
        if 55 <= bar <= 57: return ['Horn III']
        return pair('Horn III','Horn IV')
    elif pid == 'P12':
        if 63 <= bar <= 67: return ['Trumpet II']
        if bar in (77,78): return ['Trumpet I']
        if bar == 68 or 79 <= bar <= 89: return pair('Trumpet I','Trumpet II')
    elif pid == 'P14': return pair('Trombone I','Trombone II')
    raise ValueError(f'Unreviewed E.T. assignment at {pid}/{bar}/{onset}')


def append_rest(measure, ticks, primary, whole=False):
    values = [(4,'whole',False),(3,'half',True),(2,'half',False),
              (1.5,'quarter',True),(1,'quarter',False),(.75,'eighth',True),
              (.5,'eighth',False),(.375,'16th',True),(.25,'16th',False),(.125,'32nd',False)]
    if whole:
        note = E.SubElement(measure,'note',{'data-source-part':primary,'data-source-note':'0'})
        E.SubElement(note,'rest',{'measure':'yes'})
        E.SubElement(note,'duration').text = str(ticks)
        return
    while ticks:
        choice = next((v for v in values if int(v[0]*DIVISIONS) <= ticks), None)
        if choice is None: raise ValueError(f'Unrepresentable E.T. rest gap: {ticks}')
        length, kind, dotted = choice
        note = E.SubElement(measure,'note',{'data-source-part':primary,'data-source-note':'0'})
        E.SubElement(note,'rest')
        E.SubElement(note,'duration').text = str(int(length*DIVISIONS))
        E.SubElement(note,'type').text = kind
        if dotted: E.SubElement(note,'dot')
        ticks -= int(length*DIVISIONS)


def split_players(score, piece):
    source_parts = {p.get('id'):p for p in score.findall('part')}
    source_entries = {p.get('id'):p for p in score.findall('part-list/score-part')}
    routed = defaultdict(list)
    assignments = []
    for pid in SPLIT:
        for bar, measure in enumerate(source_parts[pid].findall('measure'),1):
            notes = timed_notes(measure,pid)
            groups = defaultdict(list)
            for onset, duration, note in notes:
                if note.find('pitch') is not None: groups[onset].append(note)
            for onset, duration, note in notes:
                if note.find('pitch') is None: continue
                polyphonic = any(n.findtext('voice','1')=='2' and n.find('pitch') is not None for _,_,n in notes)
                labels = destinations(pid,bar,onset,note,groups[onset],polyphonic)
                independent = deepcopy(note)
                if note.find('chord') is not None:
                    root = next(n for n in groups[onset]
                                if n.find('chord') is None and n.findtext('voice','1')==note.findtext('voice','1'))
                    # MusicXML puts shared beams/slurs/articulations only on the
                    # chord root. Both printed players inherit those markings.
                    for beam in root.findall('beam'): independent.append(deepcopy(beam))
                    for child in root.findall('notations/*'):
                        if child.tag not in ('slur','articulations','tuplet','fermata'): continue
                        notations=independent.find('notations')
                        if notations is None: notations=E.SubElement(independent,'notations')
                        if not any(E.tostring(x)==E.tostring(child) for x in notations):
                            notations.append(deepcopy(child))
                for label in labels: routed[(label,bar)].append((onset,duration,independent))
                assignments.append(dict(sourcePart=pid,sourceMeasure=bar,
                    sourceNote=int(note.get('data-source-note')),players=labels,
                    octaveCorrection=12 if pid=='P2' and bar in (62,63) else 0))
    transformed = deepcopy(score)
    for child in list(transformed):
        if child.tag in ('part','part-list'): transformed.remove(child)
    part_list = E.SubElement(transformed,'part-list')
    for index, (label, primary) in enumerate(SPECS,1):
        part_id = f'ET{index}'
        entry = E.SubElement(part_list,'score-part',{'id':part_id})
        E.SubElement(entry,'part-name').text = label
        if primary not in SPLIT:
            # Unchanged percussion notes still refer to their original
            # score-instrument IDs. Retain those declarations and MIDI metadata
            # when rebuilding the part list; no playback synthesis is involved.
            for child in source_entries[primary]:
                if child.tag in ('score-instrument','midi-device','midi-instrument'):
                    entry.append(deepcopy(child))
        target = E.SubElement(transformed,'part',{'id':part_id})
        if primary not in SPLIT:
            for bar, old in enumerate(source_parts[primary].findall('measure'),1):
                measure = deepcopy(old)
                for ordinal,note in enumerate(measure.findall('note'),1):
                    note.attrib.setdefault('data-source-part',primary)
                    note.attrib.setdefault('data-source-note',str(ordinal))
                target.append(measure)
            continue
        for bar in range(1,90):
            base_id = ('P9' if label=='Bassoon II' and 55<=bar<=68 else
                       'P2' if label=='Piccolo' and bar in (62,63) else primary)
            old = source_parts[base_id].findall('measure')[bar-1]
            measure = E.SubElement(target,'measure',{'number':str(bar)})
            cursor = 0
            directions=[]
            # Read absolute positions first; reinsert at the nearest note
            # boundary below. This preserves MusicXML cursor semantics and
            # avoids relying on an engraver to anchor far-forward offsets.
            for node in old:
                duration = int(node.findtext('duration','0'))
                if node.tag=='backup': cursor-=duration
                elif node.tag=='forward': cursor+=duration
                elif node.tag=='note' and node.find('chord') is None: cursor+=duration
                elif node.tag=='attributes':
                    if cursor: raise ValueError('Mid-bar attributes need explicit E.T. review')
                    measure.append(deepcopy(node))
                elif node.tag=='direction':
                    direction=deepcopy(node)
                    offset=direction.find('offset')
                    when=cursor+int(offset.text or '0') if offset is not None else cursor
                    if offset is not None: direction.remove(offset)
                    directions.append((when,direction))
            notes = sorted(routed[(label,bar)],key=lambda row:row[0])
            end = int((piece['bar_beats'][bar]-piece['bar_beats'][bar-1])*DIVISIONS)
            cursor=0
            for onset,duration,original in notes:
                if onset<cursor: raise ValueError(f'Overlapping independent player: {label}/{bar}')
                if onset>cursor: append_rest(measure,onset-cursor,base_id)
                note=deepcopy(original)
                for child in list(note):
                    if child.tag in ('chord','voice','stem'): note.remove(child)
                measure.append(note)
                cursor=onset+duration
            if cursor<end: append_rest(measure,end-cursor,base_id,whole=not notes)
            ordered=sorted(directions,key=lambda row:row[0]); di=0; cursor=0
            for child in list(measure):
                if child.tag!='note': continue
                while di<len(ordered) and ordered[di][0]<=cursor:
                    when,direction=ordered[di]
                    if when!=cursor:
                        offset=E.Element('offset'); offset.text=str(when-cursor)
                        direction.insert(1,offset)
                    measure.insert(list(measure).index(child),direction);di+=1
                cursor+=int(child.findtext('duration','0'))
            for when,direction in ordered[di:]:
                if when!=cursor:
                    offset=E.Element('offset');offset.text=str(when-cursor)
                    direction.insert(1,offset)
                measure.append(direction)
            for barline in old.findall('barline'): measure.append(deepcopy(barline))
    if [p['name'] for p in piece['parts']] != [label for label,_ in SPECS]:
        raise ValueError('E.T. player recipe disagrees with checked assignment order')
    return transformed, assignments
