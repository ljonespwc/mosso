"""Replace portraits in an existing player without regenerating musical assets.

Usage: python app/tools/export_portraits.py RECIPE_JSON PLAYER_DIRECTORY
Uses the recipe's portrait selection and the player's existing instrument bounds.
"""
from pathlib import Path
import argparse
import hashlib
import json
import os
from PIL import Image, ImageEnhance


def prepare_portraits(parts, directory, bounds, scale=2):
    """Use the same visible alpha bounds and sizing as the miniature review."""
    portraits=[]
    for part,(top,bottom) in zip(parts,bounds):
        im=Image.open(Path(directory)/(part['portrait']+'.png')).convert('RGBA')
        box=im.getchannel('A').point(lambda alpha: 255 if alpha>16 else 0).getbbox()
        if box is None:
            if part.get('portrait_missing') is not True:
                raise ValueError(f"Empty portrait: {part['portrait']}")
            # Source-review builds can explicitly leave unknown artwork blank.
            portraits.append([Image.new('RGBA',(1,1)) for _ in range(17)])
            continue
        im=im.crop(box)
        width=76 if len(part.get('staff_clefs',[part['clef']]))>1 else 58
        im.thumbnail((round(width*scale),round((bottom-top)*.89*scale)),Image.Resampling.LANCZOS)
        portraits.append([ImageEnhance.Brightness(im).enhance(.59+.53*j/16) for j in range(17)])
    return portraits

def export_portraits(recipe_path, player):
    recipe_path=Path(recipe_path).resolve()
    recipe=json.loads(recipe_path.read_text())
    assets=Path(player).resolve()/'assets'
    manifest=assets/'score.json'
    data=json.loads(manifest.read_text())
    parts=recipe['piece']['parts']
    without_portrait=lambda part: {k:v for k,v in part.items() if k!='portrait'}
    if list(map(without_portrait,parts))!=list(map(without_portrait,data['piece']['parts'])):
        raise ValueError('Recipe instruments do not match the existing player')
    directory=(recipe_path.parent/recipe['portraits']).resolve()
    layout=data['layout'];scale=data['assetScale']
    lane=(layout['BOTTOM']-layout['TOP'])/len(parts)
    bounds=layout.get('PART_BOUNDS',[[layout['TOP']+p*lane,layout['TOP']+(p+1)*lane] for p in range(len(parts))])
    frames=prepare_portraits(parts,directory,bounds,scale)
    note_ids={note[key] for note in data['notes'] for key in ('glyph','pulse')}
    portrait_ids={index for row in data['portraits'] for index in row}
    first=min(portrait_ids)
    if max(note_ids)>=first or portrait_ids!=set(range(first,len(data['sprites']))):
        raise ValueError('Expected portraits after all musical sprites')
    last_note_sheet=max(data['sprites'][index][0] for index in note_ids)
    old_atlases=data['atlases'][:]
    sheet=Image.open(assets/old_atlases[last_note_sheet]).convert('RGBA')
    # Clear only old portrait rectangles. Note pixels and coordinates stay exact.
    for index in portrait_ids:
        atlas,x,y,w,h,_,_=data['sprites'][index]
        if atlas==last_note_sheet:sheet.paste((0,0,0,0),(x,y,x+w,y+h))
    sprites=data['sprites'][:first]
    y=max(s[2]+s[4] for s in sprites if s[0]==last_note_sheet)+2
    x=row=0;sheet_index=last_note_sheet
    atlases=old_atlases[:last_note_sheet]
    sheets={};lookup={}

    def finish_sheet():
        filename=f'atlas-{sheet_index}.webp'
        sheets[filename]=sheet.copy();atlases.append(filename)

    def add(image):
        nonlocal sheet,sheet_index,x,y,row
        box=image.getbbox() or (0,0,image.width,image.height);image=image.crop(box)
        digest=hashlib.sha256(image.tobytes()+str(image.size).encode()).hexdigest()
        if digest in lookup:return lookup[digest]
        if image.width+2>sheet.width or image.height+2>sheet.height:
            raise ValueError('Portrait exceeds the sprite atlas')
        if x+image.width+2>sheet.width:x=0;y+=row+2;row=0
        if y+image.height+2>sheet.height:
            finish_sheet();sheet_index+=1
            sheet=Image.new('RGBA',sheet.size);x=y=row=0
        sheet.paste(image,(x,y))
        index=len(sprites);lookup[digest]=index
        sprites.append([sheet_index,x,y,image.width,image.height,round(box[0]/scale,5),round(box[1]/scale,5)])
        x+=image.width+2;row=max(row,image.height)
        return index

    data['portraits']=[[add(image) for image in row_frames] for row_frames in frames]
    finish_sheet()
    data['sprites']=sprites;data['atlases']=atlases
    data['piece']['parts']=parts
    data['piece']['portrait_directory']=os.path.relpath(directory,assets)
    for filename,image in sheets.items():image.save(assets/filename,lossless=True,method=4)
    data.pop('assetRevision',None)
    revision=hashlib.sha256(json.dumps(data,separators=(',',':')).encode())
    for filename in atlases+data['tiles']+['backdrop.webp','foreground.webp','performance.m4a']:
        revision.update((assets/filename).read_bytes())
    data['assetRevision']=revision.hexdigest()[:16]
    manifest.write_text(json.dumps(data,separators=(',',':')))
    for filename in set(old_atlases)-set(atlases):(assets/filename).unlink()
    print(f'{player}: {len(parts)} portraits, revision {data["assetRevision"]}')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('recipe',type=Path)
    parser.add_argument('player',type=Path)
    args=parser.parse_args()
    export_portraits(args.recipe,args.player)
