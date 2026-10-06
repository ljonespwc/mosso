"""Recording-derived landmark checks for the complete E.T. local preview.

Complements the shared 75%-of-parts onset check, which is sparse for this roster.
Every nearby candidate is retained; nearest peaks are not labelled ground truth.
No anchors are written or changed by this review tool.
"""
from pathlib import Path
import argparse
import hashlib
import json
import subprocess
import numpy as np
from scipy import ndimage, signal

LANDMARK_BARS = [1,9,17,25,29,34,43,50,55,62,63,68,69,73,75,77,79,83,87,88,89]


def audit(events_path, recording, output):
    events=json.loads(events_path.read_text())
    attacks=[e for e in events if e['attack'] and not e.get('grace')]
    attack_times=np.array(sorted({e['start'] for e in attacks}))
    rate,hop=22050,110
    audio=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(recording),
        '-map','0:a:0','-ac','1','-ar',str(rate),'-f','f32le','-']),'<f4')
    _,times,spectrum=signal.stft(audio,rate,nperseg=1024,noverlap=1024-hop,boundary='zeros')
    magnitude=np.log1p(abs(spectrum)*1000)
    flux=ndimage.gaussian_filter1d(np.maximum(np.diff(magnitude,axis=1,prepend=magnitude[:,:1]),0).mean(axis=0),1)
    peaks,_=signal.find_peaks(flux,distance=round(.06*rate/hop),prominence=.008)
    checks=[]
    for bar in LANDMARK_BARS:
        notes=[e for e in attacks if e['measure']==bar]
        first=min(notes,key=lambda e:e['start']);time=first['start']
        simultaneous=[e for e in notes if abs(e['start']-time)<1e-8]
        near=peaks[abs(times[peaks]-time)<=.25]
        candidates=[dict(time=round(float(times[n]),4),differenceMs=round(float(times[n]-time)*1000,1),
                         flux=round(float(flux[n]),6)) for n in near]
        index=np.searchsorted(attack_times,time)
        gap=min(time-attack_times[index-1] if index else np.inf,
                attack_times[index+1]-time if index+1<len(attack_times) else np.inf)
        checks.append(dict(bar=bar,beat=first['beat'],predictedTime=round(time,4),
            attackingParts=len({e['part'] for e in simultaneous}),
            neighboringAttackGapMs=round(float(gap)*1000,1),
            candidates=candidates,
            nearest=min(candidates,key=lambda row:abs(row['differenceMs'])) if candidates else None,
            ambiguous=bool(len(candidates)>1 or gap<.17)))
    deltas=[abs(c['nearest']['differenceMs']) for c in checks if c['nearest']]
    report=dict(method='46 ms positive log-spectral flux, 5 ms hop; all peaks within ±250 ms of the first scored attack at 21 distributed landmarks. Nearest-peak residuals are heuristic and biased by proximity; multiple candidates and dense score attacks are marked ambiguous. No anchor edits.',
        audioSha256=hashlib.sha256(recording.read_bytes()).hexdigest(),
        timedEventsSha256=hashlib.sha256(events_path.read_bytes()).hexdigest(),
        listeningAccepted=False,landmarks=len(checks),matched=len(deltas),
        medianNearestAbsoluteMs=float(np.median(deltas)),
        p90NearestAbsoluteMs=float(np.quantile(deltas,.9)),
        ambiguous=sum(c['ambiguous'] for c in checks),checks=checks)
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='checks'},indent=2))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('events',type=Path);parser.add_argument('output',type=Path)
    args=parser.parse_args()
    audit(args.events,Path(__file__).parent/'recording.flac',args.output)
