"""Independent acoustic-onset spot checks for a prepared timing map.

These are heuristic correspondences, not performer-labelled ground truth.
The report includes unmatched attacks and nearest-neighbor spacing so dense
passages cannot be mistaken for isolated, unambiguous timing evidence.
"""
from pathlib import Path
import argparse
import hashlib
import json
import math
import subprocess
import numpy as np
from scipy import signal, ndimage


def check(events_path, audio_path, output, parts):
    rate,hop=22050,110
    samples=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(audio_path),
        '-ac','1','-ar',str(rate),'-f','f32le','-']),'<f4')
    _,times,spectrum=signal.stft(samples,rate,nperseg=1024,noverlap=1024-hop,boundary='zeros')
    magnitude=np.log1p(abs(spectrum)*1000)
    flux=np.maximum(np.diff(magnitude,axis=1,prepend=magnitude[:,:1]),0).mean(axis=0)
    flux=ndimage.gaussian_filter1d(flux,1)
    peaks,_=signal.find_peaks(flux,distance=round(.06*rate/hop),prominence=.008)
    events=json.loads(events_path.read_text());groups={}
    for event in events:
        if event['attack'] and not event.get('grace'):
            groups.setdefault(event['beat'],[]).append(event)
    attacks=np.array(sorted({e['start'] for group in groups.values() for e in group}))
    checks=[];unmatched=[]
    for beat,notes in sorted(groups.items()):
        if len({e['part'] for e in notes})<max(2,math.ceil(parts*.75)):continue
        time=notes[0]['start'];near=peaks[abs(times[peaks]-time)<.12]
        if not len(near):unmatched.append(dict(beat=beat,time=time));continue
        peak=near[np.argmax(flux[near])]
        index=np.searchsorted(attacks,time)
        gap=min(time-attacks[index-1] if index else math.inf,
                attacks[index+1]-time if index+1<len(attacks) else math.inf)
        checks.append(dict(beat=beat,time=round(time,3),audioOnset=round(float(times[peak]),3),
                           differenceMs=round(float((times[peak]-time)*1000),1),
                           isolated=bool(gap>=.17)))
    def summary(items):
        delta=np.array([e['differenceMs'] for e in items])
        return dict(count=len(items),medianAbsoluteMs=float(np.median(abs(delta))) if len(delta) else None,
                    p90AbsoluteMs=float(np.quantile(abs(delta),.9)) if len(delta) else None)
    report=dict(method='46ms log-spectral flux; strongest onset within 120ms of attacks in at least 75% of parts. Heuristic correspondence, not ground truth.',
                audioSha256=hashlib.sha256(audio_path.read_bytes()).hexdigest(),
                timedEventsSha256=hashlib.sha256(events_path.read_bytes()).hexdigest(),
                matched=summary(checks),isolated=summary([e for e in checks if e['isolated']]),
                unmatched=unmatched,checks=checks)
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k not in ('checks','unmatched')},indent=2))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('events',type=Path);parser.add_argument('audio',type=Path)
    parser.add_argument('output',type=Path);parser.add_argument('--parts',required=True,type=int)
    args=parser.parse_args();check(args.events,args.audio,args.output,args.parts)
