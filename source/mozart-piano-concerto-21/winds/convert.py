"""Reproduce the six individual wind parts with isolated music21 10.5.0.

Normal preparation consumes saved XML and does not depend on music21.
The multi-staff piano conversion was rejected; these parts have one staff.
"""
from pathlib import Path
from fractions import Fraction
import hashlib
import json
import xml.etree.ElementTree as E
from music21 import converter, meter, note as m21note

ROOT = Path(__file__).resolve().parent
NAMES = ['Oboe I','Oboe II','Bassoon I','Bassoon II','Horn I','Horn II']


def main():
    manifest = []
    for index,name in zip(range(2,8),NAMES):
        source = ROOT/f'{index:02}.md2'
        score = converter.parse(source,format='musedata',forceSource=True)
        part = score.parts[0]
        measures = list(part.getElementsByClass('Measure'))
        assert len(measures)==104 and [m.number for m in measures]==list(range(1,105))
        assert all(m.duration.quarterLength==4 for m in measures)
        assert not list(part.recurse().getElementsByClass('Chord'))
        # This parser ignores MuseData's g-prefixed grace records. All seven
        # in these pinned wind files are explicit eighth-note appoggiaturas at
        # the start of a bar; restore them as untimed notation, never attacks.
        bar=1;has_note=False
        for line in source.read_text().splitlines():
            if line.startswith('measure '):bar=int(line.split()[1]);has_note=False
            elif line.startswith('g'):
                assert not has_note and line[16]=='e',(source.name,bar,line)
                pitch=line.split()[0][1:].replace('f','-')
                grace=m21note.Note(pitch).getGrace();grace.duration.type='eighth'
                measures[bar-1].insert(0,grace)
            elif line[:1] in 'ABCDEFG' and line[1:2] in '0123456789#f':has_note=True
        expected = []
        for measure in measures:
            for note in measure.recurse().notes:
                expected.append([measure.number,float(note.getOffsetInHierarchy(measure)),
                    float(note.quarterLength),int(note.pitch.midi),note.tie.type if note.tie else None])
        # MuseData X:-23 is a downward perfect fifth. music21 imports sounding
        # pitches without an instrument; restore the written F-horn pitches.
        if index>=6: part.transpose('P5',inPlace=True)
        part.id=f'MD{index:02}';part.partName=name
        for time in list(part.recurse().getElementsByClass('TimeSignature')):
            time.activeSite.remove(time)
        measures[0].insert(0,meter.TimeSignature('4/4'))
        dest=ROOT/f'{index:02}.musicxml';score.write('musicxml',fp=dest)
        root=E.parse(dest).getroot()
        p=root.find('part');p.set('id',part.id)
        root.find('part-list/score-part').set('id',part.id)
        if index>=6:
            attrs=p.find('measure/attributes');attrs.find('key/fifths').text='0'
            tr=E.SubElement(attrs,'transpose')
            E.SubElement(tr,'diatonic').text='-4';E.SubElement(tr,'chromatic').text='-7'
        for measure in p.findall('measure'):
            for direction in list(measure.findall('direction')):
                words=direction.find('direction-type/words')
                if words is not None and not (words.text or '').strip():measure.remove(direction)
            for ordinal,note in enumerate(measure.findall('note'),1):
                note.set('data-source-note',str(ordinal))
        # Read the exported cursor independently and compare every event,
        # including grace notes, written-to-sounding transposition and ties.
        actual=[];divisions=None
        for measure in p.findall('measure'):
            divisions=int(measure.findtext('attributes/divisions',str(divisions)))
            cursor=Fraction(0)
            for note in measure.findall('note'):
                dur=Fraction(note.findtext('duration','0'))/divisions
                pitch=note.find('pitch')
                if pitch is not None:
                    midi=(int(pitch.findtext('octave'))+1)*12+dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11)[pitch.findtext('step')]+int(pitch.findtext('alter','0'))-(7 if index>=6 else 0)
                    ties={t.get('type') for t in note.findall('tie')}
                    tie='continue' if len(ties)==2 else next(iter(ties),None)
                    actual.append([int(measure.get('number')),float(cursor),float(dur),midi,tie])
                cursor+=dur
            assert cursor==4,(name,measure.get('number'),cursor)
        assert actual==expected,(name,'MusicXML changed a source event')
        E.indent(root);dest.write_bytes(E.tostring(root,encoding='utf-8',xml_declaration=True))
        manifest.append(dict(part=name,source=source.name,musicxml=dest.name,
            sourceSha256=hashlib.sha256(source.read_bytes()).hexdigest(),
            xmlSha256=hashlib.sha256(dest.read_bytes()).hexdigest(),notes=len(actual),events=actual))
    (ROOT/'conversion.json').write_text(json.dumps(dict(software='music21 10.5.0',parts=manifest),indent=2)+'\n')


if __name__=='__main__':main()
