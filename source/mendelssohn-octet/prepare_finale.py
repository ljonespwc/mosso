"""Prepare complete-finale notation into an explicit output folder.

The accepted excerpt's source assets are never overwritten. Audio alignment
and browser export are separate, reusable commands documented in the workflow.
"""
from pathlib import Path
import argparse
import json
import os
import subprocess
import sys

from import_finale import write_score


def prepare(destination):
    write_score(destination)
    assets = destination/'assets'
    original_assets = Path(__file__).resolve().parent/'assets'
    config = json.loads((assets/'piece.json').read_text())
    config.update(lead_in=0, portrait_directory=os.path.relpath(original_assets,assets),
                  audio=os.path.relpath(original_assets/'performance.ogg',assets),
                  audio_duration=float(subprocess.check_output(['ffprobe','-v','error','-show_entries',
                    'format=duration','-of','default=nw=1:nk=1',str(original_assets/'performance.ogg')])),
                  credit_line='Recording: CC BY 3.0  ·  Score: Alexander Klein / Mutopia, CC BY-SA 4.0  ·  Complete finale')
    (assets/'piece.json').write_text(json.dumps(config,indent=2)+'\n')
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'app/tools'))
    from prepare_notation import prepare as notation
    notation(assets)



if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destination',type=Path)
    parser.add_argument('--browser',type=Path,help='Also align the recording and export a browser asset folder')
    parser.add_argument('--cache',type=Path,default=Path('scratch/finale-build'))
    args=parser.parse_args()
    prepare(args.destination)
    if args.browser:
        tools=Path(__file__).resolve().parents[2]/'app/tools'
        sys.path.insert(0,str(tools))
        from align_score import prepare as align
        assets=args.destination/'assets'
        config=json.loads((assets/'piece.json').read_text())
        align(assets/'score-events.json',assets/config['audio'],assets,
              config['bars']*config['beats_per_bar'],args.cache,beats_per_bar=config['beats_per_bar'])
        from check_alignment import check
        check(assets/'timed-notes.json',assets/config['audio'],assets/'onset-checks.json',len(config['parts']))
        subprocess.run([sys.executable,str(tools/'export_assets.py'),str(args.destination),str(args.browser)],check=True)
        from prepare_energy import prepare as energy
        energy(args.browser)
