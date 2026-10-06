"""Offline score-to-human-recording alignment with cached acoustic analysis.

Inputs are pitched events (quarter-note beats) and a real recording. Outputs
include a monotonic beat map and a review report, not a claim of perfect timing.
The same command accepts any part count and score length. Written repeats must
already follow the recording's performance order. Optional reviewed anchors
can constrain difficult passages without changing any musical event.
"""
from pathlib import Path
import argparse
import hashlib
import json
import subprocess

import numpy as np
from scipy import signal, ndimage

RATE = 22050
HOP = 441
STEP = HOP / RATE
PITCH_MIN = 24
PITCH_MAX = 108  # Includes the E.T. glockenspiel's sounding pitches above MIDI 100.


def acoustic_features(audio, cache):
    digest = hashlib.sha256(audio.read_bytes()).hexdigest()
    path = cache / f'acoustic-v3-{digest[:16]}.npz'
    if path.exists():
        saved = np.load(path)
        return saved['features'], saved['times'], saved['pitches'], digest
    pcm = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(audio),
                                   '-ac', '1', '-ar', str(RATE), '-f', 'f32le', '-'])
    samples = np.frombuffer(pcm, '<f4')
    freq, times, spectrum = signal.stft(samples, RATE, nperseg=4096,
                                      noverlap=4096-HOP, boundary='zeros')
    magnitude = np.abs(spectrum).astype(np.float32)
    del spectrum
    pitches = np.arange(PITCH_MIN, PITCH_MAX + 1)
    templates = np.zeros((len(freq), len(pitches)), np.float32)
    for index, fundamental in enumerate(440*2**((pitches-69)/12)):
        for harmonic in range(1, 9):
            templates[:, index] += np.exp(-.5*((freq-fundamental*harmonic)/
                                            max(4, fundamental*harmonic*.008))**2)/harmonic**.85
    whiten = 1/np.maximum(ndimage.gaussian_filter1d(magnitude.mean(axis=1), 20), .00001)**.6
    templates *= whiten[:, None]
    templates /= np.linalg.norm(templates, axis=0)
    projected = np.maximum(templates.T @ (magnitude*whiten[:, None]), 1e-10)
    del magnitude
    activation = projected.copy()
    gram = templates.T @ templates
    for _ in range(70):
        activation *= projected / np.maximum(gram @ activation, 1e-10)
    features = np.sqrt(activation)
    features /= np.maximum(np.linalg.norm(features, axis=0), 1e-10)
    np.savez_compressed(path, features=features, times=times, pitches=pitches)
    print(f'Analyzed {len(samples)/RATE:.2f}s of human audio', flush=True)
    return features, times, pitches, digest


def score_features(events, end_beat, pitches, step=.5):
    assert np.isfinite(end_beat) and end_beat>0 and abs(end_beat/step-round(end_beat/step))<1e-6
    beats = np.arange(0, end_beat, step)
    features = np.zeros((len(pitches), len(beats)), np.float32)
    for event in events:
        assert np.isfinite(event['beat']) and np.isfinite(event['duration'])
        assert event['beat']>=0 and event['duration']>=0 and event['beat']+event['duration']<=end_beat
        if event.get('grace') or event.get('unpitched') or event['duration'] <= 0:
            continue
        assert pitches[0] <= event['pitch'] <= pitches[-1], event
        # Sample inside each interval, avoiding notation-boundary ambiguity.
        first = max(0, int(np.ceil((event['beat']-.2*step)/step)))
        last = min(len(beats), int(np.ceil((event['beat']+event['duration']-.2*step)/step)))
        features[event['pitch']-pitches[0], first:last] = 1
    features /= np.maximum(np.linalg.norm(features, axis=0), 1e-10)
    return features, beats


def find_opening(score, audio, quarter_hint=None):
    best = (-np.inf, None, None)
    qs = np.arange(1, min(17, score.shape[1]/2), .5)
    # The complete performance gives a rough tempo scale. Slow movements must
    # not inherit the fast-movement search range used by the original excerpt.
    low, high = (.12, .61) if quarter_hint is None else (quarter_hint*.55, quarter_hint*1.65)
    for quarter in np.arange(low, high, .002):
        for start in np.arange(0, 3.01, .02):
            at = np.rint((start+(qs+.23)*quarter)/STEP).astype(int)
            if at[-1] >= audio.shape[1]: continue
            value = np.mean(np.sum(score[:, (qs*2).astype(int)] * audio[:, at], axis=0))
            if value > best[0]: best = (float(value), float(quarter), float(start))
    return best


def align_segment(similarity, origin, expected, forced_end=None, flexible=None):
    """Duration-aware dynamic programming, with only two cost rows in memory."""
    rows, cols = similarity.shape
    previous = np.full(cols+1, np.inf, np.float32)
    previous[origin] = 0
    back = np.zeros((rows, cols+1), np.uint16)
    low, high = max(2, int(expected*.55)), min(60, int(expected*1.8)+1)
    for row in range(rows):
        free = flexible is not None and flexible[row]
        row_high = min(cols, 250) if free else high
        penalty = .0005 if free else .055
        cumulative = np.r_[np.float32(0), np.cumsum(.5-similarity[row], dtype=np.float32)]
        current = np.full(cols+1, np.inf, np.float32)
        for duration in range(low, row_high+1):
            candidate = (previous[:-duration] + cumulative[duration:] - cumulative[:-duration]
                         + penalty*(duration-expected)**2)
            better = candidate < current[duration:]
            current[duration:][better] = candidate[better]
            back[row, duration:][better] = duration
        previous = current
    finish = int(np.argmin(previous)) if forced_end is None else forced_end
    assert np.isfinite(previous[finish]), 'Reviewed anchors imply an impossible tempo'
    path = [finish]
    for row in range(rows-1, -1, -1):
        duration = int(back[row, path[-1]])
        assert duration > 0
        path.append(path[-1]-duration)
    path.reverse()
    return np.asarray(path)


