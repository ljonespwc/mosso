"""Convert the complete Mutopia finale; never modify the original LilyPond.

This is a checked adapter for this edition, not a general LilyPond importer.
python-ly handles tokenization, inherited durations, and relative pitches. We
walk its music tree ourselves because its experimental XML exporter drops
music in this score. Every event records its original file and line.
"""
from pathlib import Path
from fractions import Fraction
from collections import defaultdict, Counter
import argparse
import hashlib
import json
import math
import re
import xml.etree.ElementTree as E

import ly.document
import ly.music
from ly.music import items as I
from ly.pitch.rel2abs import rel2abs

ROOT = Path(__file__).resolve().parent
FILES = ['violin1', 'violin2', 'violin3', 'violin4', 'viola1', 'viola2', 'cello1', 'cello2']
DIVISIONS = 16


def el(parent, tag, text=None, **attrs):
    child = E.SubElement(parent, tag, {k: str(v) for k, v in attrs.items()})
    if text is not None:
        child.text = str(text)
    return child


def read_part(path):
    original = path.read_text()
    # Equivalent LilyPond syntax, required by python-ly's tree reader.
    document = ly.document.Document(original.replace('\\repeat "tremolo"', '\\repeat tremolo'))
    rel2abs(ly.document.Cursor(document))
    absolute = document.plaintext()
    tree = ly.music.document(document)
    music = next(n.value() for n in tree if isinstance(n, I.Assignment))
    records, directions = [], []
    last = {}
    voices = [1]
    pipe_count = 0

    def location(node):
        return {'source_file': path.name, 'source_line': absolute.count('\n', 0, node.position) + 1}

    def attach(node, voice, kind, value):
        if voice not in last:
            raise ValueError(f'Unattached {kind}: {location(node)}')
        last[voice].setdefault(kind, []).append(value)

    def walk(node, beat=Fraction(0), voice=1, grace=False, after=False, repeat=None):
        nonlocal pipe_count
        kind = type(node).__name__
        if isinstance(node, (I.Note, I.Chord, I.Rest, I.Skip)):
            duration = node.length() * 4
            assert duration > 0, (location(node), duration)
            pitches = list(node) if isinstance(node, I.Chord) else [node]
            pitches = [n for n in pitches if isinstance(n, I.Note)]
            record = dict(location(node), beat=beat, duration=Fraction(0) if grace else duration,
                          written=node.duration[0] * 4, voice=voice, grace=grace,
                          after_grace=after, rest=isinstance(node, I.Rest),
                          skip=isinstance(node, I.Skip), whole=str(node.token) == 'R', pitches=[])
            for n in pitches:
                p = n.pitch
                alter = int(p.alter * 2)
                octave = p.octave + 3
                record['pitches'].append(dict(step='CDEFGAB'[p.note], alter=alter, octave=octave,
                    pitch=12*(octave+1)+[0, 2, 4, 5, 7, 9, 11][p.note]+alter,
                    forced=bool(n.accidental_token)))
            if repeat:
                record['alternation'] = repeat
            records.append(record)
            last[voice] = record
            return beat + record['duration']
        if isinstance(node, I.Grace):
            for child in node:
                walk(child, beat, voice, True, after)
            return beat
        if isinstance(node, I.AfterGrace):
            beat = walk(node[0], beat, voice, grace)
            for child in node[1:]:
                walk(child, beat, voice, True, True)
            return beat
        if isinstance(node, I.Repeat):
            assert node.specifier() == 'tremolo', location(node)
            children = [c for c in node if isinstance(c, I.Music)]
            assert len(children) == 1
            count = node.repeat_count()
            for index in range(count):
                beat = walk(children[0], beat, voice, grace, after,
                            dict(count=count, index=index, **location(node)))
            return beat
        if isinstance(node, I.MusicList) and node.simultaneous:
            ends = []
            for index, child in enumerate(c for c in node if isinstance(c, I.Music)):
                if index:
                    voices[0] += 1
                ends.append(walk(child, beat, voice if index == 0 else voices[0], grace, after, repeat))
            return max(ends, default=beat)
        if isinstance(node, I.MusicList):
            for child in node:
                beat = walk(child, beat, voice, grace, after, repeat)
            return beat
        if isinstance(node, I.PipeSymbol):
            assert beat % 4 == 0, ('Incomplete source bar', location(node), beat)
            pipe_count += 1
        elif isinstance(node, I.Tie):
            attach(node, voice, 'ties', True)
        elif isinstance(node, I.Tremolo):
            attach(node, voice, 'repeat_units', float(node.duration[0] * 4))
        elif isinstance(node, (I.Slur, I.PhrasingSlur)):
            attach(node, voice, 'slurs', ('start' if '(' in str(node.token) else 'stop',
                                        2 if isinstance(node, I.PhrasingSlur) else 1))
        elif isinstance(node, I.Articulation):
            attach(node, voice, 'articulations', str(node.token).lstrip('\\'))
        elif isinstance(node, I.Postfix):
            for child in node:
                walk(child, beat, voice, grace, after, repeat)
        elif isinstance(node, I.Markup):
            signs=[str(n.token)[1:] for n in node.descendants()
                   if isinstance(n,I.MarkupCommand) and str(n.token) in ('\\flat','\\natural','\\sharp')]
            if signs:
                for sign in signs: attach(node,voice,'ornament_accidentals',sign)
            if node.plaintext().strip():
                directions.append(dict(beat=last[voice]['beat'] if voice in last else beat,
                                       words=node.plaintext().strip(), **location(node)))
        elif isinstance(node, I.Dynamic):
            directions.append(dict(beat=last[voice]['beat'] if voice in last else beat,
                                   dynamic=str(node.token)[1:], **location(node)))
        elif isinstance(node, I.Command):
            command = str(node.token)[1:]
            if command in ('deprecatedcresc', 'deprecateddim'):
                directions.append(dict(beat=beat, words='cresc.' if command.endswith('cresc') else 'dim.', **location(node)))
            elif command in ('startTrillSpan', 'stopTrillSpan'):
                attach(node, voice, 'trill_spans', 'start' if command.startswith('start') else 'stop')
            elif command != 'bar':
                raise ValueError(f'Unhandled command {command}: {location(node)}')
        elif isinstance(node, I.TimeSignature):
            assert node._num == 2 and node._fraction == Fraction(1, 2)
        elif isinstance(node, (I.KeySignature, I.Clef, I.Set, I.Override, I.Revert,
                               I.Keyword, I.VoiceSeparator, I.String, I.Beam)):
            # Source layout directives and explicit beams do not change music.
            # Beams are reconstructed after measured-repetition expansion.
            pass
        else:
            raise ValueError(f'Unhandled {kind}: {location(node)}')
        return beat

    end = walk(music)
    assert end == 429 * 4, (path.name, end)
    # LilyPond sometimes attaches a delayed turn to a silent parallel voice.
    # Preserve it on the sounding note rather than dropping the skip's symbol.
    for record in records:
        if record['skip'] and record.get('articulations'):
            active = [r for r in records if r['pitches'] and r['beat'] <= record['beat'] < r['beat']+r['duration']]
            assert len(active) == 1, ('Ambiguous ornament carrier', record)
            for art in record['articulations']:
                active[0].setdefault('articulations', []).append('delayed-turn' if art=='turn' else art)
            active[0].setdefault('ornament_accidentals', []).extend(record.get('ornament_accidentals',[]))
    return records, directions, dict(file=path.name, sha256=hashlib.sha256(original.encode()).hexdigest(),
                                      bars=int(end/4), checked_barlines=pipe_count)


