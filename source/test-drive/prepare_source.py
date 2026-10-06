"""Pinned Test Drive transcription: source-only import, never a listening player."""
from pathlib import Path
from collections import Counter
import argparse
import copy
import hashlib
import html
import json
import sys
import xml.etree.ElementTree as E

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'app/tools'))
from import_musicxml import import_score, read_score

SOURCE = HERE / 'test-drive-original.mxl'
SHA256 = '8e6a2dea5e5526b554c575340b10a25d62e2d90f6843f634815840e9dc44ffa7'
GROUPED = {'P6': [2, 3], 'P14': [1, 2, 3, 4, 5, 6],
           'P15': [7, 8, 9, 10, 11, 12], 'P16': [1, 2], 'P17': [3, 4],
           'P18': [1, 2, 3, 4], 'P19': [5, 6], 'P31': [1, 2]}


def inspect_source():
    if hashlib.sha256(SOURCE.read_bytes()).hexdigest() != SHA256:
        raise ValueError('Source changed: review this edition before importing')
    score = read_score(SOURCE)
    labels = {p.get('id'): p.findtext('part-name') for p in score.findall('part-list/score-part')}
    if len(labels) != 36 or len(score.findall('part')) != 36:
        raise ValueError('Expected all 36 source parts')
    piece = {'title': 'Test Drive — source notation review', 'bars': 71,
             'beats_per_bar': 4, 'preserve_beams': True, 'parts': []}
    roster = []
    for part in score.findall('part'):
        pid = part.get('id')
        measures = part.findall('measure')
        if [m.get('number') for m in measures] != [str(i) for i in range(1, 72)]:
            raise ValueError(f'{pid}: expected bars 1–71')
        if measures[-1].findtext('barline/bar-style') != 'light-heavy':
            raise ValueError(f'{pid}: expected final double bar')
        clefs = [c.findtext('sign') for c in measures[0].findall('attributes/clef')]
        row = {'name': html.unescape(labels[pid]), 'clef': clefs[0]}
        if len(clefs) > 1:
            row['staff_clefs'] = clefs
        piece['parts'].append(row)
        notes = part.findall('measure/note')
        roster.append({'sourcePart': pid, 'label': row['name'], 'staves': len(clefs),
                       'sourceVoices': dict(Counter(n.findtext('voice', '1') for n in notes)),
                       'namedPlayers': GROUPED.get(pid),
                       'playerAssignment': 'unresolved-combined-staff' if pid in GROUPED else 'one-source-part',
                       'independentPlayerMap': None})
    return score, piece, roster


def source_excerpt(score, ids, first, last):
    """Copy written measures unchanged, restoring their inherited attributes."""
    excerpt = E.Element('score-partwise', score.attrib)
    for node in score:
        if node.tag not in ('part', 'part-list', 'credit', 'defaults'):
            excerpt.append(copy.deepcopy(node))
    listing = E.SubElement(excerpt, 'part-list')
    for node in score.findall('part-list/score-part'):
        if node.get('id') in ids:
            label = copy.deepcopy(node)
            for text in label.findall('part-name') + label.findall('part-abbreviation'):
                text.text = html.unescape(text.text or '').replace('♭', '-flat')
            listing.append(label)
    for part in score.findall('part'):
        if part.get('id') not in ids:
            continue
        target = E.SubElement(excerpt, 'part', part.attrib)
        state = {}
        for measure in part.findall('measure'):
            number = int(measure.get('number'))
            for attr in measure.findall('attributes/*'):
                state[(attr.tag, attr.get('number'))] = copy.deepcopy(attr)
            if not first <= number <= last:
                continue
            copied = copy.deepcopy(measure)
            for printing in copied.findall('print'):
                copied.remove(printing)
            if number == first:
                for attr in copied.findall('attributes'):
                    copied.remove(attr)
                attr = E.Element('attributes')
                attr.extend(copy.deepcopy(list(state.values())))
                copied.insert(0, attr)
            target.append(copied)
    return excerpt


def engrave_proofs(score, output):
    import verovio
    proofdir = output / 'notation-proofs'
    proofdir.mkdir(exist_ok=True)
    excerpts = [('woodwinds-39-44', ['P1', 'P2', 'P3'], 39, 44),
                ('brass-39-44', ['P14', 'P15', 'P16', 'P17', 'P18', 'P19'], 39, 44),
                ('harp-celesta-17-20', ['P30', 'P31'], 17, 20),
                ('violin-ii-17-20', ['P33'], 17, 20)]
    results = []
    for name, ids, first, last in excerpts:
        xml = source_excerpt(score, ids, first, last)
        path = proofdir / f'{name}.musicxml'
        path.write_bytes(E.tostring(xml, encoding='utf-8', xml_declaration=True))
        tk = verovio.toolkit()
        tk.setOptions({'breaks': 'none', 'pageWidth': 50000, 'pageHeight': 5000,
                       'adjustPageHeight': True, 'header': 'none', 'footer': 'none',
                       'svgViewBox': True, 'scale': 40, 'mnumInterval': 1})
        tk.resetXmlIdSeed(612)
        if not tk.loadFile(str(path)):
            raise ValueError(f'Cannot engrave {name}')
        svg = tk.renderToSVG(1)
        (proofdir / f'{name}.svg').write_text(svg)
        results.append({'name': name, 'sourceParts': ids, 'firstBar': first,
                        'lastBar': last, 'pages': tk.getPageCount()})
    return results


def prepare(output, engrave=False):
    output = Path(output).resolve()
    scratch = (ROOT / 'scratch').resolve()
    if output == scratch or not output.is_relative_to(scratch):
        raise ValueError('Generated source review must use a new directory under scratch/')
    if output.exists() and any(output.iterdir()):
        raise ValueError('Use a new or empty output directory')
    score, piece, roster = inspect_source()
    output.mkdir(parents=True, exist_ok=True)
    events, rests = import_score(SOURCE, list(range(71)), output, piece)
    (output / 'assets/piece.json').write_text(json.dumps(piece, indent=2) + '\n')
    (output / 'roster-review.json').write_text(json.dumps(roster, indent=2) + '\n')
    unresolved = json.loads((HERE / 'source-status.json').read_text())['unresolved']
    report = {'status': 'source-only-needs-musical-review', 'listeningPreview': False,
              'sourceSha256': SHA256, 'bars': 71, 'sourceParts': 36, 'staves': 38,
              'events': len(events), 'rests': len(rests), 'scoreCorrections': [],
              'unresolved': unresolved,
              'notationProofs': engrave_proofs(score, output) if engrave else []}
    (output / 'review.json').write_text(json.dumps(report, indent=2) + '\n')
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--engrave-proofs', action='store_true')
    args = parser.parse_args()
    print(json.dumps(prepare(args.output, args.engrave_proofs), indent=2))
