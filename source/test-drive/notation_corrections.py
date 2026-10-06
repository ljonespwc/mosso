"""Narrow transcription repairs supported by preserved printed pages.

Keep the purchased archive untouched. Edits apply only to a derived copy;
free trills never become invented timed attacks.
"""
import json
import xml.etree.ElementTree as E


def apply_corrections(score):
    changes = []
    # Preserve original ordinals before removing auxiliary chord notes.
    for part in score.findall('part'):
        for measure in part.findall('measure'):
            for ordinal, note in enumerate(measure.findall('note'), 1):
                note.set('data-source-note', str(ordinal))
    # Manuscript p4, bars17–20: ordinary double-beamed sixteenths with no
    # additional stem stroke. Removing these errors does not change timing.
    violin = score.find("part[@id='P33']")
    for bar in range(17, 21):
        measure = violin.find(f"measure[@number='{bar}']")
        repaired = []
        for note in measure.findall('note'):
            tremolo = note.find('notations/ornaments/tremolo')
            if tremolo is None:
                continue
            if note.findtext('type') != '16th' or note.findtext('duration') != '6' or tremolo.text != '1':
                raise ValueError('Violin II pinned shorthand changed')
            ornament = note.find('notations/ornaments')
            ornament.remove(tremolo)
            if not list(ornament):
                note.find('notations').remove(ornament)
            repaired.append(int(note.get('data-source-note')))
        if len(repaired) != 7:
            raise ValueError('Expected seven erroneous Violin II strokes per bar')
        changes.append(dict(id='remove-spurious-violin-ii-strokes', sourcePart='P33',
                            sourceMeasure=bar, sourceNotes=repaired, reference='reference/manuscript-page-04.jpg',
                            evidence='Ordinary beamed sixteenth notes in printed Violin II; no stem tremolo stroke.',
                            alteredPitches=False, alteredDurations=False, inventedAttacks=0))
    # Manuscript p9: piccolo and upper flute pitch hold D with a flat
    # auxiliary trill across bars40–41. The export represents Eb as a chord.
    # Flute II's accidental and 43–44 free tremolo remain for review.
    for pid in ('P1', 'P2'):
        part = score.find(f"part[@id='{pid}']")
        for bar in (40, 41):
            measure = part.find(f"measure[@number='{bar}']")
            notes = measure.findall('note')
            if len(notes) != 2:
                raise ValueError('Expected pinned D/E-flat ornamental chord')
            main, aux = notes
            signatures = [(n.findtext('pitch/step'), n.findtext('pitch/alter', '0'),
                           n.findtext('pitch/octave'), n.findtext('duration')) for n in notes]
            if signatures != [('D', '0', '6', '96'), ('E', '-1', '6', '96')] or aux.find('chord') is None:
                raise ValueError('Pinned wind trill pitches changed')
            ornaments = main.find('notations/ornaments')
            tremolo = ornaments.find('tremolo')
            if tremolo is None or tremolo.text != '3':
                raise ValueError('Expected source free tremolo encoding')
            ornaments.remove(tremolo)
            if bar == 40:
                E.SubElement(ornaments, 'trill-mark')
                E.SubElement(ornaments, 'accidental-mark', {'placement': 'above'}).text = 'flat'
            E.SubElement(ornaments, 'wavy-line', {'type': 'start' if bar == 40 else 'stop', 'number': '1'})
            main.set('data-source-notes', json.dumps([int(n.get('data-source-note')) for n in notes]))
            measure.remove(aux)
            changes.append(dict(id='restore-written-wind-trill', sourcePart=pid, sourceMeasure=bar,
                                sourceNotes=[1, 2], reference='reference/manuscript-page-09.jpg',
                                evidence='D principal note with flat-auxiliary trill, tied across bars40–41.',
                                principalWrittenPitch=86, auxiliaryWrittenPitch=87,
                                removedSimultaneousAuxiliary=1, inventedAttacks=0))
    return changes
