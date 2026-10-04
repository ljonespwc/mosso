"""Checked five-part Winter edition. Original LilyPond stays unchanged."""
from pathlib import Path
import hashlib
import json
import sys

SHARED = Path(__file__).resolve().parents[1]/'vivaldi-spring'
if str(SHARED) not in sys.path:
    sys.path.insert(0, str(SHARED))
from import_mutopia import write_score

MOVEMENTS = {
    'I. Allegro non molto': (1, 63, 4),
    'II. Largo': (2, 18, 4),
    'III. Allegro': (3, 153, 1.5),
}


def inputs(directory):
    return [directory/'provenance.json', directory/'reference/winter-lys.zip',
            *sorted((directory/'lilypond').glob('*.ly'))]


def validate(piece):
    if piece.get('movement') not in MOVEMENTS:
        raise ValueError('Unknown Winter movement')
    _, bars, meter = MOVEMENTS[piece['movement']]
    if (piece['bars'], piece['beats_per_bar'], len(piece['parts'])) != (bars, meter, 5):
        raise ValueError('Winter requires its complete movement and five independent parts')
    if [p['clef'] for p in piece['parts']] != ['G','G','G','C','F']:
        raise ValueError('Winter part order/clefs changed')
    if piece.get('preserve_beams'):
        raise ValueError('This LilyPond reader supplies no MusicXML beams; enable shared beam generation')


def import_score(destination, directory, piece):
    validate(piece)
    provenance=json.loads((directory/'provenance.json').read_text())
    for name,digest in provenance['sha256'].items():
        if name.startswith('lilypond/') or name=='reference/winter-lys.zip':
            if hashlib.sha256((directory/name).read_bytes()).hexdigest()!=digest:
                raise ValueError(f'Preserved Winter source changed: {name}')
    movement, _, _ = MOVEMENTS[piece['movement']]
    write_score(destination, directory/'lilypond', piece,
                [f'winter{movement}{suffix}.ly' for suffix in ['', 'a','b','c','d']])