def notations(note):
    found = note.find('notations')
    return found if found is not None else el(note, 'notations')


def write_score(destination, source_directory=None, config=None):
    destination = Path(destination)
    assets = destination / 'assets'
    assets.mkdir(parents=True, exist_ok=True)
    source_directory = Path(source_directory) if source_directory else ROOT/'assets'
    config = dict(config) if config is not None else json.loads((source_directory/'piece.json').read_text())
    config.update(bars=429, score='display.musicxml', complete=True, title=config['work'])
    score = E.Element('score-partwise', version='4.0')
    el(el(score, 'work'), 'work-title', config['work'])
    el(score, 'movement-title', 'IV. Presto')
    ident = el(score, 'identification')
    el(ident, 'creator', 'Felix Mendelssohn', type='composer')
    el(ident, 'rights', 'Alexander Klein / Mutopia Project, CC BY-SA 4.0. Complete finale converted from the preserved LilyPond source.')
    plist = el(score, 'part-list')
    events, rests, reports = [], [], []
    for pi, (filename, part_config) in enumerate(zip(FILES, config['parts'])):
        records, directions, report = read_part(source_directory/'lilypond/MendelssohnOctet-lys'/f'{filename}_4.ly')
        reports.append(report)
        definition = el(plist, 'score-part', id=f'P{pi+1}')
        el(definition, 'part-name', part_config['name'])
        el(el(definition, 'score-instrument', id=f'I{pi+1}'), 'instrument-name', part_config['name'])
        part = el(score, 'part', id=f'P{pi+1}')
        by_bar = defaultdict(list)
        for record in records:
            if record['skip']:
                continue
            # Full-measure rests are explicitly represented in every bar.
            if record['whole']:
                assert record['duration'] % 4 == 0
                for offset in range(int(record['duration']/4)):
                    by_bar[int(record['beat']/4)+offset].append(dict(record, beat=record['beat']+offset*4, duration=Fraction(4), written=Fraction(4)))
            else:
                mi = int(record['beat']//4)
                if record['after_grace'] and record['beat'] % 4 == 0:
                    mi -= 1
                by_bar[mi].append(record)
        pending_ties = {}
        wedge_open = False
        for mi in range(config['bars']):
            measure = el(part, 'measure', number=mi+1)
            if mi == 0:
                attrs = el(measure, 'attributes')
                el(attrs, 'divisions', DIVISIONS)
                el(el(attrs, 'key'), 'fifths', -3)
                time = el(attrs, 'time', symbol='cut'); el(time, 'beats', 2); el(time, 'beat-type', 2)
                clef = el(attrs, 'clef'); el(clef, 'sign', part_config['clef']); el(clef, 'line', {'G':2, 'C':3, 'F':4}[part_config['clef']])
            for dr in sorted(directions, key=lambda d:d['beat']):
                if int(dr['beat']//4) != mi:
                    continue
                direction = el(measure, 'direction', placement='below')
                dtype = el(direction, 'direction-type')
                dyn = dr.get('dynamic')
                # LilyPond closes a hairpin at the next dynamic or hairpin.
                # MusicXML requires an explicit stop for that same behavior.
                if wedge_open and dyn:
                    el(dtype, 'wedge', type='stop')
                    wedge_open = False
                    if dyn != '!': dtype = el(direction, 'direction-type')
                if dyn in ('<', '>', '!'):
                    if dyn != '!':
                        el(dtype, 'wedge', type={'<':'crescendo', '>':'diminuendo'}[dyn])
                        wedge_open = True
                elif dyn:
                    el(el(dtype, 'dynamics'), dyn)
                else:
                    el(dtype, 'words', dr['words'])
                el(direction, 'offset', int((dr['beat']-mi*4)*DIVISIONS))
            cursor = Fraction(mi*4)
            main_coverage = []
            ordinal = 0
            for record in by_bar[mi]:
                beat, duration = record['beat'], record['duration']
                if beat != cursor:
                    el(el(measure, 'backup' if beat < cursor else 'forward'), 'duration', int(abs(beat-cursor)*DIVISIONS))
                cursor = beat
                if duration:
                    main_coverage.append((beat, beat+duration))
                    assert beat >= mi*4 and beat+duration <= (mi+1)*4
                for ci, pitch in enumerate(record['pitches'] or [None]):
                    ordinal += 1
                    nid = f'n{pi+1}m{mi+1}i{ordinal}'
                    note = el(measure, 'note', id=nid)
                    if record['grace']:
                        el(note, 'grace', **({'steal-time-previous':'0'} if record['after_grace'] else {}))
                    if ci:
                        el(note, 'chord')
                    if pitch:
                        pp = el(note, 'pitch')
                        for key in ('step', 'alter', 'octave'):
                            el(pp, key, pitch[key])
                    else:
                        el(note, 'rest', **({'measure':'yes'} if record['whole'] else {}))
                    if not record['grace']:
                        el(note, 'duration', int(duration*DIVISIONS))
                    key = (record['voice'], pitch['pitch']) if pitch else None
                    tie_stop = key in pending_ties if key else False
                    if tie_stop:
                        assert pending_ties.pop(key) == beat, ('Noncontiguous tie', nid)
                        el(note, 'tie', type='stop')
                    tie_start = bool(record.get('ties'))
                    if tie_start and key:
                        pending_ties[key] = beat+duration
                        el(note, 'tie', type='start')
                    el(note, 'voice', record['voice'])
                    written = record['written']
                    for denom, name in [(1,'whole'),(2,'half'),(4,'quarter'),(8,'eighth'),(16,'16th'),(32,'32nd')]:
                        base = Fraction(4,denom)
                        dots = next((i for i in range(3) if base*(2-Fraction(1,2**i)) == written), None)
                        if dots is not None:
                            el(note, 'type', name)
                            for _ in range(dots): el(note, 'dot')
                            break
                    else:
                        raise ValueError(('Unsupported written duration', written, nid))
                    if pitch and pitch['forced']:
                        el(note, 'accidental', {-2:'flat-flat', -1:'flat', 0:'natural', 1:'sharp', 2:'double-sharp'}[pitch['alter']])
                    if tie_stop: el(notations(note), 'tied', type='stop')
                    if tie_start: el(notations(note), 'tied', type='start')
                    if record.get('repeat_units'):
                        unit = record['repeat_units'][0]
                        el(el(notations(note), 'ornaments'), 'tremolo', round(math.log2(4/unit))-2, type='single')
                    if ci == 0:
                        for typ, number in record.get('slurs', []):
                            el(notations(note), 'slur', type=typ, number=number)
                        for art in record.get('articulations', []):
                            if art in ('.', 'accent'):
                                el(el(notations(note), 'articulations'), {'.':'staccato', 'accent':'accent'}[art])
                            elif art in ('trill', 'turn', 'delayed-turn'):
                                el(el(notations(note), 'ornaments'), 'trill-mark' if art=='trill' else art)
                            else: raise ValueError(('Unknown articulation', art, nid))
                        for typ in record.get('trill_spans', []):
                            ornaments = el(notations(note), 'ornaments')
                            if typ == 'start': el(ornaments, 'trill-mark')
                            el(ornaments, 'wavy-line', type=typ, number=1)
                        for sign in record.get('ornament_accidentals', []):
                            ornaments=notations(note).find('ornaments')
                            if ornaments is None: ornaments=el(notations(note),'ornaments')
                            el(ornaments,'accidental-mark',sign,placement='above')
                    event = dict(id=nid, part=pi, measure=mi+1, beat=float(beat), duration=float(duration),
                        voice=record['voice'], source_file=record['source_file'], source_line=record['source_line'])
                    if pitch:
                        event.update(pitch=pitch['pitch'], tie_stop=tie_stop, tie_start=tie_start,
                                     tremolo=bool(record.get('repeat_units')), chord=ci>0,
                                     grace=record['grace'], after_grace=record['after_grace'])
                        if record.get('repeat_units'): event['repeat_unit_beats'] = record['repeat_units'][0]
                        if record.get('alternation'): event['alternation'] = record['alternation']
                        events.append(event)
                    else:
                        event['whole'] = record['whole']; rests.append(event)
                cursor += duration
            # A union allows a real second voice without double-counting the bar.
            covered = Fraction(mi*4)
            for start, end in sorted(main_coverage):
                assert start <= covered, ('Gap in bar', filename, mi+1, covered, start)
                covered = max(covered, end)
            assert covered == (mi+1)*4, ('Incomplete XML bar', filename, mi+1, covered)
            if mi == config['bars']-1: el(el(measure, 'barline', location='right'), 'bar-style', 'light-heavy')
        assert not pending_ties, (filename, pending_ties)
    # A regression against the previously accepted excerpt, independent of IDs.
    old = json.loads((source_directory/'source-events.json').read_text())
    signature = lambda e: (e['part'], e['beat'], e['duration'], e['pitch'], e['tie_stop'], e['tie_start'], e.get('repeat_unit_beats'))
    assert Counter(map(signature, old)) == Counter(signature(e) for e in events if e['measure'] <= 51), 'Opening changed'
    E.indent(score)
    (assets/'source-score.musicxml').write_bytes(E.tostring(score, encoding='utf-8', xml_declaration=True))
    for name, value in [('source-events.json',events),('rests.json',rests),('piece.json',config)]:
        (assets/name).write_text(json.dumps(value, indent=2)+'\n')
    report = dict(parts=reports, bars=429, source_notes=len(events), grace_notes=sum(e['grace'] for e in events),
                  opening_matches_accepted_excerpt=True, original_source_unchanged=True)
    (assets/'import-report.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destination', type=Path)
    write_score(parser.parse_args().destination)
