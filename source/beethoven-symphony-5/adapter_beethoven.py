"""Pinned OpenScore/Hauptstimme edition, complete first movement."""
import json
from import_musicxml import import_score as import_xml, read_score


def inputs(directory):
    return [directory/'Beethoven_Op.67_1.mxl', directory/'performance-order.json']


def validate(piece):
    if (piece['bars'], piece['beats_per_bar'], len(piece['parts'])) != (626, 2, 18):
        raise ValueError('This performance requires 626 performed bars, 2/4, and 18 parts')


def import_score(destination, directory, piece):
    order = json.loads((directory/'performance-order.json').read_text())['sourceMeasures']
    expected = list(range(1,125))+list(range(1,503))
    if order != expected or piece.get('source_measures') != order:
        raise ValueError('This recording requires the complete exposition repeat and matching measure labels')
    score = read_score(directory/'Beethoven_Op.67_1.mxl')
    for part in score.findall('part'):
        if len(part.findall('measure')) != 502:
            raise ValueError('Expected 502 written measures in every source part')
        repeats = [m.get('number') for m in part.findall('measure') if m.find('barline/repeat[@direction="backward"]') is not None]
        if repeats != ['124']:
            raise ValueError('Source repeat structure has changed; review the edition')
    import_xml(directory/'Beethoven_Op.67_1.mxl', [m-1 for m in order], destination, piece)
