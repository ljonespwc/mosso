"""Build a clearly bounded two-player listening diagnostic with acquired audio.

This aligns only the checked bars41–49; no raw OMR note enters the proof.
Timing remains a candidate for listening review, not an accepted full score.
"""
from pathlib import Path
from fractions import Fraction
import argparse
import hashlib
import json
import sys
import numpy as np

from prepare_pilot import HERE, ROOT, load_source, pulse_events, make_xml, write_xml, render
sys.path.insert(0, str(ROOT / 'app/tools'))
from align_score import acoustic_features, score_features, align_segment, STEP


def find_passage(score, audio):
    similarity = score.T @ audio
    beats = np.arange(score.shape[1]) * .5
    audible = np.linalg.norm(score, axis=0) > 0
    best = (-np.inf, None, None)
    for duration in np.arange(.36, .80, .002):
        offsets = np.rint((beats[audible] + .25) * duration / STEP).astype(int)
        starts = np.arange(audio.shape[1] - offsets[-1])
        values = similarity[audible][np.arange(sum(audible))[:, None], starts[None, :] + offsets[:, None]].mean(axis=0)
        index = int(np.argmax(values))
        if values[index] > best[0]:
            best = (float(values[index]), float(index * STEP), float(duration))
    return best, similarity


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    output = args.output.resolve()
    scratch = (ROOT / 'scratch').resolve()
    if output == scratch or not output.is_relative_to(scratch):
        raise ValueError('Use a new diagnostic folder under scratch/')
    if output.exists() and (not output.is_dir() or any(output.iterdir())):
        raise ValueError('Output must be new or empty')
    audio = HERE / 'recording.flac'
    provenance = json.loads((HERE / 'recording-provenance.json').read_text())
    if hashlib.sha256(audio.read_bytes()).hexdigest() != provenance['sha256']:
        raise ValueError('The acquired audio differs from its provenance')
    data = load_source()
    raw = pulse_events(data)
    output.mkdir(parents=True, exist_ok=True)
    cache = scratch / 'superman-alignment/cache'
    cache.mkdir(parents=True, exist_ok=True)
    features, times, pitches, audio_hash = acoustic_features(audio, cache)
    events = [dict(beat=float(Fraction(n['pulse_onset'])), duration=float(Fraction(n['pulse_duration'])),
                   pitch=n['sounding_pitch'], part=n['part']) for n in raw if not n['rest']]
    score, beats = score_features(events, 36, pitches)
    fit, similarity = find_passage(score, features)
    # No pitch evidence in an all-rest interval should pull the alignment shorter.
    similarity[np.linalg.norm(score, axis=0) == 0] = .5
    path = align_segment(similarity, round(fit[1] / STEP), fit[2] * .5 / STEP)
    aligned = path * STEP
    assert len(aligned) == 73 and np.all(np.diff(aligned) > 0)
    boundaries = np.r_[beats, 36]
    for event in raw:
        onset = float(Fraction(event['pulse_onset']))
        end = onset + float(Fraction(event['pulse_duration']))
        event.update(start=float(np.interp(onset, boundaries, aligned)),
                     end=float(np.interp(end, boundaries, aligned)))
    independent = {}
    for part in data['parts']:
        one, _ = score_features([n for n in events if n['part'] == part['id']], 36, pitches)
        independent[part['id']] = find_passage(one, features)[0]
    logs = {}
    write_xml(make_xml(data), output / 'source-pilot.musicxml')
    for part in data['parts']:
        path = output / f'source-{part["id"]}.musicxml'
        write_xml(make_xml(data, [part['id']]), path)
        logs[part['id']] = render(path, output)
    report = dict(status='bounded-diagnostic-timing-needs-listening-review', completePiece=False,
                  sourceBars=[41,49], parts=['Flute I','Horn I in F'], sourceRecords=len(raw),
                  sourceSha256=data['source_sha256'], audioSha256=audio_hash,
                  audioSeconds=float(times[-1]), audioISRC='DEN962136108',
                  method='Existing harmonic pitch features; global constant-tempo passage search, then monotonic local duration-aware alignment.',
                  globalFit=dict(similarity=fit[0], start=fit[1], secondsPerPulse=fit[2]),
                  independentPartFits=independent,
                  start=float(aligned[0]), end=float(aligned[-1]), verovioLogs=logs,
                  limits=['Nine bars and two players only; no full orchestral score.',
                          'The horn provides the stronger matching evidence; flute-only global search is ambiguous.',
                          'Audio timing is a candidate, not independently accepted listening alignment.',
                          'Different part-local meters remain in the source engravings; shared pulses drive highlights.'])
    payload = dict(report=report, events=raw,
                   anchors=[dict(pulse=float(p),time=float(t)) for p,t in zip(boundaries,aligned)])
    (output / 'diagnostic.json').write_text(json.dumps(payload, indent=2)+'\n')
    (output / 'pulse-events.json').write_text(json.dumps(raw, indent=2)+'\n')
    (output / 'review.json').write_text(json.dumps(report, indent=2)+'\n')
    page = (HERE / 'diagnostic-template.html').read_text()
    for part in ['flute1','horn1']:
        page = page.replace('{{' + part + '}}', (output / f'source-{part}-1.svg').read_text())
    # The local review server can expose this folder alone. Preserve the masters
    # with symlinks rather than copying audio or exposing the repository root.
    (output / 'recording.flac').symlink_to(audio)
    (output / 'printed-source.pdf').symlink_to(HERE / data['source_file'])
    page = page.replace('{{audio}}', 'recording.flac')
    page = page.replace('{{pdf}}', 'printed-source.pdf')
    (output / 'index.html').write_text(page)
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
