"""Export prepared score artwork for the browser, without a video dependency.

Usage: python export_assets.py PATH_TO_PREPARED_SCORE PATH_TO_BROWSER_FOLDER [PREPARED_AUDIO]
The browser runtime itself has no Python, Blender or package dependencies.
"""
from pathlib import Path
import sys,json,hashlib,subprocess,math,shutil
from prepare_assets import prepare_assets
from PIL import Image

source=Path(sys.argv[1]).resolve();destination=Path(sys.argv[2]).resolve()
A=destination/'assets';A.mkdir(parents=True,exist_ok=True)
v=prepare_assets(source,destination/'.build',scale=2)
S=v['S'];scale=2;sheet=Image.new('RGBA',(2048,2048));sheet_index=0;x=y=row=0
sprites=[];image_lookup={};sprite_lookup={};sheet_paths=[]
def save_sheet():
 path=f'atlas-{sheet_index}.webp';sheet.save(A/path,lossless=True,method=4);sheet_paths.append(path)
def sprite(im,offset=(0,0)):
 global sheet,sheet_index,x,y,row
 box=im.getbbox();im=im.crop(box)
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
v['back'].convert('RGB').save(A/'backdrop.webp',lossless=True,method=4)
tiles=[]
for i in range(math.ceil(v['SW']/v['TW'])):
 im=v['gettile'](i);im=im.crop((0,round(v['SCORETOP']*S),im.width,round(v['SCORETOP']*S)+v['CH']))
 path=f'score-{i}.webp';im.save(A/path,lossless=True,method=4);tiles.append(path)
# Prefer a prepared browser recording; otherwise derive the excerpt directly
# from the human recording. Rendering a video is never needed.
prepared=Path(sys.argv[3]).resolve() if len(sys.argv)>3 else None
if prepared:
 shutil.copyfile(prepared,A/'performance.m4a')
else:
 subprocess.run(['ffmpeg','-v','error','-y','-i',str(source/'assets/performance.ogg'),'-af',f'atrim=0:{v["FINISH"]},asetpts=PTS-STARTPTS,afade=t=out:st={v["FINISH"]-1}:d=1,adelay=800|800,apad=pad_dur=0.7','-t',str(v['DURATION']),'-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart',str(A/'performance.m4a')],check=True)
data={'version':'V5 browser','piece':v['C'],'notes':sorted(notes,key=lambda n:n['start']),'anchors':v['anchors'],'sprites':sprites,'atlases':sheet_paths,'portraits':portrait_frames,'tiles':tiles,
 'layout':{k:v[k] for k in ['W','H','TOP','BOTTOM','LANE','CY','K','LEFT','RIGHT','NOW','SPEED','PAD','LEAD','FINISH','DURATION','SW','TW','SCORETOP','CW','CH']},'assetScale':scale}
data['layout']['CW']=v['CW']/S;data['layout']['CH']=v['CH']/S
(A/'score.json').write_text(json.dumps(data,separators=(',',':')))
print(f'Exported {len(notes)} notes, {len(tiles)} score tiles, {len(sheet_paths)} sprite atlases; audio-only soundtrack.')
