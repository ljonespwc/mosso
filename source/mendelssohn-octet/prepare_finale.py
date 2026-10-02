"""Prepare complete-finale notation into an explicit output folder.

The accepted excerpt's source assets are never overwritten. Audio alignment
and browser export are separate, reusable commands documented in the workflow.
"""
from pathlib import Path
from collections import defaultdict
import argparse
import json
import os
import subprocess
import sys
import xml.etree.ElementTree as E

import verovio
from import_finale import write_score
from expand_repetitions import expand_score


def beam_notes(score, events):
    """Engrave measured notes in half-bar groups, separately for each voice."""
    lookup = {e['id']: e for e in events}
    for measure in score.findall('./part/measure'):
        groups = defaultdict(list)
        for note in measure.findall('note'):
            event = lookup.get(note.get('id'))
            if not event or event.get('grace') or event.get('chord'):
                continue
            for beam in note.findall('beam'): note.remove(beam)
            groups[(event.get('voice',1), int(event['beat']//2))].append((note,event))
        for candidates in groups.values():
            run = []
            def flush():
                if len(run) < 2: return
                for i,(note,event) in enumerate(run):
                    count = {'eighth':1,'16th':2,'32nd':3}.get(note.findtext('type'),0)
                    for level in range(1,count+1):
                        beam = E.Element('beam',number=str(level))
                        beam.text = 'begin' if i==0 else 'end' if i==len(run)-1 else 'continue'
                        notation = note.find('notations')
                        note.insert(list(note).index(notation) if notation is not None else len(note),beam)
            for note,event in candidates:
                if event['duration'] > .5 or (run and run[-1][1]['beat']+run[-1][1]['duration'] != event['beat']):
                    flush();run=[]
                if event['duration'] <= .5: run.append((note,event))
            flush()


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
    source = E.parse(assets/'source-score.musicxml').getroot()
    events = json.loads((assets/'source-events.json').read_text())
    display, played, groups = expand_score(source,events)
    beam_notes(display,played)
    # Blank engraved part labels: the fixed portraits provide the names.
    for name in display.findall('./part-list/score-part/part-name'): name.text = ''
    E.indent(display)
    (assets/'display.musicxml').write_bytes(E.tostring(display,encoding='utf-8',xml_declaration=True))
    (assets/'score-events.json').write_text(json.dumps(played,indent=2)+'\n')
    report = dict(source_symbols=len(events),visual_note_events=len(played),
                  measured_repeat_groups=len(groups),groups=groups)
    (assets/'expansion-report.json').write_text(json.dumps(report,indent=2)+'\n')
    tk = verovio.toolkit()
    tk.setOptions({'breaks':'none','pageWidth':60000,'pageHeight':5000,'adjustPageHeight':True,
                   'header':'none','footer':'none','svgViewBox':True,'scale':40,
                   'spacingStaff':12,'spacingSystem':0,'mnumInterval':0})
    tk.resetXmlIdSeed(612)
    assert tk.loadFile(str(assets/'display.musicxml'))
    assert tk.getPageCount()==1
    (assets/'continuous.svg').write_text(tk.renderToSVG(1))
    (assets/'continuous.mei').write_text(tk.getMEI())
    print(f'Engraved {len(played)} notes across 429 bars',flush=True)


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
