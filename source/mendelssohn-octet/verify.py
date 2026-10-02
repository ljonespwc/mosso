"""Validate visual event coverage, source preservation and the delivered recording."""
from pathlib import Path
import json,xml.etree.ElementTree as E,subprocess,hashlib,sys,unittest
import numpy as np
from collections import defaultdict
import test_interpretation
R=Path(__file__).parent;A=R/'assets';movie=R/'Mendelssohn — Eight Voices V5.mp4'
result=unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.loadTestsFromModule(test_interpretation))
assert result.wasSuccessful()
score=E.parse(A/'excerpt.musicxml');source=E.parse(A/'source-score.musicxml')
notes=json.load(open(A/'timed-notes.json'));original=json.load(open(A/'source-events.json'));rests=json.load(open(A/'rests.json'));anchors=json.load(open(A/'alignment.json'))
assert len(score.findall('part'))==8
assert all(len(p.findall('measure'))==51 for p in score.findall('part'))
assert len(original)==1120 and len(notes)==1426 and len(rests)==211
assert len({n['id'] for n in notes+rests})==1637
assert len(source.findall('.//tremolo'))==102 and not score.findall('.//tremolo')
for p in score.findall('part'):
 for m in p.findall('measure'):
  assert sum(int(n.findtext('duration')) for n in m.findall('note') if n.find('chord') is None)==32
assert all(a['time']<b['time'] for a,b in zip(anchors,anchors[1:]))
assert all(n['end']>n['start'] for n in notes)
for n in notes:
 assert n['attack']==(not n['tie_stop'])
 assert abs(n['start']-np.interp(n['beat'],[a['beat'] for a in anchors],[a['time'] for a in anchors]))<1e-9
 assert abs(n['end']-np.interp(n['beat']+n['duration'],[a['beat'] for a in anchors],[a['time'] for a in anchors]))<1e-9
svg=E.parse(A/'scrolling-score.svg');ids={n.get('id') for n in svg.iter()}
assert all(n['id'] in ids for n in notes+rests)
probe=json.loads(subprocess.check_output(['/opt/homebrew/bin/ffprobe','-v','error','-show_streams','-show_format','-of','json',str(movie)]))
v=next(s for s in probe['streams'] if s['codec_type']=='video');a=next(s for s in probe['streams'] if s['codec_type']=='audio')
assert (v['width'],v['height'],v['r_frame_rate'])==(3840,2160,'60/1')
assert a['channels']==2 and int(a['sample_rate'])==48000
assert abs(float(probe['format']['duration'])-45.6)<.04
subprocess.run(['/opt/homebrew/bin/ffmpeg','-v','error','-xerror','-i',str(movie),'-f','null','-'],check=True)
def audio(path,start,duration):
 return np.frombuffer(subprocess.check_output(['/opt/homebrew/bin/ffmpeg','-v','error','-ss',str(start),'-i',str(path),'-t',str(duration),'-ar','22050','-ac','1','-f','f32le','-']),np.float32)
original_audio=audio(A/'performance.ogg',2,35);encoded=audio(movie,2.8,35);count=min(len(original_audio),len(encoded));corr=float(np.corrcoef(original_audio[:count],encoded[:count])[0,1]);assert corr>.98,corr
checks={'score_parts':8,'complete_measures_per_part':51,'source_pitched_symbols':1120,'source_measured_repeat_groups':102,'expanded_repeat_notes':408,'additional_visible_notes':306,'visual_pitched_events':len(notes),'attacks':sum(n['attack'] for n in notes),'tied_continuations_without_attack':sum(not n['attack'] for n in notes),'rests':len(rests),'rendered_note_and_rest_ids':1637,'interpretation_tests_passed':result.testsRun,'source_score_sha256':hashlib.sha256((A/'source-score.musicxml').read_bytes()).hexdigest(),'resolution':[v['width'],v['height']],'fps':v['r_frame_rate'],'duration':float(probe['format']['duration']),'audio_channels':a['channels'],'sample_rate':a['sample_rate'],'source_audio_correlation_after_0.8s_delay':corr,'complete_decode':'passed','video_sha256':hashlib.sha256(movie.read_bytes()).hexdigest(),'alignment_limit':'Spectral timing estimate; onset accuracy not certified for every note.'}
(R/'Verification.json').write_text(json.dumps(checks,indent=2));print(json.dumps(checks,indent=2))
