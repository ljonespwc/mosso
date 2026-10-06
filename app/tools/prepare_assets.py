"""Prepare browser artwork from an already engraved, aligned score.

This offline stage creates tiles, note glyphs, and instrument portraits. It
never imports or executes the video compositor and writes only to cache_dir.
The existing V5 score importer and alignment remain piece-specific inputs.
"""
from pathlib import Path
from functools import lru_cache
import xml.etree.ElementTree as E
import copy, json, io, re, math, hashlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import cairosvg
from export_portraits import prepare_portraits

def engraving_warp(events):
 """Keep glyph widths while moving their anchors onto the performance clock."""
 shifts={}
 for event in events:
  if not event.get('grace'):shifts.setdefault(event['oldx'],[]).append(event['dx'])
 if not shifts:raise ValueError('Engraving warp needs at least one timed note')
 xa=np.array(sorted(shifts));dxa=np.array([np.mean(shifts[x]) for x in xa])
 knots=[];deltas=[]
 for i,x in enumerate(xa):
  gap=min(x-xa[i-1] if i else 1000,xa[i+1]-x if i+1<len(xa) else 1000);pad=min(150,gap*.35)
  knots.extend([x-pad,x+pad]);deltas.extend([dxa[i],dxa[i]])
 def warp(x):return float(x+np.interp(x,knots,deltas))
 def near_shift(x):
  right=min(len(xa)-1,int(np.searchsorted(xa,x)));left=max(0,right-1)
  return float(dxa[left if abs(xa[left]-x)<=abs(xa[right]-x) else right])
 return warp,near_shift

def engraving_warps(events,part_count):
 """Separate written clocks only for explicitly converted polymetric scores.

 Superman has simultaneous 12/8 and 4/4 parts. Equal engraved x positions can
 represent different common pulses, so averaging those parts distorts beams.
 Existing scores retain exactly their established global interpolation.
 """
 shared=engraving_warp(events)
 if not any('pulses_per_local_quarter' in e for e in events):return [shared]*part_count
 groups=[[] for _ in range(part_count)]
 for event in events:groups[event['part']].append(event)
 return [engraving_warp(group) if any(not e.get('grace') for e in group) else shared
         for group in groups]

def annotation_event(annotation, ids, events):
 """Find a source event for note- or chord-referenced annotations."""
 refs=[annotation.get('startid','')]+annotation.get('plist','').split()
 for reference in refs:
  identity=reference.lstrip('#')
  if identity in events:return events[identity]
  element=ids.get(identity)
  if element is not None:
   for note in element.iter():
    event=events.get(note.get('{http://www.w3.org/XML/1998/namespace}id'))
    if event is not None:return event
 return None

def translate_engraving(group, dx):
 """Move outside an existing rotation, keeping the original glyph intact."""
 wrapper=E.Element('{http://www.w3.org/2000/svg}g',{'transform':f'translate({dx},0)'})
 wrapper.append(copy.deepcopy(group))
 return wrapper

def retime_glissando(group, annotation, events, staff_y=None):
 """Keep engraved gliss glyphs; place their endpoints with the real notes.

 Apply horizontal geometry outside Verovio's original rotation. An unclosed
 source gliss moves with its start note without inventing an ending.
 """
 start=events.get(annotation.get('startid','').lstrip('#'))
 end=events.get(annotation.get('endid','').lstrip('#'))
 if start is None:raise ValueError('Glissando has no known source start')
 stretch=1.;shear=0.;vertical=0.
 if annotation.get('endid'):
  if end is None:raise ValueError('Glissando has no known source end')
  before=end['oldx']-start['oldx']
  after=before+end['dx']-start['dx']
  if before<=0 or after<=0:raise ValueError('Glissando endpoints must advance')
  stretch=after/before
  if staff_y is not None:
   start_shift=staff_y(start)-start['oldy']
   end_shift=staff_y(end)-end['oldy']
   shear=(end_shift-start_shift)/before
   vertical=start_shift-shear*start['oldx']
 shift=start['oldx']+start['dx']-stretch*start['oldx']
 wrapper=E.Element('{http://www.w3.org/2000/svg}g',
                   {'transform':f'matrix({stretch},{shear:g},0,1,{shift},{vertical:g})'})
 wrapper.append(copy.deepcopy(group))
 return wrapper

