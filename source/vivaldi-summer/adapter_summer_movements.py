"""Checked complete Summer I/II. The accepted Summer III stays independent."""
from pathlib import Path
import hashlib,json,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'vivaldi-spring'))
from import_mutopia import write_score,read_part
MOVEMENTS={'I. Allegro non molto':(1,173,1.5),'II. Adagio — Presto':(2,22,4)}

def inputs(directory):
    return [directory/'remaining-movements-provenance.json',directory/'reference/summer-lys.zip',*sorted((directory/'lilypond').glob('*.ly'))]

def validate(piece):
    if piece.get('movement') not in MOVEMENTS:raise ValueError('Unknown Summer movement')
    m,bars,meter=MOVEMENTS[piece['movement']]
    if (piece['bars'],piece['beats_per_bar'],len(piece['parts']))!=(bars,meter,5):raise ValueError('Summer requires the complete movement and all five separate parts')
    if [p['clef']for p in piece['parts']]!=['G','G','G','C','F']:raise ValueError('Source part order changed')

def import_score(destination,directory,piece):
    validate(piece)
    for name,digest in json.loads((directory/'remaining-movements-provenance.json').read_text())['sha256'].items():
        if hashlib.sha256((directory/name).read_bytes()).hexdigest()!=digest:raise ValueError(f'Source changed: {name}')
    movement,_,_=MOVEMENTS[piece['movement']]
    return write_score(destination,directory/'lilypond',piece,[f'summer{movement}{s}.ly'for s in ['','a','b','c','d']])
