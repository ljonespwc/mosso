"""Edition-specific input contract for the preserved Mutopia Octet finale."""
from import_finale import FILES, write_score


def inputs(directory):
    return [directory/'source-events.json'] + [
        directory/'lilypond/MendelssohnOctet-lys'/f'{name}_4.ly' for name in FILES]


def validate(piece):
    if (piece['bars'], piece['beats_per_bar'], len(piece['parts'])) != (429, 4, 8):
        raise ValueError('The Octet adapter requires this edition: 429 bars, 4 quarter beats, 8 parts')
    if [p['clef'] for p in piece['parts']] != ['G']*4+['C']*2+['F']*2:
        raise ValueError('The Octet adapter requires its original part order and clefs')


def import_score(destination, directory, piece):
    write_score(destination, directory, piece)