def outline_metronome(tempo):
 """Cairo ignores embedded text fonts; outline a leading metronome symbol."""
 NS='http://www.w3.org/2000/svg'
 text=tempo.find('.//{'+NS+'}text')
 if text is None or not len(text):return
 leading=text[0]
 runs=[e for e in leading.iter() if e.get('font-family') in ('Leipzig','Bravura')]
 if len(runs)!=1:return
 run=runs[0];characters=(run.text or '').strip()
 if not characters or any(not 0xE000<=ord(c)<=0xF8FF for c in characters):return
 import verovio
 resources=Path(verovio.__file__).parent/'data'
 family=run.get('font-family');metrics=E.parse(resources/(family+'.xml')).getroot()
 scale=float(run.get('font-size').removesuffix('px'))/float(metrics.get('units-per-em'))
 x=float(text.get('x'));y=float(text.get('y'));advance=0
 for character in characters:
  code=f'{ord(character):04X}';metric=metrics.find(f"g[@c='{code}']")
  glyph=E.parse(resources/family/(code+'.xml')).getroot()
  # Resource paths use font coordinates; retain their own y-axis transform.
  group=E.SubElement(tempo,'{'+NS+'}g',{'transform':f'translate({x+advance},{y}) scale({scale})'})
  for child in glyph:
   for element in child.iter():element.tag='{'+NS+'}'+element.tag.rsplit('}',1)[-1]
   group.append(child)
  advance+=float(metric.get('h-a-x'))*scale
 text.remove(leading)
 text.set('x',str(x+advance))

def staff_layout(parts, top=183, bottom=992):
 """Staff positions and instrument blocks share one explicit geometry."""
 staves=[(p,n+1) for p,part in enumerate(parts) for n in range(len(part.get('staff_clefs',[part['clef']])))]
 lane=(bottom-top)/len(staves)
 scy=[top+lane*(s+.5) for s in range(len(staves))]
 bounds=[];cursor=top
 for part in parts:
  end=cursor+lane*len(part.get('staff_clefs',[part['clef']]))
  bounds.append([cursor,end]);cursor=end
 return staves,lane,scy,bounds

