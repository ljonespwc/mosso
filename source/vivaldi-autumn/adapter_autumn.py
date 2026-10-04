"""Checked Mutopia Autumn movement contract; original notation remains immutable."""
from pathlib import Path
import hashlib
import json
import sys
import xml.etree.ElementTree as E

# A checked family reader shared by the four preserved Mutopia editions.
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'vivaldi-spring'))
from import_mutopia import write_score

MOVEMENTS = {'I. Allegro': (1,115,4), 'II. Adagio molto': (2,45,3), 'III. Allegro': (3,157,1.5)}


def inputs(directory):
    return [directory/'provenance.json', directory/'reference/autumn-lys.zip',
            directory/'reference/autumn-mids.zip', directory/'reference/autumn-a4-pdfs.zip',
            directory/'conversion-corrections.json', *sorted((directory/'lilypond').glob('*.ly'))]


def validate(piece):
    if piece['movement'] not in MOVEMENTS:
        raise ValueError('Choose one of the three complete Autumn movements')
    _,bars,meter=MOVEMENTS[piece['movement']]
    if (piece['bars'],piece['beats_per_bar'],len(piece['parts']))!=(bars,meter,5):
        raise ValueError('Autumn requires the complete movement and five independent parts')
    if [p['clef'] for p in piece['parts']]!=['G','G','G','C','F']:
        raise ValueError('Original Autumn instrument order and clefs are required')


def import_score(destination,directory,piece):
    validate(piece)
    provenance=json.loads((directory/'provenance.json').read_text())
    for filename,digest in provenance['sha256'].items():
        path=directory/filename
        if hashlib.sha256(path.read_bytes()).hexdigest()!=digest:
            raise ValueError(f'Preserved source changed: {filename}')
    movement=MOVEMENTS[piece['movement']][0]
    filenames=[f'autumn{movement}{suffix}.ly' for suffix in ['','a','b','c','d']]
    write_score(destination,directory/'lilypond',piece,filenames)
    if movement == 1:
        assets=destination/'assets'
        corrections=json.loads((directory/'conversion-corrections.json').read_text())
        events=json.loads((assets/'source-events.json').read_text())
        score=E.parse(assets/'source-score.musicxml')
        for repair in corrections['notes']:
            event=next(e for e in events if e['id']==repair['id'])
            if any(event[key]!=repair[key] for key in ('source_file','source_line','beat','voice')) or event['pitch']!=repair['fromPitch']:
                raise ValueError(f'Octave normalization no longer matches: {repair}')
            event['pitch']=repair['toPitch']
            event['written_pitch']=repair['toPitch']
            octave=score.find(".//note[@id='"+repair['id']+"']/pitch/octave")
            octave.text=str(int(octave.text)+1)
        score.write(assets/'source-score.musicxml',encoding='utf-8',xml_declaration=True)
        (assets/'source-events.json').write_text(json.dumps(events,indent=2)+'\n')
        report=json.loads((assets/'import-report.json').read_text())
        report['conversionCorrections']=corrections
        (assets/'import-report.json').write_text(json.dumps(report,indent=2)+'\n')
