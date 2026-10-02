from pathlib import Path
import zipfile,shutil,json,hashlib
R=Path(__file__).parent
ROOT=Path('/Users/lancejones/Documents/Codex/2026-10-01/https-x-com-old-but-gold50s')
O=ROOT/'outputs'/'ensemble-v5';W=ROOT/'work'/'ensemble-v5';O.mkdir(exist_ok=True);W.mkdir(exist_ok=True)
files=[R/n for n in ['prepare_score.py','expand_repetitions.py','motion.py','align_audio.py','render.py','test_interpretation.py','verify.py','package.py','requirements.txt','Production notes.md','Verification.json']]
for name in ['piece.json','source-score.musicxml','source-events.json','excerpt.musicxml','score-events.json','rests.json','alignment.json','timed-notes.json','expansion-report.json','continuous.svg','continuous.mei','scrolling-score.svg','render-manifest.json','performance.ogg','violin-1.png','violin-2.png','viola.png','cello.png']:
 files.append(R/'assets'/name)
files+=list((R/'assets'/'lilypond').rglob('*.ly'))
with zipfile.ZipFile(O/'Eight Voices V5 source.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for f in files:
  name=f.relative_to(R);z.write(f,str(Path('Eight Voices V5')/name));target=W/name;target.parent.mkdir(exist_ok=True,parents=True);shutil.copy2(f,target)
 for source,name in [(Path('/private/tmp/quartet-v2/Quartet instruments.blend'),'blender/String instruments.blend'),(Path('/private/tmp/quartet-v2/instruments.py'),'blender/instruments.py'),(ROOT/'outputs'/'Visualization principles.md','Visualization principles.md')]:
  z.write(source,str(Path('Eight Voices V5')/name));target=W/name;target.parent.mkdir(exist_ok=True,parents=True);shutil.copy2(source,target)
for name in ['Mendelssohn — Eight Voices V5.mp4','Eight Voices V5 poster.png','Production notes.md','Verification.json']:
 shutil.copy2(R/name,O/name)
assert hashlib.sha256((O/'Mendelssohn — Eight Voices V5.mp4').read_bytes()).hexdigest()==json.load(open(R/'Verification.json'))['video_sha256']
with zipfile.ZipFile(O/'Eight Voices V5 source.zip') as z:assert z.testzip() is None
print('Packaged verified deliverables:')
for p in O.iterdir():print(p.name,round(p.stat().st_size/1024/1024,2),'MiB')
