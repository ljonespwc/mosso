"""Offline recording-energy proxy; stdlib + FFmpeg. No runtime audio analysis.
Run: python3 app/tools/prepare_energy.py
"""
from pathlib import Path
import array
import hashlib
import json
import math
import subprocess
import sys

APP = Path(__file__).resolve().parents[1]


def prepare(app=APP):
    audio = app / 'assets/performance.m4a'
    rate, step = 12000, 0.05
    pcm = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(audio),
                                   '-ac', '1', '-ar', str(rate), '-f', 'f32le', '-'])
    samples = array.array('f', pcm)
    if sys.byteorder != 'little':
        samples.byteswap()
    stride = round(rate * step)
    db = []
    for i in range(0, len(samples), stride):
        window = samples[i:i + stride]
        rms = math.sqrt(sum(x * x for x in window) / len(window))
        db.append(20 * math.log10(max(rms, 1e-6)))
    # Calibrate against the scored performance; exclude lead-in and closing fade.
    score = json.loads((app / 'assets/score.json').read_text())
    lead, finish = score['layout']['LEAD'], score['layout']['FINISH']
    audible = sorted(db[math.ceil(lead / step):math.floor((lead + finish) / step)])
    low, high = audible[int(len(audible) * .05)], audible[int(len(audible) * .95)]
    high = max(high, low + 6)
    values, smooth = [], 0
    for x in db:
        level = max(0, min(1, (x - low) / (high - low)))
        tau = .32 if level > smooth else .65
        smooth += (level - smooth) * (1 - math.exp(-step / tau))
        values.append(round(smooth, 5))
    # RMS frames describe the following 50 ms; start with zero, no pre-onset glow.
    result = {'step': step, 'values': [0] + values, 'calibrationDb': [low, high],
              'audioSha256': hashlib.sha256(audio.read_bytes()).hexdigest(),
              'method': 'mono RMS, 50ms frames; p5/p95 log calibration within score; 320ms attack / 650ms release'}
    (app / 'assets/energy.json').write_text(json.dumps(result, separators=(',', ':')) + '\n')
    print(f'Prepared {len(values)} energy samples; calibration {low:.1f} to {high:.1f} dB')


if __name__ == '__main__':
    prepare(Path(sys.argv[1]).resolve() if len(sys.argv)>1 else APP)