def prepare(events_path, audio_path, output, end_beat, cache, reviewed=None, beats_per_bar=4, bar_beats=None):
    output.mkdir(parents=True, exist_ok=True); cache.mkdir(parents=True, exist_ok=True)
    events = json.loads(events_path.read_text())
    features, times, pitches, digest = acoustic_features(audio_path, cache)
    score, beats = score_features(events, end_beat, pitches)
    flexible = np.zeros(len(beats), dtype=bool)
    for event in events:
        if event.get('fermata'):
            flexible[(beats >= event['beat']) & (beats < event['beat']+event['duration'])] = True
    opening = find_opening(score, features, times[-1]/end_beat)
    print('Opening similarity / quarter seconds / start:', opening, flush=True)
    similarity = score.T @ features
    # Written ensemble rests have no pitch evidence. A neutral cost preserves
    # tempo there instead of spuriously shortening rests to reduce total cost.
    similarity[np.linalg.norm(score, axis=0) == 0, :] = .5
    anchors = json.loads(reviewed.read_text()) if reviewed else []
    points = [(0, max(0, round(opening[2]/STEP)))]
    for anchor in anchors:
        assert 0<=anchor['beat']<=end_beat and 0<=anchor['time']<=times[-1]
        index = round(anchor['beat']*2)
        assert abs(index/2-anchor['beat']) < 1e-6
        if index == 0: points[0] = (0, round(anchor['time']/STEP))
        else: points.append((index, round(anchor['time']/STEP)))
    points.sort()
    if points[-1][0] != len(beats): points.append((len(beats), None))
    path = []
    for (b0, t0), (b1, t1) in zip(points, points[1:]):
        assert b1 > b0 and (t1 is None or t1 > t0)
        expected = (t1-t0)/(b1-b0) if t1 is not None else opening[1]*.5/STEP
        local = align_segment(similarity[b0:b1], t0, expected, t1, flexible[b0:b1])
        path.extend(local[:-1]); last = local[-1]
    path.append(last)
    path = np.asarray(path)
    beat_times = path*STEP
    assert np.all(np.diff(beat_times) > 0)
    result = [dict(beat=float(b), time=round(float(t), 6)) for b, t in zip(np.r_[beats,end_beat], beat_times)]
    (output/'alignment.json').write_text(json.dumps(result, indent=2)+'\n')
    timed = []
    for event in events:
        item = dict(event)
        item['start'] = float(np.interp(event['beat'], np.r_[beats,end_beat], beat_times))
        item['end'] = float(np.interp(event['beat']+event['duration'], np.r_[beats,end_beat], beat_times))
        timed.append(item)
    (output/'timed-notes.json').write_text(json.dumps(timed, indent=2)+'\n')
    confidence = np.array([similarity[i,a:b].mean() for i,(a,b) in enumerate(zip(path,path[1:]))])
    bars = []
    steps_per_bar=round(beats_per_bar*2)
    assert steps_per_bar>0 and abs(steps_per_bar-beats_per_bar*2)<1e-6
    boundaries = bar_beats if bar_beats is not None else list(np.arange(0,end_beat,beats_per_bar))+[end_beat]
    for measure, (begin, finish) in enumerate(zip(boundaries,boundaries[1:]), 1):
        row, end = round(begin*2), round(finish*2)
        bars.append(dict(measure=measure, beat=float(beats[row]), start=float(beat_times[row]),
                         end=float(beat_times[end]), similarity=round(float(confidence[row:end].mean()), 4)))
    report = dict(audioSha256=digest, eventsSha256=hashlib.sha256(events_path.read_bytes()).hexdigest(),
                  method='harmonic pitch features; monotonic duration-aware alignment; 20ms audio frames / half-quarter beat anchors',
                  scoreEndBeat=end_beat, alignedEndSeconds=float(beat_times[-1]),
                  openingFit=opening, reviewedAnchors=anchors, bars=bars,
                  reviewRequired=True, weakestBars=sorted(bars,key=lambda b:b['similarity'])[:20])
    (output/'alignment-report.json').write_text(json.dumps(report, indent=2)+'\n')
    np.savez_compressed(cache/'aligned-features.npz', features=features, times=times, pitches=pitches,
                        beats=np.r_[beats,end_beat], alignedTimes=beat_times, confidence=confidence)
    print(f'Aligned {end_beat:g} beats to {beat_times[-1]:.2f}s; review report written', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('events', type=Path)
    parser.add_argument('audio', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--end-beat', required=True, type=float)
    parser.add_argument('--cache', required=True, type=Path)
    parser.add_argument('--reviewed', type=Path)
    parser.add_argument('--beats-per-bar',type=float,default=4,help='Constant meter in quarter-note beats')
    args = parser.parse_args()
    prepare(args.events, args.audio, args.output, args.end_beat, args.cache, args.reviewed,args.beats_per_bar)