def prepare_assets(source, cache_dir, scale=2, artwork_only=False):
 R=Path(source).resolve()/'assets';cache_dir=Path(cache_dir);cache_dir.mkdir(parents=True,exist_ok=True)
 C=json.load(open(R/'piece.json'));PARTS=C['parts'];N_PARTS=len(PARTS)
 S=scale;W,H=1920,1080;WW,HH=round(W*S),round(H*S)
 TOP,BOTTOM=183,992
 STAVES,LANE,SCY,PART_BOUNDS=staff_layout(PARTS,TOP,BOTTOM)
 N_STAVES=len(STAVES);staff_index={key:i for i,key in enumerate(STAVES)}
 CY=[(a+b)/2 for a,b in PART_BOUNDS]
 K=min(.88,LANE/166);LEFT,RIGHT,NOW=390,1862,737;SPEED=240.;PAD=180;LEAD=C.get('lead_in',.8)
 COLORS=[p['color'] for p in PARTS];RGB=[tuple(bytes.fromhex(c[1:])) for c in COLORS]
 NS='http://www.w3.org/2000/svg';N={'s':NS};E.register_namespace('',NS);E.register_namespace('xlink','http://www.w3.org/1999/xlink')
 root=E.parse(R/'continuous.svg').getroot();mei=E.parse(R/'continuous.mei').getroot()
 # Changing meters belong beside the moving notation. A single fixed opening
 # meter would become misleading after a change (for example Summer I).
 score_xml=E.parse(R/'display.musicxml').getroot()
 inline_meter=len({(t.findtext('beats'),t.findtext('beat-type')) for t in score_xml.findall('.//attributes/time')})>1
 ids={el.get('{http://www.w3.org/XML/1998/namespace}id'):el for el in mei.iter()}
 es=json.load(open(R/'timed-notes.json'));rests=json.load(open(R/'rests.json'));anchors=json.load(open(R/'alignment.json'))
 bb=np.array([a['beat'] for a in anchors]);tt=np.array([a['time'] for a in anchors]);FINISH=float(tt[-1]);DURATION=C.get('audio_duration',FINISH+LEAD+.7)
 bar_beats=C.get('bar_beats',[i*C['beats_per_bar'] for i in range(C['bars']+1)])
 assert bb[0]<=0 and bb[-1]>=bar_beats[-1],'Alignment does not cover the score'
 SW=math.ceil(PAD+SPEED*FINISH+400);TW=1920
 byid={e['id']:e for e in es};note_groups={g.get('id'):g for g in root.findall('.//s:g[@class="note"]',N)}
 def xyof(use):return tuple(map(float,re.search(r'translate\(([-\d.]+), ([-\d.]+)\)',use.get('transform')).groups()))
 def timeof(beat):return float(np.interp(beat,bb,tt))
 def target(t):return (PAD+t*SPEED)*10/K
 for e in es:
  g=note_groups[e['id']];x,y=xyof(g.find('s:g[@class="notehead"]/s:use',N));e['oldx']=x+113;e['oldy']=y;e['worldx']=target(e['start']);e['dx']=e['worldx']-e['oldx']
 part_warps=engraving_warps(es,N_PARTS)
 warp,near_shift=part_warps[0]
 # Grace notes keep their engraved spacing; there is no fabricated audio attack.
 for e in es:
  if e.get('grace'):e['dx']=part_warps[e['part']][1](e['oldx'])
 num=r'[-+]?(?:\d*\.\d+|\d+)(?:[eE][-+]?\d+)?'
 def warped_path(s):
  parts=re.findall('[A-Za-z]|'+num,s);count=0;out=[]
  for v in parts:
   if v.isalpha():
    assert v in 'MLCZ','Unexpected path command '+v
    out.append(v);count=0
   else:out.append(f'{warp(float(v)):.3f}' if count%2==0 else v);count+=1
  return ' '.join(out)
 def transform_geom(g):
  for p in g.iter():
   if p.tag=='{'+NS+'}path':p.set('d',warped_path(p.get('d')))
   elif p.tag in ('{'+NS+'}polygon','{'+NS+'}polyline'):
    nums=list(map(float,re.findall(num,p.get('points'))));p.set('points',' '.join(f'{warp(nums[i]):.3f},{nums[i+1]}' for i in range(0,len(nums),2)))
  return g
 first=root.find('.//s:g[@class="measure"]',N);centers=[];staff_lines=[]
 for st in first.findall('s:g[@class="staff"]',N):
  ys=[float(re.search(r'M[\d.]+ ([\d.]+)',p.get('d')).group(1)) for p in st.findall('s:path',N)]
  assert len(ys) in (1,5),'Unsupported staff line count'
  centers.append((min(ys)+max(ys))/20);staff_lines.append(len(ys))
 assert len(centers)==N_STAVES
 for e in es:
  slot=staff_index[(e['part'],e.get('staff',1))]
  e['y']=SCY[slot]+K*(e['oldy']/10-centers[slot])
 def svg_container(width=SW,height=H):
  out=E.Element('{'+NS+'}svg',{'viewBox':f'0 0 {width} {height}','id':root.get('id')})
  out.append(copy.deepcopy(root.find('s:defs',N)));out.append(copy.deepcopy(root.find('s:style',N)))
  inn=E.SubElement(out,'{'+NS+'}g',{'fill':'#d8e0dc','color':'#d8e0dc','font-family':'Times, serif'})
  return out,inn
 out,inn=svg_container();lanes=[E.SubElement(inn,'{'+NS+'}g',{'transform':f'translate(0,{SCY[p]-K*centers[p]}) scale({K/10})'}) for p in range(N_STAVES)]
 restmap={r['id']:r for r in rests}
 placed_notes={}
 for e in es:
  g=copy.deepcopy(note_groups[e['id']]);g.set('transform',f'translate({e["dx"]},0)');lanes[staff_index[(e['part'],e.get('staff',1))]].append(g);placed_notes[e['id']]=g
 for p in range(N_STAVES):
  warp,near_shift=part_warps[STAVES[p][0]]
  for st in root.findall('.//s:g[@class="staff"]',N)[p::N_STAVES]:
   for r in st.findall('.//s:g',N):
    cl=r.get('class','')
    if cl in ['rest','mRest']:
     ev=restmap[r.get('id')];ng=copy.deepcopy(r);x,y=xyof(ng.find('.//s:use',N));beat=ev['beat']+(ev['duration']/2 if ev['whole'] else 0)
     ng.set('transform',f'translate({target(timeof(beat))-x-100},0)');ng.set('fill','#a1afb6');ng.set('color','#a1afb6');lanes[p].append(ng)
    elif cl.startswith('ledgerLines'):
     for path in r.findall('s:path',N):
      vals=list(map(float,re.findall(num,path.get('d'))));cx=(vals[0]+vals[2])/2;ng=copy.deepcopy(path);ng.set('transform',f'translate({near_shift(cx)},0)');lanes[p].append(ng)
    elif cl=='tupletNum':
     # Keep the printed ratio alongside its retimed notes. The numeral itself
     # keeps its shape; only its horizontal position changes.
     ng=copy.deepcopy(r);ax,_=xyof(ng.find('s:use',N))
     ng.set('transform',f'translate({warp(ax)-ax},0)');lanes[p].append(ng)
    elif cl=='tupletBracket':
     lanes[p].append(transform_geom(copy.deepcopy(r)))
    elif cl=='meterSig' and inline_meter:
     ng=copy.deepcopy(r);use=ng.find('.//s:use',N)
     if use is not None:
      ax,_=xyof(use);ng.set('transform',f'translate({warp(ax)-ax},0)');lanes[p].append(ng)
    elif cl=='bTrem':
     ev=byid[r.find('.//s:g[@class="note"]',N).get('id')]
     for use in r.findall('s:use',N):
      ng=E.Element('{'+NS+'}g',{'transform':f'translate({ev["dx"]},0)'});ng.append(copy.deepcopy(use));lanes[p].append(ng)
    elif cl=='chord':
     firstnote=r.find('s:g[@class="note"]',N);ev=byid[firstnote.get('id')]
     for child in r:
      if child.get('class')!='note':
       ng=copy.deepcopy(child);ng.set('transform',f'translate({ev["dx"]},0)');lanes[p].append(ng)
    elif cl=='beam':
     polygons=r.findall('s:polygon',N)
     if not polygons:continue
     original=list(map(float,re.findall(num,polygons[0].get('points'))));warped=[warp(v) if i%2==0 else v for i,v in enumerate(original)]
     for poly in polygons:lanes[p].append(transform_geom(copy.deepcopy(poly)))
     x1,y1,x2,y2=original[:4];nx1,ny1,nx2,ny2=warped[:4]
     for ng in r.findall('s:g[@class="note"]',N):
      ev=byid[ng.get('id')];cloned=placed_notes[ev['id']];stem=cloned.find('s:g[@class="stem"]/s:path',N)
      if stem is None:continue
      sx,sy,ex,ey=list(map(float,re.findall(num,stem.get('d'))))
      oldbeam=y1+(y2-y1)*(ex-x1)/(x2-x1);newbeam=ny1+(ny2-ny1)*(ex+ev['dx']-nx1)/(nx2-nx1)
      stem.set('d',f'M{sx} {sy} L{ex} {newbeam+ey-oldbeam}')
 for ev in es:
  g=copy.deepcopy(placed_notes[ev['id']]);g.attrib.pop('transform',None);note_groups[ev['id']]=g
 barx=[]
 for mi,m in enumerate(root.findall('.//s:g[@class="measure"]',N)):
  barx.append(PAD+SPEED*timeof(bar_beats[mi])-18)
  for g in m:
   cl=g.get('class');mid=ids.get(g.get('id'))
   if cl in ['staff','barLine'] or 'mNum' in (cl or '').split() or mid is None:continue
   p=int(mid.get('staff','0').split()[0])-1
   if p<0:
    event=annotation_event(mid,ids,byid)
    if event:p=staff_index[(event['part'],event.get('staff',1))]
   assert p>=0,(cl,g.attrib)
   warp,near_shift=part_warps[STAVES[p][0]]
   ng=copy.deepcopy(g)
   if cl.split()[0]=='gliss':
    ng=retime_glissando(g,mid,byid,lambda event:(event['y']-(SCY[p]-K*centers[p]))*10/K)
   elif cl in ['arpeg','lv']:
    event=annotation_event(mid,ids,byid)
    if event is None:raise ValueError('Annotation has no known source note/chord: '+cl)
    # A laissez-vibrer mark belongs to its starting note. Preserve its printed
    # shape; it does not supply an exact release or a second timed endpoint.
    ng=translate_engraving(g,event['dx'])
   elif cl=='octave':
    ng=transform_geom(ng)
    for use in ng.findall('.//s:use',N):
     ax,_=xyof(use)
     use.set('transform',f'translate({warp(ax)-ax},0) '+use.get('transform'))
   elif cl in ['slur','tie','hairpin']:ng=transform_geom(ng);ng.set('fill','#a9b5b8');ng.set('color','#a9b5b8')
   elif cl=='dynam':
    u=ng.find('s:use',N);txt=ng.find('.//s:text',N)
    if u is not None:ax,ay=xyof(u)
    elif txt is not None:ax=float(txt.get('x'));ay=float(txt.get('y'))
    else:raise ValueError('Missing dynamic position')
    # MEI tstamp uses half-note beats in cut time; infer position from engraving instead.
    tx=warp(ax)
    ng.set('transform',f'translate({tx},{(centers[p]+64)*10}) scale(.62) translate({-ax},{-ay})');ng.set('fill','#899da3');ng.set('color','#899da3')
   elif cl.split()[0] in ['dir','trill','turn','mordent','fermata','tempo','reh','caesura']:
    use=ng.find('.//s:use',N);txt=ng.find('.//s:text',N)
    if use is not None:ax,ay=xyof(use)
    elif txt is not None:ax=float(txt.get('x'));ay=float(txt.get('y'))
    else:raise ValueError('Missing annotation position '+cl)
    ng.set('transform',f'translate({warp(ax)-ax},0)');ng.set('fill','#899da3');ng.set('color','#899da3')
   else:raise ValueError('Unexpected annotation '+cl)
   if cl=='tempo':outline_metronome(ng)
   lanes[p].append(ng)
 for x in barx+[PAD+SPEED*FINISH-18]:
  for p in range(N_STAVES):E.SubElement(inn,'{'+NS+'}path',{'d':f'M{x} {SCY[p]-36*K} L{x} {SCY[p]+36*K}','stroke':'#607681','stroke-width':'.8'})
 (cache_dir/'scrolling-score.svg').write_bytes(E.tostring(out))
 F='/System/Library/Fonts/Supplemental/'
 serif=lambda size:ImageFont.truetype(F+'Baskerville.ttc',round(size*S))
 sans=lambda size:ImageFont.truetype('/System/Library/Fonts/HelveticaNeue.ttc',round(size*S))
 bold=lambda size:ImageFont.truetype(F+'Arial Bold.ttf',round(size*S))
 def text(d,xy,s,font,fill):d.text((round(xy[0]*S),round(xy[1]*S)),s,font=font,fill=fill)
 def line(d,xy,fill,width=1):d.line(tuple(round(v*S) for v in xy),fill=fill,width=max(1,round(width*S)))
 def letters(d,xy,s,font,fill,spacing=2):
  x,y=xy
  for c in s:text(d,(x,y),c,font,fill);x+=d.textlength(c,font=font)/S+spacing
 # Tiles are reusable across frames; cache identity includes source, timing, layout, resolution.
 key=hashlib.sha256(E.tostring(out)+str((S,TW,'no-measure-labels')).encode()).hexdigest()[:12];tile_dir=cache_dir/('tiles-'+key);tile_dir.mkdir(exist_ok=True)
 for i in range(0 if artwork_only else math.ceil(SW/TW)):
  path=tile_dir/f'{i}.png'
  if path.exists():continue
  out.set('viewBox',f'{i*TW} 0 {TW} {H}')
  tile=Image.open(io.BytesIO(cairosvg.svg2png(bytestring=E.tostring(out),output_width=round(TW*S),output_height=HH))).convert('RGBA')
  tile.save(path)
  print('Engraved tile',i+1,flush=True)
 @lru_cache(maxsize=3)
 def gettile(i):return Image.open(tile_dir/f'{i}.png').convert('RGBA')
 def render_note(ev,head_only=False):
  old=note_groups[ev['id']];ax,ay=ev['oldx'],ev['oldy'];x0=math.floor(ax/10)-56;y0=math.floor(ay/10)-130
  rr=E.Element('{'+NS+'}svg',{'viewBox':f'{x0*10} {y0*10} 1250 2600','color':'white','fill':'white','id':root.get('id')})
  rr.append(copy.deepcopy(root.find('s:defs',N)));rr.append(copy.deepcopy(root.find('s:style',N)));rr.append(copy.deepcopy(old.find('s:g[@class="notehead"]',N) if head_only else old))
  mask=Image.open(io.BytesIO(cairosvg.svg2png(bytestring=E.tostring(rr),output_width=round(125*K*S),output_height=round(260*K*S)))).getchannel('A')
  return mask,((x0-ax/10)*K*S,(y0-ay/10)*K*S)
 def glyph(ev):
  mask,off=render_note(ev);head,_=render_note(ev,True);glow=head.filter(ImageFilter.GaussianBlur(5*S));soft=mask.filter(ImageFilter.GaussianBlur(1.3*S))
  baseglow=ImageChops.add(glow.point(lambda x:min(170,round(x*2.9))),soft.point(lambda x:round(x*.6)))
  rgba=Image.new('RGBA',mask.size,COLORS[ev['part']]);rgba.putalpha(ImageChops.lighter(mask,baseglow))
  core=Image.new('RGBA',mask.size,tuple(round(x*.22+255*.78) for x in RGB[ev['part']]));core.putalpha(head.point(lambda x:round(x*.7)));rgba.alpha_composite(core)
  pulse=Image.new('RGBA',mask.size,COLORS[ev['part']]);pulse.putalpha(glow.point(lambda x:min(240,round(x*4))))
  return rgba,pulse,off
 def backdrop(transparent=False):
  if transparent:im=Image.new('RGBA',(WW,HH))
  else:
   yy,xx=np.mgrid[0:HH,0:WW];u=xx/S;v=yy/S;amb=np.exp(-((u-150)/480)**2-((v-510)/780)**2)
   a=np.zeros((HH,WW,3),np.uint8)
   for i,b in enumerate([8,14,21]):a[:,:,i]=b+amb*[10,10,11][i]
   im=Image.fromarray(a).convert('RGBA')
  d=ImageDraw.Draw(im)
  letters(d,(57,27),C['composer'],sans(12),'#92a5ad',2.7)
  text(d,(55,52),C['work'],bold(43),'#f1f5fa')
  for p,(top,bottom) in enumerate(PART_BOUNDS):
   if p:line(d,(55,top,1862,top),'#1b2b36',.65)
  for slot,y in enumerate(SCY):
   # Instrument names are drawn live beside the portraits using their activity.
   for j in (range(-2,3) if staff_lines[slot]==5 else [0]):line(d,(278,y+j*18*K,RIGHT,y+j*18*K),'#304652',.75)
  line(d,(NOW,TOP+7,NOW,BOTTOM-6),'#466c80',1)
  letters(d,(NOW-12,TOP-32),'NOW',bold(9),'#b1eafa',1.5)
  text(d,(55,1025),C['performer'],sans(14),'#94a4ab')
  text(d,(55,1047),C.get('credit_line','Recording: CC BY 3.0  ·  Score: Alexander Klein / Mutopia, CC BY-SA 4.0  ·  Adapted excerpt'),sans(10),'#6a818e')
  rr,inn2=svg_container(W,H)
  for p,st in enumerate(first.findall('s:g[@class="staff"]',N)):
   # Remove the first system's engraving offset; fixed clef and signature stay left.
   clef=st.find('s:g[@class="clef"]',N);cx,_=xyof(clef.find('s:use',N))
   gg=E.SubElement(inn2,'{'+NS+'}g',{'transform':f'translate({279-K*cx/10},{SCY[p]-K*centers[p]}) scale({K/10})','fill':'#899da8','color':'#899da8'})
   for g in st:
    if g.get('class') in (['clef','keySig'] if inline_meter else ['clef','keySig','meterSig']):gg.append(copy.deepcopy(g))
  for p,part in enumerate(PARTS):
   if len(part.get('staff_clefs',[part['clef']]))>1:
    a=SCY[staff_index[(p,1)]]-36*K;b=SCY[staff_index[(p,2)]]+36*K;c=(a+b)/2
    E.SubElement(inn2,'{'+NS+'}path',{'d':f'M270 {a} C253 {a+8},275 {c-12},257 {c} C275 {c+12},253 {b-8},270 {b}',
       'fill':'none','stroke':'#899da8','stroke-width':'1.6'})
    E.SubElement(inn2,'{'+NS+'}path',{'d':f'M278 {a} L278 {b}','stroke':'#607681','stroke-width':'.8'})
  fixed=Image.open(io.BytesIO(cairosvg.svg2png(bytestring=E.tostring(rr),output_width=WW,output_height=HH))).convert('RGBA');im.alpha_composite(fixed)
  return im
 back=backdrop();foreground=backdrop(transparent=True)
 portraits=prepare_portraits(PARTS,R/C.get('portrait_directory','.'),PART_BOUNDS,S)

 return dict(S=S,C=C,es=[e for e in es if not e.get('grace')],glyph=glyph,portraits=portraits,back=back,foreground=foreground,gettile=gettile,anchors=anchors,
  W=W,H=H,TOP=TOP,BOTTOM=BOTTOM,LANE=LANE,CY=CY,SCY=SCY,STAVES=STAVES,PART_BOUNDS=PART_BOUNDS,K=K,LEFT=LEFT,RIGHT=RIGHT,NOW=NOW,SPEED=SPEED,
  PAD=PAD,LEAD=LEAD,FINISH=FINISH,DURATION=DURATION,SW=SW,TW=TW,SCORETOP=TOP-28,CW=round((RIGHT-LEFT)*S),CH=round((BOTTOM-TOP+28)*S))
