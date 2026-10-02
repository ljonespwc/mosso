"""Check the browser package against the already verified V5 musical source."""
from pathlib import Path
import json,sys,subprocess,hashlib
from datetime import date
from PIL import Image
source=Path(sys.argv[1]);player=Path(sys.argv[2]);assets=player/'assets'
data=json.loads((assets/'score.json').read_text())
original={n['id']:n for n in json.loads((source/'assets/timed-notes.json').read_text())}
assert len(data['notes'])==len(original)==1426
assert len({n['id'] for n in data['notes']})==1426
for note in data['notes']:
 for key in ['source_id','start','end','part','pitch','duration','attack','tie_stop','repetition_count','repetition_index']:
  assert note[key]==original[note['id']][key],(note['id'],key)
 assert len(note['particles'])==(4 if note['chord'] else 6)
assert sum(not n['attack'] for n in data['notes'])==8
assert len(data['piece']['parts'])==8
sizes=[Image.open(assets/path).size for path in data['atlases']]
for sheet,x,y,w,h,dx,dy in data['sprites']:
 assert w>0 and h>0 and x>=0 and y>=0 and x+w<=sizes[sheet][0] and y+h<=sizes[sheet][1]
for path in data['tiles']:Image.open(assets/path).verify()
assert '<video' not in (player/'index.html').read_text()
assert not list(player.rglob('*.mp4')) and not list(player.rglob('*.webm'))
probe=json.loads(subprocess.check_output(['/opt/homebrew/bin/ffprobe','-v','error','-show_streams','-show_format','-of','json',str(assets/'performance.m4a')]))
assert len(probe['streams'])==1 and probe['streams'][0]['codec_type']=='audio'
assert abs(float(probe['format']['duration'])-45.6)<.01
def packets(path):
 return subprocess.check_output(['/opt/homebrew/bin/ffmpeg','-v','error','-i',str(path),'-map','0:a:0','-c','copy','-f','hash','-']).decode().strip()
audio_hash=packets(assets/'performance.m4a')
assert audio_hash==packets(source/'Mendelssohn — Eight Voices V5.mp4')
result={
 'verified_date':date.today().isoformat(),'source':'Eight Voices V5',
 'source_event_matches':1426,'tied_continuations_without_attack':8,'parts':8,
 'sprite_references_valid':len(data['sprites']),'score_tiles':len(data['tiles']),
 'video_elements':0,'video_assets':0,'audio_streams':1,'duration_seconds':45.6,
 'audio_packet_hash_matches_V5':audio_hash,
 'browser_checks':json.loads((player/'browser-checks.json').read_text()),
 'files':{str(p.relative_to(player)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(player.rglob('*')) if p.is_file() and p.name!='Verification.json'}
}
(player/'Verification.json').write_text(json.dumps(result,indent=2))
print(json.dumps({k:v for k,v in result.items() if k!='files'},indent=2))
