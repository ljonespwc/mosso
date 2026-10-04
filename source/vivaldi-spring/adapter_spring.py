"""Complete Mutopia RV 269 movements, bounded by preserved source hashes."""
import hashlib
import json
import xml.etree.ElementTree as E
from import_mutopia import write_score

MOVEMENTS={1:(83,4),2:(39,3),3:(89,6)}

def inputs(directory):
    return [directory/'reference/spring-lys.zip',directory/'reference/spring-mids.zip',directory/'reference/spring-a4-pdfs.zip',directory/'provenance.json',directory/'relative-pitch-corrections.json',*[directory/'lilypond'/f'spring{m}{s}.ly' for m in (1,2,3) for s in ('','a','b','c','d')]]

def movement(piece):
    return {'I':1,'II':2,'III':3}[piece['movement'].split('.')[0]]

def validate(piece):
    m=movement(piece)
    if (piece['bars'],piece['beats_per_bar'])!=MOVEMENTS[m] or len(piece['parts'])!=5:raise ValueError('Spring requires complete source coverage and five separate parts')
    if m==1 and piece.get('bar_beats')!=[0]+[.5+4*i for i in range(83)]:raise ValueError('Spring I must preserve its eighth-note pickup')

def import_score(destination,directory,piece):
    manifest=json.loads((directory/'provenance.json').read_text())
    for filename,sha in manifest['sourceSha256'].items():
        if hashlib.sha256((directory/filename).read_bytes()).hexdigest()!=sha:raise ValueError(f'Source changed: {filename}')
    m=movement(piece)
    write_score(destination,directory/'lilypond',piece,[f'spring{m}{s}.ly' for s in ('','a','b','c','d')])
    if m==3:
        # This is a parser compatibility repair, not a new interpretation.
        # The old-relative edition's printed PDF and separately compiled MIDI
        # agree; python-ly follows the wrong reference after parallel voices.
        assets=destination/'assets'
        events=json.loads((assets/'source-events.json').read_text())
        by_id={e['id']:e for e in events}
        tree=E.parse(assets/'source-score.musicxml')
        notes={n.get('id'):n for n in tree.findall('.//note')}
        repairs=json.loads((directory/'relative-pitch-corrections.json').read_text())['repairs']
        for r in repairs:
            event=by_id[r['id']]
            if (event['pitch'],event['source_file'],event['source_line'])!=(r['from_pitch'],r['source_file'],r['source_line']):raise ValueError('Relative-pitch repair no longer matches source')
            delta=r['to_pitch']-r['from_pitch']
            if delta not in (12,24,36):raise ValueError('Unexpected pitch alteration')
            event['pitch']=event['written_pitch']=r['to_pitch']
            octave=notes[r['id']].find('pitch/octave');octave.text=str(int(octave.text)+delta//12)
        E.indent(tree);tree.write(assets/'source-score.musicxml',encoding='utf-8',xml_declaration=True)
        (assets/'source-events.json').write_text(json.dumps(events,indent=2)+'\n')
        report=json.loads((assets/'import-report.json').read_text());report['relativePitchCompatibilityRepairs']=len(repairs)
        (assets/'import-report.json').write_text(json.dumps(report,indent=2)+'\n')
