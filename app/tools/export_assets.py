"""Export prepared score artwork for the browser, without a video dependency.

Usage: python export_assets.py PATH_TO_PREPARED_SCORE PATH_TO_BROWSER_FOLDER [PREPARED_AUDIO]
The browser runtime itself has no Python, Blender or package dependencies.
"""
from pathlib import Path
import sys,json,hashlib,subprocess,math,shutil,argparse
from prepare_assets import prepare_assets
from PIL import Image

def save_manifest(assets, data):
 data.pop('assetRevision',None)
 revision=hashlib.sha256(json.dumps(data,separators=(',',':')).encode())
 for filename in data['atlases']+data['tiles']+['backdrop.webp','foreground.webp','performance.m4a']:
  revision.update((assets/filename).read_bytes())
 data['assetRevision']=revision.hexdigest()[:16]
 (assets/'score.json').write_text(json.dumps(data,separators=(',',':')))

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('source',type=Path);parser.add_argument('destination',type=Path)
parser.add_argument('prepared_audio',type=Path,nargs='?')
parser.add_argument('--cache',type=Path,help='Reusable artwork cache outside the preview')
parser.add_argument('--backdrop-only',action='store_true',help='Export only the fixed backdrop and transparent score furniture')
args=parser.parse_args()
source=args.source.resolve();destination=args.destination.resolve()
A=destination/'assets';A.mkdir(parents=True,exist_ok=True)
v=prepare_assets(source,args.cache or destination/'.build',scale=2,artwork_only=args.backdrop_only)
manifest=A/'score.json'
existing=json.loads(manifest.read_text()) if args.backdrop_only and manifest.exists() else None
if existing:
 # Equivalent layout formulas can differ by floating-point rounding.
 old_centers=existing['layout']['CY']
 same_centers=len(old_centers)==len(v['CY']) and all(math.isclose(a,b,rel_tol=0,abs_tol=1e-9) for a,b in zip(old_centers,v['CY']))
 assert existing['piece']['parts']==v['C']['parts'] and same_centers,'Backdrop source does not match the player'
v['back'].convert('RGB').save(A/'backdrop.webp',lossless=True,method=4)
v['foreground'].save(A/'foreground.webp',lossless=True,method=4)
if args.backdrop_only:
 if existing:save_manifest(A,existing)
 print('Exported backdrop and transparent foreground; musical assets unchanged.')
 sys.exit(0)
S=v['S'];scale=2;sheet=Image.new('RGBA',(2048,2048));sheet_index=0;x=y=row=0
sprites=[];image_lookup={};sprite_lookup={};sheet_paths=[]
def save_sheet():
 path=f'atlas-{sheet_index}.webp';sheet.save(A/path,lossless=True,method=4);sheet_paths.append(path)
def sprite(im,offset=(0,0)):
 global sheet,sheet_index,x,y,row
 box=im.getbbox() or (0,0,im.width,im.height);im=im.crop(box)
 digest=hashlib.sha256(im.tobytes()+str(im.size).encode()).hexdigest()
 if digest not in image_lookup:
  if x+im.width+2>2048:x=0;y+=row+2;row=0
  if y+im.height+2>2048:save_sheet();sheet_index+=1;sheet=Image.new('RGBA',(2048,2048));x=y=row=0
  sheet.paste(im,(x,y));image_lookup[digest]=[sheet_index,x,y,im.width,im.height]
  x+=im.width+2;row=max(row,im.height)
 rect=image_lookup[digest];dx=round((offset[0]+box[0])/S,5);dy=round((offset[1]+box[1])/S,5)
 key=tuple(rect+[dx,dy])
 if key not in sprite_lookup:sprite_lookup[key]=len(sprites);sprites.append(list(key))
 return sprite_lookup[key]

notes=[]
for event in v['es']:
 glyph,pulse,off=v['glyph'](event)
 note={k:event[k] for k in ['id','source_id','part','measure','beat','duration','pitch','start','end','attack','tie_stop','repetition_index','repetition_count','chord','y']}
 note.update({k:event[k] for k in ('staff','voice','source_measure','source_part','source_note','source_notes','unpitched','display_step','display_octave') if k in event})
 note['glyph']=sprite(glyph,off);note['pulse']=sprite(pulse,off)
 seed=hashlib.sha256(event['id'].encode()).digest()
 note['particles']=[[
  round((-1 if j%2 else 1)*(40+seed[j*3]/255*95),5),
  round((-1 if j%3==0 else 1)*(45+seed[j*3+1]/255*110),5),
  round(1.4+seed[j*3+2]/255*1.7,5),j%3
 ] for j in range(4 if event['chord'] else 6)]
 notes.append(note)
portrait_frames=[[sprite(im) for im in frames] for frames in v['portraits']]
save_sheet()
tiles=[]
for i in range(math.ceil(v['SW']/v['TW'])):
 im=v['gettile'](i);im=im.crop((0,round(v['SCORETOP']*S),im.width,round(v['SCORETOP']*S)+v['CH']))
 path=f'score-{i}.webp';im.save(A/path,lossless=True,method=4);tiles.append(path)
# Prefer a prepared browser recording. Complete pieces retain the natural
# recording; only the legacy excerpt recipe requests trimming and a fade.
prepared=args.prepared_audio.resolve() if args.prepared_audio else None
if prepared:
 shutil.copyfile(prepared,A/'performance.m4a')
else:
 filters=[] if v['C'].get('complete') else ['-af',f'atrim=0:{v["FINISH"]},asetpts=PTS-STARTPTS,afade=t=out:st={v["FINISH"]-1}:d=1,adelay=800|800,apad=pad_dur=0.7','-t',str(v['DURATION'])]
 subprocess.run(['ffmpeg','-v','error','-y','-i',str(source/'assets'/v['C'].get('audio','performance.ogg')),'-map','0:a:0','-vn',*filters,'-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart',str(A/'performance.m4a')],check=True)
actual_duration=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','default=nw=1:nk=1',str(A/'performance.m4a')]))
assert abs(actual_duration-v['DURATION'])<.06,'Recording duration does not match the prepared score'
assert v['FINISH']+v['LEAD']<=actual_duration,'Recording ends before the score'
data={'version':'V5 browser','piece':v['C'],'notes':sorted(notes,key=lambda n:n['start']),'anchors':v['anchors'],'sprites':sprites,'atlases':sheet_paths,'portraits':portrait_frames,'tiles':tiles,
 'layout':{k:v[k] for k in ['W','H','TOP','BOTTOM','LANE','CY','K','LEFT','RIGHT','NOW','SPEED','PAD','LEAD','FINISH','DURATION','SW','TW','SCORETOP','CW','CH']},'assetScale':scale}
data['layout']['CW']=v['CW']/S;data['layout']['CH']=v['CH']/S
if len(v['STAVES']) != len(v['C']['parts']):
 data['layout'].update({k:v[k] for k in ('SCY','STAVES','PART_BOUNDS')})
save_manifest(A,data)
print(f'Exported {len(notes)} notes, {len(tiles)} score tiles, {len(sheet_paths)} sprite atlases; audio-only soundtrack.')
