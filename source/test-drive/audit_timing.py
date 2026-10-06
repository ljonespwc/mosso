"""Recheck Test Drive's dense passages without changing their playback map.

The normal coarse pitch grid can skip alternating sixteenths. This diagnostic
samples each eighth of a quarter, compares small whole-bar offsets, and retains
the complete curve rather than promoting its maximum into an asserted onset.
It also checks ensemble attacks using independently calculated spectral flux.
Neither measurement is isolated-instrument or human listening ground truth.
"""
from pathlib import Path
import argparse
import hashlib
import json
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'app/tools'))
from align_score import acoustic_features, score_features, STEP
from check_alignment import check as check_onsets


def audit(prepared, output, cache):
    assets = Path(prepared).resolve() / 'assets'
    output = Path(output).resolve()
    if not output.is_relative_to(ROOT / 'scratch'):
        raise ValueError('Keep generated timing evidence under scratch/')
    output.mkdir(parents=True, exist_ok=True)
    cache = Path(cache).resolve()
    cache.mkdir(parents=True, exist_ok=True)
    events_path = assets / 'score-events.json'
    alignment_path = assets / 'alignment.json'
    events = json.loads(events_path.read_text())
    alignment = json.loads(alignment_path.read_text())
    recipe = json.loads((HERE / 'recipe.json').read_text())['piece']
    beats = np.array([r['beat'] for r in alignment])
    times = np.array([r['time'] for r in alignment])
    if beats[0] != 0 or beats[-1] != 278 or np.any(np.diff(times) <= 0):
        raise ValueError('Expected the complete monotonic performed cue')
    audio, audio_times, pitches, audio_hash = acoustic_features(HERE / 'recording.flac', cache)
    score, grid = score_features(events, 278, pitches, step=.125)
    offsets = np.arange(-12, 13) / 100
    rows = []
    for bar, begin, end in zip(recipe['source_measures'], recipe['bar_beats'], recipe['bar_beats'][1:]):
        use = (grid >= begin) & (grid < end)
        reference_times = np.interp(grid[use] + .0625, beats, times)
        fits = []
        for shift in offsets:
            at = np.clip(np.rint((reference_times + shift) / STEP).astype(int), 0, len(audio_times) - 1)
            fits.append(float(np.mean(np.sum(score[:, use] * audio[:, at], axis=0))))
        best = int(np.argmax(fits))
        rows.append(dict(sourceBar=bar, start=round(float(np.interp(begin, beats, times)), 3),
                         end=round(float(np.interp(end, beats, times)), 3),
                         bestWholeBarOffsetMs=round(float(offsets[best] * 1000)),
                         currentPitchSimilarity=round(fits[12], 5),
                         bestPitchSimilarity=round(fits[best], 5),
                         improvement=round(fits[best] - fits[12], 5),
                         offsetCurve=[round(v, 5) for v in fits]))
    # The shared audit's 75% threshold with 16 supplies a documented 12-part
    # candidate threshold. This is a supplemental check, not a changed roster.
    onset_path = output / 'ensemble-onsets.json'
    check_onsets(assets / 'timed-notes.json', HERE / 'recording.flac', onset_path, 16)
    onsets = json.loads(onset_path.read_text())
    onsets['method'] = onsets['method'].replace('at least 75% of parts', 'at least 12 of the actual 36 source parts')
    onsets['actualSourcePartCount'] = 36
    onsets['minimumAttackingParts'] = 12
    onset_path.write_text(json.dumps(onsets, indent=2) + '\n')
    result = dict(method='Pitch fit at 1/8-quarter resolution; 25 whole-bar offsets from -120 to +120 ms. '
                         'Broad/flat maxima do not establish a timing error. No map or note is changed.',
                  audioSha256=audio_hash,
                  sourceEventsSha256=hashlib.sha256(events_path.read_bytes()).hexdigest(),
                  alignmentSha256=hashlib.sha256(alignment_path.read_bytes()).hexdigest(),
                  offsetMs=[round(float(v * 1000)) for v in offsets],
                  sourceBarsChecked=len(rows), scoreCorrections=[], timingCorrections=[],
                  ensembleOnsets=onsets['matched'], isolatedOnsets=onsets['isolated'],
                  targetedBars=[r for r in rows if r['sourceBar'] == 30 or 48 <= r['sourceBar'] <= 55], bars=rows)
    (output / 'timing-audit.json').write_text(json.dumps(result, indent=2) + '\n')
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prepared', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--cache', type=Path, default=ROOT / 'scratch/test-drive-cache/audio')
    args = parser.parse_args()
    result = audit(args.prepared, args.output, args.cache)
    print(json.dumps({k: v for k, v in result.items() if k not in ('bars', 'targetedBars')}, indent=2))
